"""Replace the springboard event on the original exposure schedule.

The packed photo studio and all five scenes share these data blocks.
Only the spring dive segment can read the new pressure field.
"""
from pathlib import Path
import json,hashlib
import numpy as np
import bpy
import spindrift as sd
DIR=Path(__file__).resolve().parent/'banks'
SPRAY='Drops and bubbles • dive   '
SHEET='Sheet • dive   '
FLOW='Flow • dive'
MIST='Spring board • capillary drops'
def spray():
 g=bpy.data.node_groups['Spindrift • entry and recovery'].copy()
 g.name=MIST
 # The emerging strand accounts for most of the lateral motion already.
 # Limit the velocity of the small secondary drops relative to the parent.
 touched=[]
 for n in g.nodes:
  if n.type!='MATH' or n.operation!='MULTIPLY_ADD':continue
  if abs(n.inputs[1].default_value-.081)<1e-5 and abs(n.inputs[2].default_value-.128)<1.e-5:
   n.inputs[1].default_value=.0318
   n.inputs[2].default_value=.0952
   n.label='Secondary separation speed'
   touched.append(n.label)
  elif abs(n.inputs[2].default_value-.0049)<1.e-6:
   n.inputs[2].default_value=.0027
   n.label='Thickness of the strand'
   touched.append(n.label)
  elif n.label=='Breakup by parent size':
   n.inputs[1].default_value=792.
   n.inputs[2].default_value=1.17
   touched.append(n.label)
 assert len(touched)==3,touched
 assert all(ln.is_valid for ln in g.links)
 return g
def surface(base):
 # The active UV footprint, turn and origin are shared by the previous
 # pressure map. Users carry over when its packed image is exchanged.
 img=next(a for a in bpy.data.images if a.name.startswith(FLOW))
 name=img.name
 print('Retained water mapping',name,'from',tuple(img.size),img.users,flush=True)
 p=base/'pool.exr'
 a=bpy.data.images.load(str(p),check_existing=False)
 assert np.isclose(a.size[0]/img.size[0],a.size[1]/img.size[1])
 a.colorspace_settings.name='Non-Color'
 a.alpha_mode='CHANNEL_PACKED'
 a.use_half_precision=True
 a['Channels']='Height (metres), entrained air, disturbance. Springboard FLIP grid.'
 a.pack()
 full='//Packed/Tank and spray at the first board.exr'
 for z in a.packed_files:z.filepath=full
 a.filepath_raw=full
 img.user_remap(a)
 bpy.data.images.remove(img)
 a.name=name
 assert a.users>0 and a.packed_file and a.packed_file.size==p.stat().st_size
 return a
def mesh(ob,p,u,faces,signal,group=None):
 me=ob.data;keys=me.shape_keys
 assert me.users==1 and keys.animation_data and len(keys.key_blocks)==2
 meta=(keys.name,keys.animation_data.action,keys.animation_data.action_slot)
 ob.shape_key_clear()
 me.clear_geometry()
 assert len(p) and len(u)==len(p) and not me.vertices
 me.vertices.add(len(p))
 sd._write(me.vertices,p)
 n=len(faces)
 if n:
  me.loops.add(3*n);me.polygons.add(n)
  sd._write(me.loops,faces,'vertex_index','i')
  sd._write(me.polygons,np.arange(n,dtype='i')*3,'loop_start','i')
  sd._write(me.polygons,np.ones(n,bool),'use_smooth',bool)
 me.update(calc_edges=True)
 for name,(data,dtype) in signal.items():
  if name in me.attributes:me.attributes.remove(me.attributes[name])
  sd._attr(me,name,data,dtype)
 ob.shape_key_add(name='Surface',from_mix=False)
 fast=ob.shape_key_add(name='Flow',from_mix=False);fast.slider_min=-1.
 sd._write(fast.data,p+u/24.)
 k=me.shape_keys;k.name=meta[0]
 anim=k.animation_data_create();anim.action=meta[1];anim.action_slot=meta[2]
 if group:
  assert len(ob.modifiers)==1
  ob.modifiers[0].node_group=group
 me.update()
 return len(p),n
def fitDrops(ob,grain,group):
 p=grain[:,:3];u=grain[:,3:6]
 axis=u.copy();bubble=grain[:,7]<-.5
 axis[bubble]*=.174
 axis[bubble,2]+=1.
 assert grain[:,6].min()>0. and grain[:,6].max()<.015
 attrs={'bead':(grain[:,6],'FLOAT'),sd.VELOCITY:(axis,'FLOAT_VECTOR'),
         sd.AGE:(grain[:,7],'FLOAT'),sd.PARCEL:(grain[:,8].astype('i'),'INT')}
 return mesh(ob,p,u,[],attrs,group)
def fitSheet(ob,d):
 return mesh(ob,d['p'],d['u'],d['j'],{'entrained':(d['air'],'FLOAT'),'skimming':(d['weight'],'FLOAT')})
def apply(sc,take='silk'):
 root=DIR/take
 assert MIST not in bpy.data.node_groups
 foam=spray()
 screen=surface(root)
 print('Revised FLIP field',tuple(screen.size),'packed',screen.packed_file.size,flush=True)
 record=json.loads((root/'report.json').read_text())
 count=np.zeros(4,'i')
 for f in range(413,473):
  sheet,air=record[str(f)][-2:]
  key='%04d'%f
  assert bool(sc.objects.get(SHEET+key))==bool(sheet) and bool(sc.objects.get(SPRAY+key))==bool(air),(f,sheet,air)
  if not (sheet or air):continue
  with np.load(root/(key+'.npz')) as d:
   if sheet:
    pts,n=fitSheet(sc.objects[SHEET+key],d)
    count[:2]+=(pts,n)
   if air:
    pts,n=fitDrops(sc.objects[SPRAY+key],d['grains'],foam)
    count[2:]+=(pts,1)
 print('Rebuilt exposure schedule',count,flush=True)
 return count.tolist()
def verify(sc,take='silk'):
 root=DIR/take
 img=next(i for i in bpy.data.images if i.name.startswith(FLOW))
 assert img.colorspace_settings.name=='Non-Color' and img.packed_file
 assert hashlib.sha256(img.packed_file.data).digest()==hashlib.sha256((root/'pool.exr').read_bytes()).digest()
 info=json.loads((root/'report.json').read_text())
 assert all(ln.is_valid for ln in bpy.data.node_groups[MIST].links)
 total=0;maxerr=0
 for f in range(417,473):
  num='%04d'%f
  with np.load(root/(num+'.npz')) as d:
   for name,active in zip([SHEET,SPRAY],info[str(f)][-2:]):
    if not active:continue
    ob=sc.objects[name+num]
    me=ob.data
    if name==SPRAY:
     assert ob.modifiers[0].node_group.name==MIST
     grain=d['grains']
     p,u=grain[:,:3],grain[:,3:6]
     assert np.array_equal(sd._read(me.attributes['bead'].data,'value',1).ravel(),grain[:,6])
     assert len(me.polygons)==0
    else:
     p,u=d['p'],d['u']
     assert len(me.polygons)==len(d['j']) and len(me.materials)==1
    assert np.array_equal(sd._read(me.vertices),p)
    assert np.array_equal(sd._read(me.shape_keys.key_blocks['Surface'].data),p)
    v=sd._read(me.shape_keys.key_blocks['Flow'].data)
    maxerr=max(maxerr,float(np.max(np.abs((v-p)-u/24.))))
    assert maxerr<1.e-6
    k=me.shape_keys.animation_data.action.fcurves[0]
    for delta in [-.164,0.,.164]:
     assert abs(k.evaluate(f+delta)-delta)<.00006,(num,name,k.evaluate(f+delta))
     for a in ob.animation_data.action.fcurves:
      if a.data_path in ('hide_viewport','hide_render'):assert a.evaluate(f+delta)<.5
    total+=1
 print('Verified',total,'exposures and shape velocity. Error in metres per frame',maxerr,flush=True)
 return total
