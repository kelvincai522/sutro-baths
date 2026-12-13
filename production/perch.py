"""A supporting palm on springboard 3 and a guard watching the rings.

Installation only. The resulting motions use ordinary armature keys, with
short keyed node envelopes for finger pressure, cloth and hair. No handlers,
drivers, external assets or dependencies beyond Blender and numpy.
"""

import numpy as np

SEATED = 445
GUARD = 549
FIGURE = {445: 'Paddling their feet  ·  445', 549: 'Life saver  ·  549'}
BOUNDS = {445:(538., 649.), 549:(537., 649.)}
MARK = 'Above the plunge'
BONES = ('Pelvis', 'Lumbar', 'Ribs', 'Chest', 'Neck', 'Head',
         'Collar.L', 'Upper arm.L', 'Forearm.L', 'Hand.L', 'Thigh.L', 'Shin.L', 'Foot.L',
         'Collar.R', 'Upper arm.R', 'Forearm.R', 'Hand.R', 'Thigh.R', 'Shin.R', 'Foot.R',
         'Jaw', 'Lids upper', 'Lids lower', 'Eye.L', 'Eye.R')
TREE = (-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 0, 10, 11, 3, 13, 14, 15, 0, 17, 18, 5, 5, 5, 5, 5)


def _ramp(f, a, b):
    u = np.clip((f-a)/(b-a), 0., 1.)
    return u*u*(3.-2.*u)


def _arc(f, a, b, c, d):
    return _ramp(f, a, b) * _ramp(f, d, c)


def _pulse(f, center, width):
    return np.exp(-((f-center)/width)**2)


def _path(f, rows):
    """Shape-preserving Hermite tangents, measured in scene frames."""
    a = np.array(rows, float)
    t, p = a[:, 0], a[:, 1:]
    dt = np.diff(t)[:, None]
    rate = np.diff(p, axis=0)/dt
    m = np.zeros_like(p)
    v, w = rate[:-1], rate[1:]
    aa = 2*dt[1:]+dt[:-1]
    bb = 2*dt[:-1]+dt[1:]
    np.divide((aa+bb)*v*w, aa*w+bb*v, out=m[1:-1], where=v*w > 0.)
    i = np.searchsorted(t, f, side='right').clip(1, len(t)-1)-1
    u = ((f-t[i])[:, None]/dt[i]).clip(0., 1.)
    return (p[i] + (p[i+1]-p[i])*u*u*(3.-2.*u) +
            dt[i]*u*(1-u)*((1-u)*m[i] - u*m[i+1])).T


def _xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def _dot(a, b):
    return np.sum(a*b, axis=-1)


def _norm(a):
    return np.linalg.norm(a, axis=-1)


def _unit(a):
    return a / np.maximum(_norm(a)[..., None], 1.e-14)


def _mv(a, v):
    return np.einsum('...ij,...j->...i', a, v)


def _transpose(a):
    return np.swapaxes(a, -1, -2)


def _axis(k, angle):
    t = np.deg2rad(angle)
    c, s = np.cos(t), np.sin(t)
    a = np.zeros(np.shape(c)+(3,3))
    u, v = (k+1)%3, (k+2)%3
    a[...,k,k] = 1.
    a[...,u,u] = a[...,v,v] = c
    a[...,v,u], a[...,u,v] = s, -s
    return a


def _x(angle):
    return _axis(0, angle)


def _y(angle):
    return _axis(1, angle)


def _z(angle):
    return _axis(2, angle)


def _basis(down, front):
    z = -_unit(down)
    x = _unit(np.cross(z, front))
    return np.stack((x, np.cross(z,x), z), axis=-1)


def _rotation(q):
    h, x, y, z = np.moveaxis(_unit(q), -1, 0)
    return np.stack((
        _xyz(1.-2.*(y*y+z*z), 2.*(x*y-z*h), 2.*(x*z+y*h)),
        _xyz(2.*(x*y+z*h), 1.-2.*(x*x+z*z), 2.*(y*z-x*h)),
        _xyz(2.*(x*z-y*h), 2.*(y*z+x*h), 1.-2.*(x*x+y*y))), axis=-2)


def _q(r):
    """Use the longest column of the quaternion outer product near half turns."""
    m = np.empty(r.shape[:-2]+(4,4))
    t = np.trace(r, axis1=-2, axis2=-1)
    m[...,0,0] = 1.+t
    m[...,1:,1:] = r+_transpose(r)+(1.-t)[...,None,None]*np.eye(3)
    m[...,0,1:] = m[...,1:,0] = _xyz(r[...,2,1]-r[...,1,2],
                                         r[...,0,2]-r[...,2,0],
                                         r[...,1,0]-r[...,0,1])
    index = np.argmax(m.diagonal(axis1=-2,axis2=-1), axis=-1)
    return _unit(np.take_along_axis(m,index[...,None,None],axis=-2)[...,0,:])


def _mix(q, r, gain):
    b = _q(r)
    b = b*np.where(_dot(q,b)<0., -1., 1.)[...,None]
    u = np.asarray(gain)[...,None]
    return np.where(u <= 0., q, _norm(q)[...,None]*_unit((1.-u)*_unit(q)+u*b))


def _azimuth(ray):
    a, b, c = ray.T
    return np.rad2deg(np.arctan2(a, -b)), np.rad2deg(np.arctan2(c, np.hypot(a,b)))


def _pose(sk, q):
    r = _rotation(q)
    p = np.zeros(q.shape[:-1]+(3,))
    for j in range(1, len(TREE)):
        k = TREE[j]
        p[:,j] = p[:,k]+_mv(r[:,k], sk[j,0]-sk[k,0])
        r[:,j] = r[:,k] @ r[:,j]
    return p,r


def _hinge(a, b, displacement, pole):
    axis = _unit(displacement)
    length = _norm(displacement)
    assert np.min(length) > abs(a-b)+.001 and np.max(length) < a+b-.0001, (
        'Joint outside reach', float(length.min()), float(length.max()), a+b)
    normal = _unit(pole-axis*_dot(axis,pole)[:,None])
    along = (length*length + a*a-b*b)/(2*length)
    u = axis*along[:,None] + normal*np.sqrt(np.maximum(a*a-along**2,0.))[:,None]
    return u,displacement-u


class _Player:
    # Local coordinates point to the actor's left, back and up, respectively.
    def __init__(self, f, sk, location, rotation, local, scale=None):
        self.f, self.sk = f, sk
        self.q = local.copy()
        self.loc = location.copy()
        self.scale = np.ones_like(location) if scale is None else scale
        self.seat = np.zeros_like(location)
        self.root = _rotation(rotation)
        self.oldp, self.oldr = _pose(sk,local)
        self.links = sk[:,1]-sk[:,0]
        self.lengths = _norm(self.links)
        self.audit = {}

    def pose(self):
        return _pose(self.sk,self.q)

    def set(self, j, r, strength=1.):
        self.q[:,j] = _mix(self.q[:,j],r,strength)

    def lean(self, rows, w):
        # Spine motion trails the change in weight.
        for j, delay, twist, fold, side in (
                (1, 0., .23, .41, .42),
                (2, .58, .42, .36, .36),
                (3, 1.26, .35, .23, .22)):
            h, v, b = _path(self.f-delay,rows)
            self.set(j, _z(twist*h) @ _x(fold*v) @ _y(side*b), w)

    def feet(self, rows):
        """Carry the pelvis across the stationary ankles, preserving toe angles."""
        x,y,z,turn,bank = _path(self.f,rows)
        shift = _xyz(x,y,z)*.001
        self.loc += _mv(self.root,self.scale*shift)
        pelvis = _z(turn) @ _y(bank) @ self.oldr[:,0]
        self.set(0,pelvis)
        for j in (10,17):
            hip = shift+_mv(pelvis,self.sk[j,0])
            a = self.oldp[:,j+1]-self.oldp[:,j]
            b = self.oldp[:,j+2]-self.oldp[:,j+1]
            # Use the existing knee plane so planted feet don't twist on the boards.
            pole = _unit(a-_unit(a+b)*_dot(a,_unit(a+b))[:,None])
            u,v = _hinge(*self.lengths[j:j+2], self.oldp[:,j+2]-hip, pole)
            femur = _basis(u,-v) @ _transpose(_basis(a,-b)) @ self.oldr[:,j]
            tibia = _basis(v,u) @ _transpose(_basis(b,a)) @ self.oldr[:,j+1]
            self.set(j,_transpose(pelvis)@femur)
            self.set(j+1,_transpose(femur)@tibia)
            self.set(j+2,_transpose(tibia)@self.oldr[:,j+2])

    def watch(self, marks, posture, window, delay, lead=0.):
        """World-space marks with a common focal point for the two eyes."""
        a,b,c,d = window
        f = self.f
        p,r = self.pose()
        target = _path(f-delay,marks).T
        local = _mv(_transpose(self.root),target-self.loc)/self.scale-self.seat
        h,v = _azimuth(_mv(_transpose(r[:,3]),local-p[:,5]))
        cant,nod,turn = _path(f,posture)
        h = np.clip(h*.85+turn,-59.,56.)
        v = np.clip(v*.81+nod,-33.,31.)
        for j,gain in ((4,.44),(5,.56)):
            self.set(j,_z(h*gain)@_x(-v*gain)@_y(cant*gain),_arc(f,a,b,c,d))
        p,r = self.pose()
        local = _mv(_transpose(self.root),_path(f+lead,marks).T-self.loc)/self.scale-self.seat
        for j in (23,24):
            h,v = _azimuth(_mv(_transpose(r[:,5]),local-p[:,j]))
            self.set(j,_z(np.clip(h,-21.,21.))@_x(-np.clip(v,-14.,14.)),
                     _arc(f,a-1.,b-2.,c,d-1.))
            self.audit['sight '+str(j)] = _xyz(h,v,np.zeros_like(v))

# The swimmer begins to drop a little after 596, enters feet-first at 605,
# and disappears under the water around 613. The guard sees the release,
# then shifts his attention briefly from the swimmer to the landing area.
_RING = [
    (558,21.45,62.40,2.20), (571,21.38,62.40,2.19),
    (580,21.09,62.40,2.21), (590,20.65,62.39,2.21),
    (596,20.39,62.39,2.22), (600,20.20,62.39,2.13),
    (604,19.96,62.39,1.75), (607,19.75,62.39,1.29),
    (610,19.55,62.39,.67), (613,19.42,62.39,.11),
    (617,19.30,62.44,.055), (626,19.05,62.46,.14)]


def _observer(p):
    f = p.f
    # Collect the weight over his right heel. The gymnast's drop draws him
    # forward over the left foot, but neither sole slides.
    p.feet([
        (538,0,0,0,0,0), (558,-29,12,-7,-2.1,1.5),
        (574,-47,6,-11,-3.6,2.9), (587,-30,-9,-10,.6,1.9),
        (596,-6,-16,-8,1.8,-.5), (604,16,-41,-14,2.8,-1.6),
        (612,39,-56,-28,5.7,-3.2), (617,42,-53,-23,5.1,-2.7),
        (626,29,-29,-12,2.1,-1.3), (636,12,-8,-7,.5,.6),
        (648,0,0,0,0,0)])
    w = _arc(f,538.,559.,629.,648.)
    p.lean([
        (542,-16.,6.,-4.), (561,-12.,4.8,-4.3),
        (575,-14.4,3.1,-6.7), (584,4.6,1.8,-1.9),
        (592,10.1,-1.6,.6), (599,8.4,1.2,.9),
        (607,6.8,11.6,3.6), (614,3.9,17.2,5.2),
        (619,2.7,14.,2.9), (630,4.9,8.1,-.8), (644,1.5,3.8,-1.9)], w)

    # Keep the hands behind the small of the back before one slips free.
    # The elbow unhooks first, followed by the wrist and finally the fingers.
    release = _arc(f,588.,607.,629.,647.)
    lead = _arc(f,584.,598.,625.,644.)
    for s,j in ((1,7),(-1,14)):
        side = (s>0)
        collar_lift = (2.9*lead-4.4*release if side else -2.6*lead+1.8*release)
        stretch = 4.1*lead + 8.*release if side else -2.*release
        p.set(j-1,_z(-s*stretch)@_y(-s*collar_lift)@_rotation(p.q[:,j-1]),w)
        if not side:
            continue
        # In the arm's neutral bending frame. Keep the raised fingers
        # slightly tucked and allow the hand to follow the shift of weight.
        swing,open_,bend,twist,spin,flex,deviation = _path(f,[
            (590,-21.,7.,31.,-8.,35.,-2.,10.),
            (597,-23.,15.,20.,-18.,23.,-4.,6.),
            (603,-14.,14.,15.,-11.,13.,8.,3.),
            (610,-4.5,9.,17.,-14.,-8.,13.,-2.),
            (615, .5,8.5,19.,-18.,-11.,6.,-4.),
            (621,-6.,8.,16.,-15.,-4.,.5,-1.5),
            (630,-8.,7.,13.,-12.,3.,2.,-1.),
            (642,-18.,11.,21.,-14.,11.,-1.,1.)])
        upper,fore,hand = _neutral(p.links,j)
        shoulder = _x(-swing)@_y(-s*open_)@_z(s*twist)
        p.set(j,shoulder@upper,release)
        p.set(j+1,upper.T@_x(-bend)@_z(.38*s*spin)@fore,
              _arc(f,589.,607.,629.,645.))
        p.set(j+2,fore.T@_z(.62*s*spin)@_x(-flex)@_y(s*deviation)@hand,
              _arc(f,592.,609.,627.,644.))
    # Rest one palm over the opposite fingers before the clasp opens.
    # Let the trailing hand settle in against the lower back.
    far,near = _path(f,[
        (537,0.,0.), (548,4.38,-3.91), (566,4.46,-3.94),
        (579,4.47,-3.97), (585,4.46,-3.95), (589,4.5,-3.84),
        (594,2.4,-.35), (597,.2,0.), (605,-8.9,0.),
        (614,-12.25,0.), (624,-10.,0.), (633,-6.3,0.),
        (641,4.21,-1.4), (645,3.9,-3.3), (648,0.,0.)])
    p.set(14,_x(far)@_rotation(p.q[:,14]))
    p.set(7,_x(near)@_rotation(p.q[:,7]))
    # Leave a little clearance between the released palm and his thigh.
    # Lead the fingers around the hip, clearing it again on the return.
    wing,back = _path(f,[
        (587,0.,0.), (594,1.7,3.1), (598,3.6,5.8),
        (603,3.5,1.4), (610,9.6,-.1), (615,11.8,-.9),
        (621,8.4,.4), (628,7.1,-.7), (633,7.1,2.7),
        (638,4.,8.), (645,0.,0.)])
    _,r = p.pose()
    p.set(7,_transpose(r[:,6])@_x(back)@_y(-wing)@r[:,7])
    p.watch([
        (540,17.15,68.49,.4), (559,17.55,67.82,.89),
        (568,19.16,64.96,1.78), (574,20.,63.62,2.25),
        (579,20.6,62.97,2.31), (584,20.95,62.41,2.21),
        *_RING[3:], (631,18.96,62.22,.16), (640,17.42,59.94,.26)], [
        (548,-5.,-1.9,-2.), (568,-5.,1.3,-2.4), (577,-3.4,3.9,-1.8),
        (585,4.8,1.,-.8), (593,2.6,-1.6,.2), (598,2.3,1.8,.4),
        (608,-.6,.3,-.2), (616,-3.9,-2.4,-1.1),
        (624,-1.5,.8,-.8), (638,1.8,-1.8,1.6)],
        (542.,559.,631.,648.), 2.25, .35)
    # Upper lids travel with the pupils in downgaze. The original blinks
    # immediately before and after this interval are left intact.
    narrow = _arc(f,566.,576.,622.,630.)
    follow = np.clip(-p.audit['sight 23'][:,1],0.,13.)
    splash = _arc(f,606.,613.,616.,624.)
    p.set(21,_x(.35*follow+.35+1.7*splash),narrow)
    p.set(22,_x(-.19-.63*splash),narrow)


def _neutral(links,j):
    u,v,h = links[j:j+3]
    upper = _basis(u,v).T
    low = _x(np.rad2deg(np.arccos(_dot(_unit(u),_unit(v)))))@upper
    hand = _basis(h,-upper[1]).T
    return upper,low,hand


# Position the metacarpals in the two gaps between battens. The left
# palm is a hand's width closer to the end of the board.
_WRIST = {1:(.224,-.007,-.082), -1:(-.221,.103,-.085)}
_ANGLES = {1:(9.,21.), -1:(4.,18.)}


def _flat(s):
    sweep,tilt = _ANGLES[s]
    return _z(-s*sweep)@_y(s*tilt)@np.diag((s,-s,-1.))


def _press(p,s,axes):
    f = p.f
    j = 7 if s==1 else 14
    old,rot = p.pose()
    left = s==1
    transfer = _arc(f,564.,578.,622.,647.) if left else _arc(f,538.,551.,625.,648.)
    if left:
        # Finish the earlier shake before setting the palm down. The heel of
        # the hand arrives first. The fingers close as the elbow takes load.
        x,y,z = _path(f,[
            (555,231,-371,423), (565,313,-293,312),
            (570,336,-135,118), (575,263,-23,-21),
            (578.5,225,-8,-80), (579.5,224,-7,-82),
            (617,224,-7,-82), (635,258,41,-33)])
        dst = _xyz(x,y,z)*.001 - p.seat
        blend = _arc(f,562.,570.,621.,646.)[:,None]
        target = old[:,j+2]+blend*(dst-old[:,j+2])
        shoulder = _arc(f,562.,574.,618.,645.)
        tip = _arc(f,566.,578.,623.,644.)
        protract,load,pole = _path(f,[
            (564,8.,32.,.76),(570,4.,29.,.97),(574,1.6,19.,.81),
            (579,1.1,23.,.94),(584,-2.5,26.,1.56),(591,-1.,32.,2.4),
            (604,-2.,31.,2.54),(620,-3.,24.,1.76)])
    else:
        target = np.array(_WRIST[s])-p.seat
        # Clear the raised canvas when moving the far hand back one strip.
        target[:,2] += .032*_arc(f,538.,541.,544.,551.)
        shoulder = transfer
        tip = transfer
        protract,load,pole = _path(f,[
            (539,-2.7,17.,.66),(553,-5.,12.,.48),(560,-3.5,15.,.51),
            (569,-6.,13.,.47),(577,-4.5,16.,.61),(585,-1.,26.,.84),
            (593,-1.1,23.,.71),(608,-3.,16.,.53),(621,-4.,19.,.62)])
    # The clavicle depresses against a straightening arm. Solve its elevation
    # for the desired bend at the elbow while holding the wrist in place.
    a,b = p.lengths[j:j+2]
    span = np.sqrt(a*a+b*b+2.*a*b*np.cos(np.deg2rad(load)))
    prop = rot[:,3]@_z(-s*protract)
    length = p.sk[j,0]-p.sk[j-1,0]
    origin = old[:,j-1]
    lo,hi = np.full(len(f), -34.), np.full(len(f), 10.)
    for _ in range(19):
        angle = .5*(lo+hi)
        here = origin+_mv(prop@_y(-s*angle),length)
        far = _norm(here-target)>span
        lo,hi = np.where(far,lo,angle),np.where(far,angle,hi)
    angle = np.minimum(hi,2.) if not left else np.minimum(hi,4.7)
    collar = _z(-s*protract)@_y(-s*angle)
    if left:
        collar = _rotation(_mix(p.q[:,j-1],collar,shoulder))
    chest = rot[:,3]@collar
    origin = origin+_mv(chest,length)
    displacement = target-origin
    distance = _norm(displacement)
    reach = np.minimum(distance,a+b-.0015)
    p.audit['support '+str(s)] = _xyz(angle,distance,reach)
    u,v = _hinge(a,b,_unit(displacement)*reach[:,None],_xyz(s*pole,1.,-.07))
    upper,fore,hand = _neutral(p.links,j)
    ua = _basis(u,v)@upper
    basis = _basis(v,-u)
    palm = _flat(s)@axes.T
    neutral = basis@hand@axes
    target_t = palm@axes
    # Split the axial twist between the forearm and the wrist, avoiding
    # a hard roll at the wrist while the arm extends.
    proj = _transpose(neutral)@target_t
    spin = np.rad2deg(np.arctan2(proj[:,2,1]-proj[:,1,2],proj[:,1,1]+proj[:,2,2]))
    spin = np.clip(spin,-95.,95.)
    p.audit['spin '+str(s)] = spin
    fa = basis@_z(-spin*.47)@fore
    arm = _arc(f,562.,571.,622.,646.) if left else transfer
    p.set(j-1,collar,arm)
    p.set(j,_transpose(chest)@ua,arm)
    p.set(j+1,_transpose(ua)@fa,arm)
    p.set(j+2,_transpose(fa)@palm,tip)
    if not left:
        # Guide the little finger around the arris before planting the hand.
        swing = _arc(f,538.,542.,544.,548.)
        _,r = p.pose()
        p.set(j,_transpose(r[:,j-1])@_y(1.62*swing)@r[:,j],(swing>0.).astype(float))


def _sitter(p,axes):
    f = p.f
    # Oppose the existing knee lift with a roll through the hips. Let the
    # ribs catch up just after the weight has crossed to the near palm.
    x,y,z,roll = _path(f,[
        (539,0.,0.,0.,0.), (552,6.,-.8,-14.,2.2), (562,5.,1.7,-17.,1.5),
        (573,-9.,2.8,-12.,-2.1), (578,-6.,-.6,-14.5,-1.6),
        (582,-2.,-1.7,-18.,-.7), (589,5.,-2.3,-16.8,1.3),
        (596,7.,-2.4,-14.2,1.5), (608,-5.,-.9,-16.8,-1.7),
        (621,4.,1.2,-15.,1.3), (632,2.,.6,-12.8,.9), (647,0.,0.,0.,0.)])
    p.seat = _xyz(x,y,z)*.001
    p.set(0,_y(roll)@p.oldr[:,0])
    press = _arc(f,539.,554.,620.,646.)
    p.lean([
        (538,5.,2.6,2.4), (548,6.5,5.1,-2.1), (557,9.6,3.2,-5.8),
        (564,4.7,.6,-6.1), (570,-4.6,-2.9,-3.7),
        (575,-13.1,-5.9,-1.3), (579.5,-20.7,-2.1,3.2),
        (583,-26.1,1.9,3.6), (588,-30.6,4.6,3.1),
        (595,-33.,6.8,2.1), (606,-32.,7.5,1.1),
        (616,-26.,5.1,1.5), (633,-3.8,4.3,-.6), (645,3.,12.,.3)],press)
    for s in (-1,1):
        _press(p,s,axes[s])
    p.watch([
        (546,13.53,53.84,.13), (560,12.4,54.46,.17),
        (564,12.45,54.7,.26), (568,12.73,56.45,.44),
        (572,13.92,59.68,1.14), (576,17.19,62.04,1.98),
        (581,20.77,62.39,2.2),
        *_RING[3:], (637,15.27,58.12,.21)], [
        (546,3.,-.8,1.1), (564,5.2,-2.4,2.1), (570,4.3,2.5,1.3),
        (575,.6,4.9,1.7), (579,-3.4,1.7,-1.9), (583,-5.6,-3.,-1.6),
        (588,-2.8,-.2,.4), (597,-1.9,1.1,-.5),
        (613,-4.,-1.7,-.3), (636,-2.5,-.5,.3)],
        (552.,563.,618.,645.),2.15,.72)


# Each finger uses three creases in the actor's open hand. The underlying
# armature has a single hand bone. This fine movement is authored in the
# bind pose and therefore follows the hand through the existing performance.
def _hand_axes(sk, vertices, weights, side):
    j = 9 if side==1 else 16
    _,_,hand = _neutral(sk[:,1]-sk[:,0],j-2)
    v = (vertices[weights>.76]-sk[j,0])@hand.T
    axis = _unit(v[v[:,2]<-.188].mean(0))
    n = np.linalg.svd(v-v.mean(0),full_matrices=False)[2][-1]
    if n[0]*side>0.:
        n = -n
    across = _unit(np.cross(n,axis))
    return hand.T@np.column_stack((axis,across,np.cross(axis,across)))


def _fingers(points,s,pressure):
    t,u,h = points.T
    u = u*s
    thumb = _ramp(u,.042,.058)
    little = _ramp(u,-.007,-.046)
    index = _ramp(u,.008,.037)
    center = -.014+.016*little-.003*index
    x,z = t.copy(),h.copy()
    for off,spread,base,load in ((.175,.037,3.,1.2),(.136,.024,15.,2.6),(.094,.009,44.,3.75)):
        hinge = off-spread*little-.003*index
        pivot = center+.017*_ramp(hinge,.097,.188)
        angle = (base+load*pressure-5.1*little-1.6*index)*_ramp(t,hinge-.009,hinge+.009)*(1.-thumb)
        rad = np.deg2rad(angle)
        a,b = x-hinge,z-pivot
        x = hinge+np.cos(rad)*a-np.sin(rad)*b
        z = pivot+np.sin(rad)*a+np.cos(rad)*b
    # The thumbs remain above the plank, tucked separately inside the grip.
    thumb *= _ramp(t,.018,.089)
    x -= thumb*(.020+.002*pressure)
    z -= thumb*((.025 if s==1 else .015)-.001*pressure)
    u = u - thumb*(.002+.003*pressure)
    return _xyz(x,s*u,z)


def _smooth_max(a,b,r=.001):
    return np.maximum(a,b)+np.maximum(0.,r-np.abs(a-b))**2/(4.*r)


def _press_plane(xyz,s,pressure):
    # Dimensions of the third ash springboard, in the rig's local axes.
    # The raised canvas strips stand 10.5 mm above the upper face.
    x,y,z = xyz.T
    r = x*s
    seam = np.abs(y-.06-np.clip(np.rint((y-.06)/.11),-1.,1.)*.11)
    deck = 1.5545-1.6743534+.0105*_ramp(seam,.036,.022)
    # Pressure spreads over the hypothenar pad. Close the last part of the
    # gap to the timber with a soft end to each compression.
    heel = _ramp(r,.221,.254)*_ramp(r,.311,.274)
    z = z - (.0046+.001*pressure)*heel
    up = deck-z
    out = .3015-r
    side = _ramp(up-out,-.008,.008)
    below = 1.5175-1.6743534-z
    edge = .3015+.008*_ramp(below,-.012,.001)
    r = r + side*(_smooth_max(r,edge+.00035,.003)-r)
    height = _smooth_max(z,deck+.0002,.003)
    z = z + (1.-side)*(height-z)
    top = deck+.00023-z
    wall = edge+.00038-r
    inside = (top>0.) & (wall>0.)
    z = z + np.where(inside & (top<=wall),top,0.)
    r = r + np.where(inside & (top>wall),wall,0.)
    # The palm spans the corner between sparsely spaced vertices.
    # Raise the narrow fold just above that arris before the fingers curl.
    fold = _ramp(r,.312,.300)*_ramp(deck-z,.012,.002)
    z += fold*(_smooth_max(z,deck+.00036,.0011)-z)
    return _xyz(s*r,y,z)


def _coords(obj):
    p = np.empty((len(obj.data.vertices),3),'f')
    obj.data.vertices.foreach_get('co',p.ravel())
    return p.astype('d')


def _group(obj,key):
    k = obj.vertex_groups[key].index
    return np.fromiter((next((g.weight for g in v.groups if g.group==k),0.)
                        for v in obj.data.vertices),float,count=len(obj.data.vertices))


def _grip_fields(obj,sk,axes):
    points = _coords(obj)
    loose = np.zeros_like(points)
    change = np.zeros_like(points)
    mask = np.zeros(len(points))
    for s,j in ((1,9),(-1,16)):
        w = _group(obj,BONES[j])
        ix = w>.65
        local = (points[ix]-sk[j,0])@axes[s]
        radial = local[:,0]
        gain = _ramp(w[ix],.65,.97)*_ramp(radial,.012,.038)
        # Same transformation for the skin and the small beads of water.
        def bent(force):
            raw = _fingers(local,s,force)@_flat(s).T+_WRIST[s]
            bound = _press_plane(raw,s,force)
            return ((bound-_WRIST[s])@_flat(s))@axes[s].T + sk[j,0]
        loose[ix] = bent(0.)
        change[ix] = bent(1.)-loose[ix]
        mask[ix] = s*gain
    return loose, change, mask


def _attr(obj, name, values):
    me = obj.data
    vector = values.ndim==2
    a = me.attributes.new(name,'FLOAT_VECTOR' if vector else 'FLOAT','POINT')
    assert a.name==name
    a.data.foreach_set('vector' if vector else 'value',np.ascontiguousarray(values,'f').ravel())


def _node(t,kind,where,name=None):
    n = t.nodes.new(kind)
    n.location = where
    if name:n.label = name
    return n


def _wire(t,n,index,source):
    if hasattr(source,'is_output'):
        t.links.new(source,n.inputs[index])
    else:
        n.inputs[index].default_value=source


def _track(t,label,where,values):
    n = _node(t,'ShaderNodeValue',where,label)
    out = n.outputs[0]
    for f,w in values:
        out.default_value=float(w)
        out.keyframe_insert(data_path='default_value',frame=float(f),group=label)
    fc = t.animation_data.action.fcurves.find(out.path_from_id('default_value'))
    for k in fc.keyframe_points:
        k.interpolation='BEZIER'
        k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    fc.update()
    return out


def _math(t,location,op,*args):
    n = _node(t,'ShaderNodeMath',location)
    n.operation=op
    for j,value in enumerate(args):
        _wire(t,n,j,value)
    return n.outputs[0]


def _vec(t,location,op,a,b):
    n = _node(t,'ShaderNodeVectorMath',location)
    n.operation=op
    _wire(t,n,0,a)
    _wire(t,n,3 if op=='SCALE' else 1,b)
    return n.outputs[0]


def _named(t,location,name,vec=True):
    n = _node(t,'GeometryNodeInputNamedAttribute',location)
    n.data_type = 'FLOAT_VECTOR' if vec else 'FLOAT'
    n.inputs['Name'].default_value = name
    return n.outputs['Attribute']


def _geo(label):
    import bpy
    t = bpy.data.node_groups.new(label,'GeometryNodeTree')
    t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    return t


def _finish_geo(t,offset,x):
    feed = _node(t,'NodeGroupInput',(x-197,521))
    place = _node(t,'GeometryNodeSetPosition',(x+30,518))
    _wire(t,place,'Geometry',feed.outputs[0])
    _wire(t,place,'Offset',offset)
    out = _node(t,'NodeGroupOutput',(x+302,516))
    _wire(t,out,0,place.outputs[0])
    assert all(link.is_valid for link in t.links)
    t.animation_data.action.name=t.name
    return t


HANDS='Taking the weight • springboard 3'
SEAT='Against the canvas • springboard 3'
PADS=('Palm on ash','Bearing on fingers','Support side')


def _grip_tree():
    t = _geo(HANDS)
    at = _named(t,(-1125,570),PADS[0])
    delta = _named(t,(-1125,320),PADS[1])
    mask = _named(t,(-1968,-150),PADS[2],False)
    local = _node(t,'GeometryNodeInputPosition',(-1125,753)).outputs[0]
    right = _track(t,'Right palm',(-1738,-429),[(538,0),(551,1),(624,1),(648,0)])
    left = _track(t,'Left palm',(-1738,-122),[(565,0),(578,1),(622,1),(647,0)])
    force_left = _track(t,'Spreading the load',(-1738,-706),[
        (566,0.),(576,.03),(579,.56),(583,1.),(589,.69),(599,.38),
        (612,.71),(626,.59),(641,0.)])
    force_right = _track(t,'Bracing on the far edge',(-1738,-1010),[
        (538,.21),(551,.84),(556,1.),(562,.77),(572,.92),(577,.79),
        (584,.38),(594,.62),(611,.94),(628,.52),(647,0.)])
    side = _math(t,(-1738,230),'GREATER_THAN',mask,0.)
    width = _math(t,(-1738,42),'ABSOLUTE',mask)
    def choose(a,b,x,y):
        diff = _math(t,(x,y),'SUBTRACT',a,b)
        return _math(t,(x+201,y),'MULTIPLY_ADD',side,diff,b)
    mix = choose(left,right,-1480,-138)
    pressure = choose(force_left,force_right,-1480,-699)
    strength = _math(t,(-970,-195),'MULTIPLY',mix,width)
    lead = _vec(t,(-843,614),'SUBTRACT',at,local)
    grip = _vec(t,(-843,287),'SCALE',delta,pressure)
    diff = _vec(t,(-588,590),'ADD',lead,grip)
    offset = _vec(t,(-325,318),'SCALE',diff,strength)
    return _finish_geo(t,offset,0)


def _seat_tree():
    t = _geo(SEAT)
    # The floor follows the raised canvas strips. Bridge each gap with a
    # small sag instead of tracing the sharp corners through the garment.
    pos = _node(t,'GeometryNodeInputPosition',(-2094,414)).outputs[0]
    axes = _node(t,'ShaderNodeSeparateXYZ',(-1903,420))
    _wire(t,axes,'Vector',pos)
    x,y,z = axes.outputs
    def band(v,x0,y0,a,b):
        n = _node(t,'ShaderNodeMapRange',(x0,y0))
        n.interpolation_type='SMOOTHSTEP'
        n.clamp = True
        _wire(t,n,'Value',v)
        _wire(t,n,'From Min',a)
        _wire(t,n,'From Max',b)
        return n.outputs[0]
    width = _math(t,(-1673,-116),'ABSOLUTE',x)
    seat = band(width,-1456,-130,.190,.160)
    front = band(y,-1456,-482,-.193,-.143)
    gate = _math(t,(-1231,-190),'MULTIPLY',seat,front)
    touch = _track(t,'Seat on board',(-1223,-444),[(538.,0.),(546.,1.),(637.,1.),(648.,0.)])
    gate = _math(t,(-1010,-228),'MULTIPLY',gate,touch)
    run = _math(t,(-1661,629),'ADD',y,.050)
    seam = _math(t,(-1452,669),'PINGPONG',run,.055)
    dip = band(seam,-1238,683,.033,.055)
    plane = _math(t,(-997,684),'MULTIPLY_ADD',dip,-.00095,-.10891)
    gap = _math(t,(-750,543),'SUBTRACT',plane,z)
    gap = _math(t,(-529,455),'MAXIMUM',gap,0.)
    rise = _math(t,(-315,312),'MULTIPLY',gap,gate)
    side = _math(t,(-514,-154),'MULTIPLY',x,2.15)
    spread = _math(t,(-73,38),'MULTIPLY',side,rise)
    offset = _node(t,'ShaderNodeCombineXYZ',(145,214))
    _wire(t,offset,'X',spread)
    _wire(t,offset,'Z',rise)
    return _finish_geo(t,offset.outputs[0],410)


YOKE = 'Wet jersey • fitted shoulders'
WARP = ('Shoulder anchors','Shoulder interpolation','Contact at shoulder')


def _strap_mask(pts):
    x,y,z = pts.T
    side = _ramp(abs(x),.135,.158)
    chest = .68*_ramp(z,.297,.365)+.26*_ramp(z,.345,.410)
    return np.maximum(chest,.94*side*_ramp(z,.264,.319))


def _strap_height(pts):
    x,y,z = pts.T
    under = _ramp(abs(x),.134,.175)*_ramp(z,.417,.363)
    # The wool bridges the ridge of the clavicle. Give it a longer curve
    # than the mesh of the skin directly underneath.
    hollow = _pulse(abs(x),.085,.038)*_pulse(z,.451,.040)*_ramp(y,-.068,-.106)
    return .00264+.00140*_ramp(z,.53,.398)-.00171*under+.0098*hollow


def _yoke_fields(actor):
    # Locate each attachment once on the undeformed skin. Use the same
    # triangle as the shoulder rotates so the suit can't jump to the arm.
    from mathutils.bvhtree import BVHTree
    v = _coords(actor)
    polys = actor.data.polygons
    mat = np.empty(len(polys),'i')
    tris = np.empty((len(polys),3),'i')
    polys.foreach_get('material_index',mat)
    polys.foreach_get('vertices',tris.ravel())
    ind = np.unique(tris[mat>=6])
    weight = _strap_mask(v)
    ind = ind[weight[ind]>.0001]
    skin = tris[mat==0]
    skin = skin[(v[skin,2]>.145).any(1)&(v[skin,2]<.664).any(1)]
    mesh = BVHTree.FromPolygons(v,skin,all_triangles=True)
    closest = [mesh.find_nearest(point) for point in v[ind]]
    tri = skin[[r[2] for r in closest]]
    nearest = np.array([r[0][:] for r in closest])
    a,b,c = v[tri].transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    coeff = _xyz(*[_dot(normal,np.cross(s-nearest,u-nearest))
                   for s,u in ((b,c),(c,a),(a,b))])/_dot(normal,normal)[:,None]
    coeff = np.clip(coeff,0.,1.)
    coeff /= coeff.sum(axis=1,keepdims=True)
    assert np.isfinite(coeff).all()
    thick = _strap_height(v)
    rim = np.intersect1d(ind,tris[mat==8])
    if len(rim):
        edge = BVHTree.FromPolygons(v,tris[mat==6],all_triangles=True)
        # Keep the turned piping proud of the wet jersey.
        distance = np.array([edge.find_nearest(pt)[-1] for pt in v[rim]])
        thick[rim] += .00064+.77*distance
    for label,items in zip(WARP,(tri,coeff,_xyz(weight[ind],thick[ind],0.))):
        field = np.zeros_like(v)
        field[ind] = items
        _attr(actor,label,field)
    actor.data.update()


def _yoke_tree():
    t = _geo(YOKE)
    feed = _node(t,'NodeGroupInput',(-2230,1370)).outputs[0]
    pos = _node(t,'GeometryNodeInputPosition',(-2240,1125)).outputs[0]
    normal = _node(t,'GeometryNodeInputNormal',(-2240,930)).outputs[0]
    def channels(label,y):
        field = _named(t,(-2240,y),label)
        node = _node(t,'ShaderNodeSeparateXYZ',(-2032,y))
        _wire(t,node,0,field)
        return node.outputs
    anchor = channels(WARP[0],590)
    bary = channels(WARP[1],179)
    mask,height,_ = channels(WARP[2],-527)
    def sample(point,index,x,y):
        read = _node(t,'GeometryNodeSampleIndex',(x,y))
        read.domain = 'POINT'
        read.data_type='FLOAT_VECTOR'
        _wire(t,read,'Geometry',feed)
        _wire(t,read,'Value',point)
        _wire(t,read,'Index',index)
        return read.outputs['Value']
    def interpolate(point,y):
        pieces = []
        for i in range(3):
            source = sample(point,anchor[i],-1705,y-i*367)
            pieces.append(_vec(t,(-1480,y-60-i*367),'SCALE',source,bary[i]))
        pair = _vec(t,(-1222,y-161),'ADD',pieces[0],pieces[1])
        return _vec(t,(-960,y-440),'ADD',pair,pieces[2])
    a = interpolate(pos,1780)
    b = interpolate(normal,527)
    n = _node(t,'ShaderNodeVectorMath',(-712,143))
    n.operation='NORMALIZE'
    _wire(t,n,0,b)
    surface = _vec(t,(-464,184),'SCALE',n.outputs[0],height)
    target = _vec(t,(-209,751),'ADD',a,surface)
    delta = _vec(t,(44,731),'SUBTRACT',target,pos)
    touch = _track(t,'Water in the wool',(-482,-314),[
        (535.,0.),(550.,1.),(631.,1.),(648.,0.)])
    strength = _math(t,(-196,-156),'MULTIPLY',touch,mask)
    offset = _vec(t,(285,377),'SCALE',delta,strength)
    return _finish_geo(t,offset,542)


def _keys(c):
    p = np.empty((len(c.keyframe_points),2),'f')
    c.keyframe_points.foreach_get('co',p.ravel())
    return p


def _insert(c,f,values):
    # Preserve every source control outside the gesture. All rig keys are
    # linear. Keep the nearest unmodified control at either end, including
    # the fractional frame keys from the original dressing pass.
    import bpy
    k = c.keyframe_points
    rows = np.column_stack((f,values)).astype('f')
    if len(k):
        old = _keys(c)
        lo = int(np.searchsorted(old[:,0],f[0]-.013))
        hi = int(np.searchsorted(old[:,0],f[-1]+.013))
        if lo < len(old) and abs(old[lo,0]-f[0])<.013:
            rows[0] = old[lo]
        elif lo and lo<len(old) and old[lo-1,1]!=old[lo,1]:
            raise ValueError(('Non-constant boundary',c.data_path,c.array_index,f[0],old[lo-1:lo+1]))
        if hi and abs(old[hi-1,0]-f[-1])<.013:
            rows[-1] = old[hi-1]
        elif hi and hi<len(old) and old[hi-1,1]!=old[hi,1]:
            raise ValueError(('Non-constant boundary',c.data_path,c.array_index,f[-1],old[hi-1:hi+1]))
        rows = np.vstack([old[:lo],rows,old[hi:]])
        k.clear()
    assert np.isfinite(rows).all() and np.all(np.diff(rows[:,0])>.0105)
    linear = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    k.add(len(rows))
    k.foreach_set('co',rows.ravel())
    k.foreach_set('interpolation',np.full(len(rows),linear,'i'))
    c.update()
    assert len(k)==len(rows)


def _bake(actor,k):
    rig = actor.parent
    action = rig.animation_data.action
    assert action.users==1
    f = np.arange(BOUNDS[k][0],BOUNDS[k][1]+.125,.25)
    channels = {}
    for c in action.fcurves:
        channels.setdefault(c.data_path,{})[c.array_index] = c
    bones = [rig.pose.bones[n] for n in BONES]
    sk = np.array([[b.bone.head_local[:],b.bone.tail_local[:]] for b in bones])
    rest = np.array([np.array(b.bone.matrix_local.to_3x3()) for b in bones])
    paths = [b.path_from_id('rotation_quaternion') for b in bones]

    def samples(path,default):
        cols = channels.get(path)
        if not cols:
            return np.tile(default,(len(f),1))
        assert len(cols)==len(default) and not any(c.modifiers for c in cols.values())
        return np.stack([np.interp(f,*_keys(cols[i]).T) for i in range(len(cols))],axis=-1)

    def write(path,old,new,extent=None):
        times = f
        if extent:
            active = (f>=extent[0]) & (f<=extent[1])
            assert np.max(np.abs(new[~active]-old[~active]))<1.e-7
            times,old,new = f[active],old[active],new[active]
        columns = np.max(np.abs(new-old),axis=0)>1.e-7
        if not np.any(columns):
            return 0
        if path not in channels:
            channels[path] = {i:action.fcurves.new(path,index=i) for i in range(old.shape[1])}
            columns[:] = True
        new[[0,-1]] = old[[0,-1]]
        if old.shape[1]==4:
            assert _dot(new[1:],new[:-1]).min()>.96,('Discontinuity',path)
        for i in np.flatnonzero(columns):
            _insert(channels[path][i],times,new[:,i])
        return int(columns.sum())

    raw = np.stack([samples(path,b.rotation_quaternion) for b,path in zip(bones,paths)],axis=1)
    q = raw.copy()
    q[:,:,1:] = np.einsum('bij,tbj->tbi',rest,raw[:,:,1:])
    loc = samples('location',rig.location)
    root = samples('rotation_quaternion',rig.rotation_quaternion)
    p = _Player(f,sk,loc,root,q,samples('scale',rig.scale))
    axes = {}
    if k==SEATED:
        pts = _coords(actor)
        for s,j in ((1,9),(-1,16)):
            axes[s] = _hand_axes(sk,pts,_group(actor,BONES[j]),s)
        _sitter(p,axes)
    else:
        _observer(p)
    n = write('location',loc,p.loc)
    if k==SEATED:
        pelvis = bones[0]
        path = pelvis.path_from_id('location')
        old = samples(path,pelvis.location)
        assert np.max(np.abs(old))<1.e-6
        n += write(path,old,p.seat@rest[0])
    delta = p.q-q
    delta[:,:,1:] = np.einsum('bji,tbj->tbi',rest,delta[:,:,1:])
    for i,path in enumerate(paths):
        extent = (566.,630.) if (k==GUARD and i in (21,22)) else None
        n += write(path,raw[:,i],raw[:,i]+delta[:,i],extent)
    action.update_tag()
    rig.update_tag()
    return p,axes,n


HAIR = 'Damp curls • springboard 3'
LIFT = 'Loose strands above the temple'
_APPEAR = [(535.,0.),(548.,1.),(607.,1.),(632.,0.)]


def _locks(trim):
    # Find the existing three-sided, tapered hair strands in their original
    # mesh order. Split the surface into damp tufts, leaving each root fixed.
    v = _coords(trim)
    polys = trim.data.polygons
    mat = np.empty(len(polys),'i')
    tris = np.empty((len(polys),3),'i')
    polys.foreach_get('material_index',mat)
    polys.foreach_get('vertices',tris.ravel())
    selected = tris[(mat>=3)&(mat<7)]
    ends = np.arange(len(v))
    np.maximum.at(ends,selected.min(axis=1),selected.max(axis=1))
    last = np.flatnonzero(np.maximum.accumulate(ends)==np.arange(len(v)))
    sizes = np.diff(np.r_[-1,last])
    assert (sizes>1).sum()==986 and set(np.unique(sizes))=={1,36,39,48}
    delta = np.zeros_like(v)
    for size in (36,39,48):
        ix = last[sizes==size,None]+np.arange(1-size,1)
        pts = v[ix].reshape(-1,size//3,3,3)
        line = pts.mean(axis=2)
        root = line[:,0,:]
        x,y,z = root.T
        n = _unit((line-(0.,-.054,.72))/(.083**2,.103**2,.117**2))
        # Shorter waves run in the same direction as the combed locks.
        wave = np.sin(390.*x-167.*y+264.*z)+.57*np.sin(143.*x+589.*y-97.*z)
        phase = (np.sin(ix[:,0]*.021832)+np.cos(ix[:,0]*.702001))*.5
        volume = .0039+.0015*wave+.0018*phase
        tuft = _ramp(wave,.43,1.61)
        length = np.linspace(0.,1.,size//3)[None,:]
        rise = np.sin(np.pi*length*.842)**1.44
        fly = .0031*tuft[:,None]*_ramp(length,.54,1.)
        pos = n*(rise*volume[:,None]+fly)[...,None]
        thick = (.34+.27*tuft+.185*phase)[:,None]*_ramp(length,0.,.23)
        shift = pos[:,:,None,:]+thick[:,:,None,None]*(pts-line[:,:,None,:])
        delta[ix] = shift.reshape(len(ix),size,3)
    _attr(trim,LIFT,delta)
    t = _geo(HAIR)
    shape = _named(t,(-831,401),LIFT)
    w = _track(t,'Wet curls',(-831,107),_APPEAR)
    d = _vec(t,(-546,408),'SCALE',shape,w)
    _finish_geo(t,d,-200)
    _before_rig(trim,t)


def _single_slot(obj,i,title):
    slot = obj.material_slots[i]
    mat = slot.material.copy()
    mat.name = title
    slot.link = 'OBJECT'
    slot.material = mat
    assert mat.node_tree.animation_data is None
    return mat.node_tree


def _glint(actor,trim):
    # Restrict the change to this performer's hair. Preserve transmission
    # through the cutout texture, including its original alpha and UV map.
    t = _single_slot(actor,5,'Between the locks • springboard 3')
    p = next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    assert p.inputs['Base Color'].is_linked and not p.inputs['Normal'].is_linked
    for n in t.nodes:
        if n.type in ('BSDF_PRINCIPLED','MIX_SHADER','OUTPUT_MATERIAL','BSDF_TRANSPARENT'):
            n.location.x += 1174
    w = _track(t,'Damp hair',(-966,-796),_APPEAR)
    co = _node(t,'ShaderNodeTexCoord',(-1449,-1230))
    strokes = _vec(t,(-1206,-1170),'MULTIPLY',co.outputs['Generated'],(114.,19.,251.))
    tex = _node(t,'ShaderNodeTexNoise',(-941,-1178),'Partings')
    _wire(t,tex,'Vector',strokes)
    tex.inputs['Scale'].default_value=1.6
    tex.inputs['Detail'].default_value=2.6
    tex.inputs['Roughness'].default_value=.635
    tex.inputs['Distortion'].default_value=.75
    n = tex.outputs['Fac']
    rough = _math(t,(-673,-633),'MULTIPLY_ADD',n,.56,-.155)
    prior = p.inputs['Roughness'].default_value
    _wire(t,p,'Roughness',_math(t,(-408,-513),'MULTIPLY_ADD',w,rough,prior))
    spec = p.inputs['Specular IOR Level'].default_value
    _wire(t,p,'Specular IOR Level',_math(t,(-146,-690),'MULTIPLY_ADD',w,-.44*spec,spec))
    # Light and dark ribbons stay put as the head turns.
    texgain = _math(t,(-460,-1113),'MULTIPLY_ADD',n,.66,.575)
    tint = _node(t,'ShaderNodeMixRGB',(358,273),'Light between locks')
    tint.blend_type = 'MULTIPLY'
    _wire(t,tint,0,w)
    _wire(t,tint,1,p.inputs['Base Color'].links[0].from_socket)
    _wire(t,tint,2,texgain)
    _wire(t,p,'Base Color',tint.outputs[0])
    detail = _node(t,'ShaderNodeBump',(147,-934),'Combed hair')
    _wire(t,detail,'Height',n)
    _wire(t,detail,'Strength',_math(t,(-191,-880),'MULTIPLY',w,.68))
    detail.inputs['Distance'].default_value=.0011
    _wire(t,p,'Normal',detail.outputs[0])
    t.animation_data.action.name='Reflected light • ash board'
    assert all(link.is_valid for link in t.links)
    for j in range(4):
        t = _single_slot(trim,j+3,'Loose locks • ash board '+str(j+1))
        p = next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        for key,target in [('Roughness',.515-.029*j),('Coat Weight',.036+.006*j),
                           ('Specular IOR Level',.297+.021*j),('Coat Roughness',.36)]:
            sock = p.inputs[key]
            assert not sock.is_linked
            old = sock.default_value
            for frame,weight in _APPEAR:
                sock.default_value = old + weight*(target-old)
                sock.keyframe_insert(data_path='default_value',frame=frame,group='Damp curls')
        t.animation_data.action.name='Damp curls • ash board '+str(j+1)
        for c in t.animation_data.action.fcurves:
            for key in c.keyframe_points:
                key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
            c.update()


def _before_rig(obj,t):
    index = next(i for i,m in enumerate(obj.modifiers) if m.type=='ARMATURE')
    m = obj.modifiers.new(t.name,'NODES')
    m.node_group = t
    obj.modifiers.move(len(obj.modifiers)-1,index)
    obj.update_tag()


def apply(sc):
    """Bake just the two private actions and attach their contact details once."""
    actor = sc.objects[FIGURE[SEATED]]
    trim = sc.objects['Sea bathing • 445']
    people = {k:sc.objects[name] for k,name in FIGURE.items()}
    assert actor.parent==trim.parent
    tagged = {k:o.parent.animation_data.action.get(MARK,0) for k,o in people.items()}
    if any(tagged.values()):
        assert all(tagged.values()) and all(HANDS in o.modifiers for o in (actor,trim))
        assert HAIR in trim.modifiers and all(SEAT in o.modifiers for o in (actor,trim))
        assert all(YOKE in o.modifiers for o in people.values())
        return tagged
    nkeys = {}
    yoke = _yoke_tree()
    for k,o in people.items():
        p,axes,nkeys[k] = _bake(o,k)
        if k==SEATED:
            hands = _grip_tree()
            for ob in (actor,trim):
                if ob.data.users>1:
                    ob.data = ob.data.copy()
                for label,values in zip(PADS,_grip_fields(ob,p.sk,axes)):
                    _attr(ob,label,values)
                ob.data.update()
                _before_rig(ob,hands)
            _locks(trim)
            _glint(actor,trim)
            seat = _seat_tree()
            for ob in (actor,trim):
                ob.modifiers.new(SEAT,'NODES').node_group=seat
                ob.update_tag()
        if o.data.users>1:
            o.data = o.data.copy()
        _yoke_fields(o)
        o.modifiers.new(YOKE,'NODES').node_group=yoke
        o.update_tag()
    for k,o in people.items():
        o.parent.animation_data.action[MARK]=int(nkeys[k])
    return nkeys
