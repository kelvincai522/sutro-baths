"""A towel rolled behind the nape and loose over the collarbones. Fringes are actual fibre bundles.
Drape the ends to different lengths, and fit the first fold to the measured neck and vest."""
from onlookers import *
from tideworks import switch
from math import pi,sin,cos
from mathutils import Vector
def custom_cotton(k):
 # Pick up the same family of colors as the rental linen.
 tags={581:('11 · Cotton towelling','11 · Woven bands | Turkey red'),542:('11 · Bleached linen','11 · Woven bands | Prussian blue'),550:('11 · Cotton towelling','11 · Woven bands | Prussian blue'),534:('11 · Bleached linen','11 · Woven bands | Turkey red'),480:('11 · Bleached linen','11 · Woven bands | Prussian blue')}
 return [bpy.data.materials[v] for v in tags[k]]
def wrap(sc,k,when):
 o=actor(sc,k)
 key=company()[k]['key'];r=o.parent
 q=np.load(ROOT/'geometry'/'people'/(key+'.npz'))
 sk=q['sk'];meta=json.loads(str(q['meta']))
 start=sk[4,0];wide=sk[7,0,0]
 h0=start[2];s=h0/.56
 player_size=meta['height']
 bump=.013 if k in (581,550) else .004
 rng=np.random.default_rng(k*43+4972)
 phase=rng.uniform(0.,2*pi)
 dye,color=custom_cotton(k)
 build=B('Bather • Creased bathing towel '+str(k),o.users_collection[0])
 # 0..1 each side runs from the nape to the fringe
 # Drape it over the trapezius with the rolled edge higher along the neck.
 longer={581:1,542:-1,550:-1,534:1,480:1}[k]
 def swept(sign):
  xw=.123
  dz=-.067 if longer==sign else .059
  n=45
  def shape(t):
   v=np.linspace(-1.,1.,n);l=(v+1.)*.5
   base=np.interp(t,[0.,.122,.191,.241,.306,.373,.508,.68,.888,1.],[0,.079,.107,xw,.115,.096,.095,.091,.09,.088])
   y=np.interp(t,[0.,.094,.155,.193,.232,.296,.383,.459,.521,.613,.735,1.],[.077,.062,.046,.021,-.004,-.067,-.126,-.158,-.18,-.19,-.191,-.178])
   z=np.interp(t,[0.,.108,.183,.265,.337,.416,.506,.596,.724,.863,1.],[.553,.555,.557,.552,.525,.481,.426,.373,.296,.217,.143])
   t0=np.clip((t-.207)/.239,0.,1.)
   hang=np.clip((t-.445)/.555,0.,1.)
   a=np.clip((t-.121)/.149,0.,1.)
   b=min(1.,t/.27)
   nape=1.-min(1.,t/.202)
   f1=.016*sin(phase+.72+1.538*t)
   f=np.sin(v*6.21+t*3.951+phase*sign)+.63*np.cos(v*10.282+t*1.73-sign*3.31)+.34*np.sin(v*19.112+sign*2.4+t*4.56)
   rolled=.0092*np.sin(6.4*v)+(1.-b)*.0034*np.cos(11*v+t*.9)
   hem=.0142*np.sin(2.316*v+phase*sign)+.019*sign*v+.0065*np.cos(5.431*v+phase)
   t3=np.interp(t,[0.,.15,.24,.389,.571,1.],[0,.028,.041,.046,.049,.064])
   movement=.006*t0*f+.001*np.sin(18.351*v-.37*t)
   ax=base+v*t3+.0033*b*np.sin(v*5.+t*9.87+sign*phase)+hang*f1
   ay=y-(bump+.0077*np.cos(v*3.))*(1.-nape)*t0-.00693*f*t0-.0107*t0
   ay+=nape*(v*.033+.006*np.cos(9.184*v)+.017)-.0083*np.sin(6.287*t+phase*sign)*t0
   az=z-(1.-a)*(.057*v+.016)+a*(1.-t0)*(-.014*v+.014+rolled)
   az+=dz*hang+hem*hang**1.63+movement*.33
   return np.stack([sign*ax,ay,az],-1)*s
  seq=np.r_[np.linspace(0.,.099,22),np.linspace(.105,.592,51),np.linspace(.603,.872,33),.882,.89,.9,.907,.922,.932,.94,.945,.957,.968,.974,.979,.986,.991,1.]
  a=np.asarray([shape(t) for t in seq])
  # Physical free edges, raised hems, and three unequal woven stripes across the towel.
  for i in range(1,len(a)):
   t=(seq[i-1]+seq[i])/2.
   c=color if .889<t<.906 or .927<t<.941 or .956<t<.967 else dye
   build.grid(a[i-1:i+1],c,True,flip=sign<0)
   for j in [0,n-1]:build.barrel(a[i-1,j],a[i,j],.00271,c,5)
  for j in range(n):
   pos=a[-1,j]
   draw=rng.uniform(.014,.027)
   v0=rng.uniform(-.0037,.0037)
   mid=pos+np.array([.31*v0,.0019*sin(j*.439),-draw*.5])
   end=pos+np.array([v0,.0051*sin(j*.358),-draw])
   build.barrel(pos,mid,.00198,dye,4);build.barrel(mid,end,.00157,dye,4,r2=.001)
 for sign in (-1,1):swept(sign)
 ob=build.finish()
 b=ob.data
 v=np.empty((len(b.vertices),3),'f');b.vertices.foreach_get('co',v.ravel())
 # Near the neck the towel is carried by the chest. At the waist it slides along the ribs.
 w=np.clip((v[:,2]-s*.198)/(.239*s),0.,1.)
 w=np.clip(.373+.621*w,0.,1.)
 for i,weight in [(3,w),(2,1.-w)]:
  g=ob.vertex_groups.new(name=str(q['bones'][i]))
  levels=(weight*100).astype(int)
  for ww in np.unique(levels):g.add(np.nonzero(levels==ww)[0].tolist(),int(ww)*.01,'REPLACE')
 ob.parent=r
 rig=ob.modifiers.new('Across the shoulders','ARMATURE');rig.object=r;rig.use_deform_preserve_volume=True
 ob.cycles.use_deform_motion=True;ob.visible_volume_scatter=False
 ob.shape_key_add(name='Drape')
 for j,name in enumerate(['Gravity','Settling']):
  bend=ob.shape_key_add(name=name)
  fall=np.clip((.457*s-v[:,2])/(.392*s),0.,1.)**1.48
  lead=np.clip((.06-v[:,1])/.129,0.,1.)*fall
  change=v.copy()
  change[:,0]+=.0221*lead*np.cos(v[:,2]*3.111+np.sign(v[:,0])*.73+j*2.3)
  change[:,1]-=.037*lead*(1.1+.666*np.sin(v[:,0]*19.877+v[:,2]*11.117+1.97*j))
  bend.data.foreach_set('co',np.ascontiguousarray(change,'f').ravel())
  start,stop=when
  for f in range(start-7,stop+22,5):
   t=(f-1)/24.
   react=.43*np.exp(-((f-823.)/18.)**2) if k==581 else .39*np.exp(-((f-1260.)/20.)**2)
   bend.value=float(np.clip(.321+.111*np.sin(4.27*t+1.616*j+phase)+.133*np.cos(6.918*t+.23*j)+react,0.,1.))
   bend.keyframe_insert('value',frame=f,group='Damp fabric')
 sol=ob.modifiers.new('Folded edges','SOLIDIFY');sol.thickness=.0029;sol.offset=.09
 switch(ob,*when)
 ob['Detail']='Uneven ends, cotton fringe, woven border and two moving folds over the bathing costume.'
 print('Towel',k,ob.name,len(v),when,flush=True)
 return ob
def apply(sc):
 obs=[wrap(sc,581,(743,1443)),wrap(sc,542,(950,1443))]
 sc.frame_set(1);bpy.context.view_layer.update()
 return obs
