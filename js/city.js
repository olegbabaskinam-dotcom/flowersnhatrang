/* city.js — выбор города Нячанг / Хошимин (17.12.2026). Обычный файл, правится вручную.
   1) полоска «📍 Нячанг | Хошимин» в шапке на всех страницах — ведёт на ту же страницу в другом городе;
   2) первый визит: в Нячанге или Хошимине — сразу нужный город (геолокация по IP через buhproxy),
      в любом другом месте — окно «Выберите город»; выбор запоминается (localStorage flw_city);
   3) поисковых роботов не перенаправляем и окно им не показываем. */
(function () {
  if (window.__flwCity) return; window.__flwCity = 1;
  var HC = /^\/hcmc(\/|$)/.test(location.pathname);
  var KEY = 'flw_city';
  var GEO = 'https://buhproxy.olegbabaskin-am.workers.dev/';
  var BLOG = {"kakie-cvety-podarit-na-den-rozhdeniya-v-nyachange": "kakie-cvety-podarit-na-den-rozhdeniya-v-hoshimine", "chto-podarit-devushke-na-svidanie-nyachang": "chto-podarit-devushke-na-svidanie-hoshimin", "kakie-cvety-podarit-na-godovschinu-svadby-v-nyachange": "kakie-cvety-podarit-na-godovschinu-svadby-v-hoshimine", "kakie-cvety-vybrat-devushke-gid-po-buketam-v-nyachange": "kakie-cvety-vybrat-devushke-gid-po-buketam-v-hoshimine", "kakie-cvety-vybrat-zhene-gid-po-buketam-v-nyachange": "kakie-cvety-vybrat-zhene-gid-po-buketam-v-hoshimine", "kakie-cvety-podarit-dlya-priznaniya-v-lyubvi-v-nyachange": "kakie-cvety-podarit-dlya-priznaniya-v-lyubvi-v-hoshimine", "kakie-cvety-podarit-na-yubiley-v-nyachange": "kakie-cvety-podarit-na-yubiley-v-hoshimine", "chto-podarit-muzhchine-v-nyachange": "chto-podarit-muzhchine-v-hoshimine", "buket-i-tort-kombo-nabory-v-nyachange": "buket-i-tort-kombo-nabory-v-hoshimine", "gelievye-shary-v-nyachange-dostavka-i-oformlenie": "gelievye-shary-v-hoshimine-dostavka-i-oformlenie"};
  var REV = {}; for (var k in BLOG) REV[BLOG[k]] = k;
  var HOME = { ru: 'index.html', en: 'index-en.html', ko: 'index-kr.html' };
  var BLOGI = { ru: 'blog-ru.html', en: 'blog-en.html', ko: 'blog-ko.html' };
  var T = {
    ru: { nt: 'Нячанг', hc: 'Хошимин', choose: 'Выберите город', sub: 'Цены и условия доставки в каждом городе свои', open: 'Открыть' },
    en: { nt: 'Nha Trang', hc: 'Ho Chi Minh City', choose: 'Choose your city', sub: 'Prices and delivery terms differ by city', open: 'Open' },
    ko: { nt: '나트랑', hc: '호치민', choose: '도시를 선택해 주세요', sub: '도시마다 가격과 배달 조건이 다릅니다', open: '열기' }
  };
  function lang() {
    var l = (window.FLW_LANG || document.documentElement.getAttribute('lang') || '').toLowerCase();
    if (l.indexOf('en') === 0) return 'en';
    if (l.indexOf('ko') === 0 || l.indexOf('kr') === 0) return 'ko';
    var p = location.pathname;
    if (/-en\.html$/.test(p)) return 'en';
    if (/-(ko|kr)\.html$/.test(p)) return 'ko';
    return 'ru';
  }
  function isBot() { return /bot|crawl|spider|slurp|bingpreview|facebookexternalhit|yandex|baidu|naver|yeti|daum|lighthouse|headless|preview/i.test(navigator.userAgent || ''); }
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(c) { try { localStorage.setItem(KEY, c); } catch (e) {} }
  function urlFor(city) {
    var p = location.pathname, q = location.search, l = lang(), m, r;
    if (city === 'hc') {
      if (HC) return p + q;
      r = (p === '/' || p === '') ? '/index.html' : p;
      m = r.match(/^\/blog\/(.+)-(ru|en|ko)\.html$/);
      if (m) r = BLOG[m[1]] ? '/blog/' + BLOG[m[1]] + '-' + m[2] + '.html' : '/' + BLOGI[l];
      else if (/kolyaski|^\/(zakaz|buh|courier|tg)\b|^\/(google|yandex|naver)/.test(r)) r = '/' + HOME[l];
      return '/hcmc' + r + q;
    }
    if (!HC) return p + q;
    r = p.replace(/^\/hcmc/, '') || '/';
    m = r.match(/^\/blog\/(.+)-(ru|en|ko)\.html$/);
    if (m) r = REV[m[1]] ? '/blog/' + REV[m[1]] + '-' + m[2] + '.html' : '/' + BLOGI[l];
    return r + q;
  }
  // сайты городов независимые: если такой страницы в другом городе нет — открываем его главную
  function nav(u, city, replace) {
    var home = (city === 'hc' ? '/hcmc/' : '/') + HOME[lang()];
    function to(x) { if (replace) location.replace(x); else location.href = x; }
    try {
      fetch(u.split('?')[0], { method: 'HEAD', cache: 'no-store' }).then(function (r) { to(r.ok ? u : home); }).catch(function () { to(u); });
    } catch (e) { to(u); }
  }
  function go(city) { save(city); var u = urlFor(city); if (u !== location.pathname + location.search) nav(u, city, false); }

  // ---------- кнопки городов в шапке: между логотипом и правым блоком (17.12.2026 — без отдельной розовой полосы)
  function bar() {
    if (document.querySelector('.cityBtns')) return;
    var t = T[lang()], cur = HC ? 'hc' : 'nt';
    if (!document.getElementById('cityBtnsCss')) {
      var st = document.createElement('style'); st.id = 'cityBtnsCss';
      st.textContent = '.cityBtns{display:flex;align-items:center;gap:4px;flex-shrink:0;margin:0 auto;font:600 12px/1.2 system-ui,-apple-system,Segoe UI,sans-serif}' +
        '.cityBtns a{padding:5px 11px;border-radius:999px;text-decoration:none;border:1px solid #e7c3cd;background:#fff;color:#a94f63;white-space:nowrap}' +
        '.cityBtns a.on{border-color:#c0687a;background:#c0687a;color:#fff}' +
        '@media (max-width:480px){.cityRow>a:first-child>span{display:none}.cityBtns{flex-direction:column;align-items:stretch;gap:3px;margin:0 auto 0 4px;font-size:11px}.cityBtns a{padding:3px 10px;text-align:center}}';
      document.head.appendChild(st);
    }
    function group() {
      var g = document.createElement('div'); g.className = 'cityBtns';
      ['nt', 'hc'].forEach(function (c) {
        var a = document.createElement('a'); a.href = urlFor(c); a.textContent = t[c];
        if (c === cur) { a.className = 'on'; a.setAttribute('aria-current', 'true'); }
        a.addEventListener('click', function (e) { e.preventDefault(); go(c); });
        g.appendChild(a);
      });
      return g;
    }
    var h = document.querySelector('header'), n = 0;
    if (h) {
      for (var i = 0; i < h.children.length; i++) {
        var row = h.children[i], logo = row.firstElementChild;
        if (logo && logo.tagName === 'A' && logo.querySelector('img')) { row.classList.add('cityRow'); row.insertBefore(group(), logo.nextSibling); n++; }
      }
    }
    if (!n) { var g = group(); g.style.cssText = 'justify-content:center;padding:6px 10px'; (h || document.body).insertBefore(g, (h || document.body).firstChild); }
  }

  // ---------- окно выбора города
  function picker() {
    if (document.getElementById('cityPick')) return;
    var t = T[lang()];
    var o = document.createElement('div'); o.id = 'cityPick';
    o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true'); o.setAttribute('aria-label', t.choose);
    o.style.cssText = 'position:fixed;inset:0;z-index:100000;background:rgba(26,16,20,.62);display:flex;align-items:center;justify-content:center;padding:16px';
    function card(c, img, brand) {
      return '<a href="' + urlFor(c) + '" data-city="' + c + '" style="flex:1;min-width:0;display:block;text-decoration:none;border-radius:18px;overflow:hidden;background:#fff;border:1px solid #f0d0d8;box-shadow:0 6px 22px rgba(0,0,0,.12)">' +
        '<div style="position:relative;aspect-ratio:3/4;background:#eee"><img src="' + img + '" alt="' + t[c] + '" width="600" height="800" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">' +
        '<div style="position:absolute;left:0;right:0;bottom:0;padding:28px 10px 12px;background:linear-gradient(0deg,rgba(0,0,0,.6),rgba(0,0,0,0));color:#fff;text-align:center;font:700 clamp(16px,4vw,22px)/1.15 Georgia,serif">' + t[c] + '</div></div>' +
        '<div style="padding:10px 8px 12px;text-align:center;font:600 clamp(11px,2.8vw,13px)/1.3 system-ui,-apple-system,sans-serif;color:#a94f63">' + brand + '</div></a>';
    }
    o.innerHTML = '<div style="background:#fff;border-radius:24px;max-width:560px;width:100%;padding:clamp(16px,4vw,26px);box-shadow:0 20px 60px rgba(0,0,0,.3);max-height:100%;overflow:auto">' +
      '<div style="text-align:center;font:700 clamp(20px,5vw,26px)/1.2 Georgia,serif;color:#1a1a1a">' + t.choose + '</div>' +
      '<div style="text-align:center;font:13px/1.4 system-ui,-apple-system,sans-serif;color:#78716c;margin:6px 0 16px">' + t.sub + '</div>' +
      '<div style="display:flex;gap:12px">' + card('nt', '/img/site/city-nhatrang.webp', 'Surprise Service Nha Trang') + card('hc', '/img/site/city-hcmc.webp', 'Surprise Service Ho Chi Minh') + '</div></div>';
    o.querySelectorAll('a[data-city]').forEach(function (a) {
      a.addEventListener('click', function (e) { e.preventDefault(); var c = a.getAttribute('data-city'); o.remove(); document.documentElement.style.overflow = ''; go(c); });
    });
    document.documentElement.style.overflow = 'hidden';
    document.body.appendChild(o);
  }

  // ---------- геолокация
  function dist(a, b, c, d) { var R = 6371, x = (c - a) * Math.PI / 180, y = (d - b) * Math.PI / 180; var h = Math.sin(x / 2) * Math.sin(x / 2) + Math.cos(a * Math.PI / 180) * Math.cos(c * Math.PI / 180) * Math.sin(y / 2) * Math.sin(y / 2); return 2 * R * Math.asin(Math.sqrt(h)); }
  function detect(cb) {
    var done = false; function fin(v) { if (!done) { done = true; cb(v); } }
    setTimeout(function () { fin(null); }, 3500);
    try {
      fetch(GEO, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ action: 'geo' }) })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          var la = parseFloat(d && d.lat), lo = parseFloat(d && d.lon);
          if (!d || d.country !== 'VN' || isNaN(la) || isNaN(lo)) return fin(null);
          if (dist(la, lo, 12.2388, 109.1967) <= 70) return fin('nt');   // Нячанг + Камрань
          if (dist(la, lo, 10.7769, 106.7009) <= 70) return fin('hc');   // Хошимин
          fin(null);
        }).catch(function () { fin(null); });
    } catch (e) { fin(null); }
  }

  function start() {
    bar();
    if (isBot()) return;
    var qc = location.search.match(/[?&]city=(nt|hc)\b/); if (qc) { save(qc[1]); return; }
    // 24.12.2026: пришёл с рекламы — остаётся город, куда ведёт объявление (без окна и переброса)
    if (/[?&](gclid|gbraid|wbraid|gad_source|gad_campaignid|fbclid|utm_[a-z]+)=/i.test(location.search)) { save(HC ? 'hc' : 'nt'); return; }
    var c = get();
    if (c === 'nt' || c === 'hc') {
      if ((c === 'hc') !== HC) nav(urlFor(c), c, true);
      return;
    }
    detect(function (city) {
      if (city) { save(city); if ((city === 'hc') !== HC) nav(urlFor(city), city, true); }
      else picker();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
