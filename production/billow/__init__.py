"""Motion of the water coming off the north chute."""
from pathlib import Path
import bpy,numpy as np,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from hydraulics import native
def apply(sc,base):
 orig=D.parent/'hydraulics'/'cache'/'skim'/'packed'
 native.verify(sc,orig)
 layout=native.read(base)
 assert {k:v for k,v in layout.items() if k!='files'}=={k:v for k,v in native.read(orig).items() if k!='files'}
 geo=np.load(base/'domain.npz')
 prior=np.load(orig/'domain.npz')
 assert all(np.array_equal(geo[k],prior[k]) for k in prior.files)
 images=native.packed(base,layout)
 for im,r in zip(images,layout['files']):
  name=r['file'];old=bpy.data.images[name]
  n=old.users
  assert old!=im and n>=1
  old.user_remap(im)
  assert im.users==n and old.users==0,(n,old.users,im.users)
  bpy.data.images.remove(old)
  im.name=name
 obj=sc.objects[native.NAME]
 obj['Free edge']='The width and trajectories of the falling sheets follow the exit velocity and the pressure wake behind the rider.'
 native.verify(sc,base)
 return len(images)
def verify(sc,base):
 assert 'Free edge' in sc.objects[native.NAME]
 native.verify(sc,base)
 return True
