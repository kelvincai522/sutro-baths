import bpy,os,sys,time
from pathlib import Path
sys.path.insert(0,os.getcwd())
import rendering
from optical_tests import optimise
from pathlib import Path
base=Path('previews/scatter')
base.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(Path('scene/STUDY.blend').resolve()),load_ui=False,use_scripts=False)
sc=bpy.context.scene;rendering.gpu()
r=sc.render
c=sc.cycles
r.resolution_x=2208
r.resolution_y=1242
r.resolution_percentage=100
c.samples=52
r.image_settings.file_format='JPEG';r.image_settings.quality=99
sc.frame_set(411)
for i,(name,opt) in enumerate([
 ('original',[]),('single',['single']),('all',['all']),('notree',['notree']),
 ('noScatter',['scat','0.']),('noVol',['scat','cut']),('noMarine',['nogroup']),('fewer',['bounce','5'])
]):
 t0=time.perf_counter()
 print('RUN',name,'options',opt,flush=True)
 optimise(sc,opt)
 rendering.shot(sc,str(base/(name+'.jpg')))
 print('Benchmark %02d  %s %.3fs'%(i,name,time.perf_counter()-t0),flush=True)
