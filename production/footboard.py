"""Board eight. A swimmer looks for an all-clear, climbs the step and tests his footing.

This pass only touches the three performers on the north divider. Motion is
baked onto their original armatures. Hand pressure and hair are local mesh
fields, evaluated before skinning. No handlers, drivers or external cache.
"""
import numpy as np
import perch as P
from perch import (_x as X, _y as Y, _z as Z, _unit as unit, _norm as length,
                   _mv as move, _transpose as T, _dot as dot, _xyz as xyz,
                   _basis as basis, _path as path, _arc as arc, _pulse as pulse,
                   _ramp as ramp, _rotation as matrix)

SWIMMER, GUARD, WOMAN = 626, 627, 628
FIGURE = {626: 'Planks • hip  ·  626', 627: 'Life saver  ·  627',
          628: 'Planks • rail  ·  628'}
SCALE = {626: (.948, .979, .981), 627: (1.127, 1.104, 1.036), 628: (1., 1., 1.)}
DECK = {626: (1.230736, 1.229941), 627: (1.231103, 1.231534), 628: (1.229561, 1.231169)}
BOARD = 1.42450
BEAM = 35.621
RAIL = np.array((0., 77.812, 2.092))
MARK = 'Taking the board'
BEGIN = 952.
FINISH = 1440.


def _smooth_min(a, b, width):
    return np.minimum(a,b)-np.maximum(0.,width-abs(a-b))**2/(4.*width)


def _local(p, point):
    return move(T(p.root),point-p.loc)/p.scale


def _world(p, point):
    return p.loc+move(p.root,point*p.scale)


def _angles(direction):
    return np.stack(P._azimuth(direction),axis=1)


def _gaze_direction(yaw, elevation):
    return -(Z(yaw) @ X(-elevation))[...,1]


def _between(a, b, amount):
    return a+(b-a)*np.asarray(amount)[...,None]


def _widen(p):
    f = p.f
    t = ramp(f,954.,985.)
    p.scale = _between(p.scale,np.array(SCALE[p.k]),t)
    p.weight = ramp(f,957.,982.)


def _toes(p, j, v, weights):
    # A support function over the sole of the actual foot. When a heel
    # peels up, the point in contact migrates from the pad to the toes.
    q = v[weights[:,j]>.82]-p.sk[j,0]
    q = q[q[:,2]<-.035,1:]
    assert len(q)>5
    pitch = np.linspace(-14.,49.,253)
    theta = np.deg2rad(pitch)
    y = q[:,0,None]
    z = q[:,1,None]
    low = -(y*np.sin(theta)+z*np.cos(theta)).min(0)
    return pitch,low


def _foot(p, j, world_ankle, original, floor, steps, sole):
    # Step table: heel release, toe off, heel contact, sole contact.
    # The first two swings clear a full 194.5 mm step before travelling.
    f = p.f
    sx,sy,sz = p.scale.T
    zero = np.zeros_like(f)
    base = world_ankle[0]
    x,y,z = base[0]+zero,base[1]+zero,1.23+ramp(f,960.,982.)*(floor-1.23)
    yaw = np.rad2deg(np.arctan2(original[:,1,0],original[:,0,0]))
    angle, height, pivot = zero.copy(),zero.copy(),zero.copy()
    for a,b,c,d,tx,ty,turn,tip,heel,lift,riser in steps:
        u = np.clip((f-b)/(c-b),0.,1.)
        h = ramp(u,.048,.952)
        psi = path(f,[(a,0.),(b,tip),(b+.19*(c-b),tip+(4.2 if not riser else 2.8)),
                    (b+.68*(c-b),-.3*heel),(c,-heel),(d,0.)])[0]
        angle += psi
        # Control the arc by ankle support, rather than interpolating the
        # planted rotations and letting the foot dive through the tread.
        x += (tx-x)*h
        yaw += (turn-yaw)*h
        if riser:
            early = ramp(u,0.,.605 if riser==1 else .562)
            z += (BOARD-z)*early
            delay = .275 if riser==1 else .183
            y += (ty-y)*ramp(u,delay,.958) + (.012 if riser==1 else .005)*arc(u,0.,.225,.371,.757)
            height += lift*arc(u,0.,.469,.599,1.)
        else:
            y += (ty-y)*h
            height += lift*arc(u,0.,.54,.57,1.)
        # The pivot goes forward at toe off and back to the heel on landing.
        pivot += (-.180+.214*ramp(u,.28,.76))*arc(f,a-2.,a,d,d+2.)
    rad = np.deg2rad(angle)
    slide = pivot*(1.-np.cos(rad))-.068*np.sin(rad)
    R = Z(yaw) @ X(angle)
    z0 = base[2]-1.23
    support = np.interp(angle,*sole)
    z += sz*(z0+support-np.interp(0.,*sole))+height
    q = xyz(x,y,z)+move(Z(yaw),xyz(0.,slide*sy,0.))
    p.audit['foot '+str(j)] = q
    p.audit['pitch '+str(j)] = angle
    return q,R


# Heel rollout, toe off, heel strike, sole flat, ankle x, y, yaw,
# heel lift angle, landing angle, free clearance, step-up phase.
_STEPS = {
    12: [(1028.4,1031.3,1044.1,1046.,35.703,77.684,4.3,11.,5.,.054,1),
         (1060.,1063.5,1074.3,1076.8,35.706,76.812,3.3,24.,6.8,.037,0),
         (1089.,1092.6,1104.4,1106.7,35.723,75.944,4.8,21.,5.6,.041,0),
         (1119.,1123.3,1135.3,1137.3,35.745,75.659,7.8,13.,3.,.032,0)],
    19: [(1042.,1046.1,1059.5,1061.3,35.538,77.271,-3.8,29.,4.4,.077,2),
         (1074.,1077.4,1089.3,1091.5,35.536,76.371,-3.6,22.,5.8,.037,0),
         (1104.,1107.7,1119.4,1121.3,35.503,75.602,-6.1,18.,5.,.034,0)]}


def _sole_delta(p,j,points,weights,foot,shin):
    # Near toe-off a few vertices carry a small share of the shin. The
    # shin and foot share the ankle pivot, so their dual quaternion blend
    # is an ordinary normalized rotation around that common point.
    sole=points-p.sk[j,0]
    w=weights[:,j]
    use=(w>.82)&(sole[:,2]<-.035)
    lowest=np.full(len(p.f),np.inf)
    rigid=np.full(len(p.f),np.inf)
    for a in np.unique(w[use]):
        sample=sole[use&(w==a)]
        r=matrix(P._mix(P._q(shin),foot,a))
        lowest=np.minimum(lowest,np.min(r[:,2]@sample.T,axis=1))
        rigid=np.minimum(rigid,np.min(foot[:,2]@sample.T,axis=1))
    return (rigid-lowest)*p.weight


def _legs(p, v, weights, position, turn, pitch, bank, weight):
    f = p.f
    ankle = {}
    facing = {}
    for ix,j in enumerate((12,19)):
        old = p._loc+move(p.root,p.oldp[:,j]*p._scale)
        r = p.root@p.oldr[:,j]
        if p.k==SWIMMER:
            q,R = _foot(p,j,old,r,DECK[p.k][ix],_STEPS[j],_toes(p,j,v,weights))
        else:
            q,R = old.copy(),r
            q[:,2] = (1.23+(q[:,2]-1.23)*p.scale[:,2]+
                      (DECK[p.k][ix]-1.23)*ramp(f,961.,984.))
            p.audit['foot '+str(j)] = q
        ankle[j] = q
        facing[j] = T(p.root)@R
    p.loc = _between(p._loc,position,weight)
    p.set(0,Z(turn)@X(pitch)@Y(bank),weight)
    pelvis = matrix(p.q[:,0])
    # Keep a soft knee even over the lip of the board. This bound follows
    # the actual ankle, including the changing support point on the toes.
    z = p.loc[:,2].copy()
    for j in (10,17):
        hip = move(pelvis,p.sk[j,0])
        horizontal = (_local(p,ankle[j+2])-hip)[:,:2]
        radius = p.lengths[j]+p.lengths[j+1]-.0025
        reach = np.sqrt(np.maximum(0.,radius**2-dot(horizontal,horizontal)))
        ceiling = ankle[j+2][:,2]+(reach-hip[:,2])*p.scale[:,2]
        z = _smooth_min(z,ceiling,.010)
    p.audit['stoop'] = p.loc[:,2]-z
    p.loc[:,2] = z
    for j,s in ((10,1),(17,-1)):
        k = j+2
        hip = move(pelvis,p.sk[j,0])
        d = _local(p,ankle[k])-hip
        a,b = p.links[j:j+2]
        source = p.oldp[:,j+1]-p.oldp[:,j]
        prev = unit(source-unit(d)*dot(source,unit(d))[:,None])
        # Knees track over the second toe. A little pelvic yaw leads the
        # knee of the advancing leg, the planted knee lags behind it.
        lead = (.15 if p.k==SWIMMER else .09)*turn
        knee=s*2.7+lead
        if p.k==GUARD and s<0:
            knee-=3.65*arc(f,1032.,1039.,1043.,1050.)
        pole = -(Z(knee)@facing[k])[...,1]
        pole = _between(prev,pole,weight)
        u,w = P._hinge(*p.lengths[j:j+2],d,pole)
        below = p.oldp[:,j+2]-p.oldp[:,j+1]
        h0 = T(basis(source,-below))@p.oldr[:,j]
        k0 = T(basis(below,source))@p.oldr[:,j+1]
        twist=matrix(P._mix(P._q(k0),basis(b,a).T,weight))
        if p.k==SWIMMER:
            dz=_sole_delta(p,k,v,weights,facing[k],basis(w,u)@twist)
            d[:,2]+=dz
            ankle[k][:,2]+=dz*p.scale[:,2]
            u,w=P._hinge(*p.lengths[j:j+2],d,pole)
        upper = basis(u,-w)@matrix(P._mix(P._q(h0),basis(a,-b).T,weight))
        shin = basis(w,u)@twist
        p.set(j,T(pelvis)@upper)
        p.set(j+1,T(upper)@shin)
        p.set(j+2,T(shin)@facing[k])
        p.audit['knee '+str(k)] = np.rad2deg(np.arccos(np.clip(dot(unit(u),unit(w)),-1.,1.)))


def _breathe(p, rows, lag=1.3):
    # The ribs trail the lumbar turn. Shoulder rise is authored per side.
    for j,z,fold,side in ((1,.29,.41,.42),(2,.39,.36,.33),(3,.32,.23,.25)):
        h,a,b = path(p.f-(j-1)*lag*.5,rows)
        p.set(j,Z(z*h)@X(fold*a)@Y(side*b),p.weight)


def _walk(p, v, weights):
    f = p.f
    # x, y, pelvis height over the divider, twist, forward tilt, hip roll.
    # The brief step onto the left foot is higher than the following steps.
    x,y,h,z,a,b = path(f,[
        (958,35.55,78.14,.886,0.,1.,1.),
        (983,35.62,78.10,.877,7.3,2.,2.4),
        (1003,35.619,78.096,.879,9.4,2.1,2.9),
        (1015,35.598,78.111,.892,10.4,.3,1.4),
        (1022,35.553,78.118,.876,8.6,2.9,.5),
        (1028,35.492,78.107,.864,2.7,4.3,-2.4),
        (1034,35.451,78.073,.882,-1.8,3.9,-1.9),
        (1039,35.467,78.005,.883,-5.9,3.7,-4.1),
        (1044,35.539,77.931,.857,-7.,4.6,-3.6),
        (1047,35.608,77.858,.914,-2.8,5.5,-1.1),
        (1052,35.676,77.726,1.051,1.5,3.9,3.2),
        (1055,35.679,77.624,1.081,4.5,2.6,4.1),
        (1060,35.612,77.461,1.047,5.9,3.2,1.8),
        (1067.5,35.562,77.231,1.078,-.8,2.,-3.1),
        (1075,35.624,77.008,1.044,-6.4,2.7,-.7),
        (1082,35.675,76.789,1.079,1.,1.9,3.6),
        (1090,35.609,76.563,1.043,6.6,3.5,.6),
        (1097,35.568,76.346,1.075,-.4,2.8,-2.7),
        (1105,35.623,76.139,1.049,-5.1,2.6,-1.3),
        (1112,35.697,75.924,1.077,1.4,1.9,2.7),
        (1120,35.621,75.735,1.047,5.5,3.5,1.2),
        (1128,35.543,75.634,1.077,.1,1.8,-2.2),
        (1136,35.604,75.614,1.071,-3.2,2.2,-1.5),
        (1145,35.657,75.625,1.076,-1.,1.6,1.7),
        (1163,35.643,75.597,1.062,3.7,4.2,.5),
        (1181,35.583,75.608,1.071,6.3,2.4,-2.2),
        (1203,35.589,75.61,1.083,3.8,1.1,-1.6),
        (1224,35.63,75.596,1.062,.3,2.3,.6),
        (1243,35.659,75.606,1.073,-2.9,3.3,2.6),
        (1264,35.641,75.613,1.08,-4.6,1.9,.8),
        (1286,35.601,75.585,1.051,-2.4,4.1,-2.1),
        (1294,35.597,75.584,1.055,-.6,4.4,-1.7),
        (1315,35.62,75.616,1.081,1.3,1.7,1.1),
        (1342,35.65,75.622,1.071,3.7,2.6,1.8),
        (1363,35.639,75.597,1.063,.6,3.1,.7),
        (1385,35.607,75.598,1.078,-2.,1.6,-.9),
        (1407,35.61,75.611,1.069,-1.5,2.2,-1.7),
        (1423,35.622,75.607,1.082,.5,.8,.6),
        (1448,35.637,75.587,1.055,-2.1,3.4,1.1)])
    # Only the body above the deck scales. The riser height is fixed.
    h += .016*arc(f,1056.,1060.,1121.,1136.)
    height = 1.23+h*p.scale[:,2]+(BOARD-1.23)*(1.-p.scale[:,2])*ramp(f,1044.,1055.)
    _legs(p,v,weights,xyz(x,y,height),z,a,b,p.weight)
    _breathe(p,[
        (960,-9.,5.,-1.),(985,12.,6.,-4.),(1006,16.1,1.8,-1.1),
        (1014,21.,-3.5,-3.),(1019,22.1,-1.6,-5.4),
        (1025,14.5,2.6,-3.9),(1031,4.6,13.8,-1.8),(1036,10.9,11.9,.6),
        (1044,18.2,17.6,3.7),(1048,12.5,20.9,5.6),(1053,1.9,10.3,.8),
        (1060,-13.9,3.6,-4.3),(1068,2.2,3.7,1.7),(1075,13.9,4.6,4.6),
        (1082,-1.7,.1,-.4),(1090,-14.1,4.4,-4.1),(1097,-.2,4.2,-.9),
        (1105,10.7,6.8,4.),(1113,1.4,3.8,.2),(1120,-10.7,8.1,-3.8),
        (1129,.2,3.,-1.1),(1138,3.7,2.8,2.7),(1151,3.,6.,1.9),
        (1163,-3.3,15.5,-.5),(1185,21.,4.5,-3.8),(1201,14.,-3.4,2.6),
        (1221,-1.7,7.4,3.1),(1243,-7.,4.3,-3.8),(1264,-1.3,-3.2,-2.2),
        (1290,5.,17.5,5.3),(1319,-4.3,-5.4,-1.9),(1337,-6.,-1.,-3.),
        (1363,4.,8.2,-1.1),(1385,8.,2.6,1.7),(1408,3.1,5.4,-1.3),
        (1424,-1.9,-2.8,.4),(1444,3.9,11.1,-1.4)])


def _free(p, side, rows):
    """A loose arm in the shoulder and elbow's natural bend frame."""
    j = 7 if side==1 else 14
    a,b,c = P._neutral(p.links,j)
    f = p.f
    swing,reach,twist,flex,spin,wrist,dev,lift,lead = path(f,rows)
    if side==1:
        spread=path(f,[(952,3.),(992,1.3),(1016,0.),(1032,3.8),
                       (1044,0.),(1052,2.3),(1060,0.),(1150,0.),
                       (1170,4.2),(1195,0.),(1220,1.7),(1260,0.),
                       (1332,1.4),(1363,4.1),(1393,0.)])[0]
    else:
        spread=path(f,[(952,10.),(975,11.4),(989,13.4),(999,12.8),(1008,8.7),(1017,4.7),
                      (1025,6.1),(1033,2.1),(1044,0.),(1053,3.),
                      (1063,.4),(1111,0.),(1160,1.),(1181,6.6),(1192,8.2),
                      (1200,5.7),(1217,2.5),(1249,3.4),(1281,.2),
                      (1320,1.),(1350,5.5),(1368,5.7),(1396,5.9),
                      (1416,2.1),(1440,0.)])[0]
    reach+=spread
    dev+=.24*spread
    p.set(j-1,Z(-side*lead)@Y(-side*lift),p.weight)
    p.set(j,X(-swing)@Y(-side*reach)@Z(side*twist)@a,p.weight)
    early=(9.1 if side==1 else 8.4)*arc(f,952.,957.8,968.,980.)
    p.set(j,Y(-side*early)@matrix(p.q[:,j]))
    p.set(j+1,a.T@X(-flex)@Z(.61*side*spin)@b,p.weight)
    p.set(j+2,b.T@Z(.39*side*spin)@X(-wrist)@Y(side*dev)@c,p.weight)


def _balance(p):
    # Palm up to the guard, then allow the hand to fall past the outer
    # thigh. The opposite arm leads as the left knee clears the step.
    _free(p,1,[
        (962,-14,15,-13,52,4,-4,-5,1,3),
        (990,-9,13,-17,52,6,-1,-7,0,3),
        (1008,-9,13,-17,65,34,2,-9,1,4),
        (1015,-1,16,-7,82,59,5,-10,4,6),
        (1021,-3,17,-8,78,57,6,-8,3,6),
        (1027,-7,18,-8,59,28,3,-8,1,3),
        (1034,-15,16,-16,29,8,-3,-10,-2,0),
        (1043,-20,12,-22,20,-3,-4,-9,-2,-4),
        (1048,-17,14,-13,23,-5,4,-10,-2,-3),
        (1053,3,14,-12,27,2,3,-5,0,1),
        (1061,17,13,-17,29,9,1,-7,1,3),
        (1067,1,15,-8,23,4,-5,-11,2,0),
        (1076,-17,17,-15,18,-4,-7,-8,1,-4),
        (1082,-3,22,-7,26,-2,1,-7,1,1),
        (1090,14,20,-13,27,7,3,-8,3,4),
        (1097,-5,19,-12,24,5,-3,-11,2,0),
        (1106,-14,23,-19,14,-11,-3,-12,2,-2),
        (1112,-5,25,-14,18,-19,4,-7,4,0),
        (1122,11,33,-11,20,-28,3,-11,3,3),
        (1132,1,44,-10,17,-34,-3,-12,5,1),
        (1140,-7,42,-11,17,-45,-8,-12,3,0),
        (1153,-5,23,-7,13,-19,-3,-12,2,-1),
        (1169,-2,13,-16,22,8,3,-8,-2,1),
        (1188,-6,18,-15,54,25,7,-6,3,4),
        (1207,-8,15,-12,36,6,4,-11,2,4),
        (1228,-13,16,-16,19,4,-3,-11,1,-2),
        (1254,-6,18,-17,18,4,-5,-10,2,-2),
        (1278,2,34,-12,24,-37,-4,-9,4,3),
        (1293,14,47,2,25,-49,5,-11,7,4),
        (1304,9,49,-4,22,-54,2,-10,3,6),
        (1320,-11,35,-12,14,-35,-6,-10,2,2),
        (1336,-8,16,-10,23,0,4,-9,1,-2),
        (1361,-4,13,-23,27,11,8,-11,1,0),
        (1380,-5,20,-26,28,8,8,-14,2,3),
        (1403,-10,21,-18,18,5,-5,-11,-2,1),
        (1425,-2,31,-16,22,-31,0,-10,3,1),
        (1448,7,51,-3,18,-48,-4,-11,7,4)])
    _free(p,-1,[
        (962,-4,10,-11,18,-5,-4,-9,0,-3),
        (998,-9,10,-9,22,-4,-7,-10,-3,-4),
        (1014,-13,13,-8,29,1,-2,-7,-2,-4),
        (1022,-10,14,-12,25,1,4,-8,2,-2),
        (1030,-17,17,-17,18,-5,-3,-13,0,1),
        (1038,11,15,-14,32,6,6,-6,1,6),
        (1045,22,12,-25,51,14,1,-8,4,9),
        (1049,17,11,-24,44,9,3,-8,3,7),
        (1055,-12,16,-14,18,-5,-5,-12,0,-2),
        (1061,-22,15,-14,17,-9,-7,-12,0,-4),
        (1069,-1,12,-7,23,6,3,-8,1,1),
        (1076,13,11,-15,33,8,5,-9,2,4),
        (1084,-6,16,-7,24,4,-4,-9,1,-1),
        (1091,-21,16,-17,19,-9,-6,-12,-1,-4),
        (1098,0,18,-9,23,3,1,-10,2,1),
        (1106,14,20,-18,29,12,4,-8,3,5),
        (1114,-6,22,-14,19,-6,-5,-7,1,0),
        (1121,-19,29,-15,16,-21,-5,-11,0,-2),
        (1129,-8,26,-11,15,-29,1,-9,1,-1),
        (1138,14,32,-9,27,-32,2,-10,5,4),
        (1151,1,28,-13,22,-24,-3,-12,2,0),
        (1172,-6,17,-12,21,-6,-4,-9,-1,-2),
        (1187,-15,14,-17,19,2,-1,-12,-1,-3),
        (1203,-9,15,-23,29,5,4,-7,1,1),
        (1232,-6,14,-17,19,8,3,-9,1,1),
        (1251,-9,12,-16,25,-1,-4,-11,1,-2),
        (1273,9,19,-13,18,-6,4,-9,2,2),
        (1290,3,37,-8,20,-46,2,-12,4,3),
        (1306,-6,40,-16,19,-52,-6,-10,2,1),
        (1327,-1,17,-13,24,4,6,-9,2,3),
        (1350,-9,14,-19,24,2,4,-10,-1,-2),
        (1374,-11,17,-17,33,4,-1,-12,1,-1),
        (1399,-7,13,-21,22,-5,-5,-10,1,1),
        (1426,3,18,-9,28,-12,4,-9,2,2),
        (1448,13,42,0,20,-47,5,-11,5,6)])


# Grip position along the rail, wrist offsets from its axis, then the
# orientation of the middle finger, palm slope and outward roll in degrees.
_GRIPS = {
    (627,1):(37.627,.069,.067,6.5,18.,4.),
    (627,-1):(37.045,.067,.066,4.,17.,4.5),
    (628,1):(40.876,.057,.065,7.,20.,6.),
    (628,-1):(40.432,.057,.064,9.,18.5,4.)}


def _palm_axes(k,s):
    finger,normal = {
        627: ((.3026,-.6912,-.6562),(-.6876,.3185,-.6525)),
        628: ((.2818,-.6417,-.7133),(-.6986,.3724,-.6110)),
        626: ((.3032,-.6925,-.6546),(-.6875,.3168,-.6535))}[k]
    u = unit(np.array(finger)*(s,1.,1.))
    v = unit(np.cross(np.array(normal)*(s,1.,1.),u))
    return np.stack((u,v,np.cross(u,v)),axis=1)


def _orientation(s,sweep,tilt,roll):
    return (Z(-s*sweep) @ X(tilt) @ Y(s*roll) @
            np.array(((0.,-1.,0.),(-1.,0.,0.),(0.,0.,-1.))))


def _brace(p,s,*,gesture=None,protract=7.,rest=42.,pole=.68):
    # Choose clavicle elevation for the bend at the loaded elbow. The
    # wrist stays fixed in world space even when the chest twists away.
    f = p.f
    j = 7 if s==1 else 14
    axes = _palm_axes(p.k,s)
    x,y,z,sweep,tilt,roll = _GRIPS[p.k,s]
    goal = RAIL+np.array((x,y,z))+np.zeros_like(p.loc)
    hand = _orientation(s,sweep,tilt,roll)@axes.T
    if gesture is not None:
        dx,dy,dz,h,a,b = path(f,gesture)
        goal += xyz(dx,dy,dz)*.001
        hand = _orientation(s,sweep+h,tilt+a,roll+b)@axes.T
    # Clear the cylinder as each hand comes to rest on it.
    if p.k==GUARD:
        dt=1.3 if s<0 else 0.
        goal[:,2]+=.164*arc(f-dt,955.,971.,977.,986.5)
        goal[:,1]+=.183*arc(f-dt,955.,966.,970.,979.4)
        goal[:,0]+=s*.086*arc(f,958.,966.,972.,981.)
        blend=p.weight
    else:
        goal[:,2]+=.054*arc(f,953.,962.,976.,985.)
        blend=ramp(f,952.,979.)
    q,r = p.pose()
    prop = r[:,3]@Z(-s*protract)
    collar = p.links[j-1]
    wrist = _local(p,goal)
    origin = q[:,j-1]
    u,v = p.lengths[j:j+2]
    desired = np.sqrt(u*u+v*v+2.*u*v*np.cos(np.deg2rad(rest)))
    lo,hi = np.full_like(f,-32.),np.full_like(f,9.)
    for _ in range(20):
        theta = .5*(lo+hi)
        far = length(origin+move(prop@Y(-s*theta),collar)-wrist)>desired
        lo,hi = np.where(far,lo,theta),np.where(far,theta,hi)
    angle = _smooth_min(hi,np.broadcast_to(3.,hi.shape),2.)
    clav = prop@Y(-s*angle)
    target = wrist-origin-move(clav,collar)
    span = length(target)
    p.audit['reach '+str(s)] = 1000.*(span-u-v)
    p.audit['shoulder '+str(s)] = angle
    target = unit(target)*np.clip(span,abs(u-v)+.001,u+v-.001)[:,None]
    a,b = P._hinge(u,v,target,xyz(s*pole,.82,-.41))
    A,B,C = P._neutral(p.links,j)
    upper = basis(a,b)@A
    elbow = basis(b,-a)
    raw = T(p.root)@hand
    rel = T(elbow)@raw@C.T
    spin = np.rad2deg(np.unwrap(np.arctan2(rel[:,1,0]-rel[:,0,1],
                                            rel[:,0,0]+rel[:,1,1])))
    spin -= 360.*np.round(np.median(spin)/360.)
    p.audit['roll '+str(s)] = spin
    lower = elbow@Z(np.clip(spin*.68,-89.,89.))@B
    p.audit['grip '+str(s)] = goal
    p.audit['angle '+str(s)] = np.rad2deg(np.arccos(np.clip(dot(unit(b),move(raw,axes[:,0])),-1.,1.)))
    p.set(j-1,T(r[:,3])@clav,blend)
    p.set(j,T(clav)@upper,blend)
    if p.k==GUARD:
        early=(9.3 if s>0 else 9.2)*arc(f,952.,957.9,964.,976.)
        p.set(j,Y(-s*early)@matrix(p.q[:,j]))
    p.set(j+1,T(upper)@lower,blend)
    p.set(j+2,T(lower)@raw,blend)


def _stand_guard(p,v,weights):
    f = p.f
    # He leans to check the landing place, then turns to the swimmer,
    # offers the lane and follows the first high step with his eyes.
    x,y,h,z,a,b = path(f,[
        (957,37.356,78.13,.89,-3.,2.1,1.1),
        (986,37.401,78.074,.878,3.,3.4,2.1),
        (1006,37.392,78.047,.862,-.1,5.,2.9),
        (1019,37.357,78.084,.876,-5.,2.1,1.3),
        (1026,37.321,78.078,.872,-7.6,2.9,-.4),
        (1034,37.302,78.039,.855,-6.,4.1,-2.3),
        (1041,37.305,78.026,.848,-3.8,4.9,-2.4),
        (1052,37.359,78.048,.868,-.9,3.4,.8),
        (1066,37.397,78.063,.88,2.6,2.9,2.6),
        (1081,37.375,78.04,.857,-2.,4.2,1.1),
        (1097,37.328,78.038,.854,-4.5,4.,-2.3),
        (1127,37.318,78.058,.869,-2.,3.2,-1.2),
        (1151,37.352,78.057,.874,.6,3.1,1.2),
        (1174,37.398,78.039,.864,3.2,4.1,2.4),
        (1196,37.36,78.052,.867,1.,3.,.9),
        (1221,37.322,78.069,.874,-2.,2.3,-2.1),
        (1244,37.333,78.053,.859,-1.,4.6,-1.4),
        (1274,37.372,78.037,.851,.6,4.1,1.6),
        (1305,37.409,78.063,.871,2.8,3.,2.7),
        (1337,37.377,78.064,.869,2.,3.1,1.8),
        (1366,37.317,78.042,.853,-4.1,4.4,-1.3),
        (1392,37.335,78.059,.871,-2.8,2.8,-1.2),
        (1419,37.373,78.042,.861,2.3,3.9,2.1),
        (1448,37.359,78.054,.87,.2,3.,1.)])
    y+=.027+.009*arc(f,1027.,1037.,1044.,1053.)
    _legs(p,v,weights,xyz(x,y,1.23+h*p.scale[:,2]),z,a,b,p.weight)
    _breathe(p,[
        (963,-3.,7.,1.),(987,8.,16.,2.),(1007,3.,24.,4.1),
        (1018,-14.,16.3,3.8),(1024,-20.,14.1,4.5),
        (1033,-14.,22.6,2.2),(1039,-7.,25.,-3.3),(1046,-5.1,20.,.9),
        (1052,-7.,17.6,2.1),(1065,-11.4,14.6,2.5),(1083,-7.,22.,3.2),
        (1098,-4.,24.,-1.9),(1125,8.,17.4,-1.5),(1144,2.,16.,2.1),
        (1166,-5.,21.,3.),(1184,-5.,20.,1.),(1214,6.,16.,-2.),
        (1240,10.,18.,-3.1),(1275,-6.,21.,1.1),(1298,-1.,17.,3.1),
        (1326,7.,15.,.1),(1350,-3.,19.,-.9),(1370,-7.,24.,-2.2),
        (1396,1.,17.,.1),(1416,-3.,21.,3.1),(1446,-4.,17.3,.8)])
    raised = arc(f,1012.7,1023.,1045.,1059.)
    place = arc(f,1021.,1035.,1042.,1054.)
    _brace(p,1,protract=7.-3.5*raised,rest=34.-6.*raised,pole=.30+.10*place)
    cue = [
        (1013,0.,0.,0.,0.,0.,0.),
        (1018,11.,-12.,105.,-6.,-9.,14.),
        (1024,-56.,-88.,256.,-26.,-19.,27.),
        (1028,-137.,-159.,282.,-34.,-23.,19.),
        (1033,-223.,-225.,233.,-38.,-18.,12.),
        (1038,-238.,-232.,193.,-41.,-10.,8.),
        (1042,-215.,-214.,187.,-38.,-11.,9.),
        (1048,-94.,-94.,158.,-20.,-12.,14.),
        (1053,9.,-31.,91.,-2.,1.,10.),
        (1058,2.,-.48,7.,.6,1.8,2.),
        (1060,0.,0.,0.,0.,0.,0.)]
    # Open the upper arm as the palm comes forward. The elbow leads
    # enough to clear the fold under the arm without moving the wrist.
    clearance=.066*arc(f,1014.,1019.75,1024.,1030.5)
    _brace(p,-1,gesture=cue,protract=7.+4.*raised+1.*place,rest=41.+22.*raised,
           pole=.55-.58*raised+clearance)


def _on_rail(p,v,weights):
    f = p.f
    # She looks over the rail and then shifts onto the near palm to see
    # past the guard. Both hands stay wrapped around the tube.
    x,y,h,z,a,b = path(f,[
        (958,40.66,78.17,.858,1.,0.,0.),
        (990,40.684,78.153,.849,1.7,3.7,1.2),
        (1010,40.701,78.131,.843,3.2,5.,2.9),
        (1019,40.699,78.132,.846,2.9,4.8,2.3),
        (1027,40.663,78.138,.858,-2.4,2.2,.6),
        (1037,40.61,78.099,.842,-6.8,4.5,-1.9),
        (1048,40.597,78.081,.832,-8.,5.9,-3.1),
        (1063,40.624,78.113,.842,-5.2,4.9,-.6),
        (1088,40.667,78.14,.854,-1.3,2.1,1.8),
        (1111,40.686,78.124,.847,1.4,3.8,2.3),
        (1144,40.649,78.113,.842,-3.,4.2,-1.),
        (1175,40.616,78.109,.845,-4.,3.7,-2.8),
        (1207,40.664,78.137,.855,.3,2.7,.6),
        (1236,40.683,78.148,.848,2.6,3.6,2.1),
        (1262,40.653,78.118,.842,-2.,4.,-1.2),
        (1297,40.625,78.093,.838,-5.,4.5,-2.),
        (1333,40.65,78.142,.852,-2.,2.6,-.3),
        (1369,40.701,78.151,.843,3.,3.6,2.3),
        (1397,40.668,78.121,.851,.7,3.1,.8),
        (1422,40.613,78.105,.839,-6.,4.6,-2.1),
        (1447,40.618,78.11,.845,-4.,3.4,-1.6)])
    # Keep the knee and hem behind the low crossbar while the head and
    # shoulders lean out beyond it. Both palms stay fixed on the top rail.
    near=arc(f,1027.,1043.,1053.,1070.)
    again=arc(f,1250.,1283.,1308.,1331.)
    late=ramp(f,1390.,1417.)
    y+=.032*near+.016*again+.008*late
    h+=.011*near+.008*again+.004*late
    _legs(p,v,weights,xyz(x,y,1.23+h),z,a,b,p.weight)
    _breathe(p,[
        (964,1.,18.,.4),(989,6.,17.2,2.),(1013,2.,23.1,4.6),
        (1020,-2.,21.,4.3),(1028,-12.,13.,-2.9),(1036,-15.2,16.,-4.),
        (1046,-16.8,23.,-6.1),(1053,-15.4,24.6,-5.6),(1067,-9.,18.,-3.7),
        (1088,-4.,15.,2.),(1114,3.,21.,1.9),(1148,-9.,22.,-1.),
        (1178,-14.,17.,-4.),(1206,-2.,16.,1.),(1237,10.,15.8,2.),
        (1261,-5.,19.,-1.),(1295,-14.,22.,-3.8),(1336,-9.,15.7,-1.),
        (1368,3.,17.,2.4),(1397,-1.,18.,.4),(1421,-15.,22.,-3.),
        (1446,-14.,18.,-2.)])
    transfer = arc(f,1018.,1042.,1054.,1072.)
    _brace(p,1,protract=9.-3.*transfer,rest=53.+12.*transfer,pole=.84+.24*transfer)
    _brace(p,-1,protract=10.+7.*transfer,rest=48.-21.*transfer,pole=.87-.15*transfer)


def _mark(p,j):
    q,r=p.pose()
    return _world(p,q[:,j])


# Sphere centers (millimetres from the eye bones) and optical axes
# measured at the centers of the two pupils on each portrait's UV map.
_OPTICS={
    (626,23):(-.743, 5.692, .365, 7.454,-7.382),
    (626,24):( .840, 5.715,1.038,-5.551,-9.312),
    (627,23):(-.935,-2.026,-.766, 3.077,-7.181),
    (627,24):( .709,-2.019, .736,-.977,-9.150),
    (628,23):( .492,-1.106,1.242, .638,-4.606),
    (628,24):(-.306,-1.086, .674,1.185,-6.798)}


def _optics(p,j):
    v=np.tile(_OPTICS[p.k,j],(len(p.f),1))
    if p.k==WOMAN:
        # The original portrait detail rolls off as she leaves the near view.
        end=(-.001,.101,-.022,1.408,-2.015) if j==23 else (.001,.101,-.022,.354,-3.801)
        v=_between(v,np.asarray(end),ramp(p.f,1042.,1105.))
    return v[:,:3]*.001,Z(v[:,3])@X(-v[:,4])


def _eyes(p):
    q,r=p.pose()
    opt=(_optics(p,23)[0]+_optics(p,24)[0])*.5
    return _world(p,(q[:,23]+q[:,24])*.5+move(r[:,5],opt))


def _sightline(p,near,far,amount):
    # Equal angular progress between fixations, independent of distance.
    origin=_mark(p,5)
    a,b=near-origin,far-origin
    c=unit(a)
    theta=np.arccos(np.clip(dot(c,unit(b)),-1.,1.))
    u=unit(b-c*dot(c,b)[:,None])
    t=theta*amount
    d=length(a)+(length(b)-length(a))*amount
    ray=c*np.cos(t)[:,None]+u*np.sin(t)[:,None]
    return origin+ray*d[:,None]


def _look_at(p, target, pose, lag, lips):
    # A single fixation in world space for the two eyes. The skull follows
    # the first saccade, with a small delay and a different easing curve.
    f = p.f
    q,r = p.pose()
    # Delay the line of sight in world coordinates, not the swivelling chest.
    approx = _world(p,q[:,5])
    aiming = unit(target-approx)
    follow = np.column_stack([np.interp(f-lag,f,c) for c in aiming.T])
    heading = move(T(r[:,3]),move(T(p.root),follow)/p.scale)
    h,v = P._azimuth(heading)
    cant,nod,turn = path(f,pose)
    h = np.clip(.804*h+turn,-61.,61.)
    v = np.clip(.796*v+nod,-38.,32.)
    head = P._q(Z(h)@X(-v)@Y(cant))
    first = matrix(P._mix(np.broadcast_to((1.,0.,0.,0.),head.shape),matrix(head),.45))
    p.set(4,first,p.weight)
    p.set(5,T(first)@matrix(head),p.weight)
    q,r = p.pose()
    loc = _local(p,target)
    sight = 0.
    p.socket={}
    for j in (23,24):
        center,axis=_optics(p,j)
        h,v = P._azimuth(move(T(r[:,5]),loc-q[:,j])-center)
        p.audit['raw eye '+str(j)] = xyz(h,v,0.)
        yaw = np.clip(h,-23.5,23.5)
        pitch = np.clip(v,-18.25,14.)
        p.set(j,Z(yaw)@X(-pitch)@T(axis),p.weight)
        # Offset the bone by the orbit of its displaced center so the globe
        # swivels in place, including when the eyes lead a head turn.
        p.socket[j]=(center-move(matrix(p.q[:,j]),center))*p.weight[:,None]
        sight = sight+.5*pitch
    # Retain the source blink cadence. Lids follow the downward glance.
    blink = np.clip(np.rad2deg(2.*np.arcsin(p.q[:,21,1]))/24.,0.,1.)
    follow = (1.-blink)*np.clip(-.40*sight,-3.,6.8)*p.weight
    p.set(21,X(follow)@matrix(p.q[:,21]))
    p.set(22,X(.19*follow)@matrix(p.q[:,22]))
    jaw = np.zeros_like(f)
    for center,width,angle in lips:
        jaw += angle*pulse(f,center,width)
    p.set(20,X(jaw),p.weight)
    p.audit['target'] = target
    p.audit['nod'] = nod


def _look(a,b,c):
    f = a.f
    # Look up for permission. Tuck the chin with the nod and pick a spot
    # just beyond the first footfall, then walk the attention down the plank.
    pool = path(f,[
        (951,33.6,71.9,.15),(978,34.1,73.7,.17),(1005,35.3,75.4,1.47),
        (1021,35.82,76.65,1.42),(1032,35.73,77.19,1.42),
        (1042,35.68,77.04,1.425),(1050,35.59,76.67,1.43),
        (1058,35.49,75.99,1.43),(1069,35.56,75.01,1.49),
        (1086,35.28,71.39,.22),(1098,34.73,70.91,.13),
        (1117,35.73,73.91,.16),(1140,35.43,73.77,.13),
        (1164,35.02,74.48,.23),(1187,37.88,73.58,.37),
        (1208,38.44,71.9,.23),(1228,35.49,73.13,.15),
        (1251,33.66,71.4,.08),(1267,33.9,70.1,.27),
        (1288,35.42,73.75,.12),(1316,35.6,69.1,.42),
        (1343,37.17,70.2,.14),(1363,36.06,72.77,.25),
        (1385,35.39,71.3,.14),(1403,34.77,70.74,.21),
        (1428,35.61,67.82,.32),(1445,35.55,72.26,.16)]).T
    water = path(f,[
        (953,36.24,73.8,.34),(990,38.41,72.56,.12),
        (1008,36.12,73.65,.16),(1022,35.62,73.75,.12),
        (1033,35.44,72.68,.11),(1040,35.91,74.08,.2),
        (1088,35.36,73.06,.18),(1129,38.21,71.97,.11),
        (1166,37.81,72.44,.14),(1203,38.63,71.57,.16),
        (1242,39.15,72.8,.21),(1276,37.03,73.9,.12),
        (1309,34.8,71.13,.18),(1341,37.47,72.31,.16),
        (1367,36.88,71.91,.12),(1418,35.09,72.28,.13),
        (1446,36.04,73.13,.15)]).T
    first = arc(f,987.,1003.,1019.5,1032.)
    answer = arc(f,998.5,1015.,1021.,1036.5)
    track = arc(f,1033.,1045.,1108.,1123.)+arc(f,1148.,1162.,1182.,1196.)+arc(f,1258.,1271.,1299.,1317.)+arc(f,1344.,1356.,1386.,1399.)
    facial = [4,5,20,21,22,23,24]
    qa,qb = a.q[:,facial].copy(),b.q[:,facial].copy()
    for iteration in range(2):
        focus = _sightline(a,pool,_eyes(b),first)
        a.q[:,facial],b.q[:,facial] = qa,qb
        _look_at(a,focus,[
            (952,-1.,1.,0.),(987,3.,.6,-2.),(1004,-3.,-2.6,.8),
            (1012,-4.3,2.6,-.2),(1016,-3.1,2.7,-.6),
            (1020,-.7,-6.8,2.3),(1023,1.4,-.9,.2),
            (1028,3.1,-2.4,-1.3),(1038,3.7,-1.4,-1.3),
            (1046,-2.6,1.3,.3),(1056,-1.7,-.4,.2),
            (1066,-1.,1.1,1.3),(1075,1.3,1.8,-1.),
            (1091,-1.9,-.1,.6),(1106,2.,1.4,-1.6),
            (1135,2.9,-2.,1.),(1162,-2.,.5,1.8),
            (1194,3.1,2.2,.3),(1242,-2.,1.7,-2.),
            (1287,1.,-1.,2.3),(1320,-1.6,2.3,-1.6),
            (1356,1.8,-1.,1.2),(1400,-1.1,1.8,.2),
            (1444,1.,-.1,1.)],1.83,
            [(1007.8,2.4,2.85),(1012.2,2.1,4.6),(1016.,1.6,2.2),
             (1044.,5.2,2.9),(1066.,3.1,1.6),(1135.,5.2,2.5),
             (1217.,6.,2.2),(1302.,7.,2.),(1417.,5.5,3.3)])
        face = _eyes(a)
        watch = _sightline(b,water,face,answer)
        chase = _sightline(b,face,_mark(a,12),.87*arc(f,1032.,1041.,1046.,1055.))
        watch = _sightline(b,watch,chase,track)
        _look_at(b,watch,[
            (951,-1.,0.,0.),(992,2.,1.8,.2),(1006,3.2,-.4,-1.5),
            (1018,3.9,3.4,-2.3),(1023,1.6,-.3,-1.6),
            (1031,-.7,-2.,-1.),(1039,-3.5,-1.4,.8),
            (1046,-2.4,.2,-1.3),(1054,2.4,2.4,-1.1),
            (1068,3.2,1.,.1),(1087,-1.2,2.1,1.4),
            (1114,-2.7,-1.6,.4),(1156,1.5,1.6,.1),(1191,-2.,-1.,1.7),
            (1236,2.,-2.,.4),(1270,2.,1.5,1.),(1313,-1.,1.6,-.4),
            (1354,-2.4,1.8,1.2),(1397,2.1,-1.,.8),(1441,.1,1.2,-1.)],1.72,
            [(1016.8,1.8,2.2),(1021.5,2.5,4.9),(1025.5,1.6,2.4),
             (1032.6,3.2,2.6),(1051.,3.4,1.5),(1187.,2.6,3.2),(1353.,3.2,2.8)])
    rest = path(f,[
        (952,40.21,73.41,.18),(997,41.39,74.53,.24),
        (1016,40.04,75.46,.23),(1034,38.23,74.04,.17),
        (1094,39.63,73.1,.12),(1121,41.62,73.56,.24),(1144,40.12,73.7,.14),
        (1199,39.07,73.62,.16),(1236,43.69,73.54,.24),
        (1271,40.27,74.73,.19),(1332,39.66,73.77,.24),
        (1374,42.69,73.4,.18),(1427,39.9,73.05,.17)]).T
    turn = arc(f,1015.,1029.,1044.,1048.)
    follow = arc(f,1030.5,1043.,1079.,1094.)+arc(f,1128.,1143.,1181.,1194.)+arc(f,1260.,1276.,1311.,1329.)+ramp(f,1390.,1410.)
    mark = _sightline(c,rest,_mark(b,16),turn)
    mark = _sightline(c,mark,_eyes(a),follow)
    _look_at(c,mark,[
        (957,1.7,1.1,.1),(989,-1.,.6,1.),(1015,3.,-1.6,2.1),
        (1025,-4.,.8,-1.),(1032,-5.7,1.1,-2.),
        (1046,-3.2,3.,-2.5),(1057,2.8,.6,-1.6),
        (1082,.7,1.8,.1),(1114,2.,-.2,1.7),(1148,-3.,1.,-1.),
        (1184,-2.,3.4,.6),(1223,1.4,2.8,1.6),(1266,-1.1,-1.,-1.),
        (1311,-2.,2.2,1.7),(1370,2.,-.3,1.3),(1420,-3.,1.1,-2.)],2.07,
        [(1023.1,2.1,1.8),(1031.,3.2,2.6),(1043.,2.9,3.8),
         (1061.,3.3,2.3),(1240.,2.8,3.1),(1377.,5.,2.5)])


def _animate(players):
    for p in players.values():
        p._loc,p._scale=p.loc.copy(),p.scale.copy()
        _widen(p)
        if p.k==SWIMMER:
            _walk(p,p.points,p.weights)
            _balance(p)
        elif p.k==GUARD:
            _stand_guard(p,None,None)
        else:
            _on_rail(p,None,None)
    _look(*(players[k] for k in FIGURE))


def _sample(actor,k,f):
    rig=actor.parent
    action=rig.animation_data.action
    assert action.users==1
    channels={}
    for c in action.fcurves:
        channels.setdefault(c.data_path,{})[c.array_index]=c
    bones=[rig.pose.bones[name] for name in P.BONES]
    sk=np.array([[b.bone.head_local[:],b.bone.tail_local[:]] for b in bones])
    rest=np.array([np.array(b.bone.matrix_local.to_3x3()) for b in bones])
    paths=[b.path_from_id('rotation_quaternion') for b in bones]
    def reads(path,default):
        cols=channels.get(path)
        if not cols:
            return np.tile(default,(len(f),1))
        assert len(cols)==len(default) and all(not c.modifiers for c in cols.values())
        return np.stack([np.interp(f,*P._keys(cols[i]).T) for i in range(len(cols))],1)
    raw=np.stack([reads(path,b.rotation_quaternion) for b,path in zip(bones,paths)],1)
    local=raw.copy()
    local[:,:,1:]=np.einsum('bij,tbj->tbi',rest,raw[:,:,1:])
    p=P._Player(f,sk,reads('location',rig.location),reads('rotation_quaternion',rig.rotation_quaternion),local,reads('scale',rig.scale))
    p.raw,p.orig,p.rest,p.paths,p.channels,p.rig,p.k=raw,local,rest,paths,channels,rig,k
    if k==SWIMMER:
        p.points=P._coords(actor)
        p.weights=np.zeros((len(p.points),20))
        for j in (12,19):p.weights[:,j]=P._group(actor,P.BONES[j])
    return p


def _replace(curve,f,y,default):
    import bpy
    keys=curve.keyframe_points
    rows=np.column_stack((f,y)).astype('f')
    if len(keys):
        old=P._keys(curve)
        before=old[old[:,0]<f[0]-.01]
        after=old[old[:,0]>f[-1]+.01]
        if not len(after) or after[0,0]>f[-1]+1.01:
            after=np.vstack(([f[-1]+1.,curve.evaluate(float(f[-1]+1.))],after))
        rows[0,1]=curve.evaluate(float(f[0]))
        rows=np.vstack((before,rows,after))
        keys.clear()
    else:
        rows=np.vstack((rows,np.array([f[-1]+1.,default],'f')))
    ix=int(np.searchsorted(rows[:,0],f[-1]-.01))
    assert np.isfinite(rows).all() and np.all(np.diff(rows[:,0])>.0105)
    modes=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items
    interp=np.full(len(rows),modes['LINEAR'].value,'i')
    # Preserve the source control at 1441 without pulling the last shutter
    # sample back to the starting position of the swimmer.
    interp[ix]=modes['CONSTANT'].value
    keys.add(len(rows))
    keys.foreach_set('co',rows.ravel())
    keys.foreach_set('interpolation',interp)
    curve.update()
    assert len(keys)==len(rows)


def _bake(p):
    action=p.rig.animation_data.action
    def write(path,old,new):
        changed=np.max(abs(new-old),axis=0)>1.e-7
        if not np.any(changed):return 0
        assert np.max(abs(new[0]-old[0]))<1.e-5,(p.k,path,old[0],new[0])
        new[0]=old[0]
        if path not in p.channels:
            p.channels[path]={i:action.fcurves.new(path,index=i) for i in range(old.shape[1])}
            changed[:]=True
        if new.shape[1]==4:
            assert np.min(dot(new[1:],new[:-1]))>.955,(p.k,path)
        for i in np.flatnonzero(changed):
            _replace(p.channels[path][i],p.f,new[:,i],old[-1,i])
        return int(changed.sum())
    n=write('location',p._loc,p.loc)
    n+=write('scale',p._scale,p.scale)
    d=p.q-p.orig
    d[:,:,1:]=np.einsum('bji,tbj->tbi',p.rest,d[:,:,1:])
    for i,path in enumerate(p.paths):
        n+=write(path,p.raw[:,i],p.raw[:,i]+d[:,i])
    for j,offset in p.socket.items():
        eye=p.rig.pose.bones[P.BONES[j]]
        path=eye.path_from_id('location')
        assert path not in p.channels and max(abs(v) for v in eye.location)<1.e-7
        n+=write(path,np.zeros_like(offset),offset@p.rest[j])
    action.update_tag()
    p.rig.update_tag()
    return n


def _timing():
    return np.r_[np.arange(BEGIN,1120.,.25),np.arange(1120.,1144.,.5),np.arange(1144.,FINISH+1.,1.)]


def _cast(sc):
    f=_timing()
    players={k:_sample(sc.objects[n],k,f) for k,n in FIGURE.items()}
    _animate(players)
    return players


def _motion(sc):
    """Bake armature motion independently for fitting checks."""
    tag=MARK+' • controls'
    actions={k:sc.objects[n].parent.animation_data.action for k,n in FIGURE.items()}
    if any(a.get(tag) for a in actions.values()):
        return {k:int(a[tag]) for k,a in actions.items()}
    players=_cast(sc)
    result={k:_bake(p) for k,p in players.items()}
    for k,a in actions.items():a[tag]=result[k]
    return result

# Thumb opposition and finger pressure. The wrist and the rail share a
# frame of reference even where the performer has non-uniform scale.
def _hand_metric(k,s,root):
    _,y,z,a,b,c=_GRIPS[k,s]
    D=root@np.diag(SCALE[k])@root.T
    return np.array((0.,y,z)),D@_orientation(s,a,b,c)

def _pad(plane,extra=.00045):
    theta=(np.arange(10)+.5)*(.2*np.pi)
    n=np.column_stack((np.cos(theta),np.sin(theta)))
    value=plane@n.T
    normal=n[np.argmax(value,axis=1)]
    d=value.max(axis=1,keepdims=True)
    offset=P._smooth_max(d,.027*np.cos(.1*np.pi)+extra,.0025)-d
    return plane+offset*normal

def _curl(q,s,k,load,root,ready=False):
    offset,R=_hand_metric(k,s,root)
    xyz0=q@R.T+offset
    x,y,z=xyz0.T.copy()
    size=.942 if k==WOMAN else 1.
    t,u,h=q.T/size
    u=u*s+(.0017 if k==628 else 0.)
    split=ramp(t,.089,.121)
    index=(1.-split)*ramp(u,.004,.035)+split*ramp(u,.015,.021)
    little=(1.-split)*ramp(u,-.015,-.040)+split*ramp(u,-.027,-.029)
    ring=(1.-split)*ramp(u,.006,-.016)+split*ramp(u,-.005,-.007)
    thumb=ramp(u,.037+.007*ramp(t,.051,.082),.057)*ramp(t,.027,.055)
    # Phalanges follow the tube. The longer middle finger curls right
    # underneath it, index and little fingers leave a little more air.
    late=ramp(t,.107,.180)
    center=-.0143-.0042*index+.0057*ring+.005*little
    center+=.016*ramp(t,.119,.188)+.002*index*late
    center+=ring*(1.-little)*.0034*ramp(t,.124,.154)
    center+=little*(.019*ramp(t,.098,.146)-.010*ramp(t,.131,.17))
    if k==628:center-=.0018*(1.-late)
    stretch=1.060 if k==627 else .99
    start=.064 if k==627 else .059
    along=stretch*(q[:,0]-start)-.019*u+.002*little
    loose=.17+.39*index+.09*little
    angle=along/.0386 - (loose-.24*load)*late
    radius=.0388+.0045*ramp(t,.124,.090)
    radius+=(.010*loose-.003*load)*late
    radius-=1.037*(q[:,2]-center*size)
    extension=np.zeros_like(angle)
    if ready:
        extension=.78*P._smooth_max(angle-.85,0.,.15)
        angle-=extension
    unbound=-radius*np.sin(angle)-.0386*extension*np.cos(angle)
    top=radius*np.cos(angle)-.0386*extension*np.sin(angle)
    # Initial pressure near the base of the palm.
    weight=ramp(t,.043,.102)
    heel=ramp(t,.016,.064)*ramp(t,.095,.054)
    z-=(.0087+.0038*load+.0035*index)*heel
    ny=y+weight*(unbound-y)
    nz=z+weight*(top-z)
    # Oppose the thumb. The pad fits against the back of the rail.
    amount=np.deg2rad((79. if s==1 else 73.)+6.0*load)
    dy=y-.024
    dz=xyz0[:,2]-.043
    back=.024+dy*np.cos(amount)-dz*np.sin(amount)
    down=.043+dy*np.sin(amount)+dz*np.cos(amount)
    if ready:
        back+=.023*ramp(t,.048,.092)
        down+=.003*ramp(t,.048,.092)
    ny+=thumb*(back-ny)
    nz+=thumb*(down-nz)
    x+=s*thumb*(.010+.005*load)*ramp(t,.052,.104)
    plane=_pad(np.column_stack((ny,nz)),.0028 if ready else .00045)
    xyz1=np.column_stack((x,plane))
    return (xyz1-offset)@np.linalg.inv(R).T

def _free_points(q,s,k,load):
    size=1.024 if k==SWIMMER else 1.
    t,u,h=q.T/size
    u=u*s
    split=ramp(t,.089,.121)
    index=(1.-split)*ramp(u,.004,.035)+split*ramp(u,.015,.021)
    little=(1.-split)*ramp(u,-.015,-.040)+split*ramp(u,-.027,-.029)
    thumb=ramp(u,.037+.007*ramp(t,.051,.082),.057)*ramp(t,.027,.055)
    # A looser grip as his hand swings forward, fingertips drawing in
    # unevenly when he tests his balance.
    x,z=t.copy(),h.copy()
    for start,drop,bend,grip in ((.161,.029,3.,9.),(.132,.024,6.,16.),(.094,.011,7.,10.)):
        hinge=start-drop*little-.003*index
        pivot=-.0143-.213*(u-.009)+.004*little
        pivot+=.016*ramp(hinge,.107,.18)+.0095*little*ramp(hinge,.101,.139)
        rad=np.deg2rad((bend+grip*load+1.45*little-3.5*index)*ramp(t,hinge-.01,hinge+.01)*(1.-thumb))
        a,b=x-hinge,z-pivot
        x=hinge+np.cos(rad)*a-np.sin(rad)*b
        z=pivot+np.sin(rad)*a+np.cos(rad)*b
    x+=thumb*((.005+.006*load)*ramp(t,.042,.082))
    z+=thumb*(.003+.009*load)
    u-=thumb*(.014+.009*load)*ramp(t,.034,.094)
    return size*xyz(x,u*s,z)


_INTRO={626:[(952,0),(980,1)],627:[(952,0),(972,1)],628:[(952,0),(975,1)]}
_OPEN={1:[(952,0),(972,1),(976,1),(982,0)],-1:[(952,0),(972,1),(977,1),(984,0),(1015,0),(1020,1),(1051,1),(1055,0)]}
_CLEAR=[(950.45,0),(951.15,1.),(955.,1.),(963.,0.)]
_RELAX={(627,1):[(982,1),(987,0)],(627,-1):[(984,1),(989,0),(1010.5,0),(1015,1),(1055,1),(1060,0)],
       (628,1):[(977,1),(985,0)],(628,-1):[(978,1),(985,0)]}
_PRESSURE={
 (626,1):[(953,.19),(987,.58),(1004,.42),(1017,.09),(1022,.16),(1035,.58),
          (1044,.31),(1057,.68),(1066,.38),(1075,.55),(1089,.33),(1107,.67),
          (1124,.19),(1138,.04),(1168,.67),(1193,.27),(1231,.78),(1266,.42),
          (1297,.05),(1334,.72),(1379,.50),(1405,.77),(1438,.13)],
 (626,-1):[(954,.34),(989,.58),(1007,.49),(1024,.72),(1034,.57),(1046,.16),
           (1056,.64),(1066,.47),(1077,.21),(1094,.65),(1109,.19),(1126,.37),
           (1139,.09),(1176,.44),(1198,.87),(1229,.31),(1257,.63),(1294,.11),
           (1337,.53),(1363,.69),(1390,.37),(1407,.62),(1440,.11)],
 (627,1):[(987,0),(994,.42),(1008,.61),(1015,.78),(1024,.69),(1035,.92),
          (1042,1.),(1059,.27),(1072,.51),(1086,.33),(1105,.81),(1134,.46),
          (1177,.71),(1218,.28),(1277,.73),(1316,.29),(1365,.57),(1420,.86),(1440,.49)],
 (627,-1):[(989,0),(998,.53),(1006,.62),(1010.5,0),(1060,0),(1064,.68),
           (1076,.45),(1096,.84),(1123,.52),(1153,.28),(1198,.66),(1235,.75),
           (1267,.39),(1309,.75),(1364,.83),(1397,.28),(1438,.51)],
 (628,1):[(985,.0),(995,.48),(1008,.87),(1025,.43),(1038,.29),(1051,.11),
          (1071,.59),(1108,.82),(1143,.62),(1189,.23),(1239,.72),(1281,.33),
          (1323,.46),(1369,.71),(1415,.34),(1440,.21)],
 (628,-1):[(985,.0),(995,.48),(1011,.25),(1027,.68),(1041,.83),(1052,.97),
           (1075,.48),(1102,.21),(1148,.73),(1176,.75),(1217,.38),(1260,.62),
           (1298,.78),(1341,.49),(1380,.24),(1423,.77),(1440,.62)]}


def _rail_gap(yz,tri):
    # Separating axes between skin triangles and the ten-sided tube.
    # Project first so a sparse strip of palm cannot cut across an arris.
    a=(np.arange(10)+.5)*(.2*np.pi)
    sides=np.column_stack((np.cos(a),np.sin(a)))
    face=(yz@sides.T)[tri].min(1)-.027*np.cos(.1*np.pi)
    b=np.arange(10)*(.2*np.pi)
    tube=.027*np.column_stack((np.cos(b),np.sin(b)))
    points=yz[tri]
    edges=points[:,[1,2,0]]-points
    n=unit(edges[:,:,[1,0]]*[-1.,1.])
    n*=np.where(dot(n,points)>0.,1.,-1.)[:,:,None]
    low=np.minimum(dot(n,points),dot(n,points[:,[2,0,1]]))
    side=low-(n@tube.T).max(2)
    return np.maximum(face.max(1),side.max(1))


def _settle(p,q,tri):
    # Fit the whole movement from a loose grip to a firm one. Move the
    # affected vertices in both shapes to keep the finger pads together.
    if not len(tri):
        return p,q
    for _ in range(4):
        need=np.zeros(len(p))
        for w in (0.,.25,.5,.75,1.):
            gap=_rail_gap((1.-w)*p[:,1:]+w*q[:,1:],tri)
            use=gap<.00019
            np.maximum.at(need,tri[use],.00019-gap[use,None])
        if need.max()<.00001:break
        for v in (p,q):
            v[:,1:]+=unit(v[:,1:])*(1.14*need[:,None])
    return p,q


def _triangles(me):
    me.calc_loop_triangles()
    idx=np.empty((len(me.loop_triangles),3),'i')
    me.loop_triangles.foreach_get('vertices',idx.ravel())
    return idx


def _hand_fields(p,obj):
    v=P._coords(obj)
    k=p.k
    base=np.zeros_like(v)
    bend=np.zeros_like(v)
    spread=np.zeros_like(v)
    lift=np.zeros_like(v)
    mask=np.zeros(len(v))
    if k!=SWIMMER:tris=_triangles(obj.data)
    for s,j in ((1,9),(-1,16)):
        if P.BONES[j] not in obj.vertex_groups:continue
        weights=P._group(obj,P.BONES[j])
        ix=weights>.05
        if not ix.any():continue
        axes=_palm_axes(k,s)
        pivot=p.sk[j,0]
        q=(v[ix]-pivot)@axes
        mask[ix]=s*ramp(weights[ix],.45,.96)*ramp(q[:,0],.012,.031)
        if k==SWIMMER:
            a,b=[_free_points(q,s,k,t) for t in (0.,1.)]
        else:
            # The same field bends the mesh and the beads of water on it.
            index=np.full(len(v),-1,'i')
            index[ix]=np.arange(ix.sum(),dtype='i')
            tri=index[tris]
            tri=tri[np.all(tri>=0,axis=1)]
            offset,R=_hand_metric(k,s,p.root[0])
            loose,firm=[_curl(q,s,k,t,p.root[0])@R.T+offset for t in (0.,1.)]
            back=np.linalg.inv(R).T
            a,b=[(d-offset)@back for d in _settle(loose,firm,tri)]
            free=_curl(q,s,k,0.,p.root[0],ready=True)
            lift[ix]=(free-a)@axes.T
            if k==GUARD:
                spread[ix]=(_free_points(q,s,k,.18)-free)@axes.T
            else:
                # Clear the pad of the existing hand while the wrist rises.
                spread[ix]=np.array((0.,0.,.0045))@(p.root[0]@p.oldr[0,j])
        base[ix]=a@axes.T+pivot
        bend[ix]=(b-a)@axes.T
    return base,bend,mask,lift,spread


def _animate_value(t,label,where,rows,reset=False):
    # Exact cubic easing at the beginning and end of every pressure change.
    controls=list(rows)
    if reset:
        if controls[-1][0]<FINISH:
            controls.append((FINISH,controls[-1][1]))
        controls.append((FINISH+1.,0.))
    out=P._track(t,label,where,controls)
    c=t.animation_data.action.fcurves.find(out.path_from_id('default_value'))
    assert len(c.keyframe_points)==len(controls)
    for j,k in enumerate(c.keyframe_points):
        f,w=controls[j]
        a=controls[max(0,j-1)][0]
        b=controls[min(j+1,len(controls)-1)][0]
        k.handle_left_type=k.handle_right_type='FREE'
        k.handle_left=(f-(f-a)/3.,w)
        k.handle_right=(f+(b-f)/3.,w)
        if reset and f==FINISH:k.interpolation='CONSTANT'
    c.update()
    return out


_PALM=('Board • fingers','Board • grip','Board • bearing side',
       'Board • unhook','Board • release')


def _palm_name(k):
    return 'Taking the board • hands '+str(k)


def _hand_tree(k):
    t=P._geo(_palm_name(k))
    mask=P._named(t,(-1952,380),_PALM[2],False)
    left=P._math(t,(-1725,380),'GREATER_THAN',mask,0.)
    strength=P._math(t,(-1725,132),'ABSOLUTE',mask)
    def paired(title,rows,y,reset=False):
        a=_animate_value(t,title+' · L',(-1725,y),rows[1],reset)
        b=_animate_value(t,title+' · R',(-1725,y-185),rows[-1],reset)
        diff=P._math(t,(-1490,y),'SUBTRACT',a,b)
        return P._math(t,(-1297,y),'MULTIPLY_ADD',left,diff,b)
    local=P._node(t,'GeometryNodeInputPosition',(-1396,520)).outputs[0]
    base=P._named(t,(-1396,742),_PALM[0])
    diff=P._vec(t,(-1118,732),'SUBTRACT',base,local)
    bend=P._named(t,(-1104,400),_PALM[1])
    load=paired('Finger pressure',{s:_PRESSURE[k,s] for s in (1,-1)},-127)
    change=P._vec(t,(-844,382),'SCALE',bend,load)
    dst=P._vec(t,(-633,707),'ADD',diff,change)
    if k!=SWIMMER:
        lift=P._named(t,(-1104,-83),_PALM[3])
        touch=paired('Lift the fingers',{s:_RELAX[k,s] for s in (1,-1)},-545)
        free=P._vec(t,(-844,-83),'SCALE',lift,touch)
        dst=P._vec(t,(-420,611),'ADD',dst,free)
    intro=_animate_value(t,'Settle',(-615,139),_INTRO[k],True)
    dst=P._vec(t,(-205,556),'SCALE',dst,intro)
    if k!=SWIMMER:
        spread=P._named(t,(-818,-412),_PALM[4])
        release=(paired('Release the rail',_OPEN,-973,True) if k==GUARD
                 else _animate_value(t,'Lift the wrists',(-1118,-868),_CLEAR,True))
        free=P._vec(t,(-572,-427),'SCALE',spread,release)
        dst=P._vec(t,(0,382),'ADD',dst,free)
    result=P._vec(t,(237,302),'SCALE',dst,strength)
    return P._finish_geo(t,result,507)


def _hands(p,objects):
    t=_hand_tree(p.k)
    for o in objects:
        if o.data.users>1:o.data=o.data.copy()
        fields=_hand_fields(p,o)
        n=3 if p.k==SWIMMER else 5
        for name,value in zip(_PALM[:n],fields):P._attr(o,name,value)
        o.data.update()
        P._before_rig(o,t)

def _model_face(k,v,sk):
    eye=sk[[23,24],0].mean(0)
    scale={626:.97,627:1.026,628:.97}[k]
    x,y,z=((v-eye)/scale).T
    side=np.tanh(x/.009)
    u=np.abs(x)
    # Keep the globes round and the collar line fixed.
    dome=ramp(u,.122,.085)*ramp(z,-.158,-.116)*ramp(z,.091,.051)
    face=dome*ramp(y,.089,.026)
    front=face*ramp(y,.026,-.005)
    def patch(a,b,c,d):
        return np.exp(-((u-a)/b)**2-((z-c)/d)**2)
    orbit=patch(.030,.027,.001,.013)*ramp(y,.055,.002)
    brow=patch(.031,.032,.018,.011)*front
    cheek=patch(.051,.024,-.033,.022)*face
    hollow=patch(.037,.018,-.059,.023)*front
    chin=patch(.006,.028,-.106,.020)*front
    ear=patch(.077,.018,-.023,.039)*dome*ramp(y,.026,.068)
    bridge=patch(.005,.011,-.019,.025)*front*ramp(y,-.004,-.025)
    nose=patch(.004,.014,-.039,.016)*front*ramp(y,-.012,-.029)
    flare=patch(.014,.007,-.042,.009)*front
    jaw=patch(.054,.027,-.082,.036)*dome*ramp(y,.106,.045)
    temple=patch(.061,.013,.024,.028)*face
    top=ramp(z,.012,.089)*ramp(z,.148,.104)
    skull=top*ramp(u,.105,.081)
    corner=patch(.025,.012,-.071,.010)*front
    cheekline=patch(.028-.47*(z+.058),.0043,-.056,.014)*front
    d=np.zeros_like(x)
    if k==SWIMMER:
        dx=(-.0047*jaw-.0021*chin+.0018*cheek-.0017*temple-.0011*hollow)*side
        dx+=-.0018*nose-.0010*bridge+.0013*ear+.0008*brow
        dx-=.030*x*skull
        cover=ramp(z,.009,.058)
        cover+=(1.-cover)*ramp(y,.053,.142)*ramp(z,-.013,.045)
        norm=unit(xyz(x/.079**2,(y-.077)/.104**2,(z-.018)/.114**2))
        pull=(.0074+.0038*ramp(y,.05,-.015))*cover
        pull+=.0040*np.exp(-((x+.018)/.027)**2-((y+.006)/.038)**2-((z-.064)/.028)**2)
        dx-=norm[:,0]*pull
        dy=.0047*nose+.0017*bridge+.0012*flare+.0021*hollow-.0023*cheek-.0026*chin
        dy+=.003*ear*side+.0021*jaw+.0014*brow
        dy-=norm[:,1]*pull
        dz=.0039*chin+.0026*jaw+.0027*nose+.0011*cheek+.0024*ear*side-.0021*temple
        dz-=norm[:,2]*pull
        dz+=.0015*corner*side+.0018*brow*(.26-side)-.0034*skull
    elif k==GUARD:
        dx=(.0047*jaw+.0023*chin+.0021*ear+.0018*flare+.0015*cheek)*side
        dx+=.0013*nose+.0011*bridge+.0008*jaw
        dy=-.0046*chin-.0031*jaw+.0009*hollow-.0029*ear-.0035*bridge-.0029*nose
        dy+=.0016*cheekline-.0021*brow-.0013*cheek
        dz=-.0027*jaw-.0037*chin+.0009*cheek-.0013*flare-.0020*nose
        dz+=-.0028*ear+.0018*brow*(.34+side)
        # Preserve the upper lip where the small whiskers take root.
        clear=ramp(u,.020,.034)+ramp(z,-.060,-.048)+ramp(z,-.077,-.091)
        clear=np.clip(clear,0.,1.)
        dx*=clear
        dy*=clear
        dz*=clear
    else:
        dx=dy=dz=d
    keep=(1.-.96*orbit)*scale
    base=xyz(dx,dy,dz)*keep[:,None]
    lift=(1.-.66*orbit)*scale
    high=brow*(1.+(.54 if k==SWIMMER else -.47)*side)
    sidepull=corner*(1.+(.48 if k!=GUARD else -.58)*side)
    expression=xyz((.0014*sidepull+.0009*high)*side,
                   .0011*high+.0009*sidepull-.0014*cheek+.0006*cheekline,
                   .0028*high+.0016*sidepull+.0012*cheek)
    return base,expression*lift[:,None]

def _comb(k,points,sk):
    # Work in a coordinate frame shared by the cap and the loose hairs.
    eye=sk[[23,24],0].mean(0)
    scale=.97 if k==SWIMMER else 1.03
    x,y,z=((points-eye)/scale).T
    u=np.abs(x)
    crown=ramp(z,.001,.105)
    temple=ramp(u,.035,.077)*ramp(y,.135,.065)*ramp(z,-.041,.037)
    front=ramp(y,.083,.002)*ramp(z,-.008,.041)
    fringe=ramp(y,.018,-.017)*ramp(z,.103,.045)
    nape=ramp(y,.118,.174)*ramp(z,.068,.014)
    n=unit(xyz(x/.079**2,(y-.077)/.104**2,(z-.018)/.114**2))
    if k==SWIMMER:
        wave=np.sin(226.*x+97.*y)+.49*np.sin(346.*x-224.*z)
        ridge=np.exp(-((x-.023+y*.24)/.025)**2-((y-.018)/.063)**2)
        damp=.0032*temple+.0084*crown+.0023*nape
        damp-=(.00135*wave+.0017*ridge)*(.52+.48*crown)
        a=-n*damp[:,None]
        peak=np.exp(-((x+.017)/.008)**2)
        a[:,0]+=(.0035*front+.002*fringe)*(1.-ramp(u,.039,.081))
        a[:,1]+=.0041*front+.0017*fringe
        brush=ramp(z,.031,.064)*ramp(y,.023,-.028)*ramp(u,.066,.015)
        a[:,1]+=.0071*brush-.0008*wave*brush
        a[:,2]+=.009*fringe-.006*fringe*peak-.0035*front-.0025*nape
        a[:,2]-=(.0042+.0012*np.sin(71.*y))*crown*ramp(u,.071,.023)
        a[:,2]+=.0035*front*np.tanh(x/.024)
    else:
        part=x+.039-.16*y-.003*np.sin(63.*y)
        split=np.exp(-(part/.0075)**2)*ramp(y,.142,.045)
        crest=np.exp(-((x-.011+.27*y)/.046)**2-((y-.013)/.064)**2)
        wave=np.sin(176.*x+91.*y-65.*z)+.61*np.sin(308.*x+187.*y)
        curls=(.0019*wave+.0055*crest)*(.3+.70*crown)
        a=n*(curls-.0066*split+.0026*temple+.0011*nape)[:,None]
        a[:,0]+=(.009*front+.0035*crown+.003*crest)*np.tanh(part/.013)*ramp(u,.083,.043)
        a[:,1]+=-.0031*front+.0032*fringe+.0055*split*front
        a[:,2]+=.014*crest+.005*crown-.0041*split+.0043*front-.004*nape
        a[:,2]-=.0035*temple
        a[:,2]+=.0039*fringe*np.sin(148.*x+77.*y)
        a[:,1]+=.0032*front*np.exp(-((z-.068)/.020)**2)
    if k==SWIMMER:
        cover=ramp(z,.009,.058)
        cover+=(1.-cover)*ramp(y,.053,.142)*ramp(z,-.013,.045)
        pull=(.0074+.0038*ramp(y,.05,-.015))*cover
        pull+=.0040*np.exp(-((x+.018)/.027)**2-((y+.006)/.038)**2-((z-.064)/.028)**2)
        margin=.0028*np.exp(-((x-.022)/.038)**2-((y-.123)/.040)**2-((z-.085)/.039)**2)
        margin+=.0016*np.exp(-((x+.021)/.038)**2-((y-.016)/.033)**2-((z-.086)/.028)**2)
        a+=n*(pull+margin)[:,None]
    return a*scale

def _wave(k,v,ix):
    pts=v[ix].reshape(len(ix),ix.shape[1]//3,3,3)
    line=pts.mean(2)
    x,y,z=line[:,0].T
    center=np.array((0.,-.056,.705 if k==SWIMMER else .726 if k==GUARD else .733))
    n=unit((line-center)/np.array((.079**2,.103**2,.111**2)))
    t=np.linspace(0.,1.,line.shape[1])[None,:]
    rng=np.random.default_rng(k*115+ix.shape[1])
    rnd=rng.uniform(-1.,1.,(len(ix),3))
    phase=np.sin(368.*x-257.*z+177.*y)+.54*np.sin(242.*x+319.*y)
    tuft=ramp(phase,.13,1.31)
    arch=np.sin(np.pi*t*.89)**1.57
    loose=ramp(t,.57,1.)
    if k==SWIMMER:
        height=.0018+.0009*phase+.0013*rnd[:,0]
        widen=.18+.57*tuft+.21*rnd[:,1]
        swept=.0032+.0018*phase
        flick=.0032*tuft+.0017*rnd[:,2]
    elif k==WOMAN:
        height=.0029+.0013*phase+.0017*rnd[:,0]
        widen=.16+.29*tuft+.12*rnd[:,1]
        swept=.0021*np.tanh(x/.017)+.0013*phase
        flick=.0036*tuft+.0019*rnd[:,2]
    else:
        height=.0043+.0020*phase+.0023*rnd[:,0]
        widen=.37+.40*tuft+.19*rnd[:,1]
        swept=.0037*np.tanh((x+.041)/.013)+.0023*phase
        flick=.0043*tuft+.0022*rnd[:,2]
    tip=n*(arch*height[:,None]+loose*flick[:,None])[:,:,None]
    tip[:,:,0]+=swept[:,None]*arch
    thick=widen[:,None]*ramp(t,.0,.22)
    delta=tip[:,:,None,:]+(pts-line[:,:,None,:])*thick[:,:,None,None]
    drape=(arch*.0018+loose*.0048)*(.5+tuft[:,None]+.27*rnd[:,1,None])
    wind=n*drape[:,:,None]*.38
    wind[:,:,0]+=drape*.67
    wind[:,:,1]-=drape*.43
    return delta.reshape(len(ix),-1,3),np.repeat(wind,3,axis=1)

def _forelock(ix,sk):
    rng=np.random.default_rng(6260)
    n=len(ix)
    t=np.linspace(0.,1.,ix.shape[1]//3)[None,:]
    band=np.linspace(-1.,1.,n)[:,None]
    a,b,c=rng.uniform(-1.,1.,size=(3,n,1))
    x=-1.7-25.*ramp(t,-.02,.96)+2.8*np.sin(2.51*np.pi*t+.28)+band*(6.4-2.7*t)
    x+=1.37*a+1.67*b*np.sin(np.pi*t)+1.51*c*t
    z=55.7-31.3*t-1.14*np.sin(3.*np.pi*t)+c*2.41+band*t*3.1
    y=-6.3-10.9*ramp(t,.0,.54)+1.10*np.sin(4.8*t)+.35*ramp(t,.62,1.)
    y=y-.93*b-.65*c*t
    r=rng.uniform(.148,.30,n)[:,None]*(1.-.84*ramp(t,.52,1.))
    phi=rng.uniform(-np.pi,np.pi,n)[:,None]+np.arange(3)[None,:]*(2.*np.pi/3.)
    tube=xyz(x[:,:,None]+r[:,:,None]*np.cos(phi[:,None,:]),
             y[:,:,None]+r[:,:,None]*np.sin(phi[:,None,:]),
             z[:,:,None]-.48*r[:,:,None]*np.cos(phi[:,None,:]))
    center=sk[[23,24],0].mean(0)
    return center+(tube*.001).reshape(n,-1,3)


def _whiskers(ix):
    # Short, parted moustache. This local patch fits the curved upper lip.
    # The placement follows the head, leaving the lower lip free to move.
    n=len(ix)
    rng=np.random.default_rng(86627)
    side=np.where(np.arange(n)%2,1.,-1.)
    lane=(np.arange(n)//2+rng.uniform(.04,.96,n))/(n*.5)
    t=np.linspace(0.,1.,ix.shape[1]//3)[None,:]
    root=np.maximum(.42,1.10+17.77*lane+rng.normal(0.,.57,n))
    tip=root+(.43+5.48*lane**.73)+rng.uniform(-1.50,1.05,n)
    x=side[:,None]*(root[:,None]*(1.-t)+tip[:,None]*t**1.115)
    x+=.47*np.sin(np.pi*t)*np.sin(4.3*root[:,None]+1.3)
    h=652.3-7.55*(root/19.)**1.7+rng.normal(0.,.78,n)
    lower=642.4-6.8*(tip/25.)**1.50+.74*side*lane+rng.normal(0.,.95,n)
    z=h[:,None]*(1.-t)+lower[:,None]*t
    z+=.50*np.cos(4.4*lane[:,None])*np.sin(np.pi*t)
    coeff=np.array([[-159.2294,-3.1205,-3.0251,-1.5034],
             [2.7502,3.9617,1.9505,1.046],[3.341,-9.2297,-3.2838,-1.7884],
             [.8842,1.4465,.9191,.1661],[-2.7065,-3.0243,-2.2833,-.1053],
             [.1494,.1384,.0777,-.0127],[-.3908,-.4294,-.0325,.2602]])
    y=np.polynomial.chebyshev.chebval2d(x/26.,(z-644.)/11.,coeff)
    depth=rng.uniform(.90,2.55,n)
    y+=1.05*ramp(t,.28,.00)-depth[:,None]*np.sin(np.pi*t*.93)**.69
    radius=rng.uniform(.29,.468,n)*(1.-.37*ramp(lane,.74,1.))
    r=radius[:,None]*(1.-.89*ramp(t,.54,1.))
    phi=rng.uniform(-np.pi,np.pi,n)[:,None]+np.arange(3)[None,:]*(2.*np.pi/3.)
    tube=xyz(x[:,:,None]+r[:,:,None]*np.cos(phi[:,None,:]),
             y[:,:,None]+r[:,:,None]*np.sin(phi[:,None,:]),
             z[:,:,None]+side[:,None,None]*.35*r[:,:,None]*np.cos(phi[:,None,:]))
    return (tube*.001).reshape(len(ix),-1,3)


# The visible head pass uses the existing topology and the original UVs.
# Four fields are shared by each performer and the matching trim mesh.
_FACE=('Board • features','Board • expression','Board • hair','Board • locks')
_APPEAR=[(952.,0.),(985.,1.)]
_EXPRESSION={
    626:[(961,.05),(988,.16),(1006,.44),(1011,.76),(1017,.36),(1020,.01),
         (1024,.21),(1032,-.24),(1038,-.08),(1046,.11),(1057,.02),
         (1068,.31),(1084,.13),(1105,.04),(1137,.26),(1170,-.17),(1206,.15),
         (1238,.03),(1267,.29),(1309,-.07),(1372,.21),(1401,.12),(1439,-.06)],
    627:[(963,.02),(1000,-.14),(1012,.31),(1016,.78),(1022,.36),(1025,.61),
         (1032,.08),(1040,-.26),(1052,.14),(1057,.46),(1063,.13),(1086,-.06),
         (1101,.26),(1120,.04),(1156,-.11),(1189,.47),(1225,.22),(1268,.05),
         (1308,.17),(1352,.32),(1389,.12),(1423,-.13),(1440,.08)],
    628:[(953,.04),(984,-.06),(1013,.12),(1021,.59),(1025,.36),(1031,.73),
         (1037,.24),(1043,.69),(1049,.41),(1059,.22),(1064,.51),(1083,.31),
         (1114,.13),(1158,.32),(1194,.16),(1241,.46),(1284,.05),(1326,.31),
         (1378,.59),(1412,.27),(1437,.13)]}
_SHIFT={
    626:[(951,0.),(987,.06),(996,-.25),(1005,.08),(1019,-.11),(1022,.13),
         (1028,.29),(1034,-.08),(1039,.05),(1045,-.18),(1051,.12),(1058,-.09),
         (1064,.15),(1073,-.12),(1082,.14),(1099,-.18),(1115,.09),(1131,-.06),
         (1144,.21),(1181,-.09),(1217,.22),(1246,-.12),(1266,.09),(1299,-.13),
         (1330,.16),(1356,-.08),(1394,.09),(1424,-.11),(1441,.14)],
    627:[(952,0.),(989,.19),(1003,-.08),(1010,.41),(1017,-.14),(1024,.08),
         (1030,-.50),(1037,.18),(1043,.44),(1048,-.14),(1055,.16),(1067,-.08),
         (1081,.19),(1109,-.21),(1126,.32),(1158,-.17),(1176,.14),(1208,.22),
         (1241,-.18),(1268,.33),(1298,-.14),(1330,.29),(1357,-.08),(1394,.25),
         (1423,-.14),(1440,.09)],
    628:[(956,0.),(983,.18),(1007,-.12),(1018,.13),(1025,.55),(1030,-.24),
         (1035,.15),(1042,-.06),(1047,.23),(1055,-.16),(1063,.11),(1082,.22),
         (1091,-.41),(1099,.21),(1111,.05),(1141,.26),(1168,-.09),(1192,-.18),
         (1235,.16),(1264,.4),(1290,-.18),(1319,.13),(1369,-.04),(1401,.29),
         (1434,-.09)]}


def _strand_groups(v,tris,slots):
    selected=tris[(slots>=3)&(slots<=6)]
    ends=np.arange(len(v))
    np.maximum.at(ends,selected.min(1),selected.max(1))
    last=np.flatnonzero(np.maximum.accumulate(ends)==np.arange(len(v)))
    sizes=np.diff(np.r_[-1,last])
    assert (sizes>1).sum()==986 and set(np.unique(sizes))=={1,36,39,48}
    for n in (36,39,48):
        yield n,last[sizes==n,None]+np.arange(1-n,1)


def _portrait_fields(p,obj,trim):
    k=p.k
    v=P._coords(obj)
    base,expr=_model_face(k,v,p.sk)
    waves=np.zeros_like(v)
    target=np.zeros_like(v)
    tris=_triangles(obj.data)
    slots=np.empty(len(tris),'i')
    obj.data.loop_triangles.foreach_get('material_index',slots)
    if trim:
        for n,ix in _strand_groups(v,tris,slots):
            if n==36 and k!=WOMAN:
                if k==SWIMMER:
                    narrow=np.argsort(abs(v[ix[:,0],0]+.011))[:26]
                    field=ix[narrow]
                    ix=np.delete(ix,narrow,axis=0)
                    target[field]=_forelock(field,p.sk)
                else:
                    field=ix
                    target[field]=_whiskers(field)
                # Reuse existing head-bound strands. Do not add geometry
                # or change the trim's indexing, groups or material slots.
                assert np.min(P._group(obj,P.BONES[5])[field])>.999
                base[field]=expr[field]=0.
                if k==GUARD:continue
            indices=ix.ravel()
            if k!=WOMAN:base[indices]+=_comb(k,v[indices],p.sk)
            lift,breeze=_wave(k,v,ix)
            base[ix]+=lift
            waves[ix]=breeze
    else:
        # Never apply the face field to garments or the corneas.
        skip=(0,2,7,8,9,10) if k==WOMAN else (1,6,7)
        blocked=tris[np.isin(slots,skip)].ravel()
        base[blocked]=expr[blocked]=0.
        if k!=WOMAN:
            idx=np.unique(tris[slots==5])
            base[idx]+=_comb(k,v[idx],p.sk)
    for a in (base,expr,waves,target):
        assert np.isfinite(a).all()
    return base,expr,waves,target


def _portrait_name(k):
    return 'Taking the board • portrait '+str(k)


def _portrait_tree(k):
    t=P._geo(_portrait_name(k))
    base=P._named(t,(-1480,698),_FACE[0])
    expression=P._named(t,(-1480,440),_FACE[1])
    move=_animate_value(t,'Brow and cheeks',(-1480,146),_EXPRESSION[k])
    brows=P._vec(t,(-1237,425),'SCALE',expression,move)
    features=P._vec(t,(-1021,628),'ADD',base,brows)
    tufts=P._named(t,(-1480,-129),_FACE[2])
    toss=_animate_value(t,'Loose ends',(-1480,-420),_SHIFT[k])
    wave=P._vec(t,(-1106,-103),'SCALE',tufts,toss)
    shape=P._vec(t,(-803,587),'ADD',features,wave)
    gain=_animate_value(t,'In the sunlight',(-829,308),_APPEAR,True)
    portrait=P._vec(t,(-578,546),'SCALE',shape,gain)
    if k!=WOMAN:
        # Replace a few of the old three-sided strands during the hidden
        # approach. A held key avoids sweeping a lock through either face.
        local=P._node(t,'GeometryNodeInputPosition',(-836,-369)).outputs[0]
        target=P._named(t,(-836,-99),_FACE[3])
        n=P._node(t,'ShaderNodeVectorMath',(-603,-335))
        n.operation='LENGTH'
        P._wire(t,n,0,target)
        mask=P._math(t,(-392,-330),'GREATER_THAN',n.outputs['Value'],.3)
        place=_animate_value(t,'Set the locks',(-603,-615),[(965.,0.),(966.,1.)],True)
        c=t.animation_data.action.fcurves.find(place.path_from_id('default_value'))
        c.keyframe_points[0].interpolation='CONSTANT'
        c.update()
        active=P._math(t,(-169,-349),'MULTIPLY',mask,place)
        delta=P._vec(t,(-386,-73),'SUBTRACT',target,local)
        inset=P._vec(t,(65,-69),'SCALE',delta,active)
        portrait=P._vec(t,(284,326),'ADD',portrait,inset)
    return P._finish_geo(t,portrait,609)


def _hair_surface(k,actor,trim):
    # Local material copies preserve the source cutout, UVs and transmission.
    # Keep the swimmer's dark locks together in the water sheen and leave
    # warmer, more diffuse highlights along the lifeguard's side part.
    wet=k==SWIMMER
    label='After the plunge' if wet else 'On watch'
    t=P._single_slot(actor,5,label+' • hair')
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    assert p.inputs['Base Color'].is_linked
    for n in t.nodes:
        if n.type in ('BSDF_PRINCIPLED','MIX_SHADER','OUTPUT_MATERIAL','BSDF_TRANSPARENT'):
            n.location.x+=972
    w=_animate_value(t,'Early sun',(-1069,-634),_APPEAR,True)
    co=P._node(t,'ShaderNodeTexCoord',(-1508,-952))
    along=P._vec(t,(-1270,-889),'MULTIPLY',co.outputs['Generated'],(143.,23.,181.))
    tex=P._node(t,'ShaderNodeTexNoise',(-1023,-965),'Strands')
    P._wire(t,tex,'Vector',along)
    for key,value in [('Scale',1.51),('Detail',2.1),('Roughness',.63),('Distortion',.83)]:
        tex.inputs[key].default_value=value
    noise=tex.outputs['Fac']
    gain=P._math(t,(-783,-736),'MULTIPLY_ADD',noise,.79,.592)
    tint=(.22,.24,.32) if wet else (1.52,.91,.68)
    color=P._vec(t,(-556,-661),'SCALE',tint,gain)
    mix=P._node(t,'ShaderNodeMixRGB',(126,317),'Reflected color')
    mix.blend_type='MULTIPLY'
    P._wire(t,mix,0,w)
    P._wire(t,mix,1,p.inputs['Base Color'].links[0].from_socket)
    P._wire(t,mix,2,color)
    P._wire(t,p,'Base Color',mix.outputs[0])
    for j,(key,value) in enumerate([('Roughness',.316 if wet else .431),
                                    ('Specular IOR Level',.442 if wet else .373),
                                    ('Coat Weight',.131 if wet else .038),
                                    ('Coat Roughness',.243 if wet else .342)]):
        socket=p.inputs[key]
        assert not socket.is_linked
        old=socket.default_value
        y=-421-213*j
        change=value-old
        if key=='Roughness':
            change=P._math(t,(-332,y),'MULTIPLY_ADD',noise,.188,change-.094)
        source=P._math(t,(-80,y),'MULTIPLY_ADD',w,change,old)
        P._wire(t,p,key,source)
    t.animation_data.action.name=label+' • hair'
    assert all(link.is_valid for link in t.links)
    for j in range(4):
        t=P._single_slot(trim,3+j,label+' • locks '+str(j+1))
        p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        rgb=np.array(p.inputs['Base Color'].default_value)
        shift=(.45,.49,.56) if wet else (1.11,.97,.83)
        rgb[:3]*=np.array(shift)
        for key,value in [('Base Color',rgb),('Roughness',.389-.021*j if wet else .511-.022*j),
                          ('Specular IOR Level',.409+.009*j if wet else .316+.012*j),
                          ('Coat Weight',.109 if wet else .037),('Coat Roughness',.266 if wet else .379)]:
            socket=p.inputs[key]
            assert not socket.is_linked
            old=np.array(socket.default_value) if key=='Base Color' else socket.default_value
            for f,v in [(952.,old),(985.,value),(FINISH,value),(FINISH+1.,old)]:
                socket.default_value=v
                socket.keyframe_insert(data_path='default_value',frame=f,group='Sun on the locks')
        t.animation_data.action.name=label+' • locks '+str(j+1)
        for c in t.animation_data.action.fcurves:
            for key in c.keyframe_points:
                key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
                if key.co[0]==FINISH:key.interpolation='CONSTANT'
            c.update()


def _portrait(p,objects):
    t=_portrait_tree(p.k)
    for h,o in enumerate(objects):
        fields=_portrait_fields(p,o,h==1)
        for name,a in zip(_FACE,fields):
            P._attr(o,name,a)
        if h:
            o[MARK+' • redressed strands']=int(np.sum(fields[-1][:,2]>.3)//36)
        o.data.update()
        P._before_rig(o,t)
    if p.k!=WOMAN:_hair_surface(p.k,*objects)


def _objects(sc,k):
    actor=sc.objects[FIGURE[k]]
    trim=sc.objects['Sea bathing • '+str(k)]
    assert trim.parent==actor.parent
    return actor,trim


def verify(sc):
    """Read back the contact fields and the three private actions in place."""
    summary={}
    for k in FIGURE:
        actor,trim=_objects(sc,k)
        action=actor.parent.animation_data.action
        count=int(action[MARK])
        assert count==action[MARK+' • controls'] and action.users==1
        for o in (actor,trim):
            names=[m.name for m in o.modifiers]
            before=next(i for i,m in enumerate(o.modifiers) if m.type=='ARMATURE')
            for name in (_palm_name(k),_portrait_name(k)):
                assert names.index(name)<before
                assert o.modifiers[name].node_group.animation_data.action
            for key in _FACE+_PALM[:3 if k==SWIMMER else 5]:
                attr=o.data.attributes[key]
                assert attr.domain=='POINT' and len(attr.data)==len(o.data.vertices)
        strands=int(trim[MARK+' • redressed strands'])
        assert strands=={626:26,627:148,628:0}[k]
        summary[k]={'channels':count,'restyled_strands':strands,
                    'trim_vertices':len(trim.data.vertices),'trim_polygons':len(trim.data.polygons),
                    'added_vertices':0,'added_polygons':0}
    return summary


def apply(sc):
    """Bake the board approach and the two performances at the rail once."""
    actions=[sc.objects[name].parent.animation_data.action for name in FIGURE.values()]
    if any(a.get(MARK) for a in actions):
        return verify(sc)
    counts=_motion(sc)
    for k in FIGURE:
        objects=_objects(sc,k)
        p=_sample(objects[0],k,np.array([BEGIN]))
        _hands(p,objects)
        _portrait(p,objects)
        p.rig.animation_data.action[MARK]=counts[k]
    return verify(sc)
