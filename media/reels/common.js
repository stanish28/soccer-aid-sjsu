// shared pieces for reel shot lists: easing, keyframed scroll, taps with a visible touch ring, hook text and end card
const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
const clamp01=v=>Math.max(0,Math.min(1,v));
const track=K=>t=>{for(let i=1;i<K.length;i++)if(t<=K[i][0]){const [a,ya]=K[i-1],[b,yb]=K[i];return Math.round(ya+(yb-ya)*ease((t-a)/(b-a)));}return K[K.length-1][1];};
const fade=(t,a,b,c,d)=>clamp01(Math.min((t-a)/(b-a),(d-t)/(d-c)));
const tap=sel=>async p=>p.evaluate(sel=>{const el=document.querySelector(sel);
  const r=el.getBoundingClientRect(),d=document.createElement('div');d.className='__tap';d.style.left=(r.left+r.width/2)+'px';d.style.top=(r.top+r.height/2)+'px';
  document.body.appendChild(d);el.click();},sel);
// hook: HTML for the opening line; end: {title, text, label?, cta?, handle?}; panel: selector of a scrolling panel driven by plan().ps
const overlays=({hook,end,panel,accent='#e9b44c'})=>async p=>p.evaluate(([hook,end,panel,accent])=>{const s=document.createElement('style');s.textContent=`
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&family=Geist:wght@400;500&family=Geist+Mono:wght@500&display=swap');
.__hook{position:fixed;left:20px;right:20px;top:10px;z-index:99999;padding:18px 20px;border-radius:16px;background:rgba(13,14,17,.97);color:#eceef2;
 font:800 27px/1.08 'Bricolage Grotesque',Arial,sans-serif;letter-spacing:-.03em;text-wrap:balance;pointer-events:none}
.__hook em{font-style:normal;color:${accent}}
.__end{position:fixed;inset:0;z-index:99999;background:#0d0e11;color:#eceef2;display:flex;flex-direction:column;justify-content:center;padding:0 34px;gap:18px;pointer-events:none;
 background-image:radial-gradient(70% 45% at 70% 55%,rgba(125,141,255,.16),transparent 70%)}
.__end small{font:500 12px 'Geist Mono',monospace;letter-spacing:.1em;text-transform:uppercase;color:#8e939d}
.__end b{font:800 44px/.95 'Bricolage Grotesque',Arial,sans-serif;letter-spacing:-.04em}.__end b em{font-style:normal;color:#7d8dff}
.__end p{font:400 18px/1.4 Geist,system-ui,sans-serif;color:#c9ccd3;margin:0}.__end span{font:500 16px 'Geist Mono',monospace;color:#7d8dff}
.__tap{position:fixed;z-index:99998;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(255,255,255,.55);box-shadow:0 0 0 2px rgba(0,0,0,.25);
 pointer-events:none;animation:__tap .7s ease-out forwards}
@keyframes __tap{0%{transform:scale(.4);opacity:.95}100%{transform:scale(1.5);opacity:0}}`;document.head.appendChild(s);
const h=document.createElement('div');h.className='__hook';h.innerHTML=hook;document.body.appendChild(h);
const e=document.createElement('div');e.className='__end';e.innerHTML=(end.label?`<small>${end.label}</small>`:'')+`<b>${end.title}</b><p>${end.text}</p>`+(end.cta?`<p>${end.cta}</p>`:'')+(end.handle?`<span>${end.handle}</span>`:'');document.body.appendChild(e);
const pn=panel&&document.querySelector(panel);
window.__ov=st=>{h.style.opacity=st.hook;e.style.opacity=st.end;if(pn&&st.ps!=null)pn.scrollTop=st.ps*(pn.scrollHeight-pn.clientHeight);};__ov({hook:1,end:0});},[hook,end,panel,accent]);
module.exports={ease,clamp01,track,fade,tap,overlays};
