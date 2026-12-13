"""Save local evaluated points before and after the existing GN and armature stack."""
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from common import _norm,_keys,_coords
from time import perf_counter
def mute(ob):
 found=False
 order=[]
 for m in ob.modifiers:
  if m.type=='ARMATURE':found=True
  if found:
   order.append((m,m.show_viewport));m.show_viewport=False
 return order
def capture(sc,fs,source='base',bind=True,trim=True):
 t0=perf_counter()
 fs=np.asarray(fs)
 o=sc.objects[BODY]
 b=sc.objects[DETAIL]
 size=len(o.data.vertices)
 data={'time':fs}
 t,m=tri(b)
 used=np.where((abs(_coords(b)[:,0])>.021)&(_coords(b)[:,2]>.015)&(_coords(b)[:,2]<.618))[0]
 if trim:
  used=np.unique(t[np.isin(t,used).any(1)])
  data['ids']=used
 print('Capture',len(fs),size,len(used),flush=True)
 for label in (['posed','bind'] if bind else ['posed']):
  if label=='bind':disabled=mute(o)+mute(b)
  data[label]=np.empty((len(fs),size,3),'f')
  if trim:data[label+'_extra']=np.empty((len(fs),len(used),3),'f')
  if label=='posed':
   data['matrix']=np.empty((len(fs),4,4))
   data['bones']=np.empty((len(fs),25,4,4))
  for i,f in enumerate(fs):
   dg=frame(sc,float(f))
   obj=o.evaluated_get(dg)
   data[label][i]=_coords(obj)
   if trim:
    extra=b.evaluated_get(dg)
    data[label+'_extra'][i]=_coords(extra)[used]
   if label=='posed':
    data['matrix'][i]=np.array(obj.matrix_world)
    rig=o.parent.evaluated_get(dg)
    data['bones'][i]=np.stack([np.array(rig.pose.bones[n].matrix) for n in BONES])
   if i%80==0:print('Frame',label,i,f,'elapsed',round(perf_counter()-t0,2),flush=True)
  if label=='bind':
   for m,show in disabled:m.show_viewport=show
 np.savez(out/(source+'.npz'),**data)
 print('Elapsed',round(perf_counter()-t0,2))
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 sc=load('case',light=False,props=False)
 dt=float(args[0]) if args else .125
 capture(sc,np.arange(381.5,420.01,dt))
