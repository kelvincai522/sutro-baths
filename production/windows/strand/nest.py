from pathlib import Path
import sys,bpy
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'windows'),str(root)]
from strath import *
import harbour,wetstrand,flipbook
s=scene
# Hermetic geometry and imported coastal shader. Only the water grids and
# one prepared sand material are needed for these tests.
configure()
sea=harbour.surface()[0]
m=mass(False)
q=json.loads((HERE/'ground'/'reef'/'book'/'full.json').read_text())
flipbook.animated(sea,'surge',q['surge'])
print('Applied',wetstrand.apply(s),flush=True)
print('Applied twice',wetstrand.apply(s),flush=True)
for f in (1,31,95,115,145,146,221,288):
 s.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 a=sea.evaluated_get(dg).data
 pix=harbour.load(f)
 p=np.empty_like(pix[:,:,1:],dtype='f',order='C')
 a.vertices.foreach_get('co',p.ravel())
 assert np.max(abs(p[:,:,2]-pix[:,:,0]))<.003
 print(f,'Sea',len(a.vertices),len(a.polygons),'Break',wetstrand.compare(s,f),flush=True)
