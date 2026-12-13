"""Temporary strands at the moving edge of the pressure plume.

Surface points follow a bank of small, angularly correlated fragment
tracks. The leading edge runs ahead of the base. The radius varies with
the strain and the time since separation. Geometry and the derivative of
each sample are both computed before the surface goes into Blender.
"""
import numpy as np
from jet import ease,move,HZ,nt,unit
def cut(b,k,f,S=26,A=7):
 shape=(len(k),S,A)
 # Parameters along and around a free filament.
 r=np.linspace(0.,1.,S)[None,:,None]
 a=np.arange(A)[None,None,:]*(2.*np.pi/A)
 def u(x):return x[k,None,None]
 def v(x):return x[k,None,None,:]
 phase=u(b.phase)
 w=u(b.width)
 gross=u(b.life)
 speed=v(b.velocity)
 drift=np.linalg.norm(speed,axis=-1)
 e=v(b.shear)
 axis=unit(speed);side=np.cross(axis,e)
 width=(.47*w+.00067)*(.916+.135*np.cos(phase*3.81))
 # A corrugation around the liquid cylinder. The growing wave is
 # approximately nine mean radii long prior to extension.
 span=.0187+4.22*w
 thin=.25+.75*ease(r,.0,.89)
 delay=(.52-r)*np.clip(gross*.48,.022,.045)
 age=(f-1.)/HZ-u(b.time)-delay
 t=np.maximum(0.,age)
 frac=t/gross
 root=v(b.origin)+nt(.73*delay)*speed
 lane=2.*np.pi
 phi=lane*(r-.5)*np.clip(span/(9.05*width),.83,3.4)+phase
 other=lane*r*1.31-phase
 proc=nt(half:=r-.5)
 p=root+proc*nt(.67*span)*axis+nt(.52*w*np.sin(other))*side+nt(.21*w*np.sin(phi))*e
 acceleration=np.sin(r*5.53+phase)+.41*np.cos(14.32*r-.54*phase)
 v0=speed*nt(1.017+.169*half+.04*np.cos(r*6.61+.61*phase))
 v0+=e*nt(.064*acceleration+.044*drift*np.cos(6.61*r+.61*phase))
 v0+=side*nt(.047*np.sin(other))+axis*nt(.313*r+.12)
 drag=.363+.00091/np.maximum(.002,width)
 centre,u0=move(p,v0,drag,t)
 tangent=unit(np.gradient(centre,axis=1))
 first=unit(np.cross(side,tangent))
 second=np.cross(tangent,first)
 # Drain toward the outward bulbs at the end of each breaking section.
 wave=.79*np.cos(phi)+.29*np.cos(1.92*phi-.32*phase)+.22*np.sin(1.35*phi)
 growth=.233+.871*ease(frac,.17,.761)
 amp=1.+growth*wave
 elong=np.linalg.norm(np.gradient(centre,axis=1),axis=-1)*(S-1)/span
 bulb=.84+.396*ease(r,.863,.98)-.12*ease(r,.25,0.)
 radii=width*amp.clip(.055,1.86)*bulb/np.sqrt(elong.clip(.684,4.3))
 radii*=np.sqrt(ease(r,-.01,.079)*ease(r,1.01,.943))
 squeeze=.016+(.621+.21*np.sin(phase))*ease(frac,.546,.083)
 # Elliptical cross section curls up in a fast strand.
 direction=nt(np.cos(a)*(1.+squeeze))*first+nt(np.sin(a)/(1.+squeeze))*second
 xyz=centre+nt(radii*(1.+.031*np.sin(a*3+phi)))*direction
 # Short pieces separate, the remainder follows the large parent
 # droplets. The highest-frequency details vanish in the shutter.
 coverage=ease(age,-.002,.015)*ease(frac,1.23,.742)*ease(amp,.166,.408)
 coverage*=ease(centre[...,2],-.014,.047)*ease(r,-.006,.04)*ease(r,1.006,.96)
 coverage=np.broadcast_to(coverage,shape)
 grade=.23+.31*u(b.air)+.158*thin+.103*np.sin(a+other)+.084*wave
 grade=np.clip(grade,.044,.914)
 return xyz,grade,coverage
def mesh(b,f):
 t=(f-1.)/HZ-b.time
 k=np.flatnonzero(b.wet&(t>-.027)&(t<1.25*b.life+.028))
 def empty():
  return np.empty((0,3),'f'),np.empty((0,3),'f'),np.empty((0,3),'i'),np.zeros(0,'f'),np.zeros(0,'f')
 if not len(k):return empty()
 p,foam,alpha=cut(b,k,f)
 dt=.039
 v=(cut(b,k,f+dt)[0]-cut(b,k,f-dt)[0])*(HZ/(2.*dt))
 # Cut the air gaps through the mesh. Keep a fixed topology throughout
 # this shutter and a velocity for each remaining vertex.
 n,r,a=foam.shape
 ix=np.arange(n*r*a,dtype='i').reshape(n,r,a)[:,:-1]
 nxt=np.roll(ix,-1,axis=-1)
 tris=np.stack([ix,nxt,ix+a,nxt,nxt+a,ix+a],axis=-1).reshape(-1,3)
 tris=tris[np.min(alpha.ravel()[tris],axis=1)>.028]
 if not len(tris):return empty()
 use=np.zeros(foam.size,bool);use[tris]=True
 remap=np.cumsum(use,dtype='i')-1
 p=p.reshape(-1,3)[use]
 v=v.reshape(-1,3)[use]
 # Guard against a degenerate orientation where a ligament pinches off.
 mag=np.linalg.norm(v,axis=1)
 assert np.all(np.isfinite(p)) and np.all(np.isfinite(v))
 v*=np.minimum(1.,8.4/(mag+1.e-6))[:,None]
 return p.astype('f'),v.astype('f'),remap[tris],np.float32(foam.ravel()[use]),np.float32(alpha.ravel()[use])
if __name__=='__main__':
 import jet
 rng=np.random.default_rng(72398219);b=jet.source(rng)
 for f in (417,420,422,424,429,431,434,436,438,439,444,449,454,465,470):
  p,u,tri,col,alpha=mesh(b,f)
  if len(p):print(f,len(p),len(tri),np.round(np.quantile(np.linalg.norm(u,axis=-1),[.5,.97,.999,1]),3))
