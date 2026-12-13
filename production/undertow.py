"""Five bathers at the plunge during the underwater camera move.

Build-time only. All times are on the 24 fps tour, lengths in metres unless
indicated otherwise, angles in degrees. Local axes point left, back and up.
Only the middle of the shot is replaced, leaving an original control and
the original interpolation on either side of the splice.
"""
import numpy as np

from slowpull import X, Y, Z, basis, inverse, matrix, move, quaternion, unit, xyz
from toboggan import _BONES, _rows, _through

LABEL = 'Below the board • treading water'
NAMES = {k: f'Treading water  ·  {k}' for k in (243, 244, 245, 246, 247)}
FIRST, LAST = 433., 503.
OPEN, CLOSE = 432.5, 504.5


def _ease(f, a, b):
    x = np.clip((f-a)/(b-a), 0., 1.)
    return x**3*(10. + x*(-15. + 6.*x))


def _window(f, a, b):
    return _ease(f, FIRST, a)*_ease(f, LAST, b)


def _path(f, marks, width=.78):
    # Round changes of acceleration over a fraction of a beat.
    return sum(w*_through(f+i*width, marks)
               for w, i in ((1,-2),(4,-1),(6,0),(4,1),(1,2)))/16.


def _limit(x, a, b, radius):
    return x+radius*(np.logaddexp((a-x)/radius, 0.)-np.logaddexp((x-b)/radius, 0.))


def _part(r, amount):
    q = quaternion(r)
    q *= np.where(q[:, :1] < 0., -1., 1.)
    a = np.arccos(np.clip(q[:, :1], -1., 1.))
    u = amount*np.sinc(amount*a/np.pi)/np.sinc(a/np.pi)
    return matrix(np.column_stack([np.cos(amount*a), u*q[:, 1:]]))


def _join(old, target, w):
    # The source track interpolates the unnormalised quaternion components.
    # Retain both its length and its orientation at the ends of the change.
    q = quaternion(target)
    q *= np.where(np.sum(q*old, axis=-1, keepdims=True) < 0., -1., 1.)
    w = np.asarray(w)[..., None]
    size = np.linalg.norm(old, axis=-1, keepdims=True)
    result = unit((1.-w)*old+w*size*q)*size
    return np.where(w > 0., result, old)


# Hip mark, pelvis yaw/pitch/bank, chest yaw/pitch/bank, head bearing,
# chin lift, ear tilt, mouth height in cm. The nearer man lets one shoulder
# sink and turns towards his companion before the push with both feet.
# She is already coming up as he gathers for that kick.
_BALANCE = {
    246: [
        (430,14.163,48.161, 96,13, 1,  91,  4,  3, 70, 2, 3, 5.2),
        (439,14.198,48.083, 89,10,-3,  84,  2, -6, 80, 2,-2, 8.6),
        (446,14.195,48.072, 84, 7,-6,  90, -3,-10, 98, 1,-5, 5.2),
        (454,14.201,48.106, 92,11,-3, 102,  3,  0,108, 0,-1,10.5),
        (461,14.303,48.160,106,-2, 5, 111,-12,  9,112,-1, 6, 6.4),
        (467,14.326,48.178,113,-5, 6, 110,-14,  6,109, 2, 3, 5.7),
        (474,14.217,48.155,115, 8, 2, 104,  1, -3,106, 5, 1,12.8),
        (480,14.152,48.111,108,16,-6,  97,  8, -8,100, 1,-4, 7.7),
        (487,14.181,48.069, 94,20,-5,  87, 10, -5, 77,-2,-2, 6.4),
        (495,14.234,48.087, 84,15, 2,  79,  7,  4, 73, 5, 4,10.5),
        (504,14.210,48.146, 87,10, 4,  82,  3,  7, 75,10, 3, 3.7),
    ],
    245: [
        (430,15.883,48.669,-55,12, 2,-53, 4, 2,-39, 3, 0, 4.5),
        (442,15.791,48.731,-59,14,-3,-54, 6,-6,-61, 2,-2,11.2),
        (450,15.816,48.740,-62,17,-1,-66, 9, 2,-76, 1, 4, 7.7),
        (457,15.788,48.627,-56,-1, 5,-62,-8, 5,-77, 0, 3, 4.8),
        (464,15.807,48.605,-43,-5, 1,-52,-9,-6,-73, 4,-4,11.8),
        (470,15.886,48.635,-39,11,-6,-48, 5,-8,-67, 3,-5, 8.3),
        (477,15.903,48.692,-44,19,-1,-59,10, 2,-68, 0, 3, 5.2),
        (484,15.834,48.682,-56,18, 6,-72, 8, 9,-80, 3, 5,10.9),
        (490,15.764,48.702,-66,11, 2,-73, 3, 4,-82, 5, 1, 8.7),
        (497,15.796,48.666,-70,13,-4,-69, 5,-4,-75, 2,-2, 5.8),
        (505,15.808,48.658,-65,16, 4,-68,10, 6,-69, 1, 3, 9.8),
    ],
}

# A second pair further back and a lone swimmer by the right edge.
# The leading arm, recovery time and rate of kicking are independent.
# x, y, heading, beginning bearing of gaze, arm and kick
# periods (in frames), phase at the splash, preferred height, effort.
_FLOAT = {
    243: (19.485,52.542,-46,-11,32.6, 24.0, .72, 7.1,.82),
    244: (18.293,51.613,122, 15,39.4, 27.9,2.45, 7.8,.73),
    247: (18.840,46.148,-56, 11,27.8, 31.5,4.30, 8.1,.93),
}


def _rhythm(k, f):
    *_, arm, foot, start, _, _ = _FLOAT[k]
    t = f-445.
    a = start+2.*np.pi*t/arm+.19*np.sin(.185*t-.45*start)
    b = -.74*start+2.*np.pi*t/foot+.16*np.sin(.139*t+start)
    return a, b


def _trunk(k, f):
    if k in _BALANCE:
        p = _path(f, _BALANCE[k], 1.64)
        # Drift apart by a handspan as the wake passes. A clear interval
        # between their palms and feet makes both strokes legible.
        drift = _ease(f,438.,457.)*_ease(f,500.,479.)
        p[0] += (.112 if k == 245 else -.094)*drift
        p[1] += (-.033 if k == 245 else .028)*drift
        return p
    x, y, bearing, look, _, _, phase, free, strength = _FLOAT[k]
    a, b = _rhythm(k,f)
    t = f-447.
    turn = np.sin(t*.076+phase)
    load = np.sin(a+.54)
    x += .038*np.sin(.83*a) + .019*turn
    y -= .051*np.cos(.85*a) - .026*turn
    hip = bearing + 6.*turn - 4.*np.sin(b)
    fore = 11.+5.8*np.cos(b-.68)+3.*turn
    side = 4.4*np.sin(b-.3)-1.7*load
    yaw = bearing + 13.*turn + 5.8*np.cos(a+.4)
    lean = 1.5 + 6.2*np.cos(b-.76) + 2.8*np.sin(a)
    tilt = 6.*np.sin(b-.67)-3.7*load
    head = bearing + look + 15.*np.sin((t+4.5)*.076+phase)
    lift = 3.2 + 4.*np.cos(a-.6)
    chin = 2.4*np.cos(b) + 2.2*np.sin(a)
    height = free + strength*(2.97*np.sin(a+.54)+1.45*np.sin(2.*b-.28))
    return x,y,hip,fore,side,yaw,lean,tilt,head,lift,chin,height


def _balance(k, f, sk, rot):
    x,y,yaw,pitch,roll,turn,lean,bank,look,lift,cant,rise = _trunk(k, f)
    hips = Z(yaw) @ X(pitch) @ Y(roll)
    chest = Z(turn) @ X(lean) @ Y(bank)
    head = Z(look) @ X(-lift) @ Y(cant)
    waist = inverse(hips) @ chest
    neck = inverse(chest) @ head
    for j, amount in ((1,.39),(2,.35),(3,.26)):
        rot[:,j] = _part(waist, amount)
    rot[:,4] = _part(neck, .44)
    rot[:,5] = _part(neck, .56)
    # Fix the waterline at the moving mouth. Preserve the original blink,
    # lips and other small facial motions.
    r = hips
    p = np.zeros((len(f),3))
    for j in range(1,6):
        p += move(r,sk[j,0]-sk[j-1,0])
        r = r @ rot[:,j]
        if j == 4:
            base = p.copy()
    mouth = p+move(head,np.array([0.,-.124,.013])*(sk[5,0,2]/.632))
    loc = xyz(x,y,rise*.01-mouth[:,2])
    angle = _FLOAT[k][2] if k in _FLOAT else (98. if k == 246 else -57.)
    return loc,hips,chest,Z(.51*turn+.49*angle),loc+base


# The man at the left uses one broad breast kick. One heel gathers first
# and the other travels farther on the way down. After that push his knees
# alternate as he turns back. Hip flexion, knee bend, opening, outward
# rotation, ankle point, foot angle and bank of the sole.
_BEAT = {
    1: [
        (431,55, 91,14,17, 16, 4, 0), (438,37, 63,20,15, 10,10,-3),
        (445,29, 42,23, 9, 24, 9, 4), (451.5,44, 75,20,18, 16,14, 3),
        (457.75,69,109,23,19,  4,15,-3), (461.75,62,108,29,13,-11,22,-7),
        (467.75,34, 58,31, 2,  5,15,-3), (473.75,19, 27,10, 5, 31, 2, 6),
        (476,17, 31,11, 8, 29, 0, 4), (483,41, 82,18,13,  5,14,-2),
        (490,57, 90,23,20, -4,18,-5), (496,44, 55,26, 7, 17,12, 1),
        (504,43, 92,16,15, 19, 0, 0),
    ],
    -1: [
        (429,25, 57,20,14, 15, 2, 1), (436,42, 90,17,15,  7,12, 4),
        (441.25,57, 96,22,22, -6,16,-3), (447.25,32, 41,27, 8, 18,13,-4),
        (451,28, 36,20, 9, 25, 4, 3), (457.25,62, 95,22,16, 19,11,-2),
        (461.5,68,110,28,17,-11,22,-7), (467.25,34, 51,30, 5,  7,17,-4),
        (472.5,17, 24,11, 7, 31, 0, 6), (475.5,25, 49,10, 9, 20, 1, 2),
        (482,27, 44,21, 7, 17,10,-2), (491,34, 81,18,14,  3,18,-3),
        (496,58,103,23,23, -7,16,-4), (505,35, 47,18,14, 19, 0, 0),
    ],
}


def _alternate(k, f, s):
    # The heels trace opposite ovals. Flex the ankle in the returning
    # half of the stroke and extend it late, after the shin sweeps out.
    if k == 245:
        angle,lag,strength,rest = _path(f,[
            (421,-227,167,.75,0.),(438, -8,187,.86,0.),
            (451, 153,195,.76,.2),(462,357,175,.98,0.),
            (473, 489,188,.93,.1),(485,673,198,.82,0.),
            (497, 819,172,.75,.3),(516,1051,185,.7,0.)],1.2)
        b = np.deg2rad(angle+(lag if s<0 else 0.))
        bias = 4.8*np.sin((f-447.)*.15+.45*s)
    else:
        a,b = _rhythm(k,f)
        strength = _FLOAT[k][-1]*(.95+.14*np.cos(a+s))
        b = b + (np.pi+.31*np.cos(a-.67) if s<0 else 0.)
        bias = 5.*np.cos(a*.83+s)
        rest = .31*np.sin(a*.5+.7)**2
    arc = {243:1.29,244:1.18}.get(k,1.)
    fan_arc = {243:15.6,244:14.2}.get(k,9.)
    flex = 46. + bias + 18.*arc*strength*np.cos(b) - 18.*rest
    knee = 73. + bias + 33.*arc*strength*np.cos(b-.75) - 28.*rest
    fan = 20. + fan_arc*strength*np.sin(b-.23) - 9.*rest
    twist = 12. + 9.*strength*np.cos(b+.14)
    point = 12. - 20.*strength*np.cos(b-1.96+.12*s)
    toe = 11. + 8.*strength*np.sin(b-2.14+.09*s)
    bank = -1. - 6.*strength*np.sin(b+.86)
    return flex,knee,fan,twist,point,toe,bank


def _leg(k,f,s,sk,rot):
    j = 10 if s == 1 else 17
    u,v = sk[j:j+2,1]-sk[j:j+2,0]
    A = basis(u,[0.,-1.,0.]).T
    B = basis(v,[0.,-1.,0.]).T
    if k == 246:
        angles = _path(f,_BEAT[s],1.33)
    else:
        angles = _alternate(k,f,s)
    flex,knee,fan,twist,point,toe,bank = angles
    rot[:,j] = Y(-s*fan) @ X(-flex) @ Z(s*twist) @ A
    rot[:,j+1] = A.T @ X(knee) @ B
    rot[:,j+2] = B.T @ Z(s*toe) @ X(point) @ Y(s*bank)


# Lateral and forward distances in centimetres on a 50 cm arm, wrist
# height below the surface, elbow angle below the horizontal sweep plane,
# roll of the palm's leading edge, fingertip pitch, outward deviation.
_SCULL = {
    (246,1): [
        (429,22,21,-26,34,-24,-21, 7), (438, 3,33,-22,48,-18,-15, 1),
        (443, 7,36,-12,47, 19, -7,-9), (449,29,27,-14,37, 29,-10,-9),
        (453,36,14,-21,25, 10,-14,-3), (458,24,19,-27,38,-21,-15,11),
        (463, 4,31,-19,55,-30, -8,14), (467, 6,37,-12,43,  7, -6,-2),
        (473,31,27,-23,31, 29,-15,-9), (478,38,12,-18,26, -4,-25, 5),
        (484,19,29,-12,43,-29, -9,12), (490, 2,36,-23,56,-12,-17, 8),
        (496,21,27,-32,42, 28,-26,-6), (505,33,11,-27,27,  9,-20, 3),
    ],
    (246,-1): [
        (430,24,19,-26,30,-21,-18,12), (439, 9,32,-31,44,  4,-12,-2),
        (445,26,21,-27,34, 29,-16,-8), (450,34,13,-14,29,  8, -5, 0),
        (455,19,26,-15,38,-30, -3, 9), (459, 7,32,-21,49,-25, -5, 8),
        (463, 9,23,-35,51, 19,-11,-8), (467,28,14,-40,36, 31,-18,-9),
        (472,37,11,-29,24, 12,-13, 3), (479,25,24,-18,31,-27, -6,10),
        (485, 5,33,-25,53,-20,-10, 8), (490,11,29,-28,49, 21,-20,-7),
        (496,32,18,-18,35, 28,-11,-6), (504,31,16,-26,35,  1,-21, 3),
    ],
    (245,1): [
        (430,20,24,-22,33,-28,-10, 8), (439, 5,32,-27,47, -4,-20, 5),
        (444,18,29,-31,41, 25,-23,-8), (451,37,13,-17,25, 12,-14, 2),
        (457,25,26,-11,38,-26, -8, 9), (461, 5,34,-24,39,-23,-16, 8),
        (466,19,29,-32,33, 17,-22,-5), (471.5,39,16,-19,31, 24,-11,-7),
        (478,32,21,-12,31,-17,-11, 4), (484, 7,35,-19,44,-29,-11,11),
        (489, 2,26,-27,57,  5,-24,-4), (494,21,23,-31,45, 24,-29,-9),
        (502,34,14,-23,28,  7,-14, 5),
    ],
    (245,-1): [
        (431,28,16,-25,33,-18,-19, 8), (439,10,30,-16,44,-27,-13,12),
        (444, 3,32,-22,56,  3,-17,-2), (449,22,22,-28,45, 27,-26,-7),
        (454,37,12,-20,31, 13,-14,-8), (459,26,25,-11,28,-21, -7, 8),
        (464, 9,32,-14,49,-32, -6,12), (469, 2,31,-23,57, -8,-19, 6),
        (475,23,27,-29,44, 27,-21,-8), (481,38,14,-21,32, 10,-11,-4),
        (486,26,19,-14,34,-17,-10, 7), (493, 7,32,-12,50,-25, -8,12),
        (498, 6,35,-25,56,  9,-14,-3), (505,25,23,-25,37, 24,-20,-7),
    ],
}


def _sweep(k,f,s):
    if k in _BALANCE:
        return _path(f,_SCULL[k,s],1.51)
    a,b = _rhythm(k,f)
    u = a+s*{243:.47,244:-.92,247:.35}[k]+.23*np.sin(b-.8*s)
    gain = _FLOAT[k][-1]
    q,r = np.sin(u),np.cos(u)
    side = 19.+gain*14.4*q
    fore = 24.3-gain*9.6*q+3.4*r
    z = -20.2+6.7*np.sin(2.*u-.38)+3.2*np.sin(b+.72*s)
    down = 42.-14.*q+4.*np.sin(b)
    edge = 26.*r-3.*np.cos(a)
    pitch = -10.+8.*np.sin(2.*u-.58)-2.*q
    bend = -9.*r+1.8*np.cos(2.*b)
    if k==243 and s<0:
        dip = _ease(f,441.,455.)*_ease(f,475.,464.)
        z -= 15.6*dip
        fore -= 3.*dip
        pitch -= 4.*dip
    if k==244 and s<0:
        skim = _ease(f,444.,452.)*_ease(f,465.,457.)
        z += 7.7*skim
        fore += 2.6*skim
    return side,fore,z,down,edge,pitch,bend


def _palm(s):
    # Axes from the fitted middle finger and palmar plane, expressed
    # in the common hand rest frame (independent of wrist roll).
    finger = unit(np.array([-.25*s,-.108,-.962]))
    across = unit(np.cross([-.916*s,.345,.201],finger))
    return np.column_stack([finger,across,np.cross(finger,across)])


def _arm(k,f,s,sk,rot,chest,flat,neck,notes):
    j = 7 if s == 1 else 14
    out,ahead,z,drop,edge,pitch,yaw = _sweep(k,f,s)
    u,v,h = sk[j:j+3,1]-sk[j:j+3,0]
    a, b = np.linalg.norm(u),np.linalg.norm(v)
    A = basis(u,v).T
    B = X(np.rad2deg(np.arccos(unit(u) @ unit(v)))) @ A
    H = basis(h,-A[1]).T
    # A stroke starts at the collar. Protract on extension and roll
    # back on the deeper part of the scoop.
    lift = 2.5+.20*(z+19.)+.117*(out-15.)
    reach = 1.6+.45*(ahead-17.)
    rot[:,j-1] = Z(-s*reach) @ Y(-s*lift)
    start = chest @ rot[:,j-1]
    shoulder = (neck+move(chest,sk[j-1,0]-sk[4,0])
                +move(start,sk[j,0]-sk[j-1,0]))
    ray = move(flat,xyz(s*out*(a+b)/50.,-ahead*(a+b)/50.,z*.01-shoulder[:,2]))
    length = np.linalg.norm(ray,axis=1)
    reach = _limit(length,.19,(a+b)*.986,.006)
    axis = unit(ray)
    right = move(flat,unit(xyz(s*ahead,out,0.)))
    down = unit(axis*axis[:,2:]-[0.,0.,1.])
    alpha = np.deg2rad(drop)[:,None]
    pole = right*np.cos(alpha)+down*np.sin(alpha)
    x = ((a*a-b*b+reach*reach)/(2.*reach))[:,None]
    upper = axis*x+pole*np.sqrt(a*a-x*x)
    lower = axis*reach[:,None]-upper
    U = basis(upper,lower)
    L = basis(lower,-upper)
    # The palm changes edge in the water first, before the elbow reverses.
    # Separate forearm rotation from wrist flexion and side deviation.
    line = move(Z(s*yaw),unit(lower*[1.,1.,0.]))
    tilt = np.deg2rad(pitch)[:,None]
    finger = line*np.cos(tilt)+np.array([0.,0.,1.])*np.sin(tilt)
    n = unit(finger*finger[:,2:]-[0.,0.,1.])
    beta = np.deg2rad(s*edge)[:,None]
    palm = n*np.cos(beta)+np.cross(finger,n)*np.sin(beta)
    target = np.stack([finger,np.cross(palm,finger),palm],axis=-1)
    hand = inverse(L) @ target @ _palm(s).T
    roll = s*np.rad2deg(np.arctan2(hand[:,1,0],hand[:,0,0]))
    roll = (roll+211.)%360.-211.
    flex = -s*np.rad2deg(np.arcsin(hand[:,2,0].clip(-1.,1.)))
    dev = np.rad2deg(np.arctan2(hand[:,2,1],hand[:,2,2]))
    twist = _limit(roll,-88.,72.,3.)
    curl = _limit(flex,-33.,42.,3.)
    side = _limit(dev,-19.,23.,2.5)
    forearm = L @ Z(s*.54*twist) @ B
    palm = L @ Z(s*twist) @ Y(s*curl) @ X(side) @ H
    rot[:,j] = inverse(start) @ U @ A
    rot[:,j+1] = A.T @ inverse(U) @ forearm
    rot[:,j+2] = inverse(forearm) @ palm
    if notes is not None:
        notes[s] = dict(reach=reach,request=length,roll=roll,flex=flex,dev=dev,
                        twist=twist,curl=curl,side=side,shoulder=shoulder,
                        lower=lower,upper=upper,axis=finger,normal=target[:,:,2])


def _animate(k,f,sk,loc,root,local,notes=None):
    assert np.max(np.abs(local[:,0]-[1.,0.,0.,0.])) < 1.e-6
    target = matrix(local)
    position,hip,chest,heading,neck = _balance(k,f,sk,target)
    for s in (1,-1):
        _arm(k,f,s,sk,target,chest,heading,neck,notes)
        _leg(k,f,s,sk,target)
    end = 471. if k == 247 else 486.
    weight = _window(f,449. if k in _BALANCE else 453.,end)
    q = local.copy()
    q[:,1:20] = _join(local[:,1:20],target[:,1:20],weight[:,None])
    if k in _BALANCE:
        # One last short scull takes them back to the original stroke.
        # Her hand stays deep as his skims above it in the camera view.
        if k == 245:
            j,start,peak,turn = 7,490.,496.75,Y(8.) @ X(3.5)
        else:
            j,start,peak,turn = 14,491.75,498.,Y(7.) @ X(-7.)
        sweep = _ease(f,start,peak)*_ease(f,LAST,peak)
        q[:,j] = _join(q[:,j],turn @ matrix(q[:,j]),sweep)
    p = loc+(position-loc)*weight[:,None]
    if k in (243,244):
        # Allow the two men to drift apart as the wake passes.
        slip = _window(f,466.5,469.5)
        p[:,0] += (.255 if k==243 else -.099)*slip
        p[:,1] += (-.180 if k==243 else .069)*slip
    return p,_join(root,hip,weight),q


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
    _,_,depth,_,edge,_,_ = _sweep(k,f-1.15,s)
    cup = .18+.61*np.exp(-(edge/19.)**2)+.11*_ease(depth,-12.,-29.)
    gate = _window(f,441.,494.)
    side = ' L' if s>0 else ' R'
    for label,u,level in (('Catch',gate*(1.-cup),-.17),('Relax',gate*cup,.30)):
        delta = (_cup(q,s,level)-q) @ axis.T*(size*gain[:,None])
        yield label+side,sel,delta,u


def _weights(obj):
    """Read both sides of each hinge, on the skin and on the surface detail."""
    used = (7,8,9,10,11,14,15,16,17,18)
    groups = {g.index:j for j in used if (g:=obj.vertex_groups.get(_BONES[j]))}
    w = np.zeros((len(obj.data.vertices),19))
    for v in obj.data.vertices:
        for link in v.groups:
            j = groups.get(link.group)
            if j is not None:
                w[v.index,j] = link.weight
    return w


def _hinge(k,j,sk,q,v,w,body):
    # At a deep bend, the two surfaces on the inside of the joint would
    # double back through one another under pure dual-quaternion skinning.
    # Slide tissue away from the crease on both sides of the blend and
    # flatten the inside a little, letting the sides take up the fullness.
    arm = j in (7,14)
    cuff = k==245 and not arm
    a,b = sk[j:j+2,1]-sk[j:j+2,0]
    bend = move(matrix(q[:,j+1]),unit(b))
    angle = np.rad2deg(np.arccos((bend@unit(a)).clip(-1.,1.)))
    along = unit(unit(a)+unit(b))
    front = b if arm else np.array([0.,1.,0.])
    inner = unit(front-along*(along@front))
    axis = np.column_stack([along,inner,np.cross(along,inner)])
    support = w[:,j]+w[:,j+1]
    use = support>.14
    if cuff and body:
        use[19811:] = False
    selected = np.flatnonzero(use)
    lower = w[use,j+1]/support[use]
    scale = np.linalg.norm(a)/(.30 if arm else .435)
    local = (v[use]-sk[j+1,0]) @ axis
    t,r,s = (local/scale).T
    cover = _ease(support[use],.14,.82)
    if arm:
        amount = _ease(angle,49.,109.)
        pressure = cover*_ease(abs(t),.157,.057)*_ease(r,-.013,.045)
        stretch,depth,width = .028,.008,.03
    else:
        amount = _ease(angle,12.,100.) if cuff else _ease(angle,61.,109.)
        pressure = cover*_ease(abs(t),.198,.096)*_ease(r,-.013,.051)
        stretch,depth,width = (.044,.017,.04) if cuff else (.024,.007,.03)
    d = xyz(stretch*(lower-.5),-depth,width*s)*(scale*pressure[:,None])
    if cuff and body:
        # Gather the back of the bloomer cuff above the stocking as
        # the heel comes up. Carry its narrow trim with the fold.
        material = selected>=12591
        high = _ease(local[:,1],-.003,.063)*cover
        d[:,0] -= .018*high*_ease(local[:,0],-.150,-.025)*material
        d[:,1] -= .011*high*_ease(local[:,0],.167,.064)*~material
    label = ('Elbow' if arm else 'Knee')+(' L' if j<13 else ' R')
    return label,selected,d@axis.T,amount


def _sleeves(v,w,body):
    # Give the puff sleeves a little space under each arm, without
    # moving the neck, the cuffs or the waist.
    x,y,z = v.T
    use = (abs(x)>.053)&(z>.235)&(z<.555)
    ix = np.flatnonzero(use)
    side = np.sign(x[use])
    upper = np.where(side>0.,w[use,7],w[use,14])
    seam = np.exp(-((abs(x[use])-.171)/.061)**2-((z[use]-.395)/.061)**2
                  -((y[use]+.022)/.124)**2)
    seam *= _ease(abs(x[use]),.053,.099)*_ease(abs(z[use]-.395),.159,.115)
    width = (upper-.42)*seam
    drape = seam*(ix>=12591) if body else 0.
    return ix,xyz(.044*side*width,0.,-.015*width-.007*drape)


def _relief(k,sk,q,f,v,w,body):
    gate = _ease(f,OPEN,FIRST)*_ease(f,CLOSE,504.)
    for j in (7,14,10,17):
        label,where,d,u = _hinge(k,j,sk,q,v,w,body)
        yield label,where,d,u*gate
    if k==245:
        where,d = _sleeves(v,w,body)
        yield 'Puff sleeves',where,d,gate
        return
    # A gather above each thigh shortens the front of the knitted suit.
    # The two heels come in closest during the double kick.
    x,y,z = v.T
    use = (abs(x)<.285)&(y<-.020)&(z>-.205)&(z<.183)
    lo = _ease(z[use],-.205,-.090)
    hi = _ease(z[use],.183,.055)
    front = _ease(-y[use],.020,.139)*lo*hi
    thigh = w[use,10]+w[use,17]
    give = xyz(0.,.021,.079*(.64-thigh))*front[:,None]
    for j,s in ((10,1),(17,-1)):
        ray = move(matrix(q[:,j]),unit(sk[j,1]-sk[j,0]))
        flex = np.rad2deg(np.arctan2(-ray[:,1],-ray[:,2]))
        amount = _ease(flex,24.,65.)*(1. if k==246 else .72)
        side = _ease(s*x[use],-.08,.08)
        yield 'Jersey'+(' L' if s>0 else ' R'),use,give*side[:,None],amount*gate


def _skirt(f,v):
    # The braided welt and all three rows below the skirt have independent
    # islands but share the displacement. Stop under the waist belt.
    assert len(v) == 23641
    cloth = slice(19811,22395)
    x,y,z = v[cloth].T
    y = y+.023
    outward = unit(xyz(.45*x,y,0.))
    t = np.arctan2(x,-y)
    front = _ease(y,.081,-.123)
    rear = _ease(y,-.074,.114)
    hem = _ease(z,.038,-.330)
    hip = _ease(z,.084,-.012)*_ease(z,-.249,-.074)*front
    hip *= _ease(abs(x),.022,.083)
    ripple = np.sin(5.*t+.74)+.47*np.sin(9.*t-1.12)
    # Release the part of the welt caught on the raised calf first.
    gate = (.78+.22*_ease(f,OPEN,437.))*_ease(f,OPEN,FIRST)*_ease(f,CLOSE,500.)
    open_up = .025*hip+hem*(.024+.004*ripple)
    lift = hem*(.037+.034*rear+.004*ripple)
    yield 'Floating hem',cloth,outward*open_up[:,None]+xyz(0.,0.,lift),gate
    # Let one knee brush the front, then let the eddy roll around the
    # rim as the other leg comes through. The hem responds a beat late.
    flex,_,fan,*_ = _alternate(245,f-2.2,1)
    drive = np.tanh((flex-44.)/18.)*gate
    wave = np.tanh((fan-18.)/8.)*gate
    left = np.sin(t)
    d = xyz(.011*hem,-.006*left*hem,hem*left*(.013+.006*front))
    yield 'Passing knee',cloth,d,drive
    lag = .044*hem
    d = xyz(-lag*y,lag*x,.005*hem*np.sin(5.*t-1.5))
    yield 'Turning hem',cloth,d,wave


def _name(k):
    return f'Sculling • {k}'


def _objects(sc,k):
    body = sc.objects[NAMES[k]]
    if k in (245,246,247):
        return (body,sc.objects[f'Sea bathing • {k}'])
    return (body,)


def _detail(sc,k,sk,q):
    """Share the controls on the skin and on its bound beads of water."""
    import perch as P
    import shorecrowd as D
    frames = np.arange(OPEN,CLOSE+.125,.25)
    objects = _objects(sc,k)
    controls = {}
    for i,obj in enumerate(objects):
        assert obj.data.users==1
        v = P._coords(obj)
        w = _weights(obj)
        fields = []
        for s,j in ((1,9),(-1,16)):
            fields.extend(_hands(k,frames,sk,v,w[:,j],s))
        fields.extend(_relief(k,sk,q,frames,v,w,i==0))
        if k==245 and i==0:
            fields.extend(_skirt(frames,v))
        for label,area,d,u in fields:
            label = 'Scull • '+label
            assert np.isfinite(d).all()
            delta = np.zeros_like(v)
            delta[area] = d
            P._attr(obj,label,delta)
            if i:
                assert np.array_equal(u,controls[label])
            else:
                controls[label] = u
        obj.data.update()
    tree = P._geo(_name(k))
    offsets = []
    for i,(label,u) in enumerate(controls.items()):
        y = 180-365*i
        a = P._named(tree,(-855,y),label)
        b = D._track(tree,label,(-855,y-200),frames,u)
        offsets.append(P._vec(tree,(-600,y),'SCALE',a,b))
    x = -360
    while len(offsets)>1:
        offsets = [(P._vec(tree,(x,180-i*353),'ADD',a,offsets[i+1])
                    if i+1<len(offsets) else a) for i,a in enumerate(offsets) if i%2==0]
        x += 235
    # Bypass the fields outside this shot, including both shutter guards.
    feed = P._node(tree,'NodeGroupInput',(x-235,470)).outputs[0]
    frame = P._node(tree,'GeometryNodeInputSceneTime',(x-703,844)).outputs['Frame']
    after = P._math(tree,(x-479,1030),'GREATER_THAN',frame,OPEN)
    before = P._math(tree,(x-479,783),'LESS_THAN',frame,CLOSE)
    active = P._math(tree,(x-200,940),'MULTIPLY',after,before)
    place = P._node(tree,'GeometryNodeSetPosition',(x,226))
    P._wire(tree,place,'Geometry',feed)
    P._wire(tree,place,'Offset',offsets[0])
    switch = P._node(tree,'GeometryNodeSwitch',(x+242,560))
    switch.input_type = 'GEOMETRY'
    P._wire(tree,switch,'Switch',active)
    P._wire(tree,switch,'False',feed)
    P._wire(tree,switch,'True',place.outputs[0])
    out = P._node(tree,'NodeGroupOutput',(x+495,560))
    P._wire(tree,out,0,switch.outputs[0])
    tree.animation_data.action.name = tree.name
    for obj in objects:
        P._before_rig(obj,tree)


def _inspect(sc,k):
    objects = _objects(sc,k)
    tree = objects[0].modifiers[_name(k)].node_group
    assert all(link.is_valid for link in tree.links)
    fields = [n.label for n in tree.nodes if n.type=='VALUE']
    curves = tree.animation_data.action.fcurves
    assert len(curves)==len(fields)==(12 if k==245 else 10)
    timeline = np.arange(OPEN,CLOSE+.125,.25,dtype='f')
    for curve in curves:
        keys = _rows(curve)
        assert np.array_equal(keys[:,0],timeline) and np.isfinite(keys).all()
        assert not curve.modifiers and not curve.mute and curve.extrapolation=='CONSTANT'
        assert keys[0,1]==keys[-1,1]==0.
    for i,obj in enumerate(objects):
        mod = obj.modifiers[_name(k)]
        assert mod.node_group==tree
        stack = list(obj.modifiers)
        assert stack.index(mod)<next(j for j,m in enumerate(stack) if m.type=='ARMATURE')
        for label in fields:
            if i and label in ('Scull • Floating hem','Scull • Passing knee','Scull • Turning hem'):
                continue
            attr = obj.data.attributes[label]
            assert attr.domain=='POINT' and attr.data_type=='FLOAT_VECTOR'
            assert len(attr.data)==len(obj.data.vertices)
    return len(fields)


def _linear(curve, rows):
    import bpy
    rows = np.ascontiguousarray(rows,dtype='f')
    assert np.isfinite(rows).all() and np.min(np.diff(rows[:,0])) > .01
    keys = curve.keyframe_points
    mode = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    keys.clear()
    keys.add(len(rows))
    keys.foreach_set('co',rows.ravel())
    keys.foreach_set('interpolation',np.full(len(rows),mode,'i'))
    curve.update()
    assert np.array_equal(_rows(curve),rows)


def _boundary(action):
    """Digest the original knots through 433 and from 503 inclusive."""
    from hashlib import sha256
    check = sha256()
    for c in sorted(action.fcurves,key=lambda r:(r.data_path,r.array_index)):
        t = _rows(c)
        check.update(c.data_path.encode())
        check.update(bytes([c.array_index]))
        check.update(t[(t[:,0] <= FIRST) | (t[:,0] >= LAST)].tobytes())
    return check.hexdigest()


def _bake(k, rig):
    action = rig.animation_data.action
    assert rig.type == 'ARMATURE' and rig.rotation_mode == 'QUATERNION'
    assert not rig.parent and action.users == 1 and LABEL not in action
    frames = np.arange(OPEN,CLOSE+.125,.25)
    core = (frames>=FIRST)&(frames<=LAST)
    f = frames[core]
    by_path = {}
    for curve in action.fcurves:
        by_path.setdefault(curve.data_path,{})[curve.array_index] = curve

    def read(name, default):
        curves = by_path.get(name,{})
        assert not curves or len(curves)==len(default)
        cols = [np.interp(frames,*_rows(curves[i]).T) if curves else np.full(len(frames),x)
                for i,x in enumerate(default)]
        return np.column_stack(cols)

    def write(name, before, after):
        before,after = before[core],after[core]
        assert np.max(np.abs(after[[0,-1]]-before[[0,-1]])) < 1.e-9
        if after.shape[1] == 4:
            assert np.min(np.sum(after[1:]*after[:-1], axis=1)) > .985,(k,name)
        for j in range(after.shape[1]):
            new = np.column_stack([f,after[:,j]]).astype('f')
            curve = by_path.get(name,{}).get(j)
            if curve is not None:
                assert not curve.modifiers and curve.extrapolation=='CONSTANT'
                assert all(p.interpolation=='LINEAR' for p in curve.keyframe_points)
                rows = _rows(curve)
                first,last = np.searchsorted(rows[:,0],[FIRST,LAST])
                assert np.array_equal(rows[[first,last]],new[[0,-1]])
                # The whole unmodified interval, including both original
                # shutter guards, is copied without resampling.
                new = np.vstack([rows[:first+1],new[1:-1],rows[last:]])
            else:
                # Each ankle was a constant pose in this part of the cast.
                # Clamped extrapolation on both ends carries that pose.
                assert name in (names[12],names[19])
                assert np.ptp(before[:,j])==0.
                curve = action.fcurves.new(name,index=j)
            _linear(curve,new)
        return after.shape[1]

    poses = [rig.pose.bones[name] for name in _BONES]
    sk = np.array([[b.bone.head_local[:],b.bone.tail_local[:]] for b in poses])
    rest = np.array([np.asarray(b.bone.matrix_local.to_3x3()) for b in poses])
    names = [b.path_from_id('rotation_quaternion') for b in poses]
    raw = np.stack([read(name,b.rotation_quaternion) for name,b in zip(names,poses)],1)
    local = raw.copy()
    local[:,:,1:] = np.einsum('bij,tbj->tbi',rest,raw[:,:,1:])
    loc = read('location',rig.location)
    root = read('rotation_quaternion',rig.rotation_quaternion)
    p,r,q = _animate(k,frames,sk,loc,root,local)
    count = write('location',loc,p) + write('rotation_quaternion',root,r)
    delta = q-local
    delta[:,:,1:] = np.einsum('bji,tbj->tbi',rest,delta[:,:,1:])
    for j in range(1,20):
        count += write(names[j],raw[:,j],raw[:,j]+delta[:,j])
    action[LABEL] = _boundary(action)
    action.update_tag()
    rig.update_tag()
    return count,sk,q


def verify(sc):
    """Check the private actions and both sides of the splice after reload."""
    result = {}
    timeline = np.arange(FIRST,LAST+.125,.25,dtype='f')
    for k,name in NAMES.items():
        rig = sc.objects[name].parent
        action = rig.animation_data.action
        assert action.users == 1 and action[LABEL] == _boundary(action)
        paths = {'location':3,'rotation_quaternion':4}
        paths.update({rig.pose.bones[n].path_from_id('rotation_quaternion'):4 for n in _BONES[1:20]})
        touched = {}
        for c in action.fcurves:
            if c.data_path not in paths:
                continue
            keys = _rows(c)
            samples = keys[(keys[:,0]>=FIRST) & (keys[:,0]<=LAST)]
            assert np.array_equal(samples[:,0],timeline) and np.isfinite(samples).all()
            assert not c.modifiers and not c.mute and c.extrapolation=='CONSTANT'
            touched.setdefault(c.data_path,{})[c.array_index] = samples[:,1]
        for path,size in paths.items():
            q = np.column_stack([touched[path][j] for j in range(size)])
            if size == 4:
                assert np.min(np.sum(q[1:]*q[:-1],axis=1)) > .985
        result[k] = dict(channels=sum(paths.values()),samples=len(timeline),
                         controls=_inspect(sc,k))
    return result


def apply(sc):
    """Install a three-second passage on the existing swimmers' actions."""
    rigs = {k:sc.objects[n].parent for k,n in NAMES.items()}
    if any(LABEL in r.animation_data.action for r in rigs.values()):
        return verify(sc)
    for k,rig in rigs.items():
        count,sk,q = _bake(k,rig)
        assert count == 83
        _detail(sc,k,sk,q)
    return verify(sc)
