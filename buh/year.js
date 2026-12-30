// 🎯 Игра «2027 год: 1 миллиард донгов чистой прибыли» (30.12.2026). Открывается из бухгалтерии: openYearView(api, onHead).
// Все данные и список заданий отдаёт воркер (yr*), после ПИН. Здесь только экран.
(function(){
var css='#v-year{--p:#54264f;--r:#c2416c;--rs:#fbeaf0;--ln:#eadce6;--mu:#7d6b7a;--or:#b45309;color:#2b2230;max-width:760px;margin:0 auto}'
+'#v-year .y-c{background:#fff;border:1px solid var(--ln);border-radius:16px;padding:15px;margin-bottom:12px}'
+'#v-year h2{color:var(--p);margin:0 0 4px;font-size:19px}#v-year .y-mu{color:var(--mu);font-size:13px;line-height:1.4}'
+'#v-year .y-sum{font-size:30px;font-weight:800;color:var(--r);letter-spacing:-.5px;line-height:1.15;margin:6px 0 2px;font-variant-numeric:tabular-nums}'
+'#v-year .y-bar{height:14px;border-radius:8px;background:#f3e6ee;overflow:hidden;position:relative;margin:9px 0 6px}#v-year .y-bar i{display:block;height:100%;background:linear-gradient(90deg,#c2416c,#54264f);border-radius:8px;transition:width .5s}'
+'#v-year .y-bar u{position:absolute;top:0;bottom:0;width:2px;background:#2b2230;opacity:.55}'
+'#v-year svg{display:block;width:100%;margin-top:10px}#v-year svg text{font:600 11px -apple-system,Segoe UI,Roboto,sans-serif;fill:#7d6b7a}#v-year svg .on text{fill:#54264f;font-weight:800}#v-year svg g{cursor:pointer}'
+'#v-year .y-or{background:#fff7ed;border:1px solid #fdba74;color:#9a3412;border-radius:12px;padding:10px 12px;font-size:14px;margin-bottom:10px;line-height:1.4}#v-year .y-or b{cursor:pointer}'
+'#v-year .y-t{display:flex;align-items:flex-start;gap:11px;padding:11px 0;border-bottom:1px solid #f3eaf1}#v-year .y-t:last-child{border-bottom:0}'
+'#v-year .y-k{flex:0 0 30px;width:30px;height:30px;border-radius:9px;border:2px solid #cdb3c6;background:#fff;padding:0;font-size:18px;font-weight:800;line-height:1;color:#fff}#v-year .y-t.dn .y-k{background:#16803c;border-color:#16803c}'
+'#v-year .y-x{flex:1;min-width:0;padding-top:4px;line-height:1.38;font-size:16px;overflow-wrap:anywhere}#v-year .y-t.dn .y-x{color:#8b7f89;text-decoration:line-through}#v-year .y-t.sk .y-x{color:#a79ba5}#v-year .y-x small{display:block;color:var(--or);font-size:12px;margin-top:2px;text-decoration:none}'
+'#v-year .y-m{flex:0 0 auto;border:0;background:none;color:var(--mu);font-size:13px;padding:7px 2px;text-decoration:underline;text-underline-offset:3px}'
+'#v-year .y-w{font-weight:800;color:var(--p);margin:14px 0 0;font-size:15px}#v-year .y-w:first-child{margin-top:0}'
+'#v-year .y-nav{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}#v-year .y-nav button{border:0;background:var(--rs);color:var(--p);border-radius:11px;width:46px;height:42px;font-size:22px;font-weight:700}#v-year .y-nav div{text-align:center;font-weight:800;font-size:17px}#v-year .y-nav small{display:block;font-weight:600;color:var(--r);font-size:13px}'
+'#v-year .y-b{display:block;width:100%;border:0;border-radius:13px;padding:13px;font-size:16px;font-weight:700;background:var(--rs);color:var(--p);margin-top:10px}#v-year .y-b.p{background:var(--r);color:#fff}#v-year .y-b:disabled{opacity:.5}'
+'#v-year .y-h{display:flex;justify-content:space-between;align-items:center;gap:10px;font-weight:800;color:var(--p);cursor:pointer}#v-year .y-h span{color:var(--mu);font-weight:600;font-size:14px;text-align:right}'
+'#v-year .y-2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px}#v-year .y-2 input,#v-year .y-2 select{min-width:0;padding:12px 9px}#v-year .y-r{display:flex;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid #f3eaf1;font-size:14px;line-height:1.35}#v-year .y-r:last-child{border-bottom:0}'
+'#v-year .y-tag{display:inline-block;border-radius:8px;padding:2px 9px;font-size:12px;font-weight:700;background:#f3e6ee;color:var(--p)}#v-year .y-tag.g{background:#fdf0c4;color:#7a5200}#v-year .y-tag.ok{background:#dcf3e4;color:#14612f}'
+'#v-year .y-er{color:#b91c1c;font-size:14px;min-height:18px;margin-top:6px}#v-year button:focus-visible{outline:3px solid #c2416c66}@media(prefers-reduced-motion:reduce){#v-year *{transition:none!important}}';
var A=null,HEAD=null,S=null,DAY='',LV=null,OPEN={},BUSY=false,TRY={};
var WD=['воскресенье','понедельник','вторник','среда','четверг','пятница','суббота'],MG=['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'],MN=['Январь','Февраль','Март','Апрель','Май','Июнь','Июль','Август','Сентябрь','Октябрь','Ноябрь','Декабрь'];
var WHO={o:'Олег',m:'Мама',h:'Хошимин, отмечает мама'};
function E(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function N(v){ v=Math.round(Number(v)||0); return (v<0?'−':'')+String(Math.abs(v)).replace(/\B(?=(\d{3})+(?!\d))/g,'\u00a0'); }
function ML(v){ v=(Number(v)||0)/1e6; return (v<0?'−':'')+Math.abs(v).toFixed(1).replace('.',',').replace(',0','')+'\u00a0млн\u00a0₫'; }
function D(d){ var p=d.split('-'); return +p[2]+' '+MG[+p[1]-1]; }
function DS(d){ var p=d.split('-'); return p[2]+'.'+p[1]; }
function wd(d){ return WD[new Date(d+'T00:00:00Z').getUTCDay()]; }
function add(d,n){ var x=new Date(d+'T00:00:00Z'); x.setUTCDate(x.getUTCDate()+n); return x.toISOString().slice(0,10); }
function el(id){ return document.getElementById(id); }
function uid(){ return Date.now().toString(36)+Math.random().toString(36).slice(2,8); }
function say(m){ if(window.toast) window.toast(m); }
function pct(v){ var x=v*100; return (x>0&&x<10?x.toFixed(1).replace('.',','):Math.round(x))+'%'; }

function climb(){
  var m=S.money,W=340,H=150,b0=H-20,cp=0,cf=0,tot=0,s='<svg viewBox="0 0 '+W+' '+(H+4)+'" role="img" aria-label="Подъём к миллиарду по месяцам">';
  S.levels.forEach(function(l){ tot+=l.plan; }); var top=16,sc=(b0-top)/tot,cur=S.today.slice(0,7);
  var gy=b0-1e9*sc; s+='<line x1="0" x2="'+W+'" y1="'+gy+'" y2="'+gy+'" stroke="#c2416c" stroke-width="1.5" stroke-dasharray="4 4"/><text x="0" y="'+(gy-5)+'" style="fill:#a82f58;font-weight:800">1 миллиард</text>';
  S.levels.forEach(function(l,i){ cp+=l.plan; cf+=l.own; var x=i*28.4+1,w=25,h=cp*sc,k='2027-'+(i<9?'0':'')+(i+1),past=k<=cur&&S.started,fh=past?Math.max(0,Math.min(cf*sc,h)):0;
    s+='<g class="'+(k===cur?'on':'')+'" data-a="lv" data-i="'+i+'"><rect x="'+x+'" y="'+top+'" width="'+w+'" height="'+(b0-top)+'" fill="transparent"/><rect x="'+x+'" y="'+(b0-h)+'" width="'+w+'" height="'+h+'" rx="4" fill="#f3e6ee"/>'
      +(fh?'<rect x="'+x+'" y="'+(b0-fh)+'" width="'+w+'" height="'+fh+'" rx="'+Math.min(4,fh/2)+'" fill="'+(l.gold?'#d9a520':'#c2416c')+'"/>':'')
      +'<text x="'+(x+w/2)+'" y="'+(H-4)+'" text-anchor="middle">'+(i+1)+'</text>'+(l.pass?'<text x="'+(x+w/2)+'" y="'+(b0-6)+'" text-anchor="middle" style="fill:'+(fh>18?'#fff':'#14612f')+';font-weight:800">✓</text>':'')+'</g>'; });
  return s+'</svg>'; }

function task(t,late){
  var st=S.started?t.st:(TRY[t.id]||''),c=st==='done'?' dn':st==='skip'?' sk':'';
  var note=late?'с '+D(t.day):(t.own?'своё задание':''); if(st==='done'&&t.dd&&t.dd!==t.day&&t.day===S.day) note='сделано '+D(t.dd);
  return '<div class="y-t'+c+'"><button class="y-k" data-a="mk" data-id="'+E(t.id)+'" data-st="'+(st==='done'?'':'done')+'" aria-label="'+(st==='done'?'Отменить':'Выполнено')+'" aria-pressed="'+(st==='done')+'">'+(st==='done'?'✓':'')+'</button>'
    +'<div class="y-x">'+E(t.x)+(note?'<small>'+note+'</small>':'')+(st==='skip'?'<small>неактуально, не считается</small>':'')+'</div>'
    +(st==='done'?'<button class="y-m" data-a="mk" data-id="'+E(t.id)+'" data-st="">отменить</button>':st==='skip'?'<button class="y-m" data-a="mk" data-id="'+E(t.id)+'" data-st="">вернуть</button>':'<button class="y-m" data-a="mk" data-id="'+E(t.id)+'" data-st="skip">неактуально</button>')+'</div>'; }
function groups(L,late){ return ['o','m','h'].map(function(w){ var q=L.filter(function(t){ return t.w===w; }); return q.length?'<div class="y-w">'+WHO[w]+'</div>'+q.map(function(t){ return task(t,late); }).join(''):''; }).join(''); }
function sect(k,t,r,body){ return '<div class="y-c"><div class="y-h" data-a="tg" data-k="'+k+'">'+t+'<span>'+(r||'')+' '+(OPEN[k]?'▴':'▾')+'</span></div>'+(OPEN[k]?'<div style="margin-top:10px">'+body()+'</div>':'')+'</div>'; }

function draw(){
  var v=el('v-year'); if(!v||!S) return; var m=S.money,p=Math.max(0,Math.min(1,m.sum/m.goal)),ci=S.started?+S.today.slice(5,7)-1:0,li=LV==null?ci:LV,l=S.levels[li],h='';
  h+='<button class="back" data-a="back">‹ Назад</button><div class="y-c"><h2>2027 год: 1 миллиард донгов чистой прибыли</h2>'
    +'<div class="y-sum">'+N(m.sum)+' ₫</div><div class="y-bar"><i style="width:'+(p*100)+'%"></i>'+(S.started?'<u style="left:'+Math.min(99.5,m.plan/m.goal*100)+'%"></u>':'')+'</div>'
    +'<div class="y-mu"><b style="color:var(--r)">'+pct(p)+'</b> пути. '+(S.started?'По плану к сегодня '+ML(m.plan)+'. '+(m.sum>=m.plan?'Идём впереди на '+ML(m.sum-m.plan)+'.':'Отстаём на '+ML(m.plan-m.sum)+'.'):'<b>Старт 5 января 2027.</b> Заказы считаются с 1 января.')+'</div>'+climb()
    +'<div class="y-mu" style="margin-top:6px">Прибыль из таблицы «Финансы» после рекламы, от Хошимина половина. '+(m.at?'Обновлено '+DS(new Date(Date.parse(m.at)+7*36e5).toISOString().slice(0,10))+' в '+new Date(Date.parse(m.at)+7*36e5).toISOString().slice(11,16)+'.':'')+' <a href="#" data-a="mon">Обновить</a></div></div>';
  if(!S.started) h+='<div class="y-or" style="background:var(--rs);border-color:#eab8ca;color:var(--p)">Пробный режим: галочки можно пощёлкать, до 5 января они не сохраняются.</div>';
  if(m.miss.length) h+='<div class="y-or"><b data-a="tg" data-k="miss">🟠 Не посчитано заказов: '+m.miss.length+' '+(OPEN.miss?'▴':'▾')+'</b><br>В «Финансах» не вписана сумма или закуп.'+(OPEN.miss?m.miss.map(function(q){ return '<div style="margin-top:7px"><b>'+DS(q.d)+(q.c==='hc'?', Хошимин':'')+'</b>: '+E(q.w)+'<br>нет: '+E(q.no)+'</div>'; }).join(''):'')+'</div>';
  if(m.igLate) h+='<div class="y-or"><b data-a="ig">🟠 Расход Instagram не вписан с '+D(m.igNext)+'</b><br>Пока его нет, прибыль показана чуть больше настоящей. Нажмите, чтобы вписать.</div>';
  // уровень
  var lp=l.total?l.done/l.total:0;
  h+='<div class="y-c"><div class="row"><span class="y-tag">Уровень '+(li+1)+' из 12</span>'+(l.gold?'<span class="y-tag g">🏆 золотой</span>':l.pass?'<span class="y-tag ok">✓ пройден</span>':l.closed?'<span class="y-tag">не пройден</span>':li===ci?'':'<span class="y-mu">впереди</span>')+'</div>'
    +'<h2 style="margin-top:8px">'+MN[li]+': '+E(l.t)+'</h2><div class="y-mu">Главный бой: <b>'+E(l.b)+'</b></div>'
    +'<div class="y-bar"><i style="width:'+(lp*100)+'%"></i><u style="left:80%"></u></div><div class="y-mu">Сделано <b>'+l.done+' из '+l.total+'</b>. Уровень пройден с 80%'+(l.pass?'.':', осталось '+Math.max(0,Math.ceil(l.total*.8-1e-9)-l.done)+'.')+'</div>'
    +'<div class="y-mu" style="margin-top:4px">Для золота ещё прибыль месяца: <b>'+ML(l.own)+'</b> из '+ML(l.plan)+'</div>'
    +prize(String(li),l.prize,'Приз за уровень','Придумайте приз за этот уровень')
    +(LV!=null&&LV!==ci?'<button class="y-b" data-a="lv" data-i="'+ci+'">К текущему уровню</button>':'')+'</div>';
  // день
  var act=S.list.filter(function(t){ return (S.started?t.st:TRY[t.id])!=='skip'; }),dn=act.filter(function(t){ return (S.started?t.st:TRY[t.id])==='done'; }).length,isT=S.day===S.today;
  h+='<div class="y-c" id="y-day"><div class="y-nav"><button data-a="day" data-n="-1" aria-label="Предыдущий день"'+(S.day<=S.start?' disabled style="opacity:.35"':'')+'>‹</button><div>'+D(S.day)+', '+wd(S.day)+'<small>'+(isT?'сегодня':S.day===S.start&&!S.started?'первый день':'<a href="#" data-a="day" data-n="0">к сегодня</a>')+(act.length?' · '+dn+' из '+act.length:'')+'</small></div><button data-a="day" data-n="1" aria-label="Следующий день"'+(S.day>='2027-12-31'?' disabled style="opacity:.35"':'')+'>›</button></div>';
  if(S.tet) h+='<p class="center">🎋 Тет. Отдыхаем, заданий нет.</p>'; else if(!S.list.length) h+='<p class="center y-mu">На этот день заданий нет.</p>';
  h+=groups(S.list,false);
  if(act.length&&dn===act.length) h+='<p class="center" style="font-weight:800;color:#14612f;margin:14px 0 4px">День закрыт 🔥</p>';
  if(S.carry.length) h+='<div class="y-w" style="color:var(--or)">↪ Перенесено с прошлых дней</div>'+S.carry.map(function(t){ return task(t,true); }).join('');
  if(S.extra.length) h+='<div class="y-w" style="color:#14612f">Сделано в этот день из прошлых</div>'+S.extra.map(function(t){ return task(t,true); }).join('');
  h+=OPEN.own?'<div style="margin-top:14px"><label>Своё задание</label><input id="y-ox" maxlength="200" placeholder="Что сделать"><div class="y-2"><div><label>Кому</label><select id="y-ow"><option value="o">Олег</option><option value="m">Мама</option><option value="h">Хошимин</option></select></div><div><label>На какой день</label><input id="y-od" type="date" min="2027-01-05" max="2027-12-31" value="'+S.day+'"></div></div><div class="y-er" id="y-oe"></div><button class="y-b p" data-a="osave">Добавить</button><button class="y-b" data-a="tg" data-k="own">Отмена</button></div>':'<button class="y-b" data-a="tg" data-k="own">+ Добавить своё задание</button>';
  h+='</div>';
  h+=sect('debt','📂 Долги',S.debt.length?String(S.debt.length):'нет',function(){ return S.debt.length?'<div class="y-mu">Не сделано больше трёх дней назад. Нажмёте галочку, и задание встанет в сегодняшний день как выполненное.</div>'+S.debt.slice().reverse().slice(0,60).map(function(t){ return task(t,true); }).join(''):'<div class="y-mu">Долгов нет.</div>'; });
  h+='<div id="y-igb">'+sect('ig','📸 Расход Instagram',m.ig.length?'вписан по '+D(m.ig[0].z):'не вписан',function(){ var z=add(S.today<'2027-01-01'?'2027-01-05':S.today,-1); if(z<m.igNext) z=m.igNext;
    return '<div class="y-mu">Раз в неделю: даты и суммы из приложения Instagram.</div><div class="y-2"><div><label>С какого дня</label><input id="y-ia" type="date" value="'+m.igNext+'"></div><div><label>По какой день</label><input id="y-iz" type="date" value="'+z+'"></div><div><label>Нячанг, ₫</label><input id="y-in" class="num" type="text" inputmode="numeric" placeholder="0"></div><div><label>Хошимин, ₫</label><input id="y-ih" class="num" type="text" inputmode="numeric" placeholder="0"></div></div><div class="y-er" id="y-ie"></div><button class="y-b p" data-a="isave">Записать</button>'
      +m.ig.slice(0,20).map(function(q){ return '<div class="y-r"><span>'+DS(q.a)+' – '+DS(q.z)+'<br><span class="y-mu">Нячанг '+N(q.nt)+' ₫, Хошимин '+N(q.hc)+' ₫</span></span><button class="y-m" data-a="idel" data-id="'+E(q.id)+'">удалить</button></div>'; }).join(''); })+'</div>';
  h+=sect('main','🏆 Главный приз',S.mainPrize?'придуман':'не придуман',function(){ return '<div class="y-mu">За 1 000 000 000 ₫.</div>'+prize('main',S.mainPrize,'Главный приз','Придумайте главный приз года'); });
  h+=sect('lvs','🪜 Все уровни','пройдено '+S.levels.filter(function(x){ return x.pass; }).length+' из 12',function(){ return S.levels.map(function(x,i){ return '<div class="y-r" data-a="lv" data-i="'+i+'" style="cursor:pointer"><span><b>'+(i+1)+'. '+MN[i]+'</b> '+(x.gold?'🏆':x.pass?'✓':'')+'<br><span class="y-mu">'+E(x.b)+'</span></span><span style="text-align:right;white-space:nowrap">'+x.done+' / '+x.total+'<br><span class="y-mu">'+ML(x.own)+' из '+ML(x.plan)+'</span></span></div>'; }).join(''); });
  h+=sect('log','🕘 История','',function(){ return S.log.length?'<div class="y-mu">Нажали случайно: «откатить» вернёт как было.</div>'+S.log.map(function(q){ var a=q.st==='done'?'✅ выполнено':q.st==='skip'?'🚫 неактуально':'↩️ отменено'; return '<div class="y-r"><span><b>'+DS(q.d)+' '+q.t+'</b> '+a+(q.who?' · '+E(q.who):'')+'<br><span class="y-mu">'+E(q.x)+'</span></span><button class="y-m" data-a="mk" data-id="'+E(q.tid)+'" data-st="'+E(q.was||'')+'">откатить</button></div>'; }).join(''):'<div class="y-mu">Пока пусто.</div>'; });
  v.innerHTML=h; if(HEAD) HEAD({ok:true,sum:m.sum,goal:m.goal,started:S.started,miss:m.miss.length}); }
function prize(k,x,t,ask){ var o='pz'+k; if(OPEN[o]) return '<div style="margin-top:12px"><label>'+t+'</label><input id="y-pz" maxlength="200" value="'+E(x)+'" placeholder="Например, что хочется больше всего"><button class="y-b p" data-a="psave" data-m="'+k+'">Сохранить</button><button class="y-b" data-a="tg" data-k="'+o+'">Отмена</button></div>';
  return x?'<div style="margin-top:12px;background:#fdf8e7;border-radius:12px;padding:10px 12px"><span class="y-mu">🎁 '+t+'</span><br><b>'+E(x)+'</b> <button class="y-m" data-a="tg" data-k="'+o+'">изменить</button></div>':'<button class="y-b" data-a="tg" data-k="'+o+'">🎁 '+ask+'</button>'; }

async function call(a,q,err){ if(BUSY) return false; BUSY=true; try{ var r=await A(a,Object.assign({day:DAY},q||{})); if(!r||!r.ok){ var t=(r&&r.error)||'Не получилось, попробуйте ещё раз'; if(/Неизвестное действие/.test(t)) t='Сервер ещё не обновлён: нужно выложить новый воркер'; if(err&&el(err)) el(err).textContent=t; else say(t); return false; } S=r; DAY=r.day; return true; } finally{ BUSY=false; } }
async function money(tries){ var r=await A('yrMoney',{day:DAY}); if(!r||!r.ok||!el('v-year')||BUSY) return; var ed=document.activeElement&&/^y-/.test(document.activeElement.id||''); if(ed){ S.money=r.money; return; } if(r.day===DAY){ S=r; draw(); } if(tries>0&&r.refresh&&(r.refresh.wait||r.refresh.more)) setTimeout(function(){ money(tries-1); },6000); else if(r.refresh&&r.refresh.ok===false) say('Таблица «Финансы» не ответила, показаны прошлые цифры'); }
async function click(ev){
  var b=ev.target.closest('[data-a]'); if(!b||b.disabled) return; var a=b.getAttribute('data-a'); if(b.tagName==='A') ev.preventDefault();
  if(a==='back'){ window.go('main'); return; }
  if(a==='tg'){ var k=b.getAttribute('data-k'); OPEN[k]=!OPEN[k]; draw(); return; }
  if(a==='ig'){ OPEN.ig=true; draw(); el('y-igb').scrollIntoView({behavior:'smooth'}); return; }
  if(a==='lv'){ LV=+b.getAttribute('data-i'); draw(); return; }
  if(a==='mon'){ say('Обновляю'); money(3); return; }
  if(a==='day'){ var n=+b.getAttribute('data-n'); DAY=n?add(S.day,n):(S.today<S.start?S.start:S.today); if(await call('yrState')) draw(); return; }
  if(a==='mk'){ var id=b.getAttribute('data-id'),st=b.getAttribute('data-st'); if(!S.started){ TRY[id]=st; draw(); return; }
    var t=S.list.concat(S.carry,S.debt,S.extra).filter(function(x){ return x.id===id; })[0],was=t&&t.st,L0=S.levels.map(function(x){ return x.pass; }); if(BUSY) return; if(t){ t.st=st; draw(); }
    if(await call('yrMark',{id:id,st:st})){ draw(); var up=S.levels.filter(function(x,i){ return x.pass&&!L0[i]; })[0]; if(up) say('🎉 Уровень '+(up.i+1)+' пройден!'+(up.prize?' Приз: '+up.prize:'')); } else { if(t) t.st=was; draw(); } return; }
  if(a==='osave'){ var x=el('y-ox').value.trim(); if(!S.started){ el('y-oe').textContent='Свои задания можно добавлять с 5 января'; return; } b.disabled=true; if(await call('yrOwnAdd',{x:x,w:el('y-ow').value,tday:el('y-od').value,uid:uid()},'y-oe')){ OPEN.own=false; draw(); say('Добавлено'); } else b.disabled=false; return; }
  if(a==='psave'){ var m=b.getAttribute('data-m'); b.disabled=true; if(await call('yrPrize',{m:m,x:el('y-pz').value})){ OPEN['pz'+m]=false; draw(); say('Приз сохранён'); } else b.disabled=false; return; }
  if(a==='isave'){ var g=function(i){ return Number(String(el(i).value).replace(/\D/g,''))||0; }; b.disabled=true; if(await call('yrIg',{a:el('y-ia').value,z:el('y-iz').value,nt:g('y-in'),hc:g('y-ih'),uid:uid()},'y-ie')){ draw(); say('Записано'); } else b.disabled=false; return; }
  if(a==='idel'){ if(b.textContent!=='точно?'){ b.textContent='точно?'; return; } if(await call('yrIg',{del:b.getAttribute('data-id')})) draw(); }
}
window.openYearView=async function(api,onHead){
  A=function(a,q){ return api(a,q); }; HEAD=onHead;
  if(!el('y-css')){ var s=document.createElement('style'); s.id='y-css'; s.textContent=css; document.head.appendChild(s); }
  var v=el('v-year'); if(!v){ v=document.createElement('div'); v.id='v-year'; v.className='hidden'; document.body.appendChild(v); v.addEventListener('click',click); }
  if(window.VIEWS.indexOf('year')<0) window.VIEWS.push('year');
  DAY=''; LV=null; if(window.loader) window.loader(true); var ok=await call('yrState'); if(window.loader) window.loader(false); if(!ok) return;
  draw(); window.go('year'); money(3);
};
})();
