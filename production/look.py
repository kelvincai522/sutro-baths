from finishes import *
from rendering import gpu,shot
def setup():
 scene.name='Sutro Baths  •  San Francisco, ca. 1900'
 scene.frame_end=1440;scene.frame_start=1;scene.render.fps=24
 scene.render.resolution_percentage=100;scene.render.resolution_x=3840;scene.render.resolution_y=2160
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
 gpu()
 c=scene.cycles
 c.samples=64;c.use_adaptive_sampling=True;c.adaptive_threshold=.014;c.adaptive_min_samples=8
 c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True;c.denoising_prefilter='ACCURATE'
 c.max_bounces=6;c.glossy_bounces=3;c.diffuse_bounces=3;c.transmission_bounces=5
 c.transparent_max_bounces=12;c.volume_bounces=0;c.sample_clamp_indirect=5
 c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.8;c.use_auto_tile=False
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
 scene.view_settings.exposure=.24
 scene.render.use_motion_blur=False
 scene.render.film_transparent=False
 cam=bpy.data.cameras.new('35mm • gallery tracking lens')
 cam.sensor_width=36.;cam.clip_end=1800.;cam.clip_start=.045
 ob=obj('Tide • continuous tour',cam,'00   Camera and daylight')
 scene.camera=ob
 return ob
def camera_at(p,tgt,f=23):
 cam=scene.camera;cam.location=p
 cam.rotation_euler=(V(tgt)-V(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
def daylight():
 scene.world=bpy.data.worlds.new('Maritime sky • cool fill')
 w=scene.world;w.use_nodes=True;t=w.node_tree;t.nodes.clear()
 sky=node(t,'ShaderNodeTexEnvironment',-590,300)
 sky.image=imagefile(ASSETS/'ph'/'rosendal_park_sunset_puresky.hdr')
 cr=node(t,'ShaderNodeTexCoord',-1130,290)
 mapping=node(t,'ShaderNodeMapping',-899,290);mapping.inputs['Rotation'].default_value=(0,rad(-7),rad(-118))
 connect(t,mapping,0,cr.outputs['Generated']);connect(t,sky,0,mapping)
 sc=rgb(t,'MULTIPLY',sky,(.85,1,1.18),1,-300,260)
 bg=node(t,'ShaderNodeBackground',0,160);connect(t,bg,'Color',sc);bg.inputs[1].default_value=1.48
 a=node(t,'ShaderNodeOutputWorld',255,160);connect(t,a,0,bg)
 d=bpy.data.lights.new('Sun through the roof','SUN');d.color=(1.,.738,.444);d.energy=10.7;d.angle=rad(1.05)
 sun=obj('Pacific • afternoon',d,'00   Camera and daylight');sun.location=(-18,44,23)
 sun.rotation_euler=V((1,.535,-.702)).to_track_quat('-Z','Y').to_euler()
def atmosphere(density=.004):
 m,t=mat('Aerial perspective • sea mist')
 v=node(t,'ShaderNodeVolumeScatter',0,0);connect(t,v,0,(.84,.92,1));connect(t,v,1,density);connect(t,v,2,.46)
 finish(t,None,v)
 a=B('Sunlit haze','00   Camera and daylight');a.box((33,42,8),(67,83.96,16.),m);o=a.finish();o.display_type="WIRE"
