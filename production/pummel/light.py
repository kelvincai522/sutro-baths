"""Follow rapid changes of surface area in the wet cast and the dark fibres
of the hair. Keep the shading local to the relevant part of the camera move."""
from pathlib import Path
import numpy as np,json,bpy
from finishes import node,connect,vec,ramp,calc,rgb,noise,bump
import dilation as dye
from damask import weight
from onlookers import company,current
BASE=Path(__file__).resolve().parents[1]
RINGS=[443,445,545,546,547,548,549,550,551,552,553,554,555]
LOAD=[(1,0.),(529.,0.),(560.,.76),(576.,.994),(592.,1.),(613.,.94),(637.,.446),(650.,0.),(1441.,0.)]
NAME='Tension • under the flying rings'
def thread(label,keys):
 old=dye.PRESENT
 try:
  dye.PRESENT=keys
  a=dye.transfer();b=dye.transfer(True)
 finally:dye.PRESENT=old
 a.name=label+' • flesh';b.name=label+' • wool'
 for g in (a,b):
  next(n for n in g.nodes if n.type=='VALUE').label='When the cast come into view'
 return a,b
def hair(label,marks):
 t=bpy.data.node_groups.new(label+' • wet locks','ShaderNodeTree')
 for name,kind in [('Color','Color'),('Roughness','Float'),('Specular','Float'),('Film','Float'),('Relief','Vector')]:
  for s in ['INPUT','OUTPUT']:t.interface.new_socket(name=name,in_out=s,socket_type='NodeSocket'+kind)
 src=node(t,'NodeGroupInput',-1540,1452)
 dst=node(t,'NodeGroupOutput',638,1207)
 w=weight(t,marks,-1640,831)
 w.node.label='Wet hair catches the skylight'
 tex=node(t,'ShaderNodeTexCoord',-2644,-411)
 p=vec(t,'MULTIPLY',tex.outputs['Generated'],(1.216,.984,1.741),-2323,-222)
 b=noise(t,p,13.11,3.71,.686,-2103,24)
 y=vec(t,'SCALE',b.outputs['Color'],.0132,-1858,-301)
 field=vec(t,'ADD',p,y,-1631,-9)
 h=vec(t,'MULTIPLY',field,(.91,.643,.237),-1398,-42)
 n=noise(t,h,273.,2.48,.654,-1166,-212)
 m=calc(t,'MULTIPLY_ADD',b,.583,n,-982,627)
 tone=ramp(t,m,[(.19,(.48,.548,.64)),(.63,(.692,.685,.656)),(.92,(.943,.957,.968)),
                  (1.24,(1.24,1.21,1.163))],-741,546,'EASE')
 # The high ribs carry streaks of water. A softer lobe remains in
 # the dark spaces separating them, where less water reaches.
 z=ramp(t,m,[(.46,.28),(.689,.439),(.855,.614),(1.08,.782),(1.294,.959)],-688,271,'EASE')
 cl=rgb(t,'MULTIPLY',src.outputs['Color'],tone,w,-398,1446)
 connect(t,dst,'Color',cl)
 d=calc(t,'MULTIPLY_ADD',z,-.271,.241,-274,735)
 connect(t,dst,'Roughness',calc(t,'MULTIPLY_ADD',d,w,src.outputs['Roughness'],95,1176))
 for i,name in enumerate(('Specular','Film')):
  fac=calc(t,'MULTIPLY_ADD',z,.59 if i==0 else .637,-.698 if i==0 else -.909,-375,548-i*222)
  res=calc(t,'MULTIPLY_ADD',fac,w,1.,-88,472-i*211)
  connect(t,dst,name,calc(t,'MULTIPLY',res,src.outputs[name],x=322,y=807-i*245))
 amp=calc(t,'MULTIPLY',w,.093,x=-370,y=42)
 b=bump(t,n,.00121,amp,107,-73,src.outputs['Relief'])
 connect(t,dst,'Relief',b)
 assert all(l.is_valid for l in t.links)
 return t
def connect_group(m,group,tint=None):
 t=m.node_tree
 count=0
 for nd in list(t.nodes):
  if nd.type!='BSDF_PRINCIPLED':continue
  x,y=nd.location
  q=node(t,'ShaderNodeGroup',x,y,node_tree=group)
  q.width=223
  for label,inp in [('Color','Base Color'),('Roughness','Roughness'),('Film','Coat Weight'),('Specular','Specular IOR Level'),('Relief','Normal')]:
   sock=nd.inputs[inp]
   if label=='Relief' and not sock.is_linked:connect(t,q,label,node(t,'ShaderNodeNewGeometry',x-342,y-552).outputs['Normal'])
   else:connect(t,q,label,current(sock))
   connect(t,nd,inp,q.outputs[label])
  if tint is not None:q.inputs['Tint'].default_value=(*tint,1.)
  nd.location.x=x+293;count+=1
 for nd in t.nodes:
  if nd.type in ('MIX_SHADER','OUTPUT_MATERIAL'):nd.location.x+=293
 assert count and all(l.is_valid for l in t.links),(m.name,count)
def palette(sc,names,people,marks,label,sequence):
 assert not any(g.name.startswith(label) for g in bpy.data.node_groups)
 flesh,cloth=thread(label,marks)
 keratin=hair(label,marks)
 tally={}
 shared={}
 for k in people:
  obj=sc.objects[names[k]['name']]
  dye.rest(obj.data)
  if not any(m.type=='NODES' and m.node_group==bpy.data.node_groups[dye.SUPPORT] for m in obj.modifiers):
   mo=obj.modifiers.new(label,'NODES');mo.node_group=bpy.data.node_groups[dye.SUPPORT]
  tone=sequence.get(k,(.948+.037*np.sin(k*3.3),.914+.048*np.sin(k*3.3+.12),.907+.042*np.sin(k*3.3+.35)))
  detail=sc.objects.get('Sea bathing • '+str(k))
  nt=[0,0,0]
  def tint(slot,bank,tone=None):
   mat=slot.material
   if slot.link!='OBJECT' or mat.users>1:
    token=mat.name,bank.name,tone
    if token not in shared:
     v=mat.copy();v.name=mat.name[:30]+' • '+str(k)+' daylight'
     connect_group(v,bank,tone);shared[token]=v
    slot.link='OBJECT';slot.material=shared[token]
   else:connect_group(mat,bank,tone)
  for sl in obj.material_slots:
   if not sl.material:continue
   name=sl.material.name
   if 'close view' in name or name.startswith('Patrons • '):
    tint(sl,flesh,tone);nt[0]+=1
   elif 'jersey' in name or name.startswith('Wool • ') or name.startswith('Perched above the pool • piping'):
    dark=.955+.086*np.cos(19.01*k)
    if k in [486,487]:dark=.940 if k==486 else 1.046
    tint(sl,cloth,(dark,.983*dark,.969*dark));nt[1]+=1
   elif k!=445 and name.startswith('Groom • '):
    tint(sl,keratin);nt[2]+=1
  if k!=445 and detail and detail.parent==obj.parent:
   for sl in detail.material_slots:
    if sl.material and ' · locks' in sl.material.name:
     tint(sl,keratin);nt[2]+=1
  assert nt[0] and nt[1],(k,nt,[slot.material.name for slot in obj.material_slots if slot.material])
  tally[k]=nt
 return tally
def verify(sc):
 for suffix in (' • flesh',' • wool',' • wet locks'):
  g=bpy.data.node_groups[NAME+suffix]
  assert g.users>=1 and all(l.is_valid for l in g.links)
  fc=g.animation_data.action.fcurves[0]
  assert fc.evaluate(580.)>.97 and fc.evaluate(592.)>.99 and abs(fc.evaluate(652.))<1.e-6
  assert fc.evaluate(517.)==0. and fc.evaluate(700.)==0.
 return True
def apply(sc):
 t=palette(sc,company(),RINGS,LOAD,NAME,{443:(.91,.913,.963),549:(.9,.848,.787),445:(.923,.885,.843),550:(.957,.937,.954)})
 verify(sc)
 return t
