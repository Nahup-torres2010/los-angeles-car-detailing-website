{
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
const usd=n=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(n);
gsap.registerPlugin(ScrollTrigger);

/* ---------- content ---------- */
const SEASONS=[
 {n:'Brake dust',c:'#5d6b72',m:[1,2,3,4,5,6,7,8,9,10,11,12],w:'Stop-and-go traffic grinds hot metal off your brakes. It lands on the wheels and rusts there.',f:'Iron remover, then a soft brush behind each spoke.'},
 {n:'Rain spots',c:'#2b8db6',m:[11,12,1,2,3],w:'The first rain after a dry spell carries dust down with it. Each drop dries into a ring.',f:'Mineral remover, filtered rinse, fresh sealant.'},
 {n:'Jacaranda',c:'#8468b8',m:[5,6],w:'The purple blossoms are pretty until they stick. Sap bakes into the clear coat within days.',f:'A soak to soften the sap, then clay. No scraping.'},
 {n:'Marine layer',c:'#8fb4c1',m:[5,6,7],w:'Morning damp turns dust into paste. Near the beach, it brings salt too.',f:'Foam first, so grit lifts off before a mitt touches it.'},
 {n:'Hard sun',c:'#f2b400',m:[6,7,8,9,10],w:'Months of UV dull the clear coat, starting with the roof and hood.',f:'A light polish, then wax or ceramic to take the hit instead.'},
 {n:'Santa Ana dust and ash',c:'#b0713e',m:[10,11,12,1],w:'Desert wind leaves fine grit. In fire season it leaves ash, which turns harsh when it gets wet.',f:'Blow off and rinse first. Never wipe ash dry.'}];
const STEPS=[
 {at:0,n:'Look',h:'First we look',p:'We walk around the car with you and note every scratch before any water comes out.'},
 {at:.1,n:'Foam',h:'Foam does the lifting',p:'Thick foam sits on the paint and floats the grit loose, so we don’t drag it across the clear coat.'},
 {at:.42,n:'Rinse',h:'Rinse front to back',p:'Filtered water carries the dirt down onto the mat. Wheels get their own bucket and brushes.'},
 {at:.76,n:'Finish',h:'Dry and seal',p:'Soft towels first, then a sealant that keeps water beading for the next few months.'}];
const SIZES=['Coupe or sedan','SUV','Truck or van'];
const SERVICES=[
 {n:'Hand wash',d:'Foam, two-bucket wash, wheels, windows and a quick vacuum.',t:'90 minutes',p:[95,115,135]},
 {n:'Full detail',d:'The wash, plus clay, wax, deep-cleaned seats and carpet, and every vent.',t:'5 hours',p:[285,335,385]},
 {n:'Paint correction',d:'Machine polish that removes swirls and brings back the depth.',t:'1 day',p:[650,775,890]},
 {n:'Ceramic coating',d:'A prep polish, then a hard, slick layer that outlasts wax by years. Needs a garage or carport overnight.',t:'1 long day',p:[1150,1350,1550]}];
const ROUTE=[
 {d:1,a:['Venice','Santa Monica','Mar Vista','Culver City','Playa Vista']},
 {d:2,a:['El Segundo','Manhattan Beach','Torrance','San Pedro','Long Beach']},
 {d:3,a:['Hollywood','Los Feliz','Silver Lake','Echo Park','West Hollywood']},
 {d:4,a:['Studio City','Sherman Oaks','Encino','Burbank','Van Nuys']},
 {d:5,a:['Pasadena','Eagle Rock','Highland Park','Glendale','Alhambra']},
 {d:6,a:['Downtown','Koreatown','Mid-City','Leimert Park','Inglewood']}];
const dayName=d=>new Intl.DateTimeFormat('en-US',{weekday:'long'}).format(new Date(2024,0,7+d));
const month=new Date().getMonth()+1;

/* ---------- smooth scroll ---------- */
let lenis=null;
if(!calm&&matchMedia('(pointer:fine)').matches&&window.Lenis){
  lenis=new Lenis({lerp:.11});
  lenis.on('scroll',ScrollTrigger.update);
  gsap.ticker.add(t=>lenis.raf(t*1000)); gsap.ticker.lagSmoothing(0);
}
// jumps are tweened by GSAP: Lenis drops its own scrollTo if a native scroll ended just before it
let jumpTw=null;
const go=(t,o=-70)=>{
  const y=()=>clamp(typeof t==='number'?t:t.getBoundingClientRect().top+scrollY+o,0,document.documentElement.scrollHeight-innerHeight);
  if(!lenis)return scrollTo({top:y(),behavior:calm?'auto':'smooth'});
  const s={k:0},from=scrollY; jumpTw?.kill();
  jumpTw=gsap.to(s,{k:1,duration:1.1,ease:'power3.inOut',onUpdate:()=>lenis.scrollTo(from+(y()-from)*s.k,{immediate:true,force:true})});
};
for(const x of['wheel','touchstart','keydown'])addEventListener(x,()=>jumpTw?.kill(),{passive:true});
const top_=$('#top'),burger=$('#burger');
const menu=open=>{top_.classList.toggle('open',open);burger.setAttribute('aria-expanded',open);};
burger.onclick=()=>menu(!top_.classList.contains('open'));
addEventListener('keydown',e=>{if(e.key==='Escape'&&top_.classList.contains('open')){menu(false);burger.focus();}});
document.addEventListener('click',e=>{
  if(!e.target.closest('#top'))menu(false);
  const a=e.target.closest('a[href^="#"]'); if(!a||e.metaKey||e.ctrlKey)return;
  const t=$(a.getAttribute('href')); if(!t)return;
  e.preventDefault(); menu(false); go(t,t.id==='wash'||t.id==='hero'?0:t.id==='main'?0:-20);
  t.tabIndex=-1; t.focus({preventScroll:true}); t.style.outline='none';
});
const solid=()=>top_.classList.toggle('solid',scrollY>$('#hero').offsetHeight-90);
addEventListener('scroll',solid,{passive:true}); solid();

/* ---------- hero split ---------- */
const hero=$('#hero'),split=$('#split'),pos={x:50};
const paint=()=>{hero.style.setProperty('--x',pos.x+'%');split.value=Math.round(pos.x);split.setAttribute('aria-valuetext',Math.round(pos.x)+'% washed');};
const to=(x,d=.35)=>gsap.to(pos,{x,duration:calm?0:d,ease:'power3.out',overwrite:true,onUpdate:paint});
split.addEventListener('input',()=>{gsap.killTweensOf(pos);pos.x=+split.value;paint();});
let drag=null;
const at=e=>{const r=hero.getBoundingClientRect();return clamp((e.clientX-r.left)/r.width*100,0,100);};
hero.addEventListener('pointerdown',e=>{if(e.target.closest('a')||e.button)return;drag=e.pointerId;if(e.pointerType==='mouse')to(at(e));});
addEventListener('pointermove',e=>{if(e.pointerId===drag){to(at(e),.2);}});
for(const x of['pointerup','pointercancel'])addEventListener(x,e=>{if(e.pointerId===drag)drag=null;});
hero.addEventListener('click',e=>{if(!e.target.closest('a')&&e.detail)to(at(e));});
if(!calm){pos.x=100;paint();
  Promise.all($$('.pic img').map(i=>i.decode().catch(()=>{}))).then(()=>{ if(drag===null) gsap.fromTo(pos,{x:0},{x:52,duration:1.9,ease:'power3.inOut',onUpdate:paint,delay:.15}); });
}

/* ---------- season calendar ---------- */
$('#months').innerHTML='<span></span><ol>'+[...Array(12)].map((_,i)=>`<li class="${i+1===month?'now':''}">${new Intl.DateTimeFormat('en-US',{month:innerWidth<760?'narrow':'short'}).format(new Date(2024,i,1))}</li>`).join('')+'</ol>';
$('#rows').innerHTML=SEASONS.map((s,k)=>{
  const has=i=>s.m.includes(i);
  const bar=[...Array(12)].map((_,j)=>{const i=j+1;return has(i)?`<i class="${!has(i-1)?'s':''} ${!has(i+1)?'e':''}"></i>`:'<i class="off"></i>';}).join('');
  const names=s.m.length===12?'all year':s.m.map(i=>new Intl.DateTimeFormat('en-US',{month:'long'}).format(new Date(2024,i-1,1))).join(', ');
  return `<button class="row" style="--c:${s.c}" aria-expanded="false" aria-controls="f${k}"><b>${s.n}</b><span class="bar" role="img" aria-label="${names}">${bar}</span></button>
  <div class="fold" id="f${k}"><div><div><p><strong>What it does</strong>${s.w}</p><p><strong>What we do</strong>${s.f}</p></div></div></div>`;}).join('');
const rows=$$('.row');
const openRow=k=>rows.forEach((r,i)=>{const on=i===k&&r.getAttribute('aria-expanded')!=='true';r.setAttribute('aria-expanded',on);$('#f'+i).classList.toggle('open',on);});
rows.forEach((r,i)=>r.onclick=()=>{openRow(i);setTimeout(()=>ScrollTrigger.refresh(),450);});
openRow(Math.max(1,SEASONS.findIndex((s,i)=>i&&s.m.includes(month))));

/* ---------- wash film: Blender frames scrubbed by scroll ---------- */
const N=44,film=$('#film'),ctx=film.getContext('2d'),frames=Array(N);let cur=0;
$('#caps').innerHTML=STEPS.map(s=>`<div><h2>${s.h}</h2><p>${s.p}</p></div>`).join('');
$('#steps').innerHTML=STEPS.map(s=>`<li><button type="button">${s.n}</button></li>`).join('');
const caps=$$('#caps div'),stepBtns=$$('#steps button');
const draw=()=>{ // nearest loaded frame, so a slow phone still shows something
  for(let d=0;d<N;d++)for(const i of[cur-d,cur+d])if(frames[i]?.ok){ctx.drawImage(frames[i],0,0,1200,900);return;} };
const load=i=>new Promise(r=>{if(frames[i])return r();const m=frames[i]=new Image();m.onload=()=>{m.ok=1;if(Math.abs(i-cur)<4)draw();r();};m.onerror=r;m.src=`seq/${String(i).padStart(2,'0')}.webp`;});
const show=t=>{
  cur=Math.round(t*(N-1));draw();
  let k=0;STEPS.forEach((s,i)=>{if(t>=s.at)k=i;const e=STEPS[i+1]?.at??1;stepBtns[i].style.setProperty('--p',clamp((t-s.at)/(e-s.at),0,1));});
  caps.forEach((c,i)=>c.classList.toggle('on',i===k));
  stepBtns.forEach((b,i)=>i===k?b.setAttribute('aria-current','step'):b.removeAttribute('aria-current'));
};
const loadAll=async()=>{for(const st of[8,4,2,1]){const l=[];for(let i=0;i<N;i+=st)l.push(load(i));l.push(load(N-1));await Promise.all(l);}};
new IntersectionObserver((e,o)=>{if(e[0].isIntersecting){o.disconnect();loadAll();}},{rootMargin:'1500px'}).observe($('#wash'));
show(0);
if(calm){const mid=[0,.38,.6,1];stepBtns.forEach((b,i)=>b.onclick=()=>show(mid[i]));}
else{
  const st={t:0};
  const tr=gsap.to(st,{t:1,ease:'none',onUpdate:()=>show(st.t),scrollTrigger:{trigger:'#wash',start:'top top',end:'bottom bottom',scrub:.5}}).scrollTrigger;
  stepBtns.forEach((b,i)=>b.onclick=()=>go(tr.start+(tr.end-tr.start)*(i===3?.97:STEPS[i].at+.03)));
  gsap.fromTo('.beads img',{yPercent:-5},{yPercent:5,ease:'none',scrollTrigger:{trigger:'.beads',scrub:true}});
}

/* ---------- wheel ---------- */
$('#flipbtn').onclick=e=>{const on=$('#flip').classList.toggle('on');e.target.setAttribute('aria-pressed',on);e.target.textContent=on?'Make it dirty again':'Clean this wheel';};

/* ---------- prices, route, booking share one state ---------- */
const F={service:$('#service'),size:$('#size'),area:$('#area'),day:$('#day')};
const opts=a=>a.map((x,i)=>`<option value="${i}">${x}</option>`).join('');
F.service.innerHTML=opts(SERVICES.map(s=>s.n)); F.size.innerHTML=opts(SIZES); F.service.value=1;
F.area.innerHTML=ROUTE.map(r=>`<optgroup label="${dayName(r.d)}">${r.a.map(a=>`<option>${a}</option>`).join('')}</optgroup>`).join('');
$('#sizes').innerHTML=SIZES.map((s,i)=>`<button type="button" data-i="${i}">${s}</button>`).join('');
$('#menuRows').innerHTML=SERVICES.map((s,i)=>`<article class="item"><h3>${s.n}</h3><p class="d">${s.d}</p><p class="t">${s.t}</p><p class="pr" data-p="${i}"></p><button type="button" class="btn" data-s="${i}" aria-label="Choose ${s.n}">Choose</button></article>`).join('');
$('#days').innerHTML=ROUTE.map(r=>`<div class="day ${new Date().getDay()===r.d?'today':''}"><h3>${dayName(r.d)}</h3><ul>${r.a.map(a=>`<li><button type="button" data-a="${a}">${a}</button></li>`).join('')}</ul></div>`).join('');
const fillDays=()=>{
  const r=ROUTE.find(x=>x.a.includes(F.area.value)),d=new Date(),out=[];d.setHours(12,0,0,0);
  while(out.length<5){d.setDate(d.getDate()+1);if(d.getDay()===r.d)out.push(new Intl.DateTimeFormat('en-US',{weekday:'short',month:'short',day:'numeric'}).format(d));}
  if([...F.day.options].map(o=>o.value).join()!==out.join())F.day.innerHTML=out.map(x=>`<option>${x}</option>`).join('');
};
const sync=()=>{
  fillDays(); const s=SERVICES[F.service.value],z=+F.size.value;
  $$('#sizes button').forEach((b,i)=>b.setAttribute('aria-pressed',i===z));
  $$('[data-p]').forEach(p=>p.textContent=usd(SERVICES[p.dataset.p].p[z]));
  $('#sum').textContent=`${s.n} for a ${SIZES[z].replace(/^SUV/,'n SUV').replace(/^[CT]/,c=>c.toLowerCase())} in ${F.area.value}, ${F.day.value}. Allow ${s.t}.`.replace('a n SUV','an SUV');
  $('#total').textContent=usd(s.p[z]);
};
Object.values(F).forEach(f=>f.addEventListener('change',sync)); sync();
$('#sizes').onclick=e=>{const b=e.target.closest('button');if(b){F.size.value=b.dataset.i;F.size.dispatchEvent(new Event('input',{bubbles:true}));sync();}};
const jump=(f,v)=>{f.value=v;f.dispatchEvent(new Event('input',{bubbles:true}));sync();showForm();go($('#book'),-20);f.focus({preventScroll:true});};
$('#menuRows').onclick=e=>{const b=e.target.closest('[data-s]');if(b)jump(F.service,b.dataset.s);};
$('#days').onclick=e=>{const b=e.target.closest('[data-a]');if(b)jump(F.area,b.dataset.a);};
const form=$('#form'),done=$('#done');
const RULE={name:v=>v.trim()?'':'Add your name so we know who to ask for.',phone:v=>v.replace(/\D/g,'').length>9?'':'Add a 10-digit mobile number so we can text you.'};
const check=x=>{const m=RULE[x.id](x.value);x.setAttribute('aria-invalid',!!m);$('#'+x.id+'Err').textContent=m;return !m;};
for(const x of[$('#name'),$('#phone')])x.addEventListener('input',()=>{if(x.dataset.tried)check(x);});
function showForm(){form.hidden=false;done.hidden=true;}
form.addEventListener('submit',e=>{
  e.preventDefault();const n=$('#name'),p=$('#phone');
  n.dataset.tried=p.dataset.tried=1;
  const bad=[n,p].filter(x=>!check(x)); if(bad.length)return bad[0].focus();
  $('#donehead').textContent=`Thanks, ${n.value.trim().split(/\s+/)[0]}. That’s ${F.day.value}.`;
  form.hidden=true;done.hidden=false;done.focus();
});
$('#again').onclick=()=>{showForm();F.service.focus();};
document.fonts?.ready.then(()=>ScrollTrigger.refresh());
}
