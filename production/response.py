"""Eyelines, glances, applause. Keep all choreography during these short reactions."""
from hydro import reload_pose
from swimmers import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Slerp
from functools import lru_cache
def sample(b,t):
 x=Body(b.key,t)
 shapes=b.Q.shape[1:]
 x.p[:]=CubicSpline(b.t,b.p)(t)
 def rotate(v):
  return Slerp(b.t,Rotation.from_matrix(v))(t).as_matrix()
 x.world=rotate(b.world)
 for i in range(shapes[0]):x.Q[:,i]=rotate(b.Q[:,i])
 return x
perf=Path('geometry/perf')
@lru_cache(None)
def target(name):
 team,i={'cove':('action',0),'jump':('action',1),'rings':('action',2),'high':('action',3),'far':('action',6),'dive':('featured',0),'north':('featured',1),'warm':('featured',2)}[name]
 v=np.load(perf/(team+'_touch.npz'))['p'][i,:,1]
 q=.48*adj(v[:,2])+.52*v[:,2]
 v[:,2]=np.maximum(q,.046)
 return v
def adj(x):
 return gaussian_filter1d(x,2.44)
# Source, cue and duration for a glance or held gaze.
pairs=[
 ('cove',.214,3.462,[488,489,490]),
 ('jump',5.568,8.725,[514,516,517]),
 ('dive',15.171,19.033,[535,536,537,538]),
 ('rings',23.617,26.42,[549,550,551]),
 ('north',28.731,32.324,[574,575,576,578,579]),
 ('high',32.688,36.366,[580,581,582,583,584,556,557,558,560,129,130,131]),
 ('warm',46.017,49.575,[620,621,622,623,619,624]),
 ('far',53.39,56.171,[553,554,555,556])
]
# Non-identical applause with independently timed beats.
clap={488:[1.91,2.231,2.546,2.838,3.14],537:[17.668,17.973,18.265,18.612],584:[34.694,34.997,35.297,35.61,35.953,36.26],129:[35.415,35.746,36.13,36.497],623:[47.551,47.846,48.175,48.497]}
def applaud(b,seq,who):
 t=b.t
 q=b.clone()
 f=np.interp(t,seq,np.arange(len(seq)))
 opening=np.maximum(0,(abs(np.sin(f*pi))-.186)/.814)**1.36
 opening+=(t<seq[0])*ease(t,seq[0],seq[0]-.155)
 opening+=(t>seq[-1])*ease(t,seq[-1],seq[-1]+.154)
 lift=.018*np.sin(3.61*t+who)
 ht=.38+.031*np.sin(who*7)+.0078*cos(2.727*t)
 shift=.032*sin(who*2.78)+.011*sin(t*3)
 for s in [1,-1]:
  # One hand steep, one flatter. Wrist centers remain slightly apart at contact.
  a=139+17.4*s+6.27*sin(t*2.783)
  pos=v3(shift+s*({623:.01425,129:.02743,537:.01969}.get(who,.0188)+(.146-.032*s)*opening),-.402+(.046+.021*s)*opening-.022*s+.016*cos(3.16*t),ht+lift-.036*s+.019*s*opening)
  q.reach(s,b.s*pos,v3(s*.416,.19,-1.12),shrug=8.36-6.87*opening,spin=13,lift=1.8,hand=Ry(-s*opening*4.62)@Rx(-a)@Ry(-s*11.13)@Rz(s*39.2))
 weight=bump(t,seq[0]-.735,seq[0]-.136,seq[-1]+.078,seq[-1]+.747)
 b.blend(q,weight,include=[6,7,8,9,13,14,15,16],root=False)
 # Report exact distances and extension of hands, used by stage sound.
 both=np.stack([b.point(i,b.B[i]*.61) for i in [9,16]])
 r=np.linalg.norm(both[0]-both[1],axis=1)
 print('applause',who,round(r.min(),3),np.interp(seq,t,r).round(3),'speed',round(np.max(np.linalg.norm(np.diff(both,axis=1),axis=2)/np.diff(t)),3))
 return b
def follow(b,who,evt,start,end):
 rng=random.Random(who*11+int(end));rand=rng.uniform
 t=b.t
 a=start+rand(-.438,.238);d=end+rand(-.26,.527)
 delay=rand(.025,.149)
 v=target(evt)
 # Anticipation and a small reaction delay.
 ts=np.arange(len(v))/24
 pos=np.stack([np.interp(t-delay,ts,gaussian_filter1d(q,3.29)) for q in v.T],axis=1)
 eye=b.point(5,(0,-.086,.071))
 direction=mv(trans(b.world@b.Q[:,3]),pos-eye)
 x,y,z=direction.T
 az=np.arctan2(x,-y)/deg
 el=np.arctan2(z,np.hypot(x,y))/deg
 # Do not track an event behind a spectator.
 face=np.clip(az*.903,-56,56)
 tilt=np.clip(el*.864,-39.5,38.4)
 weight=bump(t,a-rand(.54,.81),a,d,d+rand(.724,1.534))*rand(.89,.998)*ease(abs(az),139,93)
 local=trans(b.Q[:,5])[:,None]@b.Q[:,20:]
 p=b.clone()
 p.gaze(tilt+1.62*sin(1.788*t+who),face+1.94*sin(2.17*t+who),rand(-4,4)+1.11*sin(2.28*t))
 b.blend(p,weight,include=[4,5],root=False)
 for j in [3,4]:
  e=Rz(np.clip(az-face,-14,14))@Rx(-np.clip(el-tilt,-12,12))
  local[:,j]=slerp(local[:,j],e,weight)
 local[:,0]=local[:,0]@Rx(2.94*weight*pulse(t,end-1.1,.59))
 b.Q[:,20:]=b.Q[:,5,None]@local
 return b
def perform(g):
 book='rehearse/'+g
 metadata=json.loads((perf/(book+'.json')).read_text())['people']
 saved=dict(np.load(perf/(book+'.npz')))
 water=dict(np.load(perf/(book+'_touch.npz'))) if g!='north' else None
 for i,m in enumerate(metadata):
  who=m['seed']
  matches=[(evt,a,d) for evt,a,d,ids in pairs if who in ids]
  if not matches:continue
  b=reload_pose(book,i)
  # Every frame of each gesture. Sparse keys otherwise.
  samples=np.concatenate([np.arange(max(0,int((a-1.39)*24)),min(1441,int((d+1.92)*24)),.5 if who in clap else 1)/24 for _,a,d in matches])
  b=sample(b,np.unique(np.r_[b.t,samples]))
  for evt,a,d in matches:follow(b,who,evt,a,d)
  if who in clap:applaud(b,clap[who],who)
  for k,v in b.export().items():saved[str(i)+'_'+k]=v
  if water:
   save_marks('gestures',[(b,m)],['stand'])
   water['p'][i]=np.load(perf/'gestures_touch.npz')['p'][0]
 np.savez(perf/(g+'.npz'),**saved)
 if water:np.savez(perf/(g+'_touch.npz'),**water)
if __name__=='__main__':
 for g in ['sun','deck','lookout','planks','north']:perform(g)
 Path('sound/beat.json').write_text(json.dumps(clap))
