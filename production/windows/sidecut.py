"""Timbers along the crown of the south wall in OpenSFHistory wnp70.0410.

The image resolves the dark straight edge, a few supports and a post.
The material, spacing, joints and the far end are inferred. All the model
heights are fitted to the current cast of stones and triangular ground.
"""
import bpy
import numpy as np
import json
import hashlib
from pathlib import Path
from mathutils import Vector as V
from random import Random
from math import atan2
from studio import B
DECK='Across the crown • sea-worn timbers'
TIES='Across the crown • dogs and straps'
CO='02   The old breakwaters'
SOURCE='OpenSFHistory  •  wnp70.0410'
location=Path(__file__).resolve().parent/'causeway'/'layout.json'
X,Y,Z=V((1.,0.,0.)),V((0.,1.,0.)),V((0.,0.,1.))
def apply(sc):
 if sc.objects.get(DECK):return verify(sc)
 info=json.loads(location.read_text())
 layout=info['bents']
 assert info['gap']>.09 and len(layout)==10
 p=[V(row['p']) for row in layout]
 mt=bpy.data.materials
 oak=mt['Bare redwood']; tar=mt['Creosote • old brace']; salt=mt['Sea-worn decking']
 poor=mt['Weathered ironwork']; rust=mt['Pipe and bracket']; steel=mt['Oxide and scale on the rail']
 poles=B(DECK,CO,True);iron=B(TIES,CO,True)
 rng=Random(18980518)
 def grain():return (rng.uniform(-.13,3.77),rng.uniform(-.24,3.04))
 def nib(x,y,m=poor,r=.013):
  iron.barrel(x,y,r,m,7)
 def pole(x,y,w,h,m=tar):
  poles.beam(x,y,w,h,m,tex=grain())
 def cover(x,y,w,h,m=rust):
  iron.beam(x,y,w,h,m,tex=grain())
 # A shallow run of boards. Thin seams permit drainage between the boards.
 # Ends break joint over the tops of the sleepers.
 for n in range(1,len(p)):
  a,b=p[n-1],p[n]
  u=(b-a).normalized()
  v=u.cross(Z).normalized()
  for j in (-1,1):
   low=a+v*(j*.307)-Z*.140
   high=b+v*(j*.307)-Z*.140
   pole(low,high,.132,.181,tar if (j==1 or n in (1,5,7,9)) else salt)
   if n in (2,3,6,8):
    ctr=low+v*(.071*j)
    cover(ctr-u*.18,ctr+u*.226,.013,.083,steel)
    for shift in (-.118,.138):
     k=ctr+u*shift
     nib(k-v*(.009*j),k+v*(.018*j))
  for j in (-2,-1,0,1,2):
   w=rng.uniform(.164,.172)
   h=rng.uniform(.049,.054)
   off=v*(.177*j)+Z*(h*.5-.053)
   a0=a+off+u*rng.uniform(.0005,.006)
   b0=b+off-u*rng.uniform(.0008,.004)
   if n==1:
    # Butt up to the existing deck. Its outer edge falls 7.9mm per metre
    # over this nine-tenths of a metre span.
    a0.x=-12.74565+.00788*(a0.y+22.824)-rng.uniform(.009,.012)
   if n==9:b0+=u*rng.uniform(.11,.23)
   m=rng.choices([tar,salt,oak],[.35,.59,.06])[0]
   pole(a0,b0,w,h,m)
   if abs(j)==2:
    for pos in (a0+u*.085,b0-u*.082):
     x=pos-v*(j*.022)
     nib(x+Z*.021,x+Z*(h*.5+.002),rust,.011)
  # A narrow worn batten at occasional joints on the incline.
  if n in (2,4,5,7):
   k=a+u*rng.uniform(.42,2.76)+Z*.009
   pole(k-v*.375,k+v*.378,.062,.026,tar)
 # A pair of thin straps bridge the joint. The step was checked
 # against the outer plank at twelve positions across the threshold.
 for y in (-23.105,-22.552):
  a=V((-12.930,y,5.884));m=V((-12.749,y,5.896));b=V((-12.53,y,5.896))
  cover(a,m,.058,.007,steel);cover(m,b,.058,.007,steel)
  for n in [a.lerp(m,.24),m.lerp(b,.8)]:
   nib(n-Z*.005,n+Z*.009,poor,.009)
 # Each bent has two irregular piles. The buried end is cut to the
 # underside of a narrow footprint on the scanned rocks.
 clear=[]
 for i,entry in enumerate(layout[1:],1):
  top=p[i];ahead=(p[i]-p[i-1]).normalized()
  left=ahead.cross(Z).normalized()
  cap=top-Z*.297
  pole(cap-left*.54,cap+left*.519,.171,.136,tar)
  for j,points in zip((-1,1),entry['posts']):
   x,y,z,head=points
   v=top+left*(j*.307)-Z*.365
   foot=V((x,y,z))
   clear.append(v.z-z)
   mat=tar if (i!=6 or j==1) else salt
   poles.barrel(foot,v+Z*.007,.0905,mat,11,.078)
   k=v-Z*.056
   if i<8:
    iron.barrel(k-Z*.018,k+Z*.018,.088,steel,14)
    nib(k+left*(j*.085),k+left*(j*.105),rust,.023)
   if i<6 and v.z-z>.768:
    low=foot.lerp(v,.26)
    pole(low+left*j*.049,v+ahead*.694+Z*.149,.101,.113,mat)
    pin=low+left*j*.09
    nib(pin-left*j*.023,pin+left*j*.027,poor,.024)
  if i in (1,3,5):
   hub=cap-left*.484
   pole(hub-Z*.127,hub+Z*rng.uniform(.345,.683),.065,.079,tar)
   iron.barrel(hub-X*.077,hub+X*.077,.011,poor,7)
 # A short post with the narrow crosspiece visible against the yard.
 a=V(info['post'])
 h=V((a.x+.039,a.y+.041,7.506))
 pole(a,h,.117,.109,salt)
 mid=h-Z*.452
 pole(mid-X*.488,mid+X*.479,.072,.079,tar)
 for s in (-1.,1.):
  foot=mid-Z*.279
  pole(foot,mid+X*s*.294,.043,.05,tar)
  k=mid+X*s*.366
  nib(k,k+Z*.102,poor,.012)
 iron.barrel(h-Z*.057,h+Z*.011,.082,poor,8)
 boards=poles.finish(.0049,2)
 bolts=iron.finish(.00135,1)
 boards['Along the south wall']=SOURCE
 boards['Interpretation']='Extent and form are inferred from the view north from Cliff House. The use of the structure is unknown.'
 boards['Depths, m']=clear
 boards['Survey']=hashlib.sha256(location.read_bytes()).hexdigest()
 boards['Smallest clearance under stringers, m']=info['gap']
 return verify(sc)
def verify(sc):
 a,b=sc.objects[DECK],sc.objects[TIES]
 d=a['Depths, m']
 assert len(d)==18 and min(d)>.30 and max(d)<2.299
 assert a['Survey']==hashlib.sha256(location.read_bytes()).hexdigest()
 assert a['Smallest clearance under stringers, m']>.09
 for o in (a,b):
  assert not o.hide_render and o.data.uv_layers.active
  v=np.empty((len(o.data.vertices),3),'f')
  o.data.vertices.foreach_get('co',v.ravel())
  assert np.all(np.isfinite(v)) and np.all(v[:,2]>2.) and np.max(v[:,2])<8.
  assert len(o.data.polygons)>50 and all(m and m.use_nodes for m in o.data.materials)
 return ('South wall',len(a.data.vertices),len(b.data.vertices),round(min(d),3),round(max(d),3))
