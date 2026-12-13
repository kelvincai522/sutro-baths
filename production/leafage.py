"""Vary disposition, pigment, reflected light and flex of gallery Kentias."""
import bpy,numpy as np
from pathlib import Path
from humidity import _spans,_points,_attribute,LEAF
from finishes import node,connect,calc,vec,rgb,noise,bump
from reply import glide
LABEL='Leaf posture • north gallery'
RIB='Lamina • veins and tips'
GATE=[(850.,0.),(865.,1.),(1126.,1.),(1147.,0.)]
def key(m,n):
 out=np.empty((len(m.vertices),3),'f')
 m.shape_keys.key_blocks[n].data.foreach_get('co',out.ravel())
 return out
def clock(key,events):
 for f,v in [(1.,0.),*events,(1440.,0.)]:
  key.value=float(v)
  key.keyframe_insert(data_path='value',frame=f)
 fc=next(f for f in key.id_data.animation_data.action.fcurves if f.data_path==key.path_from_id('value'))
 for pt in fc.keyframe_points:
  pt.interpolation='BEZIER'
  pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
 fc.update()
def pot(ob,index):
 me=ob.data
 assert me.users==1 and RIB not in me.attributes
 spans=_spans(me,'07 · Palm | ')
 assert len(spans)==1
 branches=spans[0].reshape(-1,717)
 pts=key(me,LEAF).astype('d')
 base=_points(me)
 bend=np.zeros_like(pts)
 moving=np.zeros_like(pts)
 rib=np.zeros_like(pts)
 rng=np.random.default_rng(92731+index*683)
 u=rng.uniform
 world=np.array(ob.matrix_world)
 ns=0
 for j,ix in enumerate(branches):
  ref=pts[ix].copy()
  row=ref[45:].reshape(32,7,3,3)
  spine=ref[:45].reshape(9,5,3).mean(axis=1)
  start=spine[0]
  axis=spine[-1]-start
  axis[2]=0.;axis/=np.linalg.norm(axis)
  normal=np.cross([0.,0.,1.],axis)
  # Shift leaf roots along their own axis without detaching the midrib.
  stem=np.diff(spine,axis=0)
  knots=(np.repeat(np.linspace(.20,.985,16),2)*8.).astype(int)
  centres=row.mean(axis=2,keepdims=True)
  local=centres-centres[:,0:1]
  margin=row-centres
  reach=np.linalg.norm(local[:,-1:],axis=-1,keepdims=True)
  dir=local[:,-1:]/np.maximum(reach,1.e-7)
  span=np.max(np.linalg.norm(margin,axis=-1,keepdims=True),axis=(1,2),keepdims=True)
  # Mature blades curl down at their ends. Far fewer blade edges share
  # the same glint after the blade has turned on its own centre line.
  age=1.-j/len(branches)
  t=np.array([0.,.177,.338,.52,.713,.881,1.])[None,:,None,None]
  phase=u(-2,3,(32,1,1,1))
  twist=u(-.918,.879,(32,1,1,1))*t**.799+.153*np.sin(5.*t+phase)
  spun=margin*np.cos(twist)+np.cross(dir,margin)*np.sin(twist)
  spun+=dir*(margin*dir).sum(-1,keepdims=True)*(1.-np.cos(twist))
  narrow=u(.521,.839,(32,1,1,1))
  taper=1.-np.power(t,.84)*(1.-narrow)
  reduction=u(.47,1.,(32,1,1,1))*(rng.random((32,1,1,1))<.074)
  taper*=1.-reduction*(t**3)*.78
  wrinkle=.88+.11*np.sin(19.*t+phase)+.049*rng.normal(size=(32,7,3,1))
  spun*=taper*wrinkle
  swirl=u(-.24,.29,(32,1,1,1))*(.214+.812*t)
  along=local*np.cos(swirl)+np.cross(np.array([.0,.0,1.]),local)*np.sin(swirl)
  along[:,:,:,2]=local[:,:,:,2]
  along*=u(.891,1.16,(32,1,1,1))*(1.-reduction*t**3*.28)
  sag=u(.076,.413,(32,1,1,1))+age*.078
  along[:,:,:,2:3]-=reach*sag*t**2.368
  along+=span*.138*np.sin(t*9.+phase)*t*axis
  along[:,:,:,2:3]+=span*(.093*np.cos(t*8.+phase)+.032*rng.normal(size=(32,7,1,1)))*t
  row[:]=centres[:,0:1]+spun+along+stem[knots][:,None,None,:]*u(-.065,.067,(32,1,1,1))
  # Broad upper plumes look flat in the axial view. Retain the original
  # foot of the branch and turn it slightly where it reaches the sky.
  d=ref-start
  arch=np.linalg.norm(d,axis=1,keepdims=True)/max(.1,np.linalg.norm(spine[-1]-start))
  tip=u(-.032,.03)*np.minimum(arch,1.25)**1.7
  ref+=tip*normal
  ref[:,2]-=u(0,.031)*np.minimum(arch[:,0],1.35)**2.2
  original=pts[ix]@world[:3,:3].T+world[:3,3]
  dy=(ref-pts[ix])@world[1,:3]
  amount=min(1.,np.min(np.where(dy>.000001,np.maximum(.0,82.44-original[:,1])/np.maximum(dy,.000001),1.)),
             np.min(np.where(dy<-.000001,np.maximum(.0,original[:,1]-(80.93 if index==6 else 80.19))/np.maximum(-dy,.000001),1.)))
  # Local fallback for a branch which bends back against the plaster.
  if amount<1.:
   adjusted=(ref-pts[ix])@world[:3,:3].T
   cap=np.clip(adjusted[:,1],np.minimum(.0,(80.93 if index==6 else 80.19)-original[:,1]),np.maximum(.0,82.44-original[:,1]))
   ref+=np.outer(cap-adjusted[:,1],world[1,:3]/(world[1,:3]@world[1,:3]))
  bend[ix]=ref-pts[ix]
  moving[ix]=np.minimum(arch,1.)**2.1*u(-.0029,.0036)*normal
  moving[ix[45:]]+=((.00042*np.sin(t*3.+phase)+u(-.0054,.0045,(32,1,1,1)))*t**1.78*(axis+[.0,.0,-.69])+phase*spun*.035).reshape(-1,3)
  # Parallel veins run with the axis of each blade. The last component
  # is an independent pigment coordinate on every leaflet.
  uv=rib[ix[45:]].reshape(32,7,3,3)
  uv[:,:,:,0]=t[:,:,:,0]
  uv[:,:,:,1]=np.array([-1.,0.,1.])
  uv[:,:,:,2]=u(.031,.972,(32,1,1))
  rib[ix[45:]]=uv.reshape(-1,3)
  ns+=32
 _attribute(me,RIB,rib)
 for name,d,g in [(LABEL,bend,GATE),('A faint current • fingers of air',moving,[(951,0.),(960,.32),(979,-.83),(996,.56),(1013,-.86),(1031,.49),(1049,0.)])]:
  block=ob.shape_key_add(name=name,from_mix=False)
  block.slider_min=-1.;block.slider_max=1.
  block.data.foreach_set('co',np.ascontiguousarray(base+d,'f').ravel())
  clock(block,g)
 me.update();ob.update_tag()
 return ns
def pigment(original):
 m=original.copy()
 m.name='Kentia • '+original.name.split('|')[-1].strip()
 t=m.node_tree
 b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 trans=next(n for n in t.nodes if n.type=='BSDF_TRANSLUCENT')
 through=next(n for n in t.nodes if n.type=='MIX_SHADER')
 old=b.inputs['Base Color'].links[0].from_socket
 dest=tuple(l.to_socket for l in old.links)
 oldR=b.inputs['Roughness'].default_value
 oldSpec=b.inputs['Specular IOR Level'].default_value
 oldMix=through.inputs[0].default_value
 oldNormal=b.inputs['Normal'].links[0].from_socket
 for n in t.nodes:
  if n in [b,trans,through] or n.type=='OUTPUT_MATERIAL':n.location.x+=1650
 a=node(t,'ShaderNodeAttribute',-2070,-1211,attribute_name=RIB)
 split=node(t,'ShaderNodeSeparateXYZ',-1810,-1212)
 connect(t,split,'Vector',a.outputs['Vector'])
 along,across,seed=split.outputs
 active=glide(t,node(t,'ShaderNodeValue',-1498,-831),GATE)
 t.animation_data.action.name='Hothouse • afternoon sun'
 axis=vec(t,'MULTIPLY',a.outputs['Vector'],(3.5,13.3,43.),-1764,-1702)
 pattern=noise(t,axis,1.,2.37,.63,-1542,-1647).outputs['Fac']
 absY=calc(t,'ABSOLUTE',across,x=-1471,y=-1188)
 strip=calc(t,'MULTIPLY_ADD',absY,-17.,1.,-1248,-1245)
 rib=calc(t,'MAXIMUM',strip,0.,x=-1098,y=-1255)
 cells=calc(t,'MULTIPLY_ADD',pattern,.61,.589,-1048,-1728)
 depth=calc(t,'MULTIPLY_ADD',rib,.28,cells,-846,-1510)
 mottled=calc(t,'MULTIPLY_ADD',seed,.419,.78,-841,-1817)
 tonal=calc(t,'MULTIPLY',mottled,depth,x=-629,y=-1558)
 leaf=vec(t,'SCALE',old,tonal,-411,-1516)
 color=rgb(t,'MIX',old,leaf,active,-109,-1019)
 for dst in dest:t.links.new(color,dst)
 def varied(port,v,x,y):
  fac=calc(t,'MULTIPLY',active,v,x=x,y=y)
  orig=port.default_value
  val=calc(t,'ADD',fac,float(orig),x=x+232,y=y)
  t.links.new(val,port)
 rough=calc(t,'MULTIPLY_ADD',pattern,.223,.024,-721,-2106)
 soft=calc(t,'MULTIPLY_ADD',seed,.133,-.243,-762,-2320)
 varied(b.inputs['Roughness'],rough,-309,-1854)
 varied(b.inputs['Specular IOR Level'],soft,-278,-2176)
 varied(through.inputs[0],.072,-225,-2498)
 depth=calc(t,'MULTIPLY_ADD',rib,.63,pattern,-411,-2761)
 normal=bump(t,depth,.00035,calc(t,'MULTIPLY',active,.34,x=-221,y=-3071),77,-2713,oldNormal)
 connect(t,b,'Normal',normal)
 return m
def plants(sc):
 return sorted((o for o in sc.objects if o.name.startswith('Kentia • ') and abs(o.location.y-81.53)<.01),key=lambda o:o.location.x)
def apply(sc):
 group=plants(sc);assert len(group)==8
 mats={};total=0
 for j,o in enumerate(group):
  total+=pot(o,j)
  for slot in o.material_slots:
   m=slot.material
   if m.name.startswith('07 · Palm | '):
    if m not in mats:mats[m]=pigment(m)
    slot.material=mats[m]
 return len(group),total,len(mats)
def verify(sc):
 obs=plants(sc); assert len(obs)==8
 for o in obs:
  me=o.data
  assert RIB in me.attributes and LABEL in me.shape_keys.key_blocks
  assert any(s.material.name.startswith('Kentia • ') for s in o.material_slots)
  fc=next(f for f in me.shape_keys.animation_data.action.fcurves if LABEL in f.data_path)
  assert all(abs(fc.evaluate(k))<1.e-6 for k in (1.,848.35,1149.,1152.,1440.))
  assert fc.evaluate(972.)>.995
 return 'Eight palms verified'
