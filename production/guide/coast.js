{
 const shorePlayer=document.getElementById('seaMovie');
 const shMarks=all('[data-sh]');
 if(shorePlayer) {
  const onTime=()=>{
   const t=shorePlayer.currentTime*24+1.05;
   const cue=shMarks.filter(b=>+b.dataset.sh<=t).pop();
   for(const b of shMarks)b.setAttribute('aria-current',String(b===cue));
  };
  movie.addEventListener('play',()=>shorePlayer.pause());
  shorePlayer.addEventListener('play',()=>movie.pause());
  shorePlayer.addEventListener('timeupdate',onTime);
  shorePlayer.addEventListener('seeked',onTime);
  shorePlayer.addEventListener('error',()=>{
   $('seaError').hidden=false;
   for(const b of shMarks)b.disabled=true;
  });
  for(const b of shMarks)b.addEventListener('click',()=>{
   if(shorePlayer.error)return;
   const seek=()=>{shorePlayer.currentTime=(Number(b.dataset.sh)-.94)/24};
   if(shorePlayer.readyState>=1)seek();else shorePlayer.addEventListener('loadedmetadata',seek,{once:true});
   shorePlayer.play().catch(()=>{});
   const r=shorePlayer.getBoundingClientRect();
   if(r.top<0||r.bottom>innerHeight)shorePlayer.scrollIntoView({block:'center'});
  });
  onTime();
 }
 for(const b of all('[data-cue]'))b.addEventListener('click',()=>{
  if(shorePlayer)shorePlayer.pause();
  movie.pause();
  if(shorePlayer && b.dataset.chapter==='shore'){
   const jump=()=>{shorePlayer.currentTime=(Number(b.dataset.cue)-.94)/24};
   if(shorePlayer.readyState>=1)jump();
   else if(!shorePlayer.error){
    shorePlayer.addEventListener('loadedmetadata',jump,{once:true});
    shorePlayer.preload='auto';shorePlayer.load();
   }
   shorePlayer.scrollIntoView({block:'center'});
   shorePlayer.focus({preventScroll:true});
   return;
  }
  gotoFrame(+b.dataset.cue);scrollToFilm();
  movie.focus({preventScroll:true});
 });
}
