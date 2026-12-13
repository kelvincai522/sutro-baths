import bpy,sys
from pathlib import Path
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base))
bpy.ops.wm.open_mainfile(filepath=str(base/'scene'/'GLINT.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
import unfurl
assert unfurl.apply(sc)==21
def verify(early=False):
 ob=sc.objects[unfurl.TOWELS]
 for f in (1,358,567,655,671,672,765,843,865,906,955,963,977,1032,1141,1254,1320,1440):
  sc.frame_set(f)
  v=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
  n=21 if f>=977 or early and f<=655 else 31
  assert len(v.data.vertices)==n*3704,(f,n,len(v.data.vertices))
 print('OK',early,flush=True)
verify();unfurl.early(sc);verify(True)
