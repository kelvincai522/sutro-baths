const byId=id=>document.getElementById(id);
const text=(id,copy)=>{byId(id).textContent=copy};
const show=(id,ok)=>{byId(id).hidden=!ok};
const pressed=(el,value)=>el.setAttribute('aria-pressed',String(value));
const asset=(k,i)=>assets[k+'-'+i];
const pad=n=>String(n).padStart(2,'0');
const clamp=(v,min,max)=>Math.min(max,Math.max(min,v));
const box=byId('glass'),canvas=byId('image'),context=canvas.getContext('2d',{alpha:false,willReadFrequently:true});
const roll=byId('roll'),range=byId('slider'),help=byId('instructions');
const find=(k)=>items.find(d=>d.k===k);
const map=[items.filter(d=>d.frame),items.filter(d=>!d.frame)];
const marks=[0,0];
let photo=0,index=0,k=items[0].k,item=items[0],views=[],generation=0,lens=4,mode=0,reversed=false,fit=76,zoom=false;
let drag=null,ready=false,monoCache=null;
const current=()=>map[photo];
const last=()=>photo?1:8;
const composite=()=>mode===1||mode===2;
function selected(){
 const n=pad(index+1),all=pad(current().length);
 text('number',n+' / '+all);
 let active;
 [...roll.children].forEach((b,i)=>{
  if(i===index){active=b;b.setAttribute('aria-current','true')}
  else b.removeAttribute('aria-current');
 });
 if(active){
  const left=active.offsetLeft-roll.offsetLeft,right=left+active.clientWidth;
  if(left<roll.scrollLeft+3)roll.scrollLeft=left-4;
  if(right>roll.scrollLeft+roll.clientWidth-4)roll.scrollLeft=right-roll.clientWidth+4;
 }
}
function strip(){
 roll.replaceChildren();roll.classList.toggle('collection',Boolean(photo));
 current().forEach((e,i)=>{
  const a=document.createElement('button'),img=document.createElement('img'),n=document.createElement('span');
  a.type='button';a.title=e.title;a.dataset.id=e.k;
  a.setAttribute('aria-label',pad(i+1)+'. '+e.title);
  img.src=asset(e.k,'thumb');img.alt='';img.draggable=false;n.textContent=pad(i+1);
  a.append(img,n);a.addEventListener('click',()=>pick(e.k));
  roll.appendChild(a);
 });
}
function copy(){
 const other=find(item.target);
 text('date',photo?('Stereo card   /   '+item.year):('Blender   /   '+item.stamp));
 text('title',item.title);text('story',item.description);
 text('kind',photo?'Related render':'Related photograph');
 text('target-name',other.title);byId('target-thumb').src=asset(other.k,'thumb');
 text('credit',photo?'Library of Congress   /   Prints and Photographs Division':'An original Blender reconstruction');
 const a=byId('record');
 a.textContent=photo?'Library of Congress record ↗':'Find this moment in the film ↗';
 a.href=item.url;a.target='_blank';a.rel='noreferrer noopener';a.title=photo?item.record:item.title;
 text('source',photo?item.credit+'  ·  '+item.year+'  ·  '+item.code:'Frame '+item.frame+'  ·  9 camera positions');
 text('creditcode',photo?'LC   /   '+item.code:'');
 text('detail',photo?'Lenses':'Explore');
 byId('related').setAttribute('aria-label',byId('kind').textContent+'. '+other.title);
 document.title=item.title+' · Sutro Baths stereoscope';
}
function order(){
 pressed(byId('swap'),reversed);
 const label=mode===1?(reversed?'Crossed':'Parallel'):(reversed?'Red on right':'Red on left');
 text('order',label);
}
function position(n,refresh=true){
 lens=clamp(Math.round(n),0,last());
 if(mode===0){
  range.value=lens;
  range.setAttribute('aria-valuetext',lens===4?'Center view':'Position '+(lens+1)+' of 9');
  pressed(byId('left'),lens===0);
  pressed(byId('right'),lens===1);
 }
 if(refresh)draw();
}
function config(nextMode=mode){
 mode=nextMode;if(mode===3&&!photo)mode=0;
 show('whole',Boolean(photo));
 document.querySelectorAll('.modes button').forEach(b=>pressed(b,+b.dataset.mode===mode));
 box.classList.toggle('look',mode===0);
 box.classList.toggle('photo',Boolean(photo));
 box.classList.toggle('pair',mode===1);
 box.classList.toggle('fullcard',mode===3);
 show('travel',mode===1||(mode===0&&!photo));
 show('eyes',mode===0&&photo);show('reversed',mode===2);
 show('creditcode',mode===3);
 const pair=mode===1;
 if(pair){
  byId('travel').appendChild(byId('swap'));
 }else{byId('reversed').prepend(byId('swap'))}
 show('centre',!pair);
 show('swap',composite());
 range.min=pair?18:0;range.max=pair?100:8;range.value=pair?fit:lens;
 range.setAttribute('aria-label',pair?'Pair width':'Camera position');
 range.parentElement.classList.toggle('stepped',!pair);
 text('start',pair?'Width':'Left');
 text('finish',pair?(reversed?'Crossed':'Parallel'):'Right');
 if(pair)range.setAttribute('aria-valuetext',fit+' percent');
 byId('glass').style.setProperty('--fit',fit+'%');
 order();position(lens,false);
 text('instruction',[
   photo?'Select a lens or tap the picture to switch between the two original viewpoints.':'Drag the picture or move the slider to look around this still moment.',
   'Adjust the width to fit a stereo viewer. Swap eyes for a crossed pair.',
   'Use red and cyan glasses, with the red filter on the '+(reversed?'right.':'left.'),
   'The complete scan, including the printed mount. Save it or open the catalog for a closer look.'
 ][mode]);
 draw();
}
function tint(a,b){
 const w=a.naturalWidth,h=a.naturalHeight;
 if(!monoCache){
  const tmp=document.createElement('canvas');tmp.width=w;tmp.height=h;
  const t=tmp.getContext('2d',{alpha:false,willReadFrequently:true});
  function luminance(img){
   t.drawImage(img,0,0);
   const q=t.getImageData(0,0,w,h).data;
   const lum=new Uint8ClampedArray(w*h);
   for(let j=0,i=0;j<q.length;j+=4,i++)lum[i]=.2126*q[j]+.7152*q[j+1]+.0722*q[j+2];
   return lum;
  }
  monoCache=[luminance(a),luminance(b)];
 }
 const pair=monoCache,L=pair[reversed?1:0],R=pair[reversed?0:1];
 const pixel=context.createImageData(w,h),data=pixel.data;
 for(let j=0,i=0;j<data.length;j+=4,i++){
  data[j]=L[i];data[j+2]=data[j+1]=R[i];data[j+3]=255;
 }
 context.putImageData(pixel,0,0);
}
function draw(){
 if(!ready)return;
 const L=views[photo?0:3],R=views[photo?1:5],single=views[mode===3?2:lens],first=composite()?L:single;
 const w=first.naturalWidth,h=first.naturalHeight;
 const wide=mode===1?w*2:w;
 if(canvas.width!==wide||canvas.height!==h){canvas.width=wide;canvas.height=h}
 if(mode===1){
  context.drawImage(reversed?R:L,0,0);context.drawImage(reversed?L:R,w,0);
 }else if(mode===2)tint(L,R);
 else context.drawImage(single,0,0);
 const alt=[photo?(lens?'Right eye':'Left eye'):('Camera position '+(lens+1)+' of 9'),(reversed?'Crossed':'Parallel')+' stereo pair','Red and cyan stereo view','Complete original card'][mode];
 canvas.setAttribute('aria-label',item.title+'. '+item.description+' '+alt+'.');
 canvas.dataset.current=k+'-'+mode+'-'+lens;
}
function notice(s){
 if(s)text('notice',s);
 show('notice',!!s);
}
async function read(url){
 const img=new Image();
 img.decoding='async';img.src=url;
 if(img.decode)await img.decode();
 else await new Promise((ok,no)=>{img.onload=ok;img.onerror=no});
 return img;
}
async function pick(key,updateHash=true){
 if(!find(key))key=items[0].k;
 const id=++generation;
 k=key;item=find(k);
 if(drag)drag=null;
 ready=false;monoCache=null;views=[];
 photo=item.frame?0:1;
 index=current().findIndex(i=>i.k===k);marks[photo]=index;
 lens=photo?0:4;
 if(!roll.children.length||!roll.children[index]||roll.children[index].dataset.id!==k)strip();
 selected();copy();
 pressed(byId('renders'),!photo);pressed(byId('photos'),photo);
 config();
 if(updateHash&&location.hash!=='#'+key){
  try{history.replaceState(null,'','#'+key)}catch(_){}
 }
 box.setAttribute('aria-busy','true');notice('Loading the view…');byId('save').disabled=true;
 try{
  const angles=photo?[0,1,'full']:[0,1,2,3,4,5,6,7,8];
  const images=await Promise.all(angles.map(i=>read(asset(k,i))));
  if(id!==generation)return;
  views=images;ready=true;
  draw();
  box.setAttribute('aria-busy','false');notice('');byId('save').disabled=false;
 }catch(e){
  if(id===generation){notice('This picture did not open. Try a recent browser.');box.setAttribute('aria-busy','false')}
  console.error(e);
 }
}
function change(inc){
 const a=current();
 pick(a[(index+a.length+inc)%a.length].k);
}
function slide(sign){
 if(mode===1){
  fit=clamp(fit+sign,18,100);range.value=fit;
  range.setAttribute('aria-valuetext',fit+' percent');box.style.setProperty('--fit',fit+'%');return;
 }
 if(mode===0)position(lens+sign);
}
function expand(b){
 zoom=b;
 document.body.classList.toggle('wide',b);
 pressed(byId('large'),b);
 const s=b?'Return to gallery (Escape)':'Enlarge view (F)';
 byId('large').title=s;byId('large').setAttribute('aria-label',s);
 byId('corners').setAttribute('d',b?'M9 2V9H2M22 9H15V2M15 22V15H22M2 15H9V22':'M2 9V2H9M15 2H22V9M22 15V22H15M9 22H2V15');
 for(const el of document.querySelectorAll('header,.bar,aside,#roll,footer'))el.inert=b;
 byId('large').focus({preventScroll:true});
 if(!b)selected();
}
range.addEventListener('input',()=>{if(mode===1)slide(+range.value-fit);else position(+range.value)});
byId('centre').onclick=()=>position(4);
byId('left').onclick=()=>position(0);
byId('right').onclick=()=>position(1);
byId('previous').onclick=()=>change(-1);
byId('next').onclick=()=>change(1);
byId('renders').onclick=()=>pick(map[0][marks[0]].k);
byId('photos').onclick=()=>pick(map[1][marks[1]].k);
byId('related').onclick=()=>{
 pick(item.target);window.scrollTo({top:0,behavior:'instant'});byId('title').setAttribute('tabindex','-1');byId('title').focus({preventScroll:true});
};
byId('help').onclick=()=>{help.showModal();help.scrollTop=0};
help.addEventListener('click',e=>{
 if(e.target!==help)return;
 const r=help.getBoundingClientRect();
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)help.close();
});
byId('swap').onclick=()=>{reversed=!reversed;config();byId('swap').focus({preventScroll:true})};
byId('large').onclick=()=>expand(!zoom);
byId('save').onclick=()=>{
 if(!ready)return;
 const kind=[photo?(lens?'right-eye':'left-eye'):('position-'+(lens+1)),reversed?'crossed-pair':'parallel-pair',reversed?'red-right':'red-left','whole-card'][mode];
 const source=photo?'LOC-'+item.code:'frame-'+item.frame;
 canvas.toBlob(blob=>{
  if(!blob)return;
  const link=document.createElement('a');link.href=URL.createObjectURL(blob);
  link.download='Sutro-Baths-'+source+'-'+kind+'.png';link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),8000);
 },'image/png');
};
document.querySelectorAll('[data-mode]').forEach(b=>b.addEventListener('click',()=>config(+b.dataset.mode)));
canvas.addEventListener('pointerdown',e=>{
 if(!ready||mode!==0||e.button!==0||!e.isPrimary)return;
 drag={x:e.clientX,y:e.clientY,i:lens,id:e.pointerId};canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener('pointermove',e=>{
 if(!drag||e.pointerId!==drag.id||mode!==0)return;
 const x=e.clientX-drag.x;
 if(photo){if(Math.abs(x)>12)position(x>0?1:0)}
 else position(drag.i+x*14.5/Math.max(205,canvas.getBoundingClientRect().width));
});
canvas.addEventListener('pointerup',e=>{
 if(!drag||e.pointerId!==drag.id)return;
 if(photo&&mode===0&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<9)position(1-lens);
 drag=null;
});
canvas.addEventListener('lostpointercapture',()=>{drag=null});
canvas.addEventListener('pointercancel',()=>{drag=null});
window.addEventListener('hashchange',()=>{const h=location.hash.slice(1);if(find(h)&&h!==k)pick(h,false)});
document.addEventListener('keydown',e=>{
 if(e.altKey||e.metaKey||e.ctrlKey||e.shiftKey||e.defaultPrevented||help.open)return;
 if((e.key==='ArrowRight'||e.key==='ArrowLeft')&&e.target!==range){
  change(e.key==='ArrowRight'?1:-1);
 }else if(e.key===','||e.key==='.')slide(e.key==='.'?1:-1);
 else if(e.key==='Escape'&&zoom)expand(false);
 else if(e.key.toLowerCase()==='f')expand(!zoom);
 else if(e.key==='?'&&!zoom)help.showModal();
 else return;
 e.preventDefault();
});
pick(location.hash.slice(1),false);
