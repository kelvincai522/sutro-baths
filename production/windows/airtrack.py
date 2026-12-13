"""Track north from the Cliff House station into the wind."""
from outcrop import *
import plumb
from rendering import gpu,shot
def camera_pose(f):
 u=(f-1)/(FRAMEEND-1)
 p=V((-30.89-42.13*u+22.97*u**2,-87.71+68.42*u+11.863*u**2,21.36-17.39*u+6.14*u*u))
 # Small, correlated movements of the pointing axis as the body turns.
 p+=V((.028*sin(10.8*u+2.4)+.0061*sin(25.87*u),.019*cos(9.46*u)+.0038*sin(23.559*u),.038*sin(11.43*u-1.75)+.0096*cos(18.77*u)))
 yaw=rad(1.56+8.44*u+53.46*u*u-17.19*u**3+.094*sin(8.5*u))
 pitch=rad(-4.64-8.28*u+7.59*u*u-.23*sin(5.41*u)+.041*cos(16.45*u))
 roll=rad(.114-.67*sin(3.79*u)+.039*sin(20.94*u))
 dx,dy,dz,ay,ap,ar=plumb.sample(f)
 p+=V((dx,dy,dz))
 yaw+=ay;pitch+=ap;roll+=ar
 target=V((sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)))
 rot=target.to_track_quat('-Z','Y')@Quaternion((0,0,1),roll)
 return p,rot,18.91+3.819*u*u*(3.-2.*u),69.2-22.75*u
def keyframes(cam):
 cam.rotation_mode='QUATERNION'
 for f in np.arange(-1.,FRAMEEND+3.01,.5):
  p,q,lens,focus=camera_pose(f)
  cam.location=p;cam.rotation_quaternion=q
  cam.data.lens=lens;cam.data.dof.focus_distance=focus
  for k in ('location','rotation_quaternion'):
   cam.keyframe_insert(k,frame=f)
  cam.data.keyframe_insert('lens',frame=f)
  cam.data.dof.keyframe_insert('focus_distance',frame=f)
 for block in (cam,cam.data):
  for fc in block.animation_data.action.fcurves:
   for key in fc.keyframe_points:key.interpolation='LINEAR'
def configure():
 import look
 cam=look.setup()
 cam.name='North from Cliff House • coastal survey'
 scene.name='Sutro Baths  •  The western elevation'
 scene.frame_end=FRAMEEND
 cam.data.clip_start=.087;cam.data.clip_end=62900.
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=5.
 cam.data.dof.aperture_blades=9
 cam.data.lens=19.
 keyframes(cam)
 c=scene.cycles
 c.sample_clamp_direct=0.;c.sample_clamp_indirect=8.5
 c.diffuse_bounces=3;c.glossy_bounces=4
 c.max_bounces=8;c.transmission_bounces=5;c.volume_bounces=1
 c.use_denoising=True
 c.samples=112;c.adaptive_threshold=.032;c.adaptive_min_samples=13
 c.preview_samples=28;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.36
 scene.render.motion_blur_shutter=.428
 scene.render.use_motion_blur=True
 scene.render.film_transparent=False
 scene.render.resolution_percentage=100
 scene.render.resolution_x=3840;scene.render.resolution_y=2160
 scene.render.image_settings.file_format='OPEN_EXR'
 scene.render.image_settings.color_mode='RGB'
 scene.render.image_settings.color_depth='16';scene.render.image_settings.exr_codec='PIZ'
 scene.view_settings.exposure=-1.39
 scene.frame_set(1)
 return cam
def sun(probe="kloppenheim_06_puresky",off=0.,ev=1.):
 stats=json.loads((HERE/"ground"/"lights.json").read_text())[probe]
 # Point the sun in the same direction as the light sources inside the Baths.
 # Align the overcast HDR sun to the astronomical bearing and feather the
 # highest values. Direct light is integrated by a 0.85 degree solar source.
 world=bpy.data.worlds.new('Broke through the sea layer');world.use_nodes=True
 scene.world=world
 t=world.node_tree;t.nodes.clear()
 s=node(t,'ShaderNodeTexCoord',-1694,39)
 a=node(t,'ShaderNodeVectorRotate',-1436,186,rotation_type='EULER_XYZ')
 connect(t,a,0,s.outputs['Generated'])
 phi=atan2(AXIS.y,AXIS.x)
 connect(t,a,'Rotation',(0.,0.,rad(-stats['bearing']+off)-phi))
 # Gentle angular drift of the distant bank, in the same direction as
 # the shadow deck. The principal sun remains fixed over the twelve seconds.
 v0=np.array(a.inputs['Rotation'].default_value)
 data=np.array([v0,[v0[0]+.0024,v0[1]-.00197,v0[2]-.007812]])
 animate(t,a.inputs['Rotation'].path_from_id('default_value'),[1.,288.],data)
 env=node(t,'ShaderNodeTexEnvironment',-1203,317,image=imagefile(SOURCE/(probe+'.hdr')))
 connect(t,env,0,a)
 y=node(t,'ShaderNodeRGBToBW',-882,121);connect(t,y,0,env)
 den=calc(t,'MAXIMUM',y,25.,x=-630,y=12)
 w=calc(t,'DIVIDE',25.,den,x=-377,y=12)
 limit=rgb(t,'MULTIPLY',env,w,1.,-116,286)
 tint=rgb(t,'MULTIPLY',limit,(.971,1.,1.053),1.,112,351)
 bg=node(t,'ShaderNodeBackground',372,352)
 connect(t,bg,'Color',tint);connect(t,bg,1,float(4.285/stats['above'])*ev)
 finish(t,bg,x=640,y=345)
 d=bpy.data.lights.new('Pale sun • west southwest','SUN')
 d.color=(1.,.805,.599);d.energy=7.724;d.angle=rad(.861)
 sun=obj('Pacific • sun through high cloud',d,DAY)
 sun.location=AXIS*120.
 sun.rotation_euler=(-AXIS).to_track_quat('-Z','Y').to_euler()
 return sun
def testwater():
 q,t=mat('Water level • survey datum','#22535a')
 v,n=geom(t);v=vec(t,'MULTIPLY',v,(.528,1.64,1.),-2849,319)
 bump0=noise(t,v,1.742,4.72,.585,-2228,515)
 nm=bump(t,bump0,.043,.906,-1613,347)
 p=bsdf(t,(.019,.069,.072),.166,normal=nm,spec=.497,x=-932)
 connect(t,p,'IOR',1.333)
 finish(t,p)
 b=B('Datum',SEA);b.flat(-12140.,8250.,-4211.,6310.,1.03,q);b.finish()
def testhouse():
 t=basic('West • study of volume','#ada290')
 q=basic('Glazing • study of volume','#657780',.129,.176)
 sy=-31.33;ny=60.42;west=-6.18
 for k in range(3):
  x=west+23.4*k
  start=sy if k<2 else sy-18.
  b=B('Bay '+str(k),'04   Exterior')
  b.span((x,start,3.7),(x+23.4,ny,17.13),t)
  if k==0:b.span((x-.136,start+.3,5.97),(x+.085,ny-.18,16.412),q)
  for i in range(22):
   A=23.4*i/22;B0=23.4*(i+1)/22
   za=17.13+sqrt(17.95**2-(A-11.7)**2)-sqrt(17.95**2-11.7**2)
   zb=17.13+sqrt(17.95**2-(B0-11.7)**2)-sqrt(17.95**2-11.7**2)
   b.quad((x+A,start,za),(x+B0,start,zb),(x+B0,ny,zb),(x+A,ny,za),t)
   b.quad((x+A,start,17.129),(x+B0,start,17.129),(x+B0,start,zb),(x+A,start,za),t)
  b.finish()
def flag():
 b=B('Flag Rock • mast and stays','05   Flag Rock')
 t=basic('Shipwright • weathered spar','#8b795e')
 guy=basic('Stays • tarred line','#514832',.74)
 position=V((-72.988,-19.78,9.407))
 top=position+Z*9.702
 b.barrel(position-Z*.6,top,.166,t,16,.074)
 b.ball(top,.141,t)
 for d in [(3.92,1.91,-1.07),(-2.25,3.717,-1.618),(-.81,-5.18,-1.1)]:
  pin=position+V(d)
  b.beam(pin-Z*.9,pin+Z*.6,.093,.084,t)
  pegs=[top-Z*2.533,pin+Z*.42]
  b.tube([pegs[0].lerp(pegs[1],u)-Z*(.228*u*(1.-u)) for u in np.linspace(0.,1.,24)],.016,guy,6)
 b.finish()
