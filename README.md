# Copen Haus – guest guide

Static site (no build step). Open `index.html` in a browser to preview.

## Pages
| URL | Page |
|---|---|
| `/` (`index.html`) | Guest guidebook (the main page guests get): house manual, trash & rules, getting here, food, pick-up & tours, info & emergency, Wi-Fi QR and host contacts. Korean, English, Japanese, Simplified Chinese and Traditional Chinese (`?lang=ko|en|ja|zh-CN|zh-TW`). Opens in `?lang=` if present; otherwise the language last picked with the language button on that phone; otherwise the phone's language (Korean → Korean, Japanese → Japanese, zh-CN/zh-SG/zh-Hans → Simplified, zh-TW/zh-HK/zh-MO/zh-Hant → Traditional, everything else → English). |
| `/brochure/` (`brochure/index.html`) | Short arrival guide in the same design as the guidebook: check-in & check-out (incl. 220V / plug type and supplies to bring), getting here, the 7 house rules, host contacts and emergency numbers. No links to the guidebook. Meant as quick info for guests before check-in. Korean, English, Japanese, Simplified and Traditional Chinese, with the same language button, `?lang=` codes, phone-language detection and remembered choice as the guidebook (the choice is shared between the two pages). Japanese/Chinese text reuses the guidebook's reviewed translations, and the walking map uses the same per-language images. Not linked from the guidebook. |

The language button on either page updates `?lang=` in the address, so a shared link or a reload keeps the language.
The guidebook's language button (globe icon, top right and in the sticky menu bar) opens a list: 한국어 / English / 日本語 / 简体中文 / 繁體中文. Simplified Chinese uses mainland wording, Traditional Chinese uses Taiwan wording. `?lang=zh-hans` / `zh-hant` / `zh-HK` also work; the address always shows `zh-CN` or `zh-TW`.

Appliance guides can be linked directly: `#heating`, `#washer`, `#dryer`, `#microwave`, `#induction`, `#tv`, `#power` (220V / plug type), `#amenities` (what’s in the house), `#trouble` (if something’s not working). Emergency calls 112 · 119 · 1330 are also on the host contact card (`#host`) and at the bottom of the quick-message sheet, so they are one tap away when contacting the host. Safety info (fire extinguisher, carbon monoxide alarm, breaker, first aid) is under emergency numbers at `#safety`. Frequently asked questions (11 short answers that jump to the right spot) are at `#faq`, right above the menu.

## First-time guest features
- "처음 오셨다면 이 순서로" steps (`#first`, top of Check-in & check-out): door, Wi-Fi, heating, trash & rules, and the check-out checklist. (The old "도착하셨나요?" shortcut in the welcome card was replaced by the stage picker below.)
- Stage picker (`#stage`, top of the welcome card, right under the hero photo, 2026.12.07): "지금 어떤 때인가요?" with 도착했어요 / 머무는 중 / 떠나는 날. The guest picks one and a short list of what they need first appears: arrived = get in (door first), Wi-Fi, heating, trash & rules; staying = using the house, places to eat, explore, if something's not working; leaving = check-out checklist, trash, message the host. Tapping the picked button again clears it. The pick is saved on that phone (`ch-stage`) only for the same Seoul date (`ch-stage-d`), so the next day it asks again. Markup: `data-st="arrive|stay|leave"` shows only for that stage, `data-st="0"` only before a pick.
- "지금 필동은" card (`#now`), right under the welcome card: Seoul time plus what matters right now (quiet hours, trash days, check-in, Monday/Sunday closures; the check-out reminder shows only when the guest picked "떠나는 날", not to everyone in the morning).
- The top-left "보는 법 / Tips" button opens short tips on using the guide.
- Top buttons (보는 법 · 전화 · 메시지 · 언어) always show a short label under the icon, on every screen width and language (2026.12.07). No more icon-only buttons on small phones.
- Tapping a diagram opens it full screen; on phones it opens at screen height so you can slide it sideways (wide maps start centered).
- Appliance grid at the top of the house manual; app download buttons open the App Store on iPhone and Google Play on Android.
- KakaoTalk/LINE in-app browsers get an "Open in browser" button.

## First-screen hero (2026.12.01)
The hero photo carries the most-used info, so guests don't have to scroll:
- Small line above the title: "서울 · 필동 / Pildong · Seoul" (was "Welcome", which repeated the welcome card).
- Two location chips: "명동 도보 10분" (jumps to `#explore`) and "충무로역 3번 출구" (jumps to `#getting`).
- Weather chip (`#wx`): Seoul temperature from Open-Meteo (free, no key; `api.open-meteo.com`). Cached 30 minutes per tab (`sessionStorage` `ch-wx`). If the call fails or takes over 6 seconds, the chip stays hidden.
- Wi-Fi card (`.hw`, one per floor with `data-fl`): shows "2층 Wi-Fi · Copen_Blue" with a password copy button once a floor is picked. Before a floor is picked (`.hw0`, `data-fl="0"`) it shows the shared password `Copen_0077` with a copy button right away, plus GF·1F·2F·3F buttons in the same card ("Wi-Fi 이름은 층마다 달라요"); picking one swaps in that floor's network name. If a floor's Wi-Fi changes, update it here **and** in the Wi-Fi card.
- The hero grows with its content and always keeps at least 120px of photo above the text.
- Welcome card, under the intro (2026.12.14): three tiles with big numbers, 체크인 15:00 · 체크아웃 11:00 · 조용한 시간 22:00 (until 8 AM). Check-in/out tiles jump to `#basics`, quiet hours to `#rules`. This replaced the old one-line check-in/out text. If a time changes, update it here **and** in `#basics`, the house rules, and the "지금 필동은" card script.

## Explore: events now & one-train subway map (2026.12.14)
Both live in "둘러보기" (`#explore`) and are drawn from two plain lists in a small `<script>` at the end of that section (search for `CH_EVENTS` / `CH_METRO`). To update them, edit only those lists; the drawing code in the main script doesn't need changes.
- **지금 서울에서 열리는 행사** (`#season`, top of Explore): one entry per event with `from`, `to` (Seoul dates `YYYY-MM-DD`, shown through the `to` day), optional `show` (from that day it appears as "곧 열려요"; default 14 days before `from`), `map` (search name for Naver/Google Maps) and `title` / `where` / `info` in 5 languages. Cards show "진행 중" or "곧 열려요"; past events hide by themselves and the whole block hides when nothing is on. Current entries come from the Seoul city 2026 Seoul Winter Festival guide and the Seoul Plaza website.
- **지하철로 한 번에** (`#metro`, end of Explore): Lines 4 and 3 from Chungmuro, drawn top to bottom in list order. Each stop has `n` (stops from Chungmuro), `st` (station name) and `what` (what's there); `here:true` is the Chungmuro row, `gap` is a small row of skipped station names. A whole line can be added with its own `color`.
- New kanji/hanzi in either list? Run `tools/build_fonts.py` once.
- Visit stats: both count as screens like the other sections (`section/season`, `section/metro`), and their map buttons count as `map/naver/<name>` like other places.

## Floor picker (GF · 1F · 2F · 3F)
Wi-Fi and the washer/dryer differ by unit. The welcome card asks "몇 층에 묵으세요?" once; the Wi-Fi card and the washer/dryer cards have the same GF·1F·2F·3F buttons, and all of them stay in sync. The pick is remembered on that phone (`ch-floor`, with the time it was saved in `ch-floor-t`) and can be changed anytime. After 14 days the saved pick is dropped and the page asks again, so a returning guest on another floor doesn't see the old Wi-Fi. `?floor=gf|1|2|3` opens the page on that floor (handy for per-unit links); `1F`, `2F`, `3F` work too, in any letter case. Old `?floor=b1` links and a saved `b1` pick are read as GF.
- Before a floor is picked, floor-specific info is hidden: no Wi-Fi password or QR, and the laundry cards ask the guest to pick a floor.
- Markup: anything with `data-fl` shows only for the listed floors (`0` = not picked yet, e.g. `data-fl="gf 2 3"`). `<span data-floor-name>` is filled with the floor name in the current language.
- Wi-Fi (password `Copen_0077` on every floor; the copy button copies only the password): GF `Copen_Beige` (`qr-gf.png`), 1F `Copen_Green` (`qr.png`), 2F `Copen_Blue` (`qr-2f.png`), 3F `Copen_Pink` (`qr-3f.png`).
- Washer/dryer: only 1F (Samsung) has a guide. GF, 2F and 3F show "guide coming soon" + contact the host. To add a floor's guide, copy the `data-fl="1"` block next to it, set its `data-fl`, and drop that floor from the `data-fl="gf 2 3"` placeholder.

## Floor names & approximate prices (2026.12.08)
- Under every GF·1F·2F·3F picker (hero Wi-Fi card and `#floor`) one line explains the floor names in all 5 languages: the street-level entrance is 1F, GF is one floor below (`.fl-gf`). It doesn't describe the way down to GF, because that isn't confirmed yet.
- Pick-up and tour prices (and the airport bus fare) show a rough amount in the guest's currency under the won price: English `≈ US$`, Japanese `約◯円`, Simplified `约◯元`, Traditional `約NT$◯` (`small.fx`; hidden in Korean), with a note under each table. Rates are fixed (2026-12-08: US$1 ≈ ₩1,314, ¥100 ≈ ₩819, 1元 ≈ ₩197, NT$1 ≈ ₩40). When a price or the rate changes, update the `.fx` amounts and the notes together.

## Read-only text (copy protection)
The guidebook blocks easy copying: text can't be selected, and the right-click / long-press menu, copy & cut, and dragging or saving images are turned off (a small `<style>` + `<script>` at the top of `index.html`). Exceptions that keep working: every `data-copy` button (Wi-Fi password, address, Kakao/LINE/WhatsApp IDs), the "couldn't copy" fallback text in `#toast`, phone and map links, and checkboxes/inputs. Screen readers and keyboard Tab are unaffected. This only stops casual copying: developer tools, view-source, screenshots and reader mode still work.

## Files
| File | Used for |
|---|---|
| `index.html` | Guidebook page (all CSS/JS inline) |
| `brochure/index.html` | Arrival brochure page (all CSS/JS inline) |
| `img/` | Guidebook diagrams and building photos (from the printed 1F guidebook); `img/en/`, `img/ja/`, `img/zh-hans/` and `img/zh-hant/` hold the same diagrams relettered in English, Japanese, Simplified and Traditional Chinese |
| `hero.jpg` | Hero photo (fallback; phones get `img/hero-480/720/960.avif` or `.webp` through `<picture>`) |
| `qr.png`, `qr-gf.png`, `qr-2f.png`, `qr-3f.png` | Wi-Fi QR codes per floor (1F, GF, 2F, 3F) |
| `og.jpg` | Link preview image (KakaoTalk, LINE, etc.) |
| `favicon.png`, `apple-touch-icon.png` | Browser tab / home-screen icons |
| `.nojekyll` | Tells GitHub Pages to serve files as-is |

## Images (WebP / AVIF)
The pages load lightweight copies of the images: diagrams in `img/` as lossless WebP (same sharpness as the PNG, about a third of the size), photos as WebP, and the hero photo as AVIF/WebP in three widths (480 · 720 · 960px). The original PNG/JPG files stay in `img/` as the source (the diagram scripts and the PDF use them). Where a WebP wouldn't be at least 10% smaller, the page keeps using the original.
After replacing an image in `img/` or `hero.jpg`, run `pip install pillow && python3 tools/build_images.py`. It rebuilds the WebP/AVIF files and points both pages at the right file names.

## Publish on GitHub Pages
1. Upload all files to the repository root.
2. Settings → Pages → Source: *Deploy from a branch* → Branch `main` / `(root)` → Save.
3. Link previews use `https://ywy9102-bot.github.io/CopenHaus/og.jpg` (set in the `og:image` line of both pages).

## Fonts (self-hosted)
Fonts live in `fonts/` (Noto Sans/Serif KR·JP·SC·TC, OFL license) so the page opens right away even where Google Fonts is blocked
(e.g. China roaming). Each file keeps only the characters its language needs: the Japanese/Chinese fonts hold that language's text plus text shown in every language (address, language menu). The Korean fonts are split in two with `unicode-range`: `NotoSansKR-400.woff2` (Latin + Hangul shown in every language) and `NotoSansKR-400-ko.woff2` (Hangul used only on the Korean page), so English/Japanese/Chinese visitors skip the second file. The serif fonts (used only for headings, the "지금 필동은" clock, emergency numbers and the host card title) keep only the characters that appear in those spots, so they're 18–42 KB instead of 130–215 KB. If a new heading shows a character in the phone's default font, re-run the script. The script also rewrites the `@font-face` lines in both pages, so don't edit those by hand. After adding text with **new characters**, run
`pip install fonttools brotli && python3 tools/build_fonts.py` and commit `fonts/`. If you forget, nothing breaks: only the new characters show in the phone's default font.

## Before sharing publicly
The page contains the host's phone number, Wi-Fi password and the house address.
Both pages have `<meta name="robots" content="noindex,nofollow,noarchive">` so search engines skip them,
but anyone with the link can read them. Remove that meta tag if you want the pages to be searchable.

## Adding a language
The guidebook is built so a new language is mostly translation work (Chinese was added this way, as `zh-hans` / `zh-hant`):
1. `index.html` head script: add the code to `CH_LANGS`. For the font, add the family to `FAMILIES` in `tools/build_fonts.py`, run it, and add matching `@font-face` lines at the top of both pages.
2. CSS: add `html:not([data-lang=xx]) .xx` to the hide rule, plus a font/line-break block like the `html[lang=ja]` / `html[lang|=zh]` ones.
3. Text: next to every `class="ja"` element add a `class="xx"` one; next to every `data-label-ja` / `data-toast-ja` / `data-alt-ja` add `data-label-xx` etc. Anything missing falls back to English.
4. Script: add a row to the `LANG` table (tab title, "switched" message, screen-reader text), and the strings in the "지금 필동" card, copy-failed and in-app messages.
5. Language list (`#langmenu`) and the language button labels: one more row / span each.

## Icons, spacing and colors (code tidy-up, 2026.11.30)
- Icons used many times (map pin, copy, arrows, phone, chat, search, external link, check) are written once in the hidden icon set right after `<body>` (`<g id="i1">` …) and reused with `<svg …><use href="#i1"/></svg>`. Color and stroke still come from the outer `<svg>`. A new icon can simply be drawn inline.
- Spacing that used to be `style="margin-top:…"` is now a small class: `mt6 mt8 mt10 mt12 mt14 mt16 mb8 mb12` (plus `ink`, `smt70`). They win over other rules the same way the old inline style did.
- Colors that were typed directly in the CSS are now tokens on `:root`: `--on-photo`, `--on-photo-eb`, `--fig-bg`, `--fig-btn`, `--warn-ink`, `--dot-ok`, `--dot-no` (dark mode values sit in the dark `:root` block).
- Very narrow screens (under 300px, e.g. a phone zoomed in a lot): long no-wrap phrases may wrap, buttons get smaller side padding, and the pick-up price table scrolls sideways inside itself, so the page never scrolls sideways.

## Visit stats (GoatCounter, 2026.12.08)
The guidebook (`index.html` only, not the brochure) counts visits with [GoatCounter](https://www.goatcounter.com): no cookies, no personal data, nothing shown on the page. Only the host sees the numbers by signing in at `https://copenhaus.goatcounter.com` (the site code is the `CODE` line at the bottom of `index.html`).
The counter script loads after the page has finished loading, so it doesn't slow the page; where it is blocked, nothing happens.
Each record is named `language/kind/name`, with a Korean title in the dashboard:
- page view: `/ko`, `/en`, `/ja`, `/zh-hans`, `/zh-hant`
- `section/<id>`: a section that stayed in the middle of the screen for 1.5 s
- `menu/<id>`, `tab/<id>`, `jump/<id>`: moving to a section from the full menu, the top tabs, or another shortcut button
- `open/<id>`: an appliance or FAQ item opened (washer, heating …); `dialog/<id>`: a sheet opened (menu, quick message, phrase card)
- `copy/wifi|address`, `call/host|112|119…`, `msg/whatsapp|line|kakao`, `map/naver|google/<place>`, `stage/arrive|stay|leave`, `floor/<floor>`, `lang/<from>-to-<to>`
Each record counts once per visit. In the dashboard search, `tab/eat` shows all languages together and `ja/` shows one language.
To stop counting your own phone, open the guidebook once with `#toggle-goatcounter` at the end of the address. Visits from `localhost` are never counted.

## Last-updated date
The guidebook footer shows `최종 업데이트 / Last updated YYYY.MM.DD` (`<p id="updated">`, near the end of `index.html`).
Update the `<time datetime>` and its text with **every** change to the guidebook, however small.
