import os,bpy,sys,numpy as np
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;R=D.parent
sys.path[:0]=[str(R),str(D)]
from hydraulics import native
import billow,rendering,uncoil
args=sys.argv[sys.argv.index('--')+1:]
take=args[0]
sc=bpy.context.scene
base=R/'hydraulics'/'cache'/take/'packed'
if take!='skim':print('Updated',billow.apply(sc,base),flush=True)
for f in [650,655,656,660,665,666,670,683,695,711,716,718,719,720,721,722,723,724,726,729,744,758,767,774,777,778,780]:
 for offset in ([-.164,0.,.164] if f in (716,718,722,724) else [0.]):
  native.confirm(sc,base,f,offset,False)
print('Confirmed 35 shutter positions',flush=True)
if len(args)<2:sys.exit(0)
with bpy.data.libraries.load(str(D/('rig.blend' if take=='skim' else 'checked.blend'))) as (a,b):
 b.objects=[uncoil.BODY,uncoil.DETAIL]
for m in b.objects:sc.collection.objects.link(m)
rig=b.objects[0].parent;sc.collection.objects.link(rig)
if take!='skim':print('Checked pose',uncoil.verify(sc))
def surface(name,xyz,color,rough,metal):
 m=bpy.data.meshes.new(name);m.from_pydata(xyz,[],[(0,1,2,3)]);m.update()
 o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 n=next(k for k in mat.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
 n.inputs['Base Color'].default_value=(*color,1.)
 n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
 m.materials.append(mat)
surface('Standing water',[(0.,16.,0.),(50.,16.,0.),(50.,96.,0.),(0.,96.,0.)],(.013,.084,.107),.22,.46)
surface('End wall',[(0.,84.,-.1),(60.,84.,-.1),(60.,84.,19.),(0.,84.,19.)],(.079,.083,.077),.61,.07)
rendering.gpu()
sc.render.resolution_x=2880;sc.render.resolution_y=1620;sc.render.resolution_percentage=100
sc.render.use_motion_blur=False
sc.cycles.samples=23;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_use_gpu=True
sc.cycles.adaptive_threshold=.042;sc.cycles.adaptive_min_samples=7
sc.camera.data.dof.use_dof=False
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.83
sc.render.use_border=True;sc.render.use_crop_to_border=True
sc.render.border_min_y=.135;sc.render.border_max_y=.858;sc.render.border_min_x=.314;sc.render.border_max_x=.686
out=D/take;out.mkdir(exist_ok=True)
for t in args[1:]:
 f=int(t);sc.frame_set(f)
 print('Compare',f,'lens',sc.camera.data.lens,flush=True)
 rendering.shot(sc,out/(t+'.png'))
