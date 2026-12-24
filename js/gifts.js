/* ==== ПОДАРКИ К ЗАКАЗУ (14.12.2026) ====
   Общий модуль: корзина сайта (cart.html), плашка на страницах каталога (через cart.js) и Telegram (tg/).
   Правила (Олег, 14.12.2026; шар в подарок отменён):
   • к КАЖДОМУ букету (от 51 розы) → 🏺 тара + 💎 гранулы + 💌 открытка с текстом клиента (по желанию)
   • корзины (слаг с «korzin») → тары нет: 💎 гранулы + 💌 открытка
   • сумма заказа от 3 000 000 ₫ (любые товары, КРОМЕ доп-товаров addon) → + 🧸 мягкая игрушка на выбор (выбор обязателен)
   Мягкие игрушки: TOYS ниже (по 300 000 ₫, можно купить отдельно). */
(function () {
  var BIG = 3000000;
  var HC = /^\/hcmc\//.test(location.pathname);   // 24.12.2026: в Хошимине игрушек и наборов нет — только тара, гранулы, открытка
  var TOYS = [
    { id: "dop-myagkaya-igrushka-7", price: 300000, img: "/img/products/dop-myagkaya-igrushka-7/1.webp", name: { ru: "Белый мишка с красным бантом", en: "White teddy bear with a red bow", ko: "빨간 리본 흰 곰 인형" } },
    { id: "dop-myagkaya-igrushka-8", price: 300000, img: "/img/products/dop-myagkaya-igrushka-8/1.webp", name: { ru: "Бежевый мишка с коричневым бантом", en: "Beige teddy bear with a brown bow", ko: "갈색 리본 베이지 곰 인형" } },
    { id: "dop-myagkaya-igrushka-5", price: 300000, img: "/img/products/dop-myagkaya-igrushka-5/1.webp", name: { ru: "Мишка в колпачке с малышом", en: "Teddy bear in a nightcap with a baby bear", ko: "나이트캡을 쓴 곰 인형과 아기 곰" } },
    { id: "dop-myagkaya-igrushka-6", price: 300000, img: "/img/products/dop-myagkaya-igrushka-6/1.webp", name: { ru: "Белая зайка в жёлтом платье", en: "White bunny in a yellow dress", ko: "노란 원피스를 입은 흰 토끼 인형" } }
  ];

  var T = {
    ru: { head: "🎁 В этом заказе в подарок:", tara: "🏺 Тара для каждого букета", cry: "💎 Гранулы для свежести цветов", card: "💌 Открытка с вашим текстом (по желанию)",
      toy: "🧸 Мягкая игрушка на выбор", pickToy: "Выберите мягкую игрушку:", req: "обязательно",
      hToy: "Добавьте ещё {x} — и мягкая игрушка в подарок 🧸", top: "👑 Максимум подарков в этом заказе",
      errToy: "🧸 Выберите мягкую игрушку в подарок (блок «Подарки» в корзине).",
      toysH: "🧸 Мягкие игрушки", toysSub: "можно купить отдельно · при заказе от 3 000 000 ₫ — одна в подарок", add: "＋ Добавить", inOrder: "в заказе" },
    en: { head: "🎁 Gifts included in this order:", tara: "🏺 A vase for every bouquet", cry: "💎 Water granules to keep flowers fresh", card: "💌 Greeting card with your text (optional)",
      toy: "🧸 Soft toy of your choice", pickToy: "Choose a soft toy:", req: "required",
      hToy: "Add {x} more — and get a soft toy as a gift 🧸", top: "👑 Maximum gifts in this order",
      errToy: "🧸 Please choose your gift soft toy (Gifts block in the cart).",
      toysH: "🧸 Soft toys", toysSub: "sold separately · one is free with orders from 3 000 000 ₫", add: "＋ Add", inOrder: "in order" },
    ko: { head: "🎁 이 주문에 포함된 선물:", tara: "🏺 모든 꽃다발에 꽃병", cry: "💎 꽃을 싱싱하게 유지하는 수분 젤", card: "💌 원하시는 문구의 카드 (선택)",
      toy: "🧸 원하시는 봉제 인형", pickToy: "봉제 인형을 골라 주세요:", req: "필수",
      hToy: "{x} 더 담으시면 봉제 인형을 선물로 드려요 🧸", top: "👑 이 주문은 최대 선물 구성이에요",
      errToy: "🧸 선물 봉제 인형을 골라 주세요 (장바구니의 선물 블록).",
      toysH: "🧸 봉제 인형", toysSub: "따로 구매 가능 · 3 000 000동 이상 주문 시 1개 선물", add: "＋ 추가", inOrder: "담김" }
  };
  function lang(l) { l = l || window.FLW_LANG || (document.documentElement.getAttribute("lang") || "ru").slice(0, 2); return T[l] ? l : "ru"; }
  function fmt(v) { return window.fmtMoney ? window.fmtMoney(v, "VND") : (String(v).replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " ₫"); }

  /* items: [{id, cats:[...]|cat:"a b", price|price_vnd, qty}] */
  function norm(items) {
    return (items || []).map(function (x) {
      var c = x.cats || String(x.cat || "").split(/\s+/);
      return { id: String(x.slug || x.id || ""), cats: c.filter(Boolean), price: +(x.price_vnd != null ? x.price_vnd : x.price) || 0, qty: +x.qty || 1 };
    });
  }
  function has(it, c) { return it.cats.indexOf(c) >= 0; }
  /* корзина = слаг с «korzin»; комбо «букет в упаковке + корзина» считаем букетом (тара нужна) */
  function isBasket(id) { return /korzin/.test(id) && !/upakov|buket/.test(id); }
  function state(items) {
    var L = norm(items), total = 0, flowers = false, bouquet = false;
    L.forEach(function (it) {
      if (has(it, "addon")) return;               // доп-товары в сумму подарков не входят
      total += it.price * it.qty;
      if (has(it, "r51") || has(it, "r101") || has(it, "mixed")) { flowers = true; if (!isBasket(it.id)) bouquet = true; }
    });
    var tier = !HC && total >= BIG ? "D" : (flowers ? "A" : "");
    return { tier: tier, total: total, flowers: flowers, bouquet: bouquet };
  }
  function gifts(st, l) {
    var t = T[lang(l)], g = [];
    if (st.bouquet) g.push(t.tara);
    if (st.flowers) g.push(t.cry);
    if (st.flowers || st.tier === "D") g.push(t.card);
    if (st.tier === "D") g.push(t.toy);
    return g;
  }
  function hints(st, l) {
    var t = T[lang(l)], h = [];
    if (!st.total || HC) return h;
    if (st.tier === "D") return [t.top];
    var LL = lang(l), web = !/\/tg\//.test(location.pathname);
    var cat = "/catalog-" + (LL === "ko" ? "ko" : LL) + ".html#";
    var B = {
      ru: { set: "Добавить подарочный набор ↓", more: "Выбрать в каталоге →" },
      en: { set: "Add a gift set ↓", more: "Open the catalog →" },
      ko: { set: "선물 세트 추가 ↓", more: "카탈로그 보기 →" }
    }[LL];
    var btn = function (href, txt, scroll) {
      return '<a href="' + href + '"' + (scroll ? ' data-scroll="' + scroll + '"' : '') + ' style="display:inline-block;margin:7px 6px 0 0;background:#c0687a;color:#fff;text-decoration:none;font-weight:700;font-size:12.5px;padding:7px 12px;border-radius:9px">' + txt + '</a>';
    };
    var txt = t.hToy.replace("{x}", fmt(BIG - st.total));
    var onCart = /\/cart\.html$/.test(location.pathname) && document.getElementById("setBox");
    var links = onCart ? btn("#setBox", B.set, "setBox") + btn(cat, B.more) : btn(cat, B.more);
    h.push(web ? txt + '<br>' + links : txt);
    return h;
  }
  /* выбор клиента */
  var SK = "flw_gift_sel";
  function sel() { try { return JSON.parse(localStorage.getItem(SK)) || {}; } catch (_) { return {}; } }
  function setSel(k, v) { var s = sel(); s[k] = v; try { localStorage.setItem(SK, JSON.stringify(s)); } catch (_) {} }
  function byId(list, id) { return list.filter(function (x) { return x.id === id; })[0]; }
  function check(items, l) {
    var st = state(items), t = T[lang(l)], s = sel();
    if (st.tier !== "D") return "";
    if (!byId(TOYS, s.toy)) return t.errToy;
    return "";
  }
  /* текст для заявки (всегда по-русски — для оператора/Финашки/Карты заказов) */
  function orderText(items) {
    var st = state(items), s = sel(), p = [];
    if (st.bouquet) p.push("🏺 тара к каждому букету");
    if (st.flowers) p.push("💎 гранулы");
    if (st.flowers || st.tier === "D") p.push("💌 открытка");
    if (st.tier === "D") { var toy = byId(TOYS, s.toy); p.push("🧸 игрушка: " + (toy ? toy.name.ru : "—")); }
    return p.length ? "🎁 ПОДАРКИ: " + p.join(" · ") : "";
  }
  /* ---- виджет в корзине ---- */
  var CSS = ".fg-box{background:#fff7f9;border:1.5px solid #f3c6d1;border-radius:16px;padding:14px 16px;margin:14px 0;font:14px/1.45 system-ui,-apple-system,sans-serif;color:#1a1a1a}" +
    ".fg-h{font-weight:800;font-size:15px;margin-bottom:6px}.fg-li{padding:2px 0}.fg-q{font-weight:700;margin:12px 0 6px;font-size:13.5px}.fg-q i{color:#c0687a;font-style:normal;font-weight:600;font-size:12px}" +
    ".fg-row{display:flex;gap:8px;overflow-x:auto;-webkit-overflow-scrolling:touch;padding:2px 2px 8px}.fg-ch{flex:0 0 auto;width:92px;border:1.5px solid #f0e0e5;background:#fff;border-radius:12px;padding:6px;cursor:pointer;text-align:center;font-size:11.5px;line-height:1.2;color:#1a1a1a}" +
    ".fg-ch img,.fg-ch .fg-ph{width:78px;height:78px;border-radius:9px;object-fit:cover;display:block;margin:0 auto 4px;background:#fdf2f5}.fg-ph{display:flex!important;align-items:center;justify-content:center;font-size:36px}" +
    ".fg-ch.on{border-color:#c0687a;box-shadow:0 0 0 2px #c0687a inset;background:#fff1f4}.fg-hint{margin-top:10px;padding:8px 11px;border-radius:10px;background:#fff;border:1px dashed #e3a5b4;color:#a8566a;font-weight:600;font-size:13px}";
  function css() { if (document.getElementById("fg-css")) return; var s = document.createElement("style"); s.id = "fg-css"; s.textContent = CSS; document.head.appendChild(s); }
  function chip(o, on, l, kind) {
    var im = o.img ? '<img src="' + o.img + '" alt="" loading="lazy">' : '<span class="fg-ph">' + (kind === "toy" ? "🧸" : "✨") + '</span>';
    return '<button type="button" class="fg-ch' + (on ? " on" : "") + '" data-k="' + kind + '" data-v="' + o.id + '">' + im + o.name[l] + '</button>';
  }
  function render(el, items, l, onChange) {
    if (!el) return; css(); l = lang(l);
    var st = state(items), t = T[l], s = sel(), g = gifts(st, l), h = hints(st, l);
    if (!g.length && !h.length) { el.innerHTML = ""; return; }
    var html = '<div class="fg-box">';
    if (g.length) html += '<div class="fg-h">' + t.head + '</div>' + g.map(function (x) { return '<div class="fg-li">' + x + '</div>'; }).join("");
    if (st.tier === "D") {
      html += '<div class="fg-q">' + t.pickToy + ' <i>· ' + t.req + '</i></div><div class="fg-row">' + TOYS.map(function (o) { return chip(o, s.toy === o.id, l, "toy"); }).join("") + '</div>';
    }
    h.forEach(function (x) { html += '<div class="fg-hint">' + x + '</div>'; });
    el.innerHTML = html + '</div>';
    el.querySelectorAll('[data-scroll]').forEach(function (a) { a.onclick = function (e) { var t2 = document.getElementById(a.dataset.scroll); if (t2) { e.preventDefault(); t2.scrollIntoView({ behavior: 'smooth', block: 'start' }); } }; });
    el.querySelectorAll(".fg-ch").forEach(function (b) {
      b.onclick = function () { setSel("toy", b.dataset.v); render(el, items, l, onChange); if (onChange) onChange(); };
    });
  }
  /* ---- ряд «Мягкие игрушки» (покупка отдельно) ---- */
  function toysRow(el, items, l, onAdd) {
    if (!el) return; css(); l = lang(l); var t = T[l];
    var q = function (id) { var x = (items || []).filter(function (i) { return i.id === id; })[0]; return x ? x.qty : 0; };
    el.innerHTML = '<div class="fg-q" style="font-size:15px;margin-top:16px">' + t.toysH + ' · ' + fmt(300000) + '</div><div style="color:#78716c;font-size:12.5px;margin:-4px 0 8px">' + t.toysSub + '</div><div class="fg-row">' +
      TOYS.map(function (o) { var n = q(o.id); return '<button type="button" class="fg-ch' + (n ? " on" : "") + '" data-toy="' + o.id + '">' + (o.img ? '<img src="' + o.img + '" alt="">' : '<span class="fg-ph">🧸</span>') + o.name[l] + '<br><b style="color:#c0687a">' + (n ? t.inOrder + " (" + n + ")" : t.add) + '</b></button>'; }).join("") + '</div>';
    el.querySelectorAll("[data-toy]").forEach(function (b) { b.onclick = function () { onAdd(byId(TOYS, b.dataset.toy), l); }; });
  }
  /* ---- плашка-подсказка на страницах каталога (над кнопкой корзины) ---- */
  function bubble() {
    if (/\/cart\.html$/.test(location.pathname) || /\/tg\//.test(location.pathname) || !window.Cart) return;
    var st = state(Cart.items()); if (!st.total) return;
    var l = lang(), h = hints(st, l), g = gifts(st, l);
    var b = document.getElementById("fg-bubble");
    if (!b) {
      b = document.createElement("div"); b.id = "fg-bubble";
      b.style.cssText = "position:fixed;right:16px;bottom:74px;z-index:9998;max-width:290px;background:#fff;border:1.5px solid #e3a5b4;border-radius:14px;padding:10px 32px 10px 13px;font:600 13px/1.4 system-ui,-apple-system,sans-serif;color:#a8566a;box-shadow:0 8px 24px rgba(168,86,106,.22);transition:opacity .3s;opacity:0";
      document.body.appendChild(b);
    }
    var head = g.length ? '<div style="color:#1a1a1a;margin-bottom:3px">' + T[l].head + ' ' + g.map(function (x) { return x.split(" ")[0]; }).join(" ") + '</div>' : "";
    b.innerHTML = '<span style="position:absolute;top:4px;right:9px;cursor:pointer;color:#a8a29e;font-size:17px" onclick="this.parentNode.style.display=\'none\'">×</span>' + head + h.join("<br>");
    b.style.display = "block"; requestAnimationFrame(function () { b.style.opacity = "1"; });
    clearTimeout(b._t); b._t = setTimeout(function () { b.style.opacity = "0"; setTimeout(function () { b.style.display = "none"; }, 300); }, 7000);
  }
  document.addEventListener("cart:change", bubble);

  window.FLW_GIFTS = { TOYS: TOYS, BALLOONS: [], BIG: BIG, state: state, gifts: gifts, hints: hints, check: check, orderText: orderText, render: render, toysRow: toysRow, sel: sel, T: T };
})();
