import bpy,os,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
root=Path.cwd()
d=root/'stepaway'
sys.path.insert(0,str(root))
sys.path.insert(1,str(d))
import perch as P,footboard as B
name='Coming out  ·  539'
trim='Sea bathing • 539'
origin=np.array((21.939,46.722,1.23))
def get(source='extract.blend',fixtures=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    with bpy.data.libraries.load(str(d/source),link=False) as (s,t):
        t.objects=[n for n in s.objects if fixtures or n.startswith((name,trim))]
    for o in t.objects:
        sc.collection.objects.link(o)
    sc.frame_set(390)
    bpy.context.view_layer.update()
    return sc,sc.objects[name],sc.objects[trim]
def point(ob):
    v=P._coords(ob)
    m=np.array(ob.matrix_world)
    return v@m[:3,:3].T+m[:3,3]-origin
def surf(o):
    me=o.data
    tri=B._triangles(me)
    mat=np.empty(len(tri),'i')
    me.loop_triangles.foreach_get('material_index',mat.ravel())
    return tri, mat
def weights(o):
    w=np.zeros((len(o.data.vertices),len(P.BONES)))
    name={g.index:P.BONES.index(g.name) for g in o.vertex_groups if g.name in P.BONES}
    for i,v in enumerate(o.data.vertices):
        for g in v.groups:
            if g.group in name:w[i,name[g.group]]=g.weight
    return w
