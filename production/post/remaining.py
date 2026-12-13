"""Grade each developed part of the selected exposure list, including disjoint rendered takes."""
from pathlib import Path
import sys,os,time,json
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
ROOT=Path(__file__).resolve().parents[1]
from exposures import master,rolls
from transfer import Segment
selection=rolls()[1]
which=sys.argv[1] if len(sys.argv)>1 else 'FGH'
def run():
 seg=Segment(1,1440,'F',str(ROOT/'edit'/'water.json'))
 include={k for k,v in selection.values() if k!='UHD'}
 if len(sys.argv)>2:include.intersection_update(sys.argv[2:])
 priority=['Arc','Weir','Amber','Curl','Pond','Dawn','Alder','Tower','Delta','UHD']
 order=sorted((f for f in range(1,1441) if selection[f][0] in include),key=lambda i:(priority.index(selection[i][0]),i))
 if 'probe' in sys.argv:print(include,len(order),flush=True)
 for stage in which:
  if stage=='F':
   from grade import Grade
   bank={}
   def handle(i):
    roll=selection[i][0]
    ex=ROOT/'frames'/roll/f'{i:04d}.exr'
    if not ex.exists() or time.time()-ex.stat().st_mtime<2.:return 0
    done=0
    for task in set(['F',seg.overrides.get(i,'F')]):
     key=roll,task
     if key not in bank:
      bank[key]=Grade(*key)
      bank[key].setup()
     cur=bank[key]
     result=cur.process(i)
     if result>0:done+=result
     data=json.loads((cur.dst/f'{i:04d}.json').read_text())
     assert master(i,data['src'],data['samples'])
    return done
  elif stage=='G':
   from stable import stage as develop
   def handle(i):return develop(i,seg)
  elif stage=='H':
   from hdrprint import expose
   def handle(i):return expose(i)
  else:raise ValueError(stage)
  start=time.time();count=0
  for f in order:
   if (ROOT/'logs'/('grade'+stage+'.stop')).exists():break
   count+=max(0,handle(f))
  print(stage,'Completed',count,'frames in',round(time.time()-start,1),'seconds',flush=True)
if __name__=='__main__':run()
