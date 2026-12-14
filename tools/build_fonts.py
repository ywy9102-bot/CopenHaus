#!/usr/bin/env python3
"""가이드북·브로슈어 글꼴을 저장소 안(fonts/)에 직접 만들어 두는 스크립트.

왜: 구글 폰트 서버가 막힌 네트워크(중국 로밍, 느린 공항 와이파이)에서도
첫 화면이 바로 뜨게 하려고 글꼴을 사이트에 직접 둬요(셀프 호스팅).
글꼴 원본은 수십 MB라서, 두 페이지에 실제로 쓰인 글자만 남겨(서브셋) 작게 만들어요.

언어별로 나눠요(2026.11.30~):
- 일본어·간체·번체 글꼴에는 그 언어 문구 + 언어 구분 없이 보이는 문구(주소, 언어 메뉴 등)의 글자만 넣어요.
- 한국어 글꼴은 두 파일로 나눠요.
    NotoSansKR-400.woff2     영어·숫자·기호 + 어느 언어 화면에서나 보이는 한글(주소 등)
    NotoSansKR-400-ko.woff2  한국어 화면에서만 쓰는 나머지 한글
  @font-face의 unicode-range 덕분에 영어·일본어·중국어 화면은 작은 첫 파일만 내려받아요.
- 두 페이지의 @font-face 줄도 이 스크립트가 다시 써요(직접 고치지 마세요).

언제 다시 돌리나: index.html·brochure/index.html에 **새 글자**(새 한자·한글 등)가
들어간 문구를 넣었을 때. 안 돌려도 화면은 깨지지 않고, 없는 글자만 휴대폰 기본 글꼴로 보여요.

쓰는 법 (저장소 맨 위에서):
    pip install fonttools brotli
    python3 tools/build_fonts.py
원본 글꼴(OFL 라이선스, Google Fonts)은 처음 한 번 tools/.font-src/ 에 내려받아요(커밋하지 않음).
"""
import os, re, sys, urllib.request
from html.parser import HTMLParser
from fontTools import subset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.font-src')
OUT = os.path.join(ROOT, 'fonts')
PAGES = ['index.html', 'brochure/index.html']
FAMILIES = ('Noto+Sans+KR:wght@400;700&family=Noto+Serif+KR:wght@700'
            '&family=Noto+Sans+JP:wght@400;700&family=Noto+Serif+JP:wght@700'
            '&family=Noto+Sans+SC:wght@400;700&family=Noto+Serif+SC:wght@700'
            '&family=Noto+Sans+TC:wght@400;700&family=Noto+Serif+TC:wght@700')
LANGS = ('ko', 'en', 'ja', 'zh-hans', 'zh-hant')
# 글꼴 이름 끝 → 그 글꼴이 맡는 언어
SCRIPT_LANG = {'KR': 'ko', 'JP': 'ja', 'SC': 'zh-hans', 'TC': 'zh-hant'}
HANGUL = [(0x1100, 0x11FF), (0x3130, 0x318F), (0xA960, 0xA97F), (0xAC00, 0xD7A3), (0xD7B0, 0xD7FF)]
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


# 한자·가나·전각 기호 등(한국어 글꼴 안에서도 따로 떼어 둬요)
CJK = [(0x2E80, 0x312F), (0x3190, 0x33FF), (0x3400, 0x9FFF), (0xF900, 0xFAFF), (0xFE30, 0xFE4F), (0xFF00, 0xFFEF), (0x20000, 0x2FFFF)]


def is_cjk(c):
    o = ord(c)
    return any(a <= o <= b for a, b in CJK)


def is_hangul(c):
    o = ord(c)
    return any(a <= o <= b for a, b in HANGUL)


class LangText(HTMLParser):
    """문구를 언어별로 모아요. class="ko|en|ja|zh-hans|zh-hant" 안의 글자는 그 언어,
    data-…-ja 같은 속성도 그 언어, 나머지(주소, 언어 메뉴, 스크립트 등)는 'shared'."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []          # (tag, lang or None, serif)
        self.text = {k: set() for k in LANGS + ('shared', 'script')}
        # 명조(제목) 글꼴로 보이는 글자만 따로 모아요: h1·h2, .scene .sh, .call b, .host p.w, .clock
        self.serif = {k: set() for k in LANGS + ('shared', 'script')}
        self.cls_stack = []      # (tag, lang, serif, classes)

    def cur(self):
        for _, l, _s in reversed(self.stack):
            if l:
                return l
        return 'shared'

    def in_serif(self):
        return any(s for _, _, s in self.stack)

    def has_cls(self, c):
        return any(c in t[3] for t in self.cls_stack)

    def handle_starttag(self, tag, attrs):
        cls = ''
        for k, v in attrs:
            if k == 'class' and v:
                cls = v
        cl = cls.split()
        lang = next((t for t in cl if t in LANGS), None)
        for k, v in attrs:
            if not v:
                continue
            m = re.match(r'data-[a-z]+-(ko|en|ja|zh-hans|zh-hant)$', k)
            self.text[m.group(1) if m else (lang or self.cur())].update(v)
        anc = {c for _, _, _, cs in self.cls_stack for c in cs}
        serif = (tag in ('h1', 'h2') or 'sh' in cl or 'clock' in cl
                 or (tag == 'p' and 'w' in cl and 'host' in anc) or (tag == 'b' and 'call' in anc)
                 or 'qm-l' in anc)  # 빠른 메시지 버튼 글자는 시트 제목(h2, 명조)에도 쓰여요
        if tag not in VOID:
            self.stack.append((tag, lang, serif))
            self.cls_stack.append((tag, lang, serif, set(cl)))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                del self.cls_stack[i:]
                break

    def handle_data(self, data):
        # 스크립트 안 글자는 'script'로 따로 모아요: 어느 언어 화면에 보일지 미리 알 수 없어서(가게·역 이름 등),
        # 아래 한국어 글꼴 나누기에서는 '어느 화면에서나 보일 수 있는 한글' 쪽에 넣어요
        if any(t in ('script', 'style') for t, _, _ in self.stack):
            self.text['script'].update(data)
            return
        self.text[self.cur()].update(data)
        if self.in_serif():
            self.serif[self.cur()].update(data)


def fetch_sources():
    os.makedirs(SRC, exist_ok=True)
    # 오래된 User-Agent로 요청하면 구글이 나눠지지 않은 TTF 전체 파일 주소를 줘요
    req = urllib.request.Request('https://fonts.googleapis.com/css2?family=' + FAMILIES, headers={'User-Agent': 'Wget/1.0'})
    css = urllib.request.urlopen(req).read().decode()
    out = []
    for fam, w, url in re.findall(r"font-family: '([^']+)';\s*font-style: \w+;\s*font-weight: (\d+);.*?src: url\(([^)]+)\)", css, re.S):
        name = fam.replace(' ', '') + '-' + w
        path = os.path.join(SRC, name + '.ttf')
        if not os.path.exists(path):
            print('내려받기', name); urllib.request.urlretrieve(url, path)
        out.append((fam, int(w), name, path))
    return out


def collect():
    p = LangText()
    for page in PAGES:
        p.feed(open(os.path.join(ROOT, page), encoding='utf-8').read())
    # 스크립트가 넣는 명조 글자: '지금 필동은' 시계의 오전/오후
    p.serif['ko'].update('오전오후')
    collect.serif = p.serif
    base = set(chr(c) for c in range(0x20, 0x7F))            # 영문·숫자·기호 전부
    base |= set(chr(c) for c in range(0xA0, 0x100))          # 라틴 기본 확장(é 등)
    base |= set('‐‑–—‘’“”•·…※→←↑↓₩€¥℃°×÷')
    return p.text, base


def ranges(cps):
    """코드포인트 목록 → 'U+AC00-AC0F,U+B098' 꼴."""
    cps = sorted(set(cps)); out = []; i = 0
    while i < len(cps):
        j = i
        while j + 1 < len(cps) and cps[j + 1] == cps[j] + 1:
            j += 1
        out.append('U+%X' % cps[i] if i == j else 'U+%X-%X' % (cps[i], cps[j]))
        i = j + 1
    return ','.join(out)


def make(path, chars, dst):
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.name_IDs = ['*']
    f = subset.load_font(path, opt)
    sub = subset.Subsetter(opt); sub.populate(text=''.join(sorted(c for c in chars if c >= ' '))); sub.subset(f)
    subset.save_font(f, os.path.join(OUT, dst), opt)
    print(f'{dst:28s} {os.path.getsize(os.path.join(OUT, dst)) // 1024:4d} KB')


def face(fam, w, file, urange=None):
    ur = f';unicode-range:{urange}' if urange else ''
    return (f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:swap;'
            f'src:url(PREFIX{file}) format("woff2"){ur}}}')


def main():
    os.makedirs(OUT, exist_ok=True)
    text, base = collect()
    shared = text['shared']
    # 한국어 화면 밖(영어·일본어·중국어·공통)에서도 보이는 한글은 글꼴마다 따로 계산해요(아래)
    faces = []
    serif = collect.serif
    for fam, w, name, path in fetch_sources():
        lang = SCRIPT_LANG[name.split('-')[0][-2:]]
        # 명조 글꼴은 제목에만 써요: 제목에 나오는 글자만 남겨 크게 줄여요(2026.11.30~)
        is_serif = 'Serif' in name
        src_text = serif if is_serif else text
        if lang == 'ko' and not is_serif:
            # 한국어 본문 글꼴은 영어 화면의 본문 글꼴이기도 해요. 영어 손님이 한글·한자까지 받지 않게 넷으로 나눠요(2026.12.14~)
            #   NotoSansKR-400.woff2      영문·숫자·기호만 (영어 화면은 거의 이것만 받아요)
            #   NotoSansKR-400-hs.woff2   어느 언어 화면에서나 보일 수 있는 한글(주소, 가게·역 이름처럼 스크립트가 넣는 문구 포함)
            #   NotoSansKR-400-cjk.woff2  한자·가나·전각 기호
            #   NotoSansKR-400-ko.woff2   한국어 화면에서만 보이는 나머지 한글
            # 글자 모양은 같은 원본에서 떼어 낸 것이라 예전과 똑같고, unicode-range로 필요한 파일만 내려받아요.
            want = base | src_text['shared'] | src_text['ko'] | src_text['en'] | src_text['script']
            hs = {c for k in ('en', 'ja', 'zh-hans', 'zh-hant', 'shared', 'script') for c in src_text[k] if is_hangul(c)}
            latin = {c for c in want if not is_hangul(c) and not is_cjk(c)}
            cjk = {c for c in want if is_cjk(c)}
            ko_rest = {c for c in want if is_hangul(c)} - hs
            make(path, latin, name + '.woff2')
            make(path, hs, name + '-hs.woff2')
            make(path, cjk, name + '-cjk.woff2')
            make(path, ko_rest, name + '-ko.woff2')
            hr = ','.join('U+%X-%X' % r for r in HANGUL)
            cr = ','.join('U+%X-%X' % r for r in CJK)
            # 나중에 선언한 쪽이 먼저 쓰여요: 작은 공통 한글 파일이 맡는 글자는 큰 파일을 내려받지 않아요
            faces.append(face(fam, w, name + '-ko.woff2', hr))
            if hs:
                faces.append(face(fam, w, name + '-hs.woff2', ranges(ord(c) for c in hs)))
            faces.append(face(fam, w, name + '-cjk.woff2', cr))
            faces.append(face(fam, w, name + '.woff2', 'U+0-10FF,U+1200-2E7F,U+A000-A95F,U+A980-ABFF,U+D7A4-D7AF,U+E000-FE2F,U+FE50-FEFF,U+FFF0-1FFFF,U+30000-10FFFF'))
        elif lang == 'ko':
            # 한국어 글꼴은 한국어·영어 화면의 본문 글꼴이에요
            want = base | src_text['shared'] | src_text['ko'] | src_text['en'] | src_text['script']
            hangul_everywhere = {c for k in ('en', 'ja', 'zh-hans', 'zh-hant', 'shared') for c in src_text[k] if is_hangul(c)}
            main_set = {c for c in want if not is_hangul(c)} | hangul_everywhere
            ko_only = {c for c in want if is_hangul(c)} - hangul_everywhere
            make(path, main_set, name + '.woff2')
            make(path, ko_only, name + '-ko.woff2')
            hr = ','.join('U+%X-%X' % r for r in HANGUL)
            # 나중에 선언한 쪽이 먼저 쓰여요: 작은 공통 파일이 맡는 한글은 큰 파일을 내려받지 않아요
            faces.append(face(fam, w, name + '-ko.woff2', hr))
            non_hangul = 'U+0-10FF,U+1200-312F,U+3190-A95F,U+A980-ABFF,U+D7A4-D7AF,U+D800-10FFFF'
            # 다른 언어 화면에 보이는 한글이 하나도 없으면 범위 목록이 비어요: 끝에 쉼표만 붙으면 브라우저가 이 범위를 통째로 무시해요
            extra = ranges(ord(c) for c in hangul_everywhere)
            faces.append(face(fam, w, name + '.woff2', non_hangul + (',' + extra if extra else '')))
        else:
            make(path, base | src_text['shared'] | src_text['script'] | src_text[lang], name + '.woff2')
            faces.append(face(fam, w, name + '.woff2'))
    # 두 페이지의 @font-face 줄 바꾸기
    for page in PAGES:
        fp = os.path.join(ROOT, page)
        src = open(fp, encoding='utf-8').read()
        prefix = '../fonts/' if '/' in page else 'fonts/'
        block = '\n'.join(f.replace('PREFIX', prefix) for f in faces) + '\n'
        new, n = re.subn(r'(?:@font-face\{font-family:"Noto [^\n]*\n)+', lambda m: block, src, count=1)
        if not n:
            print('!! @font-face 줄을 찾지 못했어요:', page); continue
        open(fp, 'w', encoding='utf-8').write(new)
        print('@font-face 갱신:', page)


if __name__ == '__main__':
    sys.exit(main())
