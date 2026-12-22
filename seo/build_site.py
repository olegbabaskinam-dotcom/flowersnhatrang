# -*- coding: utf-8 -*-
"""
Генератор страниц сайта из seo/products.csv.
Создаёт:
  catalog/<slug>-{ru,en,ko}.html   — страницы товаров (галерея 7-8 фото готова)
  catalog-{ru,en,ko}.html          — витрина каталога (все товары)
  blog-{ru,en,ko}.html             — витрина блога (пока пусто)
Шапка/подвал/стили берутся из общего шаблона, совпадают с index.html.
Запуск:  python3 seo/build_site.py
"""
import os, csv, re, html, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRODUCTS = os.path.join(HERE, "products.csv")
CATALOG_DIR = os.path.join(ROOT, "catalog")
os.makedirs(CATALOG_DIR, exist_ok=True)

WA = "https://wa.me/37443529162"
TG = "https://t.me/babaskin_o"
# Корейская аудитория не пользуется WhatsApp/Telegram — только KakaoTalk + KO Instagram
KAKAO = "https://pf.kakao.com/_zbwKX"
KAKAO_DIRECT = "https://open.kakao.com/o/seD8jkIi"
IG_KO = "https://instagram.com/nhatrang.kkot"
IG_RU = "https://instagram.com/surprise_service_nhatrang"
CART_ARIA = {"ru": "Корзина", "en": "Cart", "ko": "장바구니"}
DOMAIN = "https://flowers-nha-trang.online"

HOTELS = [
    "Muong Thanh Luxury", "Sheraton Nha Trang", "InterContinental", "Novotel",
    "Mercure", "Sunrise Nha Trang", "Havana Nha Trang", "Diamond Bay",
    "Liberty Central", "Premier Havana", "Galina Hotel", "Ariyana",
    "Potique Hotel", "Selectum Noa Resort", "Mövenpick", "Radisson Blu",
    "Alma Resort", "Fusion Resort", "The Anam", "Duyen Ha Resort", "Cam Ranh Riviera",
]

# SVG-иконки мессенджеров (как в index.html)
WA_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="1em" height="1em" style="display:inline-block;vertical-align:-.125em"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>'
TG_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="1em" height="1em" style="display:inline-block;vertical-align:-.125em"><path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg>'
IG_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="1em" height="1em" style="display:inline-block;vertical-align:-.125em"><path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 1 0 0 12.324 6.162 6.162 0 0 0 0-12.324zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.406-11.845a1.44 1.44 0 1 0 0 2.881 1.44 1.44 0 0 0 0-2.881z"/></svg>'
KAKAO_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="1em" height="1em" style="display:inline-block;vertical-align:-.125em"><path d="M12 3C6.477 3 2 6.463 2 10.74c0 2.74 1.83 5.146 4.59 6.51-.2.74-.73 2.66-.836 3.072-.13.51.187.503.394.366.163-.107 2.6-1.766 3.66-2.487.71.105 1.444.16 2.192.16 5.523 0 10-3.463 10-7.74S17.523 3 12 3z"/></svg>'
ORDER_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 576 512" fill="currentColor" width="1em" height="1em" style="display:inline-block;vertical-align:-.125em"><path d="M0 24C0 10.7 10.7 0 24 0L69.5 0c22 0 41.5 12.8 50.6 32l411 0c26.3 0 45.5 25 38.6 50.4l-41 152.3c-8.5 31.4-37 53.3-69.5 53.3l-288.5 0 5.4 28.5c2.2 11.3 12.1 19.5 23.6 19.5L488 328c13.3 0 24 10.7 24 24s-10.7 24-24 24l-288.3 0c-34.6 0-64.3-24.6-70.7-58.5L77.4 54.5c-.7-3.8-4-6.5-7.9-6.5L24 48C10.7 48 0 37.3 0 24zM128 464a48 48 0 1 1 96 0 48 48 0 1 1 -96 0zm336-48a48 48 0 1 1 0 96 48 48 0 1 1 0-96z"/></svg>'

def contact_links(lang):
    """Иконки соцсетей для шапки/футера по языку (KO: Kakao + KO Instagram)."""
    if lang == "ko":
        return [(KAKAO, "KakaoTalk", KAKAO_SVG), (IG_KO, "Instagram", IG_SVG)]
    return [(WA, "WhatsApp", WA_SVG), (TG, "Telegram", TG_SVG)]

def order_contacts(lang, t):
    """Кнопки заказа (url, подпись, иконка) по языку."""
    if lang == "ko":
        return [(KAKAO, t["order_kakao"], KAKAO_SVG), (IG_KO, t["order_ig"], IG_SVG)]
    return [(WA, t["order_wa"], WA_SVG), (TG, t["order_tg"], TG_SVG)]

# Иконки (FontAwesome-пути, как на сайте)
IC_CHECK = '<svg viewBox="0 0 448 512" fill="currentColor" width="1em" height="1em"><path d="M438.6 105.4c12.5 12.5 12.5 32.8 0 45.3l-256 256c-12.5 12.5-32.8 12.5-45.3 0l-128-128c-12.5-12.5-12.5-32.8 0-45.3s32.8-12.5 45.3 0L160 338.7 393.4 105.4c12.5-12.5 32.8-12.5 45.3 0z"/></svg>'
IC_TRUCK = '<svg viewBox="0 0 640 512" fill="currentColor" width="1em" height="1em"><path d="M112 0C85.5 0 64 21.5 64 48V96H16c-8.8 0-16 7.2-16 16s7.2 16 16 16H64 272c8.8 0 16 7.2 16 16s-7.2 16-16 16H64 48c-8.8 0-16 7.2-16 16s7.2 16 16 16H64 240c8.8 0 16 7.2 16 16s-7.2 16-16 16H64V416c0 53 43 96 96 96s96-43 96-96H384c0 53 43 96 96 96s96-43 96-96h32c17.7 0 32-14.3 32-32V288 256 237.3c0-17-6.7-33.3-18.7-45.3L512 114.7c-12-12-28.3-18.7-45.3-18.7H416V48c0-26.5-21.5-48-48-48H112zM544 237.3V256H416V160h50.7L544 237.3zM160 368a48 48 0 1 1 0 96 48 48 0 1 1 0-96zm272 48a48 48 0 1 1 96 0 48 48 0 1 1 -96 0z"/></svg>'
IC_CLOCK = '<svg viewBox="0 0 512 512" fill="currentColor" width="1em" height="1em"><path d="M256 0a256 256 0 1 1 0 512A256 256 0 1 1 256 0zM232 120V256c0 8 4 15.5 10.7 20l96 64c11 7.4 25.9 4.4 33.3-6.7s4.4-25.9-6.7-33.3L280 243.2V120c0-13.3-10.7-24-24-24s-24 10.7-24 24z"/></svg>'
IC_CARD = '<svg viewBox="0 0 576 512" fill="currentColor" width="1em" height="1em"><path d="M64 32C28.7 32 0 60.7 0 96v32H576V96c0-35.3-28.7-64-64-64H64zM576 224H0V416c0 35.3 28.7 64 64 64H512c35.3 0 64-28.7 64-64V224zM112 352h64c8.8 0 16 7.2 16 16s-7.2 16-16 16H112c-8.8 0-16-7.2-16-16s7.2-16 16-16z"/></svg>'
IC_HOTEL = '<svg viewBox="0 0 512 512" fill="currentColor" width="1em" height="1em"><path d="M0 64C0 46.3 14.3 32 32 32H480c17.7 0 32 14.3 32 32s-14.3 32-32 32V448c17.7 0 32 14.3 32 32s-14.3 32-32 32H304V464c0-26.5-21.5-48-48-48s-48 21.5-48 48v48H32c-17.7 0-32-14.3-32-32s14.3-32 32-32V96C14.3 96 0 81.7 0 64zm128 80v32c0 8.8 7.2 16 16 16h32c8.8 0 16-7.2 16-16V144c0-8.8-7.2-16-16-16H144c-8.8 0-16 7.2-16 16zm160-16c-8.8 0-16 7.2-16 16v32c0 8.8 7.2 16 16 16h32c8.8 0 16-7.2 16-16V144c0-8.8-7.2-16-16-16H288zM128 240v32c0 8.8 7.2 16 16 16h32c8.8 0 16-7.2 16-16V240c0-8.8-7.2-16-16-16H144c-8.8 0-16 7.2-16 16zm160-16c-8.8 0-16 7.2-16 16v32c0 8.8 7.2 16 16 16h32c8.8 0 16-7.2 16-16V240c0-8.8-7.2-16-16-16H288z"/></svg>'
IC_FLOWER = '<svg viewBox="0 0 512 512" fill="currentColor" width="1em" height="1em"><path d="M256 96a64 64 0 1 1 128 0 64 64 0 1 1 -128 0zm0 320a64 64 0 1 1 128 0 64 64 0 1 1 -128 0zM128 256a64 64 0 1 1 0 128 64 64 0 1 1 0-128zm256 0a64 64 0 1 1 0 128 64 64 0 1 1 0-128zM256 224a32 32 0 1 1 0 64 32 32 0 1 1 0-64z"/><path d="M192 96a64 64 0 1 1 128 0A64 64 0 1 1 192 96z"/></svg>'
IC_STAR = '<svg viewBox="0 0 576 512" fill="currentColor" width="1em" height="1em"><path d="M316.9 18C311.6 7 300.4 0 288.1 0s-23.4 7-28.8 18L195 150.3 51.4 171.5c-12 1.8-22 10.2-25.7 21.7s-.7 24.2 7.9 32.7L137.8 329 113.2 474.7c-2 12 3 24.2 12.9 31.3s23 8 33.8 2.3l128.3-68.5 128.3 68.5c10.8 5.7 23.9 4.9 33.8-2.3s14.9-19.3 12.9-31.3L438.5 329 542.7 225.9c8.6-8.5 11.7-21.2 7.9-32.7s-13.7-19.9-25.7-21.7L381.2 150.3 316.9 18z"/></svg>'

LANGS = ["ru", "en", "ko"]
# имя файла главной для каждого языка
HOME = {"ru": "index.html", "en": "index-en.html", "ko": "index-kr.html"}
# имя файла страницы шаров для каждого языка (ru = balloons.html)
BALLOONS = {"ru": "balloons.html", "en": "balloons-en.html", "ko": "balloons-kr.html"}
# отдельная страница тортов (с 05.07.2026) — как шары, свой лендинг
CAT_LANDING = {"flowers": "cvety", "balloons": "balloons", "gifts": "podarki", "decor": "prazdnik"}
LANDING_SUF = {"ru": ".html", "en": "-en.html", "ko": "-kr.html"}
CAT_NAV = {"ru": [("flowers", "💐 Цветы"), ("balloons", "🎈 Шары"), ("gifts", "🎁 Подарки"), ("decor", "🎉 Оформление")],
           "en": [("flowers", "💐 Flowers"), ("balloons", "🎈 Balloons"), ("gifts", "🎁 Gifts"), ("decor", "🎉 Party decor")],
           "ko": [("flowers", "💐 꽃"), ("balloons", "🎈 풍선"), ("gifts", "🎁 선물"), ("decor", "🎉 파티 데코")]}
CAKES = {"ru": "torty.html", "en": "torty-en.html", "ko": "torty-kr.html"}
# отдельная страница подарочных наборов (с 14.07.2026) — как торты/шары, свой лендинг
NABORY = {"ru": "nabory.html", "en": "nabory-en.html", "ko": "nabory-kr.html"}
HREFLANG = {"ru": "ru", "en": "en", "ko": "ko"}
HTML_LANG = {"ru": "ru", "en": "en", "ko": "ko"}
# Название бренда по языкам. С 05.07.2026 фокус на русскоязычную аудиторию:
# на RU везде «Русскоязычная доставка…», EN/KO остаются «NhaTrang Flowers» (дубли).
BRAND = {"ru": "Русскоязычная доставка цветов, шаров и подарков в Нячанге",
         "en": "NhaTrang Flowers", "ko": "NhaTrang Flowers"}

# Подписи интерфейса
T = {
    "ru": {
        "site_sub": "Русскоязычная доставка цветов, шаров<br>и подарков в Нячанге",
        "nav_home": "Главная", "nav_catalog": "Каталог", "nav_articles": "Статьи", "nav_balloons": "🎈 Шары", "nav_cakes": "🎂 Торты", "nav_nabory": "🎁 Наборы",
        "catalog_h1": "Каталог цветов и букетов в Нячанге",
        "catalog_sub": "Розы, букеты, корзины и гелиевые шары с ценами и бесплатной доставкой по Нячангу со следующего дня.",
        "order_wa": "заказать в WhatsApp", "order_tg": "заказать в Telegram",
        "order_kakao": "заказать в KakaoTalk", "order_ig": "заказать в Instagram",
        "composition": "Описание", "delivery": "Доставка и оплата",
        "related": "Похожие букеты", "faq": "Частые вопросы",
        "back": "← весь каталог", "details": "подробнее",
        "blog_h1": "Статьи", "blog_sub": "Полезные статьи о цветах, поводах и традициях Вьетнама.",
        "blog_soon": "Скоро здесь появятся статьи. Загляните позже 🌸",
        "del_text": "Онлайн-заказ — со следующего дня. Нячанг — бесплатно; южные пригороды — +300 000 ₫; Bãi Dài и северная Камрань — +600 000 ₫. В аэропорт, южнее аэропорта и на острова не доставляем.",
        "hotel_text": "Привезём букет в {hotel} и другие отели Нячанга, Bãi Dài и северной Камрани в пределах зоны. Аэропорт и территории южнее не обслуживаем. Связываемся с получателем и передаём заказ из рук в руки; если получателя нет на месте — оставляем на ресепшене по номеру комнаты, получатель забирает его там.",
        "faq_q1": "Можно ли доставить букет в отель?",
        "faq_a1": "Да, доставляем в отели Нячанга и Камрани, включая {hotel}. Связываемся с получателем и передаём заказ из рук в руки; если получателя нет на месте — оставляем на ресепшене по номеру комнаты, получатель забирает его там.",
        "faq_q2": "Когда возможна ближайшая доставка?",
        "faq_a2": "Онлайн-форма принимает доставку со следующего дня, слоты — с 07:00 до 21:00 (в Камрань — с 07:00 до 20:00). По центру Нячанга доставка бесплатная.",
        "faq_q3": "Как оплатить?",
        "faq_a3": "Принимаем донги, рубли, доллары, USDT, переводы с карт банков стран СНГ (Казахстан, Кыргызстан — от 1 000 000 ₫, через оператора) и наличные. Напишите в WhatsApp или Telegram — подскажем удобный способ.",
    },
    "en": {
        "site_sub": "Flower & balloon delivery<br>in Nha Trang",
        "nav_home": "Home", "nav_catalog": "Catalog", "nav_articles": "Articles", "nav_balloons": "🎈 Balloons", "nav_cakes": "🎂 Cakes", "nav_nabory": "🎁 Gift sets",
        "catalog_h1": "Flower & Bouquet Catalog in Nha Trang",
        "catalog_sub": "Roses, bouquets, baskets and helium balloons with prices and free Nha Trang delivery from the next day.",
        "order_wa": "order on WhatsApp", "order_tg": "order on Telegram",
        "order_kakao": "order on KakaoTalk", "order_ig": "order on Instagram",
        "composition": "Description", "delivery": "Delivery & payment",
        "related": "Similar bouquets", "faq": "FAQ",
        "back": "← back to catalog", "details": "details",
        "blog_h1": "Articles", "blog_sub": "Helpful articles about flowers, occasions and Vietnamese traditions.",
        "blog_soon": "Articles are coming soon. Check back later 🌸",
        "del_text": "Online delivery starts the next day. Nha Trang is free; southern suburbs +300,000 VND; Bãi Dài and northern Cam Ranh +600,000 VND. No delivery to the airport, south of it or to islands.",
        "hotel_text": "We deliver to {hotel} and other hotels within Nha Trang, Bãi Dài and northern Cam Ranh. The airport and locations south of it are outside our delivery area. We contact the recipient and hand the order over in person; if the recipient isn’t there, we leave it at reception under the room number and they pick it up there.",
        "faq_q1": "Can you deliver to a hotel?",
        "faq_a1": "Yes, we deliver to hotels in Nha Trang and Cam Ranh, including {hotel}. We contact the recipient and hand the order over in person; if the recipient isn’t there, we leave it at reception under the room number and they pick it up there.",
        "faq_q2": "When is the earliest delivery?",
        "faq_a2": "Online delivery is available from the next day, with time slots from 07:00 to 21:00 (Cam Ranh 07:00–20:00). Delivery in central Nha Trang is free.",
        "faq_q3": "How can I pay?",
        "faq_a3": "We accept VND, USD, RUB, USDT, CIS bank card transfers (Kazakhstan, Kyrgyzstan — from 1,000,000 ₫, via our operator) and cash. Message us on WhatsApp or Telegram and we'll suggest the easiest option.",
    },
    "ko": {
        "site_sub": "나트랑 꽃 & 풍선<br>배달 서비스",
        "nav_home": "홈", "nav_catalog": "카탈로그", "nav_articles": "블로그", "nav_balloons": "🎈 풍선", "nav_cakes": "🎂 케이크", "nav_nabory": "🎁 선물 세트",
        "catalog_h1": "나트랑 꽃배달 카탈로그",
        "catalog_sub": "장미, 꽃다발, 꽃바구니와 헬륨풍선 가격을 확인하고 온라인 주문 다음 날부터 무료 시내 배달을 이용하세요.",
        "order_wa": "WhatsApp으로 주문", "order_tg": "Telegram으로 주문",
        "order_kakao": "카카오톡으로 주문", "order_ig": "인스타그램으로 주문",
        "composition": "상품 설명", "delivery": "배송 및 결제",
        "related": "비슷한 꽃다발", "faq": "자주 묻는 질문",
        "back": "← 카탈로그로", "details": "자세히",
        "blog_h1": "블로그", "blog_sub": "꽃, 기념일, 베트남 문화에 대한 유용한 글.",
        "blog_soon": "곧 블로그 글이 올라옵니다. 다시 방문해 주세요 🌸",
        "del_text": "온라인 배달은 주문 다음 날부터 가능합니다. 나트랑 무료, 남부 교외 +300,000동, Bãi Dài·북부 깜라인 +600,000동. 공항·공항 남쪽·섬으로는 배달하지 않습니다.",
        "hotel_text": "{hotel} 및 나트랑, Bãi Dài, 북부 깜라인의 배달 구역 내 호텔로 배달합니다. 공항과 공항 남쪽은 배달 제외 구역입니다. 받는 분께 연락해 직접 전달하며, 받는 분이 안 계시면 객실 번호로 리셉션에 맡기고 받는 분이 리셉션에서 찾아가십니다.",
        "faq_q1": "호텔로 배달 가능한가요?",
        "faq_a1": "네, {hotel}을 포함한 나트랑·깜라인 호텔로 배달합니다. 받는 분께 연락해 직접 전달하며, 받는 분이 안 계시면 객실 번호로 리셉션에 맡기고 받는 분이 리셉션에서 찾아가십니다.",
        "faq_q2": "가장 빠른 배달은 언제인가요?",
        "faq_a2": "온라인 배달은 주문 다음 날부터 가능하며, 배달 시간은 07:00~21:00(깜라인 07:00~20:00)입니다. 나트랑 시내는 무료입니다.",
        "faq_q3": "결제는 어떻게 하나요?",
        "faq_a3": "수령 시 현금 또는 암호화폐 송금으로 결제할 수 있습니다. 카카오톡으로 문의해 주세요.",
    },
}

UI = {
    "ru": {"b_fresh": "свежие цветы", "b_day": "со следующего дня",
           "chip_free": "бесплатно по центру Нячанга", "chip_day": "онлайн-доставка со следующего дня", "chip_pay": "наличные / перевод",
           "f1t": "Свежесть", "f1d": "Собираем букет в день доставки",
           "f2t": "По расписанию", "f2d": "Онлайн-доставка со следующего дня, слоты 07:00–21:00 (Камрань 07:00–20:00)",
           "f3t": "Доставка до отеля", "f3d": "Из рук в руки или на ресепшен по номеру комнаты",
           "dl_free": "Бесплатная доставка по всему Нячангу",
           "dl_day": "Онлайн-доставка со следующего дня, слоты 07:00–21:00 (Камрань 07:00–20:00)",
           "dl_cam": "Южные пригороды +300 000 ₫; Bãi Dài/северная Камрань +600 000 ₫; аэропорт и южнее вне зоны",
           "dl_pay": "Оплата: донги, рубли, доллары, USDT, карта банка СНГ (от 1 000 000 ₫), наличные",
           "st1": "букетов доставлено", "st2": "отзывов на Google", "st3": "оплата при получении",
           "rev_h": "отзывов на Google", "rev_cta": "читать 157 отзывов на Google Maps",
           "art_read": "читать", "art_back": "← все статьи", "art_rel_h": "Подходящие букеты",
           "art_cta_h": "Закажите доставку букета в Нячанге",
           "art_cta_sub": "Свежие букеты с онлайн-доставкой со следующего дня в отель или на виллу.",
           "art_faq_h": "Частые вопросы", "art_min": "мин чтения"},
    "en": {"b_fresh": "fresh flowers", "b_day": "from the next day",
           "chip_free": "free in Nha Trang", "chip_day": "online delivery from the next day", "chip_pay": "cash / transfer",
           "f1t": "Freshness", "f1d": "Bouquet arranged on the delivery day",
           "f2t": "Scheduled delivery", "f2d": "Online delivery from the next day, with slots from 07:00 to 21:00 (Cam Ranh 07:00–20:00)",
           "f3t": "Hotel delivery", "f3d": "In person or at reception under the room number",
           "dl_free": "Free delivery across Nha Trang",
           "dl_day": "Online delivery from the next day, with slots from 07:00 to 21:00 (Cam Ranh 07:00–20:00)",
           "dl_cam": "Southern suburbs +300,000 VND; Bãi Dài/northern Cam Ranh +600,000 VND; airport and locations south of it excluded",
           "dl_pay": "Payment: VND, USD, RUB, USDT, CIS bank card (from 1,000,000 ₫), cash",
           "st1": "bouquets delivered", "st2": "Google reviews", "st3": "pay on delivery",
           "rev_h": "Google reviews", "rev_cta": "read 157 reviews on Google Maps",
           "art_read": "read", "art_back": "← all articles", "art_rel_h": "Bouquets you may like",
           "art_cta_h": "Order flower delivery in Nha Trang",
           "art_cta_sub": "Fresh bouquets with online delivery from the next day to your hotel or villa.",
           "art_faq_h": "FAQ", "art_min": "min read"},
    "ko": {"b_fresh": "신선한 꽃", "b_day": "주문 다음 날부터",
           "chip_free": "나트랑 무료 배송", "chip_day": "온라인 배달은 다음 날부터", "chip_pay": "현금 / 암호화폐",
           "f1t": "신선함", "f1d": "배송 당일에 꽃다발을 제작합니다",
           "f2t": "예약 배송", "f2d": "온라인 배달은 주문 다음 날부터, 07:00~21:00(깜라인 07:00~20:00)",
           "f3t": "호텔 배송", "f3d": "직접 전달하거나 객실 번호로 리셉션에 맡깁니다",
           "dl_free": "나트랑 전역 무료 배송",
           "dl_day": "온라인 배달은 주문 다음 날부터, 07:00~21:00(깜라인 07:00~20:00)",
           "dl_cam": "남부 교외 +300,000동; Bãi Dài/북부 깜라인 +600,000동; 공항과 남쪽은 배달 제외",
           "dl_pay": "결제: 수령 시 현금 또는 암호화폐 송금",
           "st1": "꽃다발 배달 완료", "st2": "Google 리뷰", "st3": "수령 시 결제",
           "rev_h": "Google 리뷰", "rev_cta": "Google 지도에서 리뷰 157개 보기",
           "art_read": "읽기", "art_back": "← 모든 글", "art_rel_h": "어울리는 꽃다발",
           "art_cta_h": "나트랑 꽃 배달 주문하기",
           "art_cta_sub": "신선한 꽃다발을 주문 다음 날부터 호텔·빌라로 배달해 드립니다.",
           "art_faq_h": "자주 묻는 질문", "art_min": "분 분량"},
}

# Тексты для отдельных тортов: на их страницах нельзя называть товар
# букетом или обещать «свежие цветы». Комбинированные наборы сохраняют
# универсальные подписи, переопределение применяется только к cat=cakes.
CAKE_T = {
    "ru": {
        "related": "Похожие торты",
        "hotel_text": "Привезём торт в {hotel} и другие отели Нячанга, Bãi Dài и северной Камрани в пределах зоны. Аэропорт и территории южнее не обслуживаем. Связываемся с получателем и передаём заказ из рук в руки; если получателя нет на месте — оставляем на ресепшене по номеру комнаты, получатель забирает его там.",
        "faq_q1": "Можно ли доставить торт в отель?",
        "faq_a1": "Да, доставляем торты в отели Нячанга и Камрани, включая {hotel}. Связываемся с получателем и передаём заказ из рук в руки; если получателя нет на месте — оставляем на ресепшене по номеру комнаты, получатель забирает его там.",
    },
    "en": {
        "related": "Similar cakes",
        "hotel_text": "We deliver the cake to {hotel} and other hotels within Nha Trang, Bãi Dài and northern Cam Ranh. The airport and locations south of it are outside our delivery area. We contact the recipient and hand the order over in person; if the recipient isn’t there, we leave it at reception under the room number and they pick it up there.",
        "faq_q1": "Can you deliver a cake to a hotel?",
        "faq_a1": "Yes, we deliver cakes to hotels in Nha Trang and Cam Ranh, including {hotel}. We contact the recipient and hand the order over in person; if the recipient isn’t there, we leave it at reception under the room number and they pick it up there.",
    },
    "ko": {
        "related": "비슷한 케이크",
        "hotel_text": "{hotel} 및 나트랑, Bãi Dài, 북부 깜라인의 배달 구역 내 호텔로 케이크를 배달합니다. 공항과 공항 남쪽은 배달 제외 구역입니다. 받는 분께 연락해 직접 전달하며, 받는 분이 안 계시면 객실 번호로 리셉션에 맡기고 받는 분이 리셉션에서 찾아가십니다.",
        "faq_q1": "호텔로 케이크 배달이 가능한가요?",
        "faq_a1": "네, {hotel}을 포함한 나트랑·깜라인 호텔로 케이크를 배달합니다. 받는 분께 연락해 직접 전달하며, 받는 분이 안 계시면 객실 번호로 리셉션에 맡기고 받는 분이 리셉션에서 찾아가십니다.",
    },
}

CAKE_UI = {
    "ru": {"b_fresh": "свежая выпечка", "f1d": "Готовим торт к дню доставки", "st1": "свежие торты"},
    "en": {"b_fresh": "freshly baked", "f1d": "Cake prepared for the delivery day", "st1": "fresh cakes"},
    "ko": {"b_fresh": "갓 구운 케이크", "f1d": "배송일에 맞춰 케이크를 준비합니다", "st1": "신선한 케이크"},
}

def price_num(price):
    digits = re.sub(r"[^\d]", "", price)
    return digits or "0"

# валюта «донгов» (только в RU-данных products.csv) → корректная для языка
CUR = {"ru": "донгов", "en": "VND", "ko": "동"}
def price_loc(price, lang):
    return price.replace("донгов", CUR[lang])

RUB_VND_RATE = 280
RUB_STEP = 100

def rub_price(price):
    """VND → RUB по курсу, всегда вверх до ближайших 100 ₽."""
    vnd = int(price_num(price))
    return ((vnd + RUB_VND_RATE * RUB_STEP - 1) // (RUB_VND_RATE * RUB_STEP)) * RUB_STEP

def sub_loc(sub, lang, price=None):
    """price_sub локализуется: RU — $ + ₽ по курсу; EN — только $; KO — воны."""
    if lang == "ru":
        if price is None:
            return sub
        m = re.match(r'≈ \$(\d+)', sub)
        dollars = f"≈ ${m.group(1)} · " if m else "≈ "
        return f"{dollars}{rub_price(price):,} ₽".replace(",", " ")
    m = re.match(r'≈ \$(\d+)', sub)
    if not m:
        return sub
    d = int(m.group(1))
    if lang == "en":
        return f"≈ ${d}"
    won = round(d * 1380 / 1000) * 1000
    return f"≈ ${d} · {won:,} 원".replace(",", " ")

# 17.11.2026 (Олег): короткие названия карточек готовых оформлений — без повтора «Готовый набор для оформления…» (страницы товаров не меняются)
CARD_SHORT = {
    "nabor-prazdnik-den-rozhdeniya-devochki": {"ru": "Детский день рождения девочки", "en": "Girl's birthday party", "ko": "여아 생일 파티"},
    "nabor-prazdnik-den-rozhdeniya-malchika": {"ru": "Детский день рождения мальчика", "en": "Boy's birthday party", "ko": "남아 생일 파티"},
    "nabor-prazdnik-vzroslyy-zolotaya-gamma": {"ru": "Мужской праздничный набор", "en": "Men's party set", "ko": "남성 파티 세트"},
    "nabor-prazdnik-vzroslyy-rozovyy": {"ru": "День рождения девушки + 51 роза (2 букета по 25 роз)", "en": "Women's birthday party + 51 roses (2 bouquets of 25)", "ko": "여성 생일 파티 + 장미 51송이 (25송이 꽃다발 2개)"},
    "nabor-prazdnik-den-rozhdeniya-parnya": {"ru": "День рождения парня", "en": "Young man's birthday party", "ko": "청년 생일 파티"},
    "nabor-prazdnik-romanticheskiy-vecher-rozovyy": {"ru": "Романтический вечер", "en": "Romantic evening", "ko": "로맨틱 이브닝"},
    "nabor-prazdnik-medovyy-mesyac-krasnyy": {"ru": "Медовый месяц", "en": "Honeymoon", "ko": "허니문"},
    "nabor-prazdnik-den-rozhdeniya-devushki-rozovyy": {"ru": "День рождения девушки", "en": "Women's birthday party", "ko": "여성 생일 파티"},
}
CARD_CSS = """/*MARK-CARD-CSS*/
        .pcard-slider{position:relative;overflow:hidden;height:16rem;background:#fdf4f7;}
        .pcard-slide{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .4s ease;}
        .pcard-slide.active{opacity:1;}
        .gallery-slider{height:24rem;}
        @media(min-width:768px){.gallery-slider{height:30rem;}}
        .gallery-slider .pcard-slide{object-fit:contain;padding:.75rem;}
        .gallery-slider .pcard-arrow{opacity:1;width:2.5rem;height:2.5rem;font-size:1.6rem;background:rgba(255,255,255,.96);box-shadow:0 2px 8px rgba(0,0,0,.22);z-index:5;}
        .gallery-slider .pcard-dot{width:.45rem;height:.45rem;}
        .pcard-arrow{position:absolute;top:50%;transform:translateY(-50%);background:rgba(255,255,255,.9);border:none;width:2rem;height:2rem;border-radius:999px;font-size:1.2rem;line-height:1;color:#a8566a;cursor:pointer;display:flex;align-items:center;justify-content:center;opacity:0;transition:opacity .2s;z-index:2;box-shadow:0 1px 4px rgba(0,0,0,.12);}
        .pcard-slider:hover .pcard-arrow{opacity:1;}
        .pcard-prev{left:.5rem;} .pcard-next{right:.5rem;}
        .pcard-dots{position:absolute;bottom:.55rem;left:0;right:0;display:flex;gap:.3rem;justify-content:center;z-index:2;}
        .pcard-dot{width:.4rem;height:.4rem;border-radius:999px;background:rgba(255,255,255,.55);transition:background .2s;}
        .pcard-dot.active{background:#fff;}
        @media (max-width:767px){.pcard-arrow{opacity:1;}}
        .cat-filters{display:flex;flex-direction:column;gap:.75rem;align-items:center;margin-bottom:2rem;}
        .filt-group{display:flex;gap:.5rem;flex-wrap:wrap;justify-content:center;}
        .filt{background:#fff;border:1px solid #f0e0e5;color:#6b6b6b;font-size:.8rem;font-weight:500;padding:.45rem .9rem;border-radius:999px;cursor:pointer;transition:all .2s;}
        .filt:hover{border-color:var(--rose);color:var(--rose);}
        .filt.active{background:var(--rose);color:#fff;border-color:var(--rose);}
        .sort-bar{display:flex;justify-content:center;margin-bottom:1rem;}.filt-group[hidden]{display:none!important;}.cat-anchor{display:block;position:relative;top:-90px;height:0;}.tree-sub{background:#fdf4f7;border-radius:1rem;padding:.4rem;}.tree-sub .filt{font-size:.75rem;padding:.35rem .8rem;}
        .combo-note{display:inline-flex;align-items:flex-start;gap:.25rem;width:fit-content;max-width:100%;font-size:.68rem;font-weight:600;line-height:1.35;color:#a8566a;background:#fce8ee;border:1px solid #f3d3dc;border-radius:.6rem;padding:.2rem .5rem;margin-bottom:.5rem;}"""

CARD_JS = """<script>/*MARK-CARD-JS*/
(function(){
  document.querySelectorAll('.pcard-slider').forEach(function(sl){
    var slides=sl.querySelectorAll('.pcard-slide');
    var dots=sl.querySelectorAll('.pcard-dot');
    if(slides.length<2)return;
    var i=0;
    function go(n){slides[i].classList.remove('active');if(dots[i])dots[i].classList.remove('active');i=(n+slides.length)%slides.length;slides[i].classList.add('active');if(dots[i])dots[i].classList.add('active');}
    var pv=sl.querySelector('.pcard-prev'),nx=sl.querySelector('.pcard-next');
    if(pv)pv.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();go(i-1);});
    if(nx)nx.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();go(i+1);});
    var x0=null;
    sl.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;},{passive:true});
    sl.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40){go(dx<0?i+1:i-1);}x0=null;});
  });
  var bar=document.querySelector('.cat-filters');
  var grid=bar?bar.nextElementSibling:null;
  var state={cat:'',color:''};
  var curSort='asc';
  function price(c){var el=c.querySelector('p.font-bold');return el?parseInt(el.textContent.replace(/[^0-9]/g,'')||'0',10):0;}
  function cats(c){return (c.getAttribute('data-cat')||'').split(/\s+/).filter(Boolean);}
  function isCake(c){return cats(c).indexOf('cakes')>-1;}
  function isCombo(c){return cats(c).filter(function(x){return x!=='nabory'&&x!=='prazdnik';}).length>1;}
  // «Чистая» позиция для выбранной категории = в ней есть эта категория и это НЕ комбо-набор.
  function isPure(c,sel){return sel.length>0&&matchAny(c)&&!isCombo(c);}
  var PARENT={baskets:'flowers',mixed:'flowers',roses:'flowers',r51:'roses',r101:'roses','b-helium':'balloons','b-latex':'balloons','b-combo':'balloons',nabory:'gifts',cakes:'gifts'};
  function has(c,x){return cats(c).indexOf(x)>-1;}
  function toks(c){var a=c.querySelector('a[href*="catalog/"]');var s=a?a.getAttribute('href').replace(/^.*catalog\//,'').replace(/-(ru|en|ko)\.html$/,''):'';return s.split('-');}
  function flowerSlug(c){return toks(c).some(function(t){return /^(roz|roza|rozy|buket|korzina|korzine|liliy|eustom|eustomy)$/.test(t);});}
  function isFlower(c){return has(c,'r51')||has(c,'r101')||has(c,'mixed')||(has(c,'balloons')&&flowerSlug(c));}
  function bCombo(c){return has(c,'balloons')&&(isFlower(c)||has(c,'cakes'));}
  var LATEX=['dofaminovyy-buket-rozovye-cifry-29-35-sharov-pod-potolok-mini-tort', 'krasnaya-cifra-2-dve-stoyki-po-10-rezinovyh-sharov', 'zolotye-cifry-33-10-rezinovyh-sharov-miks', 'nabor-sharov-s-2-cifry-10-sharov', '101-belaya-roza-korzina-shary-serdca', '35-serebristo-chernyh-gelievyh-sharov-pod-potolok', 'yarkaya-sbornaya-korzina-15-rozovyh-sharov', '27-cherno-belyh-rezinovyh-geliyevyh-sharov-svyazka', 'svyazka-20-sinih-rezinovyh-sharov', 'nabor-sharov-l-raduzhnye-cifry-30-15-rozovyh', 'svyazka-15-rezinovyh-sharov-rozovye-belye-serebryanye', 'svyazka-15-hromirovannyh-rezinovyh-sharov-rozovoe-zoloto', 'svyazka-belyh-rezinovyh-sharov-zhemchuzhnye-serdca', 'nebolshaya-sbornaya-korzina-15-sharov', 'svyazka-oranzhevo-chernyh-sharov-happy-birthday', '51-roza-miks-15-rezinovyh-sharov', '51-belo-rozovaya-roza-miks-7-sharov'],LATEX_ONLY=['35-serebristo-chernyh-gelievyh-sharov-pod-potolok', '27-cherno-belyh-rezinovyh-geliyevyh-sharov-svyazka', 'svyazka-20-sinih-rezinovyh-sharov', 'svyazka-15-rezinovyh-sharov-rozovye-belye-serebryanye', 'svyazka-15-hromirovannyh-rezinovyh-sharov-rozovoe-zoloto']; // шары с резиновыми (латексными) шарами — проверено по фото 01.10.2026
  function bslug(c){return toks(c).join('-');}
  function bLatex(c){return has(c,'balloons')&&LATEX.indexOf(bslug(c))>-1;}
  function match(c,k){
    if(!k)return true;
    if(k==='flowers')return isFlower(c);
    if(k==='roses')return has(c,'r51')||has(c,'r101');
    if(k==='baskets')return isFlower(c)&&toks(c).some(function(t){return /^(korzina|korzine|korzinoy)$/.test(t);});
    if(k==='b-combo')return bCombo(c);
    if(k==='b-latex')return bLatex(c);
    if(k==='b-helium')return has(c,'balloons')&&LATEX_ONLY.indexOf(bslug(c))<0;
    if(k==='gifts')return has(c,'nabory')||has(c,'cakes');
    if(k==='decor')return has(c,'prazdnik');
    return has(c,k);
  }
  state.sel=[];
  function chainOf(k){var c=[k],p=k;while(PARENT[p]){p=PARENT[p];c.push(p);}return c;}
  function openMap(){var o={};state.sel.forEach(function(k){chainOf(k).forEach(function(x){o[x]=1;});});return o;}
  function matchAny(c){if(!state.sel.length)return true;for(var i=0;i<state.sel.length;i++){if(match(c,state.sel[i]))return true;}return false;}
  function renderCats(){
    var o=openMap();
    bar.querySelectorAll('.filt-group[data-filter="tree"]').forEach(function(g){
      var par=g.getAttribute('data-parent');
      if(par!==null){if(o[par])g.removeAttribute('hidden');else g.setAttribute('hidden','');}
      g.querySelectorAll('.filt').forEach(function(b){var v=b.getAttribute('data-val');var on=v===''?state.sel.length===0:(state.sel.indexOf(v)>-1||(!!o[v]&&v!==par));b.classList.toggle('active',on);});
    });
    document.querySelectorAll('.sc-t[data-k]').forEach(function(t){t.classList.toggle('sc-on',state.sel.indexOf(t.getAttribute('data-k'))>-1);});
    try{history.replaceState(null,'',state.sel.length===1?'#'+state.sel[0]:location.pathname+location.search);}catch(e){}
    applyFilter();applySort();
  }
  // Мультивыбор (17.11.2026): клик — добавить категорию, повторный клик — убрать; страница не прокручивается.
  function toggleCat(k,isOn){
    if(!k){state.sel=[];renderCats();return;}
    if(isOn===undefined){isOn=state.sel.indexOf(k)>-1||!!openMap()[k];}
    if(isOn){state.sel=state.sel.filter(function(x){return chainOf(x).indexOf(k)<0;});}
    else{var anc=chainOf(k);state.sel=state.sel.filter(function(x){return anc.indexOf(x)<0&&chainOf(x).indexOf(k)<0;});state.sel.push(k);}
    renderCats();
  }
  function setCats(a){state.sel=a.slice();renderCats();}
  window.catToggle=function(k){toggleCat(k);};
  (function(){var st=document.createElement('style');st.textContent='.sc-t.sc-on{outline:3px solid #c0687a;outline-offset:2px}.sc-t.sc-on .sc-c span{background:#c0687a;color:#fff}.sc-t.sc-on:before{content:"\\\\2713";position:absolute;top:8px;right:8px;z-index:3;width:28px;height:28px;border-radius:50%;background:#c0687a;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:15px}';document.head.appendChild(st);})();
  
  function applySort(){
    if(!grid)return;
    var sel=state.sel;
    var cards=Array.prototype.slice.call(grid.querySelectorAll('.product-card'));
    cards.sort(function(a,b){
      var ac=isCake(a),bc=isCake(b);
      if(ac!==bc)return ac?1:-1;               // торты всегда в конце
      var ap=isPure(a,sel),bp=isPure(b,sel);
      if(ap!==bp)return ap?-1:1;               // чистые одиночные — перед комбо
      return curSort==='desc'?price(b)-price(a):price(a)-price(b);
    });
    cards.forEach(function(c){grid.appendChild(c);});
  }
  function applyFilter(){
    document.querySelectorAll('.product-card').forEach(function(c){
      var ok=matchAny(c)&&(state.color===''||c.getAttribute('data-color')===state.color);
      c.style.display=ok?'':'none';
    });
    updateCount();
  }
  function updateCount(){
    var el=document.getElementById('catCount'); if(!el) return;
    var n=0, cards=document.querySelectorAll('.product-card');
    for(var i=0;i<cards.length;i++){ if(cards[i].style.display!=='none') n++; }
    var parts=(el.getAttribute('data-tpl')||'{n}').split('{n}');
    el.textContent='';
    el.appendChild(document.createTextNode(parts[0]||''));
    var b=document.createElement('b'); b.style.color='#a94f63'; b.style.fontWeight='800'; b.textContent=String(n);
    el.appendChild(b);
    if(parts.length>1) el.appendChild(document.createTextNode(parts[1]||''));
  }
  if(bar){
    bar.querySelectorAll('.filt').forEach(function(b){
      b.addEventListener('click',function(){
        var g=b.parentNode.getAttribute('data-filter');if(g==='tree'){toggleCat(b.getAttribute('data-val'),b.classList.contains('active'));return;}
        state[g]=b.getAttribute('data-val');
        b.parentNode.querySelectorAll('.filt').forEach(function(x){x.classList.remove('active');});
        b.classList.add('active');
        applyFilter();
        applySort();                            // пере-сортировка при смене фильтра
      });
    });
  }
  var sg=document.querySelector('.sort-bar .filt-group[data-filter="sort"]');
  if(sg){
    sg.querySelectorAll('.filt').forEach(function(b){
      b.addEventListener('click',function(){
        sg.querySelectorAll('.filt').forEach(function(x){x.classList.remove('active');});
        b.classList.add('active');
        curSort=b.getAttribute('data-val');
        applySort();
      });
    });
  }
  applySort();
  updateCount();
  if(bar){var _hf=decodeURIComponent((location.hash||'').replace('#',''));if(_hf&&bar.querySelector('.filt-group[data-filter="tree"] .filt[data-val="'+_hf+'"]'))setCats([_hf]);}
  window.addEventListener('hashchange',function(){var _h=decodeURIComponent((location.hash||'').replace('#',''));if(bar&&bar.querySelector('.filt-group[data-filter="tree"] .filt[data-val="'+_h+'"]')){setCats([_h]);bar.scrollIntoView({behavior:'smooth',block:'start'});}});
})();
</script>"""

def head(lang, title, desc, canonical, alts, base, og_image):
    links = [f'<link rel="canonical" href="{canonical}">']
    for l in LANGS:
        links.append(f'<link rel="alternate" hreflang="{HREFLANG[l]}" href="{alts[l]}">')
    links.append(f'<link rel="alternate" hreflang="x-default" href="{alts["ru"]}">')
    links_str = "\n    ".join(links)
    return f'''<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}" class="scroll-smooth">
<head><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)}</title>
    <meta name="description" content="{html.escape(desc)}">
    <meta property="og:title" content="{html.escape(title)}">
    <meta property="og:description" content="{html.escape(desc)}">
    <meta property="og:type" content="website">
    <meta property="og:image" content="{DOMAIN}/img/site/og-default.jpg">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:url" content="{canonical}">
    <meta property="og:site_name" content="{html.escape(BRAND[lang])}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{html.escape(title)}">
    <meta name="twitter:description" content="{html.escape(desc)}">
    <meta name="twitter:image" content="{DOMAIN}/img/site/og-default.jpg">
    <link rel="icon" href="{base}favicon.ico" sizes="any">
    <link rel="icon" type="image/png" sizes="32x32" href="{base}favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="{base}favicon-16x16.png">
    <link rel="apple-touch-icon" href="{base}apple-touch-icon.png">
    {links_str}
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-NNYC00Y4EB"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){{dataLayer.push(arguments);}}
        gtag('js', new Date());
        gtag('config', 'G-NNYC00Y4EB');
        gtag('config', 'AW-17946655007');
    </script>
    <link rel="stylesheet" href="{base}styles.css?v=20260930">
    <style>
        :root {{ --rose: #c0687a; --rose-light: #fce8ee; --rose-hover: #a8566a; }}
        body {{ font-family: 'Montserrat', sans-serif; background-color: #ffffff; color: #1a1a1a; }}
        h1, h2, h3, .font-serif {{ font-family: 'Playfair Display', serif; }}
        .reveal {{ opacity: 0; transform: translateY(24px); transition: opacity 0.6s ease, transform 0.6s ease; }}
        .reveal.visible {{ opacity: 1; transform: translateY(0); }}
        .card-img-wrap {{ overflow: hidden; height: 12rem; }}
        .card-img-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.45s ease; }}
        .card-img-wrap:hover img {{ transform: scale(1.04); }}
        .product-card {{ border: 1px solid #f0e0e5; transition: border-color 0.25s ease, box-shadow 0.25s ease; }}
        .product-card:hover {{ border-color: var(--rose); box-shadow: 0 4px 24px rgba(192, 104, 122, 0.1); }}
        .btn-rose {{ border: 1.5px solid var(--rose); color: var(--rose); background: transparent; transition: background 0.22s ease, color 0.22s ease, transform 0.15s ease; }}
        .btn-rose:hover {{ background: var(--rose); color: #ffffff; transform: translateY(-1px); }}
        .btn-rose:active {{ transform: scale(0.97); }}
        .btn-rose-filled {{ background: var(--rose); color:#fff; border:1.5px solid var(--rose); transition: background .22s ease, transform .15s ease; }}
        .btn-rose-filled:hover {{ background: var(--rose-hover); transform: translateY(-1px); }}
        .gallery-thumb {{ cursor:pointer; opacity:.6; transition:opacity .2s ease, border-color .2s ease; border:2px solid transparent; }}
        .gallery-thumb.active, .gallery-thumb:hover {{ opacity:1; border-color: var(--rose); }}
        /* утилиты, которых нет в purged styles.css */
        .max-w-3xl {{ max-width: 48rem; }}
        .max-w-xl {{ max-width: 36rem; }}
        .px-6 {{ padding-left: 1.5rem; padding-right: 1.5rem; }}
        .pt-12 {{ padding-top: 3rem; }}
        .pb-2 {{ padding-bottom: .5rem; }}
        .pb-16 {{ padding-bottom: 4rem; }}
        .pb-24 {{ padding-bottom: 6rem; }}
        .p-12 {{ padding: 3rem; }}
        .mt-5 {{ margin-top: 1.25rem; }}
        .gap-10 {{ gap: 2.5rem; }}
        .items-start {{ align-items: flex-start; }}
        .leading-relaxed {{ line-height: 1.625; }}
        .inline-block {{ display: inline-block; }}
        .w-auto {{ width: auto; }}
        .space-y-3 > * + * {{ margin-top: .75rem; }}
        .gallery-main-img {{ max-height: 360px; width: auto; max-width: 100%; }}
        @media (min-width: 768px) {{
            .md\\:grid-cols-2 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
        }}
        /* красивые компоненты страницы товара */
        .badge {{ display:inline-flex; align-items:center; gap:.4rem; background:var(--rose-light); color:var(--rose-hover); font-size:.68rem; font-weight:700; text-transform:uppercase; letter-spacing:.08em; padding:.4rem .85rem; border-radius:999px; }}
        .price-box {{ background:#fdf4f7; border:1px solid #f0d0d8; border-radius:1rem; padding:1.25rem 1.5rem; }}
        .chip {{ display:inline-flex; align-items:center; gap:.45rem; background:#fff; border:1px solid #f0e0e5; border-radius:999px; padding:.5rem .9rem; font-size:.76rem; color:#6b6b6b; font-weight:500; }}
        .chip svg {{ color:var(--rose); }}
        .icon-badge {{ width:2.9rem; height:2.9rem; border-radius:.9rem; background:var(--rose-light); color:var(--rose); display:flex; align-items:center; justify-content:center; font-size:1.15rem; flex:0 0 auto; }}
        .sec-card {{ background:#fff; border:1px solid #f0e0e5; border-radius:1.25rem; padding:1.75rem; }}
        .feature {{ background:#fff; border:1px solid #f0e0e5; border-radius:1rem; padding:1.4rem 1rem; text-align:center; transition:border-color .2s ease, box-shadow .2s ease; }}
        .feature:hover {{ border-color:var(--rose); box-shadow:0 4px 20px rgba(192,104,122,.08); }}
        .faq-item {{ background:#fff; border:1px solid #f0e0e5; border-radius:1rem; padding:1.1rem 1.3rem; transition:border-color .2s ease, box-shadow .2s ease; }}
        .faq-item:hover {{ border-color:var(--rose); box-shadow:0 4px 20px rgba(192,104,122,.08); }}
        .check-li {{ display:flex; gap:.6rem; align-items:flex-start; color:#6b6b6b; font-size:.9rem; line-height:1.55; }}
        .check-li svg {{ color:var(--rose); flex:0 0 auto; margin-top:.2rem; }}
        .accent-bar {{ border-left:3px solid var(--rose); padding-left:1rem; }}
        {CARD_CSS}
    </style>
</head>
<body class="antialiased flex flex-col min-h-screen">
'''

def header(lang, base, lang_urls=None):
    t = T[lang]
    menu_label = {"ru": "Меню", "en": "Menu", "ko": "메뉴"}[lang]
    # куда ведут переключатели языка (по умолчанию — главная этого языка).
    # для страниц товара/каталога/блога передаётся эквивалент той же страницы.
    if lang_urls is None:
        lang_urls = {l: f"{base}{HOME[l]}" for l in LANGS}
    def navlink(l, label, code):
        if l == lang:
            return f'<span class="px-3 py-1.5 rounded-lg text-white text-xs font-medium" style="background:#c0687a;">{label}</span>'
        return f'<a href="{lang_urls[l]}" class="px-3 py-1.5 rounded-lg text-stone-500 hover:text-[#c0687a] hover:bg-stone-50 transition">{label}</a>'
    flags = {"ru": "🇷🇺 RU", "en": "🇬🇧 EN", "ko": "🇰🇷 KR"}
    nav_langs = "\n                ".join(navlink(l, flags[l], l) for l in LANGS)
    # мобильная шапка (компактная: лого + название + контакты + бургер → выпадающее меню)
    # ВАЖНО: styles.css собранный (не live-CDN) → используем ИНЛАЙН-СТИЛИ, а не новые tailwind-классы.
    _icon = ("width:38px;height:38px;display:flex;align-items:center;justify-content:center;"
             "border:1px solid #e7e5e4;color:#78716c;text-decoration:none;font-size:16px;flex-shrink:0")
    nav_langs_m = "".join(
        (f'<span style="padding:4px 12px;border-radius:8px;color:#fff;font-size:12px;background:#c0687a">{flags[l]}</span>'
         if l == lang else
         f'<a href="{lang_urls[l]}" style="padding:4px 12px;border-radius:8px;color:#78716c;font-size:12px;text-decoration:none">{flags[l]}</a>')
        for l in LANGS)
    contacts_m = "".join(
        f'<a href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{lbl}" style="{_icon};border-radius:9999px">{svg}</a>'
        for u, lbl, svg in contact_links(lang)[:2])
    _mnav = 'style="display:block;padding:10px 8px;border-radius:8px;color:#57534e;text-decoration:none"'
    mnav_links = (
        f'<a href="{base}{HOME[lang]}" {_mnav}>🏠 {t["nav_home"]}</a>'
        f'<a href="{base}catalog-{lang}.html" {_mnav}>💐 {t["nav_catalog"]}</a>'
        f'<a href="{base}blog-{lang}.html" {_mnav}>📖 {t["nav_articles"]}</a>'
        + "".join(f'<a href="{base}{CAT_LANDING[k]}{LANDING_SUF[lang]}" {_mnav}>{v}</a>' for k, v in CAT_NAV[lang]))
    return f'''    <div style="background:#fce8ee; color:#a8566a;" class="text-xs py-2 text-center tracking-widest font-medium uppercase">
        {BRAND[lang]}
    </div>
    <header class="bg-white/90 backdrop-blur-md sticky top-0 z-50 border-b border-stone-100">
        <div class="max-w-5xl mx-auto px-4 py-3 hidden md:flex justify-between items-center">
            <a href="{base}{HOME[lang]}" class="flex items-center gap-3">
                <img src="{base}img/site/logo.webp" alt="{BRAND[lang]}" class="h-12 w-12 rounded-xl object-cover">
                <span class="font-medium text-xs leading-tight text-stone-600 tracking-wide">{t["site_sub"]}</span>
            </a>
            <nav class="hidden md:flex items-center gap-1 text-xs font-medium">
                <a href="{base}{HOME[lang]}" class="px-3 py-1.5 rounded-lg text-stone-500 hover:text-[#c0687a] hover:bg-stone-50 transition">🏠 {t["nav_home"]}</a>
                <a href="{base}catalog-{lang}.html" class="px-3 py-1.5 rounded-lg text-stone-500 hover:text-[#c0687a] hover:bg-stone-50 transition">💐 {t["nav_catalog"]}</a>
                <a href="{base}blog-{lang}.html" class="px-3 py-1.5 rounded-lg text-stone-500 hover:text-[#c0687a] hover:bg-stone-50 transition">📖 {t["nav_articles"]}</a>
                {"".join(f'<a href="{base}{CAT_LANDING[k]}{LANDING_SUF[lang]}" class="px-3 py-1.5 rounded-lg text-stone-500 hover:text-[#c0687a] hover:bg-stone-50 transition">{v}</a>' for k, v in CAT_NAV[lang])}
                <span class="w-px h-4 bg-stone-200 mx-1"></span>
                {nav_langs}
            </nav>
            <div class="hidden md:flex gap-4 text-xl">
                <a href="{base}cart.html" class="text-stone-400 hover:text-[#c0687a] transition" aria-label="{CART_ARIA[lang]}">{ORDER_SVG}</a>{"".join(f'<a href="{u}" target="_blank" rel="noopener noreferrer" class="text-stone-400 hover:text-[#c0687a] transition" aria-label="{lbl}">{svg}</a>' for u, lbl, svg in contact_links(lang))}{f'<a href="{IG_RU}" target="_blank" rel="noopener noreferrer" class="text-stone-400 hover:text-[#c0687a] transition" aria-label="Instagram">{IG_SVG}</a>' if lang in ("ru", "en") else ""}
            </div>
        </div>
        <div class="md:hidden" style="border-top:1px solid #f5f5f4;padding:10px 16px;display:flex;align-items:center;justify-content:space-between;gap:8px">
            <a href="{base}{HOME[lang]}" style="display:flex;align-items:center;gap:8px;min-width:0;text-decoration:none">
                <img src="{base}img/site/logo.webp" alt="{BRAND[lang]}" style="width:40px;height:40px;border-radius:10px;object-fit:cover;flex-shrink:0">
                <span style="font-weight:500;font-size:11px;line-height:1.2;color:#57534e">{t["site_sub"]}</span>
            </a>
            <div style="display:flex;align-items:center;gap:8px;flex-shrink:0">
                {contacts_m}
                <button type="button" aria-label="{menu_label}" onclick="document.getElementById('mnav').classList.toggle('hidden')" style="width:38px;height:38px;display:flex;align-items:center;justify-content:center;border:1px solid #e7e5e4;border-radius:10px;color:#57534e;background:#fff;flex-shrink:0"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg></button>
            </div>
        </div>
        <div id="mnav" class="md:hidden hidden" style="border-top:1px solid #f5f5f4;padding:8px;background:#fff;font-size:14px;font-weight:500">
            {mnav_links}
            <div style="display:flex;gap:8px;padding:8px 8px 4px;margin-top:4px;border-top:1px solid #f5f5f4">{nav_langs_m}</div>
        </div>
    </header>
'''

HOURS = {
    "ru": "Работаем ежедневно · Нячанг 07:00–21:00 · Камрань 07:00–20:00",
    "en": "Open daily · Nha Trang 07:00–21:00 · Cam Ranh 07:00–20:00",
    "ko": "매일 운영 · 나트랑 07:00–21:00 · 깜라인 07:00–20:00",
}

FOOTER_STYLE = '<style>.sf{background:#fce8ee;padding:52px 16px 28px;margin-top:auto;text-align:center}.sf-in{max-width:40rem;margin:0 auto;display:flex;flex-direction:column;align-items:center}.sf-brand{font-family:"Cormorant Garamond",Georgia,"Times New Roman",serif;font-style:italic;font-weight:600;font-size:clamp(22px,3vw,30px);line-height:1.2;color:#1a1a1a}.sf-tag{margin-top:10px;font-size:11px;font-weight:500;letter-spacing:.2em;text-transform:uppercase;color:#a8566a}.sf-orn{width:64px;height:1px;background:#d9a3b1;margin:22px auto}.sf-soc{display:flex;justify-content:center;gap:14px}.sf-ic{width:46px;height:46px;border-radius:50%;background:#fff;border:1px solid #f0d0d8;display:flex;align-items:center;justify-content:center;font-size:20px;color:#a8566a;text-decoration:none;box-shadow:0 2px 8px rgba(192,104,122,.08);transition:transform .2s,box-shadow .2s}.sf-ic:hover{transform:translateY(-2px);box-shadow:0 6px 16px rgba(192,104,122,.18)}.sf-hours{margin-top:22px;font-size:12px;letter-spacing:.03em;color:#a8566a}.sf-copy{max-width:64rem;margin:34px auto 0;padding-top:20px;border-top:1px solid #f0d0d8;font-size:11px;color:#b08090;text-align:center}</style>'
FOOTER_TAG = {"ru": "Качество · Ответственность · Пунктуальность", "en": "Quality · Responsibility · Punctuality", "ko": "품질 · 책임 · 시간 엄수"}

def footer(base, lang="ru"):
    # Подвал 30.09.2026: всё по центру — бренд курсивом, девиз, орнамент-линия, круглые иконки, часы, копирайт.
    links = [(u, lbl, svg) for u, lbl, svg in contact_links(lang)]
    if lang in ("ru", "en") and not any(l == "Instagram" for _, l, _ in links):
        links.append((IG_RU, "Instagram", IG_SVG))
    icons = "".join(f'<a class="sf-ic" href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{lbl}">{svg}</a>' for u, lbl, svg in links)
    return f'''    <footer class="sf">{FOOTER_STYLE}
        <div class="sf-in">
            <div class="sf-brand">{BRAND[lang]}</div>
            <div class="sf-tag">{FOOTER_TAG.get(lang, FOOTER_TAG["ru"])}</div>
            <div class="sf-orn"></div>
            <div class="sf-soc">{icons}</div>
            <div class="sf-hours">{HOURS.get(lang, HOURS["ru"])}</div>
        </div>
        <div class="sf-copy">&copy; 2026 {BRAND[lang]}.</div>
    </footer>
'''

SCRIPTS = '''<script>
document.querySelectorAll('a[href*="wa.me"], a[href*="t.me"], a[href*="instagram.com"], a[href*="kakao.com"], a[href*="kakao"], a[href*="nhatrang.kkot"]').forEach(function(el) {
    el.addEventListener('click', function() {
        gtag('event', 'conversion', {'send_to': 'AW-17946655007/GAphCLTdvY0dEJ_y0O1C','value': 1.0,'currency': 'VND'});
    });
});
</script>
<script>
(function(){
    var els = document.querySelectorAll('.reveal');
    var io = new IntersectionObserver(function(entries){
        entries.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('visible'); io.unobserve(e.target); } });
    }, { threshold: 0.1 });
    els.forEach(function(el){ io.observe(el); });
})();
</script>
<script>
(function(){
    var thumbs = document.querySelectorAll('.gallery-thumb');
    var main = document.getElementById('gallery-main');
    if(!main) return;
    thumbs.forEach(function(t){
        t.addEventListener('click', function(){
            main.src = t.dataset.full;
            thumbs.forEach(function(x){ x.classList.remove('active'); });
            t.classList.add('active');
        });
    });
})();
</script>
__CARD_JS__
<script src="__BASE__cart.js?v=20261110" defer></script><script src="__BASE__js/gifts.js?v=20261025b" defer></script>
</body>
</html>
'''
SCRIPTS = SCRIPTS.replace("__CARD_JS__", CARD_JS)

def order_buttons(name, t, lang, size="full"):
    if lang == "ko":
        links = [
            ("../order.html", "온라인 주문하기", ORDER_SVG, False),
            (KAKAO_DIRECT, "카카오톡으로 주문", KAKAO_SVG, True),
            (KAKAO, "카카오톡 채널", KAKAO_SVG, True),
            (IG_KO, "인스타그램으로 주문", IG_SVG, True),
        ]
        rows = []
        for url, label, svg, external in links:
            target = ' target="_blank" rel="noopener noreferrer"' if external else ""
            rows.append(f'<a href="{url}"{target} class="btn-rose flex items-center justify-center gap-2 font-medium py-2.5 px-4 rounded-xl text-xs w-full">{svg} {label}</a>')
        return '<div class="flex flex-col gap-4">\n                    ' + "\n                    ".join(rows) + "\n                </div>"
    msg = name.replace(" ", "%20")
    online_label = {"ru": "Оформить онлайн заказ", "en": "Order online"}[lang]
    rows = [f'<a href="../order.html" class="btn-rose flex items-center justify-center gap-2 font-medium py-2.5 px-4 rounded-xl text-xs w-full">{ORDER_SVG} {online_label}</a>']
    for url, label, svg in order_contacts(lang, t):
        href = f"{url}?text={msg}" if ("wa.me" in url or "t.me" in url) else url
        rows.append(f'<a href="{href}" target="_blank" rel="noopener noreferrer" class="btn-rose flex items-center justify-center gap-2 font-medium py-2.5 px-4 rounded-xl text-xs w-full">{svg} {label}</a>')
    rows.append(f'<a href="{IG_RU}" target="_blank" rel="noopener noreferrer" class="btn-rose flex items-center justify-center gap-2 font-medium py-2.5 px-4 rounded-xl text-xs w-full">{IG_SVG} Instagram</a>')
    btns = "\n                    ".join(rows)
    return f'''<div class="flex flex-col gap-4">
                    {btns}
                </div>'''

def product_imgs(p):
    """Список всех фото товара: главное (products.csv) + 2..40.webp из папки."""
    imgs = [p["img"]]
    for n in range(2, 41):
        cand = os.path.join(ROOT, "img", "products", p["slug"], f"{n}.webp")
        if os.path.exists(cand):
            imgs.append(f"img/products/{p['slug']}/{n}.webp")
    return imgs

def product_cat(p):
    """Категории для фильтра каталога — МУЛЬТИ (через пробел). Комбо видно во ВСЕХ своих
    категориях: набор «шары + 25 роз + торт» покажется в Шарах, в 25 розах и в Тортах.
    Фильтр в каталоге матчит любую метку из data-cat (' '.join)."""
    import re as _re
    s = p["slug"].lower()
    n = p.get("name_ru", "").lower()
    if s.startswith("dop-"):
        return "addon"  # доп-товары: своя категория, НЕ в общем каталоге
    cats = []
    # числа роз в НАЗВАНИИ (перед словом «роз…»): 25/51/101/151
    for num in _re.findall(r'(\d+)\s*[а-яё-]*\s*роз', n):
        _v = int(num)
        c = "r101" if _v >= 101 else ("r51" if _v == 51 else None)  # 05.12.2026: 25 роз сняты с продажи
        if c and c not in cats:
            cats.append(c)
    has_balloons = ("shar" in s) or ("шар" in n)
    has_cake = s.startswith("tort") or s.startswith("cake") or ("торт" in n) or ("cake" in s)
    is_nabor = s.startswith("podarochnyy-nabor") or s.startswith("podarok-nabor")
    is_prazdnik = s.startswith("nabor-prazdnik") or ("prazdnik" in s)
    if has_balloons and "balloons" not in cats:
        cats.append("balloons")
    if s == "svyazka-9-rozovo-krasnyh-serdec-25-rozovyh-roz" and "balloons" not in cats:
        cats.append("balloons")  # id167: связка шаров-сердец, в названии нет «шар»
    if has_cake and "cakes" not in cats:
        cats.append("cakes")
    if s == "yarkiy-sbornyy-buket-tort-happy-birthday" and "mixed" not in cats:
        cats.insert(0, "mixed")
    if s == "yarkaya-sbornaya-korzina-15-rozovyh-sharov" and "mixed" not in cats:
        cats.insert(0, "mixed")  # id142: сборная корзина + шары = комбо (Сборные + Шары)
    if s in ("prazdnichnyy-sbornyy-buket-i-shokoladnyy-tort", "sbornyy-buket-belaya-upakovka-7-sharov") and "mixed" not in cats:
        cats.insert(0, "mixed")  # 01.10: id69/id104 — в составе сборный букет (аудит матрицы)
    if s in ("sbornyy-buket-cifry-55-otkrytka", "nezhnaya-sbornaya-korzina-tort", "yarkiy-sbornyy-buket-gerbery-tort", "nebolshaya-sbornaya-korzina-15-sharov", "ogromnaya-sbornaya-korzina-shokoladnyy-tort", "sbornyy-buket-3-folgirovannyh-shara-tara") and "mixed" not in cats:
        cats.insert(0, "mixed")  # id244/245/247/248: сборные в комбо
    if s == "51-belo-rozovaya-roza-podarochnyy-nabor-krasota-vietnama" and "nabory" not in cats:
        cats.append("nabory")  # id278: 51 роза + два подарочных набора = комбо с наборами
    if s == "sbornyy-buket-cifry-55-otkrytka" and "balloons" not in cats:
        cats.append("balloons")  # id244: цифры «55» = фольгированные шары, в названии нет «шар»
    if s == "svyazka-7-cherno-zolotyh-sharov-pirozhnoe" and "cakes" not in cats:
        cats.append("cakes")  # id252: пирожное = раздел Торты → комбо
    if s == "25-belyh-roz-pirozhnoe-otkrytka" and "cakes" not in cats:
        cats.append("cakes")  # 01.10: id188 — пирожное = раздел Торты (аудит матрицы)
    if s in ("yarkaya-sbornaya-korzina-nabor-sharov-l-cifry-29", "stilnaya-sbornaya-korzina-101-rozovaya-25-rozovaya-eustoma", "sbornyy-buket-51-belaya-roza-evkalipt-eustomy-25-rozovyh-roz-tort") and "mixed" not in cats:
        cats.insert(0, "mixed")  # id157/id160: сборная корзина в комбо
    if s == "muzhskaya-stoyka-7-sharov-pirozhnoe" and "cakes" not in cats:
        cats.append("cakes")  # 14.12.2026 id295: пирожное = раздел Торты → комбо
    if s == "dofaminovyy-buket-rozovye-cifry-29-35-sharov-pod-potolok-mini-tort" and "mixed" not in cats:
        cats.insert(0, "mixed")  # 14.12.2026 id296: дофаминовый (сборный) букет в комбо
    if s == "zolotye-cifry-25-nezhnaya-sbornaya-korzina":
        if "mixed" not in cats: cats.insert(0, "mixed")
        if "balloons" not in cats: cats.append("balloons")  # 14.12.2026 id299: цифры «25» = фольгированные шары
    # 22.10.2026 (Олег): несколько букетов в одном товаре = КОМБО. В разделах 25/51/101 — только одиночные букеты,
    # всё составное — только в «Комбо-наборах» (иначе люди путаются). 'multi' = несколько букетов одной категории.
    if "сборн" in n and any(c in cats for c in ("r51", "r101")) and "mixed" not in cats:
        cats.insert(0, "mixed")
    if len(_re.findall(r'(\d+)\s*[а-яё-]*\s*роз', n)) >= 2 and len(cats) == 1:
        cats.append("multi")
    if is_nabor and "nabory" not in cats:
        cats.insert(0, "nabory")
    if is_prazdnik and "prazdnik" not in cats:
        cats.insert(0, "prazdnik")
    if not cats:
        cats = ["mixed"]
    return " ".join(cats)

NEW_BALLOONS_223 = ("nabor-sharov-s-rozovye-zvezdy-golubye-serdca", "nabor-sharov-l-raduzhnye-cifry-30-15-rozovyh", "nabor-sharov-l-serebryanye-cifry-39-serdca", "svyazka-15-rezinovyh-sharov-rozovye-belye-serebryanye", "nabor-sharov-s-sirenevo-goluboy-happy-birthday", "svyazka-15-hromirovannyh-rezinovyh-sharov-rozovoe-zoloto", "nabor-sharov-s-happy-birthday-7-serebristo-bezhevyh", "nabor-sharov-s-7-rozovo-bezhevyh-sharov", "svyazka-9-rozovo-krasnyh-serdec", "nabor-sharov-s-zolotye-cifry-45", "nabor-sharov-s-rozovye-i-malinovye-zvezdy", "nabor-sharov-l-zolotye-cifry-40-sinie-zolotye", "nabor-sharov-m-bezhevye-cifry-22", "svyazka-belyh-rezinovyh-sharov-zhemchuzhnye-serdca", "nabor-sharov-s-7-rozovyh-serdec-i-zvezd", "nabor-sharov-l-zolotye-cifry-52-serdca")
def product_color(p):
    """Цвет роз для фильтра (red/white/pink/purple/'')."""
    s = p["slug"].lower()
    if s in ("krasnaya-cifra-2-dve-stoyki-po-10-rezinovyh-sharov", "dofaminovyy-buket-rozovye-cifry-29-35-sharov-pod-potolok-mini-tort"):
        return ""  # 14.12.2026 id298 шары («kras» от цифры), id296 яркий микс («rozovye» от цифр) — фильтра цвета нет
    if s in NEW_BALLOONS_223:
        return ""  # id223–id242: наборы шаров — фильтра цвета роз нет
    if s.startswith("dop-"):
        return ""  # у доп-товаров цвета роз нет
    if s in ("101-rozovaya-roza-belaya-upakovka-plastikovaya-tara",
             "25-nezhno-rozovaya-roza-belaya-upakovka-otkrytka"):
        return "pink"  # id145/id146: розы розовые, «belaya» упаковка не должна давать white
    if s in ("51-rozovaya-roza-belaya-upakovka-shokoladnyy-tort-dollary", "51-rozovaya-roza-belaya-upakovka-tort-klubnika-svechi"):
        return "pink"  # id154: розы розовые, «belaya» упаковка не должна давать white
    if s in ("27-cherno-belyh-rezinovyh-geliyevyh-sharov-svyazka", "25-oranzhevaya-roza-belaya-upakovka", "nabor-sharov-s-7-rozovo-fioletovyh", "51-korallovaya-roza-belaya-upakovka-rozovaya-lenta"):
        return ""  # id156 шары, id159 оранжевые — фильтра нет, «bel» не должно давать white
    if s == "151-krasnaya-roza-belaya-upakovka-101-belo-rozovaya-korzina":
        return "red"
    if s == "svyazka-9-rozovo-krasnyh-serdec-25-rozovyh-roz":
        return "pink"  # id167: розы розовые, «krasnyh» от сердец не должно давать red
    if s.startswith("podarochnyy-nabor") or s.startswith("podarok-nabor") or s.startswith("tort"):
        return ""  # у подарочных наборов и тортов цвета роз нет («krasota» не должно давать red)
    if s.startswith("151-rozovaya-roza-fioletovyy-ottenok"):
        return "pink"
    if s == "151-nezhno-rozovaya-roza-belaya-upakovka":
        return "pink"  # цветы нежно-розовые, «belaya» упаковка не должна давать white
    if s in ("101-rozovaya-roza-25-belyh-roz-2-tary-shar", "25-rozovyh-roz-belaya-upakovka-shokoladnyy-tort"):
        return "pink"  # id216/id220: розы розовые, «bel» не должно давать white
    if s == "101-pokrashennaya-roza-korzina-serdce":
        return ""  # id219: окрашенные голубые/синие, «pokrashennaya» содержит «kras»
    if s == "101-sinyaya-okrashennaya-roza-korzina":
        return ""  # id190: синие окрашенные, «okrashennaya» содержит «kras» — не red
    if s == "101-malinovaya-roza-s-taroy":
        return "pink"  # id285: малиновые розы, в слаге нет rozov
    if s == "101-malinovaya-roza-korzina-bukva-v":
        return "pink"  # id187: малиновые розы, в слаге нет rozov
    if s == "51-malinovaya-roza-belaya-upakovka-prazdnichnyy-tort":
        return "pink"  # id134: коралово-малиновые розы, «belaya» упаковка не должна давать white
    if "belo-rozov" in s:
        return "pink"
    if "kras" in s:
        return "red"
    if "bel" in s:
        return "white"
    if "rozov" in s:
        return "pink"
    if "fiolet" in s:
        return "purple"
    return ""

# 10.11.2026: заголовки товаров под реальные запросы (Search Console): «доставка цветов в Нячанге»,
# «доставка шаров», «торт на заказ», EN «Flower Delivery Nha Trang», KO «나트랑 꽃배달»/«풍선 배달».
SEO_SUFFIX = {
    "flowers":  {"ru": ["доставка цветов в Нячанге", "доставка цветов Нячанг", "цветы Нячанг"],
                 "en": ["Flower Delivery Nha Trang", "Flowers Nha Trang"], "ko": ["나트랑 꽃배달"]},
    "balloons": {"ru": ["доставка шаров в Нячанге", "шары Нячанг"],
                 "en": ["Balloon Delivery Nha Trang", "Balloons Nha Trang"], "ko": ["나트랑 풍선 배달"]},
    "cakes":    {"ru": ["торт на заказ в Нячанге", "торт Нячанг"],
                 "en": ["Cake Delivery Nha Trang", "Cake Nha Trang"], "ko": ["나트랑 케이크 배달"]},
    "gift":     {"ru": ["подарок с доставкой в Нячанге", "подарок Нячанг"],
                 "en": ["Gift Delivery Nha Trang", "Nha Trang"], "ko": ["나트랑 선물 배달"]},
    "party":    {"ru": ["оформление праздника в Нячанге", "Нячанг"],
                 "en": ["Party Decor Nha Trang", "Nha Trang"], "ko": ["나트랑 파티 데코"]},
}
SEO_WHAT = {"flowers": "цветов", "balloons": "шаров", "cakes": "тортов", "gift": "подарков", "party": ""}

def seo_kind(p):
    cats = product_cat(p).split()
    if "nabory" in cats: return "gift"
    if "prazdnik" in cats: return "party"
    if any(c in cats for c in ("r51", "r101", "mixed", "multi")): return "flowers"
    if "balloons" in cats: return "balloons"
    if "cakes" in cats: return "cakes"
    return "flowers"

def seo_title(p, name, lang, limit=70):
    opts = SEO_SUFFIX[seo_kind(p)][lang]
    for suf in opts + [{"ru": "Нячанг", "en": "Nha Trang", "ko": "나트랑"}[lang]]:
        t = f"{name} — {suf}"
        if len(t) <= limit:
            return t
    return f"{name} — " + {"ru": "Нячанг", "en": "Nha Trang", "ko": "나트랑"}[lang]

def seo_meta(p, name, lang):
    if lang == "ru":
        w = SEO_WHAT[seo_kind(p)]
        dl = f"Бесплатная доставка {w} по Нячангу" if w else "Бесплатная доставка по центру Нячанга"
        return f"{name}. Цена {p['price']}. {dl} со следующего дня; заказ онлайн или через оператора."
    if lang == "en":
        return f"{name}. Price {price_loc(p['price'], lang)}. Free delivery in central Nha Trang from the next day; order online or via WhatsApp."
    return f"{name}. 가격 {price_loc(p['price'], lang)}. 나트랑 시내 중심 무료 배달, 온라인 주문은 다음 날부터; 카카오톡 상담."


def product_card(p, lang, base, t):
    name = p[f"name_{lang}"]
    desc = p[f"desc_{lang}"]
    alt = p[f"alt_{lang}"]
    url = f"{base}catalog/{p['slug']}-{lang}.html"
    imgs = product_imgs(p)
    slides = "".join(
        f'<img src="{base}{im}" alt="{html.escape(alt)}" loading="lazy" class="pcard-slide{" active" if i==0 else ""}">'
        for i, im in enumerate(imgs))
    nav = ""
    if len(imgs) > 1:
        dots = "".join(f'<span class="pcard-dot{" active" if i==0 else ""}"></span>' for i in range(len(imgs)))
        nav = ('<button type="button" class="pcard-arrow pcard-prev" aria-label="prev">‹</button>'
               '<button type="button" class="pcard-arrow pcard-next" aria-label="next">›</button>'
               f'<div class="pcard-dots">{dots}</div>')
    return f'''<div class="reveal product-card bg-white rounded-2xl overflow-hidden flex flex-col group" data-cat="{product_cat(p)}" data-color="{product_color(p)}">
                <div class="pcard-slider">
                    {slides}
                    {nav}
                </div>
                <a href="{url}" class="p-5 flex flex-col flex-grow">
                    <h3 class="font-serif text-xl font-bold mb-1" style="color:#1a1a1a;">{html.escape(CARD_SHORT.get(p.get("slug",""),{}).get(lang,name))}</h3>
                    {combo_badge_html(product_cat(p), lang)}
                    <p class="text-stone-600 text-xs mb-3 flex-grow">{html.escape(desc)}</p>
                    <p class="font-bold text-base mb-0.5" style="color:#1a1a1a;">{html.escape(price_loc(p['price'], lang))}</p>
                    <p class="text-stone-500 text-xs mb-4">{html.escape(sub_loc(p['price_sub'], lang, p['price']))}</p>
                    <span class="btn-rose-filled text-center font-medium py-2.5 px-4 rounded-xl text-xs w-full">{t["details"]} →</span>
                </a>
            </div>'''

def gallery(p, base, alt):
    # Галерея на странице товара: слайдер с листанием (стрелки/свайп/точки)
    imgs = product_imgs(p)
    slides = "".join(
        f'<img src="{base}{im}" alt="{html.escape(alt)}{"" if i==0 else " "+str(i+1)}" loading="{"eager" if i==0 else "lazy"}" class="pcard-slide{" active" if i==0 else ""}">'
        for i, im in enumerate(imgs))
    nav = ""
    if len(imgs) > 1:
        dots = "".join(f'<span class="pcard-dot{" active" if i==0 else ""}"></span>' for i in range(len(imgs)))
        nav = ('<button type="button" class="pcard-arrow pcard-prev" aria-label="prev">‹</button>'
               '<button type="button" class="pcard-arrow pcard-next" aria-label="next">›</button>'
               f'<div class="pcard-dots">{dots}</div>')
    return f'''<div class="pcard-slider gallery-slider rounded-2xl border border-stone-100">
            {slides}
            {nav}
        </div>'''

COMBO_PARTS = {
    "ru": {"r51": "51 роза", "r101": "101 роза", "balloons": "шары", "cakes": "торт", "mixed": "сборный букет"},
    "en": {"r51": "51 roses", "r101": "101 roses", "balloons": "balloons", "cakes": "cake", "mixed": "mixed bouquet"},
    "ko": {"r51": "장미 51송이", "r101": "장미 101송이", "balloons": "풍선", "cakes": "케이크", "mixed": "혼합 부케"},
}
COMBO_LABEL = {"ru": "В наборе", "en": "Includes", "ko": "구성"}

def is_combo(cat):
    """Комбо = товар входит в несколько категорий (напр. розы + шары)."""
    return len([c for c in cat.split() if c not in ("nabory", "prazdnik")]) > 1

def combo_badge_html(cat, lang):
    if not is_combo(cat):
        return ""
    parts = [COMBO_PARTS.get(lang, COMBO_PARTS["ru"]).get(c) for c in cat.split()]
    parts = [x for x in parts if x]
    if not parts:
        return ""
    txt = COMBO_LABEL.get(lang, COMBO_LABEL["ru"]) + ": " + " · ".join(parts)
    return f'<p class="combo-note">🎁 {html.escape(txt)}</p>'

def format_desc_html(desc, cat, lang):
    """Красиво разбивает описание: строки по предложениям, список «в наборе» для комплектов,
    максимум один смайлик на строку (у большинства строк — без смайла, чтобы не пестрило)."""
    import re as _re
    s = _re.sub(r'\.\s*$', '', (desc or '').strip())
    parts = [x.strip().rstrip('.').strip() for x in _re.split(r'(?<=[.!?])\s+', s + '.') if x.strip()]
    DELIV = {'ru': ['доставим','доставк','привозим','привезём','привезем','по нячангу','следующего дня','вложим открытк','разворачива','в пакетах'],
             'en': ['delivery','deliver','next day','nha trang','card on request'],
             'ko': ['배달','나트랑','다음 날','카드','포장']}
    OCC = {'ru': ['идеаль','на день рожден','годовщин','юбилей','признан','повод','отличный подарок','подарок с'],
           'en': ['perfect for','birthday','anniversary','declaration','celebration'],
           'ko': ['생일','기념일','완벽','고백','축하']}
    dl = DELIV.get(lang, DELIV['ru']); oc = OCC.get(lang, OCC['ru'])
    first_emoji = '🎂' if 'cakes' in cat else ('🎈' if 'balloons' in cat else ('🎁' if ('prazdnik' in cat or 'nabory' in cat) else '💐'))
    out = []
    for i, part in enumerate(parts):
        low = part.lower()
        if part.count(',') >= 4:  # набор/комплект → список
            if ':' in part:
                head, rest = part.split(':', 1)
            else:
                head, rest = '', part
            items = [it.strip() for it in rest.split(',') if it.strip()]
            b = ''
            if head.strip():
                hh = head.strip(); hh = hh[0].upper() + hh[1:]
                b += f'<span style="display:block;margin-bottom:6px">{first_emoji} {html.escape(hh)}:</span>'
            b += '<ul style="margin:0 0 10px;padding:0;list-style:none">'
            for it in items:
                it = it[0].upper() + it[1:] if it else it
                b += f'<li style="margin:3px 0;padding-left:1.2em;position:relative"><span style="position:absolute;left:0;color:var(--rose)">•</span>{html.escape(it)}</li>'
            b += '</ul>'
            out.append(b); continue
        if i == 0:
            em = first_emoji + ' '; part = part[0].upper() + part[1:] if part else part
        elif any(w in low for w in dl): em = '🚚 '
        elif any(w in low for w in oc): em = '🎁 '
        else: em = ''
        out.append(f'<span style="display:block;margin-bottom:8px">{em}{html.escape(part)}</span>')
    return ''.join(out)


def render_product(p, lang, products):
    t = dict(T[lang])
    base = "../"
    name = p[f"name_{lang}"]
    desc = p[f"desc_{lang}"]
    alt = p[f"alt_{lang}"]
    hotel = HOTELS[int(p["id"]) % len(HOTELS)]
    slug = p["slug"]
    is_cake_only = product_cat(p).split() == ["cakes"]
    if is_cake_only:
        t.update(CAKE_T[lang])
    canonical = f"{DOMAIN}/catalog/{slug}-{lang}.html"
    alts = {l: f"{DOMAIN}/catalog/{slug}-{l}.html" for l in LANGS}
    _tovar = "тортов" if product_cat(p) == "cakes" else "цветов"
    title = seo_title(p, name, lang)
    meta = seo_meta(p, name, lang)

    # Похожие — 3 следующих по кругу. Для отдельного торта выбираем именно
    # другие отдельные торты, чтобы заголовок «Похожие торты» не вёл к розам.
    related_pool = ([item for item in products if product_cat(item).split() == ["cakes"]]
                    if is_cake_only else products)
    idx = related_pool.index(p)
    related = [related_pool[(idx + k) % len(related_pool)] for k in range(1, 4)]
    rel_cards = "\n            ".join(product_card(r, lang, base, t) for r in related)

    hotel_text = t["hotel_text"].format(hotel=hotel)
    faq = [(t["faq_q1"], t["faq_a1"].format(hotel=hotel)),
           (t["faq_q2"], t["faq_a2"]),
           (t["faq_q3"], t["faq_a3"])]
    faq_html = "\n            ".join(
        f'<div class="faq-item reveal"><h3 class="font-bold text-sm mb-2 flex items-start gap-2" style="color:#1a1a1a;"><span style="color:var(--rose);">Q</span> {html.escape(q)}</h3><p class="text-stone-600 text-sm leading-relaxed">{html.escape(a)}</p></div>'
        for q, a in faq)
    faq_schema = ",".join(
        '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}'
        % (jstr(q), jstr(a)) for q, a in faq)

    schema = (
        '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Product",'
        '"name":%s,"image":%s,"description":%s,'
        '"brand":{"@type":"Brand","name":%s},'
        '"offers":{"@type":"Offer","price":"%s","priceCurrency":"VND","availability":"https://schema.org/InStock","url":%s}}</script>'
        % (jstr(name), jstr(f"{DOMAIN}/{p['img']}"), jstr(desc), jstr(BRAND[lang]), price_num(p["price"]), jstr(canonical))
    )
    faqschema = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[%s]}</script>' % faq_schema
    breadcrumbschema = (
        '<script type="application/ld+json">{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
        '{"@type":"ListItem","position":1,"name":%s,"item":"%s/"},'
        '{"@type":"ListItem","position":2,"name":%s,"item":"%s/catalog-%s.html"},'
        '{"@type":"ListItem","position":3,"name":%s,"item":%s}]}</script>'
        % (jstr(t["nav_home"]), DOMAIN, jstr(t["nav_catalog"]), DOMAIN, lang, jstr(name), jstr(canonical)))

    u = dict(UI[lang])
    if is_cake_only:
        u.update(CAKE_UI[lang])
    body = f'''    <main class="flex-grow">
    <nav class="max-w-5xl mx-auto px-6 pt-8 pb-2 text-xs text-stone-400">
        <a href="{base}catalog-{lang}.html" class="hover:text-[#c0687a]">{t["nav_catalog"]}</a> / <span style="color:#1a1a1a;">{html.escape(name)}</span>
    </nav>
    <section class="max-w-5xl mx-auto px-6 py-8 grid md:grid-cols-2 gap-10 items-start">
        <div class="reveal">
        {gallery(p, base, alt)}
        </div>
        <div class="reveal flex flex-col">
            <div class="flex gap-2 mb-4">
                <span class="badge">{IC_FLOWER} {u["b_fresh"]}</span>
                <span class="badge">{IC_CLOCK} {u["b_day"]}</span>
            </div>
            <h1 class="font-serif text-3xl md:text-4xl font-bold mb-4 leading-tight" style="color:#1a1a1a;">{html.escape(name)}</h1>
            <div class="text-stone-600 mb-6 leading-relaxed">{format_desc_html(desc, product_cat(p), lang)}</div>
            <div class="price-box mb-6">
                <p class="font-bold text-3xl mb-1" style="color:#1a1a1a;">{html.escape(price_loc(p['price'], lang))}</p>
                <p class="text-stone-500 text-sm">{html.escape(sub_loc(p['price_sub'], lang, p['price']))}</p>
            </div>
            {order_buttons(name, t, lang)}
            <div class="flex flex-wrap gap-2 mt-5">
                <span class="chip">{IC_TRUCK} {u["chip_free"]}</span>
                <span class="chip">{IC_CLOCK} {u["chip_day"]}</span>
                <span class="chip">{IC_CARD} {u["chip_pay"]}</span>
            </div>
        </div>
    </section>
    {trust_bar(lang, base)}

    <section class="max-w-5xl mx-auto px-6 py-6">
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div class="feature reveal"><div class="icon-badge mx-auto mb-3">{IC_FLOWER}</div><h3 class="font-bold text-sm mb-1" style="color:#1a1a1a;">{u["f1t"]}</h3><p class="text-stone-500 text-xs leading-relaxed">{u["f1d"]}</p></div>
            <div class="feature reveal"><div class="icon-badge mx-auto mb-3">{IC_CLOCK}</div><h3 class="font-bold text-sm mb-1" style="color:#1a1a1a;">{u["f2t"]}</h3><p class="text-stone-500 text-xs leading-relaxed">{u["f2d"]}</p></div>
            <div class="feature reveal"><div class="icon-badge mx-auto mb-3">{IC_HOTEL}</div><h3 class="font-bold text-sm mb-1" style="color:#1a1a1a;">{u["f3t"]}</h3><p class="text-stone-500 text-xs leading-relaxed">{u["f3d"]}</p></div>
        </div>
    </section>

    <section class="max-w-3xl mx-auto px-6 py-8">
        <div class="sec-card reveal mb-6">
            <div class="flex items-center gap-3 mb-4">
                <div class="icon-badge">{IC_FLOWER}</div>
                <h2 class="font-serif text-2xl font-bold" style="color:#1a1a1a;">{t["composition"]}</h2>
            </div>
            <p class="text-stone-600 leading-relaxed accent-bar">{html.escape(name)} — {html.escape(desc)}. {html.escape(hotel_text)}</p>
        </div>
        <div class="sec-card reveal">
            <div class="flex items-center gap-3 mb-4">
                <div class="icon-badge">{IC_TRUCK}</div>
                <h2 class="font-serif text-2xl font-bold" style="color:#1a1a1a;">{t["delivery"]}</h2>
            </div>
            <ul class="space-y-3">
                <li class="check-li">{IC_CHECK}<span>{u["dl_free"]}</span></li>
                <li class="check-li">{IC_CHECK}<span>{u["dl_day"]}</span></li>
                <li class="check-li">{IC_CHECK}<span>{u["dl_cam"]}</span></li>
                <li class="check-li">{IC_CARD}<span>{u["dl_pay"]}</span></li>
            </ul>
        </div>
    </section>

    <section class="max-w-3xl mx-auto px-6 py-8">
        <h2 class="font-serif text-2xl font-bold mb-6 text-center" style="color:#1a1a1a;">{t["faq"]}</h2>
        <div class="space-y-3">
            {faq_html}
        </div>
    </section>

    {reviews_block(lang, base)}

    <section class="max-w-5xl mx-auto px-6 py-12">
        <h2 class="font-serif text-2xl font-bold mb-8 text-center" style="color:#1a1a1a;">{t["related"]}</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
            {rel_cards}
        </div>
        <div class="text-center mt-10">
            <a href="{base}catalog-{lang}.html" class="btn-rose inline-block font-medium py-2.5 px-6 rounded-xl text-sm">{t["back"]}</a>
        </div>
    </section>
    </main>
'''
    lang_urls = {l: f"{p['slug']}-{l}.html" for l in LANGS}
    return (head(lang, title, meta, canonical, alts, base, p["img"])
            + schema + faqschema + breadcrumbschema + header(lang, base, lang_urls) + body + footer(base, lang) + SCRIPTS.replace("__BASE__", base))

def jstr(s):
    import json
    return json.dumps(s, ensure_ascii=False)

ARTICLES_BANNER_IMG = "img/site/articles-banner.avif"
ARTICLES_KICKER = {"ru": "читайте", "en": "read", "ko": "읽어보기"}
ARTICLES_CTA = {"ru": "смотреть статьи →", "en": "view articles →", "ko": "블로그 보기 →"}

def articles_block(lang, base):
    """Сквозной блок 'Статьи' — баннер с фото в стиле блока «Гелиевые шары»."""
    t = T[lang]
    return f'''
    <!-- Сквозной блок: Статьи -->
    <section class="reveal py-10 px-4 max-w-5xl mx-auto w-full">
        <a href="{base}blog-{lang}.html" class="block rounded-3xl overflow-hidden relative group" style="height: 340px;">
            <img src="{base}{ARTICLES_BANNER_IMG}" alt="{t["blog_h1"]}" class="w-full h-full object-cover transition-transform duration-700 ease-in-out group-hover:scale-105">
            <div class="absolute inset-0 transition-opacity duration-500" style="background: linear-gradient(to right, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.15) 100%);"></div>
            <div class="absolute inset-0 flex flex-col justify-center px-10 md:px-14">
                <p class="text-xs tracking-widest uppercase mb-3 font-medium" style="color:#fce8ee; opacity:0.85;">{ARTICLES_KICKER[lang]}</p>
                <h2 class="font-serif text-4xl md:text-5xl font-medium italic text-white mb-4 leading-tight">{t["blog_h1"]}</h2>
                <p class="text-white/80 text-sm mb-6 max-w-xs">{t["blog_sub"]}</p>
                <span class="inline-flex items-center gap-2 text-sm font-medium text-white border border-white/50 rounded-xl px-5 py-2.5 self-start transition-all duration-300 group-hover:bg-white group-hover:text-stone-800">{ARTICLES_CTA[lang]}</span>
            </div>
        </a>
    </section>
'''

GMAPS = "https://maps.app.goo.gl/3H4ngJ1UoLrMDkiS7?g_st=ic"
REVIEW_IMGS = ["img/site/review-1.webp", "img/site/review-2.webp", "img/site/review-3.webp"]

def trust_bar(lang, base):
    """Полоса доверия. 01.10.2026: цифры подтвердил Олег — 2000+ букетов, 157 отзывов на Google."""
    u = UI[lang]
    return f'''
    <section class="reveal py-8 px-4 border-b border-stone-100">
        <div class="max-w-4xl mx-auto">
            <div class="grid grid-cols-3 divide-x divide-stone-100">
                <div class="flex flex-col items-center px-4 py-2 text-center">
                    <div class="text-2xl md:text-3xl font-bold" style="color:#1a1a1a;">2000+</div>
                    <div class="text-stone-400 text-xs font-medium mt-1">{ {"ru":"букетов доставлено","en":"bouquets delivered","ko":"꽃다발 배달 완료"}[lang] }</div>
                </div>
                <div class="flex flex-col items-center px-4 py-2 text-center">
                    <div class="flex items-center justify-center gap-1">
                        <span class="text-2xl md:text-3xl font-bold" style="color:#1a1a1a;">157</span><span style="color:#f5b301;">{IC_STAR}</span>
                    </div>
                    <div class="text-stone-400 text-xs font-medium mt-1">{u["rev_h"]}</div>
                </div>
                <div class="flex flex-col items-center px-4 py-2 text-center">
                    <div class="text-2xl md:text-3xl font-bold" style="color:#1a1a1a;">💵</div>
                    <div class="text-stone-400 text-xs font-medium mt-1">{u["st3"]}</div>
                </div>
            </div>
            <div class="text-center mt-4">
                <a href="{GMAPS}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-2 font-medium text-xs hover:underline transition" style="color:#c0687a;">
                    <span style="color:#f5b301;">{IC_STAR}</span> {u["rev_cta"]}
                </a>
            </div>
        </div>
    </section>
'''

def reviews_block(lang, base=""):
    """Живая карусель реальных Google-отзывов (единый источник seo/reviews_data.py).
    Отзывы показываем на всех языках, каждый на своём: ru/en/ko."""
    import reviews_data
    return "\n    " + reviews_data.carousel_section(lang, base)

# Дерево категорий каталога (30.09.2026): Цветы/Шары/Подарки/Оформление с раскрытием подкатегорий
TREE={
 'ru':[('l1',None,[('','🌸 Все'),('flowers','💐 Цветы'),('balloons','🎈 Шары'),('gifts','🎁 Подарки'),('decor','🎉 Оформление праздников')]),
       ('sub','flowers',[('flowers','Все цветы'),('mixed','💐 Сборные'),('baskets','🧺 Корзины'),('roses','🌹 Розы')]),
       ('sub','roses',[('roses','Все розы'),('r51','51 роза'),('r101','101+ роз')]),
       ('sub','balloons',[('balloons','Все шары'),('b-helium','🎈 Фольгированные'),('b-latex','🎈 Резиновые'),('b-combo','💐 С цветами и тортом')]),
       ('sub','gifts',[('gifts','Все подарки'),('nabory','🎁 Подарочные наборы'),('cakes','🎂 Торты')])],
 'en':[('l1',None,[('','🌸 All'),('flowers','💐 Flowers'),('balloons','🎈 Balloons'),('gifts','🎁 Gifts'),('decor','🎉 Party decor')]),
       ('sub','flowers',[('flowers','All flowers'),('mixed','💐 Mixed'),('baskets','🧺 Baskets'),('roses','🌹 Roses')]),
       ('sub','roses',[('roses','All roses'),('r51','51 roses'),('r101','101+ roses')]),
       ('sub','balloons',[('balloons','All balloons'),('b-helium','🎈 Foil'),('b-latex','🎈 Latex'),('b-combo','💐 With flowers & cake')]),
       ('sub','gifts',[('gifts','All gifts'),('nabory','🎁 Gift sets'),('cakes','🎂 Cakes')])],
 'ko':[('l1',None,[('','🌸 전체'),('flowers','💐 꽃'),('balloons','🎈 풍선'),('gifts','🎁 선물'),('decor','🎉 파티 데코')]),
       ('sub','flowers',[('flowers','꽃 전체'),('mixed','💐 혼합'),('baskets','🧺 꽃바구니'),('roses','🌹 장미')]),
       ('sub','roses',[('roses','장미 전체'),('r51','장미 51'),('r101','장미 101+')]),
       ('sub','balloons',[('balloons','풍선 전체'),('b-helium','🎈 호일'),('b-latex','🎈 라텍스'),('b-combo','💐 꽃·케이크 콤보')]),
       ('sub','gifts',[('gifts','선물 전체'),('nabory','🎁 선물 세트'),('cakes','🎂 케이크')])],
}
def catalog_tree_html(lang):
    out=[]
    for kind,parent,btns in TREE[lang]:
        b=''.join(f'<button type="button" class="filt{" active" if (kind=="l1" and v=="") else ""}" data-val="{v}">{l}</button>' for v,l in btns)
        attr=' data-parent="%s" hidden'%parent if parent else ''
        out.append(f'<div class="filt-group tree-{kind}" data-filter="tree"{attr}>{b}</div>')
    return ''.join(out)

def render_catalog(lang, products):
    t = T[lang]
    base = ""
    canonical = f"{DOMAIN}/catalog-{lang}.html"
    alts = {l: f"{DOMAIN}/catalog-{l}.html" for l in LANGS}
    if lang == "ru":
        title = "Каталог цветов в Нячанге — цены на букеты и доставку"
        meta = "Каталог цветов и букетов в Нячанге с ценами от 500 000 ₫. Розы, корзины, шары и наборы; бесплатная онлайн-доставка со следующего дня."
    elif lang == "en":
        title = "Flower & Bouquet Catalog Nha Trang — Prices & Delivery"
        meta = "Browse flowers and bouquets in Nha Trang with prices from 500,000₫. Roses, baskets, balloons and gifts; free delivery in the city center from the next day."
    else:
        title = "나트랑 꽃배달 카탈로그 — 장미·꽃다발 가격"
        meta = "나트랑 꽃배달 상품과 가격을 한눈에 확인하세요. 장미·꽃다발·꽃바구니 500,000동부터, 시내 중심 무료 배달은 온라인 주문 다음 날부터 가능합니다."
    cards = "\n            ".join(product_card(p, lang, base, t) for p in products)
    FILT = {
        "ru": {"cat": [("", "🌸 Все"), ("r51", "🌹 51 роза"), ("r101", "🌹 101+ роз"), ("mixed", "💐 Сборные"), ("balloons", "🎈 Шары"), ("cakes", "🎂 Торты"), ("nabory", "🎁 Наборы")],
               "color": [("", "🎨 Все цвета"), ("red", "❤️ Красные"), ("white", "🤍 Белые"), ("pink", "💗 Розовые"), ("purple", "💜 Фиолетовые")]},
        "en": {"cat": [("", "🌸 All"), ("r51", "🌹 51 roses"), ("r101", "🌹 101+ roses"), ("mixed", "💐 Mixed"), ("balloons", "🎈 Balloons"), ("cakes", "🎂 Cakes"), ("nabory", "🎁 Gift sets")],
               "color": [("", "🎨 All colors"), ("red", "❤️ Red"), ("white", "🤍 White"), ("pink", "💗 Pink"), ("purple", "💜 Purple")]},
        "ko": {"cat": [("", "🌸 전체"), ("r51", "🌹 장미 51"), ("r101", "🌹 장미 101+"), ("mixed", "💐 혼합"), ("balloons", "🎈 풍선"), ("cakes", "🎂 케이크"), ("nabory", "🎁 선물 세트")],
               "color": [("", "🎨 전체 색상"), ("red", "❤️ 레드"), ("white", "🤍 화이트"), ("pink", "💗 핑크"), ("purple", "💜 퍼플")]},
    }[lang]
    SORT = {
        "ru": [("asc", "Цена ↑"), ("desc", "Цена ↓")],
        "en": [("asc", "Price ↑"), ("desc", "Price ↓")],
        "ko": [("asc", "가격 ↑"), ("desc", "가격 ↓")],
    }[lang]
    def filt_group(kind):
        btns = "".join(
            f'<button type="button" class="filt{" active" if v=="" else ""}" data-val="{v}">{lbl}</button>'
            for v, lbl in FILT[kind])
        return f'<div class="filt-group" data-filter="{kind}">{btns}</div>'
    sort_btns = "".join(
        f'<button type="button" class="filt{" active" if v=="asc" else ""}" data-val="{v}">{lbl}</button>'
        for v, lbl in SORT)
    sort_bar = f'<div class="sort-bar"><div class="filt-group" data-filter="sort">{sort_btns}</div></div>'
    COUNT_TPL = {"ru": "Всего товаров: {n}", "en": "Total products: {n}", "ko": "전체 상품: {n}개"}[lang]
    COUNT_STYLE = ("font-size:13px;color:#6b6b6b;font-weight:600;background:#fff;"
                   "border:1px solid #f0e0e5;border-radius:999px;padding:.4rem .95rem;margin-top:.25rem;")
    count_box = f'<div id="catCount" data-tpl="{COUNT_TPL}" style="{COUNT_STYLE}"></div>'
    filters = f'{sort_bar}<span id="flowers" class="cat-anchor"></span><span id="balloons" class="cat-anchor"></span><span id="gifts" class="cat-anchor"></span><span id="decor" class="cat-anchor"></span><div class="cat-filters">{catalog_tree_html(lang)}{filt_group("color")}{count_box}</div>'
    body = f'''    <main class="flex-grow">
    <section class="py-12 px-4 max-w-5xl mx-auto text-center">
        <h1 class="font-serif text-3xl md:text-4xl font-bold mb-3" style="color:#1a1a1a;">{t["catalog_h1"]}</h1>
        <p class="text-stone-500 text-sm max-w-xl mx-auto">{t["catalog_sub"]}</p>
    </section>
    {trust_bar(lang, base)}
    <section class="pb-16 px-4 max-w-5xl mx-auto pt-12">
        {filters}
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
            {cards}
        </div>
    </section>
    {reviews_block(lang, base)}
    {articles_block(lang, base)}
    </main>
'''
    lang_urls = {l: f"catalog-{l}.html" for l in LANGS}
    return head(lang, title, meta, canonical, alts, base, products[0]["img"]) + header(lang, base, lang_urls) + body + footer(base, lang) + SCRIPTS.replace("__BASE__", base)

# ---------- СТАТЬИ (блог) ----------
ARTICLES_DIR = os.path.join(HERE, "articles")
BLOG_DIR = os.path.join(ROOT, "blog")
os.makedirs(BLOG_DIR, exist_ok=True)

def load_articles():
    """Читает seo/articles/*.json. Возвращает список dict, отсортированный по date desc."""
    arts = []
    if os.path.isdir(ARTICLES_DIR):
        for fn in os.listdir(ARTICLES_DIR):
            if fn.endswith(".json"):
                with open(os.path.join(ARTICLES_DIR, fn), encoding="utf-8") as f:
                    arts.append(json.load(f))
    arts.sort(key=lambda a: a.get("date", ""), reverse=True)
    return arts

# Перевод меток категорий статей (в реестре они на русском) — 28.11.2026
ART_CAT_TR = {"Гид": ("Guide", "가이드"), "Повод": ("Occasion", "기념일"), "Получатель": ("For whom", "받는 사람"),
              "Уход": ("Care", "관리"), "Отель": ("Hotel", "호텔"), "Гео": ("Location", "지역"), "Шары": ("Balloons", "풍선"),
              "Цветок": ("Flowers", "꽃"), "Праздник": ("Holiday", "축하"), "Авторская": ("Author", "글쓴이")}
def art_cat(art, lang):
    c = art.get("category", "")
    if lang in ("en", "ko") and c in ART_CAT_TR:
        return ART_CAT_TR[c][0 if lang == "en" else 1]
    return c

def _read_minutes(art, lang):
    words = len(re.sub(r"<[^>]+>", " ", " ".join(s["html"] for s in art[lang]["sections"])).split())
    return max(2, round(words / 180))

def article_card(art, lang, base):
    a = art[lang]
    u = UI[lang]
    url = f"{base}blog/{art['slug']}-{lang}.html"
    cover = art.get("photo")
    img = (f'<div class="card-img-wrap"><img src="{base}{cover}" alt="{html.escape(a["title"])}" loading="lazy" class="w-full h-48 object-cover"></div>'
           if cover else
           f'<div class="card-img-wrap flex items-center justify-center" style="height:12rem;background:linear-gradient(135deg,#fce8ee,#fdf4f7);"><span class="font-serif text-2xl" style="color:#c0687a;">{IC_FLOWER}</span></div>')
    return f'''<a href="{url}" class="reveal product-card bg-white rounded-2xl overflow-hidden flex flex-col group">
                {img}
                <div class="p-5 flex flex-col flex-grow">
                    <span class="text-xs font-medium mb-2" style="color:#c0687a;">{html.escape(art_cat(art, lang))}</span>
                    <h3 class="font-serif text-lg font-bold mb-2 leading-snug" style="color:#1a1a1a;">{html.escape(a["title"])}</h3>
                    <p class="text-stone-500 text-xs mb-4 flex-grow">{html.escape(a.get("excerpt", a["intro"])[:120])}…</p>
                    <span class="text-xs font-medium" style="color:#c0687a;">{u["art_read"]} →</span>
                </div>
            </a>'''

def article_cta(lang, base):
    u = UI[lang]; t = T[lang]
    return f'''
    <section class="reveal py-12 px-4">
        <div class="max-w-3xl mx-auto sec-card text-center" style="background:#fdf4f7;">
            <div class="icon-badge mx-auto mb-4">{IC_FLOWER}</div>
            <h2 class="font-serif text-2xl font-bold mb-2" style="color:#1a1a1a;">{u["art_cta_h"]}</h2>
            <p class="text-stone-600 text-sm mb-6 max-w-xl mx-auto">{u["art_cta_sub"]}</p>
            <div class="flex flex-col sm:flex-row gap-4 justify-center max-w-md mx-auto">
                {"".join(f'<a href="{u}" target="_blank" rel="noopener noreferrer" class="{("btn-rose-filled" if i==0 else "btn-rose")} flex items-center justify-center gap-2 font-medium py-3 px-6 rounded-xl text-sm">{svg} {label}</a>' for i, (u, label, svg) in enumerate(order_contacts(lang, t)))}
            </div>
        </div>
    </section>
'''

def render_article(art, lang, products, all_articles):
    t = T[lang]; u = UI[lang]; a = art[lang]
    base = "../"
    slug = art["slug"]
    canonical = f"{DOMAIN}/blog/{slug}-{lang}.html"
    alts = {l: f"{DOMAIN}/blog/{slug}-{l}.html" for l in LANGS}
    cover = art.get("photo")
    og = cover if cover else "img/site/og-default.webp"

    # тело статьи
    secs = "\n".join(
        f'<h2 class="font-serif text-2xl font-bold mt-10 mb-4" style="color:#1a1a1a;">{html.escape(s["h2"])}</h2>\n{s["html"]}'
        for s in a["sections"])

    # подходящие букеты
    pmap = {p["slug"]: p for p in products}
    rel = [pmap[s] for s in art.get("related", []) if s in pmap][:3]
    rel_cards = "\n            ".join(product_card(p, lang, base, t) for p in rel)
    rel_block = (f'''
    <section class="max-w-5xl mx-auto px-6 py-12">
        <h2 class="font-serif text-2xl font-bold mb-8 text-center" style="color:#1a1a1a;">{u["art_rel_h"]}</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
            {rel_cards}
        </div>
    </section>''' if rel else "")

    # FAQ
    faq = a.get("faq", [])
    faq_html = "\n            ".join(
        f'<div class="faq-item reveal"><h3 class="font-bold text-sm mb-2 flex items-start gap-2" style="color:#1a1a1a;"><span style="color:var(--rose);">Q</span> {html.escape(q)}</h3><p class="text-stone-600 text-sm leading-relaxed">{html.escape(ans)}</p></div>'
        for q, ans in faq)
    faq_block = (f'''
    <section class="max-w-3xl mx-auto px-6 py-8">
        <h2 class="font-serif text-2xl font-bold mb-6 text-center" style="color:#1a1a1a;">{u["art_faq_h"]}</h2>
        <div class="space-y-3">
            {faq_html}
        </div>
    </section>''' if faq else "")
    faq_schema = ",".join(
        '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}'
        % (jstr(q), jstr(ans)) for q, ans in faq)

    # hero (с фото или текстовый)
    if cover:
        hero = f'''<section class="max-w-4xl mx-auto px-6 pt-8">
        <div class="rounded-3xl overflow-hidden" style="height:340px;">
            <img src="{base}{cover}" alt="{html.escape(a["title"])}" class="w-full h-full object-cover">
        </div>
    </section>'''
    else:
        hero = f'''<section class="max-w-4xl mx-auto px-6 pt-8">
        <div class="rounded-3xl flex flex-col justify-center px-8 md:px-12" style="height:240px;background:linear-gradient(135deg,#fce8ee,#fdf4f7);">
            <span class="text-xs tracking-widest uppercase mb-2 font-medium" style="color:#c0687a;">{html.escape(art_cat(art, lang))}</span>
            <span class="font-serif text-2xl md:text-3xl font-bold" style="color:#1a1a1a;">{html.escape(a["h1"])}</span>
        </div>
    </section>'''

    body = f'''    <main class="flex-grow">
    <nav class="max-w-4xl mx-auto px-6 pt-8 pb-2 text-xs text-stone-400">
        <a href="{base}blog-{lang}.html" class="hover:text-[#c0687a]">{t["nav_articles"]}</a> / <span style="color:#1a1a1a;">{html.escape(a["title"])}</span>
    </nav>
    {hero}
    <article class="max-w-3xl mx-auto px-6 py-8">
        <span class="text-xs font-medium" style="color:#c0687a;">{html.escape(art_cat(art, lang))} · {_read_minutes(art, lang)} {u["art_min"]}</span>
        <h1 class="font-serif text-3xl md:text-4xl font-bold mt-2 mb-6 leading-tight" style="color:#1a1a1a;">{html.escape(a["h1"])}</h1>
        <p class="text-stone-600 text-lg leading-relaxed mb-2">{a["intro"]}</p>
        {secs}
    </article>
    {rel_block}
    {article_cta(lang, base)}
    {faq_block}
    <section class="max-w-3xl mx-auto px-6 pb-16 text-center">
        <a href="{base}blog-{lang}.html" class="btn-rose inline-block font-medium py-2.5 px-6 rounded-xl text-sm">{u["art_back"]}</a>
    </section>
    </main>
'''
    art_schema = (
        '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article",'
        '"headline":%s,"description":%s,"image":%s,"datePublished":"%s",'
        '"author":{"@type":"Organization","name":%s},'
        '"publisher":{"@type":"Organization","name":%s},'
        '"mainEntityOfPage":%s}</script>'
        % (jstr(a["title"]), jstr(a["meta"]), jstr(f"{DOMAIN}/{og}"), art.get("date",""), jstr(BRAND[lang]), jstr(BRAND[lang]), jstr(canonical))
    )
    faqschema = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[%s]}</script>' % faq_schema) if faq else ""
    lang_urls = {l: f"{slug}-{l}.html" for l in LANGS}
    return (head(lang, a["title"], a["meta"], canonical, alts, base, og)
            + art_schema + faqschema + header(lang, base, lang_urls) + body + footer(base, lang) + SCRIPTS.replace("__BASE__", base))

def render_blog(lang):
    t = T[lang]
    base = ""
    articles = load_articles()
    canonical = f"{DOMAIN}/blog-{lang}.html"
    alts = {l: f"{DOMAIN}/blog-{l}.html" for l in LANGS}
    if lang == "ru":
        title = "Статьи о цветах и Вьетнаме — русскоязычная доставка в Нячанге"
        meta = "Полезные статьи о цветах, поводах для подарка и традициях Вьетнама. Доставка букетов по Нячангу."
    elif lang == "en":
        title = "Articles about flowers & occasions — NhaTrang Flowers"
        meta = "Helpful articles about flowers, gift occasions and Vietnamese traditions. Bouquet delivery in Nha Trang."
    else:
        title = "꽃과 기념일 블로그 — NhaTrang Flowers"
        meta = "꽃, 선물 기념일, 베트남 문화에 대한 유용한 글. 나트랑 꽃다발 배달."
    if articles:
        cards = "\n            ".join(article_card(a, lang, base) for a in articles)
        grid = f'''<section class="pb-24 px-4 max-w-5xl mx-auto">
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
            {cards}
        </div>
    </section>'''
    else:
        grid = f'''<section class="pb-24 px-4 max-w-5xl mx-auto">
        <div class="bg-white rounded-2xl border border-stone-100 p-12 text-center text-stone-400">
            {t["blog_soon"]}
        </div>
    </section>'''
    body = f'''    <main class="flex-grow">
    <section class="py-12 px-4 max-w-5xl mx-auto text-center">
        <h1 class="font-serif text-3xl md:text-4xl font-bold mb-3" style="color:#1a1a1a;">{t["blog_h1"]}</h1>
        <p class="text-stone-500 text-sm max-w-xl mx-auto">{t["blog_sub"]}</p>
    </section>
    {grid}
    </main>
'''
    lang_urls = {l: f"blog-{l}.html" for l in LANGS}
    return head(lang, title, meta, canonical, alts, base, "img/site/og-default.webp") + header(lang, base, lang_urls) + body + footer(base, lang) + SCRIPTS.replace("__BASE__", base)

def main():
    products = list(csv.DictReader(open(PRODUCTS, encoding="utf-8")))
    n = 0
    for lang in LANGS:
        for p in products:
            out = os.path.join(CATALOG_DIR, f"{p['slug']}-{lang}.html")
            open(out, "w", encoding="utf-8").write(render_product(p, lang, products))
            n += 1
        open(os.path.join(ROOT, f"catalog-{lang}.html"), "w", encoding="utf-8").write(render_catalog(lang, products))
        # ВАЖНО: blog-{lang}.html НЕ регенерим из build_site! Витрина блога ведётся вручную
        # (48 статей, из них только 3 в seo/articles/*.json). render_blog знает лишь JSON-статьи
        # и урезал бы витрину до 3 карточек (регрессия 19.07.2026). Витрину правят outputs/build_*.py.
        # open(os.path.join(ROOT, f"blog-{lang}.html"), "w", encoding="utf-8").write(render_blog(lang))
        n += 1
    # статьи
    articles = load_articles()
    na = 0
    for lang in LANGS:
        for art in articles:
            if lang not in art:
                continue
            out = os.path.join(BLOG_DIR, f"{art['slug']}-{lang}.html")
            open(out, "w", encoding="utf-8").write(render_article(art, lang, products, articles))
            na += 1
    print(f"Готово. Создано файлов: {n + na}")
    print(f"  товары: {len(products)*3}, каталог: 3, блог-витрина: 3, статьи: {na}")

if __name__ == "__main__":
    main()
