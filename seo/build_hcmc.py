#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Хошиминская версия сайта (17.12.2026).

Из нячангских страниц (корень репо) собирает копию в /hcmc/:
  - все публичные страницы RU/EN/KO, кроме колясок, авторских и нячангских статей;
  - город Нячанг → Хошимин во всех текстах, title, description, alt, разметке
    (отзывы клиентов не трогаем — это реальные отзывы из Нячанга);
  - цены роз и комбо с розами — хошиминские (букет 51 = 1 000 000, 101 = 1 500 000,
    дальше +500 000 за каждые 50 роз; корзины — то же правило, что в Нячанге);
  - доставка по Хошимину — 150 000 ₫ на любой заказ; без зон, Камрани, островов;
  - онлайн-оформление закрыто: корзина отправляет заказ оператору в WhatsApp/Telegram;
  - canonical / hreflang / og:url / JSON-LD — на адреса /hcmc/;
  - 10 общих статей переписаны под Хошимин (seo/hcmc_articles.py).

Запуск из корня репо:  python3 seo/build_hcmc.py
Нячангские страницы скрипт не меняет. Повторный запуск полностью пересобирает /hcmc/.
"""
import os, re, json, math, shutil, posixpath, sys, html as htmlmod

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'hcmc')
DOMAIN = 'https://flowers-nha-trang.online'
sys.path.insert(0, os.path.join(ROOT, 'seo'))

# ------------------------------------------------------------------ страницы
ROOT_PAGES = [
    'index.html', 'index-en.html', 'index-kr.html',
    'catalog-ru.html', 'catalog-en.html', 'catalog-ko.html',
    'cvety.html', 'cvety-en.html', 'cvety-kr.html',
    'balloons.html', 'balloons-en.html', 'balloons-kr.html',
    'torty.html', 'torty-en.html', 'torty-kr.html',
    'podarki.html', 'podarki-en.html', 'podarki-kr.html',
    'nabory.html', 'nabory-en.html', 'nabory-kr.html',
    'prazdnik.html', 'prazdnik-en.html', 'prazdnik-kr.html',
    'blog-ru.html', 'blog-en.html', 'blog-ko.html',
    'cart.html', 'order.html', 'checkout.html',
]
STROLLER = ['arenda-detskoy-kolyaski-capella']

# 10 общих статей → Хошимин (новые слаги)
from hcmc_articles import BLOG_SLUGS  # noqa: E402


def blog_new(slug):
    return BLOG_SLUGS[slug]


HOME = {'ru': 'index.html', 'en': 'index-en.html', 'ko': 'index-kr.html'}
BLOGIDX = {'ru': 'blog-ru.html', 'en': 'blog-en.html', 'ko': 'blog-ko.html'}


def build_map():
    m = {}
    for p in ROOT_PAGES:
        m[p] = p
    for f in sorted(os.listdir(os.path.join(ROOT, 'catalog'))):
        if not f.endswith('.html'):
            continue
        if any(f.startswith(s + '-') for s in STROLLER):
            continue
        m['catalog/' + f] = 'catalog/' + f
    for slug in BLOG_SLUGS:
        for l in ('ru', 'en', 'ko'):
            m['blog/%s-%s.html' % (slug, l)] = 'blog/%s-%s.html' % (blog_new(slug), l)
    return m


MAP = build_map()


def lang_of(path, s):
    m = re.search(r'<html[^>]*\blang="([a-zA-Z-]+)"', s)
    l = (m.group(1).lower() if m else 'ru')
    if l.startswith('en'):
        return 'en'
    if l.startswith('ko') or l.startswith('kr'):
        return 'ko'
    if re.search(r'-en\.html$', path):
        return 'en'
    if re.search(r'-(ko|kr)\.html$', path):
        return 'ko'
    return 'ru'


def fallback(rpath, lang):
    """Куда вести ссылку на страницу, которой нет в Хошимине."""
    if rpath.startswith('blog/') or rpath.startswith('blog-'):
        return BLOGIDX[lang]
    return HOME[lang]


# ------------------------------------------------------------------ ссылки
SKIP_SCHEMES = ('#', 'mailto:', 'tel:', 'javascript:', 'data:', 'sms:', 'whatsapp:', 'tg:', 'viber:', 'kakao')


def split_url(u):
    m = re.match(r'([^?#]*)([?#].*)?$', u)
    return m.group(1), (m.group(2) or '')


def rewrite_url(u, page_nt, lang, absolute_out=False):
    """u — значение атрибута на нячангской странице page_nt. Возвращает адрес для хошиминской копии."""
    if not u or u.startswith(SKIP_SCHEMES):
        return u
    orig = u
    is_abs_domain = u.startswith(DOMAIN)
    if is_abs_domain:
        u = u[len(DOMAIN):] or '/'
    elif re.match(r'^[a-z][a-z0-9+.-]*:', u) or u.startswith('//'):
        return orig  # внешний адрес
    path, tail = split_url(htmlmod.unescape(u) if '&amp;' in u else u)
    if path.startswith('/'):
        rpath = path.lstrip('/')
        root_abs = True
    else:
        rpath = posixpath.normpath(posixpath.join(posixpath.dirname(page_nt), path)) if path else page_nt
        root_abs = False
    if rpath in ('', '.', '/'):
        rpath = 'index.html'
    if rpath.startswith('hcmc/'):
        return orig
    me_hc = MAP[page_nt]
    if rpath.endswith('.html') or rpath.endswith('/'):
        tgt = MAP.get(rpath)
        if tgt is None:
            if not os.path.exists(os.path.join(ROOT, rpath)):
                return orig
            if re.search(r'^(google|yandex|naver)', rpath):
                return orig
            if rpath in ('zakaz.html',):
                return orig
            tgt = fallback(rpath, lang)
            tail = re.sub(r'#.*$', '', tail)
        if is_abs_domain or absolute_out:
            return DOMAIN + '/hcmc/' + tgt + tail
        if root_abs:
            return '/hcmc/' + tgt + tail
        rel = posixpath.relpath(tgt, posixpath.dirname(me_hc) or '.')
        return rel + tail
    # файл-ресурс (картинка, js, css, json, ico…)
    if rpath in ('products.json',):
        return ('/hcmc/products.json' + tail)
    if rpath.startswith('js/featured.js'):
        return '/hcmc/js/featured.js' + tail
    if is_abs_domain:
        return orig
    return '/' + rpath + tail


ATTR_RE = re.compile(r'(\s(?:href|src|data-src|data-href|poster|action|data-full|data-img)=)(["\'])(.*?)\2', re.S)
SRCSET_RE = re.compile(r'(\ssrcset=)(["\'])(.*?)\2', re.S)
CONTENT_RE = re.compile(r'(\scontent=)(["\'])(https?://[^"\']*)\2')
STYLE_URL_RE = re.compile(r'url\((["\']?)([^)"\']+)\1\)')
DOMAIN_RE = re.compile(re.escape(DOMAIN) + r'/[^"\'\s<>)\\]*|' + re.escape(DOMAIN) + r'(?=["\'\s<)])')


def rewrite_links(s, page_nt, lang):
    def a(m):
        return m.group(1) + m.group(2) + rewrite_url(m.group(3), page_nt, lang) + m.group(2)
    s = ATTR_RE.sub(a, s)

    def ss(m):
        parts = []
        for item in m.group(3).split(','):
            item = item.strip()
            if not item:
                continue
            bits = item.split()
            bits[0] = rewrite_url(bits[0], page_nt, lang)
            parts.append(' '.join(bits))
        return m.group(1) + m.group(2) + ', '.join(parts) + m.group(2)
    s = SRCSET_RE.sub(ss, s)
    s = CONTENT_RE.sub(lambda m: m.group(1) + m.group(2) + rewrite_url(m.group(3), page_nt, lang) + m.group(2), s)
    s = STYLE_URL_RE.sub(lambda m: 'url(' + m.group(1) + rewrite_url(m.group(2), page_nt, lang) + m.group(1) + ')', s)
    # оставшиеся полные адреса (JSON-LD и т.п.)
    s = DOMAIN_RE.sub(lambda m: rewrite_url(m.group(0), page_nt, lang), s)

    # строки в инлайн-скриптах: относительные пути к картинкам → от корня
    def scr(m):
        body = m.group(2)
        body = re.sub(r'(["\'])(?:\.\./)*img/', r'\1/img/', body)
        body = re.sub(r'(["\'])(?:\.\./)*products\.json', r'\1/hcmc/products.json', body)
        body = body.replace('"/products.json"', '"/hcmc/products.json"').replace("'/products.json'", "'/hcmc/products.json'")
        return m.group(1) + body + m.group(3)
    s = re.sub(r'(<script(?![^>]*\bsrc=)[^>]*>)(.*?)(</script>)', scr, s, flags=re.S)
    return s


# ------------------------------------------------------------------ защита блоков
def protect(s, patterns):
    store = []

    def keep(m):
        store.append(m.group(0))
        return '\x00P%d\x00' % (len(store) - 1)
    for p in patterns:
        s = re.sub(p, keep, s, flags=re.S)
    return s, store


def restore(s, store):
    for _ in range(3):
        s = re.sub(r'\x00P(\d+)\x00', lambda m: store[int(m.group(1))], s)
    return s


PROTECT = [
    r'<!--REVIEWS-START-->.*?</section>',
    r'<!--ABOUT-START-->.*?<!--ABOUT-END-->',
    r'<!--HCMC-KEEP-->.*?<!--/HCMC-KEEP-->',
]


# ------------------------------------------------------------------ удаление блоков
def remove_balanced(s, start_idx, tag='div'):
    """Удаляет элемент <tag ...> с вложенными такими же тегами, начиная с start_idx."""
    pos = start_idx
    depth = 0
    rx = re.compile(r'<(/?)%s\b[^>]*>' % tag)
    for m in rx.finditer(s, start_idx):
        if m.group(1):
            depth -= 1
        else:
            depth += 1
        if depth == 0:
            return s[:start_idx] + s[m.end():]
    return s


def remove_elements(s, open_re, tag='div'):
    while True:
        m = re.search(open_re, s)
        if not m:
            return s
        s = remove_balanced(s, m.start(), tag)


def remove_strollers(s):
    # плитки и карточки
    s = remove_elements(s, r'<div class="hc" data-href="[^"]*kolyaski[^"]*"')
    while True:
        m = None
        for mm in re.finditer(r'<div class="[^"]*product-card[^"]*"', s):
            end = s.find('product-card', mm.end())
            seg = s[mm.start(): end if end > 0 else mm.start() + 6000]
            if 'kolyask' in seg:
                m = mm
                break
        if not m:
            break
        s = remove_balanced(s, m.start())
    # ссылки меню/фильтров
    s = re.sub(r'<a\b[^>]*href="[^"]*kolyaski[^"]*"[^>]*>.*?</a>', '', s, flags=re.S)
    return s


def unlink_google_maps(s):
    # «читать все отзывы на Google» — убираем совсем; остальные ссылки на карту — без ссылки; сами отзывы остаются
    def a(m):
        inner = m.group(3)
        txt = re.sub(r'<[^>]+>', ' ', inner)
        if re.search(r'(?i)читать|смотреть|read \d|see all|보기|모두', txt):
            return ''
        return '<span' + re.sub(r'\s(target|rel)="[^"]*"', '', m.group(1) + m.group(2)) + '>' + inner + '</span>'
    s = re.sub(r'<a\b([^>]*)href="https://maps\.app\.goo\.gl/[^"]*"([^>]*)>(.*?)</a>', a, s, flags=re.S)
    s = re.sub(r'<div class="rv-cta">\s*</div>', '', s)
    s = re.sub(r'<div class="text-center mt-4">\s*</div>', '', s)
    return s


# ------------------------------------------------------------------ цены
NT_BOUQUET = lambda n: 600000 if n == 51 else 1000000 + (n - 101) // 50 * 500000
HC_BOUQUET = lambda n: 1000000 if n == 51 else 1500000 + (n - 101) // 50 * 500000

# ручные цены Олега (17.12.2026)
OVERRIDE = {
    50: 1800000,   # 51 малиновая + 41 красная
    92: 4500000,   # оформление дня рождения девушки (51 роза в 2 букетах)
}


def rose_parts(name, desc):
    n = name.lower()
    parts = []
    m = re.search(r'(\d+)\s+букет\w*\s+по\s+(\d+)\s+роз\w*,\s*(\d+)\s+по\s+(\d+)\s+роз', n)
    if m:
        return [(int(m.group(1)), int(m.group(2))), (int(m.group(3)), int(m.group(4)))]
    for mm in re.finditer(r'(\d+)\s+(?:[а-яё-]+\s+){0,3}?(?:роза|розы|роз|розе)\b', n):
        c = int(mm.group(1))
        if c >= 51:
            parts.append((1, c))
    if not parts:
        for mm in re.finditer(r'(\d+)\s+(?:[а-яё-]+\s+){0,3}?(?:роза|розы|роз|розе)\b', desc.lower()):
            c = int(mm.group(1))
            if c >= 51 and (c - 1) % 50 == 0:
                parts.append((1, c))
                break
    return parts


def hc_price(p):
    pid = int(p['id'])
    if pid in OVERRIDE:
        return OVERRIDE[pid]
    v = int(p['price_vnd'])
    for mult, c in rose_parts(p['name'], p.get('desc', '')):
        if c >= 101:
            v += mult * 500000
        else:
            v += mult * 400000
    return v


def load_products():
    d = json.load(open(os.path.join(ROOT, 'products.json'), encoding='utf-8'))
    return d


def fmt_sp(v):
    return '{:,}'.format(v).replace(',', ' ')


def usd(v):
    return int(round(v / 25000.0))


def rub(v):
    return int(math.ceil(v / 280.0 / 100.0) * 100)


def krw(v):
    return int(round(usd(v) * 1380 / 1000.0) * 1000)


def sub_line(v, lang):
    if lang == 'ru':
        return '≈ $%d · %s ₽' % (usd(v), fmt_sp(rub(v)))
    if lang == 'en':
        return '≈ $%d' % usd(v)
    return '≈ $%d · %s 원' % (usd(v), fmt_sp(krw(v)))


CUR = {'ru': ' донгов', 'en': ' VND', 'ko': ' 동'}

PRICE_CARD_RE = re.compile(
    r'(href="[^"]*?catalog/(?P<slug>[a-z0-9-]+?)-(?:ru|en|ko)\.html"[^>]*>)'
    r'(?P<mid>(?:(?!catalog/)[\s\S]){0,3000}?)'
    r'(?P<p1><p class="font-bold[^"]*"[^>]*>)(?P<price>[\d   ]+)(?P<cur> донгов| VND| 동)(?P<p2></p>\s*<p[^>]*>)(?P<sub>[^<]*)(?P<p3></p>)')


def reprice(s, lang, page_slug, PR):
    """PR: slug -> (nt_price, hc_price)."""
    def card(m):
        slug = m.group('slug')
        if slug not in PR:
            return m.group(0)
        nt, hc = PR[slug]
        if nt == hc:
            return m.group(0)
        return (m.group(1) + m.group('mid') + m.group('p1') + fmt_sp(hc) + m.group('cur') + m.group('p2') +
                sub_line(hc, lang) + m.group('p3'))
    s = PRICE_CARD_RE.sub(card, s)
    if page_slug and page_slug in PR:
        nt, hc = PR[page_slug]
        if nt != hc:
            # блок цены на странице товара
            s = re.sub(r'(<div class="price-box[^"]*">\s*<p[^>]*>)' + re.escape(fmt_sp(nt)) + r'((?: донгов| VND| 동)</p>\s*<p[^>]*>)[^<]*(</p>)',
                       lambda m: m.group(1) + fmt_sp(hc) + m.group(2) + sub_line(hc, lang) + m.group(3), s)
            # meta description и JSON-LD
            s = s.replace('Цена %s донгов' % fmt_sp(nt), 'Цена %s донгов' % fmt_sp(hc))
            s = s.replace('Price %s VND' % fmt_sp(nt), 'Price %s VND' % fmt_sp(hc))
            s = s.replace('가격 %s 동' % fmt_sp(nt), '가격 %s 동' % fmt_sp(hc))
            s = s.replace('"price":"%d"' % nt, '"price":"%d"' % hc)
            s = s.replace('"price": "%d"' % nt, '"price": "%d"' % hc)
            s = s.replace('"price":%d,' % nt, '"price":%d,' % hc)
    return s


# ------------------------------------------------------------------ тексты
from hcmc_text import apply_text, page_blocks  # noqa: E402



# ------------------------------------------------------------------ «О нас» (одинаково в обоих городах)
ABOUT = {
    'ru': ('о нас', 'Surprise Service — Нячанг и Хошимин', [
        'Surprise Service — русскоязычная служба доставки цветов, шаров, тортов и подарков во Вьетнаме. С 19 декабря 2025 года мы работаем в Нячанге, а с декабря 2026 года — и в Хошимине.',
        'В обоих городах всё устроено одинаково: собираем букеты из свежих цветов в день доставки, перед доставкой присылаем фото заказа, после вручения — фотоотчёт, общаемся с вами по-русски. Работаем ежедневно с 07:00 до 21:00, заказ на сегодня принимаем до 17:00.',
        'Цены и условия доставки в каждом городе свои — выберите город вверху сайта: «Нячанг» или «Хошимин».']),
    'en': ('about us', 'Surprise Service — Nha Trang and Ho Chi Minh City', [
        'Surprise Service delivers flowers, balloons, cakes and gifts in Vietnam. We have been working in Nha Trang since 19 December 2025 and in Ho Chi Minh City since December 2026.',
        'Both cities work the same way: bouquets are made from fresh flowers on the day of delivery, we send a photo of the order before delivery and a photo report after handover. We work daily from 07:00 to 21:00; same-day orders are accepted until 17:00.',
        'Prices and delivery terms differ by city — choose your city at the top of the site: Nha Trang or Ho Chi Minh City.']),
    'ko': ('회사 소개', 'Surprise Service — 나트랑과 호치민', [
        'Surprise Service는 베트남에서 꽃, 풍선, 케이크, 선물을 배달합니다. 2025년 12월 19일부터 나트랑에서, 2026년 12월부터 호치민에서 운영하고 있습니다.',
        '두 도시 모두 같은 방식입니다: 배달 당일 신선한 꽃으로 꽃다발을 만들고, 배달 전 주문 사진을, 전달 후에는 사진 보고를 보내 드립니다. 매일 07:00~21:00 운영하며, 당일 주문은 17:00까지 받습니다.',
        '가격과 배달 조건은 도시마다 다릅니다 — 사이트 상단에서 나트랑 또는 호치민을 선택해 주세요.']),
}


def about_html(lang):
    k, h, ps = ABOUT[lang]
    body = ''.join('<p style="color:#57534e;font-size:15px;line-height:1.6;margin:0 auto 10px;max-width:40rem;">%s</p>' % p for p in ps)
    return ('<!--ABOUT-START-->\n<section id="about" style="padding:10px 16px 30px;max-width:1024px;margin:0 auto;width:100%;">'
            '<div style="background:#fff;border:1px solid #f3e4e8;border-radius:28px;padding:clamp(22px,4vw,40px);text-align:center;">'
            '<p style="font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:#a94f63;margin:0 0 8px;">' + k + '</p>'
            '<h2 class="font-serif" style="font-size:clamp(26px,4.2vw,36px);font-weight:700;color:#1a1a1a;margin:0;">' + h + '</h2>'
            '<div style="width:90px;height:2px;background:#c9a36b;margin:14px auto 20px;"></div>' + body +
            '</div></section>\n<!--ABOUT-END-->\n')


CARTJS_OLD = re.compile(r'cart\.js\?v=\d+[a-z]?')
CARTJS_NEW = 'cart.js?v=20261217a'


def nt_public_pages():
    out = [p for p in ROOT_PAGES] + ['kolyaski.html', 'kolyaski-en.html', 'kolyaski-kr.html']
    out += ['catalog/' + f for f in sorted(os.listdir(os.path.join(ROOT, 'catalog'))) if f.endswith('.html')]
    out += ['blog/' + f for f in sorted(os.listdir(os.path.join(ROOT, 'blog'))) if f.endswith('.html')]
    return out


def patch_nt_pages():
    """Нячангские страницы: полоска выбора города (city.js), новая версия cart.js, блок «О нас» на главных."""
    n = 0
    for p in nt_public_pages():
        fp = os.path.join(ROOT, p)
        if not os.path.exists(fp):
            continue
        s = open(fp, encoding='utf-8').read()
        s0 = s
        if '/js/city.js' not in s:
            s = s.replace('</head>', CITY_JS + '\n</head>', 1)
        s = CARTJS_OLD.sub(CARTJS_NEW, s)
        if p in HOME.values():
            lang = {'index.html': 'ru', 'index-en.html': 'en', 'index-kr.html': 'ko'}[p]
            new = about_html(lang)
            if '<!--ABOUT-START-->' in s:
                s = re.sub(r'<!--ABOUT-START-->.*?<!--ABOUT-END-->\n?', lambda m: new, s, count=1, flags=re.S)
            else:
                s = s.replace('<!--HOME-INFO-START-->', new + '<!--HOME-INFO-START-->', 1)
        if s != s0:
            open(fp, 'w', encoding='utf-8').write(s)
            n += 1
    return n


def write_city_js():
    t = open(os.path.join(ROOT, 'seo', 'city_js_template.js'), encoding='utf-8').read()
    t = t.replace('__BLOG__', json.dumps(BLOG_SLUGS, ensure_ascii=False))
    open(os.path.join(ROOT, 'js', 'city.js'), 'w', encoding='utf-8').write(t)


def write_sitemap():
    urls = []
    for nt_path, hc_path in sorted(MAP.items()):
        if hc_path in ('cart.html', 'order.html', 'checkout.html'):
            continue
        s = open(os.path.join(OUT, hc_path), encoding='utf-8').read()
        if re.search(r'<meta name="robots" content="[^"]*noindex', s):
            continue
        alts = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', s)
        loc = DOMAIN + '/hcmc/' + hc_path
        x = '  <url>\n    <loc>%s</loc>\n' % loc
        for hl, href in alts:
            if '/hcmc/' in href:
                x += '    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>\n' % (hl, href)
        x += '    <lastmod>2026-12-17</lastmod>\n  </url>\n'
        urls.append(x)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
           '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(urls) + '</urlset>\n')
    open(os.path.join(ROOT, 'sitemap-hcmc.xml'), 'w', encoding='utf-8').write(xml)
    rb = open(os.path.join(ROOT, 'robots.txt'), encoding='utf-8').read()
    line = 'Sitemap: %s/sitemap-hcmc.xml' % DOMAIN
    if line not in rb:
        rb = rb.rstrip('\n') + '\n' + line + '\n'
        open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(rb)
    return len(urls)

# ------------------------------------------------------------------ сборка
CITY_JS = '<script src="/js/city.js?v=20261217a" defer></script>'


def build_page(nt_path, PR, prods_by_slug):
    src = open(os.path.join(ROOT, nt_path), encoding='utf-8').read()
    lang = lang_of(nt_path, src)
    s = src
    is_blog = nt_path.startswith('blog/')
    if is_blog:
        slug = re.sub(r'-(ru|en|ko)\.html$', '', nt_path[5:])
        from hcmc_articles import rewrite_article
        s = rewrite_article(s, slug, lang)
    import hcmc_blocks
    s = hcmc_blocks.pre(s, nt_path, lang)
    s = remove_strollers(s)
    s = unlink_google_maps(s)
    s, store = protect(s, PROTECT)
    page_slug = None
    m = re.match(r'catalog/(.+)-(?:ru|en|ko)\.html$', nt_path)
    if m:
        page_slug = m.group(1)
    s = reprice(s, lang, page_slug, PR)
    s = page_blocks(s, nt_path, lang, PR)
    s = apply_text(s, lang)
    s = restore(s, store)
    s = rewrite_links(s, nt_path, lang)
    s = s.replace('/img/site/logo.webp', '/img/site/logo-hcmc.webp')
    s = re.sub(r'(https://flowers-nha-trang\.online)?/img/site/og-default\.(?:jpg|webp)', lambda m: (m.group(1) or '') + '/img/site/og-hcmc.jpg', s)
    # robots: страница-копия остаётся индексируемой, canonical уже на /hcmc/
    if CITY_JS not in s and '/js/city.js' not in s:
        s = s.replace('</head>', CITY_JS + '\n</head>', 1)
    return s


def build_products_json(d, PR):
    d2 = json.loads(json.dumps(d))
    out = []
    for p in d2['products']:
        if 'kolyaski' in (p.get('cats') or []):
            continue
        hc = PR.get(p['slug'], (None, None))[1]
        if hc and hc != p['price_vnd']:
            p['price_vnd'] = hc
            p['price'] = fmt_sp(hc) + ' донгов'
            p['price_sub'] = sub_line(hc, 'ru')
        for k in ('name', 'desc', 'alt'):
            if isinstance(p.get(k), str):
                p[k] = apply_text(p[k], 'ru')
        p['images'] = ['/' + x.lstrip('/') for x in p.get('images', [])]
        out.append(p)
    d2['products'] = out
    d2['count'] = len(out)
    d2['categories'] = [c for c in d2.get('categories', []) if c.get('key') != 'kolyaski']
    d2['city'] = 'hcmc'
    return d2


def build_featured(PR):
    s = open(os.path.join(ROOT, 'js', 'featured.js'), encoding='utf-8').read()
    s = re.sub(r'(["\'])(?:\.\./)*img/', r'\1/img/', s)
    # цены в featured.js: {slug..., price: N, ...}
    from hcmc_text import featured_prices
    s = featured_prices(s, PR)
    s = apply_text(s, 'ru')
    return s


def main():
    write_city_js()
    print('NT pages patched:', patch_nt_pages())
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'catalog'))
    os.makedirs(os.path.join(OUT, 'blog'))
    os.makedirs(os.path.join(OUT, 'js'))
    d = load_products()
    PR = {}
    for p in d['products']:
        PR[p['slug']] = (int(p['price_vnd']), hc_price(p))
    prods_by_slug = {p['slug']: p for p in d['products']}
    n = 0
    for nt_path, hc_path in sorted(MAP.items()):
        s = build_page(nt_path, PR, prods_by_slug)
        with open(os.path.join(OUT, hc_path), 'w', encoding='utf-8') as f:
            f.write(s)
        n += 1
    with open(os.path.join(OUT, 'products.json'), 'w', encoding='utf-8') as f:
        json.dump(build_products_json(d, PR), f, ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(OUT, 'js', 'featured.js'), 'w', encoding='utf-8') as f:
        f.write(build_featured(PR))
    # отчёт по ценам
    changed = [(p['id'], p['name'], PR[p['slug']][0], PR[p['slug']][1]) for p in d['products'] if PR[p['slug']][0] != PR[p['slug']][1]]
    with open(os.path.join(ROOT, 'seo', 'hcmc_prices.txt'), 'w', encoding='utf-8') as f:
        f.write('id\tНячанг\tХошимин\tтовар\n')
        for i, nm, a, b in changed:
            f.write('%s\t%s\t%s\t%s\n' % (i, fmt_sp(a), fmt_sp(b), nm))
    print('pages:', n, 'repriced products:', len(changed), 'sitemap-hcmc urls:', write_sitemap())


if __name__ == '__main__':
    main()
