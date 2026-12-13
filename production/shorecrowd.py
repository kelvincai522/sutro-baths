"""The first landing and the answer from the steps.

The three performances share the original board marks. Rotations and the
two ankle solves are baked into each existing action. The close detail rides
with the original skin binding. This module is only used when building the
film. Playback needs no Python, handlers, texture files or external cache.
"""
import numpy as np
import perch as P
import footboard as B
from perch import (_x as X, _y as Y, _z as Z, _unit as unit, _norm as length,
                   _mv as move, _transpose as T, _dot as dot, _xyz as xyz,
                   _basis as basis, _path as path, _arc as arc, _pulse as pulse,
                   _ramp as ramp, _rotation as matrix)

ROLES = {517:'Sun • point  ·  517', 518:'Sun • at_rest  ·  518',
         533:'Deck • hips  ·  533'}
MARK = 'Conversations at the landing'
SPAN = {517:(233., 245., 309., 333.), 518:(233., 244., 308., 333.),
        533:(233., 248., 368., 389.)}
# Difference between the nominal deck height and the worn upper face of
# the plank actually supporting each sole, L and R in millimetres.
SUPPORT = {517:(.704,.268), 518:(.745,-.224), 533:(1.305,1.820)}

# In the local axes of the eye bones, measured at the fitted pupils.
# Best sphere center in mm, then azimuth and elevation in degrees.
PUPILS = {
    (517,23):(-.7609,-6.2653,.1021,6.8657,-5.1643),
    (517,24):(.7831,-6.2014,-.3138,-5.4450,-7.0768),
    (518,23):(-.4946,1.3021,1.2782,5.5291,-6.4555),
    (518,24):(.8391,1.3181,-.0127,-4.4509,-8.3009),
    (533,23):(-2.1501,-.8226,-.1358,.6180,-.7649),
    (533,24):(2.1150,-.7927,-.5096,.9581,-3.2999)}

# Marks sampled from the existing performances. None of these rigs is
# edited. Keeping the marks here also permits fitting one landing alone.
MARKS = {
    255: [(232,20.837,33.803,.098), (242,20.691,33.874,.140),
          (252,20.754,33.709,.168), (262,20.916,33.757,.121),
          (272,20.827,33.919,.162), (282,20.761,33.837,.199),
          (292,20.920,33.749,.183), (302,20.894,33.890,.148),
          (312,20.730,33.858,.173)],
    250: [(232,18.835,38.450,.145), (241,18.726,38.417,.087),
          (250,18.729,38.248,.128), (259,18.836,38.260,.146),
          (268,18.846,38.462,.163), (277,18.724,38.515,.107),
          (286,18.658,38.358,.158), (295,18.728,38.304,.197)],
    532: [(268,20.861,37.128,2.752), (276,20.926,37.412,2.805),
          (284,20.957,37.657,2.793), (292,20.902,37.663,2.811),
          (300,20.869,37.661,2.817), (308,20.853,37.671,2.811),
          (316,20.850,37.674,2.807), (324,20.850,37.671,2.811),
          (332,20.855,37.666,2.814), (340,20.891,37.673,2.809)],
    54:  [(315,19.537,42.733,3.102), (321,19.343,42.731,3.078),
          (327,19.132,42.714,3.084), (333,18.912,42.697,3.100),
          (339,18.932,42.691,3.106), (345,18.977,42.694,3.117),
          (351,18.997,42.705,3.122), (357,18.999,42.718,3.125),
          (363,18.966,42.724,3.128), (369,18.917,42.727,3.128),
          (375,18.851,42.729,3.119), (381,18.778,42.726,3.062),
          (387,18.671,42.721,2.828), (393,18.606,42.715,2.966)]}


def _begin(p):
    p._loc = p.loc.copy()
    p.start = p.q.copy()
    p.weight = arc(p.f,*SPAN[p.k])
    p.socket = {}


def _plant(p, keys):
    """Transfer the pelvis between planted ankles. Knees keep their bend plane."""
    x,y,z,yaw,bank = path(p.f, keys)
    w = p.weight
    shift = xyz(x,y,z)*(.001*w[:,None])
    p.loc += move(p.root,p.scale*shift)
    p.set(0, Z(yaw) @ Y(bank) @ p.oldr[:,0], w)
    pelvis = matrix(p.q[:,0])
    for j,correction in zip((10,17),SUPPORT[p.k]):
        foot = j+2
        old = p._loc + move(p.root,p.oldp[:,foot]*p.scale)
        fixed = np.mean(old,axis=0)
        fixed[2] += .001*correction
        target = old + w[:,None]*(fixed-old)
        hip = move(pelvis,p.sk[j,0])
        a = p.oldp[:,j+1]-p.oldp[:,j]
        b = p.oldp[:,foot]-p.oldp[:,j+1]
        pole = unit(a-unit(a+b)*dot(a,unit(a+b))[:,None])
        u,v = P._hinge(*p.lengths[j:j+2],B._local(p,target)-hip,pole)
        femur = basis(u,-v) @ T(basis(a,-b)) @ p.oldr[:,j]
        tibia = basis(v,u) @ T(basis(b,a)) @ p.oldr[:,j+1]
        p.set(j,T(pelvis)@femur)
        p.set(j+1,T(femur)@tibia)
        p.set(foot,T(tibia)@p.oldr[:,foot])
        p.audit['knee '+str(foot)] = np.rad2deg(np.arccos(np.clip(dot(unit(u),unit(v)),-1.,1.)))
        p.audit['support '+str(foot)] = target


def _ribs(p, keys):
    # The lower ribs lead before the clavicles follow. A tighter fold in
    # the lower back keeps the neck free to turn independently.
    for joint,lag,twist,bow,roll in ((1,0.,.232,.441,.413),
                                    (2,.63,.41,.328,.353),
                                    (3,1.43,.358,.231,.234)):
        a,b,c = path(p.f-lag,keys)
        p.set(joint,Z(twist*a) @ X(bow*b) @ Y(roll*c),p.weight)


CLEARANCE = {
    (517,1):[(232,0),(242,4.4),(252,8.4),(257,6.6),(265,.4),(276,2.1),
             (284,0),(295,.8),(302,3.),(308,10.4),(315,10.7),(323,2.5)],
    (517,-1):[(232,0),(256,0),(264,1.9),(272,2.2),(281,.25),(314,.1)],
    (518,1):[(232,0),(284,0),(291,1.6),(298,4.5),(304,.6),(316,0)],
    (518,-1):[(232,0),(242,2.6),(255,8.4),(262,7.1),(268,2.),(278,0.),
              (291,1.7),(301,6.5),(307,7.3),(317,3.7),(325,1.7)],
    (533,1):[(232,0),(246,1.1),(266,.2),(275,1.7),(284,5.7),(293,8.),
             (301,5.3),(308,0),(335,0),(356,1.6),(368,.6),(380,0)],
    (533,-1):[(232,0),(241,5.4),(258,6.7),(273,8.2),(281,4.1),(288,0),
              (302,0),(316,3.8),(326,7.3),(334,6.3),(344,1.1),(355,0),(385,0)]}


def _arm(p,side,keys):
    # Columns after frame are shoulder swing, abduction, humeral rotation,
    # elbow flexion, palm roll, wrist bend and deviation, collar lift and
    # protraction. Forearm pronation is shared across the two distal bones.
    j = 7 if side==1 else 14
    u,v,h = P._neutral(p.links,j)
    swing,out,twist,bend,spin,flex,dev,lift,forward = path(p.f,keys)
    s = side
    # Bring the forearm clear of the thighs as the free hand curls.
    out += path(p.f,CLEARANCE[p.k,s])[0]
    if p.k==533:
        out += 4.4
        twist -= 3.1
    p.set(j-1,Z(-s*forward)@Y(-s*lift),p.weight)
    p.set(j,X(-swing)@Y(-s*out)@Z(s*twist)@u,p.weight)
    p.set(j+1,u.T@X(-bend)@Z(s*.65*spin)@v,p.weight)
    p.set(j+2,v.T@Z(s*.35*spin)@X(-flex)@Y(s*dev)@h,p.weight)


def _eye_center(p):
    q,r = p.pose()
    tip = .5*(q[:,23]+q[:,24])
    c = np.mean([PUPILS[p.k,j][:3] for j in (23,24)],0)*.001
    return B._world(p,tip+move(r[:,5],c))


def _relay(p,marks):
    # Change direction in angular space. The turn past the end of the
    # springboard traverses almost 180 degrees. A linear blend there
    # would briefly direct her eyes at the ceiling.
    start = B._mark(p,5)
    def bearing(q):
        local = move(T(p.root),q-start)
        h,v = P._azimuth(local)
        return xyz(h,v,length(local))
    aim = bearing(marks[0])
    for a,b,next_mark in marks[1:]:
        aim = B._between(aim,bearing(next_mark),ramp(p.f,a,b))
    h,v,d = aim.T
    return start + move(p.root,B._gaze_direction(h,v))*d[:,None]


def _look(p,goal,keys,lag,speech,blinks):
    f,w = p.f,p.weight
    for j in (4,5,20,21,22,23,24):
        p.q[:,j] = p.start[:,j]
    q,r = p.pose()
    heading = unit(goal-B._world(p,q[:,5]))
    follow = np.column_stack([np.interp(f-lag,f,col) for col in heading.T])
    h,v = P._azimuth(move(T(r[:,3]),move(T(p.root),follow)/p.scale))
    cant,nod,turn = path(f,keys)
    h = np.clip(.82*h+turn,-61.,61.)
    v = np.clip(.81*v+nod,-36.,29.)
    total = Z(h)@X(-v)@Y(cant)
    base = np.tile([1.,0.,0.,0.],(len(f),1))
    neck = matrix(P._mix(base,total,.44))
    p.set(4,neck,w)
    p.set(5,T(neck)@total,w)
    q,r = p.pose()
    sight = 0.
    for j in (23,24):
        a = np.asarray(PUPILS[p.k,j])
        center,axis = a[:3]*.001,Z(a[3])@X(-a[4])
        yaw,pitch = P._azimuth(move(T(r[:,5]),B._local(p,goal)-q[:,j])-center)
        p.audit['eye '+str(j)] = xyz(yaw,pitch,0.)
        yaw = np.clip(yaw,-23.5,23.5)
        pitch = np.clip(pitch,-17.,13.5)
        p.set(j,Z(yaw)@X(-pitch)@axis.T,w)
        p.socket[j] = (center-move(matrix(p.q[:,j]),center))*w[:,None]
        sight += .5*pitch
    # A quick downstroke followed by a slower recovery. Keep the
    # original blinks at the boundaries and time those in the exchange
    # to the change of focus. The upper lid also tracks vertical gaze.
    closure = np.zeros_like(f)
    for when in blinks:
        closure = np.maximum(closure,arc(f,when-1.87,when,when+.64,when+3.58))
    upper = (1.-closure)*np.clip(-.393*sight,-3.61,5.68)
    p.set(21,X(upper+24.63*closure),w)
    p.set(22,X(.18*upper-8.77*closure),w)
    jaw = sum(size*pulse(f,time,width) for time,width,size in speech)
    # Let the lips meet without pressing one into the other.
    at_rest = .18+.16*pulse(f,{517:264.,518:293.,533:304.}[p.k],6.5)
    p.set(20,X(at_rest+jaw),w)
    p.audit['target'] = goal


def _question(p):
    _plant(p,[
        (232,0,0,0,0,0), (242,-19,-7,-7,-4,-1.3),
        (249,-31,-11,-11,-6.1,-2.1), (261,-13,-6,-15,-9.7,-.7),
        (272,27,6,-5,-8.1,2.1), (280,34,8,-6,-7.3,2.6),
        (286,23,-3,-10,-9.6,1.6), (296,14,-9,-8,-10.,.9),
        (308,-19,-4,-6,-6.7,-1.1), (327,0,0,0,0,0)])
    _ribs(p,[
        (232,-.5,4,3), (241,-7,7,-.7), (248,-8.6,6.1,-2.7),
        (258,-16.3,4.3,-2.2), (269,-20.7,-2.8,1.8),
        (277,-17.1,-3.4,2.4), (285,-22.4,4.7,-2.4),
        (290,-19.1,1.2,-.91), (297,-16.7,3.5,-.08),
        (310,-6.1,6.3,3.5), (324,2,2.5,0)])
    # His right hand indicates the swimmer. The palm rotates down and
    # falls away as he turns to hear the answer.
    _arm(p,-1,[
        (232,7,21,-20,68,23,2,0,0,0),
        (240,13,19,-16,65,28,4,-5,1,5),
        (245,19,17,-14,60,35,8,-5,2,7),
        (251,12,17,-11,53,12,2,1,.7,4),
        (260,1,13,-9,29,-10,-6,-1,-.5,1),
        (268,-9,10,-11,17,-13,-3,2,-1,-2),
        (278,-5,12,-8,20,-5,3,2,0,2),
        (287,6,11,-14,26,-6,5,1,3,4),
        (296,1,13,-7,18,4,1,-2,-.6,1),
        (308,2,13,-11,15,7,-4,1,-.2,1),
        (322,3,12,-9,14,1,-1,2,0,0)])
    # The nearer arm responds a beat later. Its fingers are already
    # uncurling when the forearm comes back into the conversation.
    _arm(p,1,[
        (232,3,13,-7,12,0,-2,1,0,0),
        (244,1,10,-12,21,-11,-3,2,-1,-3),
        (253,-6,11,-14,26,-19,1,2,.2,-2),
        (265,-2,14,-16,29,-12,4,3,1,1),
        (275,-3,10,-11,23,-6,2,-1,-.3,-.4),
        (282,-4,12,-20,50,-7,-7,-3,1,2),
        (288,1,14,-27,83,14,-1,-1,3,4),
        (294,5,12,-31,74,21,8,1,1,4),
        (301,1,11,-25,44,8,2,2,.2,1),
        (312,-3,10,-12,16,-8,-3,-1,.2,-2),
        (322,1,13,-9,13,4,-2,1,0,0)])


def _answer(p):
    _plant(p,[
        (232,0,0,0,0,0), (244,-14,3,-5,1,-1.4),
        (252,-7,2,-6,2.7,-.8), (263,34,-12,-12,6.1,2.8),
        (270,49,-9,-11,5.2,3.2), (277,38,-13,-8,5.7,2.4),
        (285,24,-7,-9,4.1,1.5), (298,-21,6,-5,1.1,-1.8),
        (308,-26,4,-7,-2.6,-2.), (327,0,0,0,0,0)])
    _ribs(p,[
        (232,0,1,0), (243,-5.7,4.7,-2.1), (249,-3.8,4.1,-3.8),
        (257,8.5,6.4,1.4), (263,13.6,7.7,3.5), (269,12.3,4.,4.9),
        (276,15.8,6.3,2.2), (283,12.2,3.3,-.2), (291,5.8,-2.,-3.4),
        (302,-4.,.58,-4.9), (317,2,2.6,-1.6)])
    # The open hand marks two stresses. The second is shorter and
    # articulated at the wrist, without repeating the elbow arc.
    _arm(p,1,[
        (232,-1,13,-8,12,3,-1,1,0,0),
        (243,4,11,-10,20,-4,-4,2,-1,1),
        (250,5,12,-15,36,1,-6,-3,.4,3),
        (257,8,14,-25,65,23,-8,-3,2,6),
        (263,17,16,-32,79,58,3,4,3,8),
        (268,10,14,-40,76,68,9,5,1.5,4),
        (272,8,13,-41,73,51,-1,1,.5,4),
        (276,12,14,-35,79,39,8,2,1.2,6),
        (282,9,13,-32,62,24,1,1,.5,4),
        (289,4,15,-19,37,-9,-8,-2,0,1),
        (298,-6,11,-11,17,-15,-4,-1,-1,-2),
        (307,-1,12,-9,23,-7,1,3,-1,-1),
        (321,0,14,-8,13,2,-2,1,0,0)])
    _arm(p,-1,[
        (232,-2,13,-8,10,2,-1,1,0,0),
        (245,3,11,-12,21,-8,3,2,.7,1),
        (254,1,10,-14,16,-5,.8,-1,-1,-1),
        (264,-5,13,-7,14,-10,-5,-1,-2,-4),
        (273,2,15,-6,19,-9,-3,1,.4,-1),
        (281,3,14,-14,19,4,-.4,1,1.4,.4),
        (293,4,10,-12,27,9,2,1,2,3),
        (305,-6,10,-10,17,1,1,1,0,0),
        (320,-2,13,-8,10,0,-2,1,0,0)])


def _companions(a,b):
    _question(a)
    _answer(b)
    f = a.f
    far = path(f,MARKS[255]).T
    # Resolve the shared eye line after each head has turned. One checks
    # the other man's hand, looks up, then answers.
    for _ in range(3):
        one,two = _eye_center(a),_eye_center(b)
        hand = B._mark(a,16)
        g = _relay(a,[far,(245.2,255.1,two),(299.4,309.,far)])
        h = _relay(b,[hand,(245.,253.5,one),(284.7,292.4,B._mark(a,9)),
                      (293.8,301.,one)])
        _look(a,g,[(236,-3,-2,-1),(243,1,-4,-3),(253,4,2,3),
                   (265,3,1,2),(273,1,4,-1),(282,6,2,1),
                   (286,4,-6,2),(291,3,1,1),(296,2,-1,1),
                   (305,-1,3,2),(321,0,-2,1)],1.76,
              [(240,2.3,3.8),(244.1,1.75,2.4),(285.9,2.,4.2),
               (290.34,1.8,5.4),(295.,2.,2.6)],(250.9,302.8))
        _look(b,h,[(236,1,1,1),(245,-4,-1,1),(254,-6,1.8,-1.4),
                   (260,-4,2.5,-2.5),(264,-2,-4.9,2.4),(270,-2,2.3,.6),
                   (275,2,-3.2,-1),(281,3,1.5,-3.6),(288,6,1.35,-2.37),
                   (295,3,-2,3),(303,-3,-2,2),(320,2,2,1)],1.38,
              [(254.,1.82,2.9),(258.71,1.72,2.1),(263.2,2.24,5.5),
               (268.8,2.12,2.74),(274.7,2.33,4.5),(278.3,1.57,2.2)],
              (234.1,280.9,317.1))


def _on_steps(p):
    f = p.f
    _plant(p,[
        (232,0,0,0,0,0), (245,-12,-4,-5,-2,-1),
        (258,-31,-13,-8,-4,-2.1), (268,-28,-9,-9,-4.7,-2.6),
        (278,-33,-7,-6,-3.8,-2.3), (287,-17,-5,-10,2,-1.2),
        (298,28,-3,-13,8.7,2.4), (307,42,2,-8,9.3,2.7),
        (316,36,-8,-11,8,2.4), (325,31,-5,-6,6.8,1.8),
        (333,4,1,-12,.6,.8), (344,-26,-6,-14,-8,-1.9),
        (355,-41,-8,-9,-11.4,-2.6), (366,-37,-4,-8,-10.3,-2.7),
        (378,-20,-3,-6,-7.2,-1.5), (389,0,0,0,0,0)])
    _ribs(p,[
        (232,-2,2,-1), (246,-5,9,-3.9), (256,-9,13,-4.2),
        (267,-6.2,9.4,-2.3), (277,-8.,10.6,-3.2), (285,-3.,6.,-1.),
        (296,14.,1.,3.), (306,22.,-2.,4.8), (314,19.7,2.4,1.2),
        (320,21.,-.4,2.8), (326,16.,1.7,1.9), (335,-4.,-.1,-2.1),
        (346,-21.,3.7,-3.4), (356,-26.,5.7,-4.7), (367,-23.,4.9,-3.4),
        (378,-21,5,-3), (389,-22.,4.,-3.)])
    # She inclines towards the water, releases her left wrist, then
    # raises the open hand a little when the man on the stair speaks.
    _arm(p,1,[
        (232,-15,27,-20,74,-5,-28,15,0,-4),
        (245,-6,21,-13,49,-11,-16,7,.5,-1),
        (256,10,16,-14,44,-24,-4,4,1,1.6),
        (265,17,15,-15,46,-44,6,1,1.7,4.4),
        (273,12,15,-14,39,-32,3,-2,.6,2),
        (284,0,16,-10,29,-8,-4,1,-1,-1),
        (293,-9,14,-6,24,2,-6,3,-2,-2),
        (301,-4,19,-11,44,-13,-9,2,1,3),
        (310,8,20,-24,78,25,-3,5,3.3,5.7),
        (316,14,17,-28,84,44,3,3,4,7),
        (321,9,16,-34,80,36,-4,1,2.7,4),
        (326,10,14,-37,82,22,7,3,2.4,4),
        (335,5,15,-27,51,-4,1,2,1,4),
        (345,4,15,-14,34,-9,-2,0,.6,2),
        (358,2,14,-9,29,-12,-3,1,-.5,1),
        (367,0,18,-12,41,-8,-9,4,1,2),
        (380,-23,20,-2,72,-5,-19,11,0,-2),
        (389,-31,16,3,77,-5,-19,14,0,-4)])
    _arm(p,-1,[
        (232,-9,27,-26,70,-6,-28,15,0,-4),
        (245,-7,23,-24,61,-5,-19,11,0,-2),
        (257,1,19,-17,47,-2,-15,6,-2,-2),
        (270,-4,16,-12,42,-6,-6,3,-1.3,-3),
        (283,1,17,-21,52,6,-8,4,1,1),
        (292,9,16,-29,63,12,3,2,1.8,6),
        (302,5,13,-25,65,19,6,-2,1.4,5),
        (310,3,15,-22,47,12,3,1,-.5,3),
        (320,-6,16,-13,31,3,-5,1,-.7,-1.8),
        (331,-9,14,-8,25,-9,-3,1,0,-3),
        (343,8,19,-19,47,7,-5,3,2,4),
        (352,14,15,-22,62,19,2,-2,3,5),
        (363,7,15,-24,55,13,-6,2,1.1,3),
        (374,6,21,-36,65,-3,-17,8,1,1),
        (389,15,28,-54,68,-5,-31,15,0,-4)])
    goal = _relay(p,[path(f,MARKS[250]).T,
                     (280.8,295.9,path(f,MARKS[532]).T),
                     (324.5,349.1,path(f,MARKS[54]).T)])
    _look(p,goal,[(234,-1,1,2),(245,-3,.4,-3),(253,-5,-2,2),
                  (265,-5,3,1),(277,-3,-1,-2),(285,-1,1,1),
                  (294,3,2,2),(302,4,3,1),(309,2,1,-1),
                  (315,-3,-5,2),(319,-2,1.5,1),(324,1,-2,2),
                  (331,4,2,-1),(343,-1,-5,-2),(354,-4,3,-1),
                  (363,-5,2,0),(377,-4,-.7,1)],1.59,
          [(314.7,2.28,3.6),(319.6,1.7,2.8),(324.2,2.38,5.2),
           (329.3,1.91,2.5)],(258.7,291.2,334.4,373.1))


# For each hand, zero is an open palm, one a loose hand, two the onset
# of a fist. The pinky, ring, middle and index have separate bend axes.
# The tension follows a gesture by one or two frames.
CURL = {
    (517,1):[(232,.5),(241,.89),(252,1.44),(261,1.28),(272,1.55),
             (278,1.18),(285,.71),(290,.23),(296,.5),(302,1.22),
             (311,1.53),(321,.88)],
    (517,-1):[(232,.4),(240,.61),(245,.18),(250,.47),(257,1.45),
              (266,1.73),(273,1.27),(287,.92),(296,1.23),(310,.98)],
    (518,1):[(232,.76),(243,1.42),(249,1.09),(257,.68),(263,.1),
             (268,.53),(272,.79),(276,.28),(284,.77),(292,1.49),
             (301,1.14),(314,.76)],
    (518,-1):[(232,.7),(242,1.21),(252,1.48),(263,.96),(273,1.1),
              (283,1.36),(295,1.63),(304,1.19),(317,.93)],
    (533,1):[(232,.55),(242,1.03),(253,1.35),(259,.77),(265,.24),
             (269,.33),(278,1.02),(289,1.55),(302,1.29),(313,.57),
             (317,.21),(322,.62),(327,.31),(338,1.1),(349,1.39),
             (361,1.14),(371,.78),(384,.53)],
    (533,-1):[(232,.47),(245,.97),(262,1.24),(276,1.57),(284,1.1),
              (293,.49),(300,.61),(311,.96),(324,1.26),(333,1.53),
              (345,.81),(352,.24),(363,.69),(375,.78),(385,.49)]}


def _fingers(q,side,curl):
    # t points down the middle finger, u towards the thumb and h into
    # the grasp. Coordinates are in metres on a standard 192 mm hand.
    t,u,h = q.T.copy()
    u *= side
    advance = ramp(t,.042,.101)
    thumb = ramp(u,.017+.024*advance,.068+.008*advance)*ramp(t,.009,.046)
    index = ramp(u,.009,.020)
    outer = ramp(u,-.006,-.016)
    little = ramp(u,-.028,-.036)
    ring = outer-little
    middle = 1.-outer-index
    def per_finger(a,b,c,d):
        return a*index + b*middle + c*ring + d*little

    # Distal joint first so that each preceding phalanx carries the
    # next. Flex the ulnar fingers further and let the index lead.
    x,z = t.copy(),h.copy()
    hinges = ((.159,.164,.157,.134, .003, 1.5,5.7),
              (.134,.137,.132,.113, .001, 3.6,13.2),
              (.096,.095,.092,.086, .000, 3.2,9.8))
    for a,b,c,d,off,initial,flex in hinges:
        pivot = per_finger(a,b,c,d)
        pad = per_finger(-.017,-.013,-.008,.000) + off
        amp = per_finger(.66,1.,1.13,1.22)
        angle = (initial+flex*curl)*amp*ramp(t,pivot-.008,pivot+.008)
        rad = np.deg2rad(angle)
        r,y = x-pivot,z-pad
        x = pivot+np.cos(rad)*r-np.sin(rad)*y
        z = pad+np.sin(rad)*r+np.cos(rad)*y
    palm = per_finger(.031,.001,-.021,-.038)
    close = per_finger(-3.4,-.54,1.89,3.37)*(.31+.37*curl)
    angle = np.deg2rad(close*ramp(t,.084,.106))
    r,y = x-.092,u-palm
    a = .092+np.cos(angle)*r-np.sin(angle)*y
    b = palm+np.sin(angle)*r+np.cos(angle)*y
    digits = xyz(a,b,z)

    # Opposition and then flexion at the thumb tip, about its own
    # metacarpal. The right thumb starts farther from the palm.
    x,y,z = t.copy(),u.copy(),h.copy()
    for ta,ua,turn,flex in ((.083,.068,4.,3.),(.055,.043,11.,7.6)):
        amount = ramp(t,ta-.012,ta+.017)
        ang = np.deg2rad(-(turn+flex*curl+(3.6 if side<0 else 0.))*amount)
        r,v = x-ta,y-ua
        x = ta + np.cos(ang)*r - np.sin(ang)*v
        y = ua + np.sin(ang)*r + np.cos(ang)*v
    z += (.004+.0074*curl)*ramp(t,.035,.098)
    result = B._between(digits,xyz(x,y,z),thumb)
    result[:,1] *= side
    return result


def _axes(p,vertices,weights,j,side):
    # Orient the palm from the fitted skeleton and the fingertips in
    # bind space. The same frame is used for highlights on the skin.
    h = P._neutral(p.links,j-2)[-1]
    points = (vertices[weights>.76]-p.sk[j,0])@h.T
    long = unit(points[points[:,2]<points[:,2].min()+.0042].mean(0))
    n = np.linalg.svd(points-points.mean(0),full_matrices=False)[2][-1]
    if n[0]*side>0.:
        n = -n
    across = unit(np.cross(n,long))
    return h.T@np.column_stack((long,across,np.cross(long,across)))


def _hand_detail(p,v,w,axis,j,s):
    sel = w>.67
    scale = p.lengths[j]/.103
    q = (v[sel]-p.sk[j,0])@axis/scale
    gain = ramp(w[sel],.67,.98)*ramp(q[:,0],.019,.045)
    prior = q
    for alpha,label in enumerate(('Open','Rest','Gather')):
        pose = _fingers(q,s,alpha)
        d = np.zeros_like(v)
        d[sel] = ((pose-prior)*gain[:,None])@axis.T*scale
        yield label+(' L' if s>0 else ' R'),d
        prior = pose


def _cloth(v):
    # This dress has a separate outer skirt and a light welt on its
    # bottom edge. Both follow the same field. Leave the bloomers and
    # stockings free to travel with the knees underneath.
    assert len(v)==23641
    mask = np.zeros(len(v))
    mask[20099:20459] = 1.
    mask[20747:22395] = 1.
    x,y,z = v.T
    w = mask*ramp(z,.045,-.311)
    zero = np.zeros_like(x)
    yield 'Across the hem',xyz(w,zero,zero)
    yield 'Front swing',xyz(zero,w,zero)
    yield 'Skirt turn',xyz(-w*(y+.022),w*x,zero)
    # A very small upward response and a softer corrugation of the
    # bottom welt when the direction of the swing reverses.
    theta = np.arctan2(x,-y-.022)
    fluting = np.sin(5.*theta+.43)+.46*np.sin(11.*theta-.4)
    yield 'Hem relief',xyz(w*x*fluting*1.2,w*y*fluting*1.2,w*(1.+.61*fluting))


def _swing(p):
    # Damped response to hip travel, with a separate torsional mode.
    # The hem hangs back on the turn and catches up after the shoulders.
    center = move(T(p.root),p.loc-p.loc[0])
    pelvis = matrix(p.q[:,0])
    angle = np.arctan2(pelvis[:,1,0],pelvis[:,0,0])
    target = xyz(center[:,0],center[:,1],angle)
    d = np.zeros_like(target)
    velocity = np.zeros(3)
    point = target[0].copy()
    omega = np.array([8.5,9.5,11.5])
    damping = np.array([.71,.65,.68])
    for i,dt in enumerate(np.diff(p.f)/24.,1):
        acc = omega**2*(target[i]-point)-2.*omega*damping*velocity
        velocity += dt*acc
        point += dt*velocity
        d[i] = point-target[i]
    x,y,yaw = d.T
    u = .0134*np.tanh(44.*x)*p.weight
    v = .0079*np.tanh(41.*y)*p.weight
    twist = .057*np.tanh(13.7*yaw)*p.weight
    relief = .0023*((u/.0134)**2+.68*(twist/.057)**2)
    return dict(zip(HEM,(u,v,twist,relief)))


# Gentle pressure in the hollow beneath each shoulder. The original
# sleeves are cut wide and would otherwise pass through the side seams
# when the elbow comes in. The inner cuff compresses with the ribs.
PRESS = {517:(.0064,.0065), 518:(.003,.0035), 533:(.020,.037)}


def _underarm(p,v,weights):
    x,y,z = v.T
    width,depth = PRESS[p.k]
    shift = np.zeros_like(v)
    for j,side in ((7,1),(14,-1)):
        s = x*side
        w = weights[j]
        arm = unit(p.links[j])
        direction = unit(np.array((side,0.,0.))-arm*(side*arm[0]))
        t = (v-p.sk[j,0])@arm
        h = (v-p.sk[j,0])@direction
        sleeve = ramp(t,.016,.066)*ramp(t,.224,.142)*ramp(w,.38,.92)
        sleeve *= ramp(h,.021,-.058)
        sidewall = ramp(s,.061,.147)*ramp(s,.211,.176)*ramp(w,.51,.15)
        sidewall *= ramp(y,-.147,-.075)*ramp(y,.113,.046)
        sidewall *= ramp(z,.19,.307)*ramp(z,.472,.39)
        shift += (sleeve*depth)[:,None]*direction
        shift[:,0] -= side*width*sidewall
        if p.k==533:
            # Ease the two small pleats where the round sleeve joins
            # the bodice. Leave the long outside edge of the sleeve free.
            local = xyz(s,y,z)
            tuck = pulse(length(local-(.1707,-.093,.4314)),0.,.0081)
            crest = pulse(length(local-(.1626,-.099,.4478)),0.,.012)
            shift[:,1] += .0022*tuck
            shift[:,2] += .0014*tuck
            shift[:,0] += side*.00144*crest
    return shift


# Expression tracks, with the relaxed corners and brow arriving at
# different times. The third value is the rounding of the lips.
EXPRESSION = {
    517:[(232,0,0,0), (240,.32,.15,.21), (244,.53,.18,.67),
         (249,.39,.12,.26), (254,.06,.1,.05), (262,.14,.19,0),
         (271,-.07,.42,0), (278,.27,.58,.1), (284,.9,.81,.52),
         (287,.66,.92,.23), (290,.23,.76,.02), (294,.18,.59,.71),
         (298,.1,.71,.24), (305,-.18,.24,.06), (319,.07,.1,0)],
    518:[(232,0,0,0), (242,-.14,.26,.05), (250,.51,.4,.09),
         (254,.79,.61,.23), (259,.53,.65,.49), (264,.06,.8,.08),
         (268,.21,.62,.74), (271,.48,.7,.32), (275,.32,.83,.09),
         (279,.27,.56,.48), (282,.07,.52,.05), (290,.02,.48,0),
         (297,.68,.77,0), (303,.46,.92,.06), (314,.18,.34,.04)],
    533:[(232,0,0,0), (248,-.13,.07,.1), (263,.09,.11,.16),
         (277,-.36,-.11,.09), (284,.08,.04,.17), (290,.31,.13,.04),
         (298,.91,.27,.13), (305,.43,.54,.03), (312,.54,.92,.04),
         (315,.11,.83,.43), (319,.36,.67,.22), (322,.46,.84,.03),
         (325,.09,.76,.22), (329,.22,.72,.78), (333,.38,.67,.16),
         (343,.57,.29,.02), (358,.21,.13,.09), (372,-.06,.09,.11),
         (382,.05,.19,.02)]}

FACE = ('Brow lift','Smile and cheek','Lip rounding')
HAIR = ('Side part','Loose strands')
HEM = ('Across the hem','Front swing','Skirt turn','Hem relief')
TEETH = 'Lip clearance'


def _expression(p,v,labels,body):
    eye = p.sk[[23,24],0].mean(0)
    scale = p.lengths[5]/.18755
    x,y,z = ((v-eye)/scale).T
    u = abs(x)
    # Face and both brow meshes. On the trim mesh the same field moves
    # the brow hairs and individual beads sitting against the skin.
    skin = np.isin(labels,(1,5) if p.k==533 else (0,4)) if body else (
        (labels<=2)|(labels==7))
    front = skin*ramp(y,.033,.002)*ramp(u,.088,.056)
    side = np.tanh(x/.009)
    asym = 1.+({517:.18,518:-.23,533:.19}[p.k])*side
    high = .0115 if p.k==533 else .0092
    brow = pulse(u,.031,.031)*pulse(z,high,.017)*front
    brow *= ramp(z,-.003,.008)*asym
    yield FACE[0],xyz(.00063*side*brow,-.00062*brow,.00376*brow)*scale

    line = -.0664 if p.k==533 else -.0696
    corner = pulse(u,.025,.014)*pulse(z,line,.014)*front
    cheek = pulse(u,.042,.022)*pulse(z,line+.028,.021)*front
    corner *= 2.-asym
    yield FACE[1],xyz(side*(.00205*corner+.00084*cheek),
                      .00085*corner-.00154*cheek,
                      .00385*corner+.00203*cheek)*scale
    lips = pulse(z,line,.012)*pulse(x,0.,.022)*front*ramp(y,-.014,-.026)
    yield FACE[2],xyz(-.00172*side*lips,-.00225*lips,
                      .00034*lips*np.tanh((z-line)/.004))*scale


def _part(p,v):
    # Style existing geometry in the same frame as the cutout below it.
    # One man's hair lies flat against the occiput. The other has a
    # shallow side part and a wave swept away from the forehead.
    eye = p.sk[[23,24],0].mean(0)
    scale = p.lengths[5]/.18755
    x,y,z = ((v-eye)/scale).T
    dome = ramp(z,-.018,.092)
    front = ramp(y,.109,.005)*ramp(z,.007,.052)
    nape = ramp(y,.121,.174)*ramp(z,.061,-.018)
    n = unit(xyz(1.44*x,y-.078,.91*(z-.012)))
    if p.k==517:
        furrow = pulse(x+.024-.233*y,.0,.0081)*ramp(y,.16,.033)
        ridge = pulse(x+.049-.17*y,.0,.027)
        wave = np.sin(257.*x+51.*y+82.*z)+.57*np.sin(383.*x+179.*y)
        d = n*((.0009*wave+.0032*ridge-.0016*furrow)*dome)[:,None]
        d[:,0] -= .0026*front+.0014*dome
        d[:,1] += .0023*front
        d[:,2] += .003*front+.0046*nape-.0017*dome
    else:
        part = x+.039-.22*y-.004*np.sin(62.*y)
        furrow = pulse(part,.0,.0096)*ramp(y,.121,.026)
        crest = pulse(x+.24*y,.022,.043)*pulse(y,.011,.079)
        wave = np.sin(156.*x-116.*y+33.*z)+.35*np.sin(289.*x+118.*z)
        d = n*((.0016*wave+.0072*crest+.0011-.0034*furrow)*dome)[:,None]
        d[:,0] += .0046*front+.0021*dome
        d[:,1] -= .0026*front+.0016*crest*dome
        d[:,2] += .0032*dome+.0034*crest*front-.0026*furrow*dome
    # Leave the fine edge on the temples and forehead anchored. At
    # the back keep a layer of hair over the high point of the skull.
    wet = p.k==517
    edge = np.maximum(ramp(z,.019,.066),.79*nape*ramp(y,.157,.175))
    d *= edge[:,None]*(.91 if wet else .72)
    lift = dot(n,d)
    margin = (.00171 if wet else .00141)*edge
    d += n*np.maximum(0.,margin-lift)[:,None]
    return d*scale


def _locks(p,v,tris,slots,labels,body):
    comb = np.zeros_like(v)
    loose = np.zeros_like(v)
    on = labels==5 if body else (labels>=3)&(labels<=6)
    comb[on] = _part(p,v[on])
    if not body:
        for n,idx in B._strand_groups(v,tris,slots):
            # Follow the centerline of each of the original tapered
            # three-sided strands. Keep its roots on the scalp.
            x = v[idx].reshape(len(idx),n//3,3,3)
            line = x.mean(axis=2)
            u = np.linspace(0.,1.,n//3)[None,:]
            a,b,c = line[:,0].T
            group = np.sin(259.*a+123.*b-171.*c)+.48*np.sin(319.*a-165.*b)
            phase = np.sin(np.arange(len(idx))*37.057+p.k)
            rise = np.sin(u*2.71)**1.84
            tips = ramp(u,.57,1.)
            head = p.sk[5,0]+np.array((0.,-.022,.085))*(p.lengths[5]/.18755)
            normal = unit((line-head)*np.array((1.51,1.,.82)))
            volume = (.00137+.0009*group+.00051*phase)[:,None]*rise
            volume += (.0014*group+.0011*phase)[:,None]*tips
            lift = normal*volume[:,:,None]
            lift[:,:,0] += (.0014*phase+.0016*group)[:,None]*tips
            lift *= 1.39 if p.k==518 else .91
            comb[idx] += np.repeat(lift,3,axis=1)
            wave = xyz(.0023+.00051*group,-.0014+.0009*phase,.0013*group)
            loose[idx] = np.repeat(wave[:,None]*tips[:,:,None],3,axis=1)
    yield HAIR[0],comb
    yield HAIR[1],loose


def _jersey(p,v,labels,body):
    # The neck and arm piping lie on the same surface as the knitted
    # straps. Snug them both towards the curved top of the shoulder.
    if p.k==533 or not body:
        return 0.
    x,y,z = (v/(p.lengths[5]/.18755)).T
    n = unit(xyz(x*(.32+.20*ramp(abs(x),.069,.149)),
                 (y+.010)*(.86+.49*ramp(y,-.021,.057)),
                 np.maximum((z-.402)*.59,0.)))
    depth = (.0069-.00095*ramp(z,.478,.545))*ramp(z,.331,.496)
    return -n*((labels>=6)*depth)[:,None]


def _fields(p,v,weights,axes,body,tris,slots):
    labels = np.full(len(v),-1,'i')
    np.maximum.at(labels,tris.ravel(),np.repeat(slots,3))
    for s,j in ((1,9),(-1,16)):
        yield from _hand_detail(p,v,weights[j],axes[s],j,s)
    yield 'Jersey give',_underarm(p,v,weights)+_jersey(p,v,labels,body)
    yield from _expression(p,v,labels,body)
    if body:
        # Keep the incisors behind the inner lip and move the palate
        # with them. All three heads have slightly different profiles.
        base = 4 if p.k==533 else 3
        distance = {517:.00104,518:.00148,533:.00408}[p.k]
        fit = np.zeros_like(v)
        fit[labels==base,1] = distance
        fit[labels==base-1,1] = distance+.00073
        yield TEETH,fit
    if p.k!=533:
        yield from _locks(p,v,tris,slots,labels,body)
    if p.k==533 and body:
        yield from _cloth(v)


def _controls(p):
    result = {}
    for s in (1,-1):
        amount = path(p.f,CURL[p.k,s])[0]
        for name,u in [('Open',1.),('Rest',np.clip(amount,0.,1.)),
                       ('Gather',np.clip(amount-1.,0.,1.))]:
            result[name+(' L' if s>0 else ' R')] = p.weight*u
    a,b,c,d = SPAN[p.k]
    result['Jersey give'] = arc(p.f,a,a+7.7,d-8.2,d)
    result[TEETH] = arc(p.f,a,a+5.1,d-5.8,d)
    for label,value in zip(FACE,path(p.f,EXPRESSION[p.k])):
        result[label] = p.weight*value
    if p.k==533:
        result.update(_swing(p))
    else:
        # The loose ends lag changes of heading. The shorter wet
        # crop moves less than the raised part opposite it.
        turn = p.pose()[1][:,5,0,1]
        sway = np.gradient(turn,p.f)
        end = np.interp(p.f-1.42,p.f,sway)
        result[HAIR[0]] = arc(p.f,a,a+13.,c+1.,d)
        result[HAIR[1]] = (.47 if p.k==517 else .81)*p.weight*np.tanh(18.*end)
    return result


def _keys(curve,rows):
    import bpy
    # All the source pose controls are linear. Preserve that property at
    # the cut points as well as in the new quarter-frame samples.
    assert np.isfinite(rows).all() and np.min(np.diff(rows[:,0]))>.008
    mode = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    keys = curve.keyframe_points
    if keys:
        keys.clear()
    keys.add(len(rows))
    keys.foreach_set('co',np.ascontiguousarray(rows,'f').ravel())
    keys.foreach_set('interpolation',np.full(len(rows),mode,'i'))
    curve.update()
    assert len(keys)==len(rows)


def _bake(p):
    action = p.rig.animation_data.action
    assert action.users==1 and MARK not in action

    def splice(key,before,after):
        change = np.abs(after-before)
        axes = np.flatnonzero(np.max(change,axis=0)>9.e-7)
        if not len(axes):
            return 0
        assert np.max(change[[0,-1]])<1.e-5,(p.k,key)
        after[[0,-1]] = before[[0,-1]]
        if after.shape[1]==4:
            assert np.min(dot(after[1:],after[:-1]))>.97,(p.k,key)
        if key not in p.channels:
            axes = np.arange(after.shape[1])
            p.channels[key] = {i:action.fcurves.new(key,index=int(i)) for i in axes}
        for i in axes:
            curve = p.channels[key][i]
            rows = np.column_stack((p.f,after[:,i]))
            if curve.keyframe_points:
                assert all(pt.interpolation=='LINEAR' for pt in curve.keyframe_points)
                old = P._keys(curve)
                rows = np.vstack((old[old[:,0] < p.f[0]-.01],rows,
                                  old[old[:,0] > p.f[-1]+.01]))
            _keys(curve,rows)
        return len(axes)

    # The local rest matrices have finite precision. Transform only
    # the rotation difference so the two end samples are exact copies.
    count = splice('location',p._loc,p.loc)
    delta = p.q-p.orig
    delta[:,:,1:] = np.einsum('bji,tbj->tbi',p.rest,delta[:,:,1:])
    for j,key in enumerate(p.paths):
        count += splice(key,p.raw[:,j],p.raw[:,j]+delta[:,j])
    for j,offset in p.socket.items():
        eye = p.rig.pose.bones[P.BONES[j]]
        key = eye.path_from_id('location')
        assert key not in p.channels and max(abs(x) for x in eye.location)<1.e-7
        count += splice(key,np.zeros_like(offset),offset@p.rest[j])
    action.update_tag()
    p.rig.update_tag()
    action[MARK] = count


def _name(k):
    return 'Hands and costume • '+str(k)


def _track(tree,label,position,f,control):
    assert np.max(abs(control[[0,-1]]))<1.e-9
    out = P._node(tree,'ShaderNodeValue',position,label).outputs[0]
    out.default_value = 0.
    out.keyframe_insert(data_path='default_value',frame=float(f[0]),group=label)
    curve = tree.animation_data.action.fcurves.find(out.path_from_id('default_value'))
    _keys(curve,np.column_stack((f,control)))
    return out


def _details(p,objects):
    # Animate fields before dual-quaternion skinning. The costume and
    # the fine details share the same controls and anatomical axes.
    controls = _controls(p)
    tree = P._geo(_name(p.k))
    values = []
    for i,(label,u) in enumerate(controls.items()):
        h = 190-360*i
        a = P._named(tree,(-810,h),label)
        b = _track(tree,label,(-810,h-198),p.f,u)
        values.append(P._vec(tree,(-530,h),'SCALE',a,b))
    x = -295
    while len(values)>1:
        values = [(P._vec(tree,(x,190-i*345),'ADD',a,values[i+1])
                   if i+1<len(values) else a)
                  for i,a in enumerate(values) if i%2==0]
        x += 216
    P._finish_geo(tree,values[0],x)

    for idx,obj in enumerate(objects):
        if obj.data.users>1:
            obj.data = obj.data.copy()
        v = P._coords(obj)
        weights = {j:P._group(obj,P.BONES[j]) for j in (7,9,14,16)}
        if idx==0:
            axes = {s:_axes(p,v,weights[j],j,s) for s,j in ((1,9),(-1,16))}
        tris = B._triangles(obj.data)
        slots = np.empty(len(tris),'i')
        obj.data.loop_triangles.foreach_get('material_index',slots)
        for label,d in _fields(p,v,weights,axes,idx==0,tris,slots):
            assert label in controls and np.isfinite(d).all()
            P._attr(obj,label,d)
        obj.data.update()
        P._before_rig(obj,tree)


def _sheen_slots(body,trim):
    yield body,5
    for j in range(3,7):
        yield trim,j


def _sheen(k,body,trim):
    # Keep the original UVs, colors, image data and transparency. Only
    # adjust highlight width and intensity on these private copies.
    wet = k==517
    for obj,index in _sheen_slots(body,trim):
        title = 'Wet side part' if wet else 'Brushed back'
        title += (' • crown' if obj==body else ' • lock '+str(index-2))
        tree = P._single_slot(obj,index,title)
        shader = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        if obj==body:
            values = {'Roughness':.449 if wet else .513,
                      'Specular IOR Level':.397 if wet else .345}
        else:
            tone = index-3
            values = {'Roughness':(.439 if wet else .512)-.014*tone,
                      'Specular IOR Level':(.368 if wet else .307)+.008*tone,
                      'Coat Weight':.049 if wet else .023,
                      'Coat Roughness':.253 if wet else .348}
        a,b,c,d = SPAN[k]
        for key,finish in values.items():
            socket = shader.inputs[key]
            assert not socket.is_linked
            start = socket.default_value
            for frame,value in ((a,start),(b,finish),(c,finish),(d,start)):
                socket.default_value = float(value)
                socket.keyframe_insert(data_path='default_value',frame=frame,group=title)
        action = tree.animation_data.action
        action.name = title
        for curve in action.fcurves:
            for pt in curve.keyframe_points:
                pt.interpolation = 'BEZIER'
                pt.handle_left_type = pt.handle_right_type = 'AUTO_CLAMPED'
            curve.update()


def _objects(sc,k):
    body = sc.objects[ROLES[k]]
    trim = sc.objects['Sea bathing • '+str(k)]
    assert body.parent==trim.parent
    return body,trim


def verify(sc):
    """Inspect the saved actions, contact fields and modifier ordering."""
    result = {}
    for k in ROLES:
        body,trim = _objects(sc,k)
        action = body.parent.animation_data.action
        assert action.users==1 and action[MARK]>70
        nodes = body.modifiers[_name(k)].node_group
        assert nodes==trim.modifiers[_name(k)].node_group
        assert all(link.is_valid for link in nodes.links)
        fields = [node.label for node in nodes.nodes if node.type=='VALUE']
        curves = nodes.animation_data.action.fcurves
        assert len(fields)==len(curves)==(15 if k==533 else 13)
        n = int(4*(SPAN[k][-1]-SPAN[k][0]))+1
        for curve in curves:
            keys = curve.keyframe_points
            assert len(keys)==n and keys[0].co[1]==keys[-1].co[1]==0.
            assert keys[0].co[0]==SPAN[k][0] and keys[-1].co[0]==SPAN[k][-1]
        for obj in body,trim:
            stack = [mod.name for mod in obj.modifiers]
            arm = next(i for i,mod in enumerate(obj.modifiers) if mod.type=='ARMATURE')
            assert stack.index(_name(k)) < arm
            for label in fields:
                if obj==trim and label in (*HEM,TEETH):
                    continue
                field = obj.data.attributes[label]
                assert field.domain=='POINT' and len(field.data)==len(obj.data.vertices)
        if k!=533:
            for obj,index in _sheen_slots(body,trim):
                mat = obj.material_slots[index].material
                assert mat.users==1
                tree = mat.node_tree
                assert all(link.is_valid for link in tree.links)
                for curve in tree.animation_data.action.fcurves:
                    keys = curve.keyframe_points
                    assert len(keys)==4 and keys[0].co[1]==keys[-1].co[1]
        result[k] = dict(channels=int(action[MARK]),controls=len(fields),
                         start=int(SPAN[k][0]),end=int(SPAN[k][-1]))
    return result


def apply(sc):
    """Stage the three private performances without changing the other bathers."""
    people = {k:_objects(sc,k) for k in ROLES}
    if any(body.parent.animation_data.action.get(MARK) for body,trim in people.values()):
        return verify(sc)
    cast = {}
    for k,(body,trim) in people.items():
        start,end = SPAN[k][0],SPAN[k][-1]
        p = B._sample(body,k,np.arange(start,end+.01,.25))
        _begin(p)
        cast[k] = p
    _companions(cast[517],cast[518])
    _on_steps(cast[533])
    for k,p in cast.items():
        _details(p,people[k])
        if k!=533:
            _sheen(k,*people[k])
        _bake(p)
    return verify(sc)
