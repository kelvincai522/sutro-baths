"""Set a frame on arrival from the optical viewer, in any film format."""
from catalog import *
js= root/'guide'/'screen.js'; html=root/'guide'/'screen.html'; py=root/'guide'/'buildguide.py'
s=js.read_text()
old="""move(1,true);
const startRes=query.matches?1:0;
loadSource(res[startRes].dataset.file,startRes);"""
new="""function incomingFrame(){
 const wanted=/^#frame-(\\d{1,4})$/.exec(location.hash);
 return wanted?clipped(Number(wanted[1]),1,1440):0;
}
const startFrame=incomingFrame()||1;
move(startFrame,true);
const startRes=query.matches?1:0;
loadSource(res[startRes].dataset.file,startRes,startFrame===1?0:(startFrame-1+.06)/24);
window.addEventListener('hashchange',()=>{
 const f=incomingFrame();
 if(f){movie.pause();gotoFrame(f);scrollToFilm()}
});"""
if old in s:js.write_text(s.replace(old,new))
s=html.read_text()
gol=' <form id="filters" role="search">'
edit=""" {% if file_size('Sutro-Baths-stereoscope.html') %}
 <div class="album-row" id="stereo">
  <a class="album" href="Sutro-Baths-stereoscope.html" target="_blank" rel="noopener"><span class="album-art" aria-hidden="true"><img src="{{ optical('P38') }}" alt="" loading="lazy"><img src="{{ optical('F727') }}" alt="" loading="lazy"></span><span class="album-title"><span class="upper">Stereoscope &nbsp; / &nbsp; 21 views</span><span>The baths in three dimensions</span></span><span class="open-album">Open viewer &nbsp; · &nbsp; {{ file_size('Sutro-Baths-stereoscope.html') }} &nbsp; ↗</span></a>
  <p>Move the lens through eight moments in the film. Switch to the historic cards to compare the left and right photographs in 13 pairs from the Library of Congress.</p>
 </div>
 {% endif %}
"""
if 'id="stereo"' not in s:html.write_text(s.replace(gol,edit+gol))
s=py.read_text()
if 'globals.update(optical=' not in s:
 py.write_text(s.replace(' env.filters.update(js=simple_json)',""" env.globals.update(optical=lambda k:uri(ROOT/'stereo'/'imgs'/(k+'-thumb.webp')))
 env.filters.update(js=simple_json)"""))
