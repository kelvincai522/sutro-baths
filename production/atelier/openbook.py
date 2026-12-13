"""Check a fresh open of the two delivery projects with auto-run disabled."""
from pathlib import Path
import bpy,sys
outside=sys.argv[-1]=='shore'
sc=bpy.context.scene
r=sc.render
print(sc.name,len(sc.objects),len(bpy.data.actions),len(sc.timeline_markers),'timeline markers')
assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base)==(3840,2160,100,24,1)
assert sc.frame_start==1 and sc.frame_end==(288 if outside else 1440)
assert sc.camera and r.engine=='CYCLES' and not r.use_sequencer
assert not bpy.data.libraries
live=[i for i in bpy.data.images if i.users and i.source=='FILE']
sounds=list(bpy.data.sounds)
assert live and all(im.packed_file and im.packed_file.size and im.filepath.startswith('//Packed/') for im in [*live,*sounds])
if not outside:
 assert len(live)==124
 assert len(sc.objects)==3309
else:
 assert 'Across the crown • sea-worn timbers' in sc.objects
assert len(sounds)==(3 if outside else 2)
print('Packed',len(live),'images,' ,len(sounds),'tracks. Sampling',sc.cycles.samples,'shutter',r.motion_blur_shutter)
print('Camera',sc.camera.name,'source window',sc.frame_start,sc.frame_end)
for t in bpy.data.texts:
 if t.name.startswith('READ ME'):
  Path('atelier/'+('coast-info.txt' if outside else 'blender-info.txt')).write_text(t.as_string())
print('Readback verified',flush=True)
