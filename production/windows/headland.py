"""Reconstruct the exposed coastal landforms in the survey's own datum.

Grid elevations, metres above NAVD88. The site of the glasshouse and the
older sea wall are restored separately. The water is a continuous surface.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from pathlib import Path
from skimage.measure import marching_cubes
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from PIL import Image
D=Path(__file__).resolve().parent/'ground'
M=D/'model';M.mkdir(exist_ok=True)
WATER=1.03
RNG=np.random.default_rng(173450)
def sat(x):return np.clip(x,0.,1.)
def ease(x,a,b):
 t=sat((x-a)/(b-a))
 return t*t*(3.-2.*t)
def norm(q):return q/np.maximum(.000001,np.linalg.norm(q,axis=-1,keepdims=True))
def grid(y,x):
 return np.meshgrid(x,y)
def box(x,y,a,b,c,d,soft):
 return ease(x,a-soft,a)*ease(x,b+soft,b)*ease(y,c-soft,c)*ease(y,d+soft,d)
def mix(a,b,u):return a+u*(b-a)
def rough(shape,s,rng=RNG):
 v=rng.standard_normal((round(shape[0]/s)+4,round(shape[1]/s)+4),dtype=np.float32)
 so=nd.zoom(v,(s,s),order=3)
 return so[:shape[0],:shape[1]]
def low():
 a=np.load(D/'ebb.npz')
 x=a['x'].astype('f');y=a['y'].astype('f')
 X,Y=grid(y,x)
 base=a['terrain'];top=a['top'];density=a['density'];ins=a['albedo']
 lowland=ease(X,-15,45)*ease(Y,82,168)+ease(X,12,57)
 # Discard current structures and restore the slope above the icehouse.
 skyline=nd.gaussian_filter(base,2.1)
 near=(1.-ease(X,7.,34.))*(.24+.76*(1.-ease(Y,130.,165.)))
 rise=top-base
 fac=ease(rise,6.7,2.74)*ease(density,.111,.682)*near
 fall=nd.gaussian_filter(top,.539)
 land=mix(skyline,fall,.886*fac)
 # On the seaward edge, reject airborne mixed echoes at the feet of nearly
 # vertical outcrops. Sample sharp breaks from the original rather than
 # interpolating every facet across the broad cliffs.
 tall=ease(Y,89.,105.)*ease(Y,225.,167.)*ease(X,23.,-8.)
 hard=ease(fall,-.1,2.67)*tall
 land=mix(land,top,.372*hard)
 coverage=nd.gaussian_filter(ease(land,.114,.743),2.)
 # Gentle scrub as a base for the higher trunks. The dry hillside is kept
 # below the profiles of the building and projecting chimneys.
 cut=box(X,Y,-6.7,65.4,-47.,61.6,2.3)
 foot=4.34+sat((X-35.)/33.)*.55
 land=mix(land,np.minimum(foot,land),cut)
 outrigger=box(X,Y,-17.9,-5.5,-23.,62.5,3.0)
 f1=np.clip(.135+(X+19.7)*.421,-.7,5.45)
 rev=np.minimum(f1,land+.718)
 land=mix(land,rev,.711*outrigger)
 # Restore the toe of the old sea wall and the neck of the causeway.
 q=np.clip((-X-6.55)/(64.32-6.55),0.,1.)
 line=-22.31+.47*q+2.66*q*q
 dist=np.abs(Y-line)
 # Contemporary cross-section, 25 ft crest, 75 ft footing, 20 ft tall.
 # The last 25 to 40 cm plus half the blocks will be separate riprap.
 # Include the core even where the LiDAR survey sees sea or modern beach.
 broad=ease(q,0.,.13)*ease(q,1.12,.84)
 crown=3.55+1.073*q+1.674*ease(q,.905,1.)
 core=crown-.31-np.maximum(0.,dist-3.53)*.80
 along=ease(Y,-36.,-24.)*ease(Y,95.,81.)
 off=np.maximum(0.,-X-11.69)
 revet=4.63+.272*ease(Y,0.,70.)-.80*off
 upper=box(X,Y,-27.,-8.6,-29.,88.,6.8)
 land=np.maximum(land,upper*(revet+.165*rough(X.shape,3.6))-(1.-upper)*5.)
 jetty=box(X,Y,-68.,-8.,-36.,-5.,2.)
 rockshore=box(X,Y,-89.5,-55.,-47.,6.,2.)
 beach=box(X,Y,-63.,-16.,-65.,-23.,4.3)
 land=np.maximum(land,jetty*(core+rough(X.shape,2.83)*.12)+(1.-jetty)*(-5.))
 # The last returns in surf are the air/water interface. Substitute a sloping bed
 # there. Keep the intertidal sand above the low water mark.
 deepmetres=nd.distance_transform_edt(land<.713,sampling=.2)
 bed=-.42-.254*deepmetres-.047*rough(X.shape,47.)
 land=mix(bed,land,ease(land,-.18,.887))
 land=mix(land,nd.gaussian_filter(land,3.74),.557*beach*(1.-rockshore)*ease(dist,2.1,8.))
 shoulder=box(X,Y,-58.,-16.,89.,130.,7.)
 # Corrections for the modern graded path and fences on the hill.
 inside=ease(X,-6.,33.)*ease(Y,66.,106.)+ease(X,54.,87.)
 inside=np.clip(inside,0.,1.)
 land+=inside*(.416*rough(X.shape,43.)+.122*rough(X.shape,14.))
 cell=np.float32(np.clip(nd.gaussian_filter(ins,1.61),.08,1.33))
 land=np.clip(land,-23.,84.).astype('f')
 np.savez(M/'coast.npz',x=x,y=y,height=land,intensity=cell,bed=bed,no_water=coverage)
 print('Elevation',land.shape,land.min(),land.max(),float(land[524,339]),flush=True)
 return x,y,land,cell
def query(xy,z,order=1):
 ij=np.column_stack(((xy[:,1]+124.)*5.-.5,(xy[:,0]+140.)*5.-.5)).T
 return nd.map_coordinates(z,ij,order=order,mode='nearest')
def trigrid(x,y,z,keep,seed=97483):
 ny,nx=z.shape
 xy=np.stack(grid(y,x),-1)
 xyz=np.concatenate((xy,z[:,:,None]),axis=2).reshape(-1,3).astype('f')
 q=keep[:-1,:-1]|keep[1:,:-1]|keep[1:,1:]|keep[:-1,1:]
 j,i=np.nonzero(q)
 a=(j*nx+i).astype('i')
 b=a+1;c=a+nx;d=c+1
 # Use the shorter of the diagonals, with a small tie break to avoid grain.
 g=np.random.default_rng(seed)
 gap=np.abs(xyz[a,2]-xyz[d,2])
 rev=np.abs(xyz[b,2]-xyz[c,2])
 s=gap<rev+g.normal(0.,.115,len(a))
 one=np.stack((a,b,np.where(s,d,c)),1)
 two=np.stack((np.where(s,a,b),d,c),1)
 tri=np.vstack((one,two))
 good=np.zeros(len(xyz),'?');good[tri.ravel()]=True
 red=np.cumsum(good,dtype='i')-1
 return xyz[good],red[tri],good
def weather(v,flag=False):
 x,y,z=v.T
 # Small displacements on a shared set of slanted planes accentuate measured
 # breaks in the rock. Keep the broad face recognisable from the point cloud.
 rate=1. if flag else .72
 a=(.75*x+.34*y+.58*z)*3.651
 b=(.09*x-.95*y+.29*z)*2.875
 c=(-.18*x+.3*y+1.09*z)*2.38
 g=np.sin(3.36*x+2.81*z-1.23*y)*.077+np.cos(1.38*x+.88*y+1.31*z)*.243
 d=np.sin(.73*b-a*.36+c)*.128
 ix=np.tanh((np.sin(a+.91*d)+.3*g)*4.)
 iy=np.tanh((np.cos(b+.71*g)+.74*d)*5.6)
 iz=np.tanh(np.sin(c-g)*5.11)
 w=(.838+.168*np.sin(.48*x+1.55*y-2.4*z))*rate
 dx=w*(.069*ix+.61*g+.021*np.cos(1.35*a+1.79*b))
 dy=w*(.059*iy-.392*g+.021*np.sin(2.41*b-.266*a))
 dz=w*(.057*iz+.438*g+.342*d+.023*np.sin(2.33*c+1.82*a))
 return np.column_stack((dx,dy,dz))
def area(x,y,height,reflect):
 # Cut a window for the high density rock. Its perimeter falls under the sea
 # except at the rock end of the rubble wall, where the crest overlaps it.
 X,Y=grid(y,x)
 keep=(height>-.841)&(Y>-113.)&(Y<296.)&(X<146.)
 v,f,index=trigrid(x,y,height,keep)
 x,y,z=v.T
 pole=box(x,y,-87.,-59.,-45.,4.4,3.)
 gate=box(x,y,-75.,-53.,-24.1,-14.,1.5)
 v[:,2]-=pole*ease(z,.34,4.38)*(z-.018)*(1.-gate)
 # Preserve the slope and original returning facets on the far headland.
 level=ease(y,68.,97.)*ease(x,16.,-7.)+.45*ease(x,-7.,-18.)*ease(z,1.25,4.16)
 shade=weather(v)
 v+=shade*np.minimum(1.,level[:,None])
 rand=np.random.default_rng(117)
 v[:,:2]+=rand.uniform(-.056,.056,(len(v),2)).astype('f')
 np.savez(M/'point_lobos.npz',v=v,f=f,reflect=reflect.ravel()[index])
 print('Point Lobos',v.shape,f.shape,flush=True)
def rock(x,y,height,reflect):
 # March a near-vertical surface at Flag Rock. This permits undercut walls
 # at the tideline and makes room for the sea to run through the notches.
 left,right=-90.,-56.
 lo,hi=-49.,7.
 pitch=.103
 ax=np.arange(left,right,pitch,dtype='f')
 ay=np.arange(lo,hi,pitch,dtype='f')
 az=np.arange(-1.36,11.,pitch,dtype='f')
 X,Y=grid(ay,ax)
 P=np.column_stack((X.ravel(),Y.ravel()))
 local=query(P,height,3).reshape(X.shape)
 a=np.load(D/'ebb.npz')
 source=query(P,a['top'],1).reshape(X.shape)
 q=ease(X,-57.,-66.)*ease(Y,-45.,-38.)
 local=mix(local,source,.253*q)
 local=nd.gaussian_filter(local,.62)
 notch=.49*ease(X,-66.,-77.)
 hs=local[:,:,None]>az[None,None,:]
 # Distance to the original silhouette. Limit cell counts to this one outcrop.
 ins=nd.distance_transform_edt(hs).astype('f')
 ext=nd.distance_transform_edt(~hs).astype('f')
 field=(ins-ext)*pitch
 field=nd.gaussian_filter(field,(.928,.928,.866))
 field-=notch[:,:,None]*np.exp(-((az[None,None,:]-1.856)/.878)**2)
 del ins,ext,hs
 v,f,n,d=marching_cubes(field,level=0.,spacing=(pitch,pitch,pitch),allow_degenerate=False)
 v=v[:,[1,0,2]]+np.array([left,lo,az[0]],'f')
 m=n[:,[1,0,2]]
 # Measure the orientation supplied by marching cubes for the top of the crown.
 dots=np.einsum('ij,ij->i',np.cross(v[f[::37,1]]-v[f[::37,0]],v[f[::37,2]]-v[f[::37,0]]),m[f[::37,0]])
 if np.median(dots)<0:f=f[:,[0,2,1]]
 # Remove small quantization steps before adding the real rock surface.
 clean=v.copy()
 ii=f.ravel();jj=np.roll(f,1,1).ravel()
 den=np.maximum(np.bincount(ii,minlength=len(v)),1)
 for _ in range(3):
  v=.467*v+.533*np.array([np.bincount(ii,weights=v[jj,k],minlength=len(v))/den for k in range(3)],'f').T
 v+=weather(v,True)*(.89+.11*np.sin(.5*v[:,1:2]))
 v[:,2]-=ease(v[:,0],-61.,-56.)*np.maximum(v[:,2],0.)
 I=query(v[:,:2],reflect)
 np.savez(M/'flag_rock.npz',v=v,f=np.ascontiguousarray(f,dtype='i'),reflect=I)
 print('Flag Rock',v.shape,f.shape,'top',v[np.argmax(v[:,2])],flush=True)
def far():
 data=np.load(D/'marin.npz')
 x=data['x'];y=data['y'];z=data['z']
 keep=z>-3.
 v,f,index=trigrid(x,y,z,keep)
 np.savez(M/'marin.npz',v=v,f=f)
 print('Horizon',v.shape,f.shape,flush=True)
if __name__=='__main__':
 x,y,z,I=low()
 area(x,y,z,I);far();rock(x,y,z,I)
