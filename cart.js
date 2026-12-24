/* Правило (03.11.2026): проданные товары всегда после тех, что в наличии */
(function(){function s(){try{var seen=[];document.querySelectorAll('.product-card').forEach(function(c){var p=c.parentNode;if(p&&seen.indexOf(p)<0)seen.push(p);});seen.forEach(function(p){var sold=[];Array.prototype.slice.call(p.children).forEach(function(c){if(c.classList.contains('product-card')&&c.querySelector('.sold-badge,.hc-soon-b'))sold.push(c);});sold.forEach(function(c){p.appendChild(c);});});}catch(e){}}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',s);else s();})();
/* Градиент Instagram для цветных иконок (30.09.2026) */
(function(){function a(){try{if(document.getElementById('igGradDefs'))return;document.body.insertAdjacentHTML('afterbegin','<svg id="igGradDefs" width="0" height="0" style="position:absolute;width:0;height:0" aria-hidden="true"><defs><radialGradient id="igGrad" cx="30%" cy="107%" r="150%"><stop offset="0" stop-color="#fdf497"/><stop offset=".05" stop-color="#fdf497"/><stop offset=".45" stop-color="#fd5949"/><stop offset=".6" stop-color="#d6249f"/><stop offset=".9" stop-color="#285AEB"/></radialGradient></defs></svg>');}catch(e){}}if(document.body)a();else document.addEventListener('DOMContentLoaded',a);})();
/* ============================================================
   КОРЗИНА — общий скрипт (localStorage). Подключается на страницах
   каталога, главной, наборов, тортов, шаров и товара (RU/EN/KO).
     1) хранит корзину (flw_cart) + window.Cart API;
     2) вставляет кнопку «В корзину» в карточки .product-card и на страницу товара;
     3) плавающий мини-виджет корзины + пункты меню; надписи локализованы.
   ============================================================ */
(function () {
  var HC = /^\/hcmc\//.test(location.pathname);   // 17.12.2026: Хошимин — своя корзина и свои цены
  var LS = HC ? "flw_cart_hcmc" : "flw_cart";
  var PJ = HC ? "/hcmc/products.json" : "/products.json";
  var ROSE = "#c0687a", ROSE_D = "#a94f63";

  // товары лежат в /catalog/<slug>-<lang>.html → путь до корня "../"
  var BASE = /\/catalog\//.test(location.pathname) ? "../" : "";

  // ---- язык страницы ----
  function pageLang() {
    var l = (document.documentElement.getAttribute("lang") || "").toLowerCase();
    if (l.indexOf("en") === 0) return "en";
    if (l.indexOf("ko") === 0 || l.indexOf("kr") === 0) return "ko";
    var p = location.pathname;
    if (/-en\.html|catalog-en|index-en|balloons-en|torty-en|nabory-en/.test(p)) return "en";
    if (/-ko\.html|-kr\.html|catalog-ko|index-kr|balloons-kr|torty-kr|nabory-kr/.test(p)) return "ko";
    return "ru";
  }
  var LBL = {
    ru: { add:"🛒 В корзину", addcake:"🎂 Добавить к заказу", added:"Добавлено ✓", cart:"🛒 Корзина", order:"🧾 Оформить заказ", fab:"Корзина", schedule:"🌸 19 и 20 октября не работаем — Вьетнамский женский день (аналог 8 марта). 21 октября возобновляем работу в обычном режиме.", closed:"🌸 19 и 20 октября не работаем — Вьетнамский женский день (аналог 8 марта). 21 октября возобновляем работу в обычном режиме." },
    en: { add:"🛒 Add to cart", addcake:"🎂 Add to order", added:"Added ✓", cart:"🛒 Cart", order:"🧾 Order online", fab:"Cart", schedule:"🌸 We are closed on October 19 and 20 — Vietnamese Women's Day (like March 8). We resume normal work on October 21.", closed:"🌸 We are closed on October 19 and 20 — Vietnamese Women's Day (like March 8). We resume normal work on October 21." },
    ko: { add:"🛒 장바구니에 담기", addcake:"🎂 주문에 추가", added:"담김 ✓", cart:"🛒 장바구니", order:"🧾 주문하기", fab:"장바구니", schedule:"🌸 10월 19일과 20일은 베트남 여성의 날(3월 8일 여성의 날과 같은 날)로 휴무합니다. 10월 21일부터 정상 영업합니다.", closed:"🌸 10월 19일과 20일은 베트남 여성의 날(3월 8일 여성의 날과 같은 날)로 휴무합니다. 10월 21일부터 정상 영업합니다." }
  };
  function L() { return LBL[pageLang()]; }

  // Курсы: сколько ДОНГОВ за 1 единицу (базовая — донг).
  window.FLW_CFG = {
    rates: { VND: 1, USD: 25000, RUB: 280, KRW: 18.8 },
    sym:   { VND: "₫", USD: "$",  RUB: "₽",  KRW: "₩" },
    order: ["VND", "USD", "RUB", "KRW"],
    names: { VND: "Донги", USD: "Доллары", RUB: "Рубли", KRW: "Воны" },
    namesL: {
      ru: { VND: "Донги", USD: "Доллары", RUB: "Рубли", KRW: "Воны" },
      en: { VND: "Dong", USD: "Dollars", RUB: "Rubles", KRW: "Won" },
      ko: { VND: "동", USD: "달러", RUB: "루블", KRW: "원" }
    }
  };

  function read() { try { return JSON.parse(localStorage.getItem(LS)) || []; } catch (_) { return []; } }
  function write(c) { localStorage.setItem(LS, JSON.stringify(c)); document.dispatchEvent(new Event("cart:change")); }
  function normImg(s) { return String(s || "").replace(/^(\.\.\/)+/, ""); } // пути к корню

  var Cart = {
    items: read,
    count: function () { return read().reduce(function (s, i) { return s + i.qty; }, 0); },
    total: function () { return read().reduce(function (s, i) { return s + i.price * i.qty; }, 0); },
    add: function (it) {
      var c = read();
      var ex = c.filter(function (x) { return x.id === it.id; })[0];
      if (ex) ex.qty += (it.qty || 1);
      else c.push({ id: it.id, name: it.name, price: it.price, img: normImg(it.img), cat: it.cat, qty: it.qty || 1 });
      write(c);
    },
    setQty: function (id, q) { write(read().map(function (x) { if (x.id === id) x.qty = Math.max(1, q); return x; })); },
    remove: function (id) { write(read().filter(function (x) { return x.id !== id; })); },
    clear: function () { write([]); }
  };
  window.Cart = Cart;

  /* 05.12.2026: смена цен. Корзина в браузере клиента сверяется с /products.json при каждом открытии страницы:
     цены и категории обновляются на актуальные, снятые с продажи товары (25 роз и комбо с ними) удаляются. */
  var REMOVED = ["tort-pirozhnoe-s-kremovymi-rozami", "tort-pirozhnoe-shokoladnyy-drip-pastel", "tort-pirozhnoe-shokoladnyy-rozovaya-roza", "svyazka-7-cherno-zolotyh-sharov-pirozhnoe", "muzhskaya-stoyka-7-sharov-pirozhnoe", "101-rozovaya-roza-25-belyh-roz-2-tary-shar", "101-rozovaya-roza-v-korzine-51-25-25-roz-tort", "151-fioletovaya-roza-fioletovaya-upakovka-25-persikovyh-roz", "2-nabora-sharov-m-zolotoy-serebryanyy-4-buketa", "25-belo-rozovaya-roza-belaya-upakovka-3-folgirovannyh-shara", "25-belo-rozovyh-roz-rozovaya-upakovka", "25-belo-rozovyh-roz-shokoladnyy-tort", "25-belyh-roz", "25-belyh-roz-krasnaya-upakovka-3-shara", "25-belyh-roz-pirozhnoe-otkrytka", "25-belyh-roz-rozovaya-lenta", "25-belyh-roz-v-yarkoy-upakovke", "25-krasnyh-roz", "25-krasnyh-roz-belaya-upakovka-7-krasnyh-sharov-serdec", "25-malinovyh-roz-v-upakovke", "25-nezhno-rozovaya-roza-belaya-upakovka-otkrytka", "25-oranzhevaya-roza-belaya-upakovka", "25-persikovyh-roz-7-rozovo-bezhevyh-sharov", "25-persikovyh-roz-tort-glazur", "25-rozovo-persikovyh-roz-v-upakovke", "25-rozovyh-pionovidnyh-roz", "25-rozovyh-roz", "25-rozovyh-roz-3-gelievyh-shara-serdca", "25-rozovyh-roz-belaya-upakovka-shokoladnyy-tort", "25-rozovyh-roz-i-nabor-sharov-cifry-25", "25-rozovyh-roz-i-nabor-sharov-s", "25-rozovyh-roz-shokoladnyy-tort-podarki", "25-rozovyh-roz-v-upakovke", "51-belo-rozovaya-roza-25-persikovyh-roz-shar-tara-otkrytka", "51-korallovaya-roza-25-krasnyh-roz-belaya-upakovka", "51-krasnaya-i-2-buketa-25-rozovyh-roz", "7-folgirovannyh-sharov-tort-25-nezhno-rozovyh-roz", "nabor-sharov-l-101-krasnaya-51-belaya-25-rozovyh", "nabor-sharov-s-7-serdec-25-malinovyh-roz", "nabor-sharov-s-7-serdec-25-roz", "nabor-shary-cifry-25-belyh-roz-tort", "nezhnyy-sbornyy-25-krasnyh-25-rozovo-persik", "nezhnyy-sbornyy-buket-25-rozovo-persikovyh-roz", "sbornyy-buket-51-belaya-roza-evkalipt-eustomy-25-rozovyh-roz-tort", "stilnaya-sbornaya-korzina-101-rozovaya-25-rozovaya-eustoma", "stilnyy-sbornyy-3-buketa-roz", "svyazka-9-rozovo-krasnyh-serdec-25-rozovyh-roz"];
  function baseId(id) { return String(id || "").split("~")[0]; }
  (function syncCart() {
    try {
      var c = read(); if (!c.length) return;
      var c1 = c.filter(function (x) { return REMOVED.indexOf(baseId(x.id)) < 0; });
      if (c1.length !== c.length) write(c1);
      fetch(PJ, { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (d) {
        var P = {}; (d.products || []).forEach(function (p) { P[p.slug] = p; });
        var c2 = read(), ch = false;
        /* 24.12.2026: в Хошимине только цветы и торты — убираем из корзины то, чего нет в /hcmc/products.json */
        if (HC && d.products && d.products.length) { var n2 = c2.length; c2 = c2.filter(function (x) { var q = P[baseId(x.id)]; return !!q && !q.soon; }); ch = c2.length !== n2; }
        c2.forEach(function (x) {
          var p = P[baseId(x.id)]; if (!p || x.cat === "addon") return;
          if (p.price_vnd && x.price !== p.price_vnd) { x.price = p.price_vnd; ch = true; }
          var cat = (p.cats || []).join(" "); if (cat && x.cat !== cat) { x.cat = cat; ch = true; }
        });
        if (ch) write(c2);
      }).catch(function () {});
    } catch (e) {}
  })();

  window.fmtMoney = function (vnd, cur) {
    var r = window.FLW_CFG.rates[cur] || 1, s = window.FLW_CFG.sym[cur] || "₫";
    var v = vnd / r;
    var rounded = cur === "VND" ? Math.round(v / 1000) * 1000
               : cur === "USD" ? Math.round(v)
               : cur === "KRW" ? Math.round(v / 100) * 100
               : cur === "RUB" ? Math.ceil(v / 100) * 100
               : Math.round(v / 10) * 10;
    var str = rounded.toLocaleString("ru-RU").replace(/,/g, " ");
    return cur === "USD" ? (s + str) : (str + " " + s);
  };

  function toast(msg) {
    var t = document.getElementById("flw-toast");
    if (!t) {
      t = document.createElement("div"); t.id = "flw-toast";
      t.style.cssText = "position:fixed;left:50%;bottom:88px;transform:translateX(-50%);background:#292524;color:#fff;padding:11px 18px;border-radius:12px;font:600 14px system-ui;z-index:9999;opacity:0;transition:.25s;box-shadow:0 6px 20px rgba(0,0,0,.25);max-width:90%;text-align:center";
      document.body.appendChild(t);
    }
    t.textContent = msg; t.style.opacity = "1";
    clearTimeout(t._h); t._h = setTimeout(function () { t.style.opacity = "0"; }, 1800);
  }

  function fab() {
    var f = document.getElementById("flw-fab");
    if (!f) {
      f = document.createElement("a"); f.id = "flw-fab"; f.href = BASE + "cart.html" + (pageLang()!=="ru" ? ("?lang="+pageLang()) : "");
      f.setAttribute("aria-label", "Cart");
      f.style.cssText = "position:fixed;right:16px;bottom:16px;z-index:9998;display:none;align-items:center;gap:8px;background:" + ROSE + ";color:#fff;text-decoration:none;padding:12px 16px;border-radius:999px;font:700 14px system-ui;box-shadow:0 6px 20px rgba(192,104,122,.45)";
      f.innerHTML = '<span style="font-size:18px">🛒</span><span>' + L().fab + '</span><span id="flw-fab-c" style="background:#fff;color:' + ROSE_D + ';border-radius:999px;min-width:22px;height:22px;display:inline-flex;align-items:center;justify-content:center;font-size:13px;padding:0 6px"></span>';
      document.body.appendChild(f);
    }
    var n = Cart.count();
    document.getElementById("flw-fab-c").textContent = n;
    f.style.display = n > 0 ? "flex" : "none";
  }

  // карточки каталога
  function parseCard(card) {
    var a = card.querySelector("a[href*='catalog/']");
    if (!a) return null;
    var m = a.getAttribute("href").match(/catalog\/(.+?)-(?:ru|en|ko)\.html/);
    var id = m ? m[1] : a.getAttribute("href");
    var h3 = card.querySelector("h3");
    var priceEl = card.querySelector("a p.font-bold") || card.querySelector("a .font-bold"); // цена = <p>, не заголовок
    var img = card.querySelector(".pcard-slide");
    var price = priceEl ? parseInt((priceEl.textContent || "").replace(/[^\d]/g, ""), 10) : 0;
    return { id: id, name: h3 ? h3.textContent.trim() : "Товар", price: price || 0,
             img: img ? img.getAttribute("src") : "", cat: card.getAttribute("data-cat") || "" };
  }
  function mkBtn(d, wide) {
    var isCake = String(d.cat || "").trim() === "cakes" || /^(tort|cake)/.test(d.id);
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = wide ? "flw-add-detail" : "flw-add";
    btn.textContent = isCake ? L().addcake : L().add;
    var m = wide ? "0 0 12px" : "0 1.25rem 1.25rem";
    var w = wide ? "100%" : "calc(100% - 2.5rem)";
    btn.style.cssText = "display:block;width:" + w + ";margin:" + m + ";padding:" + (wide ? "14px" : "11px") + ";border:none;border-radius:.75rem;background:" + ROSE + ";color:#fff;font:700 " + (wide ? "15px" : "13px") + " system-ui;cursor:pointer";
    btn.addEventListener("mouseenter", function () { btn.style.background = ROSE_D; });
    btn.addEventListener("mouseleave", function () { btn.style.background = ROSE; });
    btn.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); var x = d.get ? d.get() : d; Cart.add(x); toast(L().added + " " + x.name); });
    return btn;
  }
  function injectButtons() {
    document.querySelectorAll(".product-card").forEach(function (card) {
      if (card.querySelector(".flw-add") || card.classList.contains("hc-soon")) return; // hc-soon = «Скоро в продаже» (Хошимин)
      var d = parseCard(card);
      if (!d || !d.price) return;
      // «подробнее» делаем вторичной кнопкой (контур), чтобы не было двух одинаковых
      var det = card.querySelector(".btn-rose-filled");
      if (det) {
        det.className = "flw-det";
        det.style.cssText = "display:block;text-align:center;border:1px solid #e3c4cd;color:#a94f63;background:#fff;font-weight:600;padding:10px 16px;border-radius:.75rem;font-size:12px;";
      }
      card.appendChild(mkBtn(d, false));
    });
  }

  // 05.12.2026: корзины с буквой/цифрой — поле «другая буква или цифра» (ровно 1 символ: A–Z или 0–9)
  var LETTER = ["101-rozovyh-roz-korzina-bukva-k", "101-rozovaya-roza-korzina-bukva-n", "101-rozovaya-roza-korzina-bukva-a", "101-krasnaya-roza-korzina-cifra-1", "101-malinovaya-roza-korzina-bukva-v", "101-rozovaya-korzina-k-101-rozovaya-fioletovaya-upakovka-nabor-sharov-s"];
  var LTX = {
    ru: { q: "🔤 Нужна другая буква или цифра? Укажите один символ: латинская буква A–Z или цифра 0–9", ph: "M", tag: "буква/цифра" },
    en: { q: "🔤 Need a different letter or number? Enter one character: a letter A–Z or a digit 0–9", ph: "M", tag: "letter/number" },
    ko: { q: "🔤 다른 글자나 숫자가 필요하신가요? 한 글자만 입력해 주세요: 영문 A–Z 또는 숫자 0–9", ph: "M", tag: "글자/숫자" }
  };
  function letterBox(pb, d) {
    var t = LTX[pageLang()];
    var w = document.createElement("div"); w.className = "flw-letter";
    w.style.cssText = "margin:0 0 12px;padding:12px 14px;border:1.5px dashed #e3a5b4;border-radius:.9rem;background:#fff7f9;font:14px/1.4 system-ui,-apple-system,sans-serif;color:#57534e";
    w.innerHTML = '<label for="flwLetter" style="display:block;font-weight:600;margin-bottom:8px">' + t.q + '</label>' +
      '<input id="flwLetter" type="text" maxlength="1" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="' + t.ph + '" style="width:5.5rem;text-align:center;font:700 22px system-ui;padding:8px;border:1.5px solid #e3c4cd;border-radius:.6rem;text-transform:uppercase">';
    var inp = w.querySelector("input");
    inp.addEventListener("input", function () { var v = (inp.value || "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 1); if (inp.value !== v) inp.value = v; });
    pb.parentNode.insertBefore(w, pb.nextSibling);
    return function () {
      var v = (inp.value || "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 1);
      if (!v) return d;
      return { id: d.id + "~" + v, name: d.name + " · " + t.tag + " «" + v + "»", price: d.price, img: d.img, cat: d.cat };
    };
  }
  // страница товара (detail): цена в .price-box
  function injectProductPage() {
    var pb = document.querySelector(".price-box");
    if (!pb || pb.classList.contains("hc-soon-p") || document.querySelector(".flw-add-detail")) return;
    var m = location.pathname.match(/catalog\/(.+?)-(?:ru|en|ko)\.html/);
    var id = m ? m[1] : location.pathname;
    var h1 = document.querySelector("h1");
    var priceEl = pb.querySelector(".font-bold");
    var price = priceEl ? parseInt((priceEl.textContent || "").replace(/[^\d]/g, ""), 10) : 0;
    if (!price) return;
    var img = document.querySelector(".pcard-slide");
    var d = { id: id, name: h1 ? h1.textContent.trim() : "Товар", price: price,
              img: img ? img.getAttribute("src") : "", cat: /^(tort|cake)/.test(id) ? "cakes" : "" };
    if (LETTER.indexOf(id) >= 0) {
      d.get = letterBox(pb, d);
      var lb = document.querySelector(".flw-letter");
      lb.parentNode.insertBefore(mkBtn(d, true), lb.nextSibling);
      return;
    }
    pb.parentNode.insertBefore(mkBtn(d, true), pb.nextSibling);
  }

  // пункты меню «Оформить заказ» + «Корзина» (десктоп-nav и мобильное #mnav)
  function injectNav() {
    var nav = document.querySelector("header nav");
    if (nav && !nav.querySelector(".flw-nav")) {
      var sep = nav.querySelector("span.w-px");
      var mk = function (href, label) {
        var a = document.createElement("a"); a.href = BASE + href;
        a.className = "flw-nav px-3 py-1.5 rounded-lg text-xs font-medium text-stone-500 hover:text-[#c0687a] hover:bg-stone-50 transition";
        a.textContent = label; return a;
      };
      var lq = pageLang()!=="ru" ? ("?lang="+pageLang()) : "";
      var l1 = mk("order.html"+lq, L().order), l2 = mk("cart.html"+lq, L().cart);
      if (sep) { nav.insertBefore(l2, sep); nav.insertBefore(l1, l2); }
      else { nav.appendChild(l1); nav.appendChild(l2); }
    }
    var mm = document.getElementById("mnav");
    if (mm && !mm.querySelector(".flw-mnav")) {
      // в статичном мобильном меню уже есть «🛒 Корзина» внизу — убираем её, чтобы не было двух корзин
      mm.querySelectorAll('a[href$="cart.html"], a[href*="cart.html?"]').forEach(function (x) { if (!x.classList.contains("flw-mnav")) x.remove(); });
      var st = "display:block;padding:10px 8px;border-radius:8px;text-decoration:none;color:#57534e";
      var lq2 = pageLang()!=="ru" ? ("?lang="+pageLang()) : "";
      mm.insertAdjacentHTML("afterbegin",
        '<a href="' + BASE + 'order.html' + lq2 + '" class="flw-mnav" style="' + st + '">' + L().order + '</a>' +
        '<a href="' + BASE + 'cart.html' + lq2 + '" class="flw-mnav" style="' + st + '">' + L().cart + '</a>');
    }
  }

  // Временный график 3–4 сентября 2026 (время Нячанга). После 5 сентября баннер исчезает сам.
  function nhaTrangNow() {
    try {
      var f = new Intl.DateTimeFormat("en-CA", { timeZone:"Asia/Ho_Chi_Minh", year:"numeric", month:"2-digit", day:"2-digit", hour:"2-digit", minute:"2-digit", hour12:false });
      var p = {}; f.formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
      return { date:p.year+"-"+p.month+"-"+p.day, hour:+p.hour, minute:+p.minute };
    } catch (_) { return null; }
  }
  function injectSpecialSchedule() {
    var t = nhaTrangNow();
    return; // плашка на всех страницах отключена (17.10)
    var b = document.getElementById("flw-special-schedule");
    if (!b) {
      b = document.createElement("div"); b.id = "flw-special-schedule";
      b.style.cssText = "position:relative;z-index:49;background:#fff4e8;border-bottom:1px solid #f0d2ad;color:#8a531d;padding:10px 16px;text-align:center;font:700 13px/1.45 system-ui,-apple-system,sans-serif";
      var header = document.querySelector("header");
      if (header && header.parentNode) header.parentNode.insertBefore(b, header.nextSibling);
      else document.body.insertBefore(b, document.body.firstChild);
    }
    var closed = true; // 19–20.10 Вьетнамский женский день
    b.textContent = closed ? L().closed : L().schedule;
  }

  document.addEventListener("cart:change", fab);
  document.addEventListener("DOMContentLoaded", function () {
    try { localStorage.setItem("flw_lang", pageLang()); } catch (e) {}
    injectButtons(); injectProductPage(); injectNav(); injectSpecialSchedule(); fab();
    var n = 0, iv = setInterval(function () { injectButtons(); if (++n > 10) clearInterval(iv); }, 400);
  });
})();

/* ============================================================
   🎈 СКОЛЬКО ЛЕТАЮТ ШАРЫ (01.10.2026, требование Олега — честно предупреждаем):
   фольгированные — 7–10 дней, резиновые (латекс) — 3–5 дней.
   Пометка на карточках с шарами, на странице товара и в корзине (window.FLW_BAL).
   LATEX / LATEX_ONLY — тот же список, что в catalog-*.html, build_site.py, tg/app.js, build_category_landings.py.
   ============================================================ */
(function () {
  var LATEX = ["dofaminovyy-buket-rozovye-cifry-29-35-sharov-pod-potolok-mini-tort", "krasnaya-cifra-2-dve-stoyki-po-10-rezinovyh-sharov", "zolotye-cifry-33-10-rezinovyh-sharov-miks", "nabor-sharov-s-2-cifry-10-sharov", "101-belaya-roza-korzina-shary-serdca", "35-serebristo-chernyh-gelievyh-sharov-pod-potolok", "yarkaya-sbornaya-korzina-15-rozovyh-sharov", "27-cherno-belyh-rezinovyh-geliyevyh-sharov-svyazka", "svyazka-20-sinih-rezinovyh-sharov", "nabor-sharov-l-raduzhnye-cifry-30-15-rozovyh", "svyazka-15-rezinovyh-sharov-rozovye-belye-serebryanye", "svyazka-15-hromirovannyh-rezinovyh-sharov-rozovoe-zoloto", "svyazka-belyh-rezinovyh-sharov-zhemchuzhnye-serdca"];
  var LATEX_ONLY = ["35-serebristo-chernyh-gelievyh-sharov-pod-potolok", "27-cherno-belyh-rezinovyh-geliyevyh-sharov-svyazka", "svyazka-20-sinih-rezinovyh-sharov", "svyazka-15-rezinovyh-sharov-rozovye-belye-serebryanye", "svyazka-15-hromirovannyh-rezinovyh-sharov-rozovoe-zoloto"];
  var T = {"ru": {"f": ["Фольгированные шары", "летают 7–10 дней"], "l": ["Резиновые шары", "летают 3–5 дней"]},
           "en": {"f": ["Foil balloons", "float 7–10 days"], "l": ["Latex balloons", "float 3–5 days"]},
           "ko": {"f": ["호일 풍선", "7~10일 동안 떠 있습니다"], "l": ["라텍스 풍선", "3~5일 동안 떠 있습니다"]}};
  var cats = null, waiters = [];
  function lang() {
    var w = window.FLW_LANG; if (w === "en" || w === "ko") return w;
    var l = (document.documentElement.getAttribute("lang") || "").toLowerCase();
    if (l.indexOf("en") === 0) return "en";
    if (l.indexOf("ko") === 0 || l.indexOf("kr") === 0) return "ko";
    return "ru";
  }
  function type(slug, cat) {
    slug = String(slug || "");
    if (/^dop-folgirovannyy-shar/.test(slug)) return "f";
    var c = String(cat || "").split(/\s+/).filter(Boolean);
    if (c.indexOf("balloons") < 0 && cats && cats[slug]) c = cats[slug];
    if (c.indexOf("balloons") < 0) return "";
    if (LATEX_ONLY.indexOf(slug) > -1) return "l";
    if (LATEX.indexOf(slug) > -1) return "fl";
    return "f";
  }
  function lines(t) { var x = T[lang()], a = []; if (t.indexOf("f") > -1) a.push(x.f); if (t.indexOf("l") > -1) a.push(x.l); return a; }
  function txt(p) { return "🎈 " + p[0] + " — " + p[1]; }
  function note(t, big) {
    if (!t) return "";
    return '<div class="flw-bnote" style="display:flex;flex-direction:column;gap:4px;margin:' + (big ? "10px 0 12px" : "6px 0 0") + '">' +
      lines(t).map(function (p) {
        return '<div style="padding:' + (big ? "9px 12px" : "5px 9px") + ';border-radius:10px;background:#eef6fb;border:1.5px solid #9cc7df;color:#0f3c57;font:' +
          (big ? "14px" : "12px") + '/1.35 system-ui,-apple-system,sans-serif">🎈 <b>' + p[0] + '</b> — <b>' + p[1] + '</b></div>';
      }).join("") + "</div>";
  }
  function ready(cb) { if (cats) cb(); else waiters.push(cb); }
  window.FLW_BAL = { type: type, note: note, lines: lines, ready: ready };
  function cardsNotes() {
    document.querySelectorAll(".product-card").forEach(function (card) {
      if (card.querySelector(".flw-bnote")) return;
      var a = card.querySelector("a[href*='catalog/']"); if (!a) return;
      var m = a.getAttribute("href").match(/catalog\/(.+?)-(?:ru|en|ko)\.html/); if (!m) return;
      var t = type(m[1], card.getAttribute("data-cat")); if (!t) return;
      var anchor = card.querySelector(".combo-note") || card.querySelector("h3"); if (!anchor) return;
      anchor.insertAdjacentHTML("afterend", note(t, false));
    });
  }
  function pageNote() {
    var pb = document.querySelector(".price-box");
    if (!pb || document.querySelector(".flw-bnote-page")) return;
    var m = location.pathname.match(/catalog\/(.+?)-(?:ru|en|ko)\.html/); if (!m) return;
    var t = type(m[1], ""); if (!t) return;
    pb.insertAdjacentHTML("afterend", note(t, true).replace('class="flw-bnote"', 'class="flw-bnote flw-bnote-page"'));
  }
  function load() {
    fetch(/^\/hcmc\//.test(location.pathname) ? "/hcmc/products.json" : "/products.json").then(function (r) { return r.json(); }).then(function (d) {
      var L = Array.isArray(d) ? d : (d.products || []); cats = {};
      L.forEach(function (p) { cats[p.slug] = p.cats || []; });
    }).catch(function () { cats = {}; }).then(function () {
      pageNote(); var w = waiters; waiters = []; w.forEach(function (f) { try { f(); } catch (e) {} });
    });
  }
  function run() { cardsNotes(); load(); var n = 0, iv = setInterval(function () { cardsNotes(); if (++n > 10) clearInterval(iv); }, 500); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run); else run();
})();
