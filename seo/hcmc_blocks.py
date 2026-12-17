# -*- coding: utf-8 -*-
"""Точечные блоки хошиминской версии: главные, «как заказать», корзина, каталоги."""
import re, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

L3 = ('ru', 'en', 'ko')

# ---------------------------------------------------------------- доставка (вместо зон)
DEL = {
    'ru': {'h': 'Доставка по Хошимину', 'v': '150 000 ₫', 'a': 'в любой район города',
           's': 'Фиксированная стоимость на любой заказ — цветы, шары, торты, подарки. Доставляем в отели, на виллы и по любому адресу.'},
    'en': {'h': 'Delivery in Ho Chi Minh City', 'v': '150,000 ₫', 'a': 'to any district of the city',
           's': 'A flat fee for any order — flowers, balloons, cakes, gifts. We deliver to hotels, villas and any address.'},
    'ko': {'h': '호치민 배달', 'v': '150,000동', 'a': '시내 모든 지역',
           's': '모든 주문(꽃, 풍선, 케이크, 선물)에 동일한 배달비가 적용됩니다. 호텔, 빌라, 원하시는 주소로 배달합니다.'},
}


def delivery_card(lang, i18n=False):
    d = DEL[lang]
    at = (lambda k: ' data-i18n="%s"' % k) if i18n else (lambda k: '')
    return ('<div style="background:#fff;border:1px solid #f0e0e5;border-radius:20px;padding:22px 18px 20px;text-align:center;position:relative;max-width:560px;margin:0 auto;">'
            '<div style="position:absolute;top:-2px;left:50%;transform:translateX(-50%);width:44px;height:4px;border-radius:4px;background:#a94f63;"></div>'
            '<div style="font-size:14px;color:#78716c;"' + at('hc_del_a') + '>' + d['a'] + '</div>'
            '<div class="font-serif" style="font-size:clamp(30px,5vw,40px);font-weight:700;color:#a94f63;line-height:1.2;margin:6px 0 4px;">🚚 ' + d['v'] + '</div>'
            '<div style="font-size:14px;color:#1a1a1a;font-weight:600;"' + at('hc_del_h') + '>' + d['h'] + '</div>'
            '<div style="font-size:13px;color:#78716c;margin-top:8px;line-height:1.45;"' + at('hc_del_s') + '>' + d['s'] + '</div></div>')


ZONES_H = {'ru': 'Доставка', 'en': 'Delivery', 'ko': '배달'}


def replace_zones(s, lang, i18n=False):
    m = re.search(r'(<h3[^>]*?)(\sdata-i18n="info_zones_h")?(>)[^<]*(</h3>)\s*<div style="display:grid;grid-template-columns:repeat\(auto-fit,minmax\(280px,1fr\)\);gap:22px;align-items:center;">', s)
    if not m:
        return s
    u = s.find('<ul', m.end())
    if u < 0:
        return s
    h3 = m.group(1) + (' data-i18n="hc_zones_h"' if i18n else '') + '>' + ZONES_H[lang] + '</h3>'
    new = h3 + '\n<div style="max-width:620px;margin:0 auto;"><div>' + delivery_card(lang, i18n) + '\n'
    s = s[:m.start()] + new + s[u:]
    # примечания про платные зоны, аэропорт, острова
    s = re.sub(r'<li[^>]*>[^<]*(?:платные зоны|аэропорт|остров|Paid zones|airport|islands|유료 지역|공항|섬\()[^<]*</li>', '', s)
    return s


def gifts_prices(s):
    def fix(m):
        b = m.group(0)
        b = b.replace('1 000 000 ₫', '\x01').replace('1,000,000 ₫', '\x02')
        b = b.replace('600 000 ₫', '1 000 000 ₫').replace('600,000 ₫', '1,000,000 ₫')
        b = b.replace('\x01', '1 500 000 ₫').replace('\x02', '1,500,000 ₫')
        return b
    return re.sub(r'<!--GIFTS-START-->.*?<!--GIFTS-END-->', fix, s, flags=re.S)


# ---------------------------------------------------------------- баннер главной Хошимина
BANNER = {
    'ru': ('Surprise Service Ho Chi Minh', 'Доставка цветов, шаров, тортов и подарков в Хошимине', 'Хошимин, Вьетнам — вечерний центр города'),
    'en': ('Surprise Service Ho Chi Minh', 'Flowers, balloons, cakes and gifts delivered in Ho Chi Minh City', 'Ho Chi Minh City, Vietnam — the city centre at dusk'),
    'ko': ('Surprise Service Ho Chi Minh', '호치민 꽃·풍선·케이크·선물 배달', '베트남 호치민 — 저녁의 도심'),
}


def banner(lang):
    t, sub, alt = BANNER[lang]
    return ('\n<!--HCMC-BANNER-->\n<section style="padding:12px 12px 0;max-width:1320px;margin:0 auto;width:100%%;">'
            '<div style="position:relative;border-radius:22px;overflow:hidden;height:clamp(170px,26vw,300px);background:#1f2433;">'
            '<picture><source media="(max-width:640px)" srcset="/img/site/hcmc-banner-m.webp">'
            '<img src="/img/site/hcmc-banner.webp" alt="%s" width="1600" height="600" loading="eager" decoding="async" style="position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover;"></picture>'
            '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.05) 30%%,rgba(0,0,0,.55) 100%%);"></div>'
            '<div style="position:absolute;left:0;right:0;bottom:0;padding:18px 20px;text-align:center;color:#fff;">'
            '<div style="font-family:Georgia,\'Playfair Display\',serif;font-style:italic;font-size:clamp(22px,3.4vw,38px);line-height:1.15;text-shadow:0 2px 10px rgba(0,0,0,.5);">%s</div>'
            '<div style="font-size:clamp(12px,1.5vw,16px);margin-top:6px;text-shadow:0 1px 6px rgba(0,0,0,.6);">%s</div>'
            '</div></div></section>\n') % (alt, t, sub)


# ---------------------------------------------------------------- плитка «Весь каталог» вместо колясок
CAT_TILE = {'ru': ('Весь каталог', 'catalog-ru.html'), 'en': ('All products', 'catalog-en.html'), 'ko': ('전체 상품', 'catalog-ko.html')}
TILE_IMGS = ['501-krasnaya-roza-v-ogromnoy-korzine', '401-krasnaya-roza-v-korzine', '151-krasnaya-roza-v-korzine',
             '101-roza-v-korzine', '101-belaya-roza-korzina-belaya-lenta']


def img_size(path):
    try:
        from PIL import Image
        with Image.open(os.path.join(ROOT, path)) as im:
            return im.size
    except Exception:
        return (900, 1200)


def catalog_tile(s, lang):
    m = re.search(r'<div class="hc" data-href="kolyaski[^"]*">', s)
    if not m:
        return s
    # подпись «Открыть» берём с соседней плитки
    op = re.search(r'<span class="hc-open">([^<]*)</span>', s)
    open_t = op.group(1) if op else 'Open'
    prev_t = re.search(r'class="hc-arr hc-prev" aria-label="([^"]*)"', s)
    next_t = re.search(r'class="hc-arr hc-next" aria-label="([^"]*)"', s)
    title, href = CAT_TILE[lang]
    imgs = ''
    n = 0
    for i, slug in enumerate(TILE_IMGS):
        p = 'img/products/%s/1.webp' % slug
        if not os.path.exists(os.path.join(ROOT, p)):
            continue
        w, h = img_size(p)
        imgs += '<img src="%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async">' % (p, title, w, h)
        n += 1
    tile = ('<div class="hc" data-href="%s">\n          <div class="hc-track">%s</div>\n'
            '          <button type="button" class="hc-arr hc-prev" aria-label="%s">‹</button><button type="button" class="hc-arr hc-next" aria-label="%s">›</button>\n'
            '          <a class="hc-top" href="%s"><b>%s</b></a><a class="hc-lbl" href="%s"><span class="hc-open">%s</span></a>\n'
            '          <div class="hc-dots">%s</div>\n        </div>') % (
        href, imgs, prev_t.group(1) if prev_t else '‹', next_t.group(1) if next_t else '›', href, title, href, open_t,
        ''.join('<i class="on"></i>' if k == 0 else '<i></i>' for k in range(n)))
    from build_hcmc import remove_balanced
    s2 = remove_balanced(s, m.start())
    return s2[:m.start()] + tile + s2[m.start():]


def pre(s, nt_path, lang):
    if nt_path in ('index.html', 'index-en.html', 'index-kr.html'):
        s = catalog_tile(s, lang)
    return s


# ---------------------------------------------------------------- «Как заказать» (order.html)
ORDER_I18N = {
    'order_kicker': {'ru': 'заказ через оператора', 'en': 'order via our operator', 'ko': '상담원 주문'},
    'order_h1': {'ru': 'Как заказать в Хошимине', 'en': 'How to order in Ho Chi Minh City', 'ko': '호치민 주문 방법'},
    'order_intro': {'ru': 'Онлайн-заказ в Хошимине временно недоступен. Соберите заказ в корзине и отправьте его оператору в <b>WhatsApp</b> или <b>Telegram</b> — подтвердим заказ, согласуем время доставки и способ оплаты.',
                    'en': 'Online ordering in Ho Chi Minh City is temporarily unavailable. Put your order together in the cart and send it to our operator on <b>WhatsApp</b> or <b>Telegram</b> — we will confirm the order, agree the delivery time and payment method.',
                    'ko': '호치민 온라인 주문은 일시적으로 이용할 수 없습니다. 장바구니에 상품을 담은 뒤 <b>카카오톡</b> 상담원에게 주문을 보내 주세요 — 주문 확인, 배달 시간과 결제 방법을 안내해 드립니다.'},
    's3_t': {'ru': 'Отправьте заказ оператору', 'en': 'Send the order to our operator', 'ko': '상담원에게 주문 보내기'},
    's3_d': {'ru': 'В корзине нажмите «Отправить заказ в WhatsApp» или «в Telegram» — состав заказа, город и сумма подставятся в сообщение сами.',
             'en': 'In the cart, tap “Send order via WhatsApp” or “via Telegram” — the items, the city and the total are filled into the message automatically.',
             'ko': '장바구니에서 주문 보내기 버튼을 누르면 상품, 도시, 합계가 메시지에 자동으로 입력됩니다.'},
    's4_t': {'ru': 'Уточните доставку', 'en': 'Agree on delivery', 'ko': '배달 정보 확인'},
    's4_d': {'ru': 'Напишите адрес, дату и время доставки. Доставка по Хошимину — 150 000 ₫ на любой заказ; заказ на сегодня — до 17:00.',
             'en': 'Send the address, date and time of delivery. Delivery in Ho Chi Minh City is 150,000 ₫ for any order; same-day orders until 17:00.',
             'ko': '주소, 배달 날짜와 시간을 알려 주세요. 호치민 배달비는 모든 주문 150,000동이며, 당일 주문은 17:00까지입니다.'},
    's6_d': {'ru': 'Оператор подтверждает заказ в чате (с 07:00 до 21:00). Дальше собираем и везём, перед доставкой присылаем фото.',
             'en': 'Our operator confirms the order in the chat (07:00–21:00). Then we prepare and deliver, sending a photo before delivery.',
             'ko': '상담원이 채팅으로 주문을 확정합니다(07:00~21:00). 이후 준비해서 배달하며, 배달 전 사진을 보내 드립니다.'},
    'btn_openCart': {'ru': '🛒 Открыть корзину', 'en': '🛒 Open cart', 'ko': '🛒 장바구니 열기'},
    's5_t': {'ru': 'Оплатите удобным способом', 'en': 'Pay the way you like', 'ko': '편한 방법으로 결제'},
    's5_d': {'ru': 'Донги, рубли, доллары, USDT, карта банка Казахстана или Кыргызстана (от 1 000 000 ₫, через оператора) или наличные при получении — реквизиты пришлёт оператор.',
             'en': 'Dong, rubles, US dollars, USDT, a Kazakhstan or Kyrgyzstan bank card (from 1,000,000 ₫, via the operator) or cash on delivery — the operator will send the payment details.',
             'ko': '수령 시 현금(동 또는 달러) 또는 USDT로 결제할 수 있습니다.'},
    'page_title': {'ru': 'Как заказать в Хошимине — Surprise Service Ho Chi Minh', 'en': 'How to order in Ho Chi Minh City — Surprise Service Ho Chi Minh', 'ko': '호치민 주문 방법 — Surprise Service Ho Chi Minh'},
}
ORDER_META_DESC = 'Как заказать цветы, шары и наборы в Хошимине: соберите заказ в корзине и отправьте оператору в WhatsApp или Telegram. Доставка по городу — 150 000 ₫.'
ADD_I18N = {
    'hc_zones_h': ZONES_H,
    'hc_del_h': {l: DEL[l]['h'] for l in L3},
    'hc_del_a': {l: DEL[l]['a'] for l in L3},
    'hc_del_s': {l: DEL[l]['s'] for l in L3},
}


def js_obj(d):
    return '{' + ','.join('%s:%s' % (l, json.dumps(d[l], ensure_ascii=False)) for l in L3) + '}'


def order_page(s):
    for k, v in ORDER_I18N.items():
        s = re.sub(r'(\n\s*)%s:\{.*?\}(,?)(?=\n)' % re.escape(k), lambda m: m.group(1) + k + ':' + js_obj(v) + m.group(2), s, count=1)
    # статичный текст элементов (без JS и для поисковиков) — RU
    for k, v in ORDER_I18N.items():
        m = re.search(r'<(\w+)[^>]*\sdata-i18n(?:-html)?="%s"[^>]*>' % re.escape(k), s)
        if m:
            e = s.find('</%s>' % m.group(1), m.end())
            if e > 0:
                s = s[:m.end()] + v['ru'] + s[e:]
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % ORDER_I18N['page_title']['ru'], s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + ORDER_META_DESC + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + ORDER_META_DESC + m.group(2), s, count=1)
    add = ''.join(' %s:%s,\n' % (k, js_obj(v)) for k, v in ADD_I18N.items())
    s = s.replace('var I18N_RAW={\n', 'var I18N_RAW={\n' + add, 1)
    s = replace_zones(s, 'ru', i18n=True)
    s = re.sub(r'\n\s*(?:iz_\w+|inote\d|info_map_tap):\{[^\n]*\},?(?=\n)', '', s)
    return s


# ---------------------------------------------------------------- корзина Хошимина
CART_T = {
    'ru': {'h': 'Как оформить заказ в Хошимине',
           'p': 'Онлайн-заказ в Хошимине временно недоступен. Напишите, пожалуйста, оператору — состав заказа уже подставлен в сообщение, останется только отправить.',
           'wa': 'Отправить заказ в WhatsApp', 'tg': 'Отправить заказ в Telegram', 'ig': 'Написать в Instagram',
           'copied': 'Текст заказа скопирован — если он не подставился, вставьте его в чат',
           'msg_hi': 'Здравствуйте! Хочу оформить заказ.', 'msg_city': 'Город: Хошимин', 'msg_items': 'Заказ:',
           'msg_del': 'Доставка по Хошимину', 'msg_total': 'Итого', 'msg_end': 'Адрес, дату и время доставки напишу в чате.',
           'del_label': 'Хошимин'},
    'en': {'h': 'How to order in Ho Chi Minh City',
           'p': 'Online ordering in Ho Chi Minh City is temporarily unavailable. Please message our operator — your order is already filled into the message, just send it.',
           'wa': 'Send order via WhatsApp', 'tg': 'Send order via Telegram', 'ig': 'Message us on Instagram',
           'copied': 'Order text copied — if it was not filled in, paste it into the chat',
           'msg_hi': 'Hello! I would like to place an order.', 'msg_city': 'City: Ho Chi Minh City', 'msg_items': 'Order:',
           'msg_del': 'Delivery in Ho Chi Minh City', 'msg_total': 'Total', 'msg_end': 'I will send the address, date and time in the chat.',
           'del_label': 'Ho Chi Minh City'},
    'ko': {'h': '호치민 주문 방법',
           'p': '호치민 온라인 주문은 일시적으로 이용할 수 없습니다. 상담원에게 메시지를 보내 주세요 — 주문 내용이 메시지에 미리 입력되어 있습니다.',
           'wa': '카카오톡으로 주문 보내기', 'tg': '카카오톡 채널로 문의', 'ig': '인스타그램 메시지',
           'copied': '주문 내용이 복사되었습니다 — 채팅창에 붙여 넣어 주세요',
           'msg_hi': '안녕하세요! 주문하고 싶습니다.', 'msg_city': '도시: 호치민', 'msg_items': '주문:',
           'msg_del': '호치민 배달', 'msg_total': '합계', 'msg_end': '주소, 날짜, 시간은 채팅으로 알려 드릴게요.',
           'del_label': '호치민'},
}

CART_BOX = '''
<!--HCMC-ORDER-->
<style>#coform,#resume{display:none!important}#hcOrder{max-width:1024px;margin:14px auto 0;padding:0 16px}
#hcOrder .hcbox{background:linear-gradient(180deg,#fdf3f5 0%,#fff 70%);border:1px solid #f0d0d8;border-radius:20px;padding:20px 18px;text-align:center}
#hcOrder h2{font-family:'Playfair Display',Georgia,serif;font-size:24px;font-weight:700;color:#1a1a1a;margin:0 0 8px}
#hcOrder p{color:#57534e;font-size:14px;line-height:1.5;margin:0 auto 14px;max-width:560px}
#hcOrder .hcb{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;max-width:420px;margin:8px auto 0;padding:13px 16px;border-radius:14px;font:600 15px system-ui,-apple-system,sans-serif;text-decoration:none;cursor:pointer;border:0}
#hcOrder .wa{background:#25d366;color:#fff}#hcOrder .tg{background:#2aa1da;color:#fff}#hcOrder .ig{background:#fff;color:#a94f63;border:1.5px solid #e3c4cd}
#hcOrder .hcnote{font-size:12px;color:#8a807b;margin-top:10px}</style>
<div id="hcOrder"><div class="hcbox"><h2 id="hcH"></h2><p id="hcP"></p>
<a class="hcb wa" id="hcWa" href="https://wa.me/37443529162" target="_blank" rel="noopener noreferrer"></a>
<a class="hcb tg" id="hcTg" href="https://t.me/babaskin_o" target="_blank" rel="noopener noreferrer"></a>
<a class="hcb ig" id="hcIg" href="https://instagram.com/flowers_vietnam_inst" target="_blank" rel="noopener noreferrer"></a>
<div class="hcnote" id="hcNote"></div></div></div>
<script>
(function(){
  var T=__T__;
  var DEL=150000;
  try{Object.defineProperty(window,'__delFee',{get:function(){return DEL;},set:function(){},configurable:false});}catch(e){window.__delFee=DEL;}
  try{Object.defineProperty(window,'__outside',{get:function(){return false;},set:function(){},configurable:false});}catch(e){}
  function L(){var l=window.FLW_LANG||'ru';return T[l]?l:'ru';}
  try{Object.defineProperty(window,'__delLabel',{get:function(){return T[L()].del_label;},set:function(){},configurable:false});}catch(e){}
  function fmt(v){return Math.round(v).toLocaleString('ru-RU').replace(/,/g,' ').replace(/\\u00a0/g,' ')+' ₫';}
  function msg(){
    var t=T[L()], items=(window.Cart?Cart.items():[]), lines=[t.msg_hi,t.msg_city,'',t.msg_items];
    var sum=0;
    items.forEach(function(it,i){ var s=it.price*it.qty; sum+=s; lines.push((i+1)+'. '+it.name+' × '+it.qty+' — '+fmt(s)); });
    try{ if(window.FLW_GIFTS){ var g=FLW_GIFTS.orderText(items); if(g) lines.push(g); } }catch(e){}
    lines.push(t.msg_del+': '+fmt(DEL));
    lines.push(t.msg_total+': '+fmt(sum+DEL));
    lines.push(''); lines.push(t.msg_end);
    return lines.join('\\n');
  }
  function paint(){
    var t=T[L()], ko=(L()==='ko');
    document.getElementById('hcH').textContent=t.h; document.getElementById('hcP').textContent=t.p;
    var wa=document.getElementById('hcWa'), tg=document.getElementById('hcTg'), ig=document.getElementById('hcIg');
    wa.textContent='💬 '+t.wa; tg.textContent='✈️ '+t.tg; ig.textContent='📷 '+t.ig;
    var has=window.Cart&&Cart.items().length>0;
    document.getElementById('hcOrder').style.display=has?'':'none';
    var m=encodeURIComponent(msg());
    if(ko){ wa.href='https://open.kakao.com/o/seD8jkIi'; tg.href='https://pf.kakao.com/_zbwKX'; ig.href='https://instagram.com/nhatrang.kkot'; }
    else { wa.href='https://wa.me/37443529162?text='+m; tg.href='https://t.me/babaskin_o?text='+m; }
  }
  function copy(){ var t=msg(); try{ navigator.clipboard.writeText(t); }catch(e){} var n=document.getElementById('hcNote'); if(n){ n.textContent=T[L()].copied; } }
  ['hcWa','hcTg','hcIg'].forEach(function(id){ var a=document.getElementById(id); a.addEventListener('click',function(){ paint(); copy(); }); });
  document.addEventListener('cart:change',function(){ setTimeout(paint,0); });
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',function(){paint();}); else paint();
  setTimeout(paint,600);
})();
</script>
<!--/HCMC-ORDER-->
'''


def cart_page(s):
    box = CART_BOX.replace('__T__', json.dumps(CART_T, ensure_ascii=False))
    # блок ставим сразу перед формой оформления
    i = s.find('<div id="coform"')
    if i < 0:
        i = s.find('id="coform"')
        i = s.rfind('<', 0, i)
    s = s[:i] + '<!--HCMC-KEEP-->' + box + '<!--/HCMC-KEEP-->' + s[i:]
    # картинки товаров в корзине — от корня
    s = s.replace("'<img src=\"'+(it.img||\"\")+'\"", "'<img src=\"/'+String(it.img||\"\").replace(/^\\/+/,\"\")+'\"")
    # отдельная корзина для Хошимина задаётся в cart.js (по адресу /hcmc/)
    return s


# ---------------------------------------------------------------- общий вход
def apply(s, nt_path, lang, PR):
    if nt_path in ('index.html', 'index-en.html', 'index-kr.html'):
        s = replace_zones(s, lang)
        s = gifts_prices(s)
        if '<!--HCMC-BANNER-->' not in s:
            s = s.replace('</header>', '</header>' + banner(lang), 1)
    elif nt_path in ('catalog-ru.html', 'catalog-en.html', 'catalog-ko.html'):
        s = gifts_prices(s)
    elif nt_path == 'order.html':
        s = order_page(s)
    elif nt_path == 'cart.html':
        s = cart_page(s)
    elif nt_path in ('blog-ru.html', 'blog-en.html', 'blog-ko.html'):
        from hcmc_articles import blog_index
        s = blog_index(s, lang)
    return s
