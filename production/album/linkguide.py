from pathlib import Path
import os
g=Path(__file__).resolve().parents[1]/'guide'
a=g/'screen.html';s=a.read_text()
mark=' <form id="filters" role="search">'
album=''' <div class="album-row">
  <a class="album" href="Sutro-Baths-photographs.pdf" target="_blank" rel="noopener"><span class="album-art" aria-hidden="true"><img src="{{ photos[0].old }}" alt="" loading="lazy"><img src="{{ photos[0].new }}" alt="" loading="lazy"></span><span class="album-title"><span class="upper">Photograph album &nbsp; / &nbsp; 50 pages</span><span>The photographs behind the film</span></span><span class="open-album">Open PDF &nbsp; · &nbsp; {{ file_size('Sutro-Baths-photographs.pdf') }} &nbsp; ↗</span></a>
  <p>See all 70 scans from the Park Service gallery with the four Blender studies. The N numbers in the album correspond to the index below.</p>
 </div>
'''
assert mark in s
if 'class="album-row"' not in s:s=s.replace(mark,album+mark)
s=s.replace('Dates and credits follow the sources, with approximate spans grouped by their first year.', 'Dates and credits come from scans and catalog records. Where the two disagree, the album discusses the evidence. For example, N46 reads 1903 in print and 1908 in the catalog. Date ranges are grouped by their first year.')
a.write_text(s)
p=g/'style.css';css=p.read_text()
addition='''
.album-row{border-block:1px solid var(--line);margin:0 0 38px;padding:20px 0 23px;display:grid;align-items:center;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:var(--gutter)}
.album{display:flex;align-items:center;gap:clamp(16px,1.45vw,31px);text-decoration:none}
.album-art{flex:none;aspect-ratio:4/3;width:clamp(100px,9.2vw,178px);display:flex;box-shadow:0 3px 10px #0003;outline:1px solid var(--line)}
.album-art img{width:50%;height:100%;min-width:0;object-fit:cover;object-position:left}
.album-art img+img{object-position:right;border-left:2px solid var(--sun)}
.album-title{font:430 clamp(18px,1.34vw,26px)/1.37 var(--serif);color:var(--paper);letter-spacing:-.015em}
.album-title .upper{display:block;margin-bottom:.56em;font-size:clamp(11px,.78vw,15px)}
.open-album{color:var(--sun);white-space:nowrap;font:470 clamp(14px,1vw,20px)/1.4 var(--narrow);margin-left:auto}
.album:hover .open-album,.album:hover .album-title{color:var(--sun);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.2em}
.album-row p{font:400 clamp(14px,1vw,18px)/1.55 var(--ui);text-wrap:pretty}
@media(max-width:1020px){
 .album-row{display:block;padding:20px 0 21px;margin:0 0 23px}
 .album-row p{margin-top:1.25em}
}
@media(max-width:580px){
 .album{display:grid;align-items:center;grid-template-columns:clamp(82px,24vw,125px) 1fr;gap:6px 16px}
 .album-art{grid-row:1/3;width:100%}
 .album-title{font-size:17px;letter-spacing:-.02em}
 .album-title .upper{font-size:10px;letter-spacing:.13em}
 .open-album{margin-left:0;font-size:14px}
}
'''
if '.album-row{' not in css:css+=addition
p.write_text(css)
