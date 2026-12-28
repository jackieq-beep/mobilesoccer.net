# mobilesoccer.net

Mobile Soccer Media's brand-partnerships site, served by GitHub Pages at www.mobilesoccer.net (see `CNAME`). Anything merged into `main` goes live.

## Languages
English at the root, plus `/ja/` Japanese, `/zh/` Simplified Chinese, `/es/` Spanish (Latin America), `/pt/` Portuguese (Brazil) and `/ar/` Arabic (right to left). Each page links to its other-language versions with `hreflang`, and `sitemap.xml` lists them all. The privacy policy is English only.

## Pages
`index.html` (Home), `games.html`, `advertising.html`, `partnerships.html` in each language folder, plus `privacy.html` and `404.html`.

## Editing
The pages are generated. Don't edit the HTML by hand:
- English text and layout: `_build/canvas/*.dc.html` (the Broadcast design; the same four pages are the "B" artboards on the "Mobile Soccer Media site: three new directions" design canvas in Claude). Layout is fluid and written inline; classes such as `hdr`, `nav-links`, `hero`, `band`, `foot` and `ab` are set in these files.
- Translations: `_build/tr.py`
- Styles: `assets/css/site.css` (inlined into every page at build time)

Then run `python3 _build/build.py` (Python 3 with Pillow) and commit the result. `_build/` is not published.

## Speed
Fonts are self-hosted subsets (`assets/fonts`, SIL Open Font License), pictures are WebP with phone-sized `-800` versions, the stylesheet is inlined, and only the hero picture loads up front.

## Analytics
Paste the GA4 Measurement ID into `assets/js/analytics.js`. It only runs after a visitor accepts cookies.
