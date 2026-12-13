"""Last rungs on the redwood walk.

The solve is confined to bather 539 and runs while assembling the file.
His original armature, including the eye lines, and its keyed action remain
in place. Playback uses ordinary keys and mesh fields before skinning.
"""
import numpy as np
import perch as P
import footboard as B
from perch import (_x as X, _y as Y, _z as Z, _unit as unit, _norm as length,
                   _mv as move, _transpose as T, _dot as dot, _xyz as xyz,
                   _basis as basis, _path as path, _arc as arc, _pulse as pulse,
                   _ramp as ramp, _rotation as matrix)

NAME = 'Coming out  ·  539'
DETAIL = 'Sea bathing • 539'
MARK = 'Off the last rung'
FLEX = 'Up the nickel rails • 539'
ORIGIN = np.array((21.939,46.722,1.230))
SPAN = (290.,431.)
SIDES = ((1,7,12),(-1,14,19))


def _mid(a,b,t):
    return a + (b-a)*np.asarray(t)[...,None]


# The outer edge of a tread is 352.5 mm behind the nominal edge of the
# walk. Each mark is an ankle with the foot flat, in ladder coordinates.
# Toe-off, landing, next mark x and y, yaw, arrival and departure pitch,
# and actual height of the upper face of the timber.
_STEPS = {
    12: [(301.0,315.9, -.476,.118,4., 5.,15., -1.365),
         (334.1,349.1, -.481,.125,5., 4.,16., -.779),
         (367.2,382.0, -.474,.112,4., 4.,18., -.193),
         (400.4,413.9, .442,.118,3.4,-4.,23., -.00027)],
    19: [(317.4,332.5, -.482,-.121,-4.5, 4.5,14.,-1.072),
         (350.4,365.6, -.477,-.114,-3.6, 5.,17.,-.486),
         (382.3,396.6, .165,-.114,-3.1,-3.,19.,-.00052),
         (417.0,431.5, .490,-.118,-3.4,-2.,15.,-.00052)]}


def _ankles(p, k, v, w):
    f=p.f
    s = 1 if k==12 else -1
    x,y,yaw,height = (np.full_like(f,value) for value in
                       (-.480,.120*s,4.*s,-1.658))
    lift = np.zeros_like(f)
    angle = np.zeros_like(f)
    pivot = np.zeros_like(f)
    for a,b,dx,dy,turn,landing,tip,z in _STEPS[k]:
        u=np.clip((f-a)/(b-a),0.,1.)
        step_up = z < -.1
        last = k==19 and a>410.
        leading = k==19 and a>380. and not last
        duration=b-a
        # The ball is the centre of rotation while the heel comes up.
        # On the deck the landing starts on the heel and rolls forward.
        pitch = path(f,[
            (a-5.,0.),(a,tip),(a+.23*duration,tip+(6. if step_up else 3.)),
            (a+.75*duration,10. if step_up else .5),
            (b,landing),(b+3.7,0.)])[0]
        angle+=pitch
        contact=.191 if step_up else .191-.216*ramp(u,.27,.79)
        pivot+=contact*arc(f,a-6.,a-5.,b+3.7,b+4.7)
        if step_up:
            # Withdraw the toes past the projecting lip before raising
            # them. Do not advance onto the next rung until they clear it.
            x += (dx-x)*ramp(u,.71,1.)-.144*arc(u,0.,.30,.68,1.)
            height += (z-height)*ramp(u,.019,.762)
            lift += .046*arc(u,.0,.48,.75,1.)
        elif leading:
            # Clear the top tread, then stride over the brass edge strip.
            x += (dx-x)*ramp(u,.308,.973)-.111*arc(u,0.,.235,.325,.665)
            height += (z-height)*ramp(u,.0,.565)
            lift += .072*arc(u,.0,.433,.661,1.)
        else:
            x += (dx-x)*ramp(u,.025,.97)
            height += (z-height)*ramp(u,.03,.49)
            lift += (.044 if last else .082)*arc(u,.01,.45,.55,1.)
        y += (dy-y)*ramp(u,.12,.87) + s*.011*arc(u,0.,.4,.51,1.)
        yaw += (turn-yaw)*ramp(u,.0,.94) + s*3.5*arc(u,.0,.33,.52,1.)
    rad = np.deg2rad(angle)
    # Only the sole of this fitted foot enters the support calculation.
    offset = v[w[k]>.82]-p.sk[k,0]
    offset = offset[offset[:,2]<-.035]
    face = Z(yaw)@X(angle)
    z = height + lift - np.min(face[:,2]@offset.T,axis=1)
    roll = pivot*(1.-np.cos(rad))+.0733*np.sin(rad)
    q = ORIGIN + xyz(x,y,z+.00012) + move(Z(90.+yaw),xyz(0.,-roll,0.))
    old = p._loc+move(p.root,p.oldp[:,k])
    blend = arc(f,290.,297.1 if s>0 else 295.5,424.5,431.)
    p.audit['floor '+str(k)] = height
    p.audit['pitch '+str(k)] = angle
    p.audit['lift '+str(k)] = lift
    goal=_mid(old,q,blend)
    face=matrix(P._mix(P._q(p.oldr[:,k]),face,blend))
    # Keep the toes just on the lowest submerged step as he settles.
    base=ORIGIN[2]-1.65788-np.min(face[:,2]@offset.T,axis=1)
    goal[:,2]+=arc(f,290.,292.6,297.2,299.)*np.maximum(base-goal[:,2],0.)
    return goal,face


# The pelvis stays well back until the shins have cleared the top tread.
# Right foot leads onto the walk. Weight passes from that foot to the
# left as the latter comes level and steps on past the top of the ladder.
_CORE = [
    (290,-743,1,-835,0,0,0),(297,-811,-8,-844,2.1,2.,.7),
    (303,-872,-31,-857,3.8,3.,2.1),(309,-864,-20,-825,2.6,3.,1.6),
    (317,-859,11,-767,-3.7,1.,-1.2),
    (325,-870,31,-640,-3.2,3.,-2.4),(333,-866,-9,-474,3.6,2.,1.2),
    (341,-863,-33,-328,3.1,3.,2.3),(350,-860,9,-181,-3.8,2.,-1.1),
    (357,-864,29,-43,-3.1,2.,-2.5),(366,-846,-9,111,3.3,3.,.6),
    (372,-829,-33,226,3.8,3.,2.1),(378,-801,-6,338,.1,3.,.7),
    (384,-744,31,446,-3.4,2.,-2.2),(389,-612,36,527,-5.6,4.,-2.4),
    (393,-466,14,620,-6.8,4.,-.5),(397,-302,-32,704,-4.1,2.,1.7),
    (401,-155,-61,775,-1.3,.3,2.8),(406,6,-54,855,3.7,-1.,2.1),
    (411,149,-21,916,5.2,.5,1.4),(415,249,5,945,3.3,1.,-.6),
    (420,324,36,930,-1.9,1.,-2.2),(425,405,23,922,-3.,.2,-1.3),
    (429,451,4,951,-.3,.0,-.3),(432,469,0,958,0,0,0)]


# A final fore-and-aft and lateral adjustment in millimetres. Fitted
# against segment masses so that the projected centre of pressure
# rolls down the right sole from heel to ball between 401 and 413.
# It transfers to the other heel by 417. The rear toes keep contact
# until the second heel has landed.
_TRANSFER = [
    (389,0.0,0.0),(390,-1.7,0.6),(391,-3.4,1.2),(392,-5.0,1.7),
    (393,-6.6,2.1),(394,-7.8,2.2),(395,-7.6,2.0),(396,-4.5,1.2),
    (397,2.6,-0.4),(398,13.4,-1.9),(399,26.6,-2.8),(400,41.3,-3.8),
    (401,56.3,-7.2),(402,64.8,-12.5),(403,65.9,-17.5),(404,64.1,-21.2),
    (405,60.8,-23.2),(406,56.7,-23.5),(407,52.3,-24.2),(408,47.3,-26.3),
    (409,42.5,-28.2),(410,38.9,-28.2),(411,36.4,-25.5),(412,33.7,-20.5),
    (413,29.9,-14.5),(414,24.9,-7.5),(415,20.7,0.2),(416,19.0,6.8),
    (417,19.2,11.2),(418,20.9,14.0),(419,22.5,16.3),(420,22.4,19.4),
    (421,20.3,23.1),(422,17.2,25.8),(423,13.4,27.5),(424,9.4,27.8),
    (425,6.0,27.6),(426,4.2,27.4),(427,3.4,25.7),(428,2.2,21.1),
    (429,0.6,14.1),(430,-0.3,6.6),(431,0.0,0.0)]


def _shift(p):
    x,y=path(p.f,_TRANSFER)
    return xyz(x,y,0.)*.001


def _lower(p, v, w):
    f=p.f
    amount = arc(f,290.,296.,424.,431.)
    goals = {j:_ankles(p,j,v,w) for j in (12,19)}
    x,y,z,h,pitch,bank = path(f,_CORE)
    p.loc = _mid(p._loc,ORIGIN+xyz(x,y,z)*.001,arc(f,290.,294.8,424.,431.))
    p.loc+=_shift(p)
    p.set(0,Z(h)@X(pitch)@Y(bank),amount)
    pelvis = matrix(p.q[:,0])
    z = p.loc[:,2].copy()
    for k,(goal,face) in goals.items():
        j=k-2
        hip=move(pelvis,p.sk[j,0])
        horizontal=(B._local(p,goal)-hip)[:,:2]
        radius=sum(p.lengths[j:k])-.0037
        limit=np.sqrt(np.maximum(0.,radius**2-dot(horizontal,horizontal)))
        z=B._smooth_min(z,goal[:,2]+limit-hip[:,2],.014)
    p.audit['dip']=p.loc[:,2]-z
    p.loc[:,2]=z
    # Small bearing correction at the ankle. The back of the heel
    # shares a few skin weights with the shin as it rises off a tread.
    weights=np.zeros((len(v),20),'f')
    for s,_,k in SIDES:
        j=k-2
        weights[:,k]=w[k]
        p.weight=arc(f,290.,297.1 if s>0 else 295.5,424.5,431.)
        goal,face=goals[k]
        olda=p.oldp[:,j+1]-p.oldp[:,j]
        oldb=p.oldp[:,k]-p.oldp[:,j+1]
        pole0=unit(olda-unit(olda+oldb)*dot(olda,unit(olda+oldb))[:,None])
        swivel=s*(7.3-5.6*ramp(f,383.,402.))+.20*h
        if s<0:
            # The loaded knee tracks slightly inwards to clear the arch.
            swivel+=1.42*arc(f,394.,399.,402.,407.)
        pole=_mid(pole0,-(Z(swivel)@face)[...,1],amount)
        d=B._local(p,goal)-move(pelvis,p.sk[j,0])
        a,b=P._hinge(*p.lengths[j:k],d,pole)
        rest=T(basis(oldb,olda))@p.oldr[:,j+1]
        shin=basis(b,a)@rest
        goal[:,2]+=B._sole_delta(p,k,v,weights,face,shin)
        d=B._local(p,goal)-move(pelvis,p.sk[j,0])
        a,b=P._hinge(*p.lengths[j:k],d,pole)
        thigh=basis(a,-b)@T(basis(olda,-oldb))@p.oldr[:,j]
        shin=basis(b,a)@rest
        p.set(j,T(pelvis)@thigh)
        p.set(j+1,T(thigh)@shin)
        p.set(k,T(shin)@face)
        p.audit['knee '+str(k)] = np.rad2deg(np.arccos(np.clip(dot(unit(a),unit(b)),-1.,1.)))
        p.audit['ankle '+str(k)] = goal


def _body(p):
    # Elbow and hip take turns pulling. The back folds first at the
    # lumbar joint and the ribs and collar follow. As he gets both
    # palms on top, his chest moves over them and only then rises.
    f=p.f
    gait = arc(f,290.,302.,418.,431.)
    spine = [(290,0.,16.,2.),(299,-3.,32.,2.7),
        (306,4.,34.,1.),(313,7.,30.,-2.3),(319,1.,28.,-3.),
        (325,-5.7,33.,-.4),(333,-2.,31.,3.),(339,5.1,35.,2.),
        (345,4.5,32.,-2.),(351,-1.,31.,-3.7),(357,-7.,34.,-.2),
        (364,-1.4,30.,3.1),(370,6.3,33.,2.),(376,3.1,32.,-.5),
        (382,-4.,35.,-2.8),(388,-3.7,37.,-1.6),(393,-.4,31.,1.7),
        (397,4.7,29.,4.),(402,6.4,20.,4.6),(408,5.5,10.,2.8),
        (413,-3.6,5.,-.7),(418,-6.1,7.,-3.8),(423,-2.7,5.,-2.5),
        (429,-1.,3.,1.),(432,-2.,2.8,3.)]
    # Specify the chest angles in the bather's frame. Counter the
    # alternating motion at the belt before distributing the turn.
    h,a,b=path(f,_CORE)[3:]
    for j,delay,twist,bow,bank in ((1,0.,.17,.63,.35),
                                         (2,.46,.46,.26,.36),
                                         (3,1.11,.37,.11,.29)):
        turn,lean,tilt=path(f-delay,spine)
        p.set(j,Z((turn-h)*twist)@X((lean-a)*bow)@Y((tilt-b)*bank),gait)
    # Preserve the turn to the other bather and the existing blinks.
    # He glances down at his next tread before lifting the chin.
    _,r=p.pose()
    on = arc(f,290.,301.,412.,431.)
    low = 4.3*arc(f,297.,306.,341.,359.)+3.8*arc(f,378.,390.,395.,402.)
    gaze = X(low)@p.oldr[:,5]
    delta = T(r[:,3])@gaze@T(matrix(p.orig[:,5]))@T(matrix(p.orig[:,4]))
    q = np.tile([1.,0.,0.,0.],(len(f),1))
    neck = matrix(P._mix(q,delta,.54*on))@matrix(p.orig[:,4])
    p.set(4,neck)
    p.set(5,T(neck)@T(r[:,3])@gaze,on)


# Paths along the centre line of the nickel tube in millimetres. The
# outer shoulder takes the load while the other palm moves up the rail.
_SLIDE = {
    1:[(311.,325.5,234.,27.),(344.,358.,589.,58.),(374.,386.5,798.,51.)],
   -1:[(303.,315.4,130.,18.),(328.,342.6,433.,46.),(359.,373.1,701.,45.)]}
# Hand travel, collar protraction, collar rise and elbow width.
_SHOULDER = {
    1: [(290, 2,9,.81),(299,11,11,.61),(306,14,12,.59),
        (312,8,6,.64),(322,15,12,.57),(326,18,15,.52),
        (333,12,8,.69),(341,7,2,.81),(348,11,6,.73),
        (355,14,13,.63),(360,16,9,.61),(366,11,1,.74),
        (373,7,-3,.7),(381,16,4,.71),(386,14,-2,.76),
        (391,6,-6,.77),(394,1,-8,.63),(398,-3,-3,.56),
        (404,-8,1,.50),(411,-5,-1,.50)],
   -1: [(290, 3,9,.81),(299,11,13,.62),(305,12,11,.56),
        (311,15,15,.54),(317,14,14,.58),(324,7,8,.72),
        (330,10,6,.67),(337,14,13,.62),(344,17,12,.59),
        (352,9,2,.71),(358,6,1,.72),(365,14,6,.68),
        (371,17,2,.56),(379,12,0,.57),(386,5,-6,.67),
        (392,0,-8,.63),(396,-4,-9,.48),(399,-8,-10,.48),
        (402,-6,-6,.55),(406,2,1,.45),(412,6,2,.44)]}
# Angle round the bar, thumbward inclination.
_HOLD = {
    1: [(290,97,38),(304,97,40),(312,95,40),(325,95,40),
        (338,98,35),(344,98,34),(353,105,43),(358,112,51),
        (369,108,51),(376,98,49),(385,104,54),(391,98,49),
        (394,85,42),(399,76,27),(405,77,7)],
    -1:[(290,94,39),(305,95,40),(317,95,40),(326,96,37),
        (337,99,41),(342,103,45),(354,106,43),(360,107,44),
        (369,108,53),(379,105,55),(386,98,51),(392,81,37),
        (396,72,17),(399,81,4),(406,85,-6)]}
_END = {1:(394.8,398.7,405.4),-1:(397.9,401.7,408.7)}
_PAD = .048
_ALONG = .077


def _arch(u):
    # Measured ellipse of the half loop above the walk.
    phi=np.maximum(u-.322,0.)/.305
    c,h=np.cos(phi),np.sin(phi)
    axis=unit(xyz(.300*h,0.,.310*c))
    radial=xyz(-axis[:,2],0.,axis[:,0])
    return xyz(.008-.300*c,0.,np.minimum(u,.322)+.310*h),axis,radial


def _mark(p,s):
    f=p.f
    u=np.full_like(f,53. if s>0 else 77.)
    lift,loose=(np.zeros_like(f) for _ in range(2))
    for a,b,where,h in _SLIDE[s]:
        t=(f-a)/(b-a)
        u+=(where-u)*ramp(t,.05,.953)
        lift+=h*arc(t,.03,.389,.60,.987)
        loose+=arc(t,0.,.31,.711,.995)
    a,b,d=_END[s]
    loose+=ramp(f,a-1.43,b-.46)+arc(f,290.,294.,296.5,301.)
    center,tangent,normal=_arch(.001*u)
    center+=np.array([0.,s*.295,0.])
    alpha,beta=np.deg2rad(path(f,_HOLD[s]))
    out=np.array((0.,s,0.))
    radial=normal*np.cos(alpha[:,None])+out*np.sin(alpha[:,None])
    lateral=out*np.cos(alpha[:,None])-normal*np.sin(alpha[:,None])
    along=lateral*np.cos(beta[:,None])+tangent*np.sin(beta[:,None])
    across=s*(tangent*np.cos(beta[:,None])-lateral*np.sin(beta[:,None]))
    hand=np.stack((along,across,-radial),axis=-1)
    wrist=center+radial*_PAD-along*_ALONG
    # Open the grip while the hand traces the next reach.
    wrist+=normal*lift[:,None]*.00010
    wrist+=radial*(.00060*lift+.019*loose)[:,None]
    # Slide the heel of the hand out over the edge. The right fingers
    # continue to support his weight until the first heel has landed.
    away=ramp(f,a+.54,b+.38)
    up=ramp(f,a+.82,b+2.87)
    wrist+=xyz((-.062 if s>0 else .098)*up, .056*s*away, .168*up)
    if s<0:
        wrist+=ramp(f,b+1.,b+7.4)[:,None]*np.array([.217,.036,.056])
    p.audit['center '+str(s)] = center
    p.audit['alpha '+str(s)] = np.rad2deg(alpha)
    p.audit['beta '+str(s)] = np.rad2deg(beta)
    p.audit['relax '+str(s)] = loose
    p.audit['rail '+str(s)] = u
    # Once the fingers release, the arm follows his forward motion.
    # The far hand traces the outer edge until clear of the arch.
    travel=_shift(p)
    if s>0:
        travel[:,1]=.014*arc(f,398.,402.,405.,409.)
        travel[:,2]=.043*arc(f,398.,401.8,404.,408.)
    wrist+=travel*ramp(f,a+.32,b+.8)[:,None]
    return wrist,hand


def _pull(p,s,j,axes):
    f=p.f
    a,b,c=_END[s]
    blend=arc(f,290.,301.,b+.36,c+1.8)
    pt,r=p.pose()
    forward,lift,wide=path(f,_SHOULDER[s])
    clav=r[:,3]@Z(-s*forward)@Y(-s*lift)
    shoulder=pt[:,j-1]+move(clav,p.links[j-1])
    goal,hand=_mark(p,s)
    vector=B._local(p,ORIGIN+goal)-shoulder
    full=sum(p.lengths[j:j+2])
    distance=length(vector)
    p.audit['reach '+str(s)] = distance-full
    span=B._smooth_min(distance,full-.0015,.006)
    vector=unit(vector)*np.maximum(span,.012)[:,None]
    pole=xyz(s*wide,.88,-.53)
    upper,lower=P._hinge(*p.lengths[j:j+2],vector,pole)
    A,B0,C=P._neutral(p.links,j)
    arm=basis(upper,lower)@A
    elbow=basis(lower,-upper)
    palm=T(p.root)@hand@axes.T
    wrist=T(elbow)@palm@C.T
    spin=np.rad2deg(np.unwrap(np.arctan2(wrist[:,1,0]-wrist[:,0,1],
                                         wrist[:,0,0]+wrist[:,1,1])))
    spin-=360.*np.round(np.median(spin)/360.)
    fore=elbow@Z(np.clip(spin*.77,-91.,91.))@B0
    p.audit['grip '+str(s)] = goal
    p.audit['spin '+str(s)] = spin
    bend=dot(unit(lower),move(palm,axes[:,0]))
    side=dot(unit(lower),move(palm,axes[:,1]))
    p.audit['bend '+str(s)] = np.rad2deg(np.arccos(np.clip(bend,-1.,1.)))
    p.audit['side '+str(s)] = np.rad2deg(np.arcsin(np.clip(side,-1.,1.)))
    p.audit['fore '+str(s)] = move(p.root,unit(lower))
    p.audit['drive '+str(s)] = hand
    p.set(j-1,T(r[:,3])@clav,blend)
    p.set(j,T(clav)@arm,blend)
    p.set(j+1,T(arm)@fore,blend)
    p.set(j+2,T(fore)@palm,blend)


_ENTRY={
     1:[(290,-57,-12),(293,-123,114),(295.5,-146,135),(297,-111,124),
        (298,-82,103),(299,-61,75),(300,-54,61),(301,-53,55)],
    -1:[(290,-69,-21),(293,-119,73),(295.5,-144,112),(297,-109,91),
        (298,-84,75),(299,-68,65),(300,-59,57),(301,-55,53)]}


def _guide(p,s,j):
    # The straight arm at the beginning comes out around the post
    # before the thumbs close. Preserve its original elbow plane.
    f=p.f
    pt,r=p.pose()
    a=pt[:,j+1]-pt[:,j]
    b=pt[:,j+2]-pt[:,j+1]
    wrist=B._world(p,pt[:,j+2])-ORIGIN
    x,y=path(f,_ENTRY[s])
    drop=(.002 if s>0 else .023)*arc(f,290.,292.7,293.5,297.)
    guided=xyz(-.292+x*.001,s*(.295+y*.001),wrist[:,2]-drop)
    goal=_mid(wrist,guided,arc(f,290.,290.7,300.2,301.))
    u=B._local(p,goal+ORIGIN)-pt[:,j]
    distance=length(u)
    cap=sum(p.lengths[j:j+2])-.0006
    u=unit(u)*np.minimum(distance,cap)[:,None]
    pole=unit(a-unit(a+b)*dot(unit(a+b),a)[:,None])
    upper,lower=P._hinge(*p.lengths[j:j+2],u,pole)
    swing=basis(upper,lower)@T(basis(a,b))@r[:,j]
    bend=basis(lower,-upper)@T(basis(b,-a))@r[:,j+1]
    w=arc(p.f,290.,291.9 if s>0 else 292.6,300.5,301.)
    p.set(j,T(r[:,j-1])@swing,w)
    p.set(j+1,T(swing)@bend,w)
    p.set(j+2,T(bend)@r[:,j+2],w)


_CLEAR = {
  1: [(394,-13,21,-5,46,36,3,-4,-5,-2),
      (400,-24,24,-7,37,23,6,-4,-3,-6),
      (405,-28,21,-12,29,12,1,-2,-1,-6),
      (411,-23,15,-15,19,5,-2,0,-1,-5),
      (416,-12,13.4,-11,21,-7,-4,2,1,-1),
      (422,-3,13.7,-10,23,-14,-2,3,2,3),
      (428,-4,20.5,-8,16,-9,3,2,1,1)],
 -1: [(396,-14,22,-6,38,33,4,-4,-4,-5),
      (401,-23,24,-6,32,21,2,-3,-3,-6),
      (405,-17,23,-8,27,15,3,1,-1,-4),
      (411,0,18,-13,32,8,2,3,1,3),
      (415,3,15,-14,27,2,-3,2,1,4),
      (420,-4,15.9,-9,18,-4,-6,1,0,1),
      (425,-14,15,-8,14,-12,-4,0,-1,-2),
      (430,-11,18,-8,13,-9,0,0,1,-2)]}


def _release(p,s,j):
    f=p.f
    a,b,c=P._neutral(p.links,j)
    swing,out,twist,bend,spin,flex,dev,lift,protract=path(f,_CLEAR[s])
    w=arc(f,390.,397.,425.4,431.)
    p.set(j-1,Z(-s*protract)@Y(-s*lift),w)
    p.set(j,X(-swing)@Y(-s*out)@Z(s*twist)@a,w)
    p.set(j+1,a.T@X(-bend)@Z(s*.69*spin)@b,w)
    p.set(j+2,b.T@Z(s*.31*spin)@X(-flex)@Y(s*dev)@c,w)


def _play(p,v,w):
    _lower(p,v,w)
    _body(p)
    p.axes={}
    for s,j,k in SIDES:
        axes=P._hand_axes(p.sk,v,w[j+2],s)
        p.axes[s]=axes
        _release(p,s,j)
        _pull(p,s,j,axes)
        _guide(p,s,j)


# Finger pads in a frame based on the metacarpals. While he holds the
# tube the fingers follow its cross section and the thumb closes from
# the opposite side. On release the last joint uncoils first.
def _drape(q,s,beta,release=0.):
    t,u,h=q.T.copy()
    u*=s
    angle=np.deg2rad(beta)
    ca,sa=np.cos(angle),np.sin(angle)
    x=(t-_ALONG)*ca-u*sa
    y=(t-_ALONG)*sa+u*ca
    z=_PAD-h
    index=ramp(u,.008,.023)
    ring=ramp(u,-.001,-.017)
    little=ramp(u,-.024,-.038)
    thumb=ramp(u,.026+.016*ramp(t,.052,.096),.071)*ramp(t,.026,.055)*ramp(t,.134,.116)
    ends=ramp(t,.133,.198)
    bone=-.018-.005*index+.006*ring+.012*little
    bone+=.017*ends+.016*little*ramp(t,.097,.151)+.006*ring*ramp(t,.145,.184)
    r=.0468+.005*ramp(t,.132,.085)-(h-bone)
    r-=.0021*ends+.002*little
    r=P._smooth_max(r,.0347,.003)
    # Rotate successive phalanges into the grip. Use the slope across
    # the tube so that a lifted wrist can grasp a straight upright.
    phi=x/.046
    loose=P._smooth_max(phi-.65,0.,.18)*release
    phi-=loose
    sn,cs=np.sin(phi),np.cos(phi)
    drape=ramp(t,.037,.101)*ramp(x,-.047,.010)
    across=x+drape*(r*sn+.046*loose*cs-x)
    high=z+drape*(r*cs-.046*loose*sn-z)
    # Thumb, from its basal joint to the tip.
    tx,ty=t-.059,u-.044
    a,b=sa*tx+ca*ty,sa*ty-ca*tx
    base=-.018*ca-.044*sa
    level=-.018*sa+.044*ca
    angle=np.arctan2(-base,.044)
    rad=P._smooth_max(.060-h,.042-.31*(h-.022),.006)
    curl=angle+(.796*a+.605*b)/.050
    unroll=release*P._smooth_max(curl-.81,0.,.16)
    sc,cc=np.sin(curl-unroll),np.cos(curl-unroll)
    back=-rad*sc-.050*unroll*cc
    down=rad*cc-.050*unroll*sc
    along=level+.605*a-.796*b
    across+=thumb*(back-across)
    high+=thumb*(down-high)
    y+=thumb*(along-y)
    return xyz(_ALONG+ca*across+sa*y,s*(-sa*across+ca*y),_PAD-high)


def _rest(q,s):
    from shorecrowd import _fingers
    return 1.072*_fingers(q/1.072,s,1.07)


def _field(q,w,s,beta,release,alpha,mark):
    gain=ramp(q[:,0],.012,.036)*ramp(w,.47,.93)
    hand=q+(_drape(q,s,beta,release)-q)*gain[:,None]
    t,u,h=hand.T.copy()
    u*=s
    ca,sa=np.cos(np.deg2rad(alpha)),np.sin(np.deg2rad(alpha))
    cb,sb=np.cos(np.deg2rad(beta)),np.sin(np.deg2rad(beta))
    x=(t-_ALONG)*cb-u*sb
    y=(t-_ALONG)*sb+u*cb
    z=_PAD-h
    side=ca*x+sa*z
    outward=-sa*x+ca*z
    span=np.maximum(np.hypot(outward,side),1.e-5)
    # The heel of the palm has long oblique edges across the pad.
    # Allow for the chord across the tube under those edges.
    pad=(.00311 if s>0 else .00262)*pulse(q[:,0],.043,.043)*ramp(q[:,1]*s,-.001,-.016)
    stretch=P._smooth_max(span,.03564+pad,.0026)/span
    side*=stretch
    outward*=stretch
    if mark>.15:
        # Follow the curve along the hand as well as across it.
        c,tangent,n=_arch(np.array([mark]))
        pos,_,v=_arch(mark+y)
        a=pos+v*outward[:,None]-c
        along=dot(a,tangent)
        offset=dot(a,n)
        y+=(along-y)*gain
        outward+=(offset-outward)*gain
    along=ca*side-sa*outward
    z=sa*side+ca*outward
    v=xyz(_ALONG+cb*along+sb*y,s*(-sb*along+cb*y),_PAD-z)
    return (v-q)*ramp(w,.45,.69)[:,None]


def _samples(p,s,q,w):
    f=p.f
    end=_END[s][1]
    leaving=ramp(f,end-.30,end+3.)
    weight=arc(f,290.,301.,420.,431.)
    # Loosen the outer fingers on the upstroke. The two hands then
    # pick up the opposite swing from the advancing leg.
    loose=(_rest(q,s)-q)*ramp(w,.49,.9)[:,None]
    out=np.empty((len(f),len(q),3),dtype=np.float32)
    a,b,r,d=[p.audit[x+' '+str(s)] for x in ('alpha','beta','relax','rail')]
    for i in range(len(f)):
        bend=loose
        if leaving[i]<1.:
            grip=_field(q,w,s,b[i],r[i],a[i],d[i]*.001)
            bend=grip+leaving[i]*(loose-grip)
        out[i]=weight[i]*bend
    return out


def _compress(samples,count):
    # A compact linear basis for the pad motions. Pivot on the pose
    # with most detail left, keeping the controls continuous through it.
    rows=samples.reshape((len(samples),-1))
    modes=[]
    for _ in range(count):
        i=np.einsum('ij,ij->i',rows,rows).argmax()
        v=rows[i].copy()
        w=np.einsum('ij,j->i',rows,v)/np.dot(v,v)
        rows-=w[:,None]*v
        modes.append((v.reshape((-1,3)),w))
    return modes


_BIND=('Shoulder and straps • 539','Lifting the arm • 539','Close to the ribs • 539')


def _dressed(obj,v):
    # Existing fit fields above the armature, at full strength over
    # this take. None of the facial controls extend to the deltoid.
    points=v.copy()
    buf=np.empty_like(v,'f')
    for name in ('Pattern 539','Tension 539','Person 539'):
        attr=obj.data.attributes.get(name)
        if attr:
            attr.data.foreach_get('vector',buf.ravel())
            points+=buf
    return points


def _skin(p,v,weights,i):
    # Dual-quaternion skinning at just the two shoulder poses used to
    # fit the resulting crease. The actual armature stays in charge.
    pts,rot=p.pose()
    pts,rot=pts[i],rot[i]
    q=P._q(rot)
    for j,parent in enumerate(P.TREE):
        if parent>=0 and dot(q[j],q[parent])<0.:q[j]*=-1.
    d=pts-move(rot,p.sk[:,0])
    t=np.column_stack((-dot(d,q[:,1:]),q[:,:1]*d+np.cross(d,q[:,1:])))
    a,b=weights@q,weights@t
    dx=a[:,:1]*b[:,1:]-a[:,1:]*b[:,:1]+np.cross(a[:,1:],b[:,1:])
    r=matrix(a)
    return move(r,v)+dx/np.maximum(dot(a,a)[:,None],1.e-10),r


def _ease(p,v,w,t,slot,frame):
    # Ease the fold under the raised arm, then map it back to bind
    # coordinates. Weld copies of the UV seams for this calculation.
    x,y,z=v.T
    area=(slot==0)&(z[t].min(1)>.26)&(z[t].max(1)<.675)&(abs(x[t]).min(1)>.081)&(abs(x[t]).max(1)<.41)
    picked,local=np.unique(t[area],return_inverse=True)
    q=v[picked]
    xx,nz=np.abs(q[:,0]),q[:,2]
    sleeves=arc(xx,.136,.208,.28,.348)*arc(nz,.313,.388,.573,.622)
    fields=w[picked]
    sleeves*=.8+.2*ramp(fields[:,7]+fields[:,14],.04,.22)
    _,take,index=np.unique(np.rint(q*1.e5).astype('i'),axis=0,return_index=True,return_inverse=True)
    tr=index[local.reshape(-1,3)]
    edges=np.unique(np.sort(np.concatenate([tr[:,[0,1]],tr[:,[1,2]],tr[:,[2,0]]]),axis=1),axis=0)
    edges=np.vstack([edges,edges[:,::-1]])
    a,b=edges.T
    prior=q[take]
    distance=dot(prior[a]-prior[b],prior[a]-prior[b])
    bias=1./(.00031+distance)
    total=np.maximum(np.bincount(a,bias,minlength=len(take)),1e-6)
    weight=bias/total[a]
    i=np.argmin(abs(p.f-frame))
    posed,r=_skin(p,prior,fields[take],i)
    shaped=posed.copy()
    for rate in (.69,.58,-.31,.56,-.21):
        mean=np.stack([np.bincount(a,weight*col,minlength=len(take)) for col in shaped[b].T],axis=1)
        shaped+=(rate*sleeves[take])[:,None]*(mean-shaped)
    shift=move(T(r),shaped-posed)
    out=np.zeros_like(v)
    out[picked]=.88*shift[index.ravel()]
    return out

def _knit(p,v,obj,tri,material):
    # The armhole opens with the pull, before the biceps and the
    # binding compress together as the arm comes down beside him.
    import seambend
    w=np.zeros((len(v),len(P.BONES)))
    names={g.index:P.BONES.index(g.name) for g in obj.vertex_groups if g.name in P.BONES}
    for i,vertex in enumerate(obj.data.vertices):
        for g in vertex.groups:
            if g.group in names:
                w[i,names[g.group]]=g.weight
    x,y,z=v.T
    close=np.zeros_like(v)
    cloth=np.zeros(len(v))
    flat=seambend._shoulders(p.k,v,tri,material)
    cloth[np.unique(tri[material>=6])]=1.
    cap=arc(abs(x),.083,.137,.18,.216)*ramp(z,.497,.557)*ramp(y,-.079,-.015)
    raised=-flat*ramp(abs(x),.043,.108)[:,None]
    raised+=xyz(.0057*np.sign(x),0.,.0036)*(cap*cloth)[:,None]
    for s,j,_ in SIDES:
        d=s*x
        edge=ramp(d,.129,.175)*arc(z,.23,.323,.402,.472)
        edge*=ramp(abs(y+.011),.139,.081)
        # Stop the rib pressure before the elbow's mixed weights.
        side=edge*ramp(d,.268,.211)*ramp(w[:,j],.6,.23)
        raised+=(edge*cloth)[:,None]*xyz(.0042*s,0.,-.0056)
        close+=xyz(-.0088*s,0.,-.0034)*side[:,None]
        arm=unit(p.links[j])
        normal=unit(xyz(s,0.,0.)-arm*(s*arm[0]))
        u=v-p.sk[j,0]
        flex=arc(u@arm,.022,.08,.126,.239)*ramp(w[:,j],.28,.74)
        flex*=ramp(u@normal,.029,-.046)
        close+=.0125*flex[:,None]*normal
    overhead=_ease(p,v,w,tri,material,304.)
    loaded=_ease(p,v,w,tri,material,390.)
    return flat+loaded,raised+overhead-loaded,close-.78*loaded


def _strain(p):
    _,r=p.pose()
    weight=arc(p.f,290.,296.,425.,431.)
    up,press={},{}
    for s,j,_ in SIDES:
        x,_,z=move(T(r[:,3])@r[:,j],unit(p.links[j])).T
        up[s]=weight*ramp(z,-.41,.31)
        press[s]=weight*ramp(z,-.67,-.85)*ramp(x*s,.56,.38)
    return weight,up,press


def _beads(surface,skin,v,fields):
    # Carry the drops in the same moving crease. Interpolate each of
    # the three shoulder fields on the nearest original skin triangle.
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(surface,skin,all_triangles=True)
    x,y,z=v.T
    selected=(abs(x)>.096)&(abs(x)<.391)&(z>.20)&(z<.654)
    hits=[tree.find_nearest(q) for q in v[selected]]
    pos=np.array([h[0][:] for h in hits])
    ix=skin[[h[2] for h in hits]]
    a,b,c=np.moveaxis(surface[ix],1,0)
    n=np.cross(b-a,c-a)
    n/=np.maximum(dot(n,n),1.e-21)[:,None]
    u=dot(n,np.cross(pos-a,c-a))
    v2=dot(n,np.cross(b-a,pos-a))
    weights=np.column_stack((1.-u-v2,u,v2))
    for d in fields:
        offset=np.zeros_like(v)
        offset[selected]=np.einsum('ij,ijk->ik',weights,d[ix])
        yield offset


_HAIR=('Wet comb • 539','Damp ends • 539')


def _wave(p,v,tri,slots,body):
    # The same shallow wave carries the crown and the separate locks.
    # Leave the cut edge at the temples and the strand roots in place.
    on=slots==5 if body else (slots>=3)&(slots<=6)
    ids=np.unique(tri[on])
    eye=p.sk[[23,24],0].mean(0)
    scale=p.lengths[5]/.18755
    coords=(v-eye)/scale
    x,y,z=coords[ids].T
    n=unit(xyz(1.48*x,y-.081,.91*(z-.011)))
    top=ramp(z,-.011,.086)
    fringe=ramp(y,.119,.013)*ramp(z,.006,.059)
    back=ramp(y,.118,.171)*ramp(z,.075,-.008)
    edge=np.maximum(ramp(z,.013,.063),back*ramp(y,.154,.181))
    seam=x+.036-.201*y+.008*np.sin(34.*y)
    part=pulse(seam,0.,.010)*ramp(y,.154,.037)
    crest=pulse(seam,.026,.029)*pulse(y,.026,.079)
    wave=pulse(x+.45*y,.035,.051)*pulse(y,.135,.057)
    curl=np.sin(262.*seam+67.*z)+.56*np.sin(321.*x-116.*y+92.*z)
    lift=.00135+.00112*curl+.00567*crest+.00348*wave-.00211*part
    sweep=xyz(.0067*fringe+.0046*top-.0019*back,
              .0049*fringe-.0022*back,
              .0015*crest-.0057*back)
    d=sweep-n*dot(n,sweep)[:,None]+n*np.maximum(.00054,lift)[:,None]
    comb=np.zeros_like(v)
    loose=np.zeros_like(v)
    comb[ids]=d*edge[:,None]*scale
    if not body:
        for n,ix in B._strand_groups(v,tri,slots):
            line=coords[ix].reshape(len(ix),n//3,3,3).mean(2)
            x,y,z=np.moveaxis(line,-1,0)
            normal=unit(xyz(1.48*x,y-.081,.91*(z-.011)))
            u=np.linspace(0.,1.,n//3)[None,:]
            g=246.*x-74.*y+71.*z+1.2*np.sin(41.*y)
            phase=np.sin(np.arange(len(ix))[:,None]*59.299+17.)
            tips=ramp(u,.53,1.)
            volume=(.00115+.00105*np.cos(g)+.0004*phase)*np.sin(u*2.91)**1.62
            side=-.00183*np.sin(g)*ramp(u,.0,.42)+.00057*phase*tips
            pull=xyz(side,.00164*tips,-.00246*tips)
            pull-=normal*dot(normal,pull)[:,:,None]
            offset=pull+normal*volume[:,:,None]
            comb[ix]+=np.repeat(offset*scale,3,axis=1)
            flow=xyz(.00215+.00071*np.cos(g),.00065*phase,.00052*np.sin(g))
            loose[ix]=np.repeat(flow*(scale*tips)[:,:,None],3,axis=1)
    return comb,loose

def _sheen(objects):
    # Keep the cutouts, tints and UVs. Narrow highlights on the damp
    # tips trail the broader ones over the scalp.
    for i,obj in enumerate(objects):
        for slot in ((5,) if i==0 else (3,4,5,6)):
            label=('Wet crown' if i==0 else 'Wet locks '+str(slot-2))+' • 539'
            tree=P._single_slot(obj,slot,label)
            shader=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
            if not i:
                values={'Roughness':.446,'Specular IOR Level':.398}
            else:
                tone=slot-3
                values={'Roughness':.419-.018*tone,
                        'Specular IOR Level':.376+.009*tone,
                        'Coat Weight':.046+.008*tone,'Coat Roughness':.257}
            for key,finish in values.items():
                socket=shader.inputs[key]
                assert not socket.is_linked
                start=socket.default_value
                for f,val in ((290,start),(306,finish),(408,finish),(431,start)):
                    socket.default_value=val
                    socket.keyframe_insert(data_path='default_value',frame=f,group=label)
            action=tree.animation_data.action
            action.name=label
            for curve in action.fcurves:
                for pt in curve.keyframe_points:
                    pt.interpolation='BEZIER'
                    pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
                curve.update()


def _flow(p):
    weight=arc(p.f,290.,306.,408.,431.)
    # Only the ends move relative to the scalp. A short delay follows
    # the head as he checks the walk and looks round on his way past.
    heading=p.pose()[1][:,5,0,1]
    lag=(np.interp(p.f-1.94,p.f,heading)-np.interp(p.f-.42,p.f,heading))
    return weight,.62*weight*np.tanh(14.*lag)


_MODES = 16
_FIELDS = tuple('Fingertip pressure %02d • 539'%(i+1) for i in range(_MODES))


def _details(p,objects):
    from shorecrowd import _track
    tree=P._geo(FLEX)
    pos=P._node(tree,'GeometryNodeInputPosition',(-1420,296)).outputs[0]
    sep=P._node(tree,'ShaderNodeSeparateXYZ',(-1210,296))
    P._wire(tree,sep,0,pos)
    side=P._math(tree,(-1000,296),'GREATER_THAN',sep.outputs[0],0.)

    # The two hands occupy opposite sides of the unposed mesh. Share
    # a vector attribute between them and give each its own controls.
    # Fit the same pose basis to the skin and the small details on it.
    for obj in objects:
        if obj.data.users>1:
            obj.data=obj.data.copy()
    vertices=[P._coords(obj) for obj in objects]
    modes={}
    for s,j,_ in SIDES:
        h=j+2
        w=[P._group(obj,P.BONES[h]) for obj in objects]
        select=[a>.45 for a in w]
        grip=np.vstack([v[ix] for v,ix in zip(vertices,select)])
        assert np.all(s*grip[:,0]>.25)
        q=(grip-p.sk[h,0])@p.axes[s]
        weights=np.concatenate([a[ix] for a,ix in zip(w,select)])
        samples=_samples(p,s,q,weights)
        modes[s]=(select,_compress(samples,_MODES))
        assert np.max(abs(samples))<.004
        del samples

    controls={}
    for i,label in enumerate(_FIELDS):
        field=[np.zeros_like(v,dtype='f') for v in vertices]
        controls[label]={}
        for s,j,_ in SIDES:
            select,motion=modes[s]
            delta,control=motion[i]
            controls[label][s]=control
            change=delta@p.axes[s].T
            a=0
            for result,ix in zip(field,select):
                b=a+int(ix.sum())
                result[ix]=change[a:b]
                a=b
        for obj,result in zip(objects,field):
            assert np.isfinite(result).all()
            P._attr(obj,label,result)

    for i,obj in enumerate(objects):
        tri=B._triangles(obj.data)
        slots=np.empty(len(tri),'i')
        obj.data.loop_triangles.foreach_get('material_index',slots)
        points=_dressed(obj,vertices[i])
        if i==0:
            shoulders=_knit(p,points,obj,tri,slots)
            skin=points,tri[slots==0]
            local=shoulders
        else:
            local=_beads(*skin,points,shoulders)
        for label,field in zip(_BIND,local):
            assert np.isfinite(field).all()
            P._attr(obj,label,field)
        comb=_wave(p,vertices[i],tri,slots,i==0)
        for label,field in zip(_HAIR,comb):
            assert np.isfinite(field).all()
            P._attr(obj,label,field)
    controls.update(zip(_BIND,_strain(p)))
    controls.update(zip(_HAIR,_flow(p)))
    values=[]
    for i,(label,control) in enumerate(controls.items()):
        h=130-391*i
        vector=P._named(tree,(-388,h+117),label)
        if isinstance(control,dict):
            mix=P._node(tree,'ShaderNodeMix',(-389,h-75))
            mix.data_type='FLOAT'
            P._wire(tree,mix,0,side)
            for s,channel,suffix in ((1,3,' L'),(-1,2,' R')):
                pos=(-612,h-128*channel+176)
                weight=_track(tree,label+suffix,pos,p.f,control[s])
                P._wire(tree,mix,channel,weight)
            weight=mix.outputs[0]
        else:
            weight=_track(tree,label,(-388,h-76),p.f,control)
        values.append(P._vec(tree,(-153,h+110),'SCALE',vector,weight))
    x=80
    while len(values)>1:
        values=[P._vec(tree,(x,190-386*i),'ADD',v,values[i+1])
                if i+1<len(values) else v
                for i,v in enumerate(values) if i%2==0]
        x+=216
    P._finish_geo(tree,values[0],x)
    for obj in objects:
        obj.data.update()
        P._before_rig(obj,tree)


def _bake(p):
    from shorecrowd import _keys
    action=p.rig.animation_data.action
    assert action.users==1 and MARK not in action

    def splice(name,before,after):
        diff=abs(after-before)
        indices=np.flatnonzero(diff.max(axis=0)>1.e-7)
        if not len(indices):
            return 0
        assert np.max(diff[[0,-1]])<1.e-6
        after[[0,-1]]=before[[0,-1]]
        if after.shape[1]==4:
            q=unit(after)
            assert np.min(dot(q[1:],q[:-1]))>.995,name
        if name not in p.channels:
            indices=range(after.shape[1])
            p.channels[name]={i:action.fcurves.new(name,index=i) for i in indices}
        for i in indices:
            curve=p.channels[name][i]
            rows=np.column_stack((p.f,after[:,i]))
            if curve.keyframe_points:
                assert all(k.interpolation=='LINEAR' for k in curve.keyframe_points)
                prev=P._keys(curve)
                rows=np.vstack((prev[prev[:,0]<p.f[0]-.01],rows,
                                prev[prev[:,0]>p.f[-1]+.01]))
            _keys(curve,rows)
        return len(indices)

    count=splice('location',p._loc,p.loc)
    delta=p.q-p.orig
    delta[:,:,1:]=np.einsum('bji,tbj->tbi',p.rest,delta[:,:,1:])
    for j,key in enumerate(p.paths):
        count+=splice(key,p.raw[:,j],p.raw[:,j]+delta[:,j])
    action[MARK]=count
    action.update_tag()
    p.rig.update_tag()


def verify(sc):
    """Check saved controls, surface fields and the loaded palms and soles."""
    body,trim=sc.objects[NAME],sc.objects[DETAIL]
    assert body.parent==trim.parent
    action=body.parent.animation_data.action
    assert action.users==1 and action[MARK]>70
    tree=body.modifiers[FLEX].node_group
    assert all(link.is_valid for link in tree.links)
    controls=tree.animation_data.action.fcurves
    assert len(controls)==2*_MODES+len(_HAIR)+5
    for curve in controls:
        points=curve.keyframe_points
        assert tuple(points[0].co)==(SPAN[0],0.) and tuple(points[-1].co)==(SPAN[1],0.)
    for obj in (body,trim):
        stack=list(obj.modifiers)
        i=next(i for i,m in enumerate(stack) if m.type=='ARMATURE')
        assert stack[i-1].node_group==tree
        for name in _FIELDS+_BIND+_HAIR:
            a=obj.data.attributes[name]
            assert a.domain=='POINT' and len(a.data)==len(obj.data.vertices)

    for obj,indices in ((body,(5,)),(trim,(3,4,5,6))):
        for index in indices:
            mat=obj.material_slots[index].material
            assert mat.users==1 and all(link.is_valid for link in mat.node_tree.links)
            for curve in mat.node_tree.animation_data.action.fcurves:
                points=curve.keyframe_points
                assert len(points)==4 and points[0].co[1]==points[-1].co[1]
    # Reconstruct the contacts from the finished channels. These tests
    # also work after a reload and never move the scene's playhead.
    f=np.array([387.,391.,393.,396.,397.,402.,405.,409.,419.,422.])
    p=B._sample(body,539,f)
    for s,j,k in SIDES:
        wrist=B._world(p,p.oldp[:,j+2])-ORIGIN
        marks=_mark(p,s)[0]
        held=f<=(393. if s>0 else 397.)
        assert length(wrist[held]-marks[held]).max()<.0001
    for k,a,b,where in ((12,387,393,(-.474,.112,-.11715)),
                        (19,402,409,(.165,-.114,.0751)),
                        (12,419,422,(.442,.118,.0751))):
        ankle=B._world(p,p.oldp[:,k])-ORIGIN
        planted=(f>=a)&(f<=b)
        assert length(ankle[planted]-where).max()<.001
    return {539:dict(channels=int(action[MARK]),controls=len(controls),
                     start=int(SPAN[0]),end=int(SPAN[1]))}


def apply(sc):
    """Fit 539 to the top treads and the two curved nickel uprights."""
    body,trim=sc.objects[NAME],sc.objects[DETAIL]
    assert body.parent==trim.parent
    action=body.parent.animation_data.action
    if action.get(MARK):
        return verify(sc)
    # Retain source keys at non-integer times as well as a regular
    # quarter-frame sampling for the short hand and toe pivots.
    a,b=SPAN
    source=np.concatenate([P._keys(fc)[:,0] for fc in action.fcurves])
    f=np.unique(np.r_[np.arange(a,b+.01,.25),source[(source>a)&(source<b)]])
    assert np.min(np.diff(f))>.01
    p=B._sample(body,539,f)
    p._loc=p.loc.copy()
    v=P._coords(body)
    w={j:P._group(body,P.BONES[j]) for j in (9,16,12,19)}
    _play(p,v,w)
    _details(p,(body,trim))
    _sheen((body,trim))
    _bake(p)
    return verify(sc)
