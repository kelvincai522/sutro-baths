import numpy as np
import perch as P,footboard as B
from pathlib import Path
from perch import (_x as X, _y as Y, _z as Z, _unit as unit, _norm as length,
                   _mv as move, _transpose as T, _dot as dot, _xyz as xyz,
                   _basis as basis, _path as path, _arc as arc, _pulse as pulse,
                   _ramp as ramp, _rotation as matrix)
d=Path(__file__).resolve().parent
origin=np.array((21.939,46.722,1.23))
def read(name):
    return dict(np.load(d/(name+'.npz')))
def baseline(first=290,last=431,step=.25):
    m=read('motion')
    q=(m['fr']>=first)&(m['fr']<=last)&((m['fr']-first)%step<.001)
    p=P._Player(m['fr'][q],m['sk'],m['loc'][q],P._q(m['root'][q]),m['orig'][q],m['scale'][q])
    p._loc=p.loc.copy()
    p.orig=p.q.copy()
    p.k=539
    return p
def world(p):
    pts,rot=p.pose()
    return p.loc[:,None]+move(p.root[:,None],pts*p.scale[:,None])-origin, p.root[:,None]@rot
if __name__=='__main__':
    from scipy.spatial.transform import Rotation
    p=baseline()
    v=read('body')
    pts,r=world(p)
    def angle(k):
        return Rotation.from_matrix(r[:,k]).as_euler('ZXY',degrees=True)
    aa,ab=angle(12),angle(19)
    def fmt(a):
        return ' '.join('%4d'%int(round(x)) for x in a)
    print('F          Pelvis        L.ankle  tilt      R.ankle  tilt     L.Wrist       R.Wrist            L.shoulder    R.shoulder')
    for i in range(len(pts)):
        if p.f[i]%2:continue
        print(f'{p.f[i]:.0f}',fmt(pts[i,0]*1000),fmt(pts[i,12]*1000),fmt(aa[i,1:2]),fmt(pts[i,19]*1000),fmt(ab[i,1:2]),'|',*(fmt(pts[i,j]*1000) for j in [9,16,7,14]))
    print('Hands')
    for j,s in ((9,1),(16,-1)):
        axis=P._hand_axes(p.sk,v['v'],v['w'][:,j],s)
        hand=(v['v'][v['w'][:,j]>.8]-p.sk[j,0])@axis
        print(j,'axis',axis.round(4),'min',hand.min(0),'max',hand.max(0),'scale',p.lengths[j]/.103)
    for j,s in ((12,1),(19,-1)):
        foot=(v['v'][v['w'][:,j]>.82]-p.sk[j,0])
        print(j,'min',foot.min(0),'max',foot.max(0),'heel',foot[foot[:,1].argmax()],'low',foot[foot[:,2].argmin()],'toe',foot[foot[:,1].argmin()])
