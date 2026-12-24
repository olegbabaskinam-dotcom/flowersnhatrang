/* 24.12.2026: зона доставки Хошимина. Центр — цветочный рынок Hồ Thị Kỷ, радиус ~9 км по прямой
   (Grab-машина примерно до 150–200 тыс. ₫), без окраин. Одна цена — 150 000 ₫. Нажатие на карту = проверка адреса. */
(function(){
  var P=[[10.80594,106.60654],[10.80868,106.60678],[10.81837,106.61396],[10.81983,106.61596],[10.819,106.62029],[10.82063,106.62384],[10.82495,106.62751],[10.83401,106.63202],[10.84154,106.64696],[10.8458,106.66255],[10.84697,106.6746],[10.84615,106.68836],[10.84509,106.68917],[10.8386,106.68939],[10.83262,106.69217],[10.83187,106.69419],[10.83238,106.69598],[10.83534,106.69967],[10.83942,106.70262],[10.83435,106.70855],[10.82401,106.71095],[10.82092,106.71658],[10.82197,106.72485],[10.82439,106.72911],[10.82663,106.73104],[10.81722,106.74023],[10.8057,106.74821],[10.793,106.75409],[10.7795,106.75769],[10.76558,106.7589],[10.75167,106.75768],[10.73816,106.75408],[10.72546,106.7482],[10.71095,106.73759],[10.7002,106.72558],[10.70552,106.72435],[10.71044,106.72519],[10.71779,106.7218],[10.71998,106.71217],[10.71917,106.70837],[10.72318,106.70687],[10.72456,106.70484],[10.72479,106.68993],[10.7307,106.6902],[10.73486,106.69349],[10.7372,106.69375],[10.74027,106.69116],[10.73951,106.68554],[10.73813,106.68351],[10.7342,106.68227],[10.73474,106.67657],[10.73603,106.67322],[10.73201,106.66706],[10.73347,106.6632],[10.73044,106.65002],[10.72704,106.6427],[10.69959,106.62846],[10.70664,106.61987],[10.71448,106.61257],[10.71616,106.61732],[10.71789,106.61872],[10.74131,106.62185],[10.74381,106.62107],[10.74686,106.62345],[10.75742,106.62472],[10.77729,106.62071],[10.78959,106.61634],[10.80437,106.60866]];
  var T={
    ru:{hint:'Нажмите на карту — проверим, входит ли ваш адрес в зону доставки',yes:'✅ Доставляем сюда — 150 000 ₫',no:'❌ Сюда не доставляем',
      in_:'<b>Доставляем:</b> районы (Quận) 1, 3, 4, 5, 6, 10, 11, Phú Nhuận, Tân Bình, Tân Phú, большая часть Bình Thạnh, 7 (включая Phú Mỹ Hưng) и 8, ближняя часть Gò Vấp, а также Thảo Điền, An Phú и Thủ Thiêm.',
      out:'<b>Не доставляем:</b> окраины и пригороды — Quận 12, Bình Tân, Quận 9, Thủ Đức, Nhà Bè, Bình Chánh, Hóc Môn, Củ Chi, Cần Giờ.'},
    en:{hint:'Tap the map to check whether your address is in the delivery zone',yes:'✅ We deliver here — 150,000 ₫',no:'❌ We don’t deliver here',
      in_:'<b>We deliver to:</b> Districts 1, 3, 4, 5, 6, 10, 11, Phú Nhuận, Tân Bình, Tân Phú, most of Bình Thạnh, District 7 (including Phú Mỹ Hưng) and District 8, the near part of Gò Vấp, plus Thảo Điền, An Phú and Thủ Thiêm.',
      out:'<b>We don’t deliver to:</b> the outskirts — District 12, Bình Tân, District 9, Thủ Đức, Nhà Bè, Bình Chánh, Hóc Môn, Củ Chi, Cần Giờ.'},
    ko:{hint:'지도를 눌러 배달 가능 지역인지 확인하세요',yes:'✅ 배달 가능 — 150,000동',no:'❌ 배달 불가 지역',
      in_:'<b>배달 가능:</b> 1, 3, 4, 5, 6, 10, 11군, 푸뉴언, 떤빈, 떤푸, 빈탄·7군(푸미흥 포함)·8군 대부분, 고법 가까운 지역, 타오디엔, 안푸, 투티엠.',
      out:'<b>배달 불가:</b> 외곽 지역 — 12군, 빈떤, 9군, 투득, 냐베, 빈짠, 혹몬, 꾸찌, 껀저.'}};
  function L(){var l=(window.FLW_LANG||document.documentElement.lang||'ru').slice(0,2);return T[l]?l:'ru';}
  function inside(a,o){var c=false;for(var i=0,j=P.length-1;i<P.length;j=i++){if(((P[i][1]>o)!==(P[j][1]>o))&&(a<(P[j][0]-P[i][0])*(o-P[i][1])/(P[j][1]-P[i][1])+P[i][0]))c=!c;}return c;}
  window.HC_ZONE={poly:P,inside:inside};
  function lib(cb){
    if(window.L&&window.L.map)return cb();
    var B='https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.';
    var c=document.createElement('link');c.rel='stylesheet';c.href=B+'css';c.crossOrigin='anonymous';c.integrity='sha512-h9FcoyWjHcOcmEVkxOfTLnmZFWIH0iZhZT1H2TbOq55xssQGEJHEaIm+PgoUaZbRvQTNTluNOEfb1ZRy6D3BOw==';document.head.appendChild(c);
    var s=document.createElement('script');s.src=B+'js';s.crossOrigin='anonymous';s.integrity='sha512-puJW3E/qXDqYp9IfhAI54BJEaWIfloJ7JWs7OeD5i6ruC9JZL1gERT1wjtwXFlh7CjE7ZJ+/vcRZRkIYIb6p4g==';s.onload=cb;document.head.appendChild(s);
  }
  function text(el){var t=T[L()];
    el.querySelector('.hz-h').textContent=t.hint;
    el.querySelector('.hz-t').innerHTML='<p style="margin:0 0 6px">'+t.in_+'</p><p style="margin:0">'+t.out+'</p>';}
  function draw(el){lib(function(){
    var F=window.L,m=F.map(el.querySelector('.hz-m'),{scrollWheelZoom:false,zoomSnap:.25,attributionControl:true});
    F.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap'}).addTo(m);
    var g=F.polygon(P,{color:'#a94f63',weight:3,fillColor:'#2ea05a',fillOpacity:.18}).addTo(m);
    m.fitBounds(g.getBounds(),{padding:[8,8]});
    m.on('click',function(e){var t=T[L()];F.popup().setLatLng(e.latlng).setContent('<b>'+(inside(e.latlng.lat,e.latlng.lng)?t.yes:t.no)+'</b>').openOn(m);});
    if(window.ResizeObserver)new ResizeObserver(function(){m.invalidateSize();if(!el._fit&&el.offsetWidth){el._fit=1;m.fitBounds(g.getBounds(),{padding:[8,8]});}}).observe(el);
  });}
  function init(){[].forEach.call(document.querySelectorAll('.hcZone'),function(el){
    el.innerHTML='<div class="hz-h" style="text-align:center;font-size:13px;color:#78716c;margin-bottom:8px"></div><div class="hz-m" style="height:clamp(300px,60vw,420px);border-radius:20px;border:1px solid #f0e0e5;overflow:hidden;position:relative;z-index:0;background:#f5f5f4"></div><div class="hz-t" style="font-size:14px;line-height:1.5;color:#57534e;margin-top:12px;text-align:left"></div>';
    text(el);setTimeout(function(){text(el);},700);
    if('IntersectionObserver' in window){var io=new IntersectionObserver(function(r){if(r.some(function(x){return x.isIntersecting;})){io.disconnect();draw(el);}},{rootMargin:'400px'});io.observe(el);}else draw(el);
  });
    document.addEventListener('click',function(){setTimeout(function(){[].forEach.call(document.querySelectorAll('.hcZone'),text);},150);});}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
