"""Adapt the high-board greeting to a swan dive as the camera climbs to gallery level."""
from swimmers import *
from frustum import projection
from spec import BOUNCE

def actor(launch,speed=2.787,vz=2.274,swim=2.48):
 return dive(Body('bm06',event_times(launch)),random.Random(6544),4,launch,speed,vz,swim,swan=True)
def test(b,launch,cam):
 for p in [lambda b:finger(b,1),lambda b:mouth(b),lambda b:b.p,lambda b:toes(b,1)]:print(impact(b,p,launch))
 raw=np.stack([b.p,mouth(b),finger(b,1),finger(b,-1),toes(b,1),toes(b,-1)],1)
 ts_full=np.arange(1441)/24.
 q=CubicSpline(b.t,raw)(ts_full)
 piv=projection(q,cam[:,None])
 print(" frame    xyz              camera             pitch   pelvis xy        sides         extents y     subject dist m")
 for j in range(775,852,3):
  pp=piv[j,:,:2]
  print('%04d'%(j+1),q[j,0].round(2),cam[j,:3].round(1),cam[j,4].round(1),pp[0].round(2),pp[:,0].min().round(2),pp[:,0].max().round(2),pp[:,1].min().round(2),pp[:,1].max().round(2),piv[j,:,2].min().round(2))
def update(b):
 root=Path('geometry/perf')
 d=dict(np.load(root/'cut1/action.npz'))
 for k,v in b.export().items():d['3_'+k]=v
 np.savez(root/'action.npz',**d)
 save_marks('testflight',[(b,{'name':'On the high board'})],['diver'])
 q=dict(np.load(root/'cut1/action_touch.npz'));x=dict(np.load(root/'testflight_touch.npz'))
 q['p'][3]=x['p'][0]
 q['types'][3]='diver'
 np.savez(root/'action_touch.npz',**q)
if __name__=='__main__':
 launch=BOUNCE[4]
 b=actor(launch)
 test(b,launch,np.load('geometry/'+sys.argv[1]+'.npy'))
 if 'bake' in sys.argv:update(b)
