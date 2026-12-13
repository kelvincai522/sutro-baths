"""Form the outcrop at the north end, the reef in the distance and the shore break.

Approximate contours seen through the glasshouse, in meters. The large shapes
follow photo T06 and N56. T16 and T18 give profile and gate detail. The surface
field mixes oriented planar fractures with finer salt weathering.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import math,time
from pathlib import Path
import numpy as np
import scipy.ndimage as ndi
from skimage.measure import marching_cubes
from scipy.spatial.transform import Rotation
HERE=Path(__file__).resolve().parent
rng=np.random.default_rng(190027)
r=rng.uniform
def crag(origin,limit,size,bodies,name,density=.45,pseudo=False):
    axes=[np.arange(a,b+size*.5,size,dtype='float32') for a,b in zip(origin,limit)]
    shape=tuple(map(len,axes))
    scalar=np.full(shape,-11.5,dtype='float32')
    phase=r(-.07,.07)
    def block(p,radii,rot,order=2.2,cut=False):
        radius=np.array(radii,dtype='f')
        m=Rotation.from_euler('zyx',rot).as_matrix().astype('f')
        bbox=np.absolute(m)@radius+1.9
        window=tuple(slice(*ax.searchsorted([l-u,l+u])) for ax,l,u in zip(axes,p,bbox))
        coord=[(ax[ss]-l).astype('f') for ax,ss,l in zip(axes,window,p)]
        x,y,z=np.ix_(*coord)
        f=scalar[window];d=np.zeros(f.shape,dtype='f')
        for i,row in enumerate(m.T):
            c=x*row[0]+y*row[1]+z*row[2]
            a=abs(c)/radius[i]
            d+=a*a if order==2 else a**order
        if order==2:d=np.sqrt(d)
        else:d=d**(1./order)
        measure=(1.-d)*radius.min()
        if cut:np.minimum(f,-measure,out=f)
        else:np.maximum(f,measure,out=f)
    for x,y,z,a,b,c in bodies:
        ro=[.48+phase+r(-.2,.24),r(-.34,.38),r(-.3,.31)]
        block((x,y,z),(a,b,c),ro,r(2.6,3.95))
        for k in range(12 if c>4 else 7 if a>2 else 3):
            theta=r(0,math.tau);rho=r(.41,1.18)
            u=rho*math.cos(theta);v=rho*math.sin(theta)
            center=[x+a*u,y+b*v,z+c*r(-.58,.33)]
            scale=r(.25,.56)
            dim=[a*scale*r(.73,1.31),b*scale*r(.47,1.12),c*r(.6,1.2)*(1.-.35*rho*rho)]
            angles=[.51+phase+r(-.2,.11),r(-.68,.18),r(-.64,.43)]
            block(center,dim,angles,r(2.96,5.34))
    if name=='lobos':
        # Undercut at the seaward lip, an opening through the left shoulder and
        # the dark channel that carried runoff down to the settling basin.
        block((-39.5,123.0,-.98),(6.3,13.9,2.59),(-.45,.07,.02),2,True)
        block((-33.0,124.7,.29),(2.15,18.4,3.44),(-.36,.19,.01),2.43,True)
        block((-26.7,105.66,1.95),(23.,3.2,2.95),(-.38,.01,-.15),3.2,True)
    x,y,z=np.ix_(*axes)
    along=x*.56+y*.72+z*.39
    bed=z*.49+x*.68-y*.52
    n=along*.32+z*.2
    # Off-axis planes and narrow fissures keep profiles angular.
    w=np.sin(bed*1.6+.49*np.sin(n))*.36+np.sin(.91*along+1.89*np.sin(n))*.42
    w-=np.clip(1.-abs(np.sin(3.6*bed+.57*np.sin(n)))*4.,0.,1.)**2*.49
    w+=np.sin(5.3*along+np.sin(bed*4.))*.076+np.sin(9.5*bed)*.06
    scalar+=w.astype('f')*density
    del w,n,bed,along
    # Uneven faces, from broad tectonic folds down to sub-pixel roughness.
    for scale,strength in [(3.5,.75),(1.4,.46),(.68,.34),(.31,.24),(.14,.119),(.07,.055)]:
        if scale<size*.82:continue
        dims=np.maximum(np.rint(np.array(shape)*size/scale),3).astype(int)
        noise=rng.standard_normal(tuple(dims),dtype='f')
        field=ndi.zoom(noise,np.array(shape)/dims,order=1,mode='reflect',prefilter=False)
        scalar+=density*strength*field
    # Do not extend the near rockwork through the iron western facade.
    if name=='revetment':np.minimum(scalar,-x-1.,out=scalar)
    for cut in [0,-1]:
        scalar[cut,:,:]=-1;scalar[:,cut,:]=-1;scalar[:,:,cut]=-1
    verts,faces,normals,values=marching_cubes(scalar,0.,spacing=(size,)*3,allow_degenerate=False)
    vals=np.cross(verts[faces[:,1]]-verts[faces[:,0]],verts[faces[:,2]]-verts[faces[:,0]])
    if np.median(np.sum(vals*normals[faces[:,0]],axis=1))<0:faces=faces[:,::-1]
    verts=verts.astype('f')+np.float32(origin)
    assert np.isfinite(verts).all()
    # Crop faces far below the water, retaining the entire surfaced band.
    mask=verts[faces,2].max(axis=1)>-4.5
    faces=faces[mask]
    used,indices=np.unique(faces,return_inverse=True)
    verts=verts[used];faces=indices.reshape(-1,3).astype('i')
    np.savez(HERE/(name+'.npz'),v=verts,f=faces)
    print(name,len(verts),len(faces),verts.min(0).round(2),verts.max(0).round(2),flush=True)
t0=time.monotonic()
head=[
 (-6,136,1.25,16.,23.,17.1),(-20,128,1.2,11.9,14.3,12.2),
 (-26.2,125.5,.3,7.6,10.3,11.27),(-31.2,124.4,1.6,6.25,7.,7.45),
 (-35.88,122.7,.22,4.33,5.1,5.61),(-36.1,118.2,-2.14,4.67,4.7,3.12),
 (-27.34,111.36,-1.47,3.9,4.86,4.82),(-26.,106,-2.4,2.37,3.4,2.9)]
for a in range(38):
    v=r(102.,123.)
    sc=r(.45,2.11)
    head.append((r(-40,-25)+.39*(121.-v),v,-2.35,sc*r(.52,1.52),sc*r(.75,1.3),sc*r(.54,1.26)))
crag((-50,96,-8),(5,156,28),.194,head,'lobos',.661)
# Farther rocks remain low on the horizon.
rocks=[(-85,122,-2.,12.4,8.4,4.29),(-93,119,-2.1,7.4,8.1,3.56),
       (-73.,124.,-2.4,5.1,4.55,2.86),(-60.6,124.44,-2.2,3.6,2.4,2.27),
       (-103.1,120,-2.36,3.2,3.1,2.29),(-66.5,121.6,-2.26,2.8,3.2,2.71)]
crag((-112,100,-7),(-53,142,7),.189,rocks,'reef',.592)
# Rough, pale edges of the rock embankment beyond the glass.
rubble=[]
for y in np.arange(24.,115.2,.556):
    d=r(.407,1.364);x=r(-12.,-7.)-.03*(y-56.)
    rubble.append((x,y,r(-2.137,-1.42),d*r(.96,1.56),d*r(.68,1.77),d*r(.72,1.538)))
for y in np.arange(29.,105.,1.47):rubble.append((-5.,y,-2.21,r(3.,4.91),r(1.6,3.),r(1.34,2.46)))
crag((-19,21,-5),(-.1,118,2.3),.128,rubble,'revetment',.154)
print('Elapsed',round(time.monotonic()-t0,2))
