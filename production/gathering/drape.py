from loom import *
weaver=ct.CDLL(str(sw/'solver.so'))
weaver.weave.argtypes=[integer,integer,integer]+[ptr]*14
weaver.weave.restype=integer
parameters=dict(steps=3,iters=7,warp=.94,weft=.91,shear=.31,bend_t=.019,bend_v=.012,
                damping=1.95,drag=1.24,tang=.13,viscosity=.102,lining=.0105,palm=.0053,friction=.39,touch=.46,
                unused=0.,slack=.003,drop=-.001,welt=1.6,pleats=0.,bias=.69,ease=0.,gust=1.,flutter=0.,shape=1.)
def anchor(l):
 u=l.y
 dy=np.gradient(l.raw,axis=0);dx=(np.roll(l.raw,-1,axis=1)-np.roll(l.raw,1,axis=1))*.5
 density=length(np.cross(dy,dx))
 density=np.clip(gaussian_filter(density,[.85,1.1],mode=['nearest','wrap'])/np.median(density),.65,1.55)
 edge=.35*ramp(u,.83,.93)+.12*ramp(u,.97,1.)
 pin=ramp(u,.096,.235)
 weight=(1.-.19*ramp(u,.825,.95))/(density*(1.+edge))
 mobility=weight*pin
 stiffness=8800.*(1.-ramp(u,.135,.31))**2+420.*(1.-ramp(u,.225,.43))**2
 return np.stack([mobility,stiffness,1./(1.+edge)],2)
def memory(l,options):
 smooth=gaussian_filter(l.raw,[.46,.78,0.],mode=['nearest','wrap','nearest'])
 # Uneven lengths of the gathers at the waistband determine a preferred
 # curvature. No wrinkle is fixed to a person or to an animation curve.
 u=l.y;theta=l.angle
 phi=1.14 if l.k==496 else 3.53
 wave=theta+.089*np.sin(3.*theta+.77*phi-.96*u)+.041*np.cos(5.*theta-phi+1.3*u)
 fold=.62*np.sin(9.*wave+phi+1.21*u)+.26*np.cos(13.*wave-.61*phi-.77*u)
 fold+=.31*np.sin(6.*wave+2.08*phi+1.4*u)+.11*np.sin(17.*wave+phi-.74*u)
 fold-=.13*(fold**2-.29)
 amp=.35+.65*ramp(u,.13,.57)-.18*ramp(u,.78,.97)
 fold*=amp*options['pleats']
 normal=xyz(np.sin(theta),-np.cos(theta),.12*np.cos(theta+phi))
 return smooth*options['bias']+fold[...,None]*normal
def pattern(l,options):
 q=l.raw.copy()
 amount=(.05+.95*ramp(l.y,.11,.37))*(1.-.84*ramp(l.y,.49,.94))
 q[:,:,:2]*=1.+amount[...,None]*options['ease']
 return q
def forcing(l,options):
 q=l.h.m.matrix[:,:3,3]@l.h.m.root[0]
 v=np.gradient(gaussian_filter1d(q,sigma=2.55,axis=0),axis=0)*96.
 a=np.gradient(v,axis=0)*96.
 # Shoreward breeze plus the apparent air speed from the walk.
 t=(time-145.)/24.-.041*(l.k-496)
 breeze=xyz(.19+.105*np.sin(3.8*t+.75)+.081*np.sin(7.03*t+2.1),
            .18+.115*np.sin(2.85*t-2.5)+.077*np.cos(8.03*t),.045*np.cos(4.97*t))
 gust=xyz(.12*np.sin(11.*t)+.18*np.cos(6.41*t),.22*np.sin(5.7*t),.05*np.cos(9.*t))
 return breeze*options['gust']+gust*options['flutter']-v,[.0,.0,-9.81]-a
def run(l,config=None,beg=117.,end=215.):
 start=monotonic();env=load('envelope%d'%l.k)
 options=dict(parameters)
 if config:options.update(config)
 opts=np.array(list(options.values()),float)
 nz,na=env.profile.shape[1:3];nh,ny=env.hand.shape[2:4]
 spec=np.array([nz,na,env.z0,env.dz,ny,nh,env.ymin,env.zmin,env.h],float)
 ids=slice(int(I(beg)),int(I(end))+1);nt=len(time[ids])
 wind,accel=forcing(l,options)
 rest=cast(pattern(l,options));mem=cast(memory(l,options));guide=cast(l.base[ids]);mat=cast(anchor(l))
 output=np.zeros_like(guide);stat=np.zeros((nt,6),float)
 args=[opts,spec,rest,mem,guide,cast(wind[ids]),cast(accel[ids]),mat,cast(env.profile[ids],'f'),cast(env.ang,'f'),cast(env.hand[ids],'f'),cast(env.pivot[ids],'f'),output,stat]
 assert len(args)==14
 err=weaver.weave(l.n,l.m,nt,*map(addr,args))
 assert err==0,(err,time[ids][err])
 assert np.isfinite(output).all()
 solution=l.base.copy();solution[ids]=output
 print(l.k,'solver elapsed',round(monotonic()-start,3),flush=True)
 use=(time[ids]>=149.)&(time[ids]<=209.)
 print('solver stat max',np.round(np.max(stat[use],0),5),'mean',np.round(np.mean(stat[use],0),5),flush=True)
 return solution
def report(l,x):
 active=(time>=149.)&(time<=209.)
 v=x[active];ref=l.raw
 H=lambda q:length(np.roll(q,-1,axis=-2)-q)
 V=lambda q:length(np.diff(q,axis=-3))
 for name,fn in [('warp',V),('weft',H)]:
  ratio=fn(v)/fn(ref)
  print(name,np.round(np.percentile(ratio,[0,1,5,50,95,99,100]),3))
 hem=v[:,-1]
 shift=length(hem-l.base[active,-1])
 print('hem change mm',np.rint(np.percentile(shift*1e3,[0,5,50,95,100])).astype(int))
 for name,y in [('old',l.base[active,-1]),('new',hem)]:
  f=np.stack([y[:,:,0].min(1),y[:,:,0].max(1),y[:,:,1].min(1),y[:,:,1].max(1),y[:,:,2].min(1),y[:,:,2].max(1),np.ptp(y[:,:,2],1)],1)
  print(name,'hem bounds mm',np.rint(np.percentile(f*1000.,[0,50,100],axis=0)).astype(int))
  speed=length(np.diff(y,axis=0))*96.
  accel=length(np.diff(y,n=2,axis=0))*96.**2
  print(' speed',np.round(np.percentile(speed,[50,95,99,100]),2),'acc',np.round(np.percentile(accel,[50,95,99,100]),2))
def savegrid(l,x,name):
 np.savez(sw/(name+str(l.k)+'.npz'),x=x.astype('f'),m=l.m,n=l.n)
def grid(k,name):
 data=load(name+str(k));l=synthetic(k,int(data.n),int(data.m));return l,data.x.astype(float)
def main():
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('name')
 p.add_argument('k',nargs='*',type=int)
 p.add_argument('--cols',default=104,type=int)
 p.add_argument('--rows',default=22,type=int)
 for key,v in parameters.items():p.add_argument('--'+key,type=type(v),default=v)
 args=p.parse_args()
 opts={x:getattr(args,x) for x in parameters}
 for k in (args.k or pair):
  l=synthetic(k,args.cols,args.rows)
  x=run(l,opts)
  savegrid(l,x,args.name)
  report(l,x)
if __name__=='__main__':main()
