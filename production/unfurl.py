"""Vary the density and wear of the towels as the camera passes the warm plunge."""
from finishes import *
from splash import start_nodes,output
from wetwool import fill
from humidity import TOWELS,HAND,TINT,_points
import damask
VIS='Rental towels • removed from rail'
DAMP='Wet fringes and scattered stripes'
BUNCH='Drapery on the warm tanks'
OFF=set((1,4,8,12,14,18,20,24,25,28))
def read(k):
 out=np.empty((len(k.data),3),'f');k.data.foreach_get('co',out.ravel())
 return out
def plan(ob):
 me=ob.data
 orig=_points(me).reshape(31,2,1852,3)
 keys=me.shape_keys
 north=read(keys.key_blocks[HAND]).reshape(orig.shape)
 dst=north.copy()
 tone=np.ones_like(dst)
 for j,a in enumerate(north):
  if j in OFF:continue
  x,y,z=np.moveaxis(a.astype('d'),-1,0)
  mid=(x.min()+x.max())*.5;yc=float(orig[j,0,-46,1])
  down=np.maximum(0.,2.092-z)
  fall=np.clip(down/.46,0.,1.31)
  split=np.sign(y-yc)
  t=(x-mid)/(.5*np.ptp(x))
  rng=np.random.default_rng(275*j+123);u=rng.uniform
  ph=u(-4.3,3.7)
  # Crimped by a quick fold over the pipe. The centre is less compressed
  # than the corners. The stretched lower tube stays clear at every hem.
  form={0:.73,2:.94,3:.61,5:.8,7:.59,9:.66,11:.53,13:.94,
        15:.92,16:.96,17:.59,19:.75,21:.88,22:.62,23:.72,26:.83,
        27:.89,29:.74,30:.62}.get(j,1.)
  dx=mid+(x-mid)*(form+.087*(1.-form)*np.cos(t*2.73+ph+fall))-.0064*t
  edge=(np.clip((1.-t*(1 if j%2 else -1))*.505,0.,1.))**1.64
  pinch=.041*np.sin(5.448*t+ph)*np.cos(fall+ph)+.069*np.cos(2.629*t+ph)+.206*edge
  taller=1. if j in (11,16,26,29,30) else -.53
  dz=z+down*(pinch*taller+.087*np.sin(2.04*t+ph)*split)
  assert dz.min()>1.258
  curve=(.59+.401*np.cos(4.45*t+ph))**2
  dr=.0236*np.sin(8.7*t-1.836*fall+ph)+.0462*curve+.008*edge
  dy=y+split*dr*np.clip(down/.155,0.,1.)
  dy=np.where(down>.024,yc+split*np.maximum(abs(dy-yc),.032),dy)
  new=np.stack([dx,dy,dz],axis=-1).astype('f')
  assert np.max(np.abs(new[0,-46:-16]-new[1,-46:-16]))<1.e-5,('joint',j)
  assert dx.min()>x.min()-1.e-5 and dx.max()<x.max()+1.e-5
  assert np.hypot(dy-yc,dz-2.092).min()>.0269 and np.hypot(dy-yc,dz-1.722).min()>.021
  dst[j]=new
  wet=damask.easev((fall+.12*np.sin(t*4.9+ph)-.33)/.652)
  dye={11:(.341,.477,.573),19:(.551,.373,.271),26:(.723,.513,.444),5:(.614,.679,.696),30:(.463,.527,.461),17:(.458,.388,.299)}.get(j,(1.022,.994,.916))
  tone[j]=np.asarray(dye)[None,None]*((1.-wet*u(.209,.393))*(1.-.273*curve))[...,None]
 assert np.min(tone)>.08
 tag=ob.shape_key_add(name=BUNCH,from_mix=False)
 tag.relative_key=keys.key_blocks[HAND]
 tag.data.foreach_set('co',dst.ravel())
 for f,v in [(1,0.),(963,0.),(977,1.),(1441,1.)]:
  tag.value=v;tag.keyframe_insert(data_path='value',frame=f)
 fill(ob,DAMP,tone.reshape(-1,3)-1.)
 return dst
def apply(sc):
 ob=sc.objects[TOWELS]
 dst=plan(ob)
 values=np.zeros(31,dtype='f');values[list(OFF)]=1.
 fill(ob,VIS,np.repeat(values,3704))
 g,src=start_nodes(VIS)
 m=node(g,'GeometryNodeInputNamedAttribute',-1292,283,data_type='FLOAT')
 connect(g,m,'Name',VIS)
 switch=damask.weight(g,[(1,0.),(963,0.),(977,1.),(1441,1.)],-1282,7)
 mul=calc(g,'MULTIPLY',m,switch,x=-920,y=254)
 sel=calc(g,'GREATER_THAN',mul,.5,x=-686,y=239)
 d=node(g,'GeometryNodeDeleteGeometry',-423,732,domain='POINT',mode='ALL')
 connect(g,d,'Geometry',src);connect(g,d,'Selection',sel)
 output(g,d,-62,732)
 ob.modifiers.new(VIS,'NODES').node_group=g
 for mat in set(ob.data.materials):
  t=mat.node_tree
  x=max(n.location.x for n in t.nodes)+193
  attr=node(t,'ShaderNodeAttribute',x-680,-1294,attribute_name=DAMP)
  w=damask.weight(t,[(1,0.),(963,0.),(977,1.),(1441,1.)],x-670,-1657)
  b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
  base=b.inputs['Base Color'].links[0].from_socket
  b.location.x=x+444
  connect(t,b,'Base Color',rgb(t,'MULTIPLY',base,vec(t,'ADD',attr.outputs['Vector'],(1.,1.,1.),x-360,-1108),w,x,-42))
  for a in t.nodes:
   if a.type=='OUTPUT_MATERIAL':a.location.x=x+936
 ob['Towels']='Damp cotton gathered tightly, some down to the towel bar. Unevenly distributed on the rails of the warm pools.'
 sc.frame_set(1);bpy.context.view_layer.update()
 return len(dst)-len(OFF)
def early(sc):
 # The initial run is seen through the south windows. Preserve the
 # previous north side of the roll as the camera crosses the high board.
 from fitted import curve,edit
 import humidity
 ob=sc.objects[TOWELS]
 keys=ob.data.shape_keys
 # Dock the densely folded cloth in the same positions on the rails.
 edit(curve(keys,keys.key_blocks[HAND].path_from_id('value')),[(1,1.),(1441,1.)])
 pts=[(1.,1.),(655.,1.),(667.,0.),(963.,0.),(977.,1.),(1441.,1.)]
 edit(curve(keys,keys.key_blocks[BUNCH].path_from_id('value')),pts)
 g=bpy.data.node_groups[VIS]
 edit(curve(g,'default_value'),pts)
 for m in set(ob.data.materials):
  t=m.node_tree
  n=next(q for q in t.nodes if q.type=='VALUE' and q.label=='Light over creased wool')
  edit(curve(t,n.outputs[0].path_from_id('default_value')),pts)
 sc.frame_set(1);bpy.context.view_layer.update()
