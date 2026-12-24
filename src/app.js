/* Card app. DATA is put in front of this file by tools/build.py. Progress lives in localStorage under SITE+':p1' and is keyed by card id. */
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const CFG=DATA.cfg,CARD=Object.fromEntries(DATA.cards.map(c=>[c.id,c])),CH=Object.fromEntries(DATA.chs.map(c=>[c.id,c]));
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
/* ---------- days and saved progress ---------- */
const day=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
const dnum=s=>{const[a,b,c]=s.split('-').map(Number);return Math.round(Date.UTC(a,b-1,c)/864e5)};
const plus=n=>{const d=new Date();d.setDate(d.getDate()+n);return day(d)};
const KEY=SITE+':p1',GAPS=[1,1,3,7,15,30];
const blank=()=>({v:1,first:day(),days:[],cards:{},done:{},levels:{},last:{}});
let S;
function valid(o){return o&&o.v===1&&Array.isArray(o.days)&&o.cards&&typeof o.cards==='object'&&/^\d{4}-\d\d-\d\d$/.test(o.first)}
function load(){try{const raw=localStorage.getItem(KEY);if(raw){const o=JSON.parse(raw);if(valid(o)){S={...blank(),...o};return}localStorage.setItem(KEY+':broken',raw)}}catch(e){}S=blank()}
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){toast('进度存不下来，请先导出存档')}}
load();
function checkin(){const t=day();if(!S.days.includes(t)){S.days.push(t);save()}}
checkin();try{navigator.storage?.persist?.()}catch(e){}
const dayNo=()=>Math.max(1,dnum(day())-dnum(S.first)+1);
/* daily cards open by date, old ones stay; the same Korean text is never opened twice */
function open(){const n=dayNo(),seen=new Set();return DATA.cards.filter(c=>{if(c.day&&c.day>n)return false;const k=c.mod+c.ko+(c.title||'');if(seen.has(k))return false;seen.add(k);return true})}
const inMod=m=>open().filter(c=>c.mod===m),inCh=id=>open().filter(c=>c.ch===id);
const chapters=m=>DATA.chs.filter(c=>c.mod===m&&inCh(c.id).length);
function learn(id){const r=S.cards[id];if(!r){S.cards[id]={s:0,d:plus(1)};save()}}
/* s = how many gaps are behind the card; d = date it is due; t = "again soon" time */
function grade(id,ok){const r=S.cards[id]||(S.cards[id]={s:0,d:plus(1)});
  if(ok){const isDue=r.t||r.d<=day();if(isDue&&r.d){r.s=Math.min(r.s+1,GAPS.length-1);r.d=plus(GAPS[r.s])}delete r.t}
  else{r.s=0;r.d=day();r.t=Date.now()+6e5}save()}
const due=()=>open().filter(c=>{const r=S.cards[c.id];return r&&(r.t?true:r.d<=day())}).sort((a,b)=>(S.cards[a.id].t||0)-(S.cards[b.id].t||0));
const ready=()=>due().filter(c=>!(S.cards[c.id].t>Date.now()));
/* ---------- recordings: one file per text, fetched on first play, then kept ---------- */
const clean=t=>t.normalize('NFC').replace(/…/g,' ').replace(/[()"“”\/\-]/g,' ').replace(/\s+/g,' ').trim();
function audioKey(t){let a=0xdeadbeef,b=0x41c6ce57;for(const ch of clean(t)){const c=ch.codePointAt(0);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}
  a=Math.imul(a^a>>>16,2246822507)^Math.imul(b^b>>>13,3266489909);b=Math.imul(b^b>>>16,2246822507)^Math.imul(a^a>>>13,3266489909);
  return(4294967296*(2097151&b)+(a>>>0)).toString(16).padStart(14,'0')}
const player=new Audio();player.preload='auto';let unlocked=false,playNo=0;const urls=new Map();
addEventListener('pointerup',()=>{if(unlocked)return;unlocked=true;if(!player.src){player.src='data:audio/wav;base64,UklGRiYAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQIAAAAAAA==';player.play().catch(()=>{})}},true);
async function blob(text){const u='../audio/'+audioKey(text)+'.mp3';let c;try{c=await caches.open('korean-audio-1');const h=await c.match(u);if(h)return h.blob()}catch(e){}
  const r=await fetch(u);if(!r.ok)throw Error('audio '+r.status);if(c)c.put(u,r.clone()).catch(()=>{});return r.blob()}
async function src(text){const k=audioKey(text);if(!urls.has(k)){urls.set(k,URL.createObjectURL(await blob(text)));if(urls.size>60){const f=urls.keys().next().value;URL.revokeObjectURL(urls.get(f));urls.delete(f)}}return urls.get(k)}
function stop(){playNo++;player.pause()}
/* resolves true when the clip ended, false when something else took over */
async function playUrl(u,rate=1,n=++playNo){player.pause();player.src=u;player.preservesPitch=player.webkitPreservesPitch=true;player.defaultPlaybackRate=rate;player.playbackRate=rate;
  await player.play();return new Promise(r=>{const done=()=>{player.onended=player.onpause=null;r(n===playNo)};player.onended=done;player.onpause=()=>{if(!player.ended)done()}})}
async function say(text,rate=1,btn){const n=++playNo;btn?.classList.add('load');try{const u=await src(text);btn?.classList.remove('load');if(n!==playNo)return false;return await playUrl(u,rate,n)}
  catch(e){btn?.classList.remove('load');if(e.name!=='AbortError'&&n===playNo)toast('读音没有载入，请检查网络后再点一次');return false}}
const SLOW=.6;
/* ---------- small parts ---------- */
const I={spk:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9.5v5h3.5L12 18.5v-13L7.500 9.500zM15.500 9a4 4 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11"/></svg>',
 ok:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 13l5.500 5.500L20 6.500"/></svg>',no:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"><path d="M5 5l14 14M19 5L5 19"/></svg>'};
const spk=(t,r=1)=>`<button class="spk" data-say="${esc(t)}" data-rate="${r}" aria-label="听读音">${I.spk}</button>`;
const mascot=k=>{const m=CFG.mascots[k];return`<button class="m3" aria-label="吉祥物" style="--img:url(m/${m.img})"><span class="sh"></span><span class="b"><img src="m/${m.img}" alt=""><i></i></span></button>`};
const size=(t,max=84,min=26,w=300)=>{const n=[...t].reduce((a,c)=>a+(/[가-힣ㄱ-ㅣ]/.test(c)?1:.5),0);return Math.max(min,Math.min(max,Math.round(w/Math.max(n,1)*(n>9?1.75:1))))};
const strip=t=>t.replace(/[^가-힣]/g,'');
const syl=t=>[...strip(t)];
const toks=(t,mark)=>`<div class="toks">${t.split(/\s+/).map(w=>`<button data-say="${esc(strip(w)||w)}">${mark&&w.includes(mark)?esc(w).replace(esc(mark),`<mark>${esc(mark)}</mark>`):esc(w)}</button>`).join('')}</div>`;
function toast(t){$('.toast')?.remove();const e=document.createElement('div');e.className='toast';e.textContent=t;document.body.append(e);setTimeout(()=>e.remove(),2600)}
function dialog(h){const e=document.createElement('div');e.className='dlg';e.innerHTML=`<div role="dialog" aria-modal="true">${h}</div>`;document.body.append(e);e.onclick=x=>{if(x.target===e||x.target.closest('[data-x]'))e.remove()};return e}
function hop(m,c){if(!m)return;m.classList.remove('hop','joy','sad');void m.offsetWidth;m.classList.add(c)}
/* tilt follows the finger or the mouse */
{let raf;addEventListener('pointermove',e=>{if(raf)return;raf=requestAnimationFrame(()=>{raf=0;for(const m of $$('.m3')){const b=m.getBoundingClientRect(),f=v=>Math.max(-1,Math.min(1,v));m.style.setProperty('--rx',f((e.clientX-b.left-b.width/2)/(innerWidth*.4)).toFixed(3));m.style.setProperty('--ry',f((e.clientY-b.top-b.height/2)/(innerHeight*.4)).toFixed(3))}})},{passive:true})}
document.addEventListener('click',e=>{const s=e.target.closest('[data-say]');if(s)return void say(s.dataset.say,+s.dataset.rate||1,s);const m=e.target.closest('.m3');if(m)hop(m,'hop')});
/* ---------- right / wrong effects ---------- */
const fx=$('#fx');let fxNo=0,fxEnd=()=>{};
function sky(kind,ms){const c=document.createElement('canvas'),k=Math.min(2,devicePixelRatio||1),W=innerWidth,H=innerHeight;c.width=W*k;c.height=H*k;fx.append(c);const g=c.getContext('2d');g.scale(k,k);let P=[],t0=performance.now(),last=t0,next=0;
  if(kind==='rain')P=Array.from({length:110},()=>({x:Math.random()*W*1.2,y:Math.random()*H,v:700+Math.random()*500,l:14+Math.random()*16}));
  const cols=['#ff5a5f','#ffc400','#31b057','#3b8eea','#a45ee5','#ff8bbd'];
  (function f(now){if(!c.isConnected)return;const t=now-t0,dt=Math.min(.04,(now-last)/1e3);last=now;g.clearRect(0,0,W,H);
    if(kind==='rain'){g.strokeStyle='rgba(205,228,255,.85)';g.lineWidth=2;g.beginPath();for(const p of P){p.y+=p.v*dt;p.x-=p.v*.12*dt;if(p.y>H){p.y=-20;p.x=Math.random()*W*1.2}g.moveTo(p.x,p.y);g.lineTo(p.x-p.l*.12,p.y+p.l)}g.stroke()}
    else{if(t>=next&&t<ms-700){next=t+230;const x=W*(.12+Math.random()*.76),y=H*(.1+Math.random()*.38),col=cols[Math.random()*6|0];for(let i=0;i<38;i++){const a=i/38*6.283,v=120+Math.random()*190;P.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,a:1,c:i%3?col:'#fff6c9',r:2+Math.random()*3})}}
      for(const p of P){p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=240*dt;p.vx*=.985;p.a-=dt*.85;if(p.a>0){g.globalAlpha=p.a;g.fillStyle=p.c;g.beginPath();g.arc(p.x,p.y,p.r,0,6.3);g.fill()}}g.globalAlpha=1;P=P.filter(p=>p.a>0)}
    if(t<ms)requestAnimationFrame(f);else c.remove()})(t0)}
async function effect(ok,who,ms){fxEnd();const n=++fxNo;ms=ms||(ok?1500:1800);fx.innerHTML=ok?'':'<div class="sky"></div><svg class="cloud" viewBox="0 0 200 90"><path d="M45 82a26 26 0 0 1-3-52 38 38 0 0 1 70-14 30 30 0 0 1 46 20 23 23 0 0 1-2 46z" fill="#5f6b7d" stroke="#2b2622" stroke-width="3"/></svg>';
  sky(ok?'fire':'rain',ms);fx.insertAdjacentHTML('beforeend',`<div class="bdg ${ok?'g':'r'}">${ok?I.ok:I.no}</div><div class="big3">${mascot(who)}</div>`);hop($('.big3 .m3',fx),ok?'joy':'sad');
  await Promise.race([wait(ms),new Promise(r=>fxEnd=r)]);if(n===fxNo)fx.innerHTML=''}
addEventListener('pointerdown',()=>{if(fx.firstChild&&fx.dataset.skip)fxEnd()},true);
/* ---------- pages ---------- */
const PAGES=[['home','章节目录'],['kana','40音'],['rule','音变'],['word','单词'],['gram','语法'],['sent','句子'],['fun','兴趣练习'],['match','消消乐'],['review','复习']];
const app=$('#app');let page='home',guard=CFG.main;
function theme(k){guard=k;const m=CFG.mascots[k];document.documentElement.style.setProperty('--c',m.color);document.documentElement.style.setProperty('--d',m.deep);document.body.style.background='';$('meta[name=theme-color]').content=m.color}
function shell(title,mid,n,main,bar){app.innerHTML=`<header class="top"><h1>${title}</h1>${mid||''}${n?`<span class="n">${n}</span>`:''}</header><main class="main">${main}</main><nav class="bar ${bar?'':'one'}">${bar||'<button data-go="home">章节目录</button>'}</nav>`}
function go(p,arg){stop();stopRec();fxEnd();ses=null;page=p;theme(CFG.pages[p]||CFG.main);checkin();if(location.hash!=='#'+p)history.replaceState(null,'','#'+p);({home,fun,match:tree,review}[p]||(()=>study(p,arg)))(arg)}
document.addEventListener('click',e=>{const b=e.target.closest('[data-go]');if(b)go(b.dataset.go)});
function home(){const n=dayNo(),nw=open().filter(c=>c.day===n).length,d=due().length;
  shell(esc(CFG.name),'','',`<div class="home"><div class="check"><span class="tick">今日已打卡</span><span>累计学习 <b>${S.days.length}</b> 天</span></div><div class="stage">${mascot(CFG.main)}</div>
  <div class="mods">${PAGES.slice(1).map(([k,t])=>`<button data-go="${k}">${t}<small>${k==='review'?`今天 ${d} 张`:k==='fun'?`${inMod('song').length} 句歌词`:k==='match'?`${Object.keys(S.levels).length} 关已过`:(()=>{const a=inMod(k);return`${a.filter(c=>S.cards[c.id]).length}/${a.length}`})()}</small></button>`).join('')}</div>
  <div class="foot"><p>不要删桌面图标或清浏览器数据，进度会丢。</p>${nw?`<button id="td">今日新卡 ${nw}</button>`:''}<button id="bk">存档</button></div></div>`,'<button id="lang">'+(LANG==='hant'?'简体':'繁體')+'</button><button class="go" id="cont">继续学习</button><button data-go="review">复习</button>');
  $('#bk').onclick=backup;if(nw)$('#td').onclick=today;$('#lang').onclick=()=>{try{localStorage.setItem(SITE+':lang',LANG==='hant'?'hans':'hant')}catch(e){}location.reload()};
  $('#cont').onclick=()=>go(['kana','rule','word','gram','sent'].find(m=>chapters(m).some(c=>!isDone(c.id)))||'review')}
/* ---------- study session ---------- */
let ses=null;
const isDone=id=>S.done[id]&&inCh(id).every(c=>S.cards[c.id]);
const firstCh=m=>{const a=chapters(m);return(a.find(c=>c.id===S.last[m]&&!isDone(c.id))||a.find(c=>!isDone(c.id))||a[a.length-1]).id};
function study(mod,ch){ch=ch||firstCh(mod);S.last[mod]=ch;save();theme(CFG.pages[mod]||CFG.pages.fun);const cards=inCh(ch);ses={mod,ch,cards,list:cards.map(c=>({c})),i:0,mode:'learn'};draw()}
function today(){const cards=open().filter(c=>c.day===dayNo());theme(CFG.main);ses={mod:'today',cards,list:cards.map(c=>({c})),i:0,mode:'learn'};draw()}
const optsOf=c=>{const pick=(pool,f)=>{const r=[f(c)],b=[];for(const x of shuffle(pool)){const v=f(x);if(!r.includes(v)&&!clash(c,x)){r.push(v);if(r.length===4)break}}return r};
  const all=DATA.cards.filter(x=>x.mod===c.mod);
  if(c.mod==='kana')return pick(all.filter(x=>(x.ch==='ck1'||x.ch==='ck2')===(c.ch==='ck1'||c.ch==='ck2')),x=>x.r);
  if(c.mod==='rule')return[c.pron,...c.bad];if(c.mod==='gram')return[...c.op];
  return pick(all,x=>x.zh)};
const clash=(a,b)=>{const w=s=>s.replace(/（.*?）/g,'').split(/[，；]/).map(x=>x.trim());return a.mod==='word'&&w(a.zh).some(x=>w(b.zh).includes(x))||a.mod==='kana'&&(/^(ae|e|yae|ye|oe|wae|we)$/.test(a.r)&&/^(ae|e|yae|ye|oe|wae|we)$/.test(b.r))};
const ask={kana:'这个字母怎么读？',rule:'实际读音是哪一个？',word:'是什么意思？',gram:'选出合适的说法',sent:'是什么意思？',song:'这句歌词是什么意思？'};
function draw(dir){const q=ses.list[ses.i],c=q.c,rev=ses.mode==='review';q.o=q.o||shuffle(optsOf(c).map((t,i)=>({t,ok:!i})));
  const sel=rev||ses.mod==='today'?'':`<select id="chs" aria-label="章节">${chapters(ses.mod).map(x=>`<option value="${x.id}" ${x.id===ses.ch?'selected':''}>${isDone(x.id)?'✓ ':''}${esc(x.name)}</option>`).join('')}</select>`;
  const last=ses.i===ses.list.length-1;
  shell(rev?'复习':ses.mod==='song'?'歌曲':ses.mod==='today'?'今日新卡':PAGES.find(p=>p[0]===ses.mod)[1],sel,rev?`今天 ${due().length} 张`:`${ses.i+1}/${ses.list.length}`,`<section class="card ${dir>0?'inl':dir<0?'inr':''}"><div class="guard">${mascot(rev?CFG.pages.review:guard)}</div>${q.a==null?front(c,q):back(c,q)}</section>`,
   `<button id="pv" ${ses.i?'':'disabled'}>上一张</button><button data-go="${ses.mod==='song'?'fun':'home'}">${ses.mod==='song'?'兴趣练习':'目录'}</button><button id="nx" class="${q.a==null?'':'go'}">${last&&q.a!=null&&!rev?'巩固':'下一张'}</button>`);
  if(sel)$('#chs').onchange=e=>study(ses.mod,e.target.value);$('#pv').onclick=()=>move(-1);$('#nx').onclick=()=>move(1);swipe($('.card'));
  if(q.a==null){$$('.opts button').forEach((b,i)=>b.onclick=()=>answer(q,i,b));$('.dk').onclick=()=>answer(q,-1)}else wire(c,q)}
function front(c,q){const long=q.o.some(o=>o.t.length>8);const m=c.mod;
  const face=m==='gram'?`<p class="ko" style="font-size:${size(c.q,40,28)}px">${esc(c.q)}</p><span class="sub">${esc(c.qz)}</span>`:m==='song'?`<p class="ko" style="font-size:${size(c.ko,46,28)}px">${esc(c.ko).replace(esc(c.tg),`<mark>${esc(c.tg)}</mark>`)}</p><span class="sub">${esc(c.artist)}《${esc(c.title)}》</span>`:`<p class="ko" style="font-size:${size(c.ko,m==='kana'?190:96)}px">${esc(c.ko)}</p>`;
  return`<div class="tag">${m==='rule'?esc(c.rule):m==='sent'?esc(c.scene):''}</div><div class="big">${face}<span class="sub">${ask[m]}</span></div><div class="opts ${long?'long':q.o.length===3?'n3':''} ${m==='rule'?'pr':''}">${q.o.map(o=>`<button>${esc(o.t)}</button>`).join('')}</div><button class="dk">不认识，看答案</button>`}
async function answer(q,i,b){if(q.a!=null||q.busy)return;q.busy=1;const s=ses,ok=i>=0&&q.o[i].ok;$$('.opts button').forEach((x,j)=>{x.disabled=false;if(q.o[j].ok)x.classList.add('right')});if(b&&!ok)b.classList.add('wrong');
  q.ok=ok;if(!ok){/* comes back in the same group until it is right */const at=Math.min(s.list.length,s.i+4);s.list.splice(at,0,{c:q.c,again:1});q.tries=1}
  if(s.mode==='learn'){if(ok)learn(q.c.id)}
  if(i>=0){hop($('.guard .m3'),ok?'joy':'sad');await effect(ok,guard)}else await wait(120);
  q.a=i;q.busy=0;if(ses===s&&s.list[s.i]===q)draw()}
function move(d){if(!ses)return;const q=ses.list[ses.i];if(q.busy)return;stop();stopRec();const j=ses.i+d;if(j<0)return;
  if(ses.mode==='review'&&d>0&&q.a!=null&&!q.g){toast('先选记住了或还没记住');return}
  if(d>0&&q.a==null&&!ses.list.slice(ses.i+1).some(x=>x.c===q.c)){/* skipped: ask again at the end */if(ses.list.length-1===ses.i){toast('这张还没有回答');return}ses.list.splice(ses.i,1);ses.list.push(q);draw(1);return}
  if(j>=ses.list.length){if(ses.mode==='review')return review();const k=ses.list.findIndex(x=>x.a==null);if(k>=0){ses.i=k;return draw(1)}return solid(0)}
  ses.i=j;draw(d)}
function swipe(el){let x,y,on;el.addEventListener('pointerdown',e=>{on=!e.target.closest('canvas,iframe,input,.snap');x=e.clientX;y=e.clientY});const end=e=>{if(!on)return;on=false;const dx=e.clientX-x,dy=e.clientY-y;if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)*1.6){el.dataset.sw=1;move(dx<0?1:-1)}};el.addEventListener('pointerup',end);el.addEventListener('pointercancel',()=>on=false);
  el.addEventListener('click',e=>{if(el.dataset.sw){e.stopPropagation();e.preventDefault();delete el.dataset.sw}},true)}
/* ---------- the opened card ---------- */
const videoOf=c=>c.mod==='kana'?DATA.videos.kana[c.id]:c.mod==='rule'?DATA.videos.rule[c.rule]:null;
function tabsOf(c){const t=[['info','讲解']];if(c.mod==='gram')t.push(['use','用法']);if(videoOf(c))t.push(['video','视频']);if(c.mod==='kana'||c.mod==='word')t.push(['write','手写']);t.push(['talk','跟读']);return t}
function back(c,q){const t=q.t||(q.t='info'),big=c.mod==='kana'?70:size(c.ko,44,22,205);
  return`<div class="head">${spk(c.say)}<div><p class="ko" style="font-size:${big}px">${c.mod==='song'?esc(c.ko).replace(esc(c.tg),`<mark>${esc(c.tg)}</mark>`):esc(c.ko)}</p></div></div>
  <div class="tabs">${tabsOf(c).map(([k,n])=>`<button data-t="${k}" class="${k===t?'on':''}">${n}</button>`).join('')}</div><div class="body">${panel(c,t)}</div>${ses?.mode==='review'?`<div class="two"><button class="no" data-g="0">还没记住</button><button class="yes" data-g="1" ${q.ok?'':'disabled'}>记住了</button></div>`:''}`}
const line=(t,z,mark)=>`<div class="ex">${toks(t,mark)}<div class="z">${esc(z)}</div></div><div class="row"><button data-say="${esc(t)}">整句</button><button data-say="${esc(t)}" data-rate="${SLOW}">慢速整句</button></div>`;
function panel(c,t){
  if(t==='use')return`<dl><div><dt>什么时候用</dt><dd>${esc(c.use)}</dd></div><div><dt>接续方式</dt><dd>${esc(c.con)}</dd></div><div><dt>敬语和日常说法</dt><dd>${esc(c.pol)}</dd></div></dl>`;
  if(t==='video')return video(c);
  if(t==='write')return`<div class="pad"><canvas></canvas></div><div class="row"><button id="tr" class="on">描红</button><button id="cl">清空重写</button><button data-say="${esc(c.say)}">听读音</button></div>`;
  if(t==='talk')return talk(c);
  const pr=c.mod==='kana'?`<p><b>${esc(c.zh)}</b>，读音 [${esc(c.pron)}] ${esc(c.r)}</p><p>${esc(c.how)}</p>`:c.mod==='rule'?`<p>${esc(c.zh)}，读作 <b class="pr">[${esc(c.pron)}]</b> ${esc(c.rom)}</p><p>${esc(c.why)}</p><p style="font-size:15px;color:var(--mute)">${esc(c.rule)}：${esc(DATA.rules[c.rule])}</p>`:
   c.mod==='song'?`<p><b>${esc(c.zh)}</b></p><p>${esc(c.artist)}《${esc(c.title)}》</p><p><mark style="background:var(--c)">${esc(c.tg)}</mark> ${esc(c.tz)}</p><p>${esc(c.why)}</p>`:`<p style="font-size:20px"><b>${esc(c.zh)}</b></p><p class="pr" style="color:var(--d)">[${esc(c.pron)}] ${esc(c.rom)}</p>${c.why?`<p>${esc(c.why)}</p>`:''}`;
  if(c.mod==='kana')return pr+`<div class="row" style="align-items:center">${spk(c.w)}<p style="flex:1"><b style="font-size:22px">${esc(c.w)}</b> ${esc(c.wz)}</p></div>`+line(c.ex,c.ez);
  return pr+(c.mod==='sent'?'<p style="font-size:15px;color:var(--mute)">可以这样回应</p>':'')+line(c.ex,c.ez,c.mod==='song'?c.tg:'')}
function wire(c,q){$$('.tabs button').forEach(b=>b.onclick=()=>{stop();stopRec();q.t=b.dataset.t;draw()});if(q.t==='write')pad($('.pad'),strip(c.ko)||c.ko,$('#tr'),$('#cl'));if(q.t==='talk')wireTalk(c);
  $$('[data-g]').forEach(b=>b.onclick=()=>{const ok=b.dataset.g==='1';q.g=1;const later=ses.list.slice(ses.i+1).some(x=>x.c===c);if(!(ok&&ses.list.slice(0,ses.i).some(x=>x.c===c&&!x.ok)))grade(c.id,ok);else{/* missed first, right on the repeat: stays at the start, back tomorrow */const r=S.cards[c.id];delete r.t;r.s=0;r.d=plus(1);save()}if(!ok&&!later)ses.list.splice(Math.min(ses.list.length,ses.i+4),0,{c,again:1});move(1)})}
/* ---------- video ---------- */
function video(c){const v=videoOf(c);return`<div class="vid"><iframe src="https://player.bilibili.com/player.html?bvid=${v.bv||DATA.videos.bv}&p=${v.p}&t=${v.t||0}&autoplay=1&danmaku=0&high_quality=1" allow="autoplay; fullscreen; encrypted-media" allowfullscreen scrolling="no" title="讲解视频"></iframe></div>${v.grp&&!v.t?`<p style="font-size:15px;color:var(--mute)">这一集讲 ${v.grp}</p>`:''}`}
/* ---------- writing: grid squares, faint letters to trace ---------- */
function pad(box,text,tr,cl){const cv=$('canvas',box),g=cv.getContext('2d'),ch=[...text].slice(0,6);let show=true,lines=[],cur=null;
  const cols=ch.length>3?Math.ceil(ch.length/2):ch.length,rows=Math.ceil(ch.length/cols),b=box.getBoundingClientRect(),s=Math.floor(Math.min((b.width-6)/cols,(b.height-6)/rows,230)),k=Math.min(3,devicePixelRatio||1),W=s*cols,H=s*rows;
  cv.width=W*k;cv.height=H*k;cv.style.width=W+'px';cv.style.height=H+'px';
  const paint=()=>{g.setTransform(k,0,0,k,0,0);g.clearRect(0,0,W,H);ch.forEach((c,i)=>{const x=i%cols*s,y=(i/cols|0)*s;g.strokeStyle='#dc3b35';g.lineWidth=1.5;g.setLineDash([]);g.strokeRect(x,y,s,s);g.lineWidth=1;g.strokeStyle='#efb0ac';g.setLineDash([5,5]);g.beginPath();g.moveTo(x+s/2,y);g.lineTo(x+s/2,y+s);g.moveTo(x,y+s/2);g.lineTo(x+s,y+s/2);g.stroke();
      if(show){g.fillStyle='rgba(120,110,100,.3)';g.font=`700 ${s*.84}px HandK,sans-serif`;g.textAlign='center';const m=g.measureText(c);g.fillText(c,x+s/2,y+s/2+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2)}});
    g.setLineDash([]);g.strokeStyle='#2b2622';g.lineCap=g.lineJoin='round';g.lineWidth=Math.max(5,s*.045);for(const l of lines){g.beginPath();g.moveTo(l[0][0],l[0][1]);if(l.length<2)g.lineTo(l[0][0]+.1,l[0][1]);for(let i=1;i<l.length;i++)g.lineTo(l[i][0],l[i][1]);g.stroke()}};
  const at=e=>{const r=cv.getBoundingClientRect();return[(e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height]};
  cv.onpointerdown=e=>{e.preventDefault();try{cv.setPointerCapture(e.pointerId)}catch(x){}cur=[at(e)];lines.push(cur);paint()};cv.onpointermove=e=>{if(!cur)return;e.preventDefault();cur.push(at(e));paint()};cv.onpointerup=cv.onpointercancel=()=>cur=null;
  for(const t of['touchstart','touchmove'])cv.addEventListener(t,e=>e.preventDefault(),{passive:false});
  if(tr)tr.onclick=()=>{show=!show;tr.classList.toggle('on',show);tr.textContent=show?'描红':'自己写';paint()};if(cl)cl.onclick=()=>{lines=[];paint()};paint();document.fonts?.load('700 40px HandK',text).then(paint).catch(()=>{});return{trace(v){show=v;paint()}}}
/* ---------- read along: record, compare with the recording, play back ---------- */
let rec=null,mine=null;
function talk(c){const s=c.mod==='kana'?c.w:c.ex;mine=null;return`${toks(s,c.mod==='song'?c.tg:'').replace('class="toks"','class="toks" id="tk"')}<p style="font-size:16px">${esc(c.mod==='kana'?c.wz:c.ez)}</p><div class="score" id="sc">先听标准音，再录自己的</div>
  <div class="row"><button data-say="${esc(s)}">标准音</button><button id="wd">慢速逐字</button></div><div class="row"><button id="rc" class="rec">开始录音</button></div><div class="row"><button id="me" disabled>我的录音</button><button id="cp" disabled>对比播放</button></div>`}
function wireTalk(c){const s=c.mod==='kana'?c.w:c.ex,b=$('#rc'),sc=$('#sc');
  $('#wd').onclick=async()=>{const w=$$('#tk button');for(const x of w){w.forEach(y=>y.classList.remove('now'));x.classList.add('now');if(!await say(x.dataset.say,SLOW)||!x.isConnected)break;await wait(180)}w.forEach(y=>y.classList.remove('now'))};
  const show=u=>{mine=u;$('#me').disabled=$('#cp').disabled=false;$('#me').onclick=()=>playUrl(u).catch(()=>{});$('#cp').onclick=async()=>{if(await say(s)){await wait(250);playUrl(u).catch(()=>{})}}};
  b.onclick=async()=>{if(rec)return void rec.stop();stop();if(!navigator.mediaDevices?.getUserMedia||!self.MediaRecorder)return toast('这个浏览器不能录音，请用 Safari 或 Chrome 打开');let st;
    try{st=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true}})}catch(e){return toast('没有麦克风权限，请在浏览器设置里允许')}
    if(!b.isConnected)return st.getTracks().forEach(t=>t.stop());const parts=[],r=rec=new MediaRecorder(st);r.ondataavailable=e=>e.data.size&&parts.push(e.data);
    r.onstop=async()=>{clearTimeout(r.tm);rec=null;st.getTracks().forEach(t=>t.stop());if(!b.isConnected)return;b.classList.remove('live');b.textContent='再录一次';const bl=new Blob(parts,{type:r.mimeType});show(URL.createObjectURL(bl));sc.textContent='正在打分';
      try{const v=compare(await pcm(await blob(s)),await pcm(bl));if(!sc.isConnected)return;sc.innerHTML=v==null?'没有听到声音，靠近一点再录一次':`<b>${v}</b><span>${v>=80?'很接近标准音':v>=60?'不错，再听一次标准音':'放慢一点，再试一次'}<br><small>和标准音的相似度，仅供参考</small></span>`;if(v>=80)hop($('.guard .m3'),'joy')}catch(e){sc.textContent='这次没办法打分，可以用对比播放听听看'}};
    r.start();b.classList.add('live');b.textContent='停止录音';r.tm=setTimeout(()=>r.state==='recording'&&r.stop(),12000)}}
function stopRec(){if(rec&&rec.state==='recording')rec.stop()}
const SR=16000;
async function pcm(bl){const A=self.AudioContext||self.webkitAudioContext,x=pcm.c||(pcm.c=new A());const b=await x.decodeAudioData(await bl.arrayBuffer()),o=new OfflineAudioContext(1,Math.ceil(b.duration*SR),SR),s=o.createBufferSource();s.buffer=b;s.connect(o.destination);s.start();return(await o.startRendering()).getChannelData(0)}
/* mel cepstra, mean and variance removed so that voice and microphone matter less, aligned in time */
function feats(x){const N=512,HOP=160,W=400,F=[];if(!feats.m){const mel=f=>2595*Math.log10(1+f/700),inv=m=>700*(10**(m/2595)-1),B=26,p=Array.from({length:B+2},(_,i)=>inv(mel(100)+(mel(7000)-mel(100))*i/(B+1))*N/SR);feats.m=Array.from({length:B},(_,b)=>Array.from({length:N/2},(_,k)=>k<p[b]||k>p[b+2]?0:k<p[b+1]?(k-p[b])/(p[b+1]-p[b]):(p[b+2]-k)/(p[b+2]-p[b+1])))}
  let peak=0;const en=[];for(let i=0;i+W<=x.length;i+=HOP){let e=0;for(let j=0;j<W;j++)e+=x[i+j]**2;e=Math.sqrt(e/W);en.push(e);peak=Math.max(peak,e)}if(peak<.004)return null;
  let a=en.findIndex(e=>e>peak*.08),z=en.length-1;while(z>a&&en[z]<peak*.08)z--;if(z-a<8)return null;
  for(let f=a;f<=z;f++){const re=new Float32Array(N),im=new Float32Array(N);for(let j=0;j<W;j++)re[j]=(x[f*HOP+j]-.97*(x[f*HOP+j-1]||0))*(.54-.46*Math.cos(6.28319*j/(W-1)));fft(re,im);const lm=feats.m.map(w=>{let s=1e-9;for(let k=0;k<N/2;k++)if(w[k])s+=w[k]*(re[k]*re[k]+im[k]*im[k]);return Math.log(s)});const c=[];for(let q=1;q<=12;q++){let s=0;for(let b=0;b<26;b++)s+=lm[b]*Math.cos(Math.PI*q*(b+.5)/26);c.push(s*(1+6*Math.sin(Math.PI*q/22)))}F.push(c)}
  for(let q=0;q<12;q++){let m=0,v=0;for(const f of F)m+=f[q];m/=F.length;for(const f of F)v+=(f[q]-m)**2;v=Math.sqrt(v/F.length)||1;for(const f of F)f[q]=(f[q]-m)/v}return F}
function fft(re,im){const n=re.length;for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){[re[i],re[j]]=[re[j],re[i]]}}for(let l=2;l<=n;l<<=1){const a=-6.283185307/l;for(let i=0;i<n;i+=l)for(let k=0;k<l/2;k++){const c=Math.cos(a*k),s=Math.sin(a*k),p=i+k,q=p+l/2,x=re[q]*c-im[q]*s,y=re[q]*s+im[q]*c;re[q]=re[p]-x;im[q]=im[p]-y;re[p]+=x;im[p]+=y}}}
function dist(A,B){const n=A.length,m=B.length;let p=new Float64Array(m+1).fill(1e9),l=new Float64Array(m+1);p[0]=0;for(let i=1;i<=n;i++){const q=new Float64Array(m+1).fill(1e9),r=new Float64Array(m+1);for(let j=1;j<=m;j++){let d=0;for(let k=0;k<12;k++)d+=(A[i-1][k]-B[j-1][k])**2;d=Math.sqrt(d/12);const o=[p[j-1],p[j]+.15,q[j-1]+.15],w=o[0]<=o[1]&&o[0]<=o[2]?0:o[1]<=o[2]?1:2;q[j]=o[w]+d;r[j]=(w===0?l[j-1]:w===1?l[j]:r[j-1])+1}p=q;l=r}return p[m]/l[m]}
function compare(a,b){const A=feats(a),B=feats(b);if(!A||!B)return null;return toScore(dist(A,B),B.length/A.length)}
function toScore(d,ratio){const pace=Math.max(0,Math.abs(Math.log(ratio))-.5)*30;return Math.round(Math.max(5,Math.min(100,SC_A-SC_B*d-pace)))}
const SC_A=228,SC_B=155; /* fitted on other speakers saying the same sentence and different ones */
/* ---------- end of chapter: listen, write the meaning, write the word, judge ---------- */
function solid(i){const cs=ses.cards;ses.sol=i;if(i>=cs.length)return finish();const c=cs[i],hand=c.mod==='word'||c.mod==='kana';let shown=false;
  const dr=()=>{shell('巩固','',`${i+1}/${cs.length}`,`<section class="card"><div class="guard">${mascot(guard)}</div><div class="head">${spk(c.say)}<div>${shown?`<p class="ko" style="font-size:${size(c.ko,40,22)}px">${esc(c.ko)}</p><p class="p">${esc(c.mod==='kana'?c.zh+' '+c.r:c.zh)}</p>`:`<p class="p">听读音，写出${c.mod==='kana'?'字母':'中文意思'}</p>`}</div></div>${c.mod==='kana'?'':`<input class="ans" id="an" placeholder="写中文翻译" autocomplete="off" enterkeyhint="done">`}
   ${hand?`<div class="pad"><canvas></canvas></div>`:`<div class="body">${shown?`<div class="ex">${toks(c.ex)}<div class="z">${esc(c.ez)}</div></div>`:''}</div>`}<div class="row">${hand?'<button id="cl">清空重写</button>':''}<button id="sh">${shown?'答案已显示':'显示答案'}</button></div><div class="two"><button class="no">还没记住</button><button class="yes">记住了</button></div></section>`,
   `<button id="pv" ${i?'':'disabled'}>上一张</button><button data-go="${ses.mod==='song'?'fun':'home'}">${ses.mod==='song'?'兴趣练习':'目录'}</button><button id="nx">下一张</button>`);
   const p=hand?pad($('.pad'),strip(c.ko)||c.ko,null,$('#cl')):null;p?.trace(shown);$('#sh').onclick=()=>{const v=$('#an')?.value;shown=true;dr();if($('#an'))$('#an').value=v};$('#pv').onclick=()=>solid(i-1);$('#nx').onclick=()=>solid(i+1);
   $('.yes').onclick=()=>{learn(c.id);const r=S.cards[c.id];if(r.t){delete r.t;r.d=plus(1);save()}solid(i+1)};$('.no').onclick=()=>{learn(c.id);grade(c.id,false);solid(i+1)}};dr()}
function finish(){const{mod,ch}=ses,cs=ch?chapters(mod):[],nx=ch&&cs[cs.findIndex(c=>c.id===ch)+1];if(ch){S.done[ch]=day();save()}effect(true,guard,2200);
  shell('学完了','','',`<div class="empty"><div class="pic">${mascot(guard)}</div><b>${ch?esc(CH[ch].name):'今日新卡'}</b><p>这些卡明天会出现在复习里。</p></div>`,`<button id="ag">再学一次</button><button data-go="${mod==='song'?'fun':'home'}">${mod==='song'?'兴趣练习':'目录'}</button><button class="go" id="nx" ${nx?'':'disabled'}>下一章</button>`);
  $('#ag').onclick=()=>ch?study(mod,ch):today();$('#nx').onclick=()=>nx&&study(mod,nx.id)}
/* ---------- review ---------- */
function review(){ses=null;const d=ready(),all=due().length;theme(CFG.pages.review);
  shell('复习','',`今天 ${all} 张`,`<div class="empty"><div class="pic">${mascot(CFG.pages.review)}</div><b>${all?`今天要复习 ${all} 张`:'今天复习完了'}</b><p>${d.length?'先复习，再学新的。':all?'没记住的卡，大约 10 分钟后会再出现。':'学过的卡会在第二天出现，之后隔 1、3、7、15、30 天。'}</p>${d.length?'<button class="go" id="st" style="font-size:20px;min-width:180px">开始复习</button>':''}</div>`);
  if(d.length)$('#st').onclick=()=>{ses={mode:'review',mod:'review',list:d.map(c=>({c})),i:0};draw()}}
/* ---------- interests ---------- */
function fun(){shell('兴趣练习','','',`<div class="three">${[['song','歌手歌曲',`${inMod('song').length} 句真实歌词`,'chan'],['anime','动画片','','suho'],['drama','韩剧','','kai']].map(([k,t,s,m])=>`<button data-f="${k}"><span>${t}${s?`<small>${s}</small>`:''}</span><span class="pic">${mascot(CFG.mascots[m]?m:CFG.main).replaceAll('button','span')}</span></button>`).join('')}</div>`);
  $$('[data-f]').forEach(b=>b.onclick=()=>b.dataset.f==='song'?study('song'):clips(b.dataset.f))}
function clips(k){if(inMod(k).length)return study(k);shell(k==='anime'?'动画片':'韩剧','','',`<div class="empty"><div class="pic">${mascot(guard)}</div><b>片段还在准备</b><p>台词要逐句对过影片才会放进来。</p></div>`,'<button data-go="home">目录</button><button data-go="fun">兴趣练习</button><button disabled>下一张</button>')}
/* ---------- matching game ---------- */
const PER=6,allWords=DATA.cards.filter(c=>c.mod==='word'),names=Object.keys(CFG.mascots);
const levels=()=>{const ok=new Set(open().map(c=>c.id)),r=[];for(let i=0;i+PER<=allWords.length;i+=PER){const w=allWords.slice(i,i+PER);if(!w.every(c=>ok.has(c.id)))break;r.push(w)}return r};
const lvId=w=>w[0].id,keeper=n=>names[(n*2+1)%names.length];
const nowLv=L=>{const i=L.findIndex(w=>!S.levels[lvId(w)]);return i<0?L.length-1:i};
function tree(){const L=levels(),now=nowLv(L),gap=96,H=L.length*gap+150,W=Math.min(520,innerWidth)-24,X=i=>W/2+(i%2?1:-1)*W*(.2+.08*(i%3)),Y=i=>H-90-i*gap;theme(CFG.pages.match);
  let b='';for(let i=0;i<L.length;i++){const y=Y(i)+34;b+=`<path d="M${W/2} ${y+18} Q${(W/2+X(i))/2} ${y+6} ${X(i)} ${Y(i)}" stroke-width="${11-4*i/L.length}"/>`}
  let lf='';for(let i=0;i<L.length*3;i++){const y=H-80-i*gap/3,s=i%2?1:-1,x=W/2+s*(26+(i*37%60));lf+=`<ellipse cx="${x}" cy="${y}" rx="13" ry="7" transform="rotate(${s*-32} ${x} ${y})"/>`}
  shell('消消乐','','',`<div class="tree"><div class="in" style="height:${H}px"><svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><path d="M${W/2-22} ${H} Q${W/2-10} ${H/2} ${W/2-5} 40 L${W/2+5} 40 Q${W/2+10} ${H/2} ${W/2+22} ${H}z" fill="#8a5a3a" stroke="#2b2622" stroke-width="2"/><g fill="none" stroke="#8a5a3a" stroke-linecap="round">${b}</g><g fill="#7fbf57" stroke="#3f6b1e" stroke-width="1.5">${lf}</g></svg>
   ${L.map((w,i)=>{const s=S.levels[lvId(w)];return`<button class="lv ${i===now&&!s?'now':i>now?'lock':''}" style="left:${X(i)}px;top:${Y(i)}px" data-l="${i}" ${i>now?'disabled':''} aria-label="第${i+1}关">${i+1}${s?`<small>${'★'.repeat(s.st)}</small>`:''}</button>`}).join('')}<div class="gd" style="left:${X(now)>W/2?8:W-78}px;top:${Y(now)-46}px">${mascot(keeper(now))}</div></div></div>`,'<button data-go="home">目录</button><button class="go" id="nw" style="grid-column:span 2">回到当前关</button>');
  const f=sm=>$('.tree').scrollTo({top:Y(now)-$('.tree').clientHeight/2,behavior:sm?'smooth':'auto'});f();$('#nw').onclick=()=>f(1);$$('.lv').forEach(x=>x.onclick=()=>play(+x.dataset.l))}
function play(n){const w=levels()[n],T=shuffle(w.flatMap(c=>[{c,k:1},{c,k:0}])),k=keeper(n);theme(k);let sel=null,err=0,left=w.length,t0=Date.now();
  shell(`第 ${n+1} 关`,'','',`<div class="grid">${T.map(t=>`<button class="${t.k?'':'z'}">${esc(t.k?t.c.ko:t.c.zh.replace(/（.*?）/g,m=>m.length>8?'':m))}</button>`).join('')}</div>`,'<button data-go="match">关卡</button><button id="ag" style="grid-column:span 2">重来</button>');$('#ag').onclick=()=>play(n);
  const B=$$('.grid button');B.forEach((b,i)=>b.onclick=()=>{const t=T[i];say(t.c.say);if(t.ok)return;if(sel===i){b.classList.remove('sel');sel=null;return}if(sel==null||T[sel].k===t.k){if(sel!=null)B[sel].classList.remove('sel');sel=i;b.classList.add('sel');return}
    const o=B[sel],u=T[sel];sel=null;o.classList.remove('sel');if(u.c===t.c){t.ok=u.ok=1;for(const x of[b,o])x.classList.add('done');if(!--left)setTimeout(()=>B[0].isConnected&&win(n,w,err,(Date.now()-t0)/1e3,k),900)}else{err++;for(const x of[b,o]){x.classList.add('err');setTimeout(()=>x.classList.remove('err'),650)}}})}
function win(n,w,err,sec,k){const score=Math.max(100,1000-err*60-Math.max(0,Math.round(sec)-20)*5),st=err<=1?3:err<=4?2:1,id=lvId(w),old=S.levels[id];S.levels[id]={st:Math.max(st,old?.st||0),sc:Math.max(score,old?.sc||0)};save();const L=levels();
  shell(`第 ${n+1} 关过关`,'','',`<div class="win"><div><div class="stars">${'★'.repeat(st)}<i>${'★'.repeat(3-st)}</i></div><b style="font-size:22px">${score} 分</b></div><div class="snap">${w.map((c,i)=>`<div><div class="pic">${mascot(names[(n+i)%names.length])}</div><p class="ko" style="font-size:${size(c.ko,58)}px">${esc(c.ko)}</p><p style="margin:0;font-size:20px;font-weight:700">${esc(c.zh)}</p><p class="pr" style="margin:0;color:var(--d)">[${esc(c.pron)}] ${esc(c.rom)}</p><div class="row">${spk(c.say)}</div>${toks(c.ex)}<p style="margin:0">${esc(c.ez)}</p><div class="row"><button data-say="${esc(c.ex)}">整句</button><button data-say="${esc(c.ex)}" data-rate="${SLOW}">慢速整句</button></div></div>`).join('')}</div><div class="row"><button id="l">上一张</button><button id="r">下一张</button></div></div>`,`<button data-go="match">关卡</button><button id="ag">重玩</button><button class="go" id="nx" ${L[n+1]?'':'disabled'}>下一关</button>`);
  const s=$('.snap'),mv=d=>s.scrollBy({left:d*(s.clientWidth+10),behavior:'smooth'});$('#l').onclick=()=>mv(-1);$('#r').onclick=()=>mv(1);$('#ag').onclick=()=>play(n);$('#nx').onclick=()=>L[n+1]&&play(n+1);effect(true,k,2800)}
/* ---------- backup ---------- */
function backup(){const data=JSON.stringify({site:SITE,saved:new Date().toISOString(),data:S}),name=`${SITE}-${day()}.json`;const d=dialog(`<h2>存档</h2><p>进度只存在这支手机的这个浏览器里。换手机、清缓存之前，先导出一份。</p><p>从桌面图标打开和从浏览器打开，进度是分开的。固定用一种，要换的话先导出再导入。</p><button class="go" id="xf">导出存档</button><button id="xc">复制存档文字</button><button id="if">导入存档文件</button><input type="file" id="fi" accept=".json,application/json,text/plain" hidden><textarea id="tx" placeholder="或者把存档文字贴在这里"></textarea><button id="it">用文字导入</button><button data-x>关闭</button>`);
  $('#xf',d).onclick=async()=>{const f=new File([data],name,{type:'application/json'});try{if(navigator.canShare?.({files:[f]})&&/iP(hone|ad)|Android/i.test(navigator.userAgent)){await navigator.share({files:[f]});return}}catch(e){if(e.name==='AbortError')return}const a=document.createElement('a');a.href=URL.createObjectURL(f);a.download=name;a.click();toast('存档已导出')};
  $('#xc',d).onclick=()=>navigator.clipboard.writeText(data).then(()=>toast('已复制，请贴到备忘录保存'),()=>{$('#tx',d).value=data;$('#tx',d).select();toast('请长按全选后复制')});
  $('#if',d).onclick=()=>$('#fi',d).click();$('#fi',d).onchange=async e=>{if(e.target.files[0])imp(await e.target.files[0].text())};$('#it',d).onclick=()=>imp($('#tx',d).value);
  function imp(t){let o;try{o=JSON.parse(t)}catch(e){return toast('这不是完整的存档')}if(!valid(o.data))return toast('这不是完整的存档');if(o.site!==SITE)return toast('这是另一个版本的存档，不能导入');
    const q=dialog(`<h2>要换成这份存档吗？</h2><p>存档里有 ${o.data.days.length} 天、${Object.keys(o.data.cards).length} 张卡。现在这支手机上的进度（${S.days.length} 天、${Object.keys(S.cards).length} 张卡）会被取代。</p><div class="two"><button data-x>取消</button><button class="go" id="yes">导入</button></div>`);$('#yes',q).onclick=()=>{S={...blank(),...o.data};checkin();save();q.remove();d.remove();go('home');toast('已导入')}}}
/* ---------- start ---------- */
document.addEventListener('gesturestart',e=>e.preventDefault());
addEventListener('keydown',e=>{if(!ses||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;const b=e.key==='ArrowRight'?$('#nx'):e.key==='ArrowLeft'?$('#pv'):null;if(b&&!b.disabled)b.click()});
let shownDay=day();document.addEventListener('visibilitychange',()=>{if(!document.hidden&&day()!==shownDay){shownDay=day();checkin();if(page==='home'||page==='review')go(page)}});
if('serviceWorker'in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js').catch(()=>{});
{const h=location.hash.slice(1);go(PAGES.some(p=>p[0]===h)?h:'home')}
