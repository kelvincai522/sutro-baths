import sys,bpy,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
import newreach as sw
r=bpy.context.scene.objects[sw.BODY].parent
q,g,m,paths,raw=sw.source(r)
print('knots',len(q['f']),[len(g.get(k,[])) for k in paths],np.diff(q['f']).min())
np.savez(sw.BASE/'poses.npz',**q)
