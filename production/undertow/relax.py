import numpy as np
from slowpull import basis, xyz
from undertow import _ease, _palm, _window, _sweep


def _cup(q,s,curl):
    from shorecrowd import _fingers
    t,u,h = q.T
    u = u*s
    # Flex the four fingers through their individual phalanges. Let
    # the thumb follow the water, closer to the plane of the palm.
    fingers = _ease(t,.064,.094)*_ease(u,.058,.042)
    bent = q+(_fingers(q,s,curl)-q)*fingers[:,None]
    thumb = _ease(t,.016,.059)*_ease(u,.016+.026*_ease(t,.056,.090),.063)
    a = np.deg2rad(-(35.-8.*s+4.*curl)*thumb)
    x,y = t-.064,u-.040
    dt = (np.cos(a)-1.)*x-np.sin(a)*y
    du = np.sin(a)*x+(np.cos(a)-1.)*y
    dh = -(.008+.003*s-.003*curl)*thumb
    return bent+xyz(dt,s*du,dh)


def _hands(k,f,sk,v,w,s):
    j = 9 if s == 1 else 16
    u,b,h = sk[j-2:j+1,1]-sk[j-2:j+1,0]
    axis = basis(h,-basis(u,b)[:,1]) @ _palm(s)
    size = np.linalg.norm(h)/.103
    sel = w>.67
    q = (v[sel]-sk[j,0]) @ axis/size
    gain = _ease(w[sel],.67,.98)*_ease(q[:,0],.017,.041)
    # Spread the fingers slightly at the start of the catch. Relax
    # and bring the fingertips in as the palm rounds the turn.
    a,b,depth,_,edge,pitch,_ = _sweep(k,f-1.15,s)
    cup = .18+.61*np.exp(-(edge/19.)**2)+.11*_ease(depth,-12.,-29.)
    gate = _window(f,441.,494.)
    side = ' L' if s>0 else ' R'
    for label,u,level in (('Catch',gate*(1.-cup),-.17),('Relax',gate*cup,.30)):
        delta = (_cup(q,s,level)-q) @ axis.T*(size*gain[:,None])
        yield label+side,sel,delta,u
