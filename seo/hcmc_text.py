# -*- coding: utf-8 -*-
"""Текстовые правила хошиминской версии (вызывается из build_hcmc.py)."""
import re, json

DELIV = {'ru': '150 000 ₫', 'en': '150,000 VND', 'ko': '150,000동'}

# ---------------------------------------------------------------- фразы (до общей замены города)
RULES = {
 'ru': [
  (r'Онлайн-заказы — со следующего дня; срочная доставка сегодня — через оператора до (\d\d:\d\d)', r'Заказы принимает оператор в WhatsApp или Telegram; заказ на сегодня — до \1'),
  (r'Приём срочных заказов на сегодня завершён\. Онлайн-заказ — со следующего дня\.', 'Приём заказов на сегодня завершён — напишите оператору, доставим завтра.'),
  (r'— онлайн со следующего дня', '— заказ через оператора'),
  (r'доставим со следующего дня', 'доставим по Хошимину'),
  (r'Онлайн,? торт заказывается', 'Торт заказывается'),
  (r'(доставкой в отель) со следующего дня', r'\1'),
  (r'в номере, на пляже или дома', 'в номере, в ресторане или дома'),
  (r'бесплатная онлайн-доставка со следующего дня', 'доставка 150 000 ₫, заказ через оператора'),
  (r'; доставка со следующего дня\.', '; заказ через оператора.'),
  (r'(?:[Бб]есплатная )?[Дд]оставка (цветов|шаров|подарков|тортов|букетов) по Нячангу(?: — 150 000 ₫)? со следующего дня; заказ онлайн или через оператора\.', r'Доставка \1 по Хошимину — 150 000 ₫; заказ через оператора в WhatsApp или Telegram.'),
  (r' со следующего дня; заказ онлайн или через оператора\.', '; заказ через оператора в WhatsApp или Telegram.'),
  (r'> со следующего дня</span>', '> заказ через оператора</span>'),
  (r'(Торт заказывается|Добавляется к заказу) онлайн только вместе', r'\1 только вместе'),
  (r'заказывается онлайн только вместе', 'заказывается только вместе'),
  (r'Онлайн-заказы доставляем со следующего дня\. Срочно на сегодня — через оператора до (\d\d:\d\d)\.', r'Заказы принимает оператор в WhatsApp или Telegram. Заказ на сегодня — до \1.'),
  (r'Онлайн-заказ со следующего дня, срочно сегодня — через оператора до (\d\d:\d\d)\.', r'Заказ через оператора, на сегодня — до \1.'),
  (r'срочный приём на сегодня закрыт — онлайн-заказ на завтра', 'приём заказов на сегодня закрыт — напишите оператору, доставим завтра'),
  (r'[Бб]есплатно по городу, (?:онлайн-заказ|заказ онлайн) со следующего дня', 'Доставка по городу — 150 000 ₫, заказ через оператора'),
  (r'[Бб]есплатно по городу', 'Доставка по городу — 150 000 ₫'),
  (r'(?:онлайн-заказ|заказ онлайн) со следующего дня', 'заказ через оператора'),
  # доставка в отели / зоны / Камрань
  (r'Привезём (\S+) в [^.<"]*? и другие отели Нячанга[^.<"]*\.(?:\s*Аэропорт[^.<"]*\.)?', r'Привезём \1 в отель, на виллу или по любому адресу в Хошимине.'),
  (r'Да, доставляем( торты)? в отели Нячанга и Камрани, включая [^.<"]*\.', r'Да, доставляем\1 в отели Хошимина.'),
  (r'\s*\((?:в )?Камрань[^)]*\)', ''),
  (r'Работаем ежедневно · Нячанг (\d\d:\d\d–\d\d:\d\d) · Камрань \d\d:\d\d–\d\d:\d\d', r'Работаем ежедневно · Хошимин \1'),
  (r'ежедневно · Камрань \d\d:\d\d–\d\d:\d\d', 'ежедневно'),
  (r'[Кк]амрань: доставка[^<]*?\(оплачивается отдельно\)\.?', ''),
  (r'Южные пригороды [^<"]*?вне зоны', 'Доставка в любой район Хошимина — 150 000 ₫'),
  (r'По Нячангу доставка бесплатная\.', 'Доставка по Хошимину — 150 000 ₫.'),
  (r'Бесплатная доставка цветов по Нячангу', 'Доставка цветов по Хошимину — 150 000 ₫'),
  (r'[Бб]есплатная доставка по всему Нячангу', 'Доставка по Хошимину — 150 000 ₫'),
  (r'[Бб]есплатная доставка по Нячангу', 'Доставка по Хошимину — 150 000 ₫'),
  (r'[Бб]есплатная доставка по центру( города| Нячанга)?', 'Доставка по Хошимину — 150 000 ₫'),
  (r'[Бб]есплатно по Нячангу', 'доставка 150 000 ₫'),
  (r'[Бб]есплатная доставка по городу\.?', 'Доставка по городу — 150 000 ₫.'),
  # онлайн-заказ закрыт → через оператора
  (r'Онлайн-форма принимает доставку со следующего дня, слоты — с (\d\d:\d\d) до (\d\d:\d\d)\.', r'Заказ принимает оператор в WhatsApp или Telegram; доставляем ежедневно с \1 до \2, заказ на сегодня — до 17:00.'),
  (r'Онлайн-доставка со следующего дня, слоты (\d\d:\d\d–\d\d:\d\d)', r'Доставка ежедневно \1, заказ на сегодня — до 17:00'),
  (r'[Оо]нлайн-доставка по Нячангу со следующего дня', 'Доставка по Хошимину'),
  (r'[Оо]нлайн-доставка в Нячанге со следующего дня', 'Доставка по Хошимину'),
  (r'([Дд])оставка по Нячангу со следующего дня', r'\1оставка по Хошимину'),
  (r'доставим по Нячангу со следующего дня', 'доставим по Хошимину'),
  (r'[Оо]нлайн-доставка со следующего дня', 'заказ через оператора'),
  (r'Оформить онлайн доставку', 'Оформить заказ'),
  (r'Оформить онлайн заказ', 'Заказать через оператора'),
  (r'выберите букеты, шары или наборы, оплатите онлайн — подтвердим за 10 минут и доставим ко времени',
   'соберите заказ в корзине и отправьте оператору в WhatsApp или Telegram — подтвердим и доставим ко времени'),
  (r'[Бб]есплатная онлайн-доставка по городу со следующего дня\.', 'Доставка по городу — 150 000 ₫, заказ через оператора.'),
  (r'Онлайн-заказы доставляем со следующего дня\.', 'Заказы принимает оператор в WhatsApp или Telegram.'),
  (r'[Оо]нлайн-доставка (обоих букетов|букета|набора|шаров|торта) по Нячангу со следующего дня', r'Доставка \1 по Хошимину'),
  (r'(привезём и запустим|доставим|привезём) по Нячангу со следующего дня', r'\1 по Хошимину'),
  (r'(— 150 000 ₫) со следующего дня', r'\1'),
  (r', заказ онлайн или через оператора', ', заказ через оператора'),
  (r'Доставка со следующего дня только вместе', 'Доставка только вместе'),
  (r'Доставка со следующего дня\.', 'Заказ через оператора.'),
  (r'(в|по) Нячанг(е|у) и Камрани', r'\1 Нячанг\2'),
  (r'Нячанга и Камрани', 'Нячанга'),
 ],
 'en': [
  (r'Online orders start next day; urgent delivery today is available via an operator until (\d\d:\d\d)\.', r'Orders are taken by our operator on WhatsApp or Telegram; same-day orders until \1.'),
  (r'Urgent orders for today are closed\. Online delivery starts from the next day\.', 'Orders for today are closed — message our operator for delivery tomorrow.'),
  (r'Online, a cake is ordered', 'A cake is ordered'),
  (r'in a hotel room, on the beach or at home', 'in a hotel room, at a restaurant or at home'),
  (r'[Ff]ree (?:flower |balloon |gift |cake |bouquet )?delivery (?:across|in|within) Nha Trang from the next day; order online or via WhatsApp\.', 'Delivery across Ho Chi Minh City — 150,000 VND; order via WhatsApp or Telegram.'),
  (r'(?: —)? ?\(?150,000 VND\)? from the next day; order online or via WhatsApp\.', ' — 150,000 VND; order via WhatsApp or Telegram.'),
  (r' from the next day; order online or via WhatsApp\.', '; order via WhatsApp or Telegram.'),
  (r'> from the next day</span>', '> order via operator</span>'),
  (r'can be ordered online only together', 'can be ordered only together'),
  (r'Added to an online order only together', 'Added to an order only together'),
  (r'Online orders are delivered from the next day\. Urgent delivery today — via an operator until (\d\d:\d\d)\.', r'Orders are taken by our operator on WhatsApp or Telegram. Same-day orders — until \1.'),
  (r'urgent orders for today are closed — order online for tomorrow', 'orders for today are closed — message our operator for tomorrow'),
  (r'[Ff]ree in Nha Trang', 'delivery 150,000 VND'),
  (r'(\s)Order online</a>', r'\1Order via operator</a>'),
  (r'[Ff]ree city delivery from the next day', 'Delivery across the city — 150,000 VND, order via our operator'),
  (r'[Ff]ree delivery in town, (?:online )?orders? from the next day', 'Delivery across the city — 150,000 VND, order via our operator'),
  (r'We deliver (the cake |the order |it |them )?to [^.<"]*? and other hotels within Nha Trang[^.<"]*\.(?:\s*The airport[^.<"]*\.)?', r'We deliver \1to hotels, villas and any address in Ho Chi Minh City.'),
  (r'Yes, we deliver( cakes)? to hotels in Nha Trang and Cam Ranh, including [^.<"]*\.', r'Yes, we deliver\1 to hotels in Ho Chi Minh City.'),
  (r'\s*\(Cam Ranh[^)]*\)', ''),
  (r'Open daily · Nha Trang (\d\d:\d\d–\d\d:\d\d) · Cam Ranh \d\d:\d\d–\d\d:\d\d', r'Open daily · Ho Chi Minh City \1'),
  (r'daily · Cam Ranh \d\d:\d\d–\d\d:\d\d', 'daily'),
  (r'[Cc]am [Rr]anh: delivery fee[^<]*?\(charged separately\)\.?', ''),
  (r'Southern suburbs [^<"]*?excluded', 'Delivery to any district of Ho Chi Minh City — 150,000 VND'),
  (r'Delivery within Nha Trang is free\.', 'Delivery across Ho Chi Minh City costs 150,000 VND.'),
  (r'[Ff]ree delivery across Nha Trang', 'Delivery across Ho Chi Minh City — 150,000 VND'),
  (r'[Ff]ree Nha Trang delivery', 'Delivery across Ho Chi Minh City (150,000 VND)'),
  (r'[Ff]ree delivery in Nha Trang', 'Delivery in Ho Chi Minh City — 150,000 VND'),
  (r'[Ff]ree delivery (?:in|to) (?:the )?(?:city )?cent(?:re|er)(?: of Nha Trang)?', 'Delivery across Ho Chi Minh City — 150,000 VND'),
  (r'[Ff]ree delivery across the city\.?', 'Delivery across the city — 150,000 VND.'),
  (r'The online form accepts delivery from the next day, with slots from (\d\d:\d\d) to (\d\d:\d\d)\.', r'Orders are taken by our operator on WhatsApp or Telegram; we deliver daily from \1 to \2, same-day orders until 17:00.'),
  (r'Online delivery is available from the next day, with time slots from (\d\d:\d\d) to (\d\d:\d\d)\.', r'Orders are taken by our operator on WhatsApp or Telegram; we deliver daily from \1 to \2, same-day orders until 17:00.'),
  (r'Online delivery from the next day, with slots from (\d\d:\d\d) to (\d\d:\d\d)', r'Delivery daily from \1 to \2, same-day orders until 17:00'),
  (r'[Oo]nline delivery (?:from the next day )?(?:in|across) Nha Trang(?: from the next day)?', 'Delivery across Ho Chi Minh City'),
  (r'online delivery from the next day in Nha Trang', 'delivery across Ho Chi Minh City'),
  (r'delivery (?:in|across|within) Nha Trang from the next day', 'delivery across Ho Chi Minh City'),
  (r'[Oo]nline delivery from the next day', 'order via our operator'),
  (r'Place an online order', 'Order via our operator'),
  (r'Order delivery online', 'Place an order'),
  (r'Online orders from the next day, urgent today via an operator until (\d\d:\d\d)\.', r'Orders via our operator, same-day until \1.'),
  (r'[Ff]ree online delivery across the city from the next day\.', 'Delivery across the city — 150,000 VND, order via our operator.'),
  (r'Free city delivery\. Online orders are delivered from the next day\.', 'Delivery across the city — 150,000 VND. Orders are taken by our operator.'),
  (r'Online delivery starts the next day\.', 'Orders are taken by our operator.'),
  (r'\) from the next day', ')'),
  (r' from the next day([;,])', r'\1'),
  (r'([Dd])elivery from the next day', r'\1elivery via our operator'),
  (r'in Nha Trang and Cam Ranh', 'in Nha Trang'),
  (r'Nha Trang and Cam Ranh', 'Nha Trang'),
 ],
 'ko': [
  (r'온라인 주문은 다음 날부터, 오늘 긴급 배송은 (\d\d:\d\d)까지 상담원을 통해 주문할 수 있습니다\.', r'주문은 카카오톡 상담원이 받으며, 당일 배송은 \1까지 주문할 수 있습니다.'),
  (r'— 온라인 주문은 다음 날부터 배달', '— 카카오톡 상담원 주문'),
  (r'온라인 주문 다음 날부터 배달', '호치민 배달'),
  (r'온라인 주문은 다음 날부터[^.<"\']*\.', '카카오톡으로 주문하세요.'),
  (r'(?:껌런|깜란|캄란|깜라인): 배달비[^<"]*?\(별도 청구\)\.?', ''),
  (r'모두 다음 날 호텔 배달 가능합니다', '모두 호텔로 배달 가능합니다'),
  (r'온라인에서는 (꽃다발·풍선 또는 세트와 함께 주문됩니다)', r'케이크는 \1'),
  (r'호텔, 해변, 집에서', '호텔, 레스토랑, 집에서'),
  (r'매일 · 깜라인 \d\d:\d\d–\d\d:\d\d', '매일'),
  (r'온라인 배달은 주문 다음 날부터, (\d\d:\d\d)~(\d\d:\d\d)', r'매일 \1~\2 배달, 당일 주문 17:00까지'),
  (r'온라인 배달은 다음 날부터', '카카오톡 상담원 주문'),
  (r'> 주문 다음 날부터</span>', '> 상담원 주문</span>'),
  (r'온라인 주문하기', '주문하기'),
  (r'함께만 온라인 주문이 가능합니다', '함께만 주문할 수 있습니다'),
  (r'함께만 온라인 주문에 추가할 수 있습니다', '함께만 주문에 추가할 수 있습니다'),
  (r', 온라인 주문은 다음 날부터; 카카오톡 상담\.', '; 카카오톡 상담원 주문.'),
  (r'온라인 주문은 다음 날부터 배달, 오늘 긴급 배송은 (\d\d:\d\d)까지 상담원 주문\.', r'주문은 카카오톡 상담원이 받습니다. 당일 배송은 \1까지.'),
  (r'온라인 주문은 다음 날부터 배달합니다\. 오늘 긴급 배송 — (\d\d:\d\d)까지 상담원 주문\.', r'주문은 카카오톡 상담원이 받습니다. 당일 배송은 \1까지.'),
  (r'시내 무료 (꽃)?배달은 온라인 주문 다음 날부터, 카카오톡으로 (?:상담|주문)합니다\.', r'\1배달비 150,000동, 카카오톡으로 주문합니다.'),
  (r'시내 무료 (꽃)?배달은 온라인 주문 다음 날부터 가능합니다\.', r'\1배달비 150,000동, 카카오톡으로 주문합니다.'),
  (r'시내 무료 (꽃)?배달은 온라인 주문 다음 날부터 가능하며', r'\1배달비 150,000동이며'),
  (r'시내 무료 (꽃)?배달은 온라인 주문 다음 날부터', r'\1배달비 150,000동'),
  (r'오늘 긴급 주문은 마감되었습니다 — 내일 배송은 온라인 주문', '오늘 주문은 마감되었습니다 — 내일 배송은 카카오톡으로 문의하세요'),
  (r'네, [^<"]*?을 포함한 나트랑·깜라인 호텔로( 케이크를)? 배달합니다\.', r'네, 호치민 호텔로\1 배달합니다.'),
  (r'네, [^<"]*?를 포함한 나트랑·깜라인 호텔로( 케이크를)? 배달합니다\.', r'네, 호치민 호텔로\1 배달합니다.'),
  (r'\s*\(깜라인[^)]*\)', ''),
  (r'[^.<"]*? 및 나트랑, Bãi Dài, 북부 깜라인의 배달 구역 내 호텔로( 케이크를)? 배달합니다\.(?:\s*공항과 공항 남쪽은 배달 제외 구역입니다\.)?', lambda m: '호치민의 호텔, 빌라, 원하시는 주소로' + (m.group(1) or '') + ' 배달합니다.'),
  (r'매일 운영 · 나트랑 (\d\d:\d\d–\d\d:\d\d) · 깜라인 \d\d:\d\d–\d\d:\d\d', r'매일 운영 · 호치민 \1'),
  (r'남부 교외[^<"]*?배달 제외', '호치민 전 지역 배달 — 150,000동'),
  (r'나트랑 시내는 무료입니다\.', '호치민 배달비는 150,000동입니다.'),
  (r'나트랑 전역 무료 배송', '호치민 배달 150,000동'),
  (r'나트랑 시내 무료 배달', '호치민 배달 150,000동'),
  (r'냐짱 시내 무료 배달', '호치민 배달 150,000동'),
  (r'나트랑 무료 배송', '호치민 배달 150,000동'),
  (r'나트랑 무료 배달', '호치민 배달 150,000동'),
  (r'온라인 배달은 주문 다음 날부터 가능하며, 배달 시간은 (\d\d:\d\d)~(\d\d:\d\d)입니다\.', r'주문은 카카오톡으로 상담원에게 보내 주세요. 배달 시간은 매일 \1~\2이며, 당일 주문은 17:00까지입니다.'),
  (r'나트랑 주문 다음 날부터 배달', '호치민 배달'),
  (r'온라인 주문은 다음 날부터, 오늘 긴급 배송은 (\d\d:\d\d)까지 상담원 주문\.', r'주문은 카카오톡 상담원이 받습니다. 당일 배송은 \1까지.'),
  (r'온라인 주문은 다음 날부터 (?:가능합니다|배달합니다)\.', '주문은 카카오톡 상담원이 받습니다.'),
  (r'온라인 주문 다음 날부터 배달합니다\.', '카카오톡으로 주문하세요.'),
  (r'함께 다음 날부터 배달합니다', '함께 배달합니다'),
  (r'함께 다음 날 배달', '함께 배달'),
  (r'시내 무료 배달', '배달비 150,000동'),
  (r'나트랑·깜라인', '나트랑'),
 ],
}

CITY = {
 'ru': [
  (r'Surprise Service Nha Trang', 'Surprise Service Ho Chi Minh'),
  (r'NhaTrang Flowers', 'Surprise Service Ho Chi Minh'),
  (r'Нячанг(е|а|у|ом)?', lambda m: 'Хошимин' + (m.group(1) or '')),
  (r'нячанг(е|а|у|ом)?', lambda m: 'хошимин' + (m.group(1) or '')),
  (r'НЯЧАНГ', 'ХОШИМИН'),
  (r'Nha Trang', 'Ho Chi Minh City'),
  (r'나트랑', '호치민'),
 ],
 'en': [
  (r'Surprise Service Nha Trang', 'Surprise Service Ho Chi Minh'),
  (r'NhaTrang Flowers', 'Surprise Service Ho Chi Minh'),
  (r'Nha Trang(?! City)', 'Ho Chi Minh City'),
  (r'NHA TRANG', 'HO CHI MINH CITY'),
  (r'Нячанг(е|а|у|ом)?', lambda m: 'Хошимин' + (m.group(1) or '')),
  (r'나트랑', '호치민'),
 ],
 'ko': [
  (r'Surprise Service Nha Trang', 'Surprise Service Ho Chi Minh'),
  (r'NhaTrang Flowers', 'Surprise Service Ho Chi Minh'),
  (r'Surprise Service 나트랑', 'Surprise Service 호치민'),
  (r'나트랑', '호치민'),
  (r'냐짱', '호치민'),
  (r'Nha Trang', 'Ho Chi Minh City'),
  (r'Нячанг(е|а|у|ом)?', lambda m: 'Хошимин' + (m.group(1) or '')),
 ],
}


def apply_text(s, lang):
    for p, r in RULES[lang]:
        s = re.sub(p, r, s)
    # в многоязычных кусках (корзина, featured.js) — правила всех языков
    for l2 in ('ru', 'en', 'ko'):
        if l2 != lang:
            for p, r in RULES[l2]:
                s = re.sub(p, r, s)
    for l2 in [lang] + [x for x in ('ru', 'en', 'ko') if x != lang]:
        for p, r in CITY[l2]:
            s = re.sub(p, r, s)
    s = s.replace('Ho Chi Minh City City', 'Ho Chi Minh City')
    return s


def featured_prices(s, PR):
    from build_hcmc import fmt_sp, sub_line
    m = re.search(r'(var PRODUCTS = )(\[.*?\])(;)', s, flags=re.S)
    if not m:
        return s
    arr = json.loads(m.group(2))
    out = []
    for p in arr:
        if 'kolyask' in p.get('slug', ''):
            continue
        nt, hc = PR.get(p['slug'], (None, None))
        for l in ('ru', 'en', 'ko'):
            o = p.get(l)
            if not isinstance(o, dict):
                continue
            if hc and nt != hc:
                cur = {'ru': ' донгов', 'en': ' VND', 'ko': ' 동'}[l]
                o['price'] = fmt_sp(hc) + cur
                o['sub'] = sub_line(hc, l)
            for k in ('name', 'desc', 'alt'):
                if isinstance(o.get(k), str):
                    o[k] = apply_text(o[k], l)
        out.append(p)
    return s[:m.start()] + m.group(1) + json.dumps(out, ensure_ascii=False) + m.group(3) + s[m.end():]


def page_blocks(s, nt_path, lang, PR):
    """Точечные блоки отдельных страниц (главные, корзина, как заказать)."""
    import hcmc_blocks
    return hcmc_blocks.apply(s, nt_path, lang, PR)
