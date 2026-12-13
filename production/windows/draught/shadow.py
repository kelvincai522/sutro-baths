"""Sample the actual moving pocket beach under its film lighting. Standard stones receive proxy shade here."""
import sys,bpy
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'windows'),str(root)]
bpy.ops.wm.read_factory_settings(use_empty=True)
args=sys.argv[sys.argv.index('--')+1:]
from strath import *
import clearstrand as wetstrand,harbour
s=scene;original=configure()
sun('kloppenheim_06_puresky',0.,1.)
d=np.load(GROUND/'point_lobos.npz')
v=d['v'];x,y,z=v.T
mask=(x>-72.)&(x<-11.)&(y>-77.)&(y<-23.)
f=d['f'];f=f[mask[f].all(1)]
idx=np.cumsum(mask)-1
o=fastmesh('Slope',v[mask],idx[f],sms=True,mat=[mass(False)],co=COAST)
attr(o.data,'Along the tide','FLOAT_VECTOR',side(v[mask],d['reflect'][mask],False))
del v,f,d,mask,idx
m=np.load(HERE/'strand'/'chips.npz')
v=m['v'];x,y,z=v.T
mask=(x>-47.)&(x<-24.)&(y>-51.)&(y<-31.)
f=m['f'];f=f[mask[f].all(1)]
idx=np.cumsum(mask)-1
o=fastmesh('Pebbles',v[mask],idx[f],sms=True,mat=[basic('Shade','#4d4b43',.483)],co=COAST)
del v,f,m,mask,idx
sea=harbour.surface()[0]
sea.hide_render=True
print(wetstrand.apply(s))
s.render.use_motion_blur=True
s.render.motion_blur_shutter=.247
s.cycles.filter_width=1.293
s.cycles.denoising_use_gpu=True;s.cycles.samples=32
s.cycles.adaptive_min_samples=10;s.cycles.adaptive_threshold=.031
s.view_settings.exposure=-.913
s.render.resolution_x=1200;s.render.resolution_y=540
s.render.image_settings.file_format='OPEN_EXR'
out=root/'previews'/'shore'/args[0];out.mkdir(exist_ok=True,parents=True)
original.animation_data_clear();original.data.animation_data_clear()
original.data.lens=36.8;original.data.dof.aperture_fstop=6.73
aim=V((-35.672,-39.,1.281));pt=V((-42.,-50.5,10.92))
original.data.dof.focus_distance=(pt-aim).length
original.location=pt
original.rotation_quaternion=(aim-pt).to_track_quat('-Z','Y')
for f in map(int,args[1:]):
 s.frame_set(f);print('FRAME',f,wetstrand.compare(s,f),flush=True)
 shot(s,out/('%04d.exr'%f))
