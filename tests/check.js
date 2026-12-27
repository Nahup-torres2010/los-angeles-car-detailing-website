const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const R=[];
await Promise.all([[1440,900],[1024,768],[768,1024],[390,844],[360,740]].map(async([w,h])=>{
 const c=await b.newContext({viewport:{width:w,height:h},hasTouch:w<900,isMobile:w<900});const p=await c.newPage();const er=[];p.on('pageerror',e=>er.push(e.message));
 const t=`${w}`,ok=(n,v)=>R.push(`${v?'PASS':'FAIL'} ${t} ${n}`);
 await p.goto('http://localhost:8123/');await p.waitForTimeout(2600);
 await p.screenshot({path:`tests/shots/x${w}-hero.png`});
 await p.focus('#split');const v0=+await p.inputValue('#split');for(let i=0;i<10;i++)await p.keyboard.press('ArrowRight');ok('slider 10 keys',+await p.inputValue('#split')===v0+10);
 if(w<=1020){await p.click('#burger');await p.waitForTimeout(350);ok('menu opens',await p.isVisible('#menu a'));if(w==390)await p.screenshot({path:'tests/shots/x390-menu.png'});await p.keyboard.press('Escape');}
 for(const k of[.12,.5,.95]){await p.evaluate(k=>{const e=document.querySelector('#wash');scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*k)},k);await p.waitForTimeout(1300);await p.screenshot({path:`tests/shots/x${w}-w${k*100}.png`});}
 await p.evaluate(()=>document.querySelector('#sizes').scrollIntoView({block:'center'}));await p.waitForTimeout(500);
 await p.click('#sizes button:nth-child(2)');ok('size to form',await p.inputValue('#size')==='1'&&(await p.textContent('[data-p="0"]'))==='$115');
 await p.click('[data-a="Pasadena"]');await p.waitForTimeout(1500);ok('area to form',await p.inputValue('#area')==='Pasadena'&&/^Fri/.test(await p.inputValue('#day')));
 const inView=await p.evaluate(()=>{const r=document.querySelector('#book h2').getBoundingClientRect();return r.top>40&&r.top<innerHeight});ok('scrolled to booking',inView);
 ok('day text fits',await p.evaluate(()=>[...document.querySelectorAll('select')].every(s=>{const x=document.createElement('canvas').getContext('2d');const g=getComputedStyle(s);x.font=g.font;return x.measureText(s.selectedOptions[0].text).width<=s.clientWidth-parseFloat(g.paddingLeft)-parseFloat(g.paddingRight)})));
 await p.click('#form button');ok('both errors',await p.textContent('#nameErr')&&await p.textContent('#phoneErr'));await p.screenshot({path:`tests/shots/x${w}-err.png`});
 await p.fill('#name','Alex Rivera');ok('error clears',!(await p.textContent('#nameErr')));await p.fill('#phone','2135550100');await p.click('#form button');await p.waitForTimeout(300);ok('success',await p.isVisible('#done'));await p.screenshot({path:`tests/shots/x${w}-done.png`});
 await p.evaluate(()=>scrollTo(0,1e6));await p.waitForTimeout(900);ok('header solid at end',await p.evaluate(()=>document.querySelector('#top').classList.contains('solid')));
 ok('no overflow',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));ok('no js errors '+er.join(),!er.length);await c.close();}));
const c=await b.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});const p=await c.newPage();await p.goto('http://localhost:8123/');await p.waitForTimeout(800);await p.click('#steps li:nth-child(4) button');await p.waitForTimeout(200);R.push((await p.isVisible('#caps div:nth-child(4) h2')?'PASS':'FAIL')+' reduced-motion steps');
console.log(R.filter(x=>x[0]=='F').join('\n')||'no failures',R.length);await b.close();})();
