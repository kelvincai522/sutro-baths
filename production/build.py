import sys,os,bpy
sys.path.insert(0,os.getcwd())
bpy.ops.wm.read_factory_settings(use_empty=True)
from gallery import *
from look import *
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(k,default):
 if k in argv:return argv[argv.index(k)+1]
 return default
def build():
 setup();populate()
 if 'decor' in sys.argv:
  from salt import detail
  detail()
 daylight();structure();galleries()
 if 'clear' not in argv:atmosphere(float(arg('haze','.00255')))
 if 'gallery' in argv:
  b=B('Reference water')
  b.flat(.01,46.78,0,84,0,basic('Draft ocean','#195065',.148,.35,emit='#176a72',power=.19))
  b.finish()
 else:
  from pools import pools
  pools()
 if 'company' in argv:
  from performance import perform,drop_sources
  for k in arg('company','north').split(','):
   log('Placing '+k);perform(k,False)
  if "tier" in argv:
   from performance import audience
   audience()
  drop_sources()
def tests():
 scene.frame_set(int(arg("frame",1)))
 frames=[((33,10,7.58),(24,47,4.34),22),((8.38,24.49,2.74),(23,56,4.12),22),((34.19,58.69,5.7),(35.5,82,6.18),28),((31.34,67.344,5.5),(14.6,21,3.),22),((16.93,24.24,3.26),(27.44,3.26,5.2),22),((32,44.64,2.06),(47.8,44.52,5.32),23),((14.4,67.21,1.26),(14.73,82.14,3.33),26),((27.79,74.17,5.61),(35.51,82,6.55),26),((24.66,73,5.85),(28,19.2,4.33),20)]
 scene.cycles.samples=int(arg('s',26));scene.render.resolution_x=int(arg('w',1280));scene.render.resolution_y=round(scene.render.resolution_x*9/16)
 scene.render.filepath='//film/'
 if 'save' in argv:
  bpy.ops.wm.save_as_mainfile(filepath=str(PRE/(arg('name','set')+'.blend')),compress=False)
 for i in [int(x) for x in arg('views','0,1,2,3,4,5,6,7').split(',') if x]:
  a,b,f=frames[i];camera_at(a,b,f);shot(scene,'previews/'+arg('name','set')+'%02d.png'%i)
if __name__=='__main__':
 build()
 tests()
