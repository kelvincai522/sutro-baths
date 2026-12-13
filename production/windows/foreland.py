"""Raised edges, recesses and fitted talus on the Point Lobos headland.

Retain all the coast survey topology outside the trimmed area. Extend the
survey with a conforming patch that shares the exact old boundary loop.
"""
from pathlib import Path
import numpy as np
import bpy
from hashlib import sha256
from breccia import _read,_field,_write
FOLDER=Path(__file__).resolve().parents[1]/'glen'
TOP='Point Lobos • the lee of the headland'
SCATTERS=('Southward spur • seams of detritus','Scree • blocks at the foot of the cliff')
NAME='Sandstone and shale'
def source(tag):
 return [FOLDER/(name+tag+'.npz') for name in ('beds','talus')]
def data(tag):
 return [dict(np.load(p)) for p in source(tag)]
def digest(tag):
 return ''.join(sha256(p.read_bytes()).hexdigest() for p in source(tag))
def apply(sc,tag='A'):
 a,b=data(tag)
 o=sc.objects[TOP];me=o.data
 if NAME in o:return verify(sc,tag)
 assert me.users==1 and len(me.materials)==1 and len(me.uv_layers)==0
 v=_read(me.vertices,'co');q=_read(me.loops,'vertex_index',1).reshape(-1,3)
 attr=_read(me.attributes['Along the tide'].data,'vector')
 assert len(v)==1812126 and len(q)==3610360 and len(me.polygons)==len(q)
 n=a['v'];num=len(n)
 assert np.array_equal(v[n],a['original'])
 assert np.min(v[n,2])>12.
 ids=np.r_[n,np.arange(len(v),len(v)+len(a['p'])-num)].astype('i')
 outside=np.ones(len(q),bool);outside[a['idx']]=False
 tri=np.concatenate([q[outside],ids[a['q']]]).astype('i')
 v[n]=a['p'][:num];attr[n]=a['material'][:num]
 points=np.concatenate([v,a['p'][num:]]).astype('f')
 fields=np.concatenate([attr,a['material'][num:]]).astype('f')
 assert np.all(np.isfinite(points)) and np.all(np.isfinite(fields))
 assert tri.min()>=0 and tri.max()<len(points)
 del v,q,attr
 me.clear_geometry()
 me.vertices.add(len(points))
 me.vertices.foreach_set('co',points.ravel())
 me.loops.add(tri.size)
 me.loops.foreach_set('vertex_index',tri.ravel())
 me.polygons.add(len(tri))
 me.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype='i'))
 me.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype='?'))
 fld=me.attributes.get('Along the tide') or me.attributes.new('Along the tide','FLOAT_VECTOR','POINT')
 fld.data.foreach_set('vector',fields.ravel())
 me.update(calc_edges=True)
 assert not me.validate(verbose=False)
 assert len(me.materials)==1
 assert np.array_equal(_read(me.vertices,'co'),points)
 assert np.array_equal(_read(me.attributes['Along the tide'].data,'vector'),fields)
 del fields,tri,points
 for r,key in enumerate(SCATTERS):
  mesh=sc.objects[key].data
  p,i,s,t=_field(mesh);k=str(r)
  j=b['j'+k]
  assert np.array_equal(i[j],b['i'+k])
  p[j]=b['p'+k];s[j]=b['s'+k]
  _write(mesh,[p,i,s,t])
 o[NAME]=digest(tag)
 o['Upper bank']='Subdivided survey. The short bedding planes and fissures are an interpretation of the shoreline.'
 o.update_tag()
 return verify(sc,tag)
def verify(sc,tag='A'):
 a,b=data(tag);o=sc.objects[TOP];me=o.data
 assert o[NAME]==digest(tag)
 assert len(me.vertices)==1812126+len(a['p'])-len(a['v'])
 assert len(me.polygons)==3610360+len(a['q'])-len(a['idx'])
 ids=np.r_[a['v'],np.arange(1812126,len(me.vertices))].astype('i')
 assert np.array_equal(_read(me.vertices,'co')[ids],a['p'])
 assert np.array_equal(_read(me.attributes['Along the tide'].data,'vector')[ids],a['material'])
 for r,key in enumerate(SCATTERS):
  p,i,s,t=_field(sc.objects[key].data);k=str(r)
  j=b['j'+k]
  assert np.array_equal(i[j],b['i'+k]) and np.array_equal(p[j],b['p'+k])
  assert np.array_equal(s[j],b['s'+k]) and (s>0.).all()
 return len(a['p']),len(b['j0']),len(b['j1'])
