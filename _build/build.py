"""Build mobilesoccer.net in six languages from the design canvas files.

Run:  python3 _build/build.py   (needs Python 3 with Pillow)
Edit text in _build/canvas/*.dc.html (English) and _build/tr.py (translations),
styles in assets/css/site.css, then run the build and commit the generated pages.
"""
import re, json, os, html
from images import M
import tr

HERE = os.path.dirname(os.path.abspath(__file__))
MS = os.path.join(HERE, 'canvas')
OUT = os.path.dirname(HERE)
SITE = 'https://www.mobilesoccer.net'
IMG = {k: '/assets/images/' + v[1] for k, v in M.items()}
SMALL = {n for n in os.listdir(OUT + '/assets/images') if n.endswith('-800.webp')}

LANGS = {  # code: (folder prefix, html lang / hreflang, og locale, dir, short label, full name)
    'en': ('/', 'en', 'en_US', 'ltr', 'EN', 'English'),
    'ja': ('/ja/', 'ja', 'ja_JP', 'ltr', '日本語', '日本語'),
    'zh': ('/zh/', 'zh-Hans', 'zh_CN', 'ltr', '中文', '简体中文'),
    'es': ('/es/', 'es', 'es_LA', 'ltr', 'ES', 'Español'),
    'pt': ('/pt/', 'pt-BR', 'pt_BR', 'ltr', 'PT', 'Português'),
    'ar': ('/ar/', 'ar', 'ar_AR', 'rtl', 'عربي', 'العربية'),
}
PAGES = [  # file, source, title, description
    ('index.html', 'StyleO.dc.html',
     'Mobile Soccer Media | In-game advertising in football games',
     'Connect with 50 million monthly active players through in-game media, sponsorships and brand partnerships in Football League 2027.'),
    ('games.html', 'OurGames.dc.html', 'Our games | Mobile Soccer Media',
     'Football League 2027: the mobile football game where brands appear on the boards, the kits, the stadiums and the trophies. In-game advertising in FL27.'),
    ('advertising.html', 'Advertising.dc.html', 'Advertising | Mobile Soccer Media',
     'In-game media, sponsorships and brand experiences built into mobile football games by the studio that makes them, in a brand-safe environment.'),
    ('partnerships.html', 'Partnerships.dc.html', 'Partnerships | Mobile Soccer Media',
     'Work directly with the teams behind our games: always-on stadium naming, kit and career sponsorships, branded game modes and category exclusivity.'),
]
NAV = {'Our Games': 'games.html', 'Advertising': 'advertising.html', 'Partnerships': 'partnerships.html',
       'Contact': '#contact', 'Privacy': '/privacy.html'}


def url(lang, fname):
    p = LANGS[lang][0]
    return p if fname == 'index.html' else p + fname


FONT_VARS = [
    (r"font-family: 'Barlow Condensed', sans-serif", 'font-family: var(--fh)'),
    (r'font-family: Barlow, sans-serif', 'font-family: var(--fb)'),
]


def intrinsic(src):
    path = OUT + src
    if path.endswith('.svg'):
        t = open(path).read(2000)
        vb = re.search(r'viewBox="([-\d.\s]+)"', t)
        if vb:
            x, y, w, h = map(float, vb.group(1).split())
            return round(w), round(h)
        return 100, 100
    from PIL import Image
    return Image.open(path).size


def css():
    t = open(OUT + '/assets/css/site.css').read()
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
    t = re.sub(r'\s+', ' ', t)
    t = re.sub(r'\s*([{};])\s*', r'\1', t)
    return t.replace(';}', '}').strip()


def convert(src):
    """Design canvas file -> English page body: root paths, fonts as variables, picture sizes."""
    s = open(os.path.join(MS, src)).read()
    body = s.split('</helmet>', 1)[1].split('</x-dc>', 1)[0].strip()
    for k, v in IMG.items():
        body = body.replace('/_blob/' + k, v)
    assert '/_blob/' not in body, src
    for a, b in FONT_VARS:
        body = body.replace(a, b)
    # `inset: 0` is not understood by older Safari: spell it out
    body = body.replace('inset: 0', 'top: 0; right: 0; bottom: 0; left: 0')
    body = re.sub(r'^<div style="background: #1A1040;[^"]*">', '<main class="page" id="main">', body)
    assert body.startswith('<main'), src
    body = body[:body.rfind('</div>')] + '</main>'
    n = [0]

    def img(m):
        tag = m.group(0)
        n[0] += 1
        src_ = re.search(r'src="([^"]+)"', tag).group(1)
        style = re.search(r'style="([^"]*)"', tag).group(1)
        iw, ih = intrinsic(src_)
        hm = re.search(r'(?:^|; )height: (\d+)px', style)
        if hm and 'width: auto' in style:
            iw, ih = round(int(hm.group(1)) * iw / ih), int(hm.group(1))
        extra = ' width="%d" height="%d"' % (iw, ih)
        small = os.path.basename(src_).replace('.webp', '-800.webp')
        if small in SMALL:
            from PIL import Image
            big_w = Image.open(OUT + src_).width
            full = 'position: absolute' in style or 'aspect-ratio: 16 / 7' in style
            sizes = '100vw' if full else '(max-width: 700px) 100vw, 600px'
            extra += ' srcset="%s 800w, %s %dw" sizes="%s"' % (src_.replace('.webp', '-800.webp'), src_, big_w, sizes)
        tag = tag[:-1] + extra + '>'
        # the hero picture loads first; everything else waits until it is near the screen
        if n[0] == 1:
            return tag.replace('<img ', '<img fetchpriority="high" ', 1)
        if n[0] == 2:
            return tag
        return tag.replace('<img ', '<img loading="lazy" decoding="async" ', 1)
    return re.sub(r'<img [^>]*>', img, body)


def accent(body, lang):
    """Colour the closing words of each page's main heading (tr.ACCENT lists them per language)."""
    i = (['en'] + tr.LANGS).index(lang)

    def h1(m):
        text = m.group(2)
        for row in tr.ACCENT:
            a = row[i]
            if lang == 'zh':
                a = a.replace('你', '您')
            if text.endswith(a):
                return '%s%s<span style="display: inline-block; text-wrap: balance; color: #5CF2C1">%s</span>%s' % (m.group(1), text[:-len(a)], a, m.group(3))
        return m.group(0)
    return re.sub(r'(<h1[^>]*>)([^<]+)(</h1>)', h1, body)


def localize(body, lang, fname):
    pre = LANGS[lang][0]
    t = tr.table(lang) if lang != 'en' else {}

    # links between pages
    def link(m):
        st, label = m.group(1) or '', m.group(2)
        cur = ' aria-current="page"' if '5CF2C1' in st else ''
        href = NAV[label]
        if not href.startswith(('#', '/')):
            href = url(lang, href)
        hl = ' hreflang="en"' if label == 'Privacy' and lang != 'en' else ''
        return '<a href="%s"%s%s%s>%s</a>' % (href, hl, st, cur, label)
    body = re.sub(r'<span( style="[^"]*")?>(Our Games|Advertising|Partnerships|Contact|Privacy)</span>', link, body)
    body = body.replace('href="advertising.html"', 'href="%s"' % url(lang, 'advertising.html'))
    body = body.replace('href="index.html"', 'href="%s"' % url(lang, 'index.html'))
    # language menu at the end of the main menu
    items = ''.join('<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (
        url(k, fname), v[1], v[1], ' aria-current="true"' if k == lang else '', v[5]) for k, v in LANGS.items())
    menu = ('<details class="lang"><summary aria-label="Language: %s">' % LANGS[lang][4] + '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c2.6 2.8 3.9 6 3.9 9.5s-1.3 6.7-3.9 9.5c-2.6-2.8-3.9-6-3.9-9.5s1.3-6.7 3.9-9.5z"/></svg>%s</summary>'
            '<div class="lang-menu">%s</div></details>') % (LANGS[lang][4], items)
    body = re.sub(r'(<div class="nav-links"[^>]*>.*?)(</div>)', lambda m: m.group(1) + menu + m.group(2), body, count=1, flags=re.S)
    if lang == 'en':
        return accent(body, 'en')

    # translate text between tags and alt / aria-label text
    def text(m):
        raw = m.group(1)
        k = raw.strip()
        if k in t:
            return '>' + raw.replace(k, t[k]) + '<'
        return m.group(0)
    body = re.sub(r'>([^<>]+)<', text, body)
    body = re.sub(r'(alt|aria-label)="([^"]+)"', lambda m: '%s="%s"' % (m.group(1), t.get(m.group(2), m.group(2))), body)
    if lang == 'ar':  # keep figures such as +8 and 150+ the right way round in right-to-left text
        body = re.sub(r'>([+\-]?\d[\d.,]*[%+KM]?)<', r'><bdi dir="ltr">\1</bdi><', body)
    return accent(body, lang)


def head(lang, fname, title, desc, body_extra=''):
    code, og, d = LANGS[lang][1], LANGS[lang][2], LANGS[lang][3]
    t = tr.table(lang) if lang != 'en' else {}
    title, desc = t.get(title, title), t.get(desc, desc)
    canon = SITE + url(lang, fname)
    alts = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">\n' % (v[1], SITE, url(k, fname)) for k, v in LANGS.items())
    alts += '<link rel="alternate" hreflang="x-default" href="%s%s">\n' % (SITE, url('en', fname))
    ogalt = ''.join('<meta property="og:locale:alternate" content="%s">\n' % v[2] for k, v in LANGS.items() if k != lang)
    pre = ['barlow-condensed-latin-700-normal.woff2', 'barlow-latin-400-normal.woff2']
    if lang == 'ar':
        pre = ['noto-kufi-arabic-arabic-600-normal.woff2', 'noto-kufi-arabic-arabic-400-normal.woff2']
    preload = ''.join('<link rel="preload" href="/assets/fonts/%s" as="font" type="font/woff2" crossorigin>\n' % f for f in pre)
    if fname == 'index.html':
        preload += '<link rel="preload" as="image" href="/assets/images/goal-celebration-pitchside-boards.webp" imagesrcset="/assets/images/goal-celebration-pitchside-boards-800.webp 800w, /assets/images/goal-celebration-pitchside-boards.webp 1920w" imagesizes="100vw" fetchpriority="high">\n'
    # Structured data on every page: who we are, what the site is, what this page is, and
    # (on the games page) Football League 2027 as a product of the organization.
    org = {"@type": "Organization", "@id": SITE + "/#org", "name": "Mobile Soccer Media", "alternateName": ["Mobile Soccer", "Mobile Soccer Pte. Ltd."],
           "legalName": "Mobile Soccer Pte. Ltd.", "description": "In-game advertising, sponsorships and brand partnerships inside Football League 2027, Mobile Soccer's own mobile football game.",
           "url": SITE + "/", "logo": SITE + "/assets/images/mobile-soccer-logo.png",
           "email": "jqiang@mobilesoccer.net", "areaServed": "Worldwide",
           "knowsAbout": ["in-game advertising", "mobile game sponsorship", "brand partnerships", "football games", "pitchside advertising", "kit sponsorship", "stadium naming"],
           "address": {"@type": "PostalAddress", "streetAddress": "1232 Venture Drive #11-31, Vision Exchange",
                       "addressLocality": "Singapore", "postalCode": "608526", "addressCountry": "SG"},
           "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "email": "jqiang@mobilesoccer.net", "availableLanguage": ["English", "Japanese", "Chinese", "Spanish", "Portuguese", "Arabic"]},
           "sameAs": ["https://www.footballleaguegame.com"]}
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + LANGS[lang][0]}]
    if fname != 'index.html':
        crumbs.append({"@type": "ListItem", "position": 2, "name": title.split(' | ')[0], "item": canon})
    graph = [org,
             {"@type": "WebSite", "@id": SITE + "/#website", "name": "Mobile Soccer Media", "url": SITE + "/",
              "inLanguage": [v[1] for v in LANGS.values()], "publisher": {"@id": SITE + "/#org"}},
             {"@type": "WebPage", "@id": canon, "url": canon, "name": title, "description": desc, "inLanguage": code,
              "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#org"},
              "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": crumbs}}]
    if fname == 'games.html':
        graph.append({"@type": "VideoGame", "name": "Football League 2027", "alternateName": "FL27",
                      "url": "https://www.footballleaguegame.com/", "genre": "Sports",
                      "applicationCategory": "GameApplication", "operatingSystem": "Android, iOS",
                      "publisher": {"@id": SITE + "/#org"}})
    if fname in ('advertising.html', 'partnerships.html'):
        graph.append({"@type": "Service", "name": "In-game advertising and brand partnerships in mobile football games", "serviceType": "In-game advertising",
                      "provider": {"@id": SITE + "/#org"}, "areaServed": "Worldwide", "url": canon,
                      "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Formats", "itemListElement": [
                          {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}} for n in
                          ["Pitchside boards", "Stadium screens", "Match sponsorship", "Player of the Match sponsorship", "Sponsored kits", "Stadium naming", "Career sponsorship", "Branded game mode", "Banners, interstitials and rewarded video"]]}})
    ld = '<script type="application/ld+json">%s</script>\n' % json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="{code}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title, quote=False)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
{alts}<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#1A1040">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/images/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Mobile Soccer Media">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="{og}">
{ogalt}<meta property="og:image" content="{SITE}/assets/images/og-mobile-soccer-media.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{preload}<style>{css()}</style>
<script src="/assets/js/analytics.js" async></script>
{ld}</head>
<body>
<a class="skip" href="#main">{t.get("Skip to content", "Skip to content")}</a>
'''


def tail(lang):
    t = tr.table(lang) if lang != 'en' else {}
    g = lambda s: t.get(s, s)
    return f'''
<div class="cookies" role="dialog" aria-live="polite" aria-label="Cookies" hidden data-cookies>
<p>{g("We'd like to use analytics cookies to see how visitors use this site, so we can improve it. They're only set if you accept.")} <a href="/privacy.html">{g("Privacy policy")}</a></p>
<div class="cookie-btns"><button type="button" data-consent="granted">{g("Accept")}</button><button type="button" data-consent="denied">{g("Decline")}</button></div>
</div>
<script src="/assets/js/site.js" defer></script>
</body>
</html>
'''


def write(lang, fname, content):
    d = OUT + LANGS[lang][0]
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, fname), 'w').write(content)


def build_pages():
    for fname, src, title, desc in PAGES:
        en = convert(src)
        for lang in LANGS:
            body = localize(en, lang, fname)
            if lang != 'en':
                body = body.replace('aria-label="Language:', 'aria-label="%s:' % tr.table(lang)['Language'])
            write(lang, fname, head(lang, fname, title, desc) + body + tail(lang))


def build_privacy():
    old = open(os.path.join(HERE, 'privacy-source.html')).read()
    main = re.search(r'<main[^>]*>(.*?)</main>', old, re.S).group(1)
    main = re.sub(r'\s*<p style="margin-top:48px">.*?</p>', '', main, flags=re.S)
    g = localize(convert('OurGames.dc.html'), 'en', 'index.html')
    hdr = re.search(r'<div class="hdr".*?</details></div>\n</div>\n', g, re.S).group(0)
    hdr = hdr.replace(' style="color: #5CF2C1" aria-current="page"', ' style="color: #FFFFFF"')
    foot = re.search(r'<div class="foot".*?\n</div>\n', g, re.S).group(0)
    hdr = hdr.replace('href="#contact"', 'href="mailto:jqiang@mobilesoccer.net"')
    foot = foot.replace('href="#contact"', 'href="mailto:jqiang@mobilesoccer.net"')
    foot = foot.replace('<a href="/privacy.html">Privacy</a>', '<a href="/privacy.html" aria-current="page">Privacy</a>')
    body = ('<main class="page" id="main">\n' + hdr +
            '<div class="legal" style="padding: 40px max(5%, calc(50% - 590px)) 80px"><div style="max-width: 760px">' + main +
            '<p><a href="#" data-cookie-settings>Cookie settings</a></p></div></div>\n' + foot + '</main>')
    h = head('en', 'privacy.html', 'Privacy policy | Mobile Soccer Media',
             'Privacy policy for Mobile Soccer Media. Learn how we collect, use, and protect personal information.')
    # the privacy policy is English only
    h = re.sub(r'<link rel="alternate" hreflang="(?!en"|x-default)[^>]*>\n', '', h)
    h = re.sub(r'<meta property="og:locale:alternate"[^>]*>\n', '', h)
    write('en', 'privacy.html', h + body + tail('en'))


def build_404():
    g = localize(convert('OurGames.dc.html'), 'en', 'index.html')
    hdr = re.search(r'<div class="hdr".*?</details></div>\n</div>\n', g, re.S).group(0)
    hdr = hdr.replace(' style="color: #5CF2C1" aria-current="page"', ' style="color: #FFFFFF"').replace('href="#contact"', 'href="mailto:jqiang@mobilesoccer.net"')
    links = ''.join('<a class="ab" href="%s" hreflang="%s" lang="%s" style="color: #FFFFFF; text-decoration: none; font-family: var(--fh); font-weight: 600; font-size: 22px">%s</a>' % (
        v[0], v[1], v[1], v[5]) for k, v in LANGS.items())
    body = ('<main class="page" id="main">\n' + hdr +
            '<div style="padding: 80px max(5%, calc(50% - 590px)) 120px; display: flex; flex-direction: column; gap: 20px">'
            '<p style="margin: 0; align-self: flex-start; background: #FF7A3D; color: #1A1040; padding: 6px 12px; font-family: var(--fh); font-weight: 600; font-size: 18px">404</p>'
            '<h1 style="margin: 0; font-family: var(--fh); font-weight: 700; font-size: clamp(40px, 6vw, 72px); line-height: 1">Offside. This page isn&#8217;t here.</h1>'
            '<p style="margin: 0; color: #DCD6F5">Head back to the home page in your language:</p>'
            '<div style="display: flex; flex-wrap: wrap; gap: 12px 28px">' + links + '</div></div>\n</main>')
    h = head('en', '404.html', 'Page not found | Mobile Soccer Media', 'This page could not be found.')
    h = re.sub(r'<link rel="(canonical|alternate)"[^>]*>\n', '', h).replace('index,follow', 'noindex')
    write('en', '404.html', h + body + tail('en'))


def build_sitemap():
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for fname, *_ in PAGES:
        for lang in LANGS:
            rows.append('  <url>\n    <loc>%s%s</loc>\n    <lastmod>2026-12-03</lastmod>' % (SITE, url(lang, fname)))
            for k, v in LANGS.items():
                rows.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>' % (v[1], SITE, url(k, fname)))
            rows.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>\n  </url>' % (SITE, url('en', fname)))
    rows.append('  <url>\n    <loc>%s/privacy.html</loc>\n    <lastmod>2026-12-03</lastmod>\n  </url>' % SITE)
    rows.append('</urlset>\n')
    open(OUT + '/sitemap.xml', 'w').write('\n'.join(rows))


if __name__ == '__main__':
    build_pages()
    build_privacy()
    build_404()
    build_sitemap()
    print('built')
