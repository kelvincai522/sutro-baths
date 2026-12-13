"""Keep every part of the approved shore except the placement of repeated stone faces."""
from pathlib import Path
base=Path(__file__).resolve().parent
src=(base/'shoreplate.py').read_text()
src=src.replace("arg('file','SURGE.blend')","arg('file','SHINGLE.blend')")
src=src.replace("else:\n bpy.ops.wm.read_factory_settings(use_empty=True)","else:\n bpy.ops.wm.open_mainfile(filepath=str(root/'scene'/'SURGE.blend'),load_ui=True,use_scripts=False)")
src=src.replace('from airtrack import *','from airtrack import *\nimport shingle')
src=src.replace(" print('Check stonewall'", " print('Check shingle',shingle.verify(sc),flush=True)\n print('Check stonewall'")
src=src.replace('if not check:build()',"""if not check:
 confirmed=shingle.apply(sc)
 print('Changed exposed stones',confirmed,flush=True)
 doc=next(a for a in bpy.data.texts if 'Off Point Lobos' in a.name)
 doc.cursor_set(len(doc.lines)-1,character=len(doc.lines[-1].body))
 doc.write('\\n\\nTHE SOUTH CAUSEWAY\\n\\nThe camera sees two large blocks beneath the end of the service rail. '
           'The inland and seaward faces now use separate rock scans. In all, '
           +str(confirmed[0])+' pieces were re-fitted to their seats after studying the close pass. '
           'The shape and dimensions of individual rocks are an interpretation.\\n')
 sc.frame_set(1)
 bpy.context.view_layer.update()""")
assert "shingle.apply(sc)" in src and "shingle.verify(sc)" in src and 'if not check:build()' not in src
(base/'shelfplate.py').write_text(src)
q=(base/'shipagain').read_text().replace('key="${1:-SURGE}"','key="SHINGLE"').replace('shoreplate','shelfplate')
q=q.replace('flock 9','flock 9\nsha256sum -c logs/SURGE.sha256\nsha256sum -c logs/SURGE-scene.sha256 > logs/shingle-prerequisites.txt\nsha256sum -c logs/shingle-hold.sha256')
q=q.replace('sha256sum shelfplate.py','sha256sum shelfplate.py windows/shingle.py riprap/replace.npz')
p=base/'sealshingle';p.write_text(q);p.chmod(0o700)
for file in ['pressbook','bookcheck']:
 s=(base/file).read_text()
 s=s.replace('src=SURGE;packed=SEA;label=SPRING;kind=SURGE;','src=SHINGLE;packed=GNEISS;label=BREAKER;kind=SHINGLE;')
 s=s.replace('label=SPRING;script=shoreplate;read=(file SPRING.blend);','label=BREAKER;script=shelfplate;read=(file BREAKER.blend);')
 (base/file).write_text(s)
