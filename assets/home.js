/* Home page behaviour (hero badge, big picture, About, JAFF numbers, Selected work cards, PR Guides carousel, nav island, clock). */
(()=>{
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,$=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ease=t=>1-Math.pow(1-t,3),vh=()=>innerHeight,vw=()=>innerWidth;
let cur='A';
const litEls=[];const lit={getBoundingClientRect:()=>({top:0,height:1})};
const counted={};
function count(sec){if(counted[sec.id])return;counted[sec.id]=1;$$('[data-count]',sec).forEach(el=>{const to=+el.dataset.count,suf=el.dataset.suffix||'',dec=(el.dataset.count.split('.')[1]||'').length;if(reduce){el.textContent=to.toFixed(dec).replace('.',el.dataset.dc||'.')+suf;return}const t0=performance.now();(function s(n){const k=clamp((n-t0)/1300);el.textContent=(to*ease(k)).toFixed(dec).replace('.',el.dataset.dc||'.')+suf;if(k<1)requestAnimationFrame(s)})(t0)})}
function frame(){
  const g=$('.grow.on'),r=g.getBoundingClientRect(),p=clamp((vh()-r.top)/(r.height-vh()*.15)),e=ease(clamp(p/.55)),m=vw()<760;
  const card=$('.gcard',g);
  card.style.setProperty('--t',24*(1-e)+'px');card.style.setProperty('--b',(m?42:50)*(1-e)+'vh');card.style.setProperty('--r',(m?5:9)*(1-e)+'vw');card.style.setProperty('--l',(m?5:9)*(1-e)+'vw');card.style.setProperty('--rad',34*(1-e)+'px');card.style.setProperty('--e',e);
  $('.tl',g).style.setProperty('--o',reduce?1:clamp((p-.4)/.25));$$('.br,.strip',g).forEach(x=>x.style.setProperty('--o2',reduce?1:clamp((p-.62)/.25)));
  $$('.wall',g).forEach(w=>w.style.setProperty('--p',p.toFixed(3)));
  if(e>.8&&!counted.s){counted.s=1;counted.g=(counted.g||0)+1;const g0=counted.g;$$('[data-count]',g).forEach(el=>{const to=+el.dataset.count,suf=el.dataset.suffix||'';if(reduce){el.textContent=to+suf;return}const t0=performance.now();(function s(n){if(g0!==counted.g)return;const k=clamp((n-t0)/1300);el.textContent=Math.round(to*ease(k))+suf;if(k<1)requestAnimationFrame(s)})(t0)})}
  if(e<.35&&counted.s){counted.s=0;counted.g=(counted.g||0)+1;$$('[data-count]',g).forEach(el=>{el.textContent='0'+(el.dataset.suffix||'')})}
  requestAnimationFrame(frame)}
requestAnimationFrame(frame);
const H={a:'A <span class="hl">storyteller at heart</span> and a <span class="hl">strategist</span> by trade, helping brands <span class="hl2">grow their voice.</span>',b:'A <span class="hl">storyteller at heart</span> and a <span class="hl">strategist</span> by trade, helping brands <span class="hl2">grow their voice.</span>'};
})();
(()=>{
const $=s=>document.querySelector(s), reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
/* typing line */
(async()=>{const tw=$('#tw'),words=JSON.parse(tw.dataset.words||'[]');if(!words.length)return;
  if(reduce){tw.textContent=words[0];$('#caret').style.display='none';return}
  const wait=ms=>new Promise(r=>setTimeout(r,ms));let i=0;
  for(;;){const w=words[i%words.length];for(let k=1;k<=w.length;k++){tw.textContent=w.slice(0,k);await wait(55)}await wait(1700);for(let k=w.length-1;k>=0;k--){tw.textContent=w.slice(0,k);await wait(28)}await wait(350);i++}})();
/* badge */
const hero=$('#hero'),root=$('#stage'),card=$('#card'),flip=$('#flip'),sh=$('#sh'),glow=$('#glow'),tip=$('#tip'),hwEl=card.querySelector('.hw'),el=c=>root.querySelector(c),rope=root.querySelector('svg.rope');
let S=.78;const N=7,SEG=5,CH0b=215,w=[0,.55,.55,.55,.55,.9,.4];
let CH0=215*S,AX=0,AY=-24,RL0=170,sf=1,W=1000,H=720;const x=[],y=[],px=[],py=[];
let tw=0,shake=0,tm=0,fa=0,ft=0,tY=0,tX=0,dragging=false,moved=0,sx0=0,sy0=0,offx=0,offy=0,ptx=0,pty=0,wv=0,wt=0;
function build(){const r=hero.getBoundingClientRect();W=r.width;const m=innerWidth<=860;S=m?.84:.78;CH0=CH0b*S;
  if(m){const txt=hero.querySelector('.txt').getBoundingClientRect();const top=txt.bottom-r.top+34;AX=W*.5;RL0=Math.max(100,top-AY);hero.style.minHeight=(top+430*S+70)+'px';const mk=`linear-gradient(180deg,transparent ${top-150}px,#000 ${top-40}px)`;rope.style.webkitMaskImage=rope.style.maskImage=mk}
  else{AX=W*.79;RL0=200;hero.style.minHeight='';rope.style.webkitMaskImage=rope.style.maskImage=''}
  H=hero.getBoundingClientRect().height;
  for(let i=0;i<N;i++){const yy=i<=SEG?AY+RL0*i/SEG:AY+RL0+CH0;x[i]=px[i]=AX;y[i]=py[i]=yy}
  tip.style.left=AX+'px';tip.style.top=(AY+RL0+430*S+16)+'px';glow.style.left=(AX-320)+'px';glow.style.top=(AY+RL0-60)+'px';draw(0)}
function step(dt){
  wt+=dt;{const g=Math.sin(wt*.85)+.6*Math.sin(wt*2.1+1.3)+.5*Math.sin(wt*.31+.7),h=Math.sin(wt*1.7+.4)*.35;x[6]+=(g*36)*dt*dt;x[5]+=(g*20)*dt*dt;x[4]+=(g*10)*dt*dt;y[6]+=(h*30)*dt*dt;tw=g*1.6}
  wv+=(240*(ft-fa)-21*wv)*dt;fa+=wv*dt;
  {const need=dragging?Math.min(2.6,Math.max(1,Math.hypot(ptx-offx-AX,pty-offy-AY)/(RL0+CH0)*1.03)):1;sf+=(need-sf)*Math.min(1,dt*(dragging?16:2.2))}
  for(let i=1;i<N;i++){const vx=(x[i]-px[i])*.992,vy=(y[i]-py[i])*.992;px[i]=x[i];py[i]=y[i];x[i]+=vx;y[i]+=vy+2600*dt*dt*(i===6?1.2:1)}
  if(dragging){x[6]+=(ptx-offx-x[6])*.55;y[6]+=(pty-offy-y[6])*.55}
  for(let it=0;it<14;it++){x[0]=AX;y[0]=AY;
    for(let i=0;i<N-1;i++){const dx=x[i+1]-x[i],dy=y[i+1]-y[i],dd=Math.hypot(dx,dy)||1e-6,L=(i<SEG?RL0/SEG:CH0)*sf,df=(dd-L)/dd,wa=i===0?0:w[i],wb=w[i+1],s=wa+wb;if(!s)continue;
      x[i]+=dx*df*wa/s;y[i]+=dy*df*wa/s;x[i+1]-=dx*df*wb/s;y[i+1]-=dy*df*wb/s}}
}
function smooth(){const cx=x[SEG],cy=y[SEG],ph=-Math.atan2(x[6]-cx,y[6]-cy),E=[cx+51*S*Math.sin(ph),cy-51*S*Math.cos(ph)];
  const P=[[x[0],AY-80]];for(let i=0;i<SEG-1;i++)P.push([x[i],y[i]]);P.push(E);
  const out=[];for(let i=0;i<P.length-1;i++){const p0=P[Math.max(0,i-1)],p1=P[i],p2=P[i+1],p3=P[Math.min(P.length-1,i+2)];
    for(let t=0;t<1;t+=.2){const t2=t*t,t3=t2*t;out.push([.5*((2*p1[0])+(-p0[0]+p2[0])*t+(2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2+(-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3),.5*((2*p1[1])+(-p0[1]+p2[1])*t+(2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2+(-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)])}}
  out.push(P[P.length-1]);return out}
let WS=[1];
function off(pts,o){return pts.map((p,i)=>{const k=WS[WS.length-pts.length+i]||1;const a=pts[Math.max(0,i-1)],b=pts[Math.min(pts.length-1,i+1)];let tx=b[0]-a[0],ty=b[1]-a[1];const l=Math.hypot(tx,ty)||1;tx/=l;ty/=l;return [p[0]-ty*o*k,p[1]+tx*o*k]})}
const pl=a=>'M'+a.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' L');
function drawRope(){const c=smooth(),Wd=33*S,L=(WS=c.map((_,i)=>{const s=i/(c.length-1);return Math.max(.05,Math.abs(Math.cos(fa*Math.PI/180*Math.pow(s,1.6))))}),off(c,Wd)),R=off(c,-Wd),Lc=off(c,Wd-3*S),Rc=off(c,-(Wd-3*S));
  const poly=(A,B)=>pl(A)+' L'+B.slice().reverse().map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' L')+' Z';
  el('.bd').setAttribute('d',poly(L,R));el('.ct').setAttribute('d',poly(Lc,Rc));el('.sd').setAttribute('d',poly(L.map(p=>[p[0]+8,p[1]+6]),R.map(p=>[p[0]+8,p[1]+6])));
  el('.s1').setAttribute('d',pl(off(c,Wd-7*S)));el('.s2').setAttribute('d',pl(off(c,-(Wd-7*S))));
  {const n2=c.length,sm=[];for(const k of [3,4]){const A=off(c,Wd-3*S)[n2-k],B=off(c,-(Wd-3*S))[n2-k];sm.push('M'+A[0].toFixed(1)+' '+A[1].toFixed(1)+'L'+B[0].toFixed(1)+' '+B[1].toFixed(1))}el('.sm').setAttribute('d',sm.join(''))}
  el('.wv').setAttribute('d',poly(L,R));el('.e1').setAttribute('d',pl(off(c,Wd-1*S)));el('.e2').setAttribute('d',pl(off(c,-(Wd-1*S))));el('.e3').setAttribute('d',pl(off(c,Wd-5*S)));
  let d='',acc=0,next=30;
  for(let i=1;i<c.length;i++){const sx=c[i][0]-c[i-1][0],sy=c[i][1]-c[i-1][1],sl=Math.hypot(sx,sy);acc+=sl;
    if(acc>=next){next+=64;const tx=sx/sl,ty=sy/sl,nx=-ty,ny=tx,a=5.5*S,qx=c[i][0],qy=c[i][1];
      d+=`M${(qx-tx*a).toFixed(1)} ${(qy-ty*a).toFixed(1)}L${(qx+tx*a).toFixed(1)} ${(qy+ty*a).toFixed(1)}M${(qx-nx*a*WS[i]).toFixed(1)} ${(qy-ny*a*WS[i]).toFixed(1)}L${(qx+nx*a*WS[i]).toFixed(1)} ${(qy+ny*a*WS[i]).toFixed(1)}`}}
  el('.pls').setAttribute('d',d);
  const n=c.length,e0=off(c.slice(n-3),Wd-3*S),e1=off(c.slice(n-3),-(Wd-3*S)),ex=(c[n-1][0]-c[n-2][0])*.9,ey=(c[n-1][1]-c[n-2][1])*.9;
  el('.en').setAttribute('d','M'+e0[2][0].toFixed(1)+' '+e0[2][1].toFixed(1)+' L'+e1[2][0].toFixed(1)+' '+e1[2][1].toFixed(1)+' L'+(e1[2][0]-ex).toFixed(1)+' '+(e1[2][1]-ey).toFixed(1)+' L'+(e0[2][0]-ex).toFixed(1)+' '+(e0[2][1]-ey).toFixed(1)+'Z')}
function draw(dt){
  const cx=x[SEG],cy=y[SEG],dx=x[6]-cx,dy=y[6]-cy,phi=-Math.atan2(dx,dy);
  const vx=dt?(x[6]-px[6])/dt:0,vy=dt?(y[6]-py[6])/dt:0,k=1-Math.pow(.001,dt||.016);
  tY+=(Math.max(-38,Math.min(38,vx*.016))-tY)*k*3;tX+=(Math.max(-22,Math.min(22,-vy*.008))-tX)*k*3;
  tm+=dt||0;shake*=Math.exp(-(dt||.016)*6);const sj=Math.sin(tm*70)*shake,sk=Math.sin(tm*53+1)*shake;
  card.style.transform=`translate(${cx+sk*2.2}px,${cy+sj*1.2}px) rotate(${phi+sj*.025}rad) translate(-150px,0) translate(150px,0) scale(${S}) translate(-150px,0)`;flip.style.transform=`rotateY(${fa+tY+tw}deg) rotateX(${tX}deg)`;
  const lift=Math.min(1,Math.hypot(vx,vy)/900);sh.style.transform=`translate(${cx+24+lift*14}px,${cy+20+lift*10}px) rotate(${phi}rad) translate(-150px,0) translate(150px,0) scale(${S}) scaleX(${Math.max(.05,Math.abs(Math.cos((fa+tY)*Math.PI/180))).toFixed(3)}) translate(-150px,0)`;sh.style.opacity=.7-lift*.15;
  hwEl.style.transform=`rotateY(${fa}deg)`;card.style.setProperty('--dim',(.55*Math.pow(Math.sin((fa+tY)*Math.PI/180),2)).toFixed(3));card.querySelectorAll('.shine').forEach(s=>s.style.setProperty('--sx',(50-tY*3)+'%'));drawRope()}
build();addEventListener('resize',build);
let last=performance.now(),acc=0;
(function tick(n){const dt=Math.min(.05,(n-last)/1000);last=n;if(!reduce){acc+=dt;while(acc>=1/120){step(1/120);acc-=1/120}draw(dt)}requestAnimationFrame(tick)})(last);
const pos=e=>{const r=hero.getBoundingClientRect();return[Math.max(24,Math.min(r.width-24,e.clientX-r.left)),Math.max(24,Math.min(r.height-24,e.clientY-r.top))]};
card.addEventListener('pointerdown',e=>{if(!reduce)shake=1;dragging=!reduce;moved=0;sx0=e.clientX;sy0=e.clientY;const p=pos(e);ptx=p[0];pty=p[1];offx=p[0]-x[6];offy=p[1]-y[6];card.setPointerCapture(e.pointerId);card.classList.add('drag');tip.style.opacity=0;clearTimeout(tipT)});
card.addEventListener('pointermove',e=>{if(!card.classList.contains('drag'))return;const p=pos(e);ptx=p[0];pty=p[1];moved=Math.max(moved,Math.hypot(e.clientX-sx0,e.clientY-sy0))});
const doFlip=()=>{ft=ft?0:180;if(reduce){fa=ft;draw(0)}else{wv+=(ft?1:-1)*260;px[6]+=(ft?-1:1)*1.2;px[5]+=(ft?-1:1)*.4;shake=.6}};
let tipT;const showTip=()=>{clearTimeout(tipT);tipT=setTimeout(()=>{tip.style.opacity=.75},6000)};
const up=()=>{if(!card.classList.contains('drag'))return;card.classList.remove('drag');dragging=false;showTip();if(moved<6)doFlip()};
card.addEventListener('pointerup',up);card.addEventListener('pointercancel',()=>{card.classList.remove('drag');dragging=false;showTip()});
card.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();doFlip()}});
})();
(()=>{const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const B=document.body;B.dataset.bg='dots';B.dataset.wave='corner';B.dataset.jaff='bento';B.dataset.bc='blue';B.dataset.eng='e';
$$('.ctl button').forEach(b=>b.onclick=()=>{B.dataset[b.dataset.k]=b.dataset.v;$$('.ctl button[data-k="'+b.dataset.k+'"]').forEach(x=>x.classList.toggle('on',x===b))});
const hlRe=$('#lit').dataset.hl?new RegExp($('#lit').dataset.hl,'i'):null;const lit=$('#lit'),txt=lit.textContent.trim();lit.setAttribute('aria-label',txt);
lit.innerHTML=txt.split(/\s+/).map(w=>`<span class="lit${(hlRe&&hlRe.test(w))?' hl2':''}" aria-hidden="true">${w}</span>`).join(' ');
const els=$$('#lit .lit');let counted=false,gen=0;
function upd(){const vh=innerHeight,r=lit.getBoundingClientRect(),p=reduce?1:clamp((vh*.85-r.top)/(vh*.5+r.height*.6));els.forEach((w,i)=>w.classList.toggle('on',i/els.length<p));
 const j=$('#jaff').getBoundingClientRect();$('#nglow').style.setProperty('--gx',clamp((vh-j.top)/(vh+j.height)));
 const inV=j.top<vh*.6&&j.bottom>vh*.25;
 if(inV&&!counted){counted=true;gen++;const g0=gen;if(!reduce)$$('.jaff [data-count]').forEach(el=>{const to=+el.dataset.count,suf=el.dataset.suffix||'',dec=(el.dataset.count.split('.')[1]||'').length,t0=performance.now();(function s(n){if(g0!==gen)return;const k=clamp((n-t0)/1400);el.textContent=(to*(1-Math.pow(1-k,3))).toFixed(dec).replace('.',el.dataset.dc||'.')+suf;if(k<1)requestAnimationFrame(s)})(t0)})}
 if(!inV&&counted&&(j.top>vh*.95||j.bottom<0)){counted=false;gen++;if(!reduce)$$('.jaff [data-count]').forEach(el=>{el.textContent=(0).toFixed((el.dataset.count.split('.')[1]||'').length).replace('.',el.dataset.dc||'.')+(el.dataset.suffix||'')})}}
addEventListener('scroll',upd,{passive:true});addEventListener('resize',upd);upd()})();
(()=>{const btn=document.getElementById('wave');if(!btn)return;const sec=btn.closest('.about'),reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const E=['👋','🎉','✨','📰','🎤','💬','📣','🚀','❤️','🤝','📸','💡'];let n=0;
btn.addEventListener('click',()=>{const a=btn.getBoundingClientRect(),s=sec.getBoundingClientRect(),cx=a.left-s.left+a.width/2,cy=a.top-s.top+a.height/2;
 btn.animate([{transform:'scale(1) rotate(0)'},{transform:'scale(.88) rotate(-8deg)',offset:.25},{transform:'scale(1.08) rotate(6deg)',offset:.6},{transform:'scale(1) rotate(0)'}],{duration:420,easing:'ease-out'});
 const cnt=reduce?3:26;
 for(let i=0;i<cnt;i++){const el=document.createElement('span');el.className='burst';el.setAttribute('aria-hidden','true');el.textContent=E[(n++)%E.length];el.style.left='0px';el.style.top='0px';const fs=26+Math.random()*24;el.style.fontSize=fs+'px';sec.appendChild(el);
  if(reduce){el.style.transform=`translate(${cx+(Math.random()-.5)*200}px,${cy-60-Math.random()*80}px)`;el.animate([{opacity:1},{opacity:0}],{duration:900}).onfinish=()=>el.remove();continue}
  const ang=Math.random()*Math.PI*2,sp=650+Math.random()*750;
  P.push({el,x:cx,y:cy,vx:Math.cos(ang)*sp,vy:Math.sin(ang)*sp-150,r:fs*.55,rot:0,vr:(Math.random()-.5)*420,t:-Math.random()*.12,life:2.4+Math.random()*.6,sec})}
 if(!run){run=true;last=performance.now();requestAnimationFrame(step)}});
const P=[];let run=false,last=0;
function step(now){const dt=Math.min(.033,(now-last)/1000);last=now;
 for(let i=P.length-1;i>=0;i--){const p=P[i];p.t+=dt;if(p.t<0){continue}
  const W=p.sec.clientWidth,H=p.sec.clientHeight;
  p.vy+=900*dt;p.vx*=1-.25*dt;p.vy*=1-.25*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.rot+=p.vr*dt;
  if(p.x<p.r){p.x=p.r;p.vx=Math.abs(p.vx)*.9}else if(p.x>W-p.r){p.x=W-p.r;p.vx=-Math.abs(p.vx)*.9}
  if(p.y<p.r){p.y=p.r;p.vy=Math.abs(p.vy)*.9}else if(p.y>H-p.r){p.y=H-p.r;p.vy=-Math.abs(p.vy)*.82;p.vx*=.97}
  const fade=Math.min(1,p.t*8,Math.max(0,(p.life-p.t)/.6));
  p.el.style.opacity=fade;p.el.style.transform=`translate(${(p.x-p.r).toFixed(1)}px,${(p.y-p.r).toFixed(1)}px) rotate(${p.rot.toFixed(0)}deg)`;
  if(p.t>p.life){p.el.remove();P.splice(i,1)}}
 if(P.length)requestAnimationFrame(step);else run=false}
})();
(()=>{const B=document.body,sec=document.querySelector('#work .stk'),pjs=[...document.getElementById('pjs').children],tidy=document.getElementById('tidy'),reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,fine=matchMedia('(hover:hover) and (pointer:fine)').matches;
B.dataset.sw='desk';
const S=pjs.map(el=>({el,x:0,y:0,r:0,vx:0,vy:0,vr:0,tx:0,ty:0,tr:0,drag:false,z:1}));let run=false,last=0,zc=10;
function apply(s){const sc=s.drag?1.03:1;s.el.style.transform=(s.x||s.y||s.r||s.drag)?`translate3d(${s.x.toFixed(1)}px,${s.y.toFixed(1)}px,0) rotate(${s.r.toFixed(2)}deg) scale(${sc})`:''}
function step(now){const dt=Math.min(.032,(now-last)/1000);last=now;let any=false;
 S.forEach(s=>{if(s.drag)return;const k=190,c=13;
  const ax=-k*(s.x-s.tx)-c*s.vx,ay=-k*(s.y-s.ty)-c*s.vy,ar=-k*(s.r-s.tr)-c*s.vr;
  s.vx+=ax*dt;s.vy+=ay*dt;s.vr+=ar*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;s.r+=s.vr*dt;
  if(Math.abs(s.x-s.tx)<.15&&Math.abs(s.y-s.ty)<.15&&Math.abs(s.r-s.tr)<.02&&Math.abs(s.vx)+Math.abs(s.vy)<2){s.x=s.tx;s.y=s.ty;s.r=s.tr;s.vx=s.vy=s.vr=0}else any=true;apply(s)});
 if(any)requestAnimationFrame(step);else run=false}
const kick=()=>{if(!run){run=true;last=performance.now();requestAnimationFrame(step)}};
function bump(c){const a=c.el.getBoundingClientRect(),ac={x:a.left+a.width/2,y:a.top+a.height/2};let hit=false;
 S.forEach(s=>{if(s===c)return;const b=s.el.getBoundingClientRect(),ox=Math.min(a.right,b.right)-Math.max(a.left,b.left),oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
  if(ox>24&&oy>24){const bc={x:b.left+b.width/2,y:b.top+b.height/2},dx=bc.x-ac.x,dy=bc.y-ac.y;
   if(Math.abs(dx)/b.width>Math.abs(dy)/b.height){s.tx=s.x+Math.sign(dx||1)*Math.min(ox,90)*.6}else{s.ty=s.y+Math.sign(dy||1)*Math.min(oy,90)*.6}
   s.tr=Math.max(-5,Math.min(5,s.tr+Math.sign(dx||1)*1.2));hit=true}});if(hit)kick()}
let cur=null,sx=0,sy=0,ox=0,oy=0,b0=null,moved=false,lastX=0,lastT=0;
pjs.forEach((el,i)=>{el.addEventListener('pointerdown',e=>{if(!fine||e.pointerType==='touch'||B.dataset.sw==='grid')return;if(e.button!==0)return;cur=S[i];moved=false;sx=e.clientX;sy=e.clientY;ox=cur.x;oy=cur.y;const r=el.getBoundingClientRect(),q=sec.getBoundingClientRect();b0={l:q.left-(r.left-cur.x),r:q.right-(r.right-cur.x),t:q.top-(r.top-cur.y),b:q.bottom-(r.bottom-cur.y)};lastX=e.clientX;lastT=performance.now()});
 el.addEventListener('click',e=>{if(moved){e.preventDefault();e.stopPropagation()}},true);
 el.addEventListener('dragstart',e=>e.preventDefault())});
addEventListener('pointermove',e=>{if(!cur)return;const dx=e.clientX-sx,dy=e.clientY-sy;
 if(!moved&&Math.hypot(dx,dy)<6)return;
 if(!moved){moved=true;cur.drag=true;cur.el.classList.add('dragging');cur.el.style.zIndex=++zc}
 cur.x=Math.min(b0.r,Math.max(b0.l,ox+dx));cur.y=Math.min(b0.b,Math.max(b0.t,oy+dy));if(B.dataset.sw==='desk')bump(cur);
 const now=performance.now(),vx=(e.clientX-lastX)/Math.max(1,now-lastT);lastX=e.clientX;lastT=now;cur.r=Math.max(-6,Math.min(6,vx*3.2));apply(cur)});
addEventListener('pointerup',()=>{if(!cur)return;const s=cur;cur=null;if(!moved)return;s.drag=false;s.el.classList.remove('dragging');
 if(B.dataset.sw==='snap'){s.tx=0;s.ty=0;s.tr=0}else{s.tx=s.x;s.ty=s.y;s.tr=(Math.random()-.5)*5}
 kick();setTimeout(()=>{moved=false},0)});
tidy.onclick=()=>{S.forEach((s,i)=>setTimeout(()=>{s.tx=0;s.ty=0;s.tr=0;s.vy-=reduce?0:260;kick()},reduce?0:i*90))};
document.querySelectorAll('.ctl button[data-k="sw"]').forEach(b=>b.addEventListener('click',()=>{S.forEach(s=>{s.tx=0;s.ty=0;s.tr=0});kick()}));
})();
(()=>{const els=[...document.querySelectorAll('.rvl')];if(!('IntersectionObserver' in window)){els.forEach(e=>e.classList.add('in'));return}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12,rootMargin:'0px 0px -6% 0px'});els.forEach(e=>io.observe(e))})();
(()=>{const tr=document.getElementById('gtr'),pv=document.getElementById('gprev'),nx=document.getElementById('gnext');if(!tr)return;
const st=()=>{pv.disabled=tr.scrollLeft<4;nx.disabled=tr.scrollLeft>tr.scrollWidth-tr.clientWidth-4};
const by=d=>tr.scrollBy({left:d*(tr.querySelector('.gc').offsetWidth+16),behavior:'smooth'});pv.onclick=()=>by(-1);nx.onclick=()=>by(1);tr.addEventListener('scroll',st,{passive:true});addEventListener('resize',st);st();
let down=false,sx=0,sl=0,moved=false;
tr.addEventListener('pointerdown',e=>{if(e.pointerType==='touch')return;down=true;moved=false;sx=e.clientX;sl=tr.scrollLeft});
addEventListener('pointermove',e=>{if(!down)return;const dx=e.clientX-sx;if(!moved&&Math.abs(dx)>6){moved=true;tr.classList.add('drag')}if(moved)tr.scrollLeft=sl-dx});
addEventListener('pointerup',()=>{if(!down)return;down=false;tr.classList.remove('drag')});
tr.addEventListener('click',e=>{if(moved){e.preventDefault();moved=false}},true);
tr.querySelectorAll('a').forEach(a=>a.addEventListener('dragstart',e=>e.preventDefault()))})();
(()=>{const t=()=>{const el=document.getElementById('jkt');if(el)el.textContent=(el.dataset.c||'Jakarta')+' · '+new Intl.DateTimeFormat(el.dataset.loc||'en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Asia/Jakarta'}).format(new Date())};t();setInterval(t,30000)})();
(()=>{const n=document.getElementById('pillnav'),mb=document.getElementById('pmb'),links=[...n.querySelectorAll('ul a')];
const shut=()=>{n.classList.remove('open');mb.setAttribute('aria-expanded','false')};
mb.onclick=()=>{const o=n.classList.toggle('open');mb.setAttribute('aria-expanded',o)};links.forEach(a=>a.addEventListener('click',shut));
// close the mobile menu on Escape or a click outside it
addEventListener('keydown',e=>{if(e.key==='Escape'&&n.classList.contains('open')){shut();mb.focus()}});
document.addEventListener('click',e=>{if(!n.contains(e.target))shut()});
const ids=links.map(a=>a.dataset.spy||a.getAttribute('href').slice(1)),spy=()=>{const y=innerHeight*.35;let cur=null;ids.forEach((id,i)=>{const e=document.getElementById(id);if(e&&e.getBoundingClientRect().top<y)cur=i});links.forEach((a,i)=>a.classList.toggle('on',i===cur))};
const bar=document.getElementById('pbar'),prog=()=>{const m=document.documentElement.scrollHeight-innerHeight;bar.style.strokeDashoffset=62.83*(1-Math.min(1,Math.max(0,scrollY/m)))};addEventListener('scroll',()=>{spy();prog()},{passive:true});addEventListener('resize',prog);spy();prog()})();
/* client logo strip: pause / play (moving content needs a way to stop it) */
document.querySelectorAll('.clients').forEach(c=>{const b=c.querySelector('.clients-toggle');if(!b)return;b.addEventListener('click',()=>{const p=c.classList.toggle('paused');b.setAttribute('aria-pressed',p?'true':'false')})});
