// Records a live sample site as a phone-sized reel, frame by frame, with the page's clock under our control
// (rAF, timers, performance.now and CSS animations all follow a fake clock), so motion is smooth even though
// WebGL renders slowly in this headless browser.
// usage: node reels/record.js <shots.js> <out-dir>   (shots.js exports {url, seconds, plan(t)=>{y?, overlay?}, events:[[t, async(p)=>{}]]})
const {launchBrowser}=require('../scripts/lib/browser.js');const fs=require('fs'),path=require('path');
const [shotsFile,OUT]=process.argv.slice(2);const S=require(path.resolve(shotsFile));fs.mkdirSync(OUT,{recursive:true});
const FPS=30,SUB=2,W=405,H=720,DPR=1080/405;   // 1080x1920; two clock steps per frame keep each step under 20 ms
const CLOCK=`(()=>{let v=0;const base=Date.now(),q=[],T=[];let id=0;
performance.now=()=>v;Date.now=()=>base+v;
window.requestAnimationFrame=f=>{q.push([++id,f]);return id};
window.cancelAnimationFrame=i=>{const k=q.findIndex(e=>e[0]===i);if(k>=0)q.splice(k,1)};
window.setTimeout=(f,d,...a)=>{const i=++id;T.push({i,t:v+(+d||0),f:typeof f==='function'?()=>f(...a):()=>{}});return i};
window.setInterval=(f,d,...a)=>{const i=++id,e={i,t:v+(+d||1),f:()=>{e.t=v+(+d||1);T.push(e);f(...a)}};T.push(e);return i};
window.clearTimeout=window.clearInterval=i=>{const k=T.findIndex(e=>e.i===i);if(k>=0)T.splice(k,1)};
window.requestIdleCallback=f=>window.setTimeout(()=>f({didTimeout:false,timeRemaining:()=>50}),50);
const seen=new WeakMap();
window.__step=dt=>{v+=dt;
 for(;;){T.sort((a,b)=>a.t-b.t);if(!T.length||T[0].t>v)break;const e=T.shift();try{e.f()}catch(x){console.error(x)}}
 q.splice(0).forEach(([,f])=>{try{f(v)}catch(x){console.error(x)}});
 document.getAnimations().forEach(a=>{if(!seen.has(a)){seen.set(a,v);a.pause()}a.currentTime=v-seen.get(a)});};
})();`;
const wait=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const b=await launchBrowser();
const ctx=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:DPR,isMobile:true,hasTouch:true,
  userAgent:'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0 Mobile Safari/537.36'});
const p=await ctx.newPage();p.on('pageerror',e=>console.log('pageerror',e.message));
if(S.beforeLoad)await S.beforeLoad(p);   // optional hook, e.g. to route or block network requests
await p.addInitScript(CLOCK);
await p.goto(S.url,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
if(S.setup)await S.setup(p);
for(let i=0;i<S.warm*FPS;i++){await p.evaluate(n=>{for(let k=0;k<n;k++)__step(1000/30/n)},SUB);if(i%10==0)await wait(15);}
const ev=[...(S.events||[])].sort((a,b)=>a[0]-b[0]);const N=Math.round(S.seconds*FPS);const t0=Date.now();
for(let f=0;f<N;f++){const t=f/FPS;
  while(ev.length&&ev[0][0]<=t)await ev.shift()[1](p);
  const st=S.plan(t);
  await p.evaluate(([st,n])=>{if(st.y!=null){if(window.lenis)lenis.scrollTo(st.y,{immediate:true,force:true});else scrollTo(0,st.y);}
    if(window.__ov)__ov(st);},[st,SUB]);
  await wait(12);   // let real scroll / IntersectionObserver callbacks fire
  await p.evaluate(n=>{for(let k=0;k<n;k++)__step(1000/30/n)},SUB);
  if(!S.only||S.only.includes(f))await p.screenshot({path:`${OUT}/f${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});
  if(f%30==0)console.log('frame',f,'/',N,Math.round((Date.now()-t0)/1000)+'s');}
await b.close();})();
