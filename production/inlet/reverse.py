"""Small travelling ripples where the large falling drops touch the pool."""
import numpy as np
from jets import HZ,move,ease
from pathlib import Path
import json,OpenEXR
END=85
def drops(src):
 p,v,r,d,birth,i,wait=src
 # Locate the descending surface crossing of every airborne drop.
 lo=np.clip(v[:,2],0.,10.)/14.
 hi=lo+1.23
 for k in range(16):
  mid=(lo+hi)*.5;z=move(p,v,d,mid)[0][:,2]
  lo=np.where(z>.0,mid,lo);hi=np.where(z>.0,hi,mid)
 pos,u=move(p,v,d,mid)
 f=(birth+mid)*HZ+1.
 keep=(u[:,2]<-.89)&(mid>.154)&(r>.00224)&(f<END-2.)
 # Kinetic energy per drop and a short delay before the crest lifts.
 return np.c_[f[keep],pos[keep,:2],u[keep,:],r[keep],i[keep]]
def pulse(src,folder,dest):
 d=drops(src)
 amount=d[:,6]**3*-d[:,5]
 # Use the main disturbances. Each carries a different balance of energy
 # from one impact cluster. Smaller contacts contribute only to roughness.
 s=np.argsort(-amount)
 d=d[s[:1378]]
 c=json.loads((folder/'event.json').read_text())
 dx=c['dx'];w,h,_=c['shape']
 old=OpenEXR.File(str(folder/'interaction.exr')).channels()['RGB'].pixels
 a=np.array(old[::-1],dtype='f')
 assert a.shape==(h*((c['end']-c['start'])//8+1),w*8,3)
 centre=np.array([c['x0'],c['y0']])
 energy=np.clip(49.*d[:,6]*(-d[:,5])**1.671,.13,3.)
 n=0;heights=[]
 for f in range(c['start']+4,c['end']):
  v,u=divmod(f-c['start']-1,8)
  view=a[v*h:(v+1)*h,u*w:(u+1)*w]
  add=np.zeros((h,w),'f')
  rough=np.zeros_like(add)
  active=np.flatnonzero((d[:,0]<f+.14)&(d[:,0]>f-8.4))
  for idx in active:
   row=d[idx];t=(f-row[0])/24.
   strength=ease(t,-.005,.011)*np.exp(-8.94*t)*energy[idx]
   cv=.281+row[6]*19.1
   radius=.004+t*cv
   width=.0083+.039*t
   centre_x,centre_y=(row[1:3]+(.18*t*row[3:5])*np.exp(-14.*t)-centre)/dx-.5
   extra=int(np.ceil((radius+width*3.)/dx))+1
   x=max(1,int(centre_x)-extra);y=max(1,int(centre_y)-extra)
   X=min(w-1,int(centre_x)+extra+1);Y=min(h-1,int(centre_y)+extra+1)
   if x>=X or y>=Y:continue
   l=np.arange(x,X,dtype='f')[None,:];m=np.arange(y,Y,dtype='f')[:,None]
   q=dx*np.sqrt((l-centre_x)**2+(m-centre_y)**2)
   s=(q-radius)/width
   h0=np.exp(-s**2)-.667*np.exp(-((s+1.481)/1.276)**2)
   val=.00342*strength
   add[y:Y,x:X]+=val*h0
   rough[y:Y,x:X]+=np.exp(-.611*s**2)*strength
   n+=1
  amp=.0116*np.tanh(add/.0116)
  carrier=(1.-ease(abs(view[...,0]),.078,.189))*ease(f,c['end'],c['end']-11.)
  change=amp*carrier
  view[...,0]+=change
  view[...,2]=np.maximum(view[...,2],.63*(1.-np.exp(-rough*.8))*carrier)
  heights.append(float(abs(change).max()))
 a=a[::-1]
 desc={k:np.ascontiguousarray(a[:,:,j],dtype=np.float16) for j,k in enumerate('RGB')}
 f=OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION},desc)
 f.write(str(dest))
 assert np.isfinite(a).all()
 print('Return ripples',len(d),n,'max height',max(heights),flush=True)
