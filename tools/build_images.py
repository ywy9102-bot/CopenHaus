#!/usr/bin/env python3
"""가이드북·브로슈어 그림을 가벼운 WebP/AVIF로 만들어 두는 스크립트 (2026.11.30~).

왜: 공항 와이파이·로밍처럼 느린 망에서도 첫 화면과 약도가 빨리 뜨게 하려고요.
- img/ 아래 그림(PNG)은 무손실 WebP로 바꿔요. 글자·선이 PNG와 똑같이 또렷하고 용량은 약 1/3이에요.
- img/ 아래 사진(JPG)은 화질 82 WebP로 바꿔요.
- 10% 넘게 줄지 않는 파일은 WebP를 만들지 않고 원본을 그대로 써요.
- 두 페이지(index.html, brochure/index.html)가 가리키는 img/ 파일 이름도 이 스크립트가 맞춰 줘요
  (WebP가 있으면 .webp, 없으면 원본).
- 첫 화면 사진(hero.jpg)은 폰 크기별(480·720·960px)로 AVIF와 WebP를 만들어요.
  페이지는 <picture>로 휴대폰이 읽을 수 있는 가장 가벼운 파일을 골라 받아요(못 읽으면 hero.jpg).
원본 PNG·JPG는 그대로 둬요(그림 만드는 스크립트와 PDF가 원본을 써요).

언제 다시 돌리나: img/ 아래 그림이나 hero.jpg를 새로 바꿨을 때.
쓰는 법 (저장소 맨 위에서):
    pip install pillow
    python3 tools/build_images.py
"""
import pathlib, re
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
HERO_WIDTHS = (480, 720, 960)


def kb(p):
    return p.stat().st_size // 1024


def to_webp(src):
    dst = src.with_suffix('.webp')
    im = Image.open(src)
    if src.suffix == '.png':
        im = im.convert('RGBA' if 'A' in im.getbands() or im.mode == 'P' else 'RGB')
        im.save(dst, 'WEBP', lossless=True, method=6)
    else:
        im.convert('RGB').save(dst, 'WEBP', quality=82, method=6)
    if dst.stat().st_size > src.stat().st_size * 0.9:
        # 이미 충분히 가벼운 사진은 원본을 그대로 써요(페이지도 원본을 가리켜요)
        dst.unlink()
        print(f'{str(src.relative_to(ROOT)):32s} {kb(src):4d} KB (원본 유지)')
        return
    print(f'{str(src.relative_to(ROOT)):32s} {kb(src):4d} KB → {kb(dst):4d} KB')


def hero():
    im = Image.open(ROOT / 'hero.jpg').convert('RGB')
    w0, h0 = im.size
    for w in HERO_WIDTHS:
        r = im if w == w0 else im.resize((w, round(h0 * w / w0)), Image.LANCZOS)
        a = ROOT / 'img' / f'hero-{w}.avif'
        b = ROOT / 'img' / f'hero-{w}.webp'
        r.save(a, 'AVIF', quality=55, speed=4)
        r.save(b, 'WEBP', quality=78, method=6)
        print(f'hero {w}px  AVIF {kb(a):4d} KB · WebP {kb(b):4d} KB')


def relink():
    """페이지 속 img/… 경로를 WebP가 있으면 .webp로, 없으면 원본(.png/.jpg)으로 맞춰요."""
    for page in ('index.html', 'brochure/index.html'):
        fp = ROOT / page
        base = fp.parent
        s = fp.read_text(encoding='utf-8')

        def pick(m):
            path = m.group(1)
            stem = path.rsplit('.', 1)[0]
            if stem.split('/')[-1].startswith('hero-'):
                return m.group(0)
            if (base / (stem + '.webp')).exists():
                return stem + '.webp'
            for ext in ('.png', '.jpg'):
                if (base / (stem + ext)).exists():
                    return stem + ext
            return m.group(0)
        new = re.sub(r'((?:\.\./)?img/[\w/-]+\.(?:png|jpg|webp))', pick, s)
        if new != s:
            fp.write_text(new, encoding='utf-8')
            print('경로 갱신:', page)


def main():
    for p in sorted((ROOT / 'img').rglob('*')):
        if p.suffix in ('.png', '.jpg') and not p.name.startswith('hero-'):
            to_webp(p)
    hero()
    relink()


if __name__ == '__main__':
    main()
