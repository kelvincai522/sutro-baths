'use strict';
const $ = id => document.getElementById(id);
const all = query => Array.from(document.querySelectorAll(query));
const pad = i => String(i).padStart(2,'0');
const tc = f => pad(Math.floor((f-1)/1440))+':'+pad(Math.floor((f-1)/24)%60)+':'+pad((f-1)%24);
const clipped = (n,lo,hi) => Math.max(lo,Math.min(n,hi));
const text = (id,content) => {if($(id).textContent!==content)$(id).textContent=content};
const node = (t,s,c='') => {const d=document.createElement(t);d.textContent=s;if(c)d.className=c;return d};
const query = window.matchMedia('(max-width:740px)');
const movie = $('movie');
const marks = all('[data-goto]'), map = document.querySelector('.mapbox');
const reduced = window.matchMedia('(prefers-reduced-motion:reduce)');
const thumbs = all('.st');
function nearest(f){
 return pictures.reduce((p,q) => Math.abs(f-p.mark)<=Math.abs(f-q.mark)?p:q);
}
function scrollToFilm(){ $('film').scrollIntoView({behavior:reduced.matches?'instant':'smooth',block:'start'}) }
function playQuietly(){ const attempt=movie.play();if(attempt)attempt.catch(()=>{}); }
let frame=1, chapter=-1, tx=0, offline=false, trackVideo=false, filePos=0, desiredPlay=false, lastURL='', objectURL='', local=false;
let chosen=0, latestChoice=0, generation=0;
const res=all('.res');
const unavailable=new Set();
function move(f,force=false){
 f=clipped(Math.floor(f),1,1440);
 let fallbackChapter=-1;
 if(offline){
  const markerIndex=viewList.findIndex(it=>it.frame===f);
  const selection=markerIndex>=0?pictures[[0,1,2,3,5,6,7,8,9,10,11][markerIndex]]:nearest(f);
  latestChoice=selection.i;
  fallbackChapter=[0,1,2,3,3,4,5,6,7,8,9,10][selection.i];
  f=selection.mark;
 }
 if(!force && f===frame)return;
 frame=f;
 const [x,y,z,angle,lens,meters]=path[f-1];
 $('plan-cone').setAttribute('transform','translate('+x+' '+y+') rotate('+angle+')');
 const a=18/lens, radius=112/Math.sqrt(1+a*a);
 $('fan').setAttribute('d','M0 0 L'+(-radius*a)+' '+(-radius)+' L'+radius*a+' '+(-radius)+' Z');
 $('camera').setAttribute('transform','translate('+x+' '+y+')');
 $('plan-cone').style.opacity=z<0?'.4':'1';
 text('height',Math.abs(z).toFixed(1)+' m '+(z<0?'below':'above'));
 text('lens',Math.round(lens)+' mm');
 text('distance',Math.round(meters)+' m traveled');
 text('time',tc(f));
 $('priorFrame').disabled=(f===1);
 $('nextFrame').disabled=(f===1440);
 let n=0;
 for(let i=0;i<viewList.length;i++){if(viewList[i].frame<=f)n=i}
 if(fallbackChapter>=0)n=fallbackChapter;
 const p=viewList[n];
 const exact=viewList.some(mark=>Math.hypot(path[mark.frame-1][0]-x,path[mark.frame-1][1]-y)<25);
 $('beacon').style.display=exact?'none':'';
 $('camera').querySelector('circle').setAttribute('stroke',z<0?'#9fe9e1':'#ffefb4');
 if(chapter!==n||force){
  chapter=n;
  text('scene-name',p.title);
  text('note',p.note);
  $('prev').disabled=(n===0);
  $('nxt').disabled=(n===viewList.length-1);
  marks.forEach(b=>{
   const sel=+b.dataset.goto===p.frame;
   b.classList.toggle('selected',sel);
   if(sel)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current');
  });
 }
 if(offline){
  const pic=pictures[latestChoice];
  $('backup').src=thumbs[pic.i].src;
  $('backup').alt=pic.alt;
  $('standalone').setAttribute('aria-label','Enlarge '+pic.name);
  text('format',pic.name+'  /  '+pic.time);
 }
}
const caption=$('audioCaptions');
function subtitleTracks(){
 return Array.from(movie.textTracks).filter(t=>t.kind==='captions'||t.kind==='subtitles');
}
function markCaptions(){
 const active=subtitleTracks().filter(t=>t.mode==='showing');
 // Some players expose both the timed text in the MP4 and the offline WebVTT track.
 if(active.length>1){
  const use=active.includes(caption.track)?caption.track:active[0];
  for(const track of active)if(track!==use)track.mode='disabled';
 }
 $('sounds').setAttribute('aria-pressed',String(active.length>0));
}
movie.textTracks.addEventListener('change',markCaptions);
movie.textTracks.addEventListener('addtrack',markCaptions);
movie.textTracks.addEventListener('removetrack',markCaptions);
$('sounds').addEventListener('click',()=>{
 const active=subtitleTracks().filter(t=>t.mode==='showing');
 if(active.length)active.forEach(t=>t.mode='disabled');
 else caption.track.mode='showing';
 markCaptions();
});
function singleFrame(inc){
 if(offline || movie.readyState<1 || document.querySelector('dialog[open]'))return;
 movie.pause();
 gotoFrame(clipped(frame+inc,1,1440));
}
$('priorFrame').addEventListener('click',()=>singleFrame(-1));
$('nextFrame').addEventListener('click',()=>singleFrame(1));
document.addEventListener('keydown',evt=>{
 if(evt.altKey||evt.metaKey||evt.ctrlKey||evt.shiftKey||evt.defaultPrevented)return;
 if(offline||document.body.classList.contains('bigmap')||document.querySelector('dialog[open]'))return;
 if(evt.target.closest('input,textarea,select,[contenteditable]'))return;
 const r=movie.getBoundingClientRect();
 if(r.bottom<0||r.top>innerHeight)return;
 if(evt.key===','||evt.key==='.'){
   evt.preventDefault();
   singleFrame(evt.key==='.'?1:-1);
 }
});
function gotoFrame(f){
 move(f,true);
 filePos=(frame-1+.06)/24;
 if(!offline&&movie.readyState>=1){
  movie.currentTime=clipped(filePos,0,Math.max(0,movie.duration-.94/24));
 }
}
function fromTime(t){
 if(!trackVideo || offline || !Number.isFinite(t) || movie.seeking)return;
 move(Math.min(1440,1+Math.floor(t*24+.0004)));
}
function refresh(){
 if(movie.paused || movie.ended || offline)return;
 fromTime(movie.currentTime);
 tx=requestAnimationFrame(refresh);
}
movie.addEventListener('playing',()=>{cancelAnimationFrame(tx);tx=requestAnimationFrame(refresh)});
movie.addEventListener('pause',()=>{cancelAnimationFrame(tx);fromTime(movie.currentTime)});
movie.addEventListener('timeupdate',()=>fromTime(movie.currentTime));
movie.addEventListener('seeked',()=>fromTime(movie.currentTime));
movie.addEventListener('ended',()=>{cancelAnimationFrame(tx);move(1+Math.floor(movie.duration*24-.0004),true)});
function setMode(fallback){
 offline=fallback;
 movie.hidden=fallback;
 $('standalone').hidden=!fallback;
 $('offline').hidden=!fallback;
 document.querySelector('.editions').hidden=fallback;
 document.querySelector('.filmtools').hidden=fallback;
 text('viewNam',fallback?'Still':(isProof?'Film excerpt':'The film'));
}
function stillMode(){
 trackVideo=false;setMode(true);
 text('offline','Stills mode · Place the MP4 beside this guide or choose it here.');
 move(frame,true);
}
function loadSource(url,idx,oldTime=0,wasPlaying=false){
 trackVideo=false;
 cancelAnimationFrame(tx);
 movie.pause();
 setMode(false);
 generation+=1;
 const id=generation;
 filePos=oldTime;
 desiredPlay=wasPlaying;
 lastURL=url;
 const localFile=(idx===-1);
 const keepCC=subtitleTracks().some(t=>t.mode==='showing');
 res.forEach((btn,i)=>{
  btn.classList.toggle('current',idx===i);
  btn.setAttribute('aria-pressed',idx===i?'true':'false');
  btn.disabled=unavailable.has(i);
 });
 movie.poster=startImage;
 const screening=res[idx]?.id==='editionS';
 res.forEach(btn=>btn.hidden=(screening!==(btn.id==='editionS')));
 movie.onloadedmetadata=()=>{
  if(generation!==id)return;
  const dims=movie.videoWidth===3840?'4K UHD':movie.videoWidth===1920?'1080p':movie.videoWidth===1280?'720p':movie.videoWidth+' × '+movie.videoHeight;
  const len=movie.duration;
  if(screening)text('viewNam','Screening copy');
  if(keepCC&&!subtitleTracks().some(t=>t.mode==='showing'))caption.track.mode='showing';
  markCaptions();
  text('format',Number(len.toFixed(2))+(len===1?' second':' seconds')+'  /  '+dims+'  /  24 fps');
  trackVideo=true;
  if(filePos>0)movie.currentTime=clipped(filePos,0,Math.max(0,len-.94/24));
  if(desiredPlay)playQuietly();
  move(1+Math.round(24*movie.currentTime),true);
 };
 movie.onerror=()=>{
  if(generation!==id)return;
  if(!localFile)unavailable.add(idx);
  const backup=res.findIndex((b,i)=>!unavailable.has(i));
  if(backup>=0 && !localFile)loadSource(res[backup].dataset.file,backup,filePos,desiredPlay);
  else{stillMode();if(localFile)text('offline','This file could not be played here. Choose the MP4 to follow the route.')}
 };
 movie.src=url;
 movie.load();
}
res.forEach((b,i)=>b.addEventListener('click',()=>{
 if(!b.classList.contains('current'))loadSource(b.dataset.file,i,movie.currentTime,!movie.paused)
}));
$('local').addEventListener('change',e=>{
 const file=e.target.files[0];
 if(!file)return;
 if(objectURL)URL.revokeObjectURL(objectURL);
 objectURL=URL.createObjectURL(file);
 loadSource(objectURL,-1,(frame-1)/24,!movie.paused);
 e.target.value='';
});
function mapState(expand){
 document.body.classList.toggle('bigmap',expand);
 const label=expand?'Close enlarged plan':'Enlarge the plan';
 const toggle=$('expand-map');
 toggle.setAttribute('aria-label',label);
 toggle.setAttribute('aria-pressed',String(expand));
 toggle.title=label;
 toggle.querySelector('path').setAttribute('d',expand?'M4 4L20 20M4 20L20 4':'M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6');
 if(expand){
  map.setAttribute('role','dialog');map.setAttribute('aria-modal','true');
  toggle.focus({preventScroll:true});
 }else{
  map.removeAttribute('role');map.removeAttribute('aria-modal');
  toggle.focus({preventScroll:true});
 }
}
$('expand-map').addEventListener('click',()=>mapState(!document.body.classList.contains('bigmap')));
document.addEventListener('pointerdown',ev=>{
 if(document.body.classList.contains('bigmap')&&!map.contains(ev.target)){
   ev.preventDefault();ev.stopPropagation();mapState(false)
 }
},true);
document.addEventListener('keydown',e=>{
 if(!document.body.classList.contains('bigmap'))return;
 if(e.key==='Escape'){e.preventDefault();mapState(false);return}
 if(e.key==='Tab'){
  const els=Array.from(map.querySelectorAll('button,[role="button"]'));
  if(e.shiftKey && document.activeElement===els[0]){e.preventDefault();els[els.length-1].focus()}
  if(!e.shiftKey && document.activeElement===els[els.length-1]){e.preventDefault();els[0].focus()}
 }
});
marks.forEach(b=>{
 function follow(){
  if(document.body.classList.contains('bigmap'))mapState(false);
  gotoFrame(+b.dataset.goto);
  if(query.matches && b.classList.contains('map-mark'))scrollToFilm();
 }
 b.addEventListener('click',follow);
 if(b.getAttribute('role')==='button')b.addEventListener('keydown',e=>{
  if(e.key==='Enter'||e.key===' '){e.preventDefault();follow()}
 });
});
$('prev').addEventListener('click',()=>{if(chapter>0)gotoFrame(viewList[chapter-1].frame)});
$('nxt').addEventListener('click',()=>{if(chapter<10)gotoFrame(viewList[chapter+1].frame)});
function incomingFrame(){
 const wanted=/^#frame-(\d{1,4})$/.exec(location.hash);
 return wanted?clipped(Number(wanted[1]),1,1440):0;
}
const startFrame=incomingFrame()||1;
move(startFrame,true);
const screeningIndex=res.findIndex(b=>b.id==='editionS');
const startRes=screeningIndex>=0?screeningIndex:(query.matches&&res.length>1?1:0);
loadSource(res[startRes].dataset.file,startRes,startFrame===1?0:(startFrame-1+.06)/24);
window.addEventListener('hashchange',()=>{
 const f=incomingFrame();
 if(f){movie.pause();gotoFrame(f);scrollToFilm()}
});

// Stills are embedded. When present, the original 3840-pixel files replace the reading copies.
const box=$('lightbox'),modal=box.querySelector('.modal'),photo=$('large');
let photoToken=0;
function openPrint(n){
 const k=(n+pictures.length)%pictures.length;
 const a=pictures[k];
 chosen=k;
 const token=++photoToken;
 if(!movie.paused)movie.pause();
 const thumb=thumbs[k].src;
 modal.classList.remove('zoomed');
 text('large-n',pad(k+1)+' / 12');
 text('large-title',a.name);
 text('large-caption',a.alt);
 text('large-film',offline?'Locate on plan →':'Go to '+a.time+' →');
 photo.src=thumb;photo.alt=a.alt;
 $('large-dl').href=thumb;
 $('large-dl').download='Sutro-Baths-'+pad(k+1)+'-reading-copy.jpg';
 text('large-dl','Save still ↓');
 const native=new Image();
 native.onload=()=>{
  if(photoToken!==token || native.width<3000)return;
  photo.src=native.src;
  $('large-dl').href=native.src;
  $('large-dl').download=a.url.split('/').pop();
  text('large-dl','Save 4K still ↓');
 };
 native.src=a.url;
 if(!box.open)box.showModal();
}
all('[data-still]').forEach(b=>b.addEventListener('click',()=>openPrint(+b.dataset.still)));
$('standalone').addEventListener('click',()=>openPrint(latestChoice));
$('close').addEventListener('click',()=>box.close());
$('swipel').addEventListener('click',()=>openPrint(chosen-1));
$('swiper').addEventListener('click',()=>openPrint(chosen+1));
box.addEventListener('keydown',e=>{
 if(modal.classList.contains('zoomed'))return;
 if(e.key==='ArrowLeft'){e.preventDefault();openPrint(chosen-1)}
 if(e.key==='ArrowRight'){e.preventDefault();openPrint(chosen+1)}
});
photo.addEventListener('click',e=>{
 const r=photo.getBoundingClientRect();
 const sx=clipped((e.clientX-r.x)/r.width,0,1), sy=clipped((e.clientY-r.y)/r.height,0,1);
 if(modal.classList.toggle('zoomed')){
  const area=photo.parentElement;
  area.scrollLeft=photo.clientWidth*sx-area.clientWidth*.5;
  area.scrollTop=photo.clientHeight*sy-area.clientHeight*.5;
 }
});
$('large-film').addEventListener('click',()=>{box.close();gotoFrame(pictures[chosen].mark);scrollToFilm()});

// Compare two independent frames without deforming either one.
const pairButtons=all('[data-pair]'),studies=all('.study'),mode=$('wipe-mode');
function selectStudy(n){
 pairButtons.forEach((b,i)=>b.setAttribute('aria-pressed',String(n===i)));
 studies.forEach((el,i)=>{el.hidden=i!==n});
}
function split(){
 document.querySelector('.studies').classList.toggle('split',mode.checked);
}
pairButtons.forEach((b,i)=>b.addEventListener('click',()=>selectStudy(i)));
mode.checked=query.matches;
mode.addEventListener('change',split);
studies.forEach(el=>{
 const slide=el.querySelector('input');
 const change=()=>el.style.setProperty('--pos',slide.value+'%');
 slide.addEventListener('input',change);
 change();
});
selectStudy(0);split();

// Local search of the research register. The original records open only on explicit request.
const rows=$('results'),search=$('term'),org=$('org'),subject=$('topic'),period=$('period'),selected=$('priority');
const norm=t=>t.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]/g,'');
const indexed=data.map(e=>norm(e.search));
let page=0,subset=data;
const size=10;
function drawPage(){
 const count=subset.length;
 const pages=Math.ceil(count/size);
 page=clipped(page,0,Math.max(0,pages-1));
 const a=size*page,b=Math.min(count,a+size);
 rows.replaceChildren();
 for(const entry of subset.slice(a,b)){
  const tr=document.createElement('tr');
  const i=document.createElement('td');
  i.append(node('span',entry.key,'lookup'));
  const label=document.createElement('td');
  const link=node('a',entry.label,'record');
  link.href=entry.href;link.rel="noreferrer noopener";link.target='_blank';
  link.setAttribute('aria-label',entry.label+' — open the '+entry.org+' record');
  label.append(link,node('span',entry.subject,'sub'));
  const dt=node('td',entry.date);
  const author=node('td',entry.org);
  if(entry.code)author.append(node('span','  ·  '+entry.code,'code'));
  if(entry.holder)author.append(node('span',entry.holder,'sub'));
  if(entry.album){
   const plate=node('a','Album, page '+entry.album,'sub plate');
   plate.href='Sutro-Baths-photographs.pdf#page='+entry.album;
   plate.rel='noopener';plate.target='_blank';
   plate.setAttribute('aria-label',entry.key+' in the photograph album, page '+entry.album);
   author.append(plate);
  }
  if(entry.page){
   const uri=node('a','Gallery notes','sub');
   uri.href=entry.page;uri.rel='noreferrer noopener';uri.target='_blank';
   uri.setAttribute('aria-label',entry.code+' — open gallery notes');
   author.append(uri);
  }
  tr.append(i,label,dt,author);rows.append(tr);
 }
 $('noitems').hidden=!!count;
 text('count',count?(a+1)+'–'+b+' of '+count+' records':'0 records');
 text('pagen',count?(page+1)+' / '+pages:'–');
 $('rback').disabled=!page;
 $('rnext').disabled=page+1>=pages;
}
function filter(){
 const terms=search.value.split(/\s+/g).map(norm).filter(Boolean);
 page=0;
 subset=data.filter((e,i)=>(!org.value||e.org===org.value)&&(!subject.value||e.cat===subject.value)&&(!period.value||e.era===period.value)&&(!selected.checked||e.focus)&&terms.every(q=>indexed[i].includes(q)));
 const how=$('order').value;
 if(how==='code')subset.sort((e,f)=>e.key.localeCompare(f.key,'en',{numeric:true}));
 if(how==='dates'||how==='recent'){
  const side=how==='dates'?1:-1;
  subset.sort((e,f)=>e.year&&f.year?(e.year-f.year)*side:Math.sign(f.year)-Math.sign(e.year));
 }
 drawPage();
}
$('filters').addEventListener('submit',e=>{e.preventDefault();filter()});
[org,subject,period,selected,$('order')].forEach(el=>el.addEventListener('change',filter));
search.addEventListener('input',filter);
$('clear').addEventListener('click',()=>{$('filters').reset();selected.checked=false;filter();search.focus({preventScroll:true})});
function bump(n){
 page+=n;drawPage();
 const rect=rows.parentElement.getBoundingClientRect();
 if(rect.top<0)document.querySelector('.controlrow').scrollIntoView({block:'start',behavior:reduced.matches?'instant':'smooth'});
}
$('rback').addEventListener('click',()=>bump(-1));
$('rnext').addEventListener('click',()=>bump(1));
$('csv').addEventListener('click',()=>{
 const quote=t=>'"'+String(t).replace(/"/g,'""')+'"';
 const lines=[['Index','Subject','Caption','Date','Collection','Credit','Identifier','Source URL','Key record','Gallery notes','Album page'],...data.map(e=>[e.key,e.subject,e.label,e.date,e.org,e.holder,e.code,e.href,e.focus?'Yes':'',e.page||'',e.album||''])];
 const file=new Blob(['\ufeff'+lines.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'});
 const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download='Sutro-Baths-reference-index.csv';a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),3000);
});
filter();
