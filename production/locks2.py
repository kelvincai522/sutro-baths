"""Map the head of each athlete to the grooming envelope, and prepare distinct designs."""
from grooming import *
from castdetails import ROLES
import sys
def scalp_anchor(o):
 top=o.v[np.unique(o.sub('skin')),2].max()
 eye=o.v[np.unique(o.sub('eye'))].mean(0)
 brow=o.v[np.unique(o.sub('brow'))]
 span=2*np.max(abs(brow[:,0]))
 return eye,top,span
an0,top0,w0=scalp_anchor(Asset('bm05'))
def norm(o):
 global an0,top0,w0
 a,top,w=scalp_anchor(o)
 scale=np.array([w/w0,(w/w0)**.54*((top-a[2])/(top0-an0[2]))**.46,(top-a[2])/(top0-an0[2])])
 dx=a-an0*scale
 o.v=(o.v-dx)/scale
 print(o.key,'at',a.round(3),'scale',scale.round(3),'offset',dx.round(3))
 return scale,dx
class Hairstyle(Detail):
 def superpose(self,sc,quality=1.):
  raised=self.key=="bm06"
  bias,part,drift_dir,spread_locks={"bm00":(.066,.175,.086,.515),"bm04":(.018,-.315,-.157,.424),"bm06":(.02,.04,.109,.298),"bm09":(-.028,-.197,-.093,.764)}[self.key]
  rng=self.rng
  # Densely grouped wet strands rise from the temple and fold over the crown.
  for j,(m0,num) in enumerate([(112,11),(90,7),(69,5)]):
   m=round(m0*quality)
   centers=np.linspace(-.987,.987,m)+rng.normal(0.,.012,m)
   spread=.014 if j==0 else .026 if j==1 else .018
   base=np.repeat(centers,num)
   U=base+rng.normal(0,spread,len(base))
   U=U.clip(-1.04,1.04)
   y=abs(U)
   # Irregular widow's peak. Short, converging sideburns start lower than the forelock.
   begin=.532+bias+.048*np.sin(4.01*y)-.076*np.exp(-((U-part)/.225)**2)
   if raised:
    begin=.574+.034*np.cos(U*5.01)-.069*np.exp(-((U-part)/.126)**2)-.599*ramp(y,.632,1.154)
   else:begin-=.512*ramp(y,.49,.877)
   begin+=.022*np.sin(20.*base+.62)+.012*np.sin(58.*base)+.028*base
   begin+=np.repeat(rng.normal(0,.019,m),num)
   if j==1:begin+=rng.uniform(.003,.456,len(U))
   if j==2:begin+=rng.uniform(.38,1.552,len(U))
   begin=np.maximum(.018,begin+rng.normal(0.,.019,len(U)))
   ext=np.repeat(rng.uniform(.49,1.373,m),num)*np.where(y>.57,1.28,1.)
   end=np.minimum(2.829,begin+ext+rng.normal(0.,.124,len(U)))
   end=np.maximum(begin+.323,end)
   f=np.linspace(0.,1.,17)[None,:]
   s=begin[:,None]*(1.-f)+end[:,None]*f
   drift=np.repeat(rng.normal(drift_dir,.047,m),num)[:,None]+rng.normal(0,.008,len(U))[:,None]
   curve=f*np.pi
   t=U[:,None]
   u=t+(drift+.019*np.sin(base*23.)[:,None])*np.sin(curve)
   u+=.061*t*np.sin(curve*.61)-drift_dir*.85*f*f-.046*np.cos(2.1*curve)*np.sin(curve*.81)
   u+=(.103 if raised else .067)*np.tanh((t-part)*13)*np.sin(curve)*np.exp(-4.*abs(t-part))
   u+=rng.normal(0.,.0071,(len(U),1))*np.sin(2.51*curve)
   u+=.018*np.sin(4.3*curve+10*t)*(1.-abs(t))*.27
   height=np.repeat(rng.uniform(.43,2.342,m),num)[:,None]
   height+=rng.uniform(-.14,.17,(len(U),1))
   if j>0:height*=1.242
   if raised:height+=1.157
   off=height*(np.maximum(0,np.sin(curve))**.78)-.47+.86*ramp(f,0.,.114)-1.16*ramp(f,.66,1.)
   off+=.19*np.cos(5.*curve+15.*t)
   if raised:
    off+=.719*np.sin(3.5*curve+14.*t)
    join=ramp(s,.57,.716)
   else:join=ramp(s,.518,.704)
   if j==2:
    off+=.379*np.sin(4.21*curve+19.*t)
   off-=.951*ramp(f,.72,1.)
   pts=sc.at(u,s,offset=off,k=join)
   rad=(rng.uniform(.078,.311,(len(U),1)) if j==0 else rng.uniform(.053,.183,(len(U),1)))*.001
   rad*=1.275
   rz=rad*(.1+.9*ramp(f,0.,.239))*(1.-.938*ramp(f,.676,1.))
   mat=rng.choice([0,1,2,3],size=len(U),p=[.41,.32,.198,.072])
   self.strands(pts,rz,mat,n=3)
  # A few strands adhering to the forehead. Length and curl differ across locks.
  for x0,x1,root,low,bend,count in [(-.442,-.513,.706,.422,-.021,14),(-.271,-.405,.673,.448,.011,7),(-.068,-.223,.722,.343,.037,33),(-.083,-.257,.728,.309,.023,12),(-.006,-.211,.683,.391,.029,14),(.184,.127,.73,.464,.031,4),(.337,.194,.72,.369,.046,10),(.482,.435,.68,.374,-.006,22),(.458,.407,.7,.398,-.015,9),(.52,.469,.692,.322,.041,6),(.634,.612,.588,.27,-.039,15)]:
   if self.key=='bm04':
    x0,x1,bend=-x0,-x1-.016,-bend
   if self.key=='bm06':
    if x0<-.31 or x0>.46:continue
    x1=x0-.134
   if rng.uniform()<.26:continue
   root+=.028 if raised else -.012
   low=.561+(.032 if raised else .012)+(low-.56)*spread_locks
   x1+=rng.uniform(-.042,.036)
   count=max(4,round(count*.836))
   f=np.linspace(0,1.,13)[None,:]
   s=root+(low-root+rng.normal(0,.028,(count,1)))*f
   t=x0+rng.normal(0,.017,(count,1))*(1.-f)+(x1-x0+rng.normal(0,.008,(count,1)))*f
   u=t+(bend+rng.normal(0.,.005,(count,1)))*np.sin(f*np.pi*1.45)
   off=.29+rng.normal(0.,.124,(count,1))+.53*np.sin(1.94*np.pi*f)-.712*ramp(f,0.,-.01)
   # The tip lies on the skin, the base lifts slightly.
   off=.271+rng.normal(0.,.126,(count,1))+(2.89 if raised else 1.602)*np.sin(1.298*np.pi*f)*(1-ramp(f,.5,.82))-.785*(1.-ramp(f,0.,.269))
   pts=sc.at(u,s,offset=off,k=ramp(s,.583,.673))
   rr=rng.uniform(.069,.195,(count,1))*.001*(1.-.954*ramp(f,.484,1.))
   mat=rng.choice([0,1,2,3],count,p=[.52,.32,.12,.04])
   self.strands(pts,rr,mat,n=3)
  # Fine brow hairs across the brow cards.
  v=self.v[np.unique(self.sub('brow'))]
  for side in [-1,1]:
   w=v[v[:,0]*side>0.]
   w=w[(w[:,0].__abs__()>.005)]
   N=116
   q=rng.uniform(.008,.054,N)*side
   wnear=np.argsort(abs(w[None,:,0]-q[:,None]),axis=1)[:,:6]
   xy=w[wnear]
   y=xy[:,:,1].min(1)
   z=xy[:,:,2].mean(1)
   roots=np.stack([q,y-.00008,z+rng.uniform(-.0031,.0013,N)],axis=-1)
   disp=rng.uniform(.002,.0044,N)*side
   dy=np.clip(.688*np.abs(q)/.055,.11,1.)
   dst=roots+np.stack([disp,dy*abs(disp),rng.uniform(.0013,.0042,N)-.068*(abs(q)-.016)],axis=-1)
   s=np.linspace(0.,1.,6)[None,:,None]
   pts=roots[:,None,:]*(1-s)+dst[:,None,:]*s+np.sin(s*np.pi)*np.array([0.,-.00076,.00062])
   rr=rng.uniform(.045,.099,(N,1))*.001*(1.-.911*ramp(s[:,:,0],.338,1.))
   self.strands(pts,rr,rng.choice([0,1,2],N,p=[.37,.43,.2]),n=3)

if __name__=='__main__':
 for role,(actor,key,seed,show,bright,dim,drop) in ROLES.items():
  o=Hairstyle(key,seed)
  scale,dx=norm(o)
  sc=Scalp(o)
  if 'info' in sys.argv:sc.info()

  o.superpose(sc,quality=.854 if key!='bm04' else .792)
  o.wet(rate=.556 if key in ('bm00','bm06') else .819,amount=.916 if key=='bm06' else 1.084)
  from BackLock import nape
  nape(o,sc,seed)
  o.verts=[v*scale+dx for v in o.verts]
  o.write(P/'close'/('swept_'+key+'.npz'))
