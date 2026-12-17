# -*- coding: utf-8 -*-
"""10 общих статей, переписанных под Хошимин (17.12.2026).

Из нячангской статьи остаются только общие разделы (выбор цветов, цвета, количество роз и т.п.),
всё про город — заголовок, описание, вступление, доставка, заказ, оплата, цены, вопросы — написано заново.
"""
import re, json

ORDER = [
    'kakie-cvety-podarit-na-den-rozhdeniya-v-nyachange',
    'chto-podarit-devushke-na-svidanie-nyachang',
    'kakie-cvety-podarit-na-godovschinu-svadby-v-nyachange',
    'kakie-cvety-vybrat-devushke-gid-po-buketam-v-nyachange',
    'kakie-cvety-vybrat-zhene-gid-po-buketam-v-nyachange',
    'kakie-cvety-podarit-dlya-priznaniya-v-lyubvi-v-nyachange',
    'kakie-cvety-podarit-na-yubiley-v-nyachange',
    'chto-podarit-muzhchine-v-nyachange',
    'buket-i-tort-kombo-nabory-v-nyachange',
    'gelievye-shary-v-nyachange-dostavka-i-oformlenie',
]
BLOG_SLUGS = {s: s.replace('nyachange', 'hoshimine').replace('nyachang', 'hoshimin') for s in ORDER}

# какие разделы (по номеру H2) берём из нячангской статьи
KEEP = {
    'chto-podarit-devushke-na-svidanie-nyachang': [0, 1, 2, 3, 4, 7],
    'chto-podarit-muzhchine-v-nyachange': [0, 1, 2],
    'kakie-cvety-podarit-na-den-rozhdeniya-v-nyachange': [0, 1, 2],
    'kakie-cvety-podarit-na-godovschinu-svadby-v-nyachange': [0, 1, 2, 3, 4, 5],
    'kakie-cvety-podarit-na-yubiley-v-nyachange': [0, 1, 2, 3],
    'kakie-cvety-vybrat-devushke-gid-po-buketam-v-nyachange': [0, 1, 2, 3],
    'kakie-cvety-vybrat-zhene-gid-po-buketam-v-nyachange': [0, 1, 2, 3],
    'kakie-cvety-podarit-dlya-priznaniya-v-lyubvi-v-nyachange': [0, 1, 2, 3],
    'buket-i-tort-kombo-nabory-v-nyachange': [0, 1],
    'gelievye-shary-v-nyachange-dostavka-i-oformlenie': [0, 1, 2],
}

# море / пляж в общих разделах → городские сценарии
FIX = {
    'ru': [('на закате у моря', 'на закате на rooftop с видом на город'),
           ('🏖️ <b>На пляж или к фотосессии</b> — букет к началу съёмки на закате.', '📸 <b>К фотосессии</b> — букет к началу съёмки на закате, например на набережной реки Сайгон.')],
    'en': [('at sunset by the sea', 'at sunset on a rooftop with a city view'),
           ('🏖️ <b>To the beach or a photoshoot</b> — a bouquet for the start of a sunset shoot.', '📸 <b>To a photoshoot</b> — a bouquet for the start of a sunset shoot, for example on the Saigon River promenade.')],
    'ko': [('바닷가 노을 무렵', '루프탑 노을 무렵'), ('해변 산책부터', '강변 산책부터'),
           ('🏖️ <b>해변·화보 촬영으로</b> — 노을 촬영 시작에 맞춰 꽃다발을 준비합니다.', '📸 <b>화보 촬영으로</b> — 사이공강 산책로 등 노을 촬영 시작에 맞춰 꽃다발을 준비합니다.')],
}

# ---------------------------------------------------------------- заголовки, описания, вступления
META = {
 'chto-podarit-devushke-na-svidanie-nyachang': {
  'ru': ('Что подарить девушке на свидание в Хошимине: цветы и сюрприз',
         'Какие цветы подарить девушке на свидание в Хошимине, сколько роз выбрать и как устроить сюрприз: доставка в отель, ресторан или на rooftop, 150 000 ₫ по городу.',
         'Вечерний Хошимин создан для свиданий: огни небоскрёбов, бары на крышах, прогулка вдоль реки Сайгон. Букет делает такую встречу по-настоящему особенной. Рассказываем, какие цветы выбрать, сколько роз уместно, чем дополнить подарок и как привезти его в отель, ресторан или к месту встречи.', 'букет'),
  'en': ('What to Give a Girl on a Date in Ho Chi Minh City: Flowers and Surprises',
         'Which flowers to give on a date in Ho Chi Minh City, how many roses to choose and how to set up a surprise: delivery to a hotel, restaurant or rooftop, 150,000 ₫ across the city.',
         'Evening Ho Chi Minh City is made for dates: skyscraper lights, rooftop bars, a walk along the Saigon River. A bouquet makes such a meeting truly special. Here is which flowers to choose, how many roses fit, what to add and how to have it delivered to a hotel, a restaurant or the meeting place.', 'the bouquet'),
  'ko': ('호치민 데이트 선물: 여자친구에게 줄 꽃과 서프라이즈',
         '호치민 데이트에 어떤 꽃을 선물할지, 장미 몇 송이가 좋을지, 호텔·레스토랑·루프탑으로 배달하는 서프라이즈 방법. 시내 배달 150,000동.',
         '저녁의 호치민은 데이트를 위한 도시입니다 — 빌딩 불빛, 루프탑 바, 사이공강 산책. 꽃다발 하나로 그 만남이 특별해집니다. 어떤 꽃을 고를지, 몇 송이가 좋을지, 무엇을 더할지, 그리고 호텔·레스토랑·약속 장소로 배달하는 방법을 정리했습니다.', '꽃다발을'),
 },
 'chto-podarit-muzhchine-v-nyachange': {
  'ru': ('Что подарить мужчине в Хошимине: торты, наборы и шары с доставкой',
         'Идеи подарка мужчине в Хошимине: тематические торты, подарочные наборы с вьетнамским кофе, гелиевые шары и комбо. Доставка в отель или домой — 150 000 ₫.',
         'Подобрать подарок мужчине сложнее, чем кажется: цветы уместны не всегда, а хочется, чтобы запомнилось. В Хошимине мы собираем мужские подарки под повод и характер — от эффектных тортов до наборов с вьетнамским кофе — и привозим их в отель, офис или домой.', 'подарок'),
  'en': ('Gift Ideas for a Man in Ho Chi Minh City: Cakes, Sets and Balloons',
         'Gift ideas for a man in Ho Chi Minh City: themed cakes, gift sets with Vietnamese coffee, helium balloons and combos. Delivery to a hotel or home — 150,000 ₫.',
         "Choosing a gift for a man is harder than it looks: flowers don't always fit, yet you want something memorable. In Ho Chi Minh City we put together men's gifts for the occasion and the person — from striking cakes to Vietnamese coffee sets — and deliver them to a hotel, office or home.", 'the gift'),
  'ko': ('호치민 남성 선물: 케이크, 선물 세트, 풍선 배달',
         '호치민 남성 선물 아이디어: 테마 케이크, 베트남 커피 선물 세트, 헬륨풍선과 콤보. 호텔·자택 배달 150,000동.',
         '남성 선물은 생각보다 고르기 어렵습니다 — 꽃이 늘 어울리지는 않지만 기억에 남는 선물을 하고 싶죠. 호치민에서 상황과 취향에 맞춰 화려한 케이크부터 베트남 커피 세트까지 준비해 호텔, 사무실, 자택으로 배달합니다.', '선물을'),
 },
 'kakie-cvety-podarit-na-den-rozhdeniya-v-nyachange': {
  'ru': ('Цветы на день рождения в Хошимине: какой букет выбрать',
         'Какие цветы подарить на день рождения в Хошимине: розы, лилии, сборные букеты и корзины, значение чисел. Доставка в отель или домой по городу — 150 000 ₫.',
         'День рождения в Хошимине — в отпуске, в командировке или в новом городе — хочется отметить красиво. Свежий букет здесь лучший способ поздравить, даже если вы далеко. Разбираем популярные варианты, символику количества цветов и как привезти букет имениннику ко времени.', 'букет'),
  'en': ('Birthday Flowers in Ho Chi Minh City: Which Bouquet to Choose',
         'Which flowers to give for a birthday in Ho Chi Minh City: roses, lilies, mixed bouquets and baskets, what the numbers mean. Delivery to a hotel or home — 150,000 ₫.',
         'A birthday in Ho Chi Minh City — on holiday, on a business trip or in a new city — deserves a beautiful celebration. A fresh bouquet is the best way to congratulate someone, even from far away. Here are the popular options, what the number of flowers means and how to get the bouquet there on time.', 'the bouquet'),
  'ko': ('호치민 생일 꽃: 어떤 꽃다발을 고를까',
         '호치민 생일에 선물할 꽃: 장미, 백합, 믹스 꽃다발과 꽃바구니, 송이 수의 의미. 호텔·자택 배달 150,000동.',
         '여행 중이든 출장 중이든 호치민에서 맞는 생일은 아름답게 축하하고 싶습니다. 멀리 있어도 싱싱한 꽃다발이 가장 좋은 축하 방법이죠. 인기 있는 꽃, 송이 수의 의미, 그리고 제시간에 꽃다발을 전하는 방법을 정리했습니다.', '꽃다발을'),
 },
 'kakie-cvety-podarit-na-godovschinu-svadby-v-nyachange': {
  'ru': ('Цветы на годовщину свадьбы в Хошимине: символика и цены',
         'Какие цветы подарить на годовщину свадьбы в Хошимине: розы по символике года, сюрприз к завтраку или ужину, цены букетов. Доставка по городу — 150 000 ₫.',
         'Годовщина свадьбы — повод, когда цветы говорят за вас: годы вместе по-прежнему важны. Многие отмечают её в поездке — ужин в ресторане с видом на город, номер в отеле, сюрприз к завтраку. В этом гиде — какие цветы дарят на годовщину, как связать букет с символикой года и сколько это стоит в Хошимине.', 'букет'),
  'en': ('Wedding Anniversary Flowers in Ho Chi Minh City: Meaning and Prices',
         'Which flowers to give for a wedding anniversary in Ho Chi Minh City: roses by the symbolism of the year, a surprise for breakfast or dinner, bouquet prices. Delivery across the city — 150,000 ₫.',
         'A wedding anniversary is an occasion where flowers speak for you: the years together still matter. Many couples celebrate it while travelling — dinner with a city view, a hotel room, a surprise at breakfast. This guide covers which flowers are given for an anniversary, how to tie the bouquet to the symbolism of the year and what it costs in Ho Chi Minh City.', 'the bouquet'),
  'ko': ('호치민 결혼기념일 꽃: 의미와 가격',
         '호치민 결혼기념일 꽃 선물: 연차별 의미의 장미, 아침·저녁 서프라이즈, 꽃다발 가격. 시내 배달 150,000동.',
         '결혼기념일은 꽃이 마음을 대신 전하는 날입니다. 여행 중에 기념일을 맞는 분들도 많죠 — 도시 야경이 보이는 저녁, 호텔 객실, 아침 서프라이즈. 기념일에 어떤 꽃을 선물하는지, 연차의 의미와 어떻게 연결하는지, 호치민에서의 가격을 정리했습니다.', '꽃다발을'),
 },
 'kakie-cvety-podarit-na-yubiley-v-nyachange': {
  'ru': ('Цветы на юбилей в Хошимине: большие букеты и корзины',
         'Какие цветы подарить на юбилей в Хошимине: крупные букеты и корзины роз, сколько роз выбрать, цвет под возраст. Доставка в ресторан, отель или домой — 150 000 ₫.',
         'Юбилей — круглая дата, и цветы к нему хочется солидные: крупные, щедрые, запоминающиеся. В Хошимине такой букет или корзину можно собрать под повод и привезти прямо к торжеству — в ресторан, отель или домой. Разбираем, что выбрать, чтобы получилось красиво и со смыслом.', 'цветы'),
  'en': ('Jubilee Flowers in Ho Chi Minh City: Big Bouquets and Baskets',
         'Which flowers to give for a jubilee in Ho Chi Minh City: large bouquets and rose baskets, how many roses, colours by age. Delivery to a restaurant, hotel or home — 150,000 ₫.',
         'A jubilee calls for impressive flowers: large, generous and memorable. In Ho Chi Minh City we put together such a bouquet or basket for the occasion and deliver it right to the celebration — a restaurant, hotel or home. Here is what to choose for a beautiful and meaningful gift.', 'the flowers'),
  'ko': ('호치민 기념 생일 꽃: 대형 꽃다발과 꽃바구니',
         '호치민 기념 생일(주빌리)에 어울리는 꽃: 대형 꽃다발과 장미 꽃바구니, 송이 수, 나이에 맞는 색. 레스토랑·호텔·자택 배달 150,000동.',
         '기념 생일은 특별한 날인 만큼 꽃도 크고 풍성하며 기억에 남아야 합니다. 호치민에서는 이런 꽃다발이나 꽃바구니를 상황에 맞춰 준비해 레스토랑, 호텔, 자택 등 축하 장소로 바로 배달합니다. 아름답고 의미 있는 선물을 고르는 방법을 정리했습니다.', '꽃을'),
 },
 'kakie-cvety-vybrat-devushke-gid-po-buketam-v-nyachange': {
  'ru': ('Какие цветы подарить девушке в Хошимине: гид по букетам',
         'Какие цветы выбрать девушке в Хошимине: розы, нежные сборные букеты, сколько роз подарить и как устроить сюрприз с доставкой в отель или ресторан — 150 000 ₫.',
         'Букет для девушки почти всегда попадает в цель, если угадать её настроение и вкус. В большом и шумном Хошимине цветы — ещё и способ сделать обычный день особенным: их можно привезти в отель, к ужину или прямо на свидание. Разбираем, какие цветы выбрать и как не ошибиться.', 'букет'),
  'en': ('Which Flowers to Give a Girlfriend in Ho Chi Minh City: Bouquet Guide',
         'Which flowers to choose for a girlfriend in Ho Chi Minh City: roses, soft mixed bouquets, how many roses to give and how to set up a surprise with delivery to a hotel or restaurant — 150,000 ₫.',
         'A bouquet for a girlfriend almost always works if you match her mood and taste. In big and busy Ho Chi Minh City flowers are also a way to make an ordinary day special: we can bring them to a hotel, a dinner or straight to your date. Here is which flowers to choose and how to get it right.', 'the bouquet'),
  'ko': ('호치민에서 여자친구에게 줄 꽃: 꽃다발 가이드',
         '호치민에서 여자친구에게 어울리는 꽃: 장미, 부드러운 믹스 꽃다발, 장미 송이 수, 호텔·레스토랑 배달 서프라이즈. 배달 150,000동.',
         '여자친구의 취향과 기분에 맞추면 꽃다발은 거의 언제나 성공입니다. 크고 바쁜 도시 호치민에서 꽃은 평범한 하루를 특별하게 만드는 방법이기도 합니다 — 호텔, 저녁 식사, 데이트 장소로 바로 배달해 드립니다. 어떤 꽃을 고를지, 실수하지 않는 방법을 정리했습니다.', '꽃다발을'),
 },
 'kakie-cvety-vybrat-zhene-gid-po-buketam-v-nyachange': {
  'ru': ('Цветы для жены в Хошимине: как выбрать и удивить',
         'Какие цветы подарить жене в Хошимине: розы, сборные букеты, сколько роз выбрать и как устроить сюрприз с доставкой в отель или домой — 150 000 ₫.',
         'Букет жене — это про внимание и заботу, особенно в поездке или в будни большого города. В Хошимине мы поможем собрать букет под её вкус и привезти его в отель или домой к нужному моменту. Разбираем, что выбрать и как красиво вручить.', 'букет'),
  'en': ('Flowers for Your Wife in Ho Chi Minh City: How to Choose and Surprise',
         'Which flowers to give your wife in Ho Chi Minh City: roses, mixed bouquets, how many roses and how to set up a surprise with delivery to a hotel or home — 150,000 ₫.',
         'A bouquet for your wife is about attention and care, especially on a trip or on a busy city weekday. In Ho Chi Minh City we will help put together a bouquet to her taste and deliver it to the hotel or home at the right moment. Here is what to choose and how to present it beautifully.', 'the bouquet'),
  'ko': ('호치민에서 아내에게 줄 꽃: 고르는 법과 서프라이즈',
         '호치민에서 아내에게 선물할 꽃: 장미, 믹스 꽃다발, 장미 송이 수, 호텔·자택 배달 서프라이즈. 배달 150,000동.',
         '아내에게 주는 꽃다발은 관심과 배려의 표현입니다 — 여행 중이든 바쁜 도시의 평일이든. 호치민에서 아내 취향에 맞는 꽃다발을 준비해 원하는 순간에 호텔이나 자택으로 배달해 드립니다. 무엇을 고르고 어떻게 전할지 정리했습니다.', '꽃다발을'),
 },
 'kakie-cvety-podarit-dlya-priznaniya-v-lyubvi-v-nyachange': {
  'ru': ('Цветы для признания в любви в Хошимине',
         'Какие цветы подарить для признания в любви в Хошимине: красные розы, нежные оттенки, сколько роз выбрать и как устроить сюрприз с доставкой — 150 000 ₫ по городу.',
         'Признание в любви запоминается на всю жизнь — особенно если к словам добавить цветы. В Хошимине это легко устроить даже спонтанно: букет соберём под ваш повод и привезём в отель, ресторан или к месту встречи в нужный момент. Разбираем, какие цветы говорят о любви лучше всего и как сделать сюрприз без осечек.', 'букет'),
  'en': ('Flowers for a Love Confession in Ho Chi Minh City',
         'Which flowers to give for a love confession in Ho Chi Minh City: red roses, soft shades, how many roses to choose and how to set up a surprise with delivery — 150,000 ₫ across the city.',
         'A declaration of love is remembered for a lifetime — especially when flowers come with the words. In Ho Chi Minh City it is easy to arrange even on the spur of the moment: we put the bouquet together for your occasion and bring it to a hotel, a restaurant or the meeting place at the right moment. Here is which flowers speak of love best and how to make the surprise work.', 'the bouquet'),
  'ko': ('호치민 사랑 고백 꽃',
         '호치민 사랑 고백에 어울리는 꽃: 빨간 장미, 부드러운 색, 장미 송이 수, 배달로 준비하는 서프라이즈. 시내 배달 150,000동.',
         '사랑 고백은 평생 기억에 남습니다 — 말과 함께 꽃이 있다면 더욱 그렇죠. 호치민에서는 즉흥적으로도 쉽게 준비할 수 있습니다. 상황에 맞게 꽃다발을 준비해 원하는 순간에 호텔, 레스토랑, 약속 장소로 배달해 드립니다. 사랑을 가장 잘 전하는 꽃과 실수 없는 서프라이즈 방법을 정리했습니다.', '꽃다발을'),
 },
 'buket-i-tort-kombo-nabory-v-nyachange': {
  'ru': ('Букет и торт вместе: комбо-наборы в Хошимине',
         'Комбо-наборы в Хошимине: букет и торт, розы с шарами и тортом, корзина с шарами — готовый праздничный подарок в одном заказе. Доставка по городу — 150 000 ₫.',
         'Иногда одного букета мало, а собирать подарок по частям в большом городе — долго. Для этого есть комбо-наборы: букет и торт, розы с шарами и тортом, корзина с воздушными шарами — всё одним заказом и одной доставкой по Хошимину. Показываем варианты, цены и как оформить.', 'комбо-набор'),
  'en': ('Bouquet and Cake Together: Combo Sets in Ho Chi Minh City',
         'Combo sets in Ho Chi Minh City: bouquet and cake, roses with balloons and cake, a basket with balloons — a ready celebration gift in one order. Delivery across the city — 150,000 ₫.',
         'Sometimes one bouquet is not enough, and putting a gift together piece by piece in a big city takes time. That is what combo sets are for: a bouquet and a cake, roses with balloons and a cake, a basket with balloons — all in one order and one delivery across Ho Chi Minh City. Here are the options, prices and how to order.', 'the combo set'),
  'ko': ('꽃다발과 케이크 함께: 호치민 콤보 세트',
         '호치민 콤보 세트: 꽃다발과 케이크, 장미와 풍선·케이크, 풍선을 곁들인 꽃바구니 — 한 번의 주문으로 완성하는 파티 선물. 시내 배달 150,000동.',
         '꽃다발 하나로는 부족할 때가 있고, 큰 도시에서 선물을 하나씩 모으기는 번거롭습니다. 그래서 콤보 세트가 있습니다 — 꽃다발과 케이크, 장미와 풍선·케이크, 풍선을 곁들인 꽃바구니를 한 번의 주문과 한 번의 배달로. 구성, 가격, 주문 방법을 정리했습니다.', '콤보 세트를'),
 },
 'gelievye-shary-v-nyachange-dostavka-i-oformlenie': {
  'ru': ('Гелиевые шары в Хошимине: наборы, оформление и доставка',
         'Гелиевые шары в Хошимине с доставкой в отель, апартаменты или домой: наборы S, M, L, шары-цифры, фотозоны и готовые праздники под ключ. Доставка — 150 000 ₫.',
         'Гелиевые шары за пару минут превращают номер отеля, апартаменты или квартиру в готовый праздник. В Хошимине это один из самых простых способов устроить сюрприз на день рождения, годовщину или встречу. Разбираем, какие наборы бывают, чем они отличаются и как заказать доставку.', 'шары'),
  'en': ('Helium Balloons in Ho Chi Minh City: Sets, Decor and Delivery',
         'Helium balloons in Ho Chi Minh City delivered to a hotel, apartment or home: S, M and L sets, number balloons, photo zones and ready party kits. Delivery — 150,000 ₫.',
         'Helium balloons turn a hotel room, an apartment or a flat into a ready celebration in a couple of minutes. In Ho Chi Minh City it is one of the easiest ways to arrange a surprise for a birthday, an anniversary or a reunion. Here are the sets available, how they differ and how to order delivery.', 'the balloons'),
  'ko': ('호치민 헬륨풍선: 세트, 장식, 배달',
         '호치민 헬륨풍선을 호텔·아파트·자택으로 배달: S·M·L 세트, 숫자 풍선, 포토존, 파티 세트. 배달 150,000동.',
         '헬륨풍선은 호텔 객실, 아파트, 집을 몇 분 만에 파티 공간으로 바꿔 줍니다. 호치민에서 생일, 기념일, 만남을 위한 서프라이즈를 준비하는 가장 쉬운 방법 중 하나죠. 어떤 세트가 있는지, 차이는 무엇인지, 배달 주문 방법을 정리했습니다.', '풍선을'),
 },
}

# ---------------------------------------------------------------- общие разделы
DELIV = {
 'ru': ('Доставка по Хошимину',
        ['Привезём {obj} в отель, апартаменты, на виллу, в ресторан или домой — в любой район Хошимина: от центрального Quận 1 до Thảo Điền и Phú Mỹ Hưng. Доставка стоит 150 000 ₫ на любой заказ. Работаем ежедневно с 07:00 до 21:00, заказ на сегодня принимаем до 17:00.',
         'Перед доставкой пришлём фото заказа, а после вручения — фотоотчёт. В отеле по умолчанию передаём заказ на ресепшен; если лифт работает без карты-ключа, поднимем прямо в номер.']),
 'en': ('Delivery in Ho Chi Minh City',
        ['We deliver {obj} to hotels, apartments, villas, restaurants or homes in any district of Ho Chi Minh City — from central District 1 to Thảo Điền and Phú Mỹ Hưng. Delivery costs 150,000 ₫ for any order. We work daily from 07:00 to 21:00; same-day orders are accepted until 17:00.',
         'We send a photo of the order before delivery and a photo report after handover. At hotels we leave the order at the front desk by default; if the lift works without a keycard, we bring it up to the room.']),
 'ko': ('호치민 배달',
        ['{obj} 호치민 어디든 배달합니다 — 1군 중심가부터 타오디엔, 푸미흥까지 호텔, 아파트, 빌라, 레스토랑, 자택으로. 배달비는 모든 주문 150,000동입니다. 매일 07:00~21:00 운영하며, 당일 주문은 17:00까지 받습니다.',
         '배달 전 주문 사진을, 전달 후에는 사진 보고를 보내 드립니다. 호텔은 기본적으로 프런트에 전달하며, 엘리베이터가 카드 키 없이 작동하면 객실까지 올려 드립니다.']),
}
ORDERP = {
 'ru': ('Как заказать и оплатить',
        ['Онлайн-оформление в Хошимине временно недоступно, поэтому заказ принимает оператор. Добавьте товары в корзину на сайте и нажмите «Отправить заказ в WhatsApp» или «в Telegram» — состав и сумма подставятся в сообщение сами. Можно и просто написать нам: подскажем, пришлём фото вариантов и согласуем время.',
         'Оплата: донги, рубли, доллары, USDT, карта банка Казахстана или Кыргызстана (от 1 000 000 ₫, через оператора) или наличные при получении. К каждому букету — в подарок тара, гранулы и открытка с вашим текстом, а при заказе от 3 000 000 ₫ — мягкая игрушка.']),
 'en': ('How to order and pay',
        ['Online checkout in Ho Chi Minh City is temporarily unavailable, so orders are taken by our operator. Add items to the cart and tap “Send order via WhatsApp” or “via Telegram” — the items and total are filled into the message for you. Or just message us: we will help you choose, send photos of options and agree on the time.',
         'Payment: dong, rubles, US dollars, USDT, a bank card from Kazakhstan or Kyrgyzstan (from 1,000,000 ₫, via the operator) or cash on delivery. Every bouquet comes with a free vase, water granules and a card with your text, and orders from 3,000,000 ₫ get a soft toy as a gift.']),
 'ko': ('주문과 결제 방법',
        ['호치민 온라인 결제는 일시적으로 이용할 수 없어 카카오톡 상담원이 주문을 받습니다. 장바구니에 상품을 담고 주문 보내기 버튼을 누르거나, 카카오톡으로 원하시는 상품을 보내 주세요. 사진으로 확인하고 배달 시간을 맞춰 드립니다.',
         '결제는 수령 시 현금(동 또는 달러) 또는 USDT로 가능합니다. 모든 꽃다발에 꽃병, 수분 젤, 원하시는 문구의 카드를 무료로 드리며, 3,000,000동 이상 주문 시 봉제 인형을 선물로 드립니다.']),
}
PLACE = {  # для статьи о свидании
 'ru': ('Где вручить букет в Хошимине',
        ['Хошимин сам подсказывает декорации для свидания: ужин на rooftop с видом на огни центра, вечерняя прогулка по пешеходной улице Nguyễn Huệ или вдоль реки Сайгон, уютное кафе в Thảo Điền. Красивый букет в руках — это ещё и отличные кадры на память.',
         'Хотите сюрприз — договоритесь с нами о времени и месте, и мы привезём цветы прямо к моменту встречи или оставим их в номере к вашему возвращению.']),
 'en': ('Where to give the bouquet in Ho Chi Minh City',
        ['Ho Chi Minh City offers plenty of settings for a date: dinner on a rooftop overlooking the lights of the centre, an evening walk along Nguyễn Huệ walking street or the Saigon River, a cosy café in Thảo Điền. A beautiful bouquet in her hands also makes for great photos.',
         'Planning a surprise? Agree the time and place with us and we will bring the flowers right at the moment you meet, or leave them in the room for your return.']),
 'ko': ('호치민에서 꽃다발을 건넬 장소',
        ['호치민에는 데이트 장소가 많습니다 — 도심 불빛이 보이는 루프탑 디너, 응우옌후에 보행자 거리나 사이공강 저녁 산책, 타오디엔의 아늑한 카페. 꽃다발을 든 모습은 멋진 사진도 남겨 줍니다.',
         '서프라이즈를 원하시면 시간과 장소를 알려 주세요. 만나는 순간에 맞춰 꽃을 전하거나, 돌아올 때 객실에서 기다리도록 준비해 드립니다.']),
}
PRICES_ANNIV = {
 'ru': ('Сколько стоит букет на годовщину в Хошимине',
        ['Цены в Хошимине (доставка по городу — 150 000 ₫ отдельно):'],
        ['💐 51 роза — от 1 000 000 донгов (≈ $40 · 3 600 ₽): аккуратный букет на годовщину.',
         '🌹 101 роза — от 1 500 000 донгов (≈ $60 · 5 400 ₽): щедрый подарок на круглую дату.',
         '👑 101 роза в корзине — от 2 500 000 донгов (≈ $100 · 9 000 ₽): для серебряной и золотой свадьбы.',
         '🤍 Букет лилий — от 600 000 донгов (≈ $24 · 2 200 ₽): благородная альтернатива розам.']),
 'en': ('How much an anniversary bouquet costs in Ho Chi Minh City',
        ['Prices in Ho Chi Minh City (delivery across the city — 150,000 ₫ extra):'],
        ['💐 51 roses — from 1,000,000 ₫ (≈ $40): a neat anniversary bouquet.',
         '🌹 101 roses — from 1,500,000 ₫ (≈ $60): a generous gift for a round date.',
         '👑 101 roses in a basket — from 2,500,000 ₫ (≈ $100): for a silver or golden wedding.',
         '🤍 A lily bouquet — from 600,000 ₫ (≈ $24): an elegant alternative to roses.']),
 'ko': ('호치민 기념일 꽃다발 가격',
        ['호치민 가격 (시내 배달비 150,000동 별도):'],
        ['💐 장미 51송이 — 1,000,000동부터 (≈ $40 · 55 000 원): 단정한 기념일 꽃다발.',
         '🌹 장미 101송이 — 1,500,000동부터 (≈ $60 · 83 000 원): 의미 있는 기념일을 위한 풍성한 선물.',
         '👑 꽃바구니 장미 101송이 — 2,500,000동부터 (≈ $100 · 138 000 원): 은혼식·금혼식에.',
         '🤍 백합 꽃다발 — 600,000동부터 (≈ $24 · 33 000 원): 장미를 대신할 우아한 선택.']),
}
PRICES_COMBO = {
 'ru': ('Сколько стоит комбо-набор в Хошимине',
        ['Шары с пирожным — от 1 100 000 ₫, букет из 51 розы с тортом — от 1 500 000 ₫. Итоговая цена зависит от состава: числа роз, размера торта и набора шаров — большие наборы с корзиной, шарами и тортом дороже. Доставка по Хошимину — 150 000 ₫ на весь набор.',
         'Точную цену под ваш повод и бюджет соберём в переписке — пришлём фото вариантов до заказа. Торт в наборе привозим в коробке, с приборами и свечами.'], []),
 'en': ('How much a combo set costs in Ho Chi Minh City',
        ['Balloons with a pastry — from 1,100,000 ₫, a bouquet of 51 roses with a cake — from 1,500,000 ₫. The final price depends on the contents: the number of roses, the size of the cake and the balloon set — large sets with a basket, balloons and a cake cost more. Delivery across Ho Chi Minh City is 150,000 ₫ for the whole set.',
         'We will work out the exact price for your occasion and budget in the chat and send photos of options before you order. The cake comes boxed, with cutlery and candles.'], []),
 'ko': ('호치민 콤보 세트 가격',
        ['풍선과 미니 케이크는 1,100,000동부터, 장미 51송이 꽃다발과 케이크는 1,500,000동부터입니다. 최종 가격은 장미 송이 수, 케이크 크기, 풍선 세트에 따라 달라지며, 꽃바구니·풍선·케이크가 모두 들어간 큰 세트는 더 높습니다. 호치민 배달비는 세트 전체에 150,000동입니다.',
         '상황과 예산에 맞는 정확한 가격은 채팅으로 안내해 드리며, 주문 전에 사진으로 보여 드립니다. 세트의 케이크는 상자에 담아 식기와 초를 함께 드립니다.'], []),
}
FAQ = {
 'ru': [('Доставляете ли вы в отели Хошимина?', 'Да, доставляем в отели, апартаменты и на виллы в любом районе Хошимина. По умолчанию передаём заказ на ресепшен; если лифт работает без карты-ключа, поднимем прямо в номер.'),
        ('Сколько стоит доставка и когда можно заказать?', 'Доставка по Хошимину — 150 000 ₫ на любой заказ. Работаем ежедневно с 07:00 до 21:00, заказ на сегодня принимаем до 17:00.'),
        ('Как оформить заказ и оплатить?', 'Онлайн-оформление в Хошимине временно недоступно — напишите оператору в WhatsApp или Telegram или отправьте заказ из корзины. Оплата: донги, рубли, доллары, USDT, карта банка Казахстана или Кыргызстана (от 1 000 000 ₫, через оператора) или наличные при получении.')],
 'en': [('Do you deliver to hotels in Ho Chi Minh City?', 'Yes, we deliver to hotels, apartments and villas in any district of Ho Chi Minh City. By default we leave the order at the front desk; if the lift works without a keycard, we bring it up to the room.'),
        ('How much is delivery and when can I order?', 'Delivery across Ho Chi Minh City is 150,000 ₫ for any order. We work daily from 07:00 to 21:00; same-day orders are accepted until 17:00.'),
        ('How do I place an order and pay?', 'Online checkout in Ho Chi Minh City is temporarily unavailable — message our operator on WhatsApp or Telegram or send the order from the cart. Payment: dong, rubles, US dollars, USDT, a Kazakhstan or Kyrgyzstan bank card (from 1,000,000 ₫, via the operator) or cash on delivery.')],
 'ko': [('호치민 호텔로 배달되나요?', '네, 호치민 모든 지역의 호텔, 아파트, 빌라로 배달합니다. 기본적으로 프런트에 전달하며, 엘리베이터가 카드 키 없이 작동하면 객실까지 올려 드립니다.'),
        ('배달비는 얼마이고 언제 주문할 수 있나요?', '호치민 배달비는 모든 주문 150,000동입니다. 매일 07:00~21:00 운영하며, 당일 주문은 17:00까지 받습니다.'),
        ('주문과 결제는 어떻게 하나요?', '호치민 온라인 결제는 일시적으로 이용할 수 없습니다 — 카카오톡으로 상담원에게 문의하거나 장바구니에서 주문을 보내 주세요. 결제는 수령 시 현금(동 또는 달러) 또는 USDT로 가능합니다.')],
}
CTA = {
 'ru': 'Доставка по Хошимину — 150 000 ₫. Напишите оператору в WhatsApp или Telegram — поможем выбрать и привезём ко времени.',
 'en': 'Delivery in Ho Chi Minh City — 150,000 ₫. Message our operator on WhatsApp or Telegram — we will help you choose and deliver on time.',
 'ko': '호치민 배달 150,000동. 카카오톡으로 문의하시면 선택을 도와드리고 시간에 맞춰 배달합니다.',
}

H2_CLS = 'class="font-serif text-2xl font-bold mt-10 mb-4" style="color:#1a1a1a;"'
P_CLS = 'class="text-stone-600 leading-relaxed mb-4"'


def section(h, ps, lis=None):
    out = '<h2 %s>%s</h2>\n' % (H2_CLS, h)
    for p in ps:
        out += '<p %s>%s</p>' % (P_CLS, p)
    if lis:
        out += '<ul class="space-y-2 mb-4 text-stone-600">' + ''.join('<li>%s</li>' % x for x in lis) + '</ul>'
    return out + '\n'


def esc_attr(t):
    return t.replace('&', '&amp;').replace('"', '&quot;')


def rewrite_article(s, slug, lang):
    title, desc, lead, obj = META[slug][lang]
    # head
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, s, count=1, flags=re.S)
    for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        s = re.sub(r'(<meta %s content=")[^"]*(")' % re.escape(attr), lambda m: m.group(1) + esc_attr(desc) + m.group(2), s)
    for attr in ('property="og:title"', 'name="twitter:title"'):
        s = re.sub(r'(<meta %s content=")[^"]*(")' % re.escape(attr), lambda m: m.group(1) + esc_attr(title) + m.group(2), s)
    # хлебные крошки и обложка
    s = re.sub(r'(<nav class="max-w-4xl[^>]*>.*?/ <span[^>]*>)[^<]*(</span>)', lambda m: m.group(1) + title + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(<img src="[^"]*img/blog/[^"]+" alt=")[^"]*(")', lambda m: m.group(1) + esc_attr(title) + m.group(2), s, count=1)
    # тело статьи
    m = re.search(r'(<article[^>]*>)(.*?)(</article>)', s, flags=re.S)
    body = m.group(2)
    head_end = body.find('<h2')
    head = body[:head_end]
    head = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda x: x.group(1) + title + x.group(2), head, count=1, flags=re.S)
    head = re.sub(r'(<p class="text-stone-600 text-lg[^"]*"[^>]*>).*?(</p>)', lambda x: x.group(1) + lead + x.group(2), head, count=1, flags=re.S)
    parts = [x for x in re.split(r'(?=<h2)', body[head_end:]) if x.strip()]
    kept = [parts[i] for i in KEEP[slug] if i < len(parts)]
    new = ''
    if slug == 'chto-podarit-devushke-na-svidanie-nyachang':
        # «Где вручить» — перед разделом про открытку
        new_kept = kept[:-1]
        new += ''.join(new_kept)
        h, ps = PLACE[lang]
        new += section(h, ps)
        new += kept[-1]
    else:
        new += ''.join(kept)
    if slug == 'kakie-cvety-podarit-na-godovschinu-svadby-v-nyachange':
        h, ps, lis = PRICES_ANNIV[lang]
        new += section(h, ps, lis)
    if slug == 'buket-i-tort-kombo-nabory-v-nyachange':
        h, ps, lis = PRICES_COMBO[lang]
        new += section(h, ps, lis)
    h, ps = DELIV[lang]
    new += section(h, [p.format(obj=obj) for p in ps])
    h, ps = ORDERP[lang]
    new += section(h, ps)
    for a, b in FIX[lang]:
        new = new.replace(a, b)
    s = s[:m.start()] + m.group(1) + head + new + '    ' + m.group(3) + s[m.end():]
    # CTA
    s = re.sub(r'(<p class="text-stone-600 text-sm mb-6 max-w-xl mx-auto">).*?(</p>)', lambda x: x.group(1) + CTA[lang] + x.group(2), s, count=1, flags=re.S)
    faq_ld = [None]
    # FAQ: первый вопрос (общий) оставляем, остальные — хошиминские
    items = list(re.finditer(r'<div class="faq-item reveal">.*?</div>', s, flags=re.S))
    if items:
        first = items[0].group(0)
        tmpl = first
        new_items = [first]
        for q, a in FAQ[lang]:
            it = re.sub(r'(</span>)[^<]*(</h3>)', lambda x: x.group(1) + ' ' + q + x.group(2), tmpl, count=1)
            it = re.sub(r'(<p[^>]*>).*?(</p>)', lambda x: x.group(1) + a + x.group(2), it, count=1, flags=re.S)
            new_items.append(it)
        s = s[:items[0].start()] + '\n            '.join(new_items) + s[items[-1].end():]
        qa = []
        for it in new_items:
            q = re.sub(r'<[^>]+>', '', re.search(r'<h3[^>]*>(.*?)</h3>', it, flags=re.S).group(1)).strip()
            q = re.sub(r'^Q\s*', '', q)
            a = re.sub(r'<[^>]+>', '', re.search(r'<p[^>]*>(.*?)</p>', it, flags=re.S).group(1)).strip()
            qa.append({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}})
        faq_ld[0] = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': qa}
    # JSON-LD Article
    def art_ld(m):
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        if d.get('@type') in ('Article', 'BlogPosting'):
            d['headline'] = title
            d['description'] = desc
            d['datePublished'] = '2026-12-17'
            d['dateModified'] = '2026-12-17'
        elif d.get('@type') == 'FAQPage' and faq_ld[0]:
            d = faq_ld[0]
        return m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3)
    s = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', art_ld, s, flags=re.S)
    return s


# ---------------------------------------------------------------- список статей (blog-ru/en/ko)
CARD_DESC = {  # короткие описания для карточек
 'ru': {k: v['ru'][1] for k, v in META.items()},
 'en': {k: v['en'][1] for k, v in META.items()},
 'ko': {k: v['ko'][1] for k, v in META.items()},
}
INTRO = {
 'ru': 'Полезные статьи о цветах, подарках и доставке в Хошимине.',
 'en': 'Helpful articles about flowers, gifts and delivery in Ho Chi Minh City.',
 'ko': '호치민 꽃·선물 배달에 관한 유용한 글.',
}


def blog_index(s, lang):
    # авторский блок (Нячанг) убираем, заголовок «Статьи» становится H1
    s = re.sub(r'<!--XO-AUTHOR-BLOCK-->\s*<section.*?</section>', '', s, count=1, flags=re.S)
    s = re.sub(r'(<!--XO-DIVIDER-->.*?)<h2([^>]*)>(.*?)</h2>', lambda m: m.group(1) + '<h1' + m.group(2) + '>' + m.group(3) + '</h1>', s, count=1, flags=re.S)
    s = re.sub(r'(<!--XO-DIVIDER-->.*?<p class="text-stone-500 text-sm"[^>]*>)[^<]*(</p>)', lambda m: m.group(1) + INTRO[lang] + m.group(2), s, count=1, flags=re.S)
    sfx = {'ru': 'ru', 'en': 'en', 'ko': 'ko'}[lang]

    def card(m):
        slug = m.group(1)
        if slug not in BLOG_SLUGS:
            return ''
        c = m.group(0)
        t = META[slug][lang][0]
        c = re.sub(r'(<h3[^>]*>).*?(</h3>)', lambda x: x.group(1) + t + x.group(2), c, count=1, flags=re.S)
        c = re.sub(r'(<p class="text-stone-500 text-xs[^"]*"[^>]*>).*?(</p>)', lambda x: x.group(1) + CARD_DESC[lang][slug] + x.group(2), c, count=1, flags=re.S)
        c = re.sub(r'(alt=")[^"]*(")', lambda x: x.group(1) + esc_attr(t) + x.group(2), c, count=1)
        return c
    s = re.sub(r'<a href="blog/([a-z0-9-]+?)-(?:ru|en|ko)\.html" class="[^"]*product-card[^"]*"[^>]*>.*?</a>', card, s, flags=re.S)
    # JSON-LD со списком статей — убираем ссылки на статьи, которых нет в Хошимине
    def ld(m):
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        txt = json.dumps(d, ensure_ascii=False)
        if 'blog/' not in txt:
            return m.group(0)

        def clean(o):
            if isinstance(o, list):
                out = []
                for x in o:
                    sx = json.dumps(x, ensure_ascii=False)
                    mm = re.search(r'blog/([a-z0-9-]+?)-(?:ru|en|ko)\.html', sx)
                    if mm and mm.group(1) not in BLOG_SLUGS:
                        continue
                    out.append(clean(x))
                for i, x in enumerate(out):
                    if isinstance(x, dict) and 'position' in x:
                        x['position'] = i + 1
                return out
            if isinstance(o, dict):
                return {k: clean(v) for k, v in o.items()}
            return o
        d = clean(d)
        return m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3)
    s = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, s, flags=re.S)
    return s
