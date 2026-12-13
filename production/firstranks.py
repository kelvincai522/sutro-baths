"""The first plunge, as seen from the sun deck.

Additional motion for the standing and seated bathers. The support
poses and body proportions come from the packed animation. In the actor's
own frame the axes run left, back and up. Curves use 24 fps and angles in
degrees. Call apply(scene) once, before the final cloth material pass.
"""
import numpy as np
from slowpull import X, Y, Z, basis, blend, inverse, line, matrix, move, unit, xyz, quaternion
from swanfall import pose
from toboggan import _BONES, _ease, _rows, _through
from firstresponse import _Bather, _elbow, _put


FIRST, LAST = 1., 157.
# Return to the old take at an original key, common to the three- and
# four-frame samples. No change to the shutters on either side of F162.
NAMES = {
    482: 'Sun • rail', 483: 'Sun • speak',
    486: 'Sun • hip', 487: 'Sun • bow',
    489: 'Life saver', 490: 'Sun • wave',
    491: 'Sun • rail', 492: 'Sun • listen',
    493: 'Sun • hip', 494: 'Sun • explain', 495: 'Sun • rail',
    **{k: 'Perched on the edge' for k in range(506, 511)},
    511: 'Sun • explain', 512: 'Sun • back', 513: 'Sun • at_rest',
}
NAMES = {k: name+'  ·  '+str(k) for k, name in NAMES.items()}


def arc(f, *parts):
    return sum(line(f, *w) for w in parts)


def pulse(f, t, width):
    return np.exp(-np.square((f-t)/width))


def drift(f, w, *points):
    return _through(f, points)[0]*w


def palm_axes(sk, vertices, weights, s):
    """The four fingertips determine the long axis, the palm the flexion plane."""
    j = 7 if s > 0 else 14
    u, v, h = (sk[:, 1]-sk[:, 0])[j:j+3]
    neutral = inverse(basis(u, v))
    H = inverse(basis(h, -neutral[1]))
    hand = (vertices[weights[:, j+2] > .77]-sk[j+2, 0]) @ H.T
    tip = unit(hand[hand[:, 2] < np.percentile(hand[:, 2], 5.)].mean(0))
    n = np.linalg.svd(hand-hand.mean(0), full_matrices=False)[2][2]
    if s*n[0] > 0:
        n *= -1.
    across = unit(np.cross(n, tip))
    return H.T @ np.column_stack((tip, across, np.cross(tip, across)))


def finger_shape(sk, xyz0, weights, s, axes):
    """A partial fist with three knuckle creases and a separately tucked thumb."""
    j = 9 if s == 1 else 16
    used = weights[:, j] > .04
    verts = xyz0[used] - sk[j, 0]
    local = verts @ axes
    scale = np.linalg.norm(sk[j, 1]-sk[j, 0])/.094
    t, across, h = (local/scale).T
    w = across*s
    thumb = _ease(w, .033, .058)*_ease(t, .024, .054)
    # The little and ring fingers curve farther in than the index finger.
    lag = _ease(w, .017, -.037)
    flex = (.91+.35*lag)*(1.-thumb)
    x = t.copy()
    z = h.copy()
    for joint, angle, width in ((.153, 13.7, .005), (.128, 34., .009), (.091, 27.5, .009)):
        center = joint-.015*lag
        a = np.deg2rad(angle*flex*_ease(t-center, -width, width))
        axis = .003-.009*_ease(w, -.023, .034)
        u, v = x-center, z-axis
        x, z = center+u*np.cos(a)-v*np.sin(a), axis+u*np.sin(a)+v*np.cos(a)
    breadth = w*(1.-.14*_ease(t, .082, .158)*(1.-thumb))
    angle = .55*thumb
    u, v = x-.051, breadth-.031
    x = .051+u*np.cos(angle)+v*np.sin(angle)
    breadth = .031+v*np.cos(angle)-u*np.sin(angle)
    adjusted = scale*xyz(x, breadth*s, z+.009*thumb)
    delta = np.zeros_like(xyz0)
    delta[used] = ((adjusted-local) @ axes.T)*_ease(weights[used, j], .09, .70)[:, None]
    return delta



# Contiguous waistband, pleats, piping and lower hem on the actual standing
# costumes. The bloomers underneath use their original weights throughout.
SKIRTS = {
    482:(19795,22451),483:(21326,23982),
    486:(19811,22395),487:(19811,22395),
    491:(22555,25139),492:(19811,22395),
    495:(22555,25211),512:(22539,25051),
}


def dress_fields(a, src):
    """Follow the moving waist with the damp, weighted folds of the skirt."""
    if a.k not in SKIRTS:
        return []
    first, last = SKIRTS[a.k]
    pts = src[first:last]
    edge = np.min(pts[:,2])
    assert -.39 < edge < -.25 and np.max(pts[:,2])<.17
    x,y,z = pts.T
    y = y+.021
    h = np.clip((.065-z)/(.064-edge),0.,1.)
    hem = h*h*(1.7-.7*h)
    th = np.arctan2(x,-y)
    # Smaller response over each thigh. The two lighter side folds follow
    # the change of direction with a slightly different vertical excursion.
    ex = np.sin(th)
    ey = -np.cos(th)
    side = .63+.37*ex**2
    phase = .93*a.k
    loose = .86+.12*np.sin(3.*th+phase)+.065*np.sin(7.*th-.73*phase)
    fall = hem*loose*side
    # Smooth acceleration from the baked hip track. A damped oscillator
    # carries velocity across the reversal of each weight transfer.
    f = a.f
    angle = matrix(a.q[:,0])
    yaw = np.arctan2(angle[:,1,0], angle[:,0,0])
    source = np.column_stack((a.shift[:,:2],.184*yaw))
    input_time = np.arange(1.,157.01,.25)
    p = np.column_stack([np.interp(input_time,f,v) for v in source.T])
    vel = np.gradient(p,1./96.,axis=0)
    kernel = np.exp(-.5*(np.arange(-12,13)/4.)**2)
    vel = np.stack([np.convolve(v,kernel/kernel.sum(),mode='same') for v in vel.T],axis=1)
    acc = np.gradient(vel,1./96.,axis=0)
    damp = .562+.031*np.sin(phase)
    omega = 7.84+.52*np.cos(phase)
    u = np.zeros(3)
    rate = np.zeros(3)
    history = []
    for b in acc:
        history.append(u.copy())
        rate -= (u*omega**2+2.*damp*omega*rate+.964*b)/96.
        u += rate/96.
    lag = np.stack([np.interp(f,input_time,v) for v in np.array(history).T])
    lag = np.tanh(lag/np.array([[.0175],[.010],[.010]]))*a.limit
    folds = .0027*np.sin(5*th+.68*phase)
    out = []
    for n,(tag,d) in enumerate((
            ('Hem • sway',xyz(.0175*(1.-.33*ex**2),-.0038*ex*ey,.0041*ex+folds)),
            ('Hem • gather',xyz(-.0022*ex*ey,.010*(1.-.38*ey**2),.0033*ey-folds*.83)),
            ('Hem • turn',xyz(-.041*y,.041*x,folds*1.41)))):
        field = np.zeros_like(src)
        field[first:last] = d*fall[:,None]
        out.append((tag,field,lag[n]))
    return out


SEATED = {
    506:(19795,22451),507:(22555,25067),
    509:(22555,25211),510:(19811,22395),
}


def fitted_seat(obj, k, src):
    """Recover the bind mesh after the two existing costume modifiers."""
    result = src.copy()
    for group,label in (('Jersey • gathering ','Tension '),('Body and cloth • ','Pattern ')):
        mod = obj.modifiers.get(group+str(k))
        if mod is None:
            continue
        curve = mod.node_group.animation_data.action.fcurves[0]
        delta = np.empty_like(src,dtype='f')
        obj.data.attributes[label+str(k)].data.foreach_get('vector',delta.ravel())
        result += delta*curve.evaluate(FIRST)
    return result


def on_the_seat(a, src, weights):
    """Fit the seated hems to the bench and soften the lap under each palm."""
    if a.k not in SEATED:
        return []
    first,last = SEATED[a.k]
    ix = np.flatnonzero(np.sum(weights[:,[0,10,11,17,18]],axis=1)>.04)
    cloth = (ix >= first)&(ix < last)
    # Inverse skinning at the resting thighs. The hem and piping use the
    # same field so the stripes do not slip against the rest of the skirt.
    arm = a.axes[0]
    p = a.old[0]-move(arm,a.sk[:,0])
    q = quaternion(arm)
    q[q[:,0] < 0.] *= -1.
    dual = np.column_stack((-np.sum(p*q[:,1:],axis=-1),
                            p*q[:,:1]+np.cross(p,q[:,1:])))
    pair = weights[ix] @ np.column_stack((q,dual))
    pair /= np.linalg.norm(pair[:,:4],axis=1,keepdims=True)
    r = matrix(pair[:,:4])
    real = pair[:,1:4]
    vec = pair[:,5:]
    pts = move(r,src[ix])+pair[:,0:1]*vec-pair[:,4:5]*real+np.cross(real,vec)
    x,y,z = pts.T
    world = move(a.root[0],pts*a.scale[0])+a.loc[0]
    # Smooth compression against the rear plank, with a short overhang.
    front = _ease(world[:,1],29.803,29.736)
    h = 1.7065-a.loc[0,2]-.024*front+np.where(cloth,0.,.007)
    diff = z-h
    raise_up = .5*(np.sqrt(diff*diff+.000044)-diff)
    support = np.where(cloth,1.,_ease(world[:,1],29.741,29.814))
    raise_up *= support*np.maximum(_ease(world[:,1],29.803,29.903),
                                    np.where(cloth,1.,_ease(world[:,2],1.660,1.718)))
    tuck = _ease(world[:,1],29.756,29.828)*_ease(world[:,1],29.902,29.836)
    tuck *= _ease(world[:,2],1.752,1.700)*_ease(world[:,2],1.49,1.61)*(~cloth)
    forward = -tuck*np.maximum(world[:,1]-29.765,0.)
    back = move(inverse(a.root[0]),xyz(0.,forward,0.))
    lip = _ease(-y,.067,.355)
    upper = _ease(z,.010,.120)*lip*cloth
    ridge = np.sin(38.*x+.51*a.k)
    down = upper*(.028+.0031*ridge)*_ease(z,.110,.183)
    changes = []
    def add(label,delta,amount):
        out = np.zeros_like(src)
        out[ix] = move(inverse(r),delta)
        changes.append((label,out,amount*a.limit))
    touch = line(a.f,-13.,1.,125.,156.)
    add('Seat • support',back+xyz(0.,0.,raise_up),a.ones)
    add('Hem • lap',xyz(.007*np.tanh(9.*x)*upper,
                         -.007*upper-.006*cloth*lip*_ease(z,-.074,.035),
                         -down),touch)
    for s,keys in a.crease.items():
        factor = upper*np.exp(-((x-s*.107)/.109)**2)
        add('Crease • '+('left' if s>0 else 'right'),
            xyz(.0025*s*ridge,-.0065,-.011+.0021*ridge)*factor[:,None],
            _through(a.f,keys)[0]*touch)
    return changes


class Player(_Bather):
    def __init__(self, k, f, sk, loc, root, scale, q):
        super().__init__(f, sk, loc, root, q)
        self.k = k
        self.scale = scale
        self.ones = np.ones_like(f)
        self.shift = np.zeros_like(loc)
        self.grips = {}
        self.limit = line(f, -2., 1., 146., 156.7)
        self.aperture = {}
        self.drape = None
        self.crease = {}

    def roll(self, keys):
        """Translate the pelvis over the soles without moving either ankle."""
        before = self.loc.copy()
        super().balance(keys)
        self.shift = move(inverse(self.root), self.loc-before)
        self.loc = before + move(self.root, self.scale*self.shift)

    def breathe(self, keys):
        """Spine follows the shift, with a softer arrival at shoulder height."""
        for j, u, v, lag in ((1, .18, .32, 0.), (2, .41, .38, .63), (3, .41, .30, 1.28)):
            yaw, lean, tilt = _through(self.f-lag, keys)
            self.rotate(j, Z(u*yaw) @ X(v*lean) @ Y(v*tilt))

    def grip(self, s, keys):
        self.grips[s] = _through(self.f, keys)[0]

    def rest(self, s, w=None, offset=(0., 0., 0.), *, fixed=False, pivot=None, sweep=None, pitch=None):
        """Keep a palm in the old pose at the hip, knee or stationary railing."""
        j = 9 if s > 0 else 16
        target = self.old[:, j] + xyz(*offset)*.001
        hand = self.axes[:, j]
        if fixed:
            target -= self.shift
        if pivot is not None:
            target = move(pivot, target)
            hand = pivot @ hand
        if pitch is not None:
            hand = pitch @ hand
        self.hold(s, target, self.ones if w is None else w, hand, sweep=sweep)

    def toss(self, s, keys, span, *, pole=(.88, .32, -.95), lift=3., lead=6., lag=.92):
        """Wrist marks and pronation. The hand turns a fraction after the elbow."""
        j = 7 if s > 0 else 14
        w = line(self.f, *span) if isinstance(span, tuple) else span
        x, y, z = _through(self.f, keys)[:3]
        spin, flex, tip = _through(self.f-lag, keys)[3:]
        collar = Z(-s*lead) @ Y(-s*lift)
        p, r = pose(self.sk, self.q)
        shoulder = p[:, j-1]+move(r[:, 3] @ collar, self.sk[j, 0]-self.sk[j-1, 0])
        target = xyz(s*x, y, z)*.001
        pole = xyz(*pole)*[s, 1., 1.]
        u, v = _elbow(*self.length[j:j+2], target-shoulder, pole)
        a, b, h = self.limbs[j:j+3]
        neutral = inverse(basis(a, b))
        elbow = X(np.rad2deg(np.arccos(unit(a) @ unit(b)))) @ neutral
        palm = inverse(basis(h, -neutral[1]))
        up = basis(u, v) @ neutral
        frame = basis(v, -u)
        low = frame @ Z(.34*s*spin) @ elbow
        hand = frame @ Z(s*spin) @ X(-flex) @ Y(s*tip) @ palm
        self.change(j-1, collar, w)
        self.change(j, inverse(r[:, 3] @ collar) @ up, w)
        self.change(j+1, inverse(up) @ low, w)
        self.change(j+2, inverse(low) @ hand, w)

    def pronate(self, s, weight):
        """Share rotation about the forearm without moving the fingertips."""
        j = 9 if s > 0 else 16
        axis = unit(self.limbs[j-1])
        q = unit(self.q[:,j])
        phi = np.arctan2(q[:,1:]@axis,q[:,0])
        turn = ((phi+.5*np.pi)%np.pi-.5*np.pi)*weight
        twist = matrix(np.column_stack((np.cos(turn),np.sin(turn)[:,None]*axis)))
        self.change(j-1,matrix(self.q[:,j-1])@twist,self.ones)
        self.change(j,inverse(twist)@matrix(self.q[:,j]),self.ones)

    def glance(self, yaw=0., pitch=0., tilt=0.):
        for j, w in ((4, .44), (5, .56)):
            self.rotate(j, Z(w*yaw) @ X(-w*pitch) @ Y(w*tilt))

    def shoulder_look(self, yaw, span):
        """For a near mark over a shoulder, the eyes finish the turn."""
        a,b,c,d = span
        neck = line(self.f,a,b,c,d)*yaw
        self.glance(yaw=neck)
        eyes = line(self.f,a-1.7,b-2.2,c-2.,d-2.1)*(.51*yaw)
        for j in (23,24):
            self.rotate(j,Z(eyes))

    def ankle(self, s, keys):
        # Seated, with the thighs still carrying the weight of the trunk.
        j = 11 if s > 0 else 18
        tilt, out, toe, yaw = _through(self.f, keys)
        self.rotate(j, Y(-s*out) @ X(tilt))
        self.rotate(j+1, Z(s*yaw) @ X(toe))

    def delta(self, mesh, i):
        """Offline mesh check in the same bind space as the published keys."""
        v = np.zeros_like(mesh.v)
        for s, w in self.grips.items():
            if s not in self.aperture:
                weights = mesh.w.astype(float)/255.
                axis = palm_axes(self.sk, mesh.v, weights, s)
                self.aperture[s] = finger_shape(self.sk, mesh.v, weights, s, axis)
            v += self.aperture[s]*w[i]
        if self.drape is None:
            src = mesh.v.astype(float)
            self.drape = dress_fields(self,src)
            self.drape.extend(on_the_seat(self,mesh.v1.astype(float),mesh.w.astype(float)/255.))
        for _, d, w in self.drape:
            v += d*w[i]
        return v


def red_cap(a):
    # A short invitation toward the board. Follow his lift with the palm,
    # cut the arc short as he drops, and answer the man climbing the steps.
    f = a.f
    a.roll([
        (1,-29,9,-7,-2,1.3),(17,31,-9,-9,4.5,-1.6),(31,51,-15,-14,6.2,-1.9),
        (43,26,-21,-20,4.3,-1.1),(50,-17,6,-24,1.4,1.8),(62,-48,6,-7,-1,1.9),
        (75,-29,-1,-5,-1.8,.9),(97,-49,-15,-15,-5.1,1.4),
        (117,-35,-11,-10,-3.7,1.2),(137,23,4,-8,.9,-.7),(152,0,0,0,0,0)])
    a.breathe([
        (1,9,-2,-1),(17,22,3.9,3.3),(27,24,-.5,2.6),(32,21,-2.9,1.4),
        (43,14,8.3,2.7),(51,11,2.2,-3.5),(60,8,-2.4,-2.7),(71,1,3.,1.6),
        (88,-12,2.9,-2.1),(105,-10,.2,-4.3),(119,-8,5.2,-2.2),
        (131,-5,-1.7,.8),(142,.9,-.8,1.4),(153,0,0,0)])
    # Hand at the right seam. The left starts on the way up.
    home = line(f,-6.,1.,127.,150.)
    pad = drift(f,home,(1,5.6),(14,1.8),(27,.45),(43,.45),(49,-.55),
               (54,.2),(65,4.6),(78,5.),(103,6.7),(118,6.),(132,1.4))
    a.rest(-1, offset=(7*home+.82*pad, 1.8*home+.68*pad, 2.6*home-.43*pad), sweep=3.2*home)
    a.toss(1,[
        (1,218,-219,177,11,-14,5),(11,238,-263,250,31,2,4),
        (20,359,-245,327,62,4,2),(28,441,-166,385,68,17,7),
        (35,409,-168,366,53,-3,5),(42,356,-207,244,26,-14,3),
        (51,206,-216,341,-9,2,-4),(59,186,-217,359,-15,12,-3),
        (70,208,-221,258,-3,-5,7),(81,244,-162,118,-10,-11,4)],
        (-16,-3,70,91),lift=2.5+5*pulse(f,29,11)+4.4*pulse(f,51,6),lead=7.4)
    a.toss(1,[
        (93,267,-174,114,-21,-9,3),(103,116,-260,199,19,3,-3),
        (111,51,-287,302,49,11,-5),(118,57,-277,268,39,1,-5),
        (124,64,-271,276,41,5,1),(134,151,-247,183,13,-11,6),
        (142,259,-137,127,-21,-6,4)],
        (85,105,124,146),lift=3.7,lead=8.)
    a.grip(1,[(1,.64),(18,.32),(29,.11),(43,.37),(54,.77),(75,.51),(89,.46),
              (110,.21),(120,.35),(138,.53),(153,0.)])
    a.grip(-1,[(1,.16),(28,.19),(44,.13),(56,.21),(97,.13),(147,.08),(154,0.)])
    a.look([
        (1,64,3.,4.,-2.1,.6),(8,76,6.,4.,-1.9,1.2),(19,76,2.,4.,.7,-.9),
        (27,72,10.4,4.,3.3,1.8),(34,65,5.,4.,1.7,-.7),(40,60,-4.,4.,-.6,-1.),
        (47,55,-20.,5.,1.2,-3.3),(55,51,-26.,5.,-.5,.8),(65,50,-25.,5.,-3.1,-.8),
        (72,44,-23.,4.,-2.7,-1.),(86,-87,4.,1.9,2.6,1.1),
        (100,-93,8.,1.4,4.2,-.3),(113,-98,11.,1.2,1.3,1.2),
        (118,-101,8.,1.2,1.2,-4.7),(125,-102,12.,1.3,3.7,.4),
        (139,-102,11.,1.4,1.4,1.4)],
        (-15,-6,128,150),1.52,((50.5,.76),(77.,.91)),((24.,3.,2.4),(52.,3.8,5.)))


def white_cap(a):
    # A small hesitation while she notices the jump, then ease out of the
    # reach at the side of the cap and look down to the woman beside her.
    f = a.f
    a.roll([
        (1,21,12,-8,1.5,-1.4),(18,-25,7,-8,-2.,1.3),
        (36,19,-14,-14,2.6,-1.5),(50,51,-19,-18,4.6,-1.8),
        (61,42,-8,-13,2.9,-1.2),(78,18,-21,-23,2.1,-.8),
        (96,-24,8,-9,-2.6,1.2),(121,-39,-8,-10,-3.8,1.3),
        (136,-31,-17,-14,-2.6,1.1),(154,0,0,0,0,0)])
    a.breathe([
        (1,-3,3.6,-1.5),(14,-7,-3.2,-3.3),(25,4,-3.8,-1.7),
        (39,25,-1.,2.3),(50,28,6.9,4.1),(58,17,4.3,1.8),(67,11,2.1,1.2),
        (80,6,5.3,2.3),(98,-9,-2.8,-2.9),(115,-5,-1.3,-3.4),
        (133,-6,2.3,-1.1),(145,-1,-1.6,.1),(153,0,0,0)])
    fade = line(f,-17,-4,145,156)
    a.rest(-1, offset=(-11.*fade,-2.*fade,-5.*fade),sweep=-26.*fade)
    # Recover a light overlap of the fingers as she settles her hands.
    place = drift(f,line(f,90.,102.,144.,153.),(90,-2.1),(102,-8.4),(107,-9.6),
                  (118,-9.1),(132,-8.8),(142,-8.1),(152,-3.))
    a.rest(1, line(f,88.,98.,145.,153.), offset=(.10*place,-.75*place,.66*place))
    a.toss(1,[
        (1,144,-267,254,7,-16,2),(9,176,-236,451,38,-6,-3),
        (18,198,-165,657,71,-1,4),(26,217,-130,666,75,1,3),
        (33,262,-149,620,54,3,5),(42,235,-225,534,12,-4,6),
        (50,188,-249,407,7,4,-2),(59,162,-261,379,21,11,-3),
        (69,112,-299,326,38,6,-4),(80,177,-271,274,22,-13,3),
        (94,151,-284,199,-6,-11,4),(108,148,-258,154,-14,-3,3)],
        (-15,-4,87,109),pole=(.91,-.09-.72*pulse(f,20,11),-.72),
        lift=4.+7.7*pulse(f,24,16),lead=6.3)
    a.grip(1,[(1,.51),(13,.33),(16,.265),(24,.265),(34,.31),(52,.61),(73,.34),(93,.23),
              (106,.12),(128,.15),(151,0)])
    a.grip(-1,[(1,.27),(18,.28),(48,.32),(72,.24),(107,.15),(122,.16),(152,0)])
    a.look([
        (1,-29,-15.,3.,1.1,-3.),(14,-27,-12.,3.,-3.6,1.3),(20,-22,-11.,3.,-2.7,1.8),
        (34,93,5.6,4.,3.8,2.4),(40,91,-4.,4.2,4.,.5),(49,86,-22.,5.,1.7,-1.1),
        (58,83,-23.,5.,2.6,-.5),(66,40,-11.,1.,-3.7,-.6),(74,38,-10.,.93,-4.2,1.7),
        (81,33,-7.,.91,-3.3,-4.),(86,28,-6.,.91,-2.,1.7),
        (97,-20,.7,1.7,1.1,3.),(108,-12,2.7,1.5,2.1,1.1),(118,-11,3.1,1.3,3.7,.4),(132,-14,3.,1.3,2.4,-.9)],
        (-24,-6,115,134),1.88,((23.,1.),(60.,.59)),((71.,3.7,3.4),(80.,2.8,2.7)))

    # The index and middle fingers settle on the ruched band by the ear.
    # Hold in skull coordinates. The collar is already high from the reach.
    p, r = pose(a.sk, a.q)
    g = p[:,5]+move(r[:,5],[.2139,-.082,.030])-p[:,7]
    h = np.array([[.64474088,-.54666599,.53428970],
                  [-.49864602,-.83055232,-.24806248],
                  [.57936287,-.10648541,-.80808386]])
    u, v = _elbow(*a.length[7:9],g,np.array([.559,-.829,-.4]))
    A, B, C = a.limbs[7:10]
    neutral = inverse(basis(A,B))
    elbow = X(np.rad2deg(np.arccos(unit(A)@unit(B))))@neutral
    palm = inverse(basis(C,-neutral[1]))
    arm = basis(u,v)@neutral
    fore = basis(v,-u)@Z(27.1)@elbow
    hand = r[:,5]@h@palm
    touch = line(f,9.,17.,22.,29.)
    a.change(7,inverse(r[:,6])@arm,touch)
    a.change(8,inverse(arm)@fore,touch)
    a.change(9,inverse(fore)@hand,touch)


def railing(a, s, keys, *, travel=0., lift=0., sweep=0., until=154.):
    # Fixed cylindrical palm rest. The pad moves up a few millimetres as
    # the fingers close, so the base of the knuckles stays on the tube.
    a.grip(s, keys)
    j = 7 if s > 0 else 14
    q = a.grips[s]
    profile = {
        482: (1.6,1.6,1.7,3.0,4.2,5.4,6.5,7.3),
        491: (1.3,1.3,2.0,3.4,4.6,5.8,6.9,7.9),
        495: (2.7,2.7,2.7,3.7,5.1,6.3,7.2,8.2),
    }[a.k]
    pad = np.interp(q, np.arange(8)*.125, profile)
    if s < 0:
        pad = (profile[0] + .34)*a.ones
    if a.k == 495:
        pad += .23
    offset = xyz(travel,0.,pad+lift)*.001
    goal = a.old[:,j+2]+offset-a.shift
    if a.k == 495:
        # In the source, both arms nearly reach their full length.
        # Recover the resting height before adding the weight transfer.
        goal = goal.copy()
        goal[:,1:] = np.array([22.164,2.162])-a.loc[:,1:]+offset[:,1:]
    pole = np.array([.62*s,.692,-.356])
    w = line(a.f,-7.,0.,until,until+14.)
    a.hold(s,goal,w,pole=pole,sweep=sweep*a.ones)


def across_the_rail(a):
    # Far side of the board. Ride up on the heels of both hands and
    # then ease the left one along the rail to answer the speaker.
    f = a.f
    a.roll([
        (1,-21,-3,-7,-1.6,1.3),(16,-11,5,-5,-.9,.6),
        (30,24,-8,-13,3.1,-1.1),(42,46,-29,-23,4.9,-1.4),
        (50,55,-39,-31,5.6,-1.8),(62,24,-5,-8,3.1,-.8),
        (84,-27,6,-7,-2.7,1.7),(101,-14,-3,-10,-.8,1.),
        (119,41,-21,-19,6.,-1.3),(132,55,-24,-22,7.1,-1.9),
        (145,17,-7,-9,2.6,-.9),(155,0,0,0,0,0)])
    a.breathe([
        (1,-4,1.7,-1.6),(12,-2.7,2.6,-.8),(25,6,-4.4,2.1),
        (33,9.1,-5.1,2.6),(47,10,3.6,3.7),(55,7.8,4.4,2.9),
        (67,4,-1.5,2.),(86,-6,-.8,-2.9),(99,-4,2.1,-1.7),
        (111,16,1.1,1.8),(121,32,-2.3,4.5),(129,33,-2.7,4.2),
        (136,26,-.7,2.9),(147,1.9,.9,.4),(155,0,0,0)])
    slide = drift(f,1.,(1,0),(90,0),(104,27),(112,31),(128,31),(145,0))
    relief = 6.3*pulse(f,98,5.1)+3.7*pulse(f,137,4.9)
    railing(a,1,[(1,.41),(17,.39),(26,.55),(43,.64),(56,.71),
                 (79,.52),(95,.23),(102,.21),(112,.46),(124,.47),
                 (137,.26),(146,.19),(155,0)],travel=slide,lift=relief,
            sweep=5.*pulse(f,42,11)-7.6*pulse(f,119,10))
    railing(a,-1,[(1,.60),(18,.40),(39,.48),(52,.62),(66,.51),
                  (91,.67),(112,.63),(128,.72),(154,0)],
            sweep=3.4*pulse(f,27,9)-3.8*pulse(f,88,12))
    a.look([
        (1,-4,-32,4.,-4.,1.3),(14,6,-26,4.,-3.,.2),
        (26,65,5.,8.9,.5,3.2),(32,62,4.,9.,3.,1.6),
        (39,59,-1.,9.4,3.1,.7),(46,56,-9.,10.,2.3,.2),
        (54,53,-15.,10.2,1.7,-1.5),(65,53,-14.,10.2,-1.3,-1.9),
        (75,31,-21.,6.,-2.7,-.7),(92,7,-28.,4.3,-4.,1.6),
        (102,9,-27.,4.,-3.8,-1.7),(116,104,11.,.85,3.9,3.3),
        (122,114,15.,.72,5.3,1.7),(129,114,14.,.71,4.1,-3.3),
        (134,112,14.,.72,4.8,.8),(141,101,11.,.75,3.4,1.1)],
        (-9,-1,132,154),1.3,((16.,.76),(73.,.91),(108.,.83)),
        ((124.,2.3,2.),(131.,3.,3.4)))
    a.shoulder_look(11.4,(103.,118.,134.,146.))


def beside_the_rail(a):
    # An exchange interrupted for a second by the splash. She makes
    # the point a second time when her friend has looked round.
    f = a.f
    a.roll([
        (1,-23,-13,-11,-2.9,1.7),(14,19,5,-7,.2,-.8),
        (32,4,-14,-12,-2.1,.3),(45,37,-28,-21,3.2,-1.7),
        (59,49,-18,-16,5.7,-2.1),(76,-19,3,-8,-2.,1.),
        (95,-49,6,-13,-4.6,1.8),(109,-24,-10,-12,-1.,1.1),
        (127,8,-21,-18,-2.6,.2),(140,-28,-13,-16,-4.2,1.6),
        (154,0,0,0,0,0)])
    a.breathe([
        (1,-5.6,2.3,-3.),(11,-1.,-1.,-2.1),(22,1.,-2.7,.5),
        (32,-3.4,1.4,-2.7),(39,6.,.9,.9),(50,18.,5.6,3.1),
        (59,21.,5.4,3.7),(70,4.,.5,.7),(79,-5.,-2.,-2.8),
        (93,-8.,1.1,-4.),(108,-4.,1.8,-1.5),(120,-3.,-3.,.1),
        (127,-4.,2.6,-1.8),(137,-2.,-.8,-1.7),(153,0,0,0)])
    a.loose(-1, 5.4+drift(f,1.,(1,-4.6),(27,-6.2),(45,-3.5),(64,-4.7),
                      (77,-6.),(98,-3.2),(120,-5.7),(140,-4.3),(154,0)),
            drift(f,1.,(1,3.2),(16,1.),(36,6.),(53,1.5),(72,7.3),
                  (91,2.),(110,-.6),(124,5.),(146,2.),(154,0)),
            swing=6.2*pulse(f,74,13),flex=4.-3.5*pulse(f,33,9))
    home = line(f,-15.,-1.,25.,36.)
    a.rotate(7,Y(-7.2*home-2.5*pulse(f,25,4.2)) @ X(-4.*home))
    a.rotate(8,Y(-3.*home))
    a.rotate(9,Y(-8.*home))
    a.toss(1,[
        (23,304,-87,23,-13,-7,2),(31,231,-193,144,7,-3,4),
        (36,181,-284,216,31,8,-3),(43,221,-282,198,18,-9,-1),
        (54,298,-201,177,-9,-9,1),(61,303,-182,219,7,-2,2),
        (70,205,-289,284,36,13,-5),(77,133,-278,240,45,4,-7),
        (84,189,-267,172,17,-8,-4),(92,269,-126,59,-11,-12,2)],
        (19,34,79,98),lift=2.2,lead=5.7)
    a.toss(1,[
        (103,253,-137,54,-8,-7,4),(116,124,-250,247,13,4,-2),
        (122,72,-296,323,48,9,-8),(128,83,-332,302,51,12,-5),
        (134,90,-285,349,31,-6,5),(142,121,-279,324,24,1,4),
        (151,165,-266,308,13,-9,3)],
        (100,118,131,153),lift=4.5,lead=7.1)
    a.grip(1,[(1,.39),(24,.54),(34,.26),(44,.33),(56,.67),(71,.17),
              (78,.29),(91,.55),(107,.44),(125,.16),(136,.38),(154,0)])
    a.grip(-1,[(1,.67),(16,.58),(35,.38),(52,.58),(65,.56),(75,.72),
               (94,.64),(119,.47),(129,.39),(140,.43),(154,0)])
    a.look([
        (1,-21,-13.,.74,3.7,1.4),(14,-22,-14.,.74,-1.1,-2.),
        (21,-22,-11.,.74,-2.8,.8),(34,-23,-12.,.75,-.6,-1.4),
        (45,85,-8.,9.7,4.2,.8),(54,82,-16.,10.,2.7,-1.6),
        (59,81,-16.,10.,1.3,-1.8),(71,-24,-14.,.69,-4.1,2.),
        (85,-22,-16.,.71,-4.8,-.9),(97,-21,-15.,.69,1.7,-1.3),
        (106,-20,-14.,.68,3.3,-2.1),(119,-16,-14.,.69,-2.3,2.4),
        (127,-17,-14.,.68,-3.8,-1.8),(132,-18,-15.,.67,-3.4,.9),
        (141,-19,-14.,.68,.9,-1.)],
        (-8,-3,133,151),1.46,((40.,.81),(64.,.97),(114.,.72)),
        ((31.,2.3,2.1),(36.,2.,3.2),(69.,2.7,3.6),(118.,3.,3.)))


def near_rail(a):
    # One hand comes off the top rail. Her weight settles through
    # the other arm before the light tap on the way back down.
    f = a.f
    a.roll([
        (1,26,-7,-10,3.6,-1.5),(12,9,2,-7,.3,-.6),
        (26,-34,-11,-14,-2.7,1.1),(33,-46,-9,-15,-4.7,2.),
        (49,-54,-27,-24,-5.,2.2),(60,-45,-21,-22,-3.1,1.4),
        (74,-21,1,-11,3.1,1.2),(90,22,-6,-11,6.8,-1.),
        (101,39,-14,-12,5.3,-1.9),(112,23,-8,-8,2.1,-1.3),
        (126,0,0,0,0,0)])
    a.breathe([
        (1,7,-2.6,2.7),(11,3.8,1.,1.3),(24,-4.,-2.4,-2.1),
        (30,-7.,-4.6,-3.3),(44,-9.2,2.7,-3.1),(53,-5.6,5.1,-3.4),
        (63,-1.3,2.1,-2.1),(76,14.,-2.6,2.5),(86,21.,-.9,3.1),
        (94,20.,2.7,3.7),(104,10.,1.3,2.8),(114,3.,-1.8,1.1),
        (126,0,0,0)])
    railing(a,-1,[(1,.37),(16,.44),(32,.63),(45,.58),(55,.72),
                  (77,.69),(89,.47),(105,.34),(121,0)],
            sweep=-5.4*pulse(f,33,11)+8.7*pulse(f,75,12),until=109)
    lift = 56.*line(f,54.,62.,95.,103.)+4.3*pulse(f,106.,1.8)
    railing(a,1,[(1,.69),(16,.55),(37,.38),(52,.59),(59,.16),(69,.54),
                 (78,.27),(88,.46),(97,.16),(104,.51),(112,.39),(123,0)],
            lift=lift,sweep=5.5*pulse(f,19,12),until=109)
    a.toss(1,[
        (60,222,-336,173,-5,-14,2),(68,203,-298,274,14,7,-6),
        (77,259,-278,303,39,11,-3),(82,320,-238,278,44,1,3),
        (88,288,-253,232,28,-4,1),(96,237,-296,188,8,-17,-4)],
        (58,71,84,99),lift=2.3,lead=6.9)
    a.look([
        (1,64,4.,1.,4.7,1.8),(6,56,2.,1.2,3.1,-.7),
        (18,-54,4.,5.6,-2.8,1.1),(23,-53,4.,5.7,-3.8,-.6),
        (29,-50,8.,6.,-2.2,2.8),(35,-45,4.,6.3,-1.7,1.7),
        (43,-42,-8.,6.9,-1.7,.2),(52,-39,-19.,7.7,-1.,-2.6),
        (67,-37,-18.,8.2,2.1,-.8),(80,98,3.,.96,4.3,3.1),
        (89,105,2.,.93,3.4,-2.6),(93,104,3.,.9,3.3,1.7),
        (106,91,2.,.91,2.2,2.)],
        (-17,-3,97,118),1.61,((10.,.95),(51.,.65),(72.,1.)),
        ((77.,2.8,2.4),(82.,2.6,3.3),(91.,3.6,2.2)))
    a.shoulder_look(6.7,(70.,82.,94.,105.))


def end_rail(a):
    # At the outer post she already has the board in view.
    f = a.f
    a.roll([
        (1,15,-13,-21,.9,-.7),(17,-8,-16,-23,-1.3,.4),
        (29,-26,-9,-16,-2.1,1.4),(45,-39,-33,-37,-3.4,1.7),
        (59,-14,-18,-21,-1.4,.6),(77,0,0,0,0,0)])
    a.breathe([
        (1,-2.7,.9,-1.),(13,-4.1,2.1,-1.8),(26,-4.3,.2,-2.7),
        (34,-4.2,1.2,-2.3),(47,-2.,4.2,-2.8),(57,-2.8,2.1,-1.),
        (74,0,0,0)])
    railing(a,1,[(1,.27),(17,.46),(32,.54),(49,.64),(66,0)],until=55)
    railing(a,-1,[(1,.62),(9,.54),(20,.63),(34,.66),(45,.54),(64,0)],
            sweep=4.*pulse(f,23.,13.),until=55)
    a.look([
        (1,-74,2.,11.,-1.8,1.3),(12,-74,2.,11.,-2.7,-.9),
        (21,-73,1.,11.,-3.3,-1.),(29,-71,4.,12.,-4.2,2.1),
        (37,-67,.5,12.,-3.1,.7),(43,-65,-5.,12.,-2.6,-.9),
        (52,-62,-11.,13.,-1.3,-.7)],
        (-21,-3,46,62),1.3,((13.,.66),))


def attendant(a):
    # Leave one hand at the waist while following the diver. The other
    # finds the rail next to the towel as he looks over the edge.
    f = a.f
    a.roll([
        (1,-37,11,-10,-3.,1.8),(13,-19,8,-7,-2.6,.6),
        (21,12,-7,-10,1.1,-1.),(28,24,-11,-11,1.3,-1.1),
        (37,39,-48,-30,-1.5,-1.2),(47,51,-79,-55,-3.1,-2.1),
        (55,53,-87,-58,-3.4,-2.2),(65,41,-78,-52,-3.,-1.7),
        (77,26,-74,-49,-4.,-1.7),(86,-9,-44,-32,-5.,.9),
        (99,-48,-12,-17,-5.4,1.9),(116,-57,-4,-15,-4.2,2.1),
        (131,-26,7,-8,-2.6,1.2),(147,0,0,0,0,0)])
    a.breathe([
        (1,-3.,1.5,-1.8),(11,-2.1,2.8,-1.),(19,2.3,.2,1.7),
        (26,1.1,-2.,1.4),(34,-3.,3.,1.9),(44,-7.,10.2,3.8),
        (53,-8.5,13.6,4.3),(60,-8.,12.4,3.3),(71,-8.,10.4,2.9),
        (78,-9.,10.2,2.7),(88,-6.,4.1,-1.7),(100,-5.3,1.1,-2.6),
        (112,-8.2,3.3,-3.6),(123,-7.1,-.6,-3.),(134,-1.7,-1.1,-1.4),
        (145,0,0,0)])
    pressure = line(f,-17.,-4.,147.,156.)
    pad = drift(f,pressure,(1,-6.),(10,-6.),(21,-2.),(33,-.1),(46,3.2),
                (54,2.2),(65,1.1),(72,2.5),(79,5.),(85,1.),(94,-4.9),
                (104,-7.4),(118,-6.8),(130,-7.2),(140,-5.),(148,0.))
    a.rest(-1,offset=(-17.*pressure-.82*pad,-13.*pressure-.574*pad,4.1*pressure),
           sweep=6.7*pulse(f,50,23)-3.9*pulse(f,105,16))
    settle = 3.6*pulse(f,104.,4.5)
    a.rest(1,offset=(22.*pressure+.82*settle,-14.*pressure-.57*settle,5.6*pressure),
           sweep=-4.1*pulse(f,18,8)+2.9*pulse(f,105,14))
    # A stationary contact with world orientation. Brake and lift away
    # over the near edge of the tube before the elbow comes back in.
    x,y,z = _through(f,[(22,35.304,22.365,2.361),(32,35.263,22.265,2.315),
                        (40,35.222,22.156,2.222),(46,35.216,22.164,2.168),
                        (78,35.216,22.164,2.168),(84,35.229,22.148,2.211),
                        (91,35.245,22.267,2.293),(101,35.284,22.371,2.338)])
    goal = move(inverse(a.root),xyz(x,y,z)-a.loc)/a.scale
    palm = np.array([[.88790872,.41592181,-.19653793],
                     [-.37067663,.89989232,.22976652],
                     [.27242788,-.13115968,.95319473]])
    a.hold(1,goal,line(f,19.,39.,85.,107.),palm,pole=np.array([.89,.51,-.37]))
    a.grip(1,[(1,.21),(14,.24),(23,.31),(37,.12),(44,.15),(51,.59),
              (60,.68),(74,.62),(80,.24),(86,.17),(96,.38),(108,.21),
              (125,.19),(136,.18),(151,0)])
    a.grip(-1,[(1,.26),(14,.18),(23,.19),(32,.24),(46,.32),(72,.29),
               (94,.21),(115,.27),(135,.21),(152,0)])
    a.look([
        (1,-.5,3.6,3.6,-1.7,.9),(9,0,3.2,3.6,-2.1,-1.),
        (20,0,1.5,3.6,-1.3,-1.4),(27,2.,7.3,4.,.5,1.7),
        (32,4.,5.,4.5,1.6,1.5),(39,7.,-4.,5.4,2.1,.6),
        (46,8.,-17.,6.,3.7,-1.),(53,8.,-25.,6.8,2.7,-2.1),
        (65,7.,-24.,6.8,-.1,1.7),(78,6.,-23.,7.,-1.4,-.3),
        (88,-17.,-24.,5.,-3.1,1.2),(99,-31.,-21.,5.6,-2.9,1.),
        (108,-32.,-22.,5.6,-1.8,-1.9),(119,-33.,-21.,5.7,1.3,-.7),
        (130,-30.,-19.,6.,.8,1.4)],
        (-7,-1,119,141),1.22,((14.,.59),(84.,.93)))


def arm_high(a):
    # Let the wave travel through the shoulder, then the wrist and
    # fingertips. The free arm swings back against the raised side.
    f = a.f
    a.roll([
        (1,13,-6,-6,2.3,-.9),(16,5,4,-4,1.8,-.5),
        (27,-19,8,-9,-2.3,.9),(36,-34,14,-22,-3.,1.8),
        (47,17,-23,-16,3.1,-.9),(55,39,-27,-17,4.7,-2.1),
        (67,31,-17,-13,4.,-1.8),(80,4,-26,-19,2.1,-.6),
        (89,16,-12,-12,3.1,-1.),(102,-31,9,-19,-2.3,1.7),
        (112,-51,13,-12,-4.1,2.1),(124,-36,2,-9,-3.1,1.5),
        (137,0,0,0,0,0)])
    a.breathe([
        (1,3.,-.4,1.7),(16,1.6,2.4,.6),(28,-1.1,.8,-1.3),
        (34,-3.,2.7,-2.1),(42,3.,-1.7,-4.2),(51,6.,-3.1,-4.1),
        (58,7.,2.6,-2.3),(68,4.,1.4,-3.7),(77,6.3,3.7,-1.3),
        (87,4.,1.3,-2.4),(94,-1.,2.3,-3.1),(102,-5.1,3.4,-.3),
        (112,-9.1,-.8,-2.1),(120,-7.1,2.7,-3.3),(137,0,0,0)])
    hand = line(f,32.,49.,90.,106.)
    outward, fore, bend, roll, flex = _through(f,[
        (1,-1.7,-2.6,4.,1.,-5.),(19,-1.3,3.6,3.,1.,-3.5),
        (31,1.4,-3.6,1.2,-1.1,-4.1),(40,1.7,3.7,1.4,-1.,-9.1),
        (48,2.4,5.3,4.,2.4,-2.2),(55,4.7,3.1,7.2,8.9,7.1),
        (61,7.6,1.6,2.1,-6.1,3.9),(67,4.1,2.7,3.3,7.4,-3.3),
        (74,3.7,1.4,4.4,-5.,1.6),(82,2.2,.6,2.1,3.4,5.1),
        (90,1.3,-4.,-.9,-2.1,-.7),(98,2.4,-3.6,3.3,-.9,-9.1),
        (106,-1.6,-5.3,1.3,.3,-3.6),(117,-2.6,2.3,4.,1.3,-1.),
        (132,0,0,0,0,0)])
    outward += (2.4*pulse(f,1.,6.)+1.5*pulse(f,31.,6.)+
                4.7*pulse(f,109.,6.)+1.3*line(f,116.,125.,141.,156.))
    a.loose(1,outward,fore,lift=2.6*hand,lead=3.7*hand,swing=bend,flex=flex)
    a.rotate(9,Y(roll) @ Z(4.1*hand))
    # Carry a little momentum through both reversals at the bottom of
    # the wave, where the nearly straight elbow changes its plane.
    w = arc(f,(24.,31.,41.,48.),(90.,98.,109.,116.))
    d = f[:,None]-f[None,:]
    kernel = np.exp(-.5*(d/2.2)**2)
    kernel /= kernel.sum(1,keepdims=True)
    for j in (6,7,8,9):
        a.change(j,matrix(kernel@a.q[:,j]),w)
    a.loose(-1,1.7*hand-1.8*pulse(f,21,10),
            drift(f,1.,(1,-2.1),(12,.9),(30,4.7),(46,-7.6),(55,-11.4),
                  (74,-9.4),(89,-6.),(105,6.),(118,2.6),(133,0)),
            lift=-1.6*hand,lead=-3.8*hand,swing=3.4*hand+3.2*pulse(f,97,11),
            flex=4.6*hand)
    a.grip(1,[(1,.51),(21,.60),(33,.59),(43,.37),(51,.16),(58,.09),
              (65,.17),(73,.24),(80,.19),(90,.29),(99,.48),(111,.63),
              (124,.47),(141,0)])
    a.grip(-1,[(1,.33),(20,.38),(36,.61),(49,.49),(60,.27),(82,.34),
               (93,.45),(103,.64),(116,.47),(141,0)])
    a.look([
        (1,22.,4.,4.2,1.7,1.3),(12,22.,5.,4.2,2.7,-.3),
        (21,21.,3.,4.2,1.,-.7),(28,25.,7.,4.6,-2.1,1.3),
        (34,29.,3.,5.2,-3.7,2.),(41,31.,-6.,5.9,-3.9,-.7),
        (48,33.,-18.,6.7,-1.8,-1.3),(55,34.,-23.,7.,.2,.9),
        (64,34.,-21.,7.1,2.6,2.4),(72,33.,-21.,7.2,.9,-1.3),
        (82,31.,-21.,7.7,2.9,.7),(94,29.,-21.,8.,.8,-.6),
        (105,-26.,7.,.83,-3.9,2.3),(116,-27.,8.,.83,-2.3,-1.3),
        (122,-24.,7.,.84,-1.9,.8)],
        (-17,-2,115,136),1.31,((39.,.74),(76.,.61)),
        ((50.,3.,2.8),(57.,4.2,5.1),(76.,3.1,3.4)))


def startled(a):
    # A small intake of breath, palm at the neck of the dress.
    f = a.f
    a.roll([
        (1,-16,3,-7,-2.8,.6),(11,-41,-8,-12,-3.2,1.7),
        (23,4,12,-9,1.1,-.7),(36,37,-9,-12,2.8,-1.6),
        (43,42,-14,-22,2.4,-2.1),(51,9,8,-21,-1.1,.1),
        (63,-21,4,-9,-1.7,1.1),(74,-33,-5,-12,-2.7,1.4),
        (91,-48,-21,-18,-5.2,2.2),(103,-32,-4,-9,-3.7,1.7),
        (118,0,0,0,0,0)])
    a.breathe([
        (1,-4.,2.1,-1.7),(10,-6.,3.2,-3.1),(20,1.3,-1.9,-.7),
        (32,4.1,-2.6,2.7),(42,6.,3.7,3.6),(48,1.7,-3.1,.6),
        (53,-2.,-5.7,-2.4),(61,-3.2,-1.1,-3.2),(72,-3.7,.7,-1.3),
        (83,-7.,-1.3,-2.6),(91,-9.,2.1,-4.),(100,-4.,-1.7,-2.4),
        (116,0,0,0)])
    a.loose(1,drift(f,1.,(1,-1.7),(16,-3.1),(30,-2.6),(43,-1.3),
                    (52,3.1),(64,-1.7),(79,-2.),(92,.3),(105,.6),
                    (118,7.2),(138,8.4),(154,0)),
            drift(f,1.,(1,3.7),(9,5.3),(21,-1.7),(35,.3),(44,5.1),
                  (52,-5.1),(64,1.1),(80,5.6),(91,3.7),(114,0)),
            lift=3.8*pulse(f,51,6),swing=5.1*pulse(f,62,12),
            flex=-3.8*pulse(f,55,10)+4.5*pulse(f,88,10))
    a.loose(-1,1.5+5.3*line(f,105.,121.,138.,155.),
            4.7*pulse(f,17,12)-2.3*pulse(f,93,12),swing=3.9*pulse(f,12,7))
    a.toss(-1,[
        (31,303,-106,56,-12,-4,2),(38,263,-221,171,6,-3,-2),
        (45,201,-284,283,28,2,-2),(52,158,-281,315,39,4,-2),
        (70,155,-252,307,33,5,-4),(79,189,-277,264,15,-3,2),
        (89,264,-249,184,34,8,-4),(96,283,-231,156,21,-1,3),
        (105,301,-138,72,-17,-7,2)],
        (28,45,93,110),lift=3.9+5.7*pulse(f,52,9),lead=6.8)
    p,r = pose(a.sk,a.q)
    x,y,z = _through(f,[(38,-.135,-.244,-.095),(48,-.110,-.210,-.046),
                        (54,-.110,-.1832,-.046),(67,-.110,-.1840,-.046),
                        (73,-.104,-.198,-.056),(79,-.119,-.241,-.084)])
    wrist = p[:,3]+move(r[:,3],xyz(x,y,z))
    h = np.array([[-.69042802,-.09544398,-.71707712],
                  [.70246506,.14829507,-.69609728],
                  [.17277730,-.98432668,-.03534101]])
    a.hold(-1,wrist,line(f,39.,50.,71.,83.),r[:,3]@h,pole=np.array([-.68,.04,-1.]))
    a.grip(-1,[(1,.54),(13,.38),(24,.45),(34,.67),(47,.23),(53,.16),
               (68,.16),(75,.29),(83,.37),(90,.18),(102,.49),(123,.34),(142,0)])
    a.grip(1,[(1,.36),(18,.46),(31,.43),(43,.63),(51,.32),(64,.39),
              (76,.58),(93,.52),(112,.33),(135,0)])
    a.look([
        (1,-41.,-3.,.92,-1.7,2.7),(8,-42.,-3.,.92,-3.3,-3.3),
        (13,-42.,-3.,.92,-3.,.3),(22,-25.,3.,6.6,-.8,1.7),
        (29,-22.,6.,6.9,1.3,2.4),(36,-17.,2.,7.3,2.7,.7),
        (43,-14.,-8.,7.8,3.3,-1.),(48,-12.,-15.,8.3,2.1,-.4),
        (55,-11.,-18.,8.7,-2.7,3.1),(66,-11.,-17.,8.8,-3.4,.1),
        (77,-39.,-3.,.96,-3.8,2.3),(86,-36.,-2.,.94,-2.3,.3),
        (93,-35.,-3.,.91,1.7,-3.1),(99,-34.,-2.,.89,2.9,1.7)],
        (-19,-8,99,114),1.4,((17.,.63),(49.,1.),(101.,.82)),
        ((6.,2.3,3.),(47.,3.,2.7),(53.,3.6,4.3),(92.,3.,2.7),(98.,2.2,2.3)))


def listener(a):
    # His friend can finish the thought. Only then does he turn.
    f = a.f
    a.roll([
        (1,32,5,-9,3.4,-1.7),(13,42,-11,-13,4.7,-1.8),
        (28,18,-3,-9,1.7,-1.1),(38,13,6,-8,.9,-.7),
        (48,-17,-8,-11,-2.7,.9),(62,-49,-28,-23,-5.6,2.),
        (75,-32,-17,-15,-4.1,1.4),(87,-14,-3,-7,-2.3,.6),
        (101,0,0,0,0,0)])
    a.breathe([
        (1,3.1,.7,1.7),(9,7.1,2.3,2.7),(16,8.7,1.6,3.4),
        (25,3.1,-1.9,1.3),(35,5.1,.8,2.1),(42,2.3,-1.,1.6),
        (49,-4.,1.7,-1.1),(60,-11.,3.4,-3.7),(67,-12.,6.1,-4.1),
        (75,-8.,2.7,-3.1),(86,-3.,1.6,-1.7),(99,0,0,0)])
    mid = line(f,-18.,-3.,89.,105.)
    tuck = drift(f,mid,(1,7.3),(13,12.4),(24,9.3),(36,8.4),
                 (43,6.5),(51,3.4),(59,1.4),(68,-1.1),
                 (74,-3.7),(81,-4.7),(90,-3.3),(102,0.))
    a.rest(-1,line(f,-18.,0.,101.,118.),
           offset=(-3.*mid-.82*tuck,-2.*mid-.574*tuck,1.3*mid),
           sweep=5.7*pulse(f,20,11)-4.1*pulse(f,59,21))
    a.loose(1,1.6*mid+6.7*line(f,91.,115.,140.,155.),
            drift(f,1.,(1,-3.1),(11,1.8),(23,-1.3),(42,4.8),(54,8.1),
                  (68,4.7),(77,2.7),(98,0)),lift=3.6*pulse(f,28,8),
            lead=-3.1*pulse(f,63,14),swing=7.*pulse(f,19,11)+4.7*pulse(f,48,9),
            flex=-6.1*pulse(f,16,9)+3.1*pulse(f,51,12))
    a.grip(1,[(1,.26),(12,.62),(23,.71),(33,.48),(40,.46),(55,.31),
              (71,.42),(86,.61),(104,.28),(121,0)])
    a.grip(-1,[(1,.19),(17,.27),(29,.24),(44,.26),(61,.29),(79,.16),
               (89,.18),(101,0)])
    a.look([
        (1,100.,-5.,.80,-1.3,.7),(9,102.,-6.,.79,1.6,1.7),
        (15,102.,-5.,.79,1.7,-3.6),(21,103.,-5.,.81,2.1,.7),
        (34,102.,-4.,.82,3.1,1.3),(39,101.,-4.,.81,2.8,.3),
        (57,-71.,-15.,10.9,-2.6,-1.3),(66,-71.,-14.,11.,-3.8,-2.7),
        (81,-71.,-14.,11.,-1.9,.4)],
        (-15,-2,72,97),1.73,((15.,.66),(45.,.95),(74.,.77)),
        ((24.,2.5,3.),(32.,3.,2.3)))


def last_word(a):
    f = a.f
    a.roll([
        (1,-21,-13,-12,-2.6,.8),(10,-36,-23,-16,-3.9,1.7),
        (22,-11,-12,-9,-1.8,.4),(31,26,12,-9,2.3,-1.2),
        (44,39,4,-13,3.1,-1.7),(58,9,-19,-13,-.7,-.1),
        (68,-24,-8,-11,-2.9,1.6),(85,0,0,0,0,0)])
    a.breathe([
        (1,-2.3,-1.7,-1.6),(8,1.7,3.1,-3.3),(16,3.3,.7,-.7),
        (22,4.7,2.6,-1.3),(29,-1.9,-1.3,1.3),(43,-4.1,-1.7,2.7),
        (52,-3.8,2.3,1.6),(61,-1.4,4.7,-.6),(69,1.9,1.8,-1.1),
        (84,0,0,0)])
    hand = line(f,73.,103.,140.,156.)
    a.loose(1,1.3+7.9*hand,3.7*pulse(f,32,10)-2.3*pulse(f,9,9),
            lift=4.7*pulse(f,23,8),swing=4.3*pulse(f,48,12),
            flex=-3.9*pulse(f,44,12))
    a.loose(-1,1.3+5.7*hand,2.9*pulse(f,12,11)-3.7*pulse(f,44,9),
            lift=4.3*pulse(f,18,7),swing=6.2*pulse(f,8,4)-3.4*pulse(f,17,5),
            flex=8.1*pulse(f,12,5)-6.8*pulse(f,24,5))
    a.rotate(16,Z(6.1*pulse(f,4,4)-6.9*pulse(f,19,6)) @ Y(7.2*pulse(f,26,6)))
    a.grip(1,[(1,.53),(15,.39),(30,.47),(51,.59),(62,.54),(76,.31),(99,0)])
    a.grip(-1,[(1,.19),(9,.45),(22,.11),(32,.31),(47,.67),(61,.36),
               (76,.44),(101,0)])
    a.look([
        (1,-12.,5.,.79,-3.,-.7),(10,-11.,6.,.76,-3.6,-2.1),
        (15,-13.,5.,.79,-2.3,1.8),(23,-12.,4.,.81,-1.7,2.1),
        (28,-11.,4.,.82,-.7,-3.6),(37,-12.,4.,.84,2.1,1.1),
        (46,-9.,3.,.88,3.6,.7),(55,-6.,-14.,11.7,2.4,-1.7),
        (69,-5.,-13.,11.9,-1.7,-.8)],
        (-7,-2,64,83),1.81,((32.,.84),(53.,.64)),
        ((4.,2.4,3.3),(10.,2.1,2.),(19.,3.,3.1),(24.,2.7,4.1)))


def knee(a,s,marks,w,*,spread=.78):
    """A rolling palm support. The fingertips drape past the front of the knee."""
    j = 7 if s>0 else 14
    x,y,z,inward,tilt,roll = _through(a.f,marks)
    target = .001*xyz(s*x,y,z)
    # Bind directions of the open hand on these two armatures.
    if a.k == 508:
        tip = np.array([.286*s,-.681,-.674])
        n = np.array([-.708*s,.323,-.627])
    else:
        tip = np.array([.308*s,-.628,-.716])
        n = np.array([-.696*s,.365,-.619])
    tip = unit(tip)
    across = unit(np.cross(n,tip))
    down = np.array([[0.,-1.,0.],[-1.,0.,0.],[0.,0.,-1.]])
    palm = Z(-s*inward) @ X(tilt) @ Y(-s*roll) @ down
    neutral = np.column_stack((tip,across,np.cross(tip,across)))
    # The lap is uneven beneath the cloth. Lift over each ridge as
    # the heel of the palm rolls onto it, keeping the forearm clear.
    pad = {
        (506,1):[(1,11.2),(13,10.8),(31,9.5),(45,10.5),(53,9.5),(66,3.2),
                 (90,3.1),(105,2.4),(117,7.1),(127,6.6),(136,10.4),(143,16.),(150,25.)],
        (506,-1):[(1,6.5),(18,6.7),(32,0.),(62,0.),(79,8.1),(109,7.1),
                  (120,8.1),(126,9.1),(131,12.9),(136,21.4),(141,32.4),(144,39.1),(148,47.3),(151,76.)],
        (507,1):[(1,20.3),(16,20.3),(33,19.1),(42,18.1),(57,0.),(88,0.),
                 (104,11.7),(111,11.3),(122,8.8),(129,8.3),(135,3.),(141,0.)],
        (507,-1):[(1,23.1),(18,22.7),(30,25.3),(40,24.7),(53,25.5),
                  (68,23.1),(78,19.1),(89,13.7),(99,13.6),(107,14.6),(119,12.1),
                  (127,12.4),(132,16.),(136,23.4),(142,31.4),(147,16.),(151,1.)],
        (508,1):[(1,-41.4),(18,-41.3),(26,-40.4),(33,-43.8),(45,-41.3),
                 (56,-43.3),(77,-43.3),(89,-42.7),(94,-34.),(104,0.)],
        (508,-1):[(1,-43.4),(16,-43.5),(25,-44.7),(33,-46.2),(45,-42.3),
                  (54,-38.9),(69,-38.9),(80,-43.7),(91,-43.1),(106,-43.),(117,0.)],
        (509,1):[(1,1.1),(9,.4),(46,0.),(65,1.),(75,6.4),(90,8.1),
                 (97,7.2),(102,5.3),(106,1.1),(126,.3),(136,5.),(147,15.)],
        (509,-1):[(1,8.6),(15,8.8),(21,10.6),(30,16.),(46,16.1),(51,14.),
                  (56,9.2),(61,5.),(68,3.8),(87,3.2),(99,3.1),(106,5.),
                  (116,13.6),(122,15.6),(134,13.9),(147,14.7)],
        (510,1):[(1,2.2),(13,.8),(23,.6),(31,.2),(48,.4),(56,.3),(69,1.),
                 (77,.7),(91,.3),(96,5.2),(100,8.5),(103,4.1),(108,0.)],
        (510,-1):[(1,18.4),(17,18.1),(25,17.3),(32,15.5),(41,9.4),(53,0.),
                  (75,0.),(86,9.6),(91,10.6),(96,13.3),(101,19.9),(104,19.8),(107,4.7),(111,0.)],
    }.get((a.k,s),[(1,0.),(157,0.)])
    old = a.axes[:,j+2]
    eye = matrix(blend(quaternion(old),palm@neutral.T,w))
    wrist = a.old[:,j+2]*(1.-w[:,None])+target*w[:,None]
    if a.k == 508:
        # On the way back to folded arms, lift the left over the right
        # while the right travels in a lower arc over the bare knees.
        reach = line(a.f,-14.,-2.,146.,156.)[:,None]
        wrist = a.old[:,j+2]+reach*(target-a.old[:,j+2])
    wrist[:,2] += .001*_through(a.f,pad)[0]
    source = a.old[:,j+1]-a.old[:,j]
    pole = unit(source)*(1.-w[:,None])+unit(np.array([s*spread,.47,-.84]))*w[:,None]
    if a.k==508:
        f = a.f
        p, _ = pose(a.sk,a.q)
        change = line(f,104.,126.,146.,156.) if s>0 else line(f,115.,133.,146.,156.)
        elbow = np.array([.126,-.345,.241] if s>0 else [-.174,-.238,.207])
        pole += change[:,None]*(unit(elbow-p[:,j])-pole)
        if s>0:
            eye = Z(-25.*change) @ eye
        else:
            free = pulse(f,149.,2.4)
            eye = X(21.*change+11.3*free) @ Z(11.*change-8.7*free) @ eye
        # The right hand opens around the point of the elbow. Curl only
        # after the thumb clears the inner forearm. The left fingers
        # settle against the upper arm a fraction of a second earlier.
        clasp = line(f,123.,138.,145.,156.)
        if s>0:
            fold = [(130,0.),(134,-3.),(138,-1.1),(140,.4),
                    (142,-2.7),(144,-5.7),(146,-6.),(152,0.)]
            wrist += .001*clasp[:,None]*np.array([4.,-23.,5.])
            eye = Z(-9.*clasp) @ eye
        else:
            fold = [(123,0.),(127,9.),(130,21.),(132,22.),(134,15.),(137,6.),
                    (140,0.),(143,.9),(145,.6),(149,0.)]
            over = line(f,126.,135.,136.,140.)
            wrist += .001*clasp[:,None]*np.array([-19.74,-7.163,58.525])
            wrist += xyz(.009*over,0.,-.002*over)
            eye = Z(-3.1*over) @ X(15.415*clasp) @ Y(-9.636*clasp) @ Z(21.096*clasp) @ eye
        wrist[:,1] -= .001*_through(f,fold)[0]
    swing = -10.4*line(a.f,-12.,-1.,21.,32.) if a.k==507 and s<0 else None
    a.hold(s,wrist,a.ones,eye,pole=pole,sweep=swing)


def seated_cap(a):
    # Watching the man who is speaking. A small question on the right,
    # answered by the woman next to her. Keep the left palm on the knee.
    f = a.f
    a.breathe([
        (1,-5.9,-1.1,-2.7),(10,-8.7,-4.3,-3.3),(21,-11.,-.7,-4.1),
        (33,-16.,-3.7,-4.4),(41,-13.,-5.1,-2.1),(54,-3.,1.7,-.3),
        (64,15.,-1.3,3.1),(74,23.,-4.1,4.2),(88,27.,-.9,4.1),
        (98,22.,-3.3,2.7),(107,9.,1.1,.7),(119,-7.,3.4,-2.7),
        (130,-9.,-.8,-3.6),(139,-4.,-2.1,-1.7),(153,0,0,0)])
    a.ankle(1,[
        (1,-7.,2.,4.,-2.),(13,2.,2.3,8.,-3.),(22,-3.1,1.,5.,-4.1),
        (31,-9.2,-1.,.7,-5.3),(43,.7,-1.1,7.,-2.4),(54,-3.,1.9,4.,1.),
        (70,-4.,3.1,.7,2.8),(87,1.1,3.,8.,3.1),(95,-2.,2.1,6.,2.1),
        (112,5.,.7,5.1,1.),(128,2.7,1.1,-.7,1.),(149,0,0,0,0)])
    a.ankle(-1,[
        (1,2.1,-1.,-1.,2.3),(19,4.1,-2.,3.6,2.1),(32,-1.,1.1,7.,.7),
        (42,3.1,1.1,2.,-.6),(67,4.7,-2.,5.,-3.7),
        (84,-5.2,-1.1,7.,-4.1),(99,1.,.7,3.1,-1.7),
        (124,2.3,1.2,-1.,1.),(138,-3.1,.9,2.1,2.),(151,0,0,0,0)])
    w = line(f,-16.,-4.,128.,154.)
    knee(a,1,[
        (1,122,-249,189,6.,17.,3.),(43,122,-249,189,6.,17.,3.),
        (58,124,-241,189,7.,15.,4.),(80,133,-230,189,9.,13.,6.),
        (98,133,-230,189,9.,13.,6.),(117,127,-248,189,5.,15.,2.),
        (137,127,-248,189,5.,15.,2.)],w)
    knee(a,-1,[
        (1,114,-249,193,11.,14.,-.7),(18,114,-249,193,11.,14.,-.7),
        (34,149,-281,241,6.,12.,-.1),(61,141,-282,253,5.,16.,3.),
        (79,114,-266,193,9.,13.,1.),(109,114,-266,193,9.,13.,1.),
        (127,110,-263,193,11.,13.,1.),(140,109,-261,193,11.,13.,1.)],w)
    a.toss(-1,[
        (17,143,-271,213,-15,-11,2),(25,179,-336,263,4,-6,3),
        (33,234,-359,301,42,11,-5),(38,279,-337,320,56,15,-6),
        (44,258,-339,286,43,1,-3),(51,269,-352,313,58,8,-1),
        (57,251,-353,294,49,4,1),(67,181,-315,249,14,-6,3),
        (76,146,-281,213,-9,-11,2)],
        (15.,31.,55.,80.),pole=(.87,.27,-1.),lift=2.1,lead=4.6)
    a.grip(1,[(1,.32),(33,.29),(50,.31),(68,.23),(89,.26),
              (105,.24),(119,.31),(134,.27),(153,0)])
    a.grip(-1,[(1,.26),(17,.31),(26,.51),(37,.18),(45,.37),(51,.19),
               (60,.32),(71,.41),(80,.26),(108,.24),(127,.31),(154,0)])
    a.crease = {
        1:[(1,.67),(43,.73),(60,.49),(80,.57),(101,.59),(120,.81)],
        -1:[(1,.71),(16,.73),(26,.04),(60,0.),(79,.62),(98,.71),(120,.69)]}
    a.look([
        (1,-39.,21.,.93,-1.7,.9),(10,-38.,22.,.92,-2.6,2.6),
        (18,-38.,20.,.9,-3.1,-3.4),(25,-36.,21.,.9,-2.3,1.3),
        (35,-32.,21.,.86,1.7,-1.7),(40,-28.,21.,.87,2.7,2.1),
        (47,-26.,19.,.91,1.3,-1.),(58,47.,-7.,15.,1.7,-2.3),
        (65,51.,-7.,15.,2.3,-1.7),(78,101.,-.8,1.,3.8,2.3),
        (89,103.,-1.,1.,4.1,-2.6),(98,102.,-2.,1.,3.2,1.1),
        (109,51.,-8.,13.,.7,-1.7),(121,-39.,23.,.96,-1.2,2.1),
        (132,-41.,25.,.95,-2.8,.9)],
        (-18.,-4.,123.,149.),1.67,((16.,.67),(52.,.96),(111.,.93)),
        ((31.,2.2,2.3),(37.,3.3,3.9),(44.,2.1,2.4),(51.,2.7,3.3),(88.,2.9,2.1)))


def rests_her_feet(a):
    # Watching over her own knees. Lift the palm a little, then turn
    # to tell the others what just happened.
    f = a.f
    a.breathe([
        (1,2.4,1.9,1.4),(13,4.1,-2.3,2.6),(23,2.7,-.9,2.1),
        (31,4.1,-5.,1.),(41,2.1,2.7,.4),(48,.6,5.7,1.7),
        (55,-.7,1.7,.4),(63,-3.1,-.7,-1.),(73,-14.,-2.1,-3.1),
        (84,-25.,.9,-4.1),(93,-29.,-1.3,-4.3),(102,-23.,1.1,-3.),
        (117,-6.7,3.1,-1.4),(131,1.7,-.7,.9),(142,3.4,1.6,1.3),(154,0,0,0)])
    a.ankle(1,[
        (1,-1.,-.7,2.3,1.1),(16,-4.7,.2,4.7,1.1),(29,-5.3,1.7,6.1,3.1),
        (46,3.1,1.7,1.3,2.),(57,-4.7,.6,6.3,2.3),(68,-.7,-1.,2.,-.7),
        (84,1.9,-1.1,5.,-2.),(101,-4.,1.7,7.,.7),(118,1.3,1.9,3.,.9),
        (135,-1.7,.6,1.1,1.),(149,0,0,0,0)])
    a.ankle(-1,[
        (1,4.7,2.,6.,1.3),(15,-7.1,3.1,1.,4.1),(27,3.1,.9,4.7,2.7),
        (39,-4.3,1.1,2.6,-1.),(51,4.6,-1.3,6.,-3.3),(64,-1.1,-1.7,3.3,-2.4),
        (78,-8.1,-1.,2.,-1.),(89,3.,.5,7.,2.7),(101,-4.7,.6,3.,1.1),
        (114,1.3,.2,4.3,1.),(132,2.9,1.,1.7,2.7),(154,0,0,0,0)])
    w = line(f,-9.,-1.,128.,154.)
    knee(a,1,[
        (1,120,-228,178,7.,18.,1.),(28,120,-228,178,7.,18.,1.),
        (43,125,-235,177,7.,19.,1.),(58,159,-260,212,6.,11.,3.),
        (86,164,-252,221,14.,13.,5.),(104,131,-239,178,9.,17.,1.),
        (126,125,-247,178,6.,18.,.4),(137,125,-247,178,6.,18.,.4)],w)
    knee(a,-1,[
        # Begin with the right fingers resting over the left. Draw
        # them back to the near knee before lifting the other hand.
        (1,4.69,-278.52,209.5,73.415,13.795,-2.74),
        (18,4.69,-278.52,209.5,73.415,13.795,-2.74),
        (28,47,-284,232,54.,8.,-2.),(35,74,-243,213,36.,11.,2.),
        (44,104,-241,186,11.,16.,4.),(48,104,-241,186,11.,16.,4.),
        (72,111,-222,187,12.,12.,3.),(93,127,-209,187,16.,9.,1.),
        (111,111,-228,188,11.,11.,1.),(137,111,-228,188,11.,11.,1.)],w)
    a.toss(1,[
        (48,156,-246,218,-14,-7,1),(56,228,-312,271,17,4,1),
        (65,252,-367,291,38,8,-4),(70,231,-365,268,26,1,-3),
        (78,142,-318,274,7,-4,4),(86,85,-309,298,23,9,-7),
        (91,94,-322,288,16,2,-7),(99,134,-261,209,-13,-6,1)],
        (44.,61.,84.,106.),lift=3.2,lead=7.7)
    a.grip(1,[(1,.39),(22,.35),(37,.32),(46,.31),(57,.19),(66,.14),
              (74,.21),(83,.41),(92,.31),(104,.33),(129,.37),(154,0)])
    a.grip(-1,[(1,.145),(18,.144),(26,.25),(32,.24),(44,.31),(52,.38),(64,.33),
               (77,.23),(93,.27),(108,.34),(127,.31),(154,0)])
    a.crease = {
        1:[(1,.53),(19,.48),(38,.64),(46,.8),(56,.07),(89,0.),(105,.6),(122,.71)],
        -1:[(1,.03),(31,.04),(42,.64),(47,.84),(62,.67),(85,.51),(98,.48),(123,.7)]}
    a.look([
        (1,6.,-14.,6.,-1.7,1.),(10,13.,3.,12.,.7,2.1),
        (22,14.,2.,12.3,1.7,-.9),(29,13.,5.,12.8,2.6,1.6),
        (38,11.,1.,13.7,2.1,-.6),(47,9.,-7.,14.2,1.,-1.1),
        (54,9.,-10.,14.7,.9,-2.3),(65,8.,-9.,14.8,-1.7,.3),
        (77,-97.,7.,1.6,-3.1,2.3),(86,-105.,2.,1.,-4.2,-.9),
        (93,-107.,2.,1.,-3.7,1.9),(99,-106.,2.,1.,-2.1,-1.3),
        (111,-11.,-9.,9.,1.3,-2.2),(123,2.,-9.,15.,3.,1.3),
        (137,3.,-9.,15.,1.8,.1)],
        (-8.,0.,132.,153.),1.38,((7.,.73),(51.,.68),(70.,.95),(105.,.91)),
        ((53.,3.,3.7),(67.,3.,2.3),(82.,2.7,3.2),(88.,2.3,3.8),(95.,2.7,2.4)))
    a.shoulder_look(-4.3,(68.,80.,100.,109.))


def by_the_bench(a):
    # Let the open hand fall when she interjects. Look round just
    # in time to see the landing, then back to both women.
    f = a.f
    a.roll([
        (1,26,-12,-11,1.7,-1.1),(12,37,-19,-13,3.4,-1.6),
        (25,13,-6,-7,.9,-.7),(36,-19,6,-7,-1.7,.9),
        (49,-46,-11,-15,-5.1,2.1),(66,-39,-14,-14,-4.,1.6),
        (79,-19,8,-7,-2.9,1.),(92,17,4,-7,.9,-.7),
        (105,31,-13,-13,2.7,-1.7),(118,39,-8,-11,2.9,-1.9),
        (131,-14,-9,-11,-.7,.7),(143,-16,-12,-11,-.8,1.1),
        (154,0,0,0,0,0)])
    a.breathe([
        (1,1.3,3.4,1.7),(10,-2.7,4.7,2.3),(21,1.4,.7,1.7),
        (32,-6.,-.7,-.7),(43,-21.,1.4,-3.3),(53,-28.,3.9,-4.1),
        (64,-26.,.3,-3.4),(76,-13.,1.9,-1.7),(85,-5.7,1.1,.7),
        (99,-2.3,.8,1.4),(108,3.1,4.7,2.6),(118,.7,1.7,1.4),
        (132,-4.,3.1,-1.7),(143,-1.1,1.6,-.7),(154,0,0,0)])
    a.loose(1,1.8*pulse(f,8,9)+3.1*pulse(f,68,16)+3.1*pulse(f,45,9),
            drift(f,1.,(1,1.3),(10,5.1),(19,2.3),(37,-3.3),
                  (47,-5.7),(70,2.1),(85,4.7),(107,-1.3),
                  (125,2.7),(140,-.7),(154,0)),
            lift=2.7*pulse(f,11,7),lead=3.3*pulse(f,8,9),
            swing=6.1*pulse(f,7,4.1)+4.1*pulse(f,18,4.7),
            flex=7.1*pulse(f,15,6)-2.3*pulse(f,36,11))
    a.loose(-1,1.7*pulse(f,56,20)+1.3*pulse(f,129,12)+
            3.7*pulse(f,5,11)+2.7*pulse(f,91,10),
            drift(f,1.,(1,-2.7),(23,4.),(37,-.7),(47,4.7),(62,7.7),
                  (74,2.1),(94,-3.7),(110,2.6),(127,-1.2),(144,0)),
            lift=3.1*pulse(f,46,13),swing=4.*pulse(f,79,12),
            flex=-3.1*pulse(f,42,9)+4.1*pulse(f,99,10))
    a.grip(1,[(1,.31),(9,.17),(17,.34),(24,.21),(34,.47),(42,.61),
              (63,.37),(78,.44),(93,.56),(109,.46),(131,.42),(154,0)])
    a.grip(-1,[(1,.57),(22,.44),(39,.38),(49,.26),(68,.41),
               (90,.47),(107,.61),(124,.47),(141,.31),(154,0)])
    a.look([
        (1,-13.,-21.,.94,-1.3,-1.),(9,-12.,-20.,.88,2.3,-2.7),
        (18,-11.,-21.,.91,1.7,2.1),(28,-9.,-21.,.91,-1.4,-1.6),
        (39,-58.,-15.,2.3,-2.3,1.9),(49,-102.,-9.,15.,-4.7,.7),
        (65,-105.,-10.,15.2,-3.8,-1.9),(77,-36.,-14.,1.8,-1.3,1.9),
        (91,-36.,-13.,1.8,2.3,-1.1),(99,-35.,-13.,1.8,2.7,.7),
        (108,-16.,-25.,.93,1.3,-2.6),(120,-15.,-26.,.91,-.7,.9),
        (129,-15.,-25.,.9,-1.9,1.1)],
        (-9.,-1.,124.,149.),1.53,((21.,.73),(37.,.83),(73.,.69),(103.,.77)),
        ((4.,2.6,3.1),(9.,2.3,2.3),(15.,2.6,4.1),(22.,3.,2.4),
         (95.,2.7,2.1),(111.,3.,2.4)))


def middle_seat(a):
    # Balance on the front edge, hands pressed to the knees and one
    # forefoot already down. Bring the other foot to rest on the landing.
    f = a.f
    a.breathe([
        (1,3.1,.7,2.3),(9,3.7,3.4,2.9),(20,1.6,1.9,1.1),
        (28,.6,-5.3,-1.),(34,.1,-3.7,-1.9),(44,-1.7,3.3,-.3),
        (51,-2.7,7.9,-1.9),(60,-3.4,5.4,-2.6),(71,.4,4.1,-.8),
        (83,5.4,2.7,2.7),(92,6.7,.3,3.4),(101,-3.9,-4.1,1.1),
        (111,-13.,-6.7,-2.8),(123,-14.,-5.3,-3.4),
        (133,-9.1,-1.7,-2.9),(142,-4.3,1.3,-1.4),(155,0,0,0)])
    a.ankle(1,[(1,0.,0.,7.91,0.),(127,0.,0.,7.91,0.),
               (139,-3.7,1.3,4.6,.8),(154,0,0,0,0)])
    a.ankle(-1,[(1,-3.1,1.7,1.6,1.4),(13,-.1,1.3,2.3,1.9),
                (28,-5.7,3.1,-1.4,3.1),(38,-3.7,2.7,2.7,1.7),
                (47,0.,0.,5.37,0.),(98,0.,0.,5.37,0.),
                (108,-2.4,.7,1.9,.4),(119,-4.1,1.7,2.6,1.),
                (136,1.1,-.3,-1.3,-.1),(150,0,0,0,0)])
    knee(a,1,[
        (1,156,-334,147,6.,16.,3.),(17,156,-334,147,6.,16.,3.),
        (26,163,-324,149,7.,13.,4.),(32,166,-323,153,7.,13.,4.),
        (45,159,-342,146,6.,18.,3.),(57,153,-349,145,3.,19.,2.),
        (79,153,-349,145,3.,19.,2.),(91,161,-342,148,4.,17.,3.),
        (97,163,-345,165,6.,12.,3.),(107,114,-384,246,19.,5.,-4.),
        (116,35,-386,321,29.,-3.,-7.),(123,-46,-341,359,41.,-8.,-9.),
        (132,-109,-290,346,53.,-9.,-8.),(139,-118,-278,337,55.,-8.,-6.),(144,-119,-290,332,55.,-8.,-6.),
        (148,-117,-292,331,55.,-8.,-5.)],
        line(f,-14.,-1.,96.,132.),spread=.66)
    knee(a,-1,[
        (1,149,-348,139,3.,17.,3.),(13,149,-348,139,3.,17.,3.),
        (24,152,-344,141,5.,16.,4.),(32,154,-341,143,5.,14.,4.),
        (42,151,-352,137,4.,18.,3.),(52,143,-365,134,3.,21.,2.),
        (68,143,-365,134,3.,21.,2.),(83,148,-351,139,4.,18.,3.),
        (93,152,-340,141,5.,16.,4.),(106,152,-340,141,5.,16.,4.),
        (113,141,-359,163,7.,14.,4.),(121,78,-387,202,14.,9.,1.),
        (129,-21,-407,173,29.,7.,-3.),(138,-67,-394,142,39.,6.,-5.),
        (145,-74,-392,139,44.,4.,-6.)],
        line(f,-7.,-1.,108.,141.),spread=.71)
    a.grip(1,[(1,.32),(14,.29),(27,.18),(33,.23),(44,.31),(56,.37),
              (66,.33),(85,.31),(94,.29),(105,.48),(116,.58),(128,.39),
              (139,.53),(147,.46),(156,0.)])
    a.grip(-1,[(1,.26),(19,.24),(31,.17),(46,.29),(54,.32),(59,.31),
               (73,.29),(88,.24),(102,.29),(116,.39),(127,.52),(138,.49),
               (147,.41),(156,0.)])
    a.grips[1] += .09*line(f,123.,138.,145.,156.)
    a.grips[-1] += .3932*line(f,129.,139.,145.,156.)
    a.pronate(-1,.71*line(f,125.,134.,147.,154.))
    a.look([
        (1,-3.,3.,10.9,1.9,-.7),(10,-3.,3.,10.9,1.7,-1.9),
        (20,-3.,2.,11.,1.7,-2.6),(29,-2.,5.,11.5,-1.2,2.9),
        (34,-2.,3.,12.,-1.7,1.6),(42,-2.,-4.,12.8,-1.1,.6),
        (51,-2.,-10.,13.7,-.7,-2.3),(64,-2.,-10.,14.,-1.7,-.9),
        (74,3.,-9.,14.1,-1.1,-1.7),(83,12.,-8.,12.,1.4,1.6),
        (94,10.,-8.,12.,2.7,1.3),(112,-68.,5.,6.,-1.3,2.1),
        (126,-75.,5.,5.,-3.7,.4),(135,-72.,5.,5.,-3.1,-1.1)],
        (-9.,-3.,118.,145.),1.66,((34.,.53),(89.,.91),(111.,.67)),
        ((42.,3.1,2.1),(54.,4.3,2.7)))


def telling(a):
    # She leans toward her friend and turns the hand over on the last
    # word. Seat her just inside the end of the rolled towel.
    f = a.f
    a.loc[:,0] += .042*line(f,-17.,-3.,110.,146.)
    a.breathe([
        (1,2.3,1.4,2.7),(12,4.1,-1.3,3.7),(20,1.7,2.1,1.9),
        (31,3.4,3.3,3.4),(37,1.7,1.3,3.1),(47,-1.1,-1.7,1.9),
        (58,3.3,-3.1,3.1),(69,2.1,-.7,1.6),(75,1.9,-2.1,2.3),
        (87,-1.7,1.7,-.6),(104,0,0,0)])
    a.ankle(1,[
        (1,1.7,-.3,2.,.3),(11,3.5,-1.1,4.7,-1.),(27,-6.1,1.4,2.3,1.9),
        (40,2.3,1.7,1.7,1.3),(54,-3.8,.6,2.7,.9),(68,1.1,-1.3,1.4,-.4),
        (79,-2.3,.1,2.3,.1),(96,.7,.1,1.,.7),(112,0,0,0,0)])
    a.ankle(-1,[
        (1,-5.3,3.4,.7,2.3),(18,-1.1,2.6,3.7,2.6),(32,-3.1,.8,2.,1.3),
        (46,-3.7,.4,3.1,.6),(62,-8.1,.7,4.7,2.3),(76,1.6,-.4,1.3,-1.1),
        (91,-2.1,.2,3.1,.7),(108,0,0,0,0)])
    grip = line(f,-15.,-3.,100.,126.)
    knee(a,-1,[
        (1,122,-246,204,11.,16.,3.),(17,122,-246,204,11.,16.,3.),
        (31,109,-254,204,8.,19.,4.),(46,109,-254,204,8.,19.,4.),
        (64,124,-248,204,6.,14.,3.),(88,124,-248,204,6.,14.,3.)],grip)
    knee(a,1,[
        (1,125,-236,201,6.,14.,1.),(11,144,-253,221,7.,12.,1.),
        (24,179,-291,287,11.,3.,3.),(49,182,-288,286,14.,6.,4.),
        (65,149,-256,226,7.,10.,3.),(77,132,-238,201,8.,17.,1.),
        (92,132,-238,201,8.,17.,1.)],grip)
    a.toss(1,[
        (4,154,-267,229,-12,-4,3),(15,216,-302,274,11,2,1),
        (23,228,-316,316,43,4,-4),(31,285,-322,359,59,12,-7),
        (36,297,-301,341,57,3,-3),(42,266,-282,309,38,-6,-1),
        (51,233,-314,314,21,2,4),(60,222,-301,279,11,-2,4),
        (70,166,-256,232,-1,-4,1)],
        (4.,22.,49.,72.),lift=3.3+2.7*pulse(f,32,7),lead=6.7)
    a.grip(-1,[(1,.32),(16,.26),(32,.31),(44,.29),(61,.26),(81,.32),
               (99,.24),(119,0)])
    a.grip(1,[(1,.31),(14,.44),(24,.29),(30,.13),(37,.23),(48,.39),
              (61,.33),(74,.27),(92,.31),(121,0)])
    a.crease = {
        1:[(1,.56),(8,.43),(22,0.),(60,0.),(78,.61),(94,.62),(123,.21)],
        -1:[(1,.62),(26,.71),(32,.79),(46,.67),(74,.53),(92,.58),(118,.3)]}
    a.look([
        (1,80.,-3.,.65,2.4,1.4),(9,80.,-2.,.66,3.3,-1.4),
        (17,81.,-2.,.68,1.3,1.8),(24,82.,-1.,.65,-1.,.4),
        (31,82.,-1.,.62,-3.6,-5.7),(39,80.,-2.,.63,-2.1,2.6),
        (48,79.,-2.,.61,-.9,.1),(59,80.,-1.,.61,1.1,2.8),
        (65,80.,-1.,.61,2.5,-2.1),(70,79.,-2.,.61,2.9,1.9),
        (80,81.,-2.,.65,2.4,.7)],
        (-9.,-3.,73.,99.),1.2,((12.,.61),(66.,.58)),
        ((16.,3.1,2.1),(41.,2.3,1.4),(62.,2.7,2.3)))


def listening_in(a):
    # The laugh has two beats in the original pose.
    # The fingers follow the chin for a beat, then uncover the smile.
    f = a.f
    a.loc[:,0] += .011*line(f,-16.,-2.,104.,131.)
    a.breathe([
        (1,-.7,1.1,-1.7),(11,-2.7,2.1,-2.3),(23,-3.8,2.3,-2.9),
        (37,-4.1,.9,-3.1),(47,-1.3,2.4,-1.9),(57,1.1,-.9,1.3),
        (62,2.1,1.7,1.6),(66,1.7,.7,1.1),(71,1.3,2.7,.7),
        (81,.6,1.1,.3),(99,0,0,0)])
    a.ankle(1,[
        (1,-1.7,-1.4,2.7,-2.),(13,2.1,.1,1.,-.1),(26,3.7,.7,4.7,1.4),
        (42,2.1,1.,6.,2.1),(54,-6.4,2.6,.7,2.7),(63,3.4,2.,5.,1.7),
        (72,-4.7,.3,1.9,-.1),(81,1.1,.2,4.3,.4),(99,0,0,0,0)])
    a.ankle(-1,[
        (1,1.1,.7,2.1,1.1),(16,-4.3,1.7,1.7,2.6),(28,.3,.1,2.7,.7),
        (38,-1.1,-1.1,3.3,.1),(52,2.1,.7,5.3,.7),(61,-9.1,2.1,1.,3.4),
        (73,3.4,1.7,4.7,2.1),(83,-2.7,.6,2.,1.),(99,0,0,0,0)])
    grip = line(f,-12.,-2.,90.,111.)
    knee(a,1,[
        (1,123,-252,189,5.,14.,2.),(19,123,-252,189,5.,14.,2.),
        (35,132,-219,194,10.,12.,4.),(52,132,-219,194,10.,12.,4.),
        (64,128,-215,193,11.,10.,3.),(78,126,-241,191,6.,14.,2.),
        (96,126,-241,191,6.,14.,2.)],grip,spread=.61)
    knee(a,-1,[
        (1,124,-231,191,9.,15.,3.),(21,124,-231,191,9.,15.,3.),
        (37,129,-238,194,8.,14.,3.),(48,155,-283,267,7.,2.,2.),
        (71,149,-271,254,6.,4.,1.),(86,132,-239,193,7.,14.,3.),
        (99,132,-239,193,7.,14.,3.)],grip)
    a.toss(-1,[
        (33,146,-251,201,-6,-7,1),(42,197,-263,273,14,4,3),
        (49,233,-253,413,27,2,-4),(55,201,-209,509,51,4,-1),
        (68,181,-219,507,51,4,-2),(76,179,-248,375,27,2,3),
        (83,161,-239,246,11,-7,2)],
        (31.,48.,73.,88.),lift=3.7+3.6*pulse(f,60,12),lead=7.2)
    a.grip(1,[(1,.37),(19,.29),(34,.27),(46,.31),(57,.34),(72,.31),
              (89,.28),(108,0)])
    a.grip(-1,[(1,.31),(14,.33),(34,.29),(42,.47),(52,.31),(58,.26),
               (66,.27),(72,.33),(81,.45),(89,.29),(108,0)])
    a.crease = {
        1:[(1,.63),(17,.74),(32,.47),(53,.64),(69,.49),(88,.63),(109,.28)],
        -1:[(1,.59),(24,.7),(34,.52),(47,.03),(74,0.),(90,.68),(110,.31)]}
    a.look([
        (1,-20.,3.,15.1,-1.3,-.6),(9,-20.,3.,15.,-.3,-.9),
        (23,-62.,1.,.64,-3.8,-1.9),(35,-62.,2.,.65,-3.1,2.4),
        (45,-63.,2.,.64,-1.7,-1.7),(51,-63.,2.,.63,.6,.9),
        (59,-63.,1.,.63,2.9,6.4),(64,-61.,.9,.63,2.7,1.9),
        (69,-60.,2.,.63,1.6,4.6),(77,-19.,-9.,17.4,-1.7,1.1),
        (86,-15.,-8.,18.,-3.3,.6)],
        (-7.,-1.,81.,101.),1.3,((15.,.73),(60.,.81),(68.,.63)))
    p,r = pose(a.sk,a.q)
    mark = p[:,5]+move(r[:,5],[-.086,-.160,-.110])
    hand = np.array([[-.72633898,.13663990,-.67361801],
                     [.67925311,.29255836,-.67307118],
                     [.10510420,-.94643497,-.30530962]])
    a.hold(-1,mark,line(f,42.,56.,68.,82.),r[:,5]@hand,pole=np.array([-.81,-.34,-1.]))
    # Carry pronation along the forearm with the wrist still following
    # the chin. This preserves the fingertip path throughout the lift.
    a.pronate(-1,.83*line(f,33.,45.,77.,91.))


def hands_behind(a):
    # A listening posture. The hands stay interlaced behind her, but
    # she changes the pressure in her fingertips as his attention moves.
    f = a.f
    a.roll([
        (1,21,4,-9,1.7,-.9),(12,36,-12,-12,2.3,-1.2),
        (23,38,-16,-15,3.1,-1.6),(38,-17,6,-9,-1.1,.7),
        (51,-33,9,-12,-2.3,1.7),(65,-43,-3,-12,-4.,1.8),
        (83,-57,-14,-19,-6.2,2.1),(96,-41,-19,-17,-5.1,1.7),
        (109,-13,-6,-9,-3.1,.7),(119,8,6,-7,.4,-.3),
        (136,0,0,0,0,0)])
    a.breathe([
        (1,-2.7,.9,-1.3),(13,-3.6,2.1,1.3),(21,-4.7,1.3,2.3),
        (31,-2.3,-1.4,.7),(43,1.6,-2.6,-.7),(54,-2.1,.7,-1.6),
        (65,-5.4,2.2,-2.6),(77,-8.6,-.3,-3.7),(93,-10.1,1.7,-4.1),
        (107,-8.7,2.3,-2.6),(117,-3.,-.7,.4),(132,0,0,0)])
    join = line(f,-16.,-3.,122.,149.)
    # Let the clasp ride with the small of the back.
    x,y,z = _through(f,[(1,2.,1.,0.),(17,12.,2.,6.),(31,11.,-2.,9.),
                        (47,-3.,4.,-1.),(59,-9.,6.,-5.),(73,-17.,9.,1.),
                        (84,-21.,11.,8.),(99,-14.,6.,6.),(112,1.,3.,3.),
                        (128,6.,1.,4.),(144,0.,0.,0.)])
    _,r = pose(a.sk,a.q)
    turn = Z(.58*np.rad2deg(np.arctan2(r[:,3,1,0],r[:,3,0,0])))
    left = np.array([[.23295267,.92827454,.28989554],
                     [-.55665464,.37171159,-.74294422],
                     [-.79741373,.01169914,.60331954]])
    right = np.array([[-.48591245,-.62215369,-.61385168],
                      [.49791826,.38017017,-.77945369],
                      [.71830808,-.68439421,.12505226]])
    right = Z(-5.44)@X(9.68)@Y(22.56)@right
    settle = .001*xyz(.51*x,.53*y,z)
    pad = drift(f,1.,(1,9.4),(6,10.),(13,9.3),(19,7.2),(25,4.),
                (31,.3),(38,-1.1),(43,-.5),(46,1.5),(49,5.1),(54,12.),
                (61,18.),(66,20.),(73,18.),(78,18.),(86,20.9),(93,22.6),
                (101,21.2),(106,19.5),(109,17.3),(113,8.7),(117,1.4),
                (121,-1.8),(133,0.))
    for s in (1,-1):
        target = np.array([.072,.226,.119] if s>0 else [-.0122,.1716,.1205])
        wrist = move(turn,target+settle-(.001*xyz(0.,pad,0.) if s<0 else 0.))
        pole = move(turn,[.91*s,.72,-.61])
        a.hold(s,wrist,join,turn@(left if s>0 else right),pole=pole)
    a.grip(1,[(1,.48),(18,.54),(37,.47),(50,.29),(71,.41),(83,.56),
              (99,.49),(114,.4),(133,.28),(147,0.)])
    a.grip(-1,[(1,.71),(16,.69),(29,.715),(41,.71),(57,.68),(69,.67),
               (81,.706),(102,.72),(113,.70),(131,.52),(148,0.)])
    a.look([
        (1,-59.,13.,.68,2.6,1.3),(11,-61.,13.,.68,4.3,2.7),
        (17,-61.,12.,.69,4.1,-3.1),(24,-61.,13.,.68,3.,1.3),
        (38,-62.,13.,.69,-.1,-.7),(52,-68.,12.,.82,-1.2,1.1),
        (64,-85.,1.,3.2,-3.1,-.1),(75,-91.,1.,2.9,-4.4,1.7),
        (84,-97.,2.,2.7,-4.6,-2.3),(94,-107.,2.,2.5,-2.3,.7),
        (107,-118.,1.,2.5,-1.6,.8),(119,-114.,1.,2.6,.3,.9)],
        (-17.,-4.,105.,127.),1.5,((40.,.66),(94.,.63)),
        ((14.,2.3,2.6),(21.,2.6,3.3),(28.,2.3,2.1)))


def a_greeting(a):
    # He calls across to the passing bather before getting an answering
    # wave. Turn through the hips first so the look can clear the shoulder.
    f = a.f
    a.roll([
        (1,-19,-6,-8,-1.3,1.),(13,-32,-14,-15,-3.1,1.6),
        (25,-28,-9,-11,-2.6,1.3),(34,16,3,-8,3.4,-.7),
        (46,42,-9,-17,7.2,-1.7),(57,54,-14,-21,8.7,-2.3),
        (71,39,-8,-14,6.9,-1.9),(84,24,4,-11,4.1,-1.1),
        (99,-21,7,-12,-.9,.7),(109,-39,-7,-14,-2.9,1.6),
        (124,-8,-4,-6,-.9,.3),(136,0,0,0,0,0)])
    a.breathe([
        (1,-1.,1.1,-1.6),(12,-2.3,2.7,-2.3),(25,-3.,-.7,-1.3),
        (32,7.,-1.3,.7),(42,21.,1.7,1.1),(52,29.,3.6,2.7),
        (60,26.,1.7,3.1),(70,18.,-.7,1.7),(79,9.,-.1,2.1),
        (89,4.1,1.9,1.7),(98,-1.,1.3,-.3),(109,-4.,2.7,-1.7),
        (123,-1.3,-1.,-1.3),(135,0,0,0)])
    a.loose(-1,2.3+4.7*pulse(f,48,15)+6.8*pulse(f,60,10)+4.3*line(f,102.,129.,142.,156.),
            drift(f,1.,(1,-1.1),(12,3.7),(24,1.3),(40,-5.1),(55,-7.3),
                  (67,-3.3),(84,1.7),(99,4.3),(116,-.7),(132,0.)),
            lift=2.3*pulse(f,46,8),lead=-4.7*pulse(f,59,21),
            swing=4.7*pulse(f,16,10)+6.3*pulse(f,80,16),
            flex=-3.6*pulse(f,40,7)+3.1*pulse(f,98,14))
    a.loose(1,1.7+2.7*pulse(f,24,9)+2.3*pulse(f,6,8)+6.3*line(f,112.,134.,141.,155.),
            -2.7*pulse(f,7,7)+4.1*pulse(f,25,7),
            swing=4.1*pulse(f,20,11),flex=-4.1*pulse(f,23,11))
    a.toss(1,[
        (32,312,-147,73,-19,-6,3),(40,409,-117,230,-31,-9,4),
        (47,462,108,447,-53,9,1),(55,433,316,574,-69,16,3),
        (61,401,348,617,-73,21,-6),(68,443,327,582,-66,15,3),
        (76,421,316,569,-68,18,-3),(83,403,245,534,-61,12,-1),
        (92,369,51,393,-47,-4,4),(102,349,-122,267,-21,-7,3),
        (112,319,-166,167,-9,-12,1),(124,291,-151,96,-12,-11,3)],
        (28.,47.,103.,130.),pole=(.81,.37+.48*pulse(f,40,10),-1.),
        lift=3.1+4.7*line(f,38.,56.,76.,94.),lead=4.1)
    # The hand changes direction after the elbow. The outward face
    # of the palm is visible to the walker on each beat.
    w = line(f,30.,38.,49.,55.)
    kernel = np.exp(-.5*((f[:,None]-f[None,:])/2.7)**2)
    kernel /= kernel.sum(1,keepdims=True)
    for j in (6,7,8,9):
        a.change(j,matrix(kernel@a.q[:,j]),w)
    az,tilt,cant = _through(f,[
        (43,112.,29.,-14.),(53,123.,14.,-9.),(61,124.,7.,12.),
        (68,118.,16.,-12.),(76,116.,11.,8.),(84,109.,17.,-4.),
        (91,101.,37.,-1.)])
    _,r = pose(a.sk,a.q)
    upright = np.array([[.65506942,.65886206,-.36984434],
                        [.68974325,-.32163593,.64869452],
                        [.30844498,-.68003758,-.66513952]])
    wave = Z(az) @ X(tilt) @ Y(cant) @ upright
    a.change(9,inverse(r[:,8])@wave,line(f,43.,54.,79.,93.))
    a.grip(1,[(1,.47),(14,.36),(28,.54),(38,.39),(50,.16),(60,.09),
              (70,.18),(79,.23),(93,.31),(105,.48),(119,.36),(139,0.)])
    a.grip(-1,[(1,.42),(18,.57),(30,.51),(42,.34),(58,.47),
               (72,.29),(87,.31),(103,.54),(118,.37),(139,0.)])
    a.look([
        (1,-3.,-14.,.71,-3.6,.7),(11,-4.,-13.,.68,-4.6,-1.9),
        (20,-2.,-14.,.69,-2.3,2.3),(28,-4.,-13.,.7,-1.9,-1.1),
        (40,99.,-4.,2.6,2.3,1.9),(49,143.,-1.,2.6,3.7,.9),
        (56,149.,-2.,2.4,2.1,-4.7),(62,146.,-2.,2.4,3.,2.6),
        (73,137.,-3.,2.2,3.6,.6),(83,127.,-3.,2.1,1.9,-1.4),
        (92,116.,-3.,2.,.4,.7),(100,106.,-3.,2.1,-1.6,1.4),
        (111,-2.,-14.,.74,-3.6,-1.6),(119,.1,-14.,.72,-3.,1.4)],
        (-14.,-3.,114.,133.),1.67,((28.,.77),(76.,.61),(104.,.97)),
        ((36.,3.,2.1),(59.,2.7,3.1),(92.,3.,1.9)))
    a.shoulder_look(12.5,(31.,46.,63.,81.))


SUBJECTS = {
    482: across_the_rail,
    483: beside_the_rail,
    486: red_cap,
    487: white_cap,
    489: attendant,
    490: arm_high,
    491: near_rail,
    492: startled,
    493: listener,
    494: last_word,
    495: end_rail,
    506: seated_cap,
    507: rests_her_feet,
    508: middle_seat,
    509: telling,
    510: listening_in,
    511: by_the_bench,
    512: hands_behind,
    513: a_greeting,
}


def solve(k, frames, sk, loc, root, scale, q):
    a = Player(k, frames, sk, loc, root, scale, q)
    SUBJECTS[k](a)
    for side, span in {
        483: [(1,(-16.,-2.,127.,154.))],
        486: [(1,(6.,20.,126.,148.))],
        487: [(1,(1.,11.,83.,103.))],
        490: [(1,(27.,45.,91.,112.))],
        492: [(-1,(28.,42.,72.,96.))],
        494: [(-1,(-10.,0.,64.,103.))],
        506: [(1,(-18.,0.,130.,155.)),(-1,(-18.,0.,130.,155.))],
        507: [(1,(-12.,1.,140.,154.)),(-1,(-12.,1.,140.,154.))],
        508: [(1,(-14.,-2.,106.,128.)),(-1,(-14.,-2.,108.,124.))],
        509: [(1,(-17.,-1.,92.,117.)),(-1,(-17.,-1.,92.,117.))],
        510: [(1,(-11.,-1.,81.,100.))],
        513: [(1,(25.,42.,88.,105.))],
    }.get(k,[]):
        a.pronate(side,.67*line(frames,*span))
    w = a.limit
    a.q = q+(a.q-q)*w[:, None, None]
    a.loc = loc+(a.loc-loc)*w[:, None]
    # Some tiny nonzero values span hundreds of frames on these sparse
    # tracks. Restore the joint at the preceding key, including all four
    # quaternion components, to keep the remainder of that span identical.
    sparse = {489:{21:104.,22:104.},490:{6:109.,20:97.,21:85.,22:85.}}
    for joint,end in sparse.get(k,{}).items():
        gate = _ease(frames,end,end-5.)[:,None]
        a.q[:,joint] = q[:,joint]+gate*(a.q[:,joint]-q[:,joint])
    for s in a.grips:
        a.grips[s] *= w
    a.q[w==0.] = q[w==0.]
    a.loc[w==0.] = loc[w==0.]
    return a


def _hand_data(obj,lap=False):
    v = np.empty((len(obj.data.vertices), 3), 'f')
    obj.data.vertices.foreach_get('co', v.ravel())
    w = np.zeros((len(v), len(_BONES)))
    bones = range(len(_BONES)) if lap else (9,16)
    lookup = {g.index:j for j in bones if (g:=obj.vertex_groups.get(_BONES[j])) is not None}
    for vert in obj.data.vertices:
        for group in vert.groups:
            j = lookup.get(group.group)
            if j is not None:
                w[vert.index, j] = group.weight
    return v.astype(float), w


def _shapes(body, trim, player):
    """Use matching bends for the hand and the drops already on its surface."""
    import bpy
    axes = {}
    keys = 0
    for obj in (body, trim):
        if obj is None:
            continue
        src, groups = _hand_data(obj, obj == body and player.k in SEATED)
        fields = dress_fields(player,src) if obj == body else []
        if obj == body:
            if player.k in SEATED:
                fields.extend(on_the_seat(player,fitted_seat(obj,player.k,src),groups))
        for s, weight in player.grips.items():
            if obj == body:
                axes[s] = palm_axes(player.sk, src, groups, s)
            change = finger_shape(player.sk, src, groups, s, axes[s])
            if np.max(np.abs(change)) < 1.e-6:
                continue
            assert np.max(np.abs(change)) < .11
            fields.append(('Curl • '+('left' if s>0 else 'right'), change, weight))
        if not fields:
            continue
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        assert obj.data.shape_keys is None
        obj.shape_key_add(name='Basis', from_mix=False)
        ad = obj.data.shape_keys.animation_data_create()
        ad.action = action = bpy.data.actions.new('First plunge • '+obj.name)
        for label, change, weight in fields:
            key = obj.shape_key_add(name=label, from_mix=False)
            key.data.foreach_set('co', np.ascontiguousarray(src+change, dtype='f').ravel())
            if np.min(weight)<0.:
                key.slider_min = -1.
            key.value = 0.
            c = action.fcurves.new(key.path_from_id('value'), index=0)
            assert np.min(weight)>=-1. and np.max(weight)<=1. and weight[-1]==0.
            _put(c, player.f, weight)
            keys += 1
        if hasattr(ad,'action_slot') and not ad.action_slot:
            ad.action_slot = action.slots[0]
        obj.data.update()
    return keys


def _expressions(body, a):
    """Follow the new eye pitch with the lids and the jaw with the lip mesh."""
    modifier = body.modifiers.get('Portrait modeling')
    if modifier is None:
        return
    g = modifier.node_group
    action = g.animation_data.action
    curves = {n.label:action.fcurves.find(n.outputs[0].path_from_id('default_value'))
              for n in g.nodes if n.type=='VALUE'}
    f = a.f
    def angle(j):
        m = matrix(a.q[:, j])
        return np.rad2deg(np.arctan2(m[:, 2, 1], m[:, 2, 2]))
    jaw = _ease(angle(20),.023,5.)
    lid = _ease(angle(21),0.,24.7)
    eyes = -.5*(angle(23)+angle(24))
    w = np.interp(f,*_rows(curves['Person']).T)
    lag = np.interp(f-1.,f,jaw)
    ahead = np.interp(f+1.,f,jaw)
    vowel = .59*f+42.8*a.k
    sound = .587*np.cos(vowel)+.36*np.sin(vowel*.589)+.45*np.cos(vowel*1.684)
    diction = .67*jaw+.33*lag
    for label, goal in (
            ('Eyelids',(1.-lid)*np.clip(eyes/10.,-1.,1.)),
            ('Diction',diction),
            ('Lip round',.576*diction*sound+.373*(lag-ahead)+.061*np.sin(.413*vowel))):
        c = curves[label]
        old = _rows(c)
        # Reduced face tracks can have long linear spans. Stop at an intact knot.
        end = old[old[:,0] <= LAST,0][-1]
        if end < 12.:
            continue
        active = f <= end
        here = f[active]
        src = np.interp(here,*old.T)
        out = src+_ease(here,end,end-9.)*((goal*w)[active]-src)
        _put(c, np.r_[here[here<end],end], np.r_[out[here<end],old[old[:,0]==end,1][0]])
    action.update_tag()
    g.update_tag()


def _perform(sc,k):
    body = sc.objects[NAMES[k]]
    rig = body.parent
    action = rig.animation_data.action
    assert action.users==1 and rig.rotation_mode=='QUATERNION'
    channels = {}
    for c in action.fcurves:
        channels.setdefault(c.data_path,{})[c.array_index] = c
    f = np.arange(FIRST,LAST+.001,.5)

    def sample(path, fallback):
        if path not in channels:
            return np.tile(np.array(fallback), (len(f),1))
        grp = channels[path]
        assert len(grp)==len(fallback) and not any(c.modifiers for c in grp.values())
        return np.stack([np.interp(f,*_rows(grp[j]).T) for j in range(len(fallback))],axis=1)

    def commit(path, original, result):
        changed = np.max(np.abs(result-original),axis=0)>1.e-8
        if not changed.any():
            return 0
        assert np.array_equal(result[-1],original[-1])
        if result.shape[1]==4:
            assert np.min(np.sum(result[:-1]*result[1:],axis=-1))>.95, (k,path)
        if path not in channels:
            channels[path] = {i:action.fcurves.new(path,index=i) for i in range(original.shape[1])}
            changed[:] = True
        for j,c in channels[path].items():
            if changed[j]:
                times, values = f, result[:,j]
                if len(c.keyframe_points):
                    source = _rows(c)
                    at = np.searchsorted(source[:,0],LAST)
                    if (0 < at < len(source) and source[at,0] > LAST and
                            source[at,1] != source[at-1,1]):
                        end = source[at-1,0]
                        keep = f<=end
                        assert end in f and abs(values[keep][-1]-source[at-1,1])<1.e-7
                        times, values = f[keep], values[keep].copy()
                        values[-1] = source[at-1,1]
                _put(c,times,values)
        return int(changed.sum())

    loc = sample('location',rig.location)
    root = sample('rotation_quaternion',rig.rotation_quaternion)
    scale = sample('scale',rig.scale)
    bones = [rig.pose.bones[name] for name in _BONES]
    sk = np.array([[tuple(b.bone.head_local),tuple(b.bone.tail_local)] for b in bones])
    rest = np.stack([np.array(b.bone.matrix_local.to_3x3()) for b in bones])
    paths = [b.path_from_id('rotation_quaternion') for b in bones]
    raw = np.stack([sample(path,b.rotation_quaternion) for path,b in zip(paths,bones)],axis=1)
    q = raw.copy()
    q[:,:,1:] = np.einsum('tjk,jik->tji',raw[:,:,1:],rest)
    player = solve(k, f, sk, loc, root, scale, q)
    n = commit('location',loc,player.loc)
    delta = player.q-q
    delta[:,:,1:] = np.einsum('tjk,jki->tji',delta[:,:,1:],rest)
    for j,path in enumerate(paths):
        n += commit(path,raw[:,j],raw[:,j]+delta[:,j])
    action.update_tag()
    rig.update_tag()
    _expressions(body,player)
    shapes = _shapes(body,sc.objects.get('Sea bathing • '+str(k)),player)
    return n,shapes


def apply(sc):
    """Fit the opening deck action and return the keyed-channel counts."""
    keys = {k:_perform(sc,k) for k in SUBJECTS}
    print('First plunge on the sun deck',keys,flush=True)
    return keys
