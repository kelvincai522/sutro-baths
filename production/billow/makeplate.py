from pathlib import Path
import bpy,numpy as np,sys
R=Path.cwd();sys.path[:0]=[str(R),str(R/'hydraulics'),str(R/'billow')]
import native,alongbrass
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=24;sc.frame_end=1440
wanted=['Seven toboggans • redwood bearers','Brass lined beds • flanges, uprights & ladders',native.NAME,native.BED,native.VEIL,alongbrass.WATER]
with bpy.data.libraries.load(str(R/'scene'/'TOWER.blend'),link=False) as (a,b):
 (R/'billow'/'names.txt').write_text('\n'.join(a.objects))
 print('Light',a.lights[:18],len(a.lights),'cameras',a.cameras[:19],a.worlds)
 b.worlds=['Maritime sky • cool fill']
 wanted+=['Tide • continuous tour','Pacific • afternoon','Running water • seven falls']
 b.objects=wanted
for o in b.objects:
 sc.collection.objects.link(o)
 if o.type=="MESH":print(o.name,len(o.data.vertices),o.hide_render)
sc.world=b.worlds[0];sc.camera=sc.objects["Tide • continuous tour"]
for im in bpy.data.images:
 if im.packed_file:
  im.filepath_raw="//Packed/"+im.name
  for p in im.packed_files:p.filepath=im.filepath
print('Materials',[m.name for m in sc.objects[native.NAME].data.materials])
native.verify(sc,R/'hydraulics'/'cache'/'skim'/'packed')
sc.frame_set(718)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'billow'/'brass.blend'),compress=False)
