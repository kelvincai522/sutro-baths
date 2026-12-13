{
 const scope=$('takes');
 if(scope) {
  const index=JSON.parse($('retakesData').textContent);
  const range=$('scrubDetail'),toggle=$('loopDetail'),rate=$('retSpeed'),cue=$('retFilm');
  const jumpLabel=cue.innerHTML;
  const fold=$('onscreen'),view=scope.querySelector('.retscope'),opts=scope.querySelectorAll('[data-detail]');
  const surfaces=Array.from(view.querySelectorAll('canvas'));
  const panels=surfaces.map(o=>o.getContext('2d',{alpha:false}));
  const controls=[range,rate,toggle,$('retBack'),$('retNext'),cue];
  let chosen=-1,serial=0,slot=0,loaded=[],pending=false;
  let ticker=0,playing=false;
  function halt() {
   if(ticker)cancelAnimationFrame(ticker);
   playing=false;ticker=0;
   toggle.title='Play comparison';
   toggle.setAttribute('aria-pressed','false');
   toggle.innerHTML='<span aria-hidden="true">▶</span> Play';
  }
  function display(i) {
   if(!loaded.length || pending)return;
   const n=loaded.length;
   slot=(i%n+n)%n;
   const f=index[chosen].first+slot;
   for(let q=0;q<2;q++)panels[q].drawImage(loaded[slot][q],0,0);
   const sea=index[chosen].shore;
   const chapter=sea?'the western shore':'the hall';
   range.value=String(slot);
   range.setAttribute('aria-valuetext','Frame '+f+' of '+chapter+', '+(slot+1)+' of '+n+' in the comparison');
   $('retStamp').value=tc(f);
   cue.dataset.cue=f;
   cue.setAttribute('aria-label','View frame '+f+' in '+chapter);
   cue.dataset.chapter=sea?'shore':'hall';
  }
  function run() {
   if(!loaded.length || pending)return;
   halt();
   movie.pause();const shore=$('seaMovie');if(shore)shore.pause();
   playing=true;toggle.title='Pause comparison';toggle.setAttribute('aria-pressed','true');
   toggle.innerHTML='<span aria-hidden="true">Ⅱ</span> Pause';
   let last=performance.now(),amount=0;
   const step=t=>{
    if(!playing)return;
    amount+=Math.max(0,t-last)*24*Number(rate.value)/1000;
    last=t;
    if(amount>=1){const inc=Math.floor(amount);display(slot+inc);amount-=inc}
    ticker=requestAnimationFrame(step);
   };
   ticker=requestAnimationFrame(step);
  }
  async function select(n) {
   halt();
   if(n===chosen && loaded.length && !pending){display(index[n].home-index[n].first);return}
   const id=++serial;
   chosen=n;
   const selected=index[n];
   pending=true;
   view.setAttribute('aria-busy','true');
   controls.forEach(el=>el.disabled=true);
   opts.forEach(el=>el.setAttribute('aria-pressed',String(+el.dataset.detail===n)));
   $('retCaption').textContent=selected.note;
   $('retVerdict').textContent=selected.review||'';
   $('retReaction').hidden=!selected.review;
   cue.innerHTML=selected.shore?'View in the shore film <span aria-hidden="true">↗</span>':jumpLabel;
   range.max=selected.pairs.length-1;
   try{
    const pics=selected.pairs.map(pair=>pair.map(src=>{const i=new Image();i.decoding='async';i.src=src;return i}));
    await Promise.all(pics.flat().map(i=>i.decode()));
    if(serial!==id)return;
    loaded=pics;
    pending=false;
    display(selected.home-selected.first);
    view.setAttribute('aria-busy','false');
    controls.forEach(el=>el.disabled=false);
    surfaces.forEach((el,k)=>el.setAttribute('aria-label',(k?'Revised':'Earlier')+' render. '+selected.name+'. '+selected.note));
   }catch(error){
    if(serial!==id)return;
    loaded=[];pending=false;
    $('retCaption').textContent='This browser could not open the comparison frames. The film and the photographs are available above.';
    view.setAttribute('aria-busy','false');
   }
  }
  for(const b of opts)b.addEventListener('click',()=>select(+b.dataset.detail));
  range.addEventListener('input',()=>{halt();display(+range.value)});
  toggle.addEventListener('click',()=>playing?halt():run());
  $('retBack').addEventListener('click',()=>{halt();display(slot-1)});
  $('retNext').addEventListener('click',()=>{halt();display(slot+1)});
  cue.addEventListener('click',halt);
  scope.addEventListener('keydown',e=>{
   if(e.target===rate||e.target===range||e.ctrlKey||e.metaKey||e.altKey)return;
   if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault();halt();display(slot+(e.key==='ArrowLeft'?-1:1));
   }
   if(e.key==='Escape')halt();
  });
  fold.addEventListener('toggle',()=>{if(!fold.open)halt();else if(chosen<0)select(0)});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)halt()});
  movie.addEventListener('play',halt);
  if($('seaMovie'))$('seaMovie').addEventListener('play',halt);
  if('IntersectionObserver' in window)new IntersectionObserver(items=>{if(!items[0].isIntersecting)halt()}).observe(view);
  scope.hidden=false;
  function arrival(){
   const anchor=location.hash.slice(1);
   if(!['onscreen','takes'].includes(anchor)&&!anchor.startsWith('compare-'))return false;
   const requested=index.findIndex(r=>'compare-'+r.tag===anchor);
   fold.open=true;
   select(Math.max(0,requested));
   document.fonts.ready.then(()=>requestAnimationFrame(()=>scope.scrollIntoView({block:'start'})));
   return true;
  }
  window.addEventListener('hashchange',arrival);
  if(!arrival()&&fold.open)select(0);
 }
}
