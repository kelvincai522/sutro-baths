import bpy,sys,numpy as np
from pathlib import Path
R=Path.cwd()
sys.path[:0]=[str(R),str(R/'billow')]
from riderweight import *
from toboggan import _BONES,_rows
sc=bpy.context.scene;body=sc.objects[BODY];rig=body.parent
pb=rig.pose.bones;act=rig.animation_data.action;ng=body.modifiers['Expression'].node_group
def q(k,t):
 b=pb[_BONES[k]]
 path=b.path_from_id('rotation_quaternion')
 a=np.array([act.fcurves.find(path,index=i).evaluate(t) for i in range(4)])
 a[1:]=b.bone.matrix_local.to_3x3() @ a[1:] if False else np.array(b.bone.matrix_local.to_3x3()) @ a[1:]
 return np.rad2deg(np.arcsin(a[1:]))*2
def grip(t):
 return np.round([ng.animation_data.action.fcurves.find(n.outputs[0].path_from_id('default_value')).evaluate(t) for n in ng.nodes if n.type=='VALUE'],1)
print('Mats',[(m.name) for m in body.data.materials])
print('Detail',[(m.name) for m in sc.objects[DETAIL].data.materials])
print('Bed',X0,Y0,H,L,D[-1],Z0[-1])
for t in [702,712,714,715,716,717,718,719,720,721,722,723,724,725,726,727,728,729,730,731,732,733,734,737,740]:
 print(t,'Expression',grip(t),np.round([q(k,t)[0] for k in [20,21,22]],1))
for k in [7,8,9,14,15,16]:
 b=pb[_BONES[k]].bone
 print(k,np.round(list(b.head_local),3),np.round(list(b.tail_local),3))
