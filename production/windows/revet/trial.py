from pathlib import Path
import sys,bpy
root=Path.cwd();sys.path[:0]=[str(root/'windows'),str(root)]
bpy.ops.wm.read_factory_settings(use_empty=True)
from airtrack import *
import crosswash as swell,clearstrand as wetstrand,harbour,breccia
s=scene
cam=configure();sun('kloppenheim_06_puresky',0.,1.)
args=sys.argv[sys.argv.index('--')+1:]
with bpy.data.libraries.load(str(root/'scene'/'GALE.blend'),link=False) as (a,b):
 b.objects=[swell.WALL0]
s.collection.objects.link(b.objects[0])
wall=b.objects[0]
v,k,d,t=breccia._field(wall.data)
mask=(v[:,0]>-71.)&(v[:,0]<-38.)&(v[:,1]>-38.)&(v[:,1]<-21.)
breccia._write(wall.data,(v[mask],k[mask],d[mask],t[mask]))
for label,flag,name in [('point_lobos',False,'Point Lobos • the lee of the headland'),('flag_rock',True,'Flag Rock • the undercut edge')]:
 a=np.load(GROUND/(label+'.npz'))
 v=a['v'];x,y,z=v.T
 mask=(x>-71.)&(x<-35.)&(y>-47.)&(y<-20.)
 f=a['f'];f=f[mask[f].all(1)]
 idx=np.cumsum(mask)-1
 o=fastmesh(name,v[mask],idx[f],sms=True,mat=[mass(flag)],co=COAST)
 attr(o.data,'Along the tide','FLOAT_VECTOR',side(v[mask],a['reflect'][mask],flag))
 del v,x,y,z,f,a,mask,idx
sea=harbour.surface()[0];sea.hide_render=True
print('Main lot',wetstrand.apply(s))
print('New',swell.install(s),flush=True)
print('Confirmed',swell.verify(s,False),flush=True)
for f in [1,13,43,65,81,95,107,119,124,154,207,284,288]:
 s.frame_set(f)
 print('Timing',f,swell.compare(s,f),wetstrand.compare(s,f),flush=True)
s.render.use_motion_blur=True
s.render.motion_blur_shutter=.247
s.cycles.filter_width=1.293
s.cycles.denoising_use_gpu=True;s.cycles.samples=27
s.cycles.adaptive_min_samples=7;s.cycles.adaptive_threshold=.042
s.view_settings.exposure=-.913
s.render.resolution_x=1252;s.render.resolution_y=508
s.render.image_settings.file_format='OPEN_EXR'
out=root/'previews'/'shore'/args[0];out.mkdir(exist_ok=True,parents=True)
cam.animation_data_clear();cam.data.animation_data_clear()
cam.data.lens=36.87;cam.data.dof.aperture_fstop=7.023
aim=V((-54.36,-27.727,1.434));pt=V((-50.17,-39.45,8.51))
cam.data.dof.focus_distance=(pt-aim).length
cam.location=pt
cam.rotation_quaternion=(aim-pt).to_track_quat('-Z','Y')
for f in map(int,args[1:]):
 s.frame_set(f)
 print('Study',f,swell.compare(s,f),flush=True)
 shot(s,out/('%04d.exr'%f))
