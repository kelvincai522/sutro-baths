"""The first jump, from the landing and the near rail.

Corrections in the bathers' local axes (left, back, up). Positions in metres,
hand and foot marks in millimetres, rotations in degrees. Motion, pressure and
cloth are baked at installation. The file needs no handlers on playback.
"""
import numpy as np
import perch as P
import footboard as B
import shorecrowd as D
from perch import (_x as X, _y as Y, _z as Z, _unit as unit, _norm as length,
                   _mv as move, _transpose as T, _dot as dot, _xyz as xyz,
                   _basis as basis, _path as path, _arc as arc, _pulse as pulse,
                   _ramp as ramp, _rotation as matrix)

LABEL = 'A stir at the railing'
ROLES = {486:'Sun • hip', 487:'Sun • bow', 488:'Sun • at_rest',
         489:'Life saver', 490:'Sun • wave', 491:'Sun • rail',
         492:'Sun • listen', 493:'Sun • hip', 494:'Sun • explain'}
NAMES = {k:name+'  ·  '+str(k) for k,name in ROLES.items()}
# The outer wool skirt and the welt sewn round it.
SKIRTS = {486:(19811,22395), 487:(19811,22395), 491:(22555,25139),
          492:(19811,22395)}
# Optical centre in mm relative to the bone and the bearing of the centre
# of the iris on the fitted eyeball. The two cap portraits change their
# sockets very slightly as the jaw opens. Use their mean rest measurements.
OPTICS = {
    (486,23): (-2.72247, -3.13029, -0.37222, -0.12713, -2.7143),
    (486,24): (2.70738, -3.10976, 0.67106, 1.60891, -4.52582),
    (487,23): (0.62217, -0.76078, -1.57754, 1.35509, 0.25805),
    (487,24): (-0.4481, -0.701, 0.27544, 0.28963, -1.97137),
    (488,23): (1.40707, 2.23671, 0.01555, 6.42817, -6.28808),
    (488,24): (-1.5655, 2.23124, 0.12946, -4.73772, -8.01087),
    (489,23): (-0.00305, -7.85681, -0.1397, 2.77893, -7.93039),
    (489,24): (-0.14396, -7.8882, 0.59028, -0.92, -9.68068),
    (490,23): (0.0597, -0.22211, -0.04651, 2.19088, -2.68294),
    (490,24): (-0.0597, -0.22211, -0.04651, -0.48633, -4.36962),
    (491,23): (-0.02063, -0.04035, 0.10466, 0.61849, -2.19705),
    (491,24): (0.02063, -0.04035, 0.10466, 1.0021, -3.98828),
    (492,23): (-0.0264, -0.03422, 0.09012, 0.62664, -1.91345),
    (492,24): (0.0264, -0.03422, 0.09012, 0.98887, -3.76146),
    (493,23): (-0.07356, -0.18991, -0.04459, 2.8766, -2.38594),
    (493,24): (0.07356, -0.18991, -0.04459, -1.17525, -4.07296),
    (494,23): (0.04237, -0.21247, 0.36093, 6.63521, -6.15534),
    (494,24): (-0.04237, -0.21247, 0.36093, -5.00616, -7.87479),
}

# Moving point of interest, sampled from the actual first jump. Follow the
# surface after the head goes under, then allow for the start of the swim.
JUMP = [
    (1,33.636,19.182,3.16),(12,33.599,19.173,3.14),(18,33.583,19.11,2.88),
    (22,33.597,19.141,3.14),(25,33.609,18.962,3.36),(29,33.639,18.543,3.42),
    (32,33.650,18.226,3.29),(35,33.640,17.965,3.10),(38,33.630,17.686,2.76),
    (41,33.614,17.383,2.22),(44,33.605,17.069,1.53),(46,33.586,16.852,.986),
    (48,33.557,16.690,.51),(51,33.521,16.565,.16),(57,33.42,16.37,.11),
    (68,33.43,16.17,.08),(76,33.37,16.19,.10),(87,33.05,16.04,.09)]


def _delta(p,j,r,w=1.):
    p.set(j,r@matrix(p.q[:,j]),w)


def _rock(p,j,marks,sole):
    """Rotate the unloaded ankle around the toe pad. Resolve height from
    the lowest point on the actual sole as it rolls forward or turns."""
    f=p.f
    shift=np.zeros_like(p.loc)
    old=p.oldr[:,j]
    if not marks:
        return shift,old
    x,y,z,rise,turn=path(f,marks)
    x,y,z,rise,turn=(v*p.gain for v in (x,y,z,rise,turn))
    toe=sole-p.sk[j,0]
    rest=toe@old[0].T
    low=rest[rest[:,2] < np.min(rest[:,2])+.014]
    pivot=low[low[:,1]<np.min(low[:,1])+.036].mean(0)
    lift=Z(turn)@X(rise)
    foot=lift@old
    h0=(old[:,2]@toe.T).min(1)
    h1=(foot[:,2]@toe.T).min(1)
    shift=pivot-move(lift,pivot)
    shift[:,2]=h0-h1
    return shift+.001*xyz(x,y,z),foot


def _support(p,keys,*,left=None,right=None):
    """Resolve both knees against the original deck. Use different
    turning planes for the working and supporting legs."""
    x,y,z,yaw,bank,fan_l,fan_r=path(p.f,keys)
    w=p.gain
    shift=xyz(x,y,z)*(.001*w[:,None])
    p.set(0,Z(yaw*w)@Y(bank*w)@p.oldr[:,0])
    pelvis=matrix(p.q[:,0])
    goals={}
    for j,marks,fan in ((10,left,fan_l),(17,right,fan_r)):
        d,foot=_rock(p,j+2,marks,p.soles[j+2])
        heel=p.oldp[:,j+2]+d
        hip=move(pelvis,p.sk[j,0])
        a,b=p.lengths[j:j+2]
        arm=heel-hip-shift
        # Ease the pelvis down at the end of extension, leaving a few
        # degrees of knee flex even when one heel is well off the deck.
        lim=-np.sqrt(np.maximum((a+b-.0045)**2-dot(arm[:,:2],arm[:,:2]),0.))
        shift[:,2]=B._smooth_min(shift[:,2],shift[:,2]+arm[:,2]-lim,.006)
        goals[j]=(heel,hip,foot,fan)
    p.shift=shift
    p.loc+=move(p.root,p.scale*shift)
    for j,(heel,hip,foot,fan) in goals.items():
        a=p.oldp[:,j+1]-p.oldp[:,j]
        b=p.oldp[:,j+2]-p.oldp[:,j+1]
        axis=unit(a+b)
        pole=move(Z(fan*w),unit(a-axis*dot(axis,a)[:,None]))
        u,v=P._hinge(*p.lengths[j:j+2],heel-hip-shift,pole)
        femur=basis(u,-v)@T(basis(a,-b))@p.oldr[:,j]
        shin=basis(v,u)@T(basis(b,a))@p.oldr[:,j+1]
        p.set(j,T(pelvis)@femur)
        p.set(j+1,T(femur)@shin)
        p.set(j+2,T(shin)@foot)
        p.audit['knee '+str(j)]=np.rad2deg(np.arccos(np.clip(dot(unit(u),unit(v)),-1.,1.)))
        p.audit['foot '+str(j+2)]=heel-shift


def _torso(p,keys):
    for j,delay,yaw,lean,cant in ((1,0.,.225,.412,.40),
                                  (2,.71,.43,.36,.37),
                                  (3,1.47,.345,.228,.23)):
        a,b,c=path(p.f-delay,keys)
        _delta(p,j,Z(yaw*a)@X(lean*b)@Y(cant*c),p.gain)


def _brace(p,s,target,hand,*,pole=None,sweep=0.,w=1.):
    """Relocate the wrist, carrying the old pronation and elbow plane."""
    j=7 if s>0 else 14
    q,r=p.pose()
    a=p.oldp[:,j+1]-p.oldp[:,j]
    b=p.oldp[:,j+2]-p.oldp[:,j+1]
    if pole is None:
        old=unit(a+b)
        pole=a-old*dot(a,old)[:,None]
    ray=target-q[:,j]
    direction=unit(ray)
    if np.any(sweep):
        phi=np.deg2rad(np.broadcast_to(sweep,p.f.shape))[:,None]
        pole=np.cos(phi)*pole+np.sin(phi)*np.cross(direction,pole)
    A,B0=p.lengths[j:j+2]
    extent=B._smooth_min(length(ray),A+B0-.0012,.005)
    u,v=P._hinge(A,B0,extent[:,None]*direction,pole)
    upper=basis(u,v)@T(basis(a,b))@p.oldr[:,j]
    fore=basis(v,-u)@T(basis(b,-a))@p.oldr[:,j+1]
    p.set(j,T(r[:,j-1])@upper,w)
    p.set(j+1,T(upper)@fore,w)
    p.set(j+2,T(fore)@hand,w)
    p.audit['reach '+str(s)]=(length(ray)-extent)*w


def _anchor(p,s,j,*,offset=(0.,0.,0.),sweep=0.,w=1.):
    # Keep an existing contact in body space or, for a railing, in
    # world space. The support hand can slide along the tube.
    h=9 if s>0 else 16
    if j is None:
        end=p.oldp[:,h]-p.shift
        palm=p.oldr[:,h]
    else:
        q,r=p.pose()
        change=r[:,j]@T(p.oldr[:,j])
        end=q[:,j]+move(change,p.oldp[:,h]-p.oldp[:,j])
        palm=change@p.oldr[:,h]
    _brace(p,s,end+.001*xyz(*offset),palm,sweep=sweep,w=w)


def _free(p,s,keys,gate=1.):
    """Let the lighter wrist trail the elbow as the hand changes direction.
    Columns are the upper arm's reach, flare, rotation, then elbow bend,
    forearm roll and wrist deflection. These are additions to the take."""
    j=7 if s>0 else 14
    w=gate*p.gain
    forward,out,turn,bend,_,_=path(p.f,keys)
    roll,flex=path(p.f-1.28,keys)[4:]
    _,v,h=P._neutral(p.links,j)
    _delta(p,j,X(-forward)@Y(-s*out)@Z(s*turn),w)
    _delta(p,j+1,X(-bend)@v.T@Z(s*.68*roll)@v,w)
    _delta(p,j+2,h.T@Z(s*.32*roll)@X(-flex)@h,w)


def _rephase(p,joints,keys):
    t=path(p.f,keys)[0]
    u=arc(p.f,1.,9.,82.,92.)
    tick=p.f+(t-p.f)*u
    for j in joints:
        q=np.column_stack([np.interp(tick,p.f,col) for col in p.orig[:,j].T])
        p.set(j,matrix(q))
        if p.k==490:
            # The shortened wave crosses several widely spaced linear
            # source keys. Round the wrist reversal over two frames.
            offsets=np.arange(-2.25,2.26,.25)
            taps=np.exp(-.5*(offsets/.83)**2)
            taps/=taps.sum()
            times=p.f[:,None]+offsets
            smooth=np.column_stack([np.interp(times,p.f,col)@taps
                                    for col in p.q[:,j].T])
            p.set(j,matrix(smooth),arc(p.f,43.,51.,87.5,92.))


def _red(p):
    # The right heel lifts while she follows the rise. When the splash
    # arrives she checks a short step back with her left foot.
    f=p.f
    _support(p,[
        (1,-13,1,17,-2.1,2.,-2.,-7.), (12,17,-6,16,2.8,-1.4,5.,2.),
        (22,34,-16,22,5.4,-4.7,8.,4.),(30,47,-8,29,6.3,-4.5,10.,5.),
        (36,39,-5,19,4.4,-2.8,9.,3.),(43,11,-9,12,2.1,-.7,1.,-5.),
        (49,-51,11,2,-6.,4.,-13.,-8.),(54,-60,36,18,-7.,5.,-9.,-6.),
        (62,-9,67,20,1.,.9,6.,2.),(69,17,72,21,3.,-1.7,4.,5.),
        (76,-33,37,14,-7.,3.4,-8.,-1.6),(83,-41,9,6,-10.,3.9,-14.,-8.),
        (93,0,0,0,0.,0.,0.,0.)],
        right=[(9,0,0,0,0,0),(24,0,0,0,6.,-1.),(30,0,0,0,9.,-3.8),
               (38,0,0,0,5.,-1.8),(44,0,0,0,0.,0.)],
        left=[(43,0,0,0,0.,0.),(48,0,1,1,5.,-.5),
              (52,13,63,34,8.,4.),(57,47,133,4,1.3,7.),
              (59,48,136,0,0.,7.),(73,48,136,0,0.,7.),
              (77,45,119,9,6.,5.),(81,22,52,29,3.,1.),
              (85,0,0,0,0.,0.)])
    _torso(p,[(1,-3.,-1.3,1.4),(10,5.,3.1,.2),(20,8.,4.6,-1.7),
              (28,10.,-.8,-2.3),(34,8.,-2.5,1.4),(43,2.,3.4,2.1),
              (49,-7.,-6.,-4.2),(55,-11.,-3.6,-2.3),(62,2.,3.8,2.),
              (70,8.,4.,2.1),(81,-9.,2.,-1.5),(91,0.,0.,0.)])
    # The trailing fingers skim the folds. Leave the dress as she
    # flinches and come back in on her return.
    reach=path(f,[(1,-2.),(7,-1.),(12,1.8),(16,3.7),(21,7.8),
                  (25,10.5),(29,12.5),(31,11.8),(36,7.9),(39,8.1),
                  (41,7.),(45,2.9),(48,.8),(52,8.),(58,11.),
                  (66,.5),(71,-1.),(78,2.),(88,0.)])[0]
    _anchor(p,-1,0,offset=(-.82*reach,-.574*reach,0.),
            sweep=-6.*pulse(f,27,13)+8.*pulse(f,49,8))
    _free(p,1,[(1,-3,3,1,3,1,1),(11,-5,4,3,6,6,-3),
               (21,-5,5,-2,6,11,2),(29,6,9,5,-5,4,6),(38,2,6,-3,-4,-9,-3),
               (45,-1,1,-2,2,-4,-6),(51,9,15,8,12,11,7),
               (60,3,12,9,4,6,3),(68,4,8,5,-4,-8,5),
               (75,-3,5,3,2,-9,-4),(83,-5,5,-3,3,-4,1),(92,0,0,0,0,0,0)])
    _delta(p,6,Y(-5.6*pulse(f,50,6.7)+1.7*pulse(f,42,4.4)),p.gain)


def _pale(p):
    # She straightens to secure her cap. Only when the other woman moves
    # away does she shift onto the near leg and bend forward to look.
    f=p.f
    _support(p,[(1,-6,2,13,-2.,1.5,0.,-1.),(9,-26,9,19,-2.,3.6,3.,-5.),
                (19,-48,11,14,-4.,4.5,6.,-6.),(28,-28,18,18,1.,2.,2.,-1.),
                (37,15,13,17,4.,-1.5,-2.,3.),(47,32,-23,11,6.,-3.,-5.,9.),
                (55,49,-42,4,9.,-4.4,-6.,13.),(62,42,-29,11,6.,-3.1,-3.,6.),
                (71,35,-13,19,1.5,-2.6,5.,3.),(83,-12,19,21,-4.,3.,-5.,-5.),
                (92,0,0,0,0.,0.,0.,0.)],
        right=[(35,0,0,0,0.,0.),(46,0,0,0,5.2,1.2),(56,0,0,0,12.,5.1),
               (64,0,0,0,9.7,4.),(75,0,0,0,1.,.5),(79,0,0,0,0.,0.)])
    _torso(p,[(1,2.,1.,-1.),(13,-4.,-1.7,-2.),(23,-3.,-2.6,1.),
              (31,5.,-.8,2.),(40,9.,2.,1.4),(49,13.,7.,-1.6),
              (57,8.,8.,-3.4),(66,-4.,3.,3.),(78,-6.,-1.8,3.),
              (88,1.,1.6,-1.),(94,0.,0.,0.)])
    _free(p,1,[(1,-1.,2.,2.,3.,-2.,1.),(16,0.,0.,0.,0.,0.,0.),
               (28,0.,0.,0.,0.,0.,0.),(36,1.,4.,5.,1.,-3.,-2.),
               (45,2.,1.,1.,-4.,-5.,-6.),(56,-6.,6.,-2.,-6.,4.,-5.),
               (66,3.,6.,1.,4.,16.,7.),(74,6.,6.,9.,3.,17.,3.),
               (85,1.,4.,13.,-4.,1.,-5.),(92,0.,0.,0.,0.,0.,0.)])
    # Once her fingers have found the band they stay with the skull.
    _anchor(p,1,5,w=arc(f,7.,15.,26.,35.),sweep=1.6*pulse(f,20.,5.))
    _anchor(p,-1,0,sweep=3.*pulse(f,33.,15.))
    _free(p,-1,[(1,0,0,0,0,0,0),(17,2,5.1,-2,3,4,2),
                (35,-1,3,1,2,7,1),(46,2,5,2,6,-3,4),
                (54,9,8,-6,6,7,7),(65,1,6,-4,4,5,1),
                (81,1,4,-2,3,4,3),(90,0,0,0,0,0,0)])


def _claps(p):
    # Five contacts, in time with the recorded beats. Allow the trailing
    # wrist to do most of the travelling. The next upswing is shorter.
    f=p.f
    _support(p,[(1,-40,16,14,-6.,3.6,-4.,-6.), (11,-59,12,9,-7.,4.3,-8.,-4.),
                (18,-37,-4,5,-4.,2.,-4.,-5.),(28,18,-19,21,3.,-1.8,5.,-2.),
                (38,56,-42,1,6.,-4.,7.,2.),(46,72,-54,-18,9.,-5.4,8.,3.),
                (51,70,-36,-9,8.,-5.3,7.,2.),(55,63,-31,-12,8.,-5.,5.,1.),
                (61,33,-12,1,4.,-2.,3.,-1.),(68,-15,-10,7,-.3,1.,0.,-4.),
                (76,-65,-31,-6,-5.,4.5,-7.,-8.),(85,-57,4,2,-4.,3.,1.5,-2.),
                (93,0,0,0,0.,0.,0.,0.)],
        right=[(29,0,0,0,0.,0.),(43,0,0,0,7.,1.),(52,0,0,0,11.,3.2),
               (60,0,0,0,5.,1.),(67,0,0,0,0.,0.)])
    _torso(p,[(1,-5.,4.,-.6),(15,-4.,3.,-1.),(22,2.,.9,1.),
              (30,4.,-3.2,3.),(38,7.,4.6,1.4),(46,6.,9.2,-2.),
              (51,5.,4.6,-2.3),(55,4.,6.3,-1.5),(61,1.,2.5,-.9),
              (69,-4.,4.2,1.4),(76,-6.,5.6,3.),(85,-3.,-.2,1.),
              (94,0.,0.,0.)])
    # Free both palms from the seams before the lift.
    for s,j in ((1,7),(-1,14)):
        home=ramp(f,38.,32.)
        open_=home*(8.4+1.9*s+1.4*pulse(f,15.+s*6.,9.))
        turn=home*(4.*s*pulse(f,20.-s*7.,10.)-3.5*s)
        _delta(p,j,Y(-s*open_)@X(turn))
        _delta(p,j+1,X(-home*(4.5+3.5*pulse(f,21.+5.*s,7.))))
    window=arc(f,34.6,43.,79.8,88.2)
    dx,dy,dz,bank,angle=path(f,[
        (36,-18,32,-38,1.,2.),(42,14,4,-33,4.,4.),
        (47,45,-12,5,8.,2.),(51,48,4,24,7.,1.),
        (55,39,1,11,6.,0.),(59,15,-3,38,1.,-2.),
        (62,7,-13,29,-1.,-3.),(66,-18,8,11,-3.,-2.),
        (69,-21,12,-7,-4.,2.),(73,-32,26,-19,-7.,4.),
        (76,-44,19,-46,-6.,5.),(81,-33,18,-39,-3.,1.),
        (86,2,26,-12,0.,0.)])
    # A common moving plane takes both palms through the five accents.
    # The thumb is held open and the fingers cross at slightly under 18°.
    # Fit to the two cupped surfaces including the thenar pads.
    center=(p.oldp[:,9]+p.oldp[:,16])*.5+.001*xyz(dx,dy,dz)
    travel,roll=path(f,[
        (36,399.,-2.),(41,355.,2.),(43,292.,3.),
        (45,154.,1.),(46.5,17.,-2.),(46.75,0.,-3.),(47.,0.,-3.),
        (47.25,22.,-3.),(49,161.,2.),(50.65,212.,5.),
        (52,172.,4.),(54.25,16.,1.),(54.5,0.,1.),(54.75,0.,1.),
        (55,13.,1.),(56.6,123.,0.),(58.25,151.,-2.),
        (60,107.,-4.),(61.75,11.,-3.),(62.,0.,-3.),(62.25,0.,-3.),
        (62.5,18.,-3.),(64,191.,-5.),(65.55,243.,-8.),
        (67.,171.,-7.),(68.75,21.,-5.),(69.,0.,-5.),(69.25,0.,-5.),
        (69.5,11.,-5.),(71.,124.,-3.),(72.81,175.,-1.),
        (74.5,104.,1.),(76.,12.,3.),(76.25,0.,3.),(76.5,0.,3.),
        (76.75,9.,3.),(79.,186.,-1.),(82.,394.,-4.),(86.,417.,-6.)])
    p.press=arc(f,42.,45.,77.5,80.)*ramp(travel,23.,0.)
    loose=ramp(travel,9.,225.)
    spin=Z(angle)@Y(bank)@X(roll)
    for s,share,tilt,twist,pitch in ((1,.312,36.36,5.37,-.50),
                                     (-1,.688,54.06,-6.25,-4.83)):
        end=.001*s*xyz(21.88+travel*share,1.855+loose*(15.+share*11.),
                       14.525+travel*(.064 if s>0 else .09))
        axes=np.array([[0.,0.,-s],[-1.,0.,0.],[0.,s,0.]])
        palm=X(-tilt)@axes@X(twist)@Y(pitch)@p.palms[s].T
        bend=Z((8. if s>0 else -14.)*loose)@X((5.-s*3.)*loose)
        _brace(p,s,center+move(spin,end),spin@bend@palm,
               w=window,sweep=s*(4.6*pulse(f,61.,12.)-3.))


def _guard(p):
    # The attendant follows the board to his right, supporting his weight
    # on his planted left palm while he checks the landing area.
    f=p.f
    _support(p,[(1,11,-4,11,2.,-1.,3.,0.),(17,-21,5,14,-2.,2.,-3.,-5.),
                (27,-18,10,11,-1.,1.,-3.,-6.),(42,8,-8,-4,1.,-.4,3.,-2.),
                (51,28,-17,-8,1.5,-2.,5.,1.),(66,18,8,5,-3.,-1.1,-1.,3.),
                (77,4,11,12,-4.,.3,-4.,1.),(91,0,0,0,0.,0.,0.,0.)])
    _torso(p,[(1,4.,-1.,.3),(15,-3.,.7,-2.),(23,-2.,-1.7,1.),
              (38,1.,1.6,.1),(49,1.8,3.,1.5),(57,-1.,1.,.2),
              (69,-4.,-2.,-1.4),(80,-5.,-.7,-1.4),(92,0.,0.,0.)])
    _anchor(p,1,0)
    _anchor(p,1,None,w=arc(f,23.,34.,84.,91.),sweep=2.8*pulse(f,54,12.))
    reach=path(f,[(1,1.8),(10,2.35),(14,2.45),(18,4.1),
                  (22,4.65),(28,4.84),(34,2.85),(41,3.27),
                  (45,2.88),(51,.7),(59,-1.2),(67,-2.45),(80,0.)])[0]
    _anchor(p,-1,0,offset=(-.82*reach,-.574*reach,0.),
            sweep=5.4*pulse(f,46,13.)-4.4*pulse(f,18,9.))


def _signal(p):
    # A brief raised hand to the swimmer after he surfaces. Delay the
    # elbow lift until the jump is over, keeping the hand above the tube.
    f=p.f
    _support(p,[(1,27,9,14,3.2,-2.,1.,4.),(15,35,21,13,5.,-3.,4.,7.),
                (27,9,4,9,1.,-.8,0.,2.),(40,-36,19,8,-4.,3.,-5.,-2.),
                (49,-36,7,11,-4.,2.,-4.,-3.),(56,-14,-3,17,-1.,1.4,1.,0.),
                (66,38,-19,9,3.,-2.1,3.,7.),(76,47,-12,13,6.,-3.1,4.,9.),
                (86,21,-6,8,3.,-.9,2.,2.),(92,0,0,0,0.,0.,0.,0.)])
    _torso(p,[(1,1.,-.7,1.),(16,3.,2.,1.),(29,1.,1.,-1.),
              (44,-5.,3.5,-1.6),(51,-3.,5.4,-2.3),(62,1.,.9,1.6),
              (68,4.,-2.,2.),(76,6.,2.,1.4),(84,1.,4.,-1.),(92,0.,0.,0.)])
    _rephase(p,(6,7,8,9),[(1,1.),(19,19.),(31,28.),(42,30.8),
                         (48,33.6),(54,38.),(62,46.6),(69,56.),
                         (77,70.4),(84,83.2),(93,93.)])
    _delta(p,7,Y(-1.28*pulse(f,35.6,5.6)))
    _free(p,-1,[(1,3.,.2,-4.,3.,-1.,2.),(19,6.,-1.,-2.,4.,7.,3.),
                (35,1.,-.7,-1.,2.,4.,5.),(49,4.,.6,3.,2.,-2.,-5.),
                (63,-4.,2.,1.,3.,3.,4.),(75,-6.,2.,1.,6.,7.,-7.),
                (87,1.,1.,0.,-1.,-1.,1.),(92,0.,0.,0.,0.,0.,0.)])


def _rail(p):
    # Her weight crosses to the hand at the post. The heel on the
    # unloaded side rolls up as she gets over the bar for a better view.
    f=p.f
    _support(p,[(1,24,4,12,4.,-2.1,6.,-1.),(9,28,-7,7,2.,-2.,6.,-2.),
                (22,-29,-14,13,-4.,2.,2.,-4.),(29,-47,-9,21,-6.,3.4,-3.,-6.),
                (39,-35,-27,8,-5.,2.7,-5.,-4.),(48,-21,-42,-15,-1.,1.4,-9.,-6.),
                (56,-27,-30,-8,-1.,3.1,-8.,-4.),(63,-18,-19,11,2.,1.7,-4.,-3.),
                (74,29,6,19,6.,-2.1,2.,5.),(82,28,7,14,4.,-1.8,4.,4.),
                (92,0,0,0,0.,0.,0.,0.)],
        left=[(24,0,0,0,0.,0.),(33,0,0,0,4.,-1.8),(44,0,0,0,9.,-4.9),
              (53,0,0,0,13.,-6.1),(60,0,0,0,6.,-4.3),(70,0,0,0,0.,0.)])
    _torso(p,[(1,3.,-2.,1.7),(14,-3.,1.,-2.),(26,-5.,-3.2,-2.1),
              (34,-3.,-4.,1.),(45,-1.,3.1,.7),(51,1.5,5.,-1.3),
              (58,1.,2.,-1.4),(66,0.,-.2,-1.),(74,4.,-.8,3.),
              (82,6.,.8,2.),(93,0.,0.,0.)])
    slide=path(f,[(1,12.),(12,12.),(18,-7.),(23,-39.),
                  (29,-47.),(54,-47.),(66,-11.),(73,0.)])[0]
    lift=5.4*pulse(f,19.3,4.1)
    _anchor(p,-1,None,sweep=4.2*pulse(f,49,10)-5.3*pulse(f,20,8))
    _anchor(p,1,None,offset=(slide,lift*.43,lift),
            sweep=6.7*pulse(f,31,12),w=ramp(f,71.,60.))
    _free(p,1,[(58,0.,0.,0.,0.,0.,0.),(68,1.,3.,4.,3.,5.,3.),
               (76,4.,8.,6.,4.,13.,7.),(82,5.,6.,9.,1.,19.,-2.),
               (90,0.,.5,1.,0.,1.,0.),(93,0.,0.,0.,0.,0.,0.)])


def _breath(p):
    # The hand comes up late, and rests against the dress while the
    # sternum drops. Keep the other shoulder low for the reply.
    f=p.f
    _support(p,[(1,-37,3,4,-3.,3.,-1.,-6.),(11,-42,-11,14,-6.,3.4,-9.,-8.),
                (24,23,3,17,1.,-2.,2.,3.),(36,43,-14,8,4.,-4.,5.,7.),
                (43,41,-19,3,4.,-2.,7.,9.),(49,36,-9,9,2.,-1.,5.,6.),
                (53,7,8,22,-1.,1.,-2.,-1.),(58,-21,26,13,-4.,2.7,-4.,-9.),
                (69,-42,6,9,-6.,3.,-9.,-5.),(79,-19,-12,12,-2.,1.4,-6.,-4.),
                (92,0,0,0,0.,0.,0.,0.)],
        right=[(20,0,0,0,0.,0.),(32,0,0,0,4.,2.),(42,0,0,0,8.,4.),
               (51,0,0,0,2.,1.),(56,0,0,0,0.,0.)])
    _torso(p,[(1,-3.,1.4,-2.),(11,-5.,.4,-3.),(23,1.,-.4,2.),
              (36,4.,-1.6,3.),(45,3.,4.6,1.),(52,1.,-2.,-1.),
              (59,-6.,-3.8,-2.3),(68,-5.,1.2,-2.6),(79,-3.8,3.7,-1.6),
              (93,0.,0.,0.)])
    _rephase(p,(13,14,15,16),[(1,1.),(14,14.),(25,24.),(36,29.),
                              (43,34.),(51,43.),(57,53.),(67,65.),
                              (72,72.),(94,94.)])
    _free(p,1,[(1,-3,3,-1,2,2,1),(16,4,5,-3,7,11,-4),
               (26,-1,3,1,1,-3,1),(41,-6,2,4,1,0,2),
               (50,-4,4,0,2,-5,-1),(58,9,8,-7,8,4,8),
               (66,6,7,-4,4,8,2),(80,0,3,2,1,-1,2),(92,0,0,0,0,0,0)])


def _listener(p):
    # Lean in for the end of the sentence, start to reply, then turn
    # past the speaker. The left heel lifts as the near shoulder dips.
    f=p.f
    _support(p,[(1,19,8,17,3.,-2.,4.,3.),(13,46,-7,18,7.,-4.,8.,7.),
                (24,35,-5,12,6.,-3.,9.,6.),(32,27,12,6,5.,-1.8,5.,4.),
                (41,9,4,9,2.,-.7,1.,1.),(47,-31,-1,15,-3.,2.,-6.,-4.),
                (55,-51,-18,6,-6.,4.,-12.,-9.),(64,-44,-13,2,-6.,3.6,-9.,-6.),
                (74,-15,4,9,-2.,2.,-2.,-4.),(86,0,0,0,0.,0.,0.,0.)],
        left=[(40,0,0,0,0.,0.),(49,0,0,0,5.2,-2.),(57,0,0,0,9.8,-6.),
              (63,0,0,0,8.4,-5.),(73,0,0,0,0.,0.)])
    _torso(p,[(1,6.,-.7,2.),(12,7.,3.,.7),(21,4.,-1.,2.3),
              (31,4.,1.7,1.2),(40,1.,-.3,-.8),(48,-4.,-2.,-2.3),
              (57,-8.,4.,-3.),(67,-6.,2.,-2.),(80,0.,0.,0.)])
    give=.85*pulse(f,32.,10.)
    _anchor(p,-1,0,offset=(-.82*give,-.574*give,0.),
            sweep=-3.*pulse(f,14,8)+6.*pulse(f,57,11))
    _free(p,1,[(1,-1,2,0,1,-2,-1),(14,-6,2,-2,2,1,1),
               (19,-3,3,-4,4,3,-3),(24,3,6,-3,22,11,-7),
               (31,8,8,-11,56,29,-4),(36,9,8,-13,62,38,4),
               (42,4,6,-9,34,19,7),(48,1,5,1,8,1,4),
               (56,-3,3,2,4,-6,1),(68,-4,1,-2,2,-6,-4),(81,0,0,0,0,0,0)])


def _speaker(p):
    f=p.f
    _support(p,[(1,18,-4,11,2.7,-1.8,4.,2.),(11,-31,-21,14,-3.6,2.,-7.,-5.),
                (21,-21,-17,10,-2.8,2.1,-4.,-4.),(28,12,9,12,2.,-1.1,5.,2.),
                (39,34,14,4,4.,-3.7,6.,4.),(46,25,9,9,3.,-2.7,4.,3.),
                (55,8,-5,15,1.,-1.5,3.,0.),(67,-32,-8,12,-3.,2.7,-3.,-2.),
                (78,0,0,0,0.,0.,0.,0.)])
    _torso(p,[(1,2.,-3.,-2.6),(9,-3.,4.7,2.2),(15,-2.,1.4,2.6),
              (21,-2.,4.6,2.4),(31,3.,-.3,-.6),(39,5.,-4.,-1.5),
              (47,-1.,.4,2.),(56,-2.,3.,1.6),(65,-3.,2.,1.),(78,0.,0.,0.)])
    _free(p,-1,[(1,-1.,2.,1.,3.,-7.,-1.),(8,3.,3.,-1.,9.,-15.,2.),
                (13,1.,1.,2.,1.,-6.,6.),(20,5.,3.,4.,2.,22.,11.),
                (24,2.,7.,4.,-6.,27.,5.),(32,-4.,7.,2.,-9.,14.,-3.),
                (40,-5.,1.,2.,4.,-3.,-4.),(50,2.,3.,1.,5.,2.,2.),
                (62,-2.,1.,0.,3.,9.,1.),(75,0.,0.,0.,0.,0.,0.)])
    _free(p,1,[(1,-2,2,3,6,-3,4),(12,-9,5.3,1,3,-4,1),
               (19,-3,4,4,12,-9,-4),(31,2,2,1,5,-4,1),
               (43,-5,1,2,6,-3,3),(54,3,5,1,8,-7,2),
               (67,-2,2,0,4,1,-2),(78,0,0,0,0,0,0)])


ACT = {486:_red,487:_pale,488:_claps,489:_guard,490:_signal,491:_rail,
       492:_breath,493:_listener,494:_speaker}



def _eyes(p):
    q,r=p.pose()
    center=np.mean([OPTICS[p.k,j][:3] for j in (23,24)],axis=0)
    return B._world(p,(q[:,23]+q[:,24])*.5+move(r[:,5],center*.001))


def _marks(ps):
    # The eyes arrive first. Switch directions in angular space so a
    # quick glance across the camera never passes through the observer.
    friends={k:_eyes(p) for k,p in ps.items() if k in ACT}
    for k,p in ps.items():
        if k not in ACT:continue
        f=p.f
        def aim(a):
            return move(T(p.root),a-friends[k])/p.scale
        def between(a,b,u):
            h,r=P._azimuth(a)
            z,m=P._azimuth(b)
            h=h+u*((z-h+180.)%360.-180.)
            return B._gaze_direction(h,r+u*(m-r))*(length(a)+u*(length(b)-length(a)))[:,None]
        def change(a,b,start,end):
            return between(a,b,ramp(f,start,end))
        def previous():
            ray=-p.oldr[:,23:25,:,1].mean(1)
            return unit(ray)*2.8
        delay={486:.58,487:1.,488:.37,489:.81,490:1.2,491:1.16,492:1.9,
               493:2.2,494:3.1}[k]
        dive=aim(path(f-delay,JUMP).T)
        if k==486:
            stair=aim(path(f,[(53,27.704,21.166,2.519),(61,27.874,21.101,2.559),
                              (71,28.035,21.208,2.745),(76,28.111,21.198,2.8),
                              (81,28.198,21.131,2.883),(86,28.345,21.103,2.841),
                              (91,28.498,21.149,2.919)]).T)
            goal=change(dive,stair,69.4,85.)
        elif k==487:
            friend=aim(friends[486])
            goal=change(previous(),dive,19.7,35.5)
            goal=change(goal,friend,60.5,69.4)
            goal=change(goal,previous(),79.,91.)
        elif k in (488,489,490):
            goal=change(dive,previous(),74.,89.)
        elif k==491:
            friend=aim(friends[492])
            goal=change(between(previous(),friend,.29),dive,4.5,19.6)
            goal=change(goal,friend,65.4,82.5)
        elif k==492:
            friend=aim(friends[491])
            goal=change(friend,dive,14.2,22.4)
            goal=change(goal,friend,70.4,77.)
        elif k==493:
            friend=aim(friends[494])
            hand=aim(B._mark(ps[494],16))
            friend=between(friend,hand,.72*arc(f,8.,13.,16.,20.))
            goal=change(friend,dive,38.5,58.)
        else:
            friend=aim(friends[493])
            hand=aim(B._mark(ps[493],9))
            goal=between(friend,hand,.67*arc(f,29.,34.,39.,43.))
            goal=change(goal,dive,54.,66.)
        p.target=friends[k]+move(p.root,goal*p.scale)


# Frame, head tilt, chin lift and turn. The gaze holds a mark while the
# head settles or punctuates a word. The lids trail a downward glance.
TILT = {
    486:[(1,-5.,1.,3.),(10,-2.,2.,2.),(19,-1.,-3.,-1.),(27,4.,2.,-3.),
         (38,3.,.7,-1.),(47,-2.,-2.,3.),(54,-5.,4.,-3.),(67,2.,-1.,-2.),
         (74,2.,1.,-3.),(83,-3.,-1.,2.),(91,-4.,1.,1.)],
    487:[(1,3.,-2.,2.),(9,-2.,1.,-3.),(17,-5.,-1.,-1.),
         (24,-4.,.8,2.),(34,3.,3.,4.),(46,5.,-3.,1.),(58,1.,-1.,-3.),
         (65,-4.,2.,2.),(73,-5.,-2.,-1.),(83,1.,3.,1.),(90,1.,0.,-1.)],
    488:[(1,-4.,2.,-2.),(15,-1.,.8,1.),(21,-2.,-1.,1.),
         (30,2.,3.,1.),(42,4.,-1.,-2.),(48,3.,-3.,-2.),
         (53,1.,3.,-1.),(59,-1.,-1.,1.),(68,-3.,1.,3.),
         (76,-5.,-1.4,1.),(86,-2.,.3,-2.)],
    489:[(1,-2.,1.,2.),(14,-4.,-1.,1.),(22,-2.,.8,-1.),
         (35,1.,2.,-2.),(49,4.,-2.,-1.),(58,1.,-2.,2.),
         (66,-1.,1.,1.),(79,-3.,-1.,-2.)],
    490:[(1,3.,-1.,-2.),(16,4.,1.,2.),(28,-1.,2.,1.),
         (42,-4.,-.4,-2.),(51,-4.,-2.,-1.),(61,1.,2.,2.),
         (72,4.,3.,1.),(82,2.,-2.,-3.)],
    491:[(1,5.,2.,1.),(10,1.,1.,-3.),(19,-3.,-1.,-1.),
         (30,-5.,3.,2.),(43,-2.,-2.,1.),(51,1.,-3.,-1.),
         (63,3.,-1.,-2.),(73,2.,1.,3.),(82,6.,3.,4.),(89,4.,-2.,3.)],
    492:[(1,-3.,2.,3.),(9,-6.,-3.,1.),(14,-3.,1.,-2.),
         (21,1.,1.,-1.),(33,4.,2.,2.),(42,5.,.7,2.),(51,-1.,-1.,1.),
         (57,-3.,5.,-1.),(67,-4.,-2.,1.),(76,-2.,1.,-2.),
         (83,2.,-3.,3.),(87,3.,1.,1.)],
    493:[(1,-2.,1.,-1.),(8,1.,2.,3.),(14,4.,-1.,1.),(19,3.,1.,3.),
         (25,5.,-3.,2.),(31,2.,3.,1.),(36,1.,1.,2.),
         (41,-1.,.7,-4.),(54,-5.,-3.,-4.),(64,-3.,-1.,-2.),
         (77,-1.,1.,1.)],
    494:[(1,-4.,1.,-2.),(8,-2.,-3.,1.),(16,4.,1.,2.),(22,3.,-2.,-1.),
         (26,2.,3.,1.),(34,-3.,-1.,2.),(41,-4.,2.,-3.),
         (47,-2.,1.,2.),(61,2.,-1.,1.),(69,2.,-2.,3.)]}


def _look(p):
    f=p.f
    k=p.k
    lag={486:1.74,487:1.96,488:1.4,489:1.74,490:2.01,491:1.85,
         492:1.9,493:1.75,494:1.47}[k]
    w=p.gain
    for j in (4,5,21,22,23,24):
        p.q[:,j]=p.orig[:,j]
    q,r=p.pose()
    toward=unit(B._local(p,p.target)-q[:,5])
    follow=np.column_stack([np.interp(f-lag,f,v) for v in toward.T])
    relative=move(T(r[:,3]),follow)
    h,v=P._azimuth(relative)
    cant,nod,turn=path(f,TILT[k])
    h=np.clip(.833*h+turn,-61.,61.)
    v=np.clip(.776*v+nod,-34.,29.)
    head=Z(h)@X(-v)@Y(cant)
    neck=matrix(P._mix(np.tile([1.,0.,0.,0.],(len(f),1)),head,.435))
    p.set(4,neck,w)
    p.set(5,T(neck)@head,w)
    q,r=p.pose()
    correction=np.zeros_like(f)
    for j in (23,24):
        values=np.asarray(OPTICS[k,j])
        center=values[:3]*.001
        optic=Z(values[3])@X(-values[4])
        local=move(T(r[:,5]),B._local(p,p.target)-q[:,j])-center
        h,v=P._azimuth(local)
        p.audit['eye '+str(j)]=np.column_stack((h,v))
        yaw=np.clip(h,-24.,24.)
        pitch=np.clip(v,-17.,14.)
        p.set(j,Z(yaw)@X(-pitch)@optic.T,w)
        p.socket[j]=(center-move(matrix(p.q[:,j]),center))*w[:,None]
        correction+=pitch*.5
    close=np.clip(np.abs(np.rad2deg(2.*np.arcsin(p.orig[:,21,1])))/24.7,0.,1.)
    if k==488:
        close=np.maximum(close,.71*arc(f,31.7,33.3,33.8,36.8))
    # Keep all full blinks in the original performance.
    w_lid=w*ramp(f,84.,76.)
    lid=(1.-close)*np.clip(-.35*correction,-3.6,5.7)
    lift=0.
    if k==489:
        # The attendant has deep-set eyes. Clear his upper lashes as
        # he follows the board, leaving his full blinks untouched.
        lift=(1.-close)*path(f,[(1,4.7),(12,4.1),(22,5.3),(36,4.9),
                                (42,6.1),(48,6.9),(55,5.7),(64,6.2),
                                (72,5.8),(79,4.6)])[0]
    p.set(21,X(lid-lift+24.7*close),w_lid)
    p.set(22,X(.18*lid-8.9*close),w_lid)


def _direct(players):
    for k,p in players.items():
        if k not in ACT:continue
        p.gain=ramp(p.f,92.,79.)
        p.socket={}
        ACT[k](p)
    for _ in range(3):
        _marks(players)
        for k,p in players.items():
            if k in ACT:_look(p)
    for k,p in players.items():
        if k not in ACT:continue
        if k==487:
            _anchor(p,1,5,w=arc(p.f,7.,15.,26.,35.),sweep=1.6*pulse(p.f,20.,5.))
        end=p.gain<=0.
        p.q[end]=p.orig[end]
        p.loc[end]=p._loc[end]


def _axes(p,v,w):
    return {s:D._axes(p,v,w[:,j],j,s) for s,j in ((1,9),(-1,16))}


# Curl in the hand's own frame. Zero is an open hand, one a loose
# palm and two a close gather. Separately hinge each finger and thumb.
GESTURE = {
    (486,1):[(1,.98),(10,.63),(17,.25),(24,.37),(29,.04),(36,.26),
             (43,.6),(49,1.38),(54,1.67),(63,1.1),(74,.53),(83,.84)],
    (486,-1):[(1,.61),(13,.33),(27,.12),(38,.17),(47,.67),(54,1.03),
              (63,.48),(71,.28),(79,.64),(88,.47)],
    (487,1):[(1,1.18),(7,.72),(12,.11),(24,.16),(34,.39),(45,.93),
             (55,1.34),(61,.91),(69,.24),(74,.11),(82,.94)],
    (487,-1):[(1,.54),(14,.41),(20,.82),(33,.63),(49,.76),(54,1.3),
              (61,1.13),(70,.51),(84,.42)],
    (488,1):[(1,.76),(10,1.17),(19,.82),(29,1.22),(36,.71),(43,.17),
             (45.,0.),(47.5,0.),(50.5,.26),(53.,0.),(55.5,0.),(58.,.11),
             (61.,0.),(62.75,0.),(65.8,.24),(68.,0.),(70.,0.),(72.7,.15),
             (75.,0.),(77.25,0.),(81.,.29),(86.,.75),(91.,.31)],
    (488,-1):[(1,.83),(17,.52),(24,.71),(31,.53),(35,.31),(40,.06),
              (45.,0.),(47.5,0.),(50.25,.13),(53.,0.),(55.5,0.),(58.4,.29),
              (61.,0.),(63.,0.),(65.45,.15),(68.,0.),(70.,0.),(72.6,.19),
              (75.,0.),(77.,0.),(82.,.49),(87.,.68)],
    (489,1):[(1,.3),(22,.27),(26,.43),(31,.21),(37,.04),(44,.54),
             (78,.42),(85,.91)],
    (489,-1):[(1,.34),(14,.18),(20,.29),(29,.3),(40,.36),(48,.41),
              (60,.18),(68,.21),(77,.33),(85,.27)],
    (490,1):[(1,.93),(18,1.21),(33,1.46),(41,1.22),(49,.81),(54,.76),
             (63,.09),(69,.01),(75,.33),(80,.19),(86,.25)],
    (490,-1):[(1,.61),(9,.87),(17,.58),(28,.9),(39,1.37),(48,.83),
              (63,.33),(74,.58),(85,.72)],
    (491,1):[(53,.63),(57,.54),(63,.76),(71,.26),(75,.11),(82,1.12),
             (86,.88)],
    (492,1):[(1,.76),(12,.61),(25,.73),(38,1.07),(46,1.22),(52,.42),
             (57,.23),(62,.39),(71,1.35),(81,1.22)],
    (492,-1):[(1,.87),(16,.68),(30,.79),(40,1.38),(48,.67),(54,.17),
              (77,.31),(83,.63),(88,.92)],
    (493,1):[(1,.41),(9,.81),(17,1.26),(21,1.04),(29,.12),
             (34,.27),(41,.58),(49,.9),(71,1.18),(82,.96)],
    (493,-1):[(1,.23),(15,.38),(34,.18),(48,.26),(56,.49),(67,.36),(83,.31)],
    (494,1):[(1,.87),(11,.69),(20,.43),(30,.79),(42,1.35),(52,1.21),
             (65,.91),(77,.36)],
    (494,-1):[(1,.41),(7,1.03),(14,.36),(20,.08),(24,.16),(33,1.29),
              (39,1.54),(50,.91),(59,.69),(74,.87),(82,.42)]
}


def _articulate(p,v,w,axis,j,s):
    """Make room for the thumb on impact. Keep relaxed wrist gestures
    off the cap, the supporting palm and the hand against the bodice."""
    f=p.f
    k=p.k
    if k==491 and s<0:
        return
    gain=p.gain
    if k in (486,489,493) and s<0:
        gain=gain*{486:.43,489:.27,493:.27}[k]
    if k==487 and s>0:
        gain=gain*(1.-arc(f,6.,12.,29.,37.))
    if k==489 and s>0:
        gain=gain*(arc(f,19.,27.,37.,44.)+ramp(f,80.,85.))
    if k==491 and s>0:
        gain=gain*ramp(f,57.,64.)
    if k==492 and s<0:
        gain=gain*(1.-arc(f,45.,52.,76.,83.))
    amount=path(f,GESTURE[k,s])[0]
    weights=(gain,gain*np.clip(amount,0.,1.),gain*np.clip(amount-1.,0.,1.))
    for (name,d),u in zip(D._hand_detail(p,v,w,axis,j,s),weights):
        if np.any(u):
            yield name,d,u
    if k==488:
        scale=p.lengths[j]/.103
        t,r,h=((v-p.sk[j,0])@axis/scale).T
        thumb=ramp(w,.67,.98)*ramp(t,.037,.106)*ramp(r*s,.041,.072)
        d=(thumb*scale)[:,None]*(axis@np.array([.004,s*.004,-.028]))
        yield 'Opposition'+(' L' if s>0 else ' R'),d,arc(f,34.,44.,78.,84.)
        # Compress the soft heel of each hand at contact.
        load=ramp(w,.09,.47)*ramp(t,-.019,.011)*ramp(t,.062,.032)*ramp(h,.001,.012)
        pad=(-.0028*scale*load)[:,None]*axis[:,2]
        yield 'Palm heel'+(' L' if s>0 else ' R'),pad,p.press
    else:
        yield 'Original'+(' L' if s>0 else ' R'),None,gain


def _grip(p,v,w,axis,j,s):
    # The heel of the hand is fixed to the top of the tube by the IK
    # solve. Fold the distal joints round the front as the weight settles.
    f=p.f
    if p.k==489:
        gate=arc(f,43.,50.,74.,81.)*(.82+.18*pulse(f,53,6.))
    elif s>0:
        gate=ramp(f,58.,51.)*(.68-.53*pulse(f,19.,4.)+.32*pulse(f,38.,9.))
    else:
        gate=path(f,[(1,.62),(13,.68),(21,.96),(33,.79),(50,1.),(68,.71),
                     (80,.54)])[0]
    t,r,_=((v-p.sk[j,0])@axis/(p.lengths[j]/.103)).T
    load=ramp(w,.67,.98)*ramp(t,.108,.180)*ramp(s*r,.057,.036)
    i=np.searchsorted(f,55. if p.k==489 else 37.)
    # Rotate the displacement from the rail back into bind space.
    trans=p.root[i]@np.diag(p.scale[i])@p.oldr[i,j]
    direction=np.linalg.solve(trans,np.array([0.,.022,-.006]))
    return 'Crook'+(' L' if s>0 else ' R'),load[:,None]*direction,p.gain*gate


def _index_tip(p,v,w,s,j,delta):
    """Separate the forefinger from the thumb mask on the existing grip.
    Sample the neighbouring knuckle at the same depth, retaining the
    breadth change along the portion of the index that curls past it."""
    import firstranks as F
    if s not in p.fold:
        p.fold[s]=F.palm_axes(p.sk,v,w,s)
    axis=p.fold[s]
    scale=p.lengths[j]/.094
    t,r,_=((v-p.sk[j,0])@axis/scale).T
    across=s*r
    travel=np.maximum(across-.0328,0.)*scale
    lateral=(travel*s)[:,None]*axis[:,1]
    change=F.finger_shape(p.sk,v-lateral,w,s,axis)
    change-=lateral*(.14*ramp(t,.082,.158))[:,None]
    mask=ramp(t,.103,.127)*ramp(across,.056,.044)*ramp(w[:,j],.67,.98)
    return (change-delta)*mask[:,None]


def _hem(p,v):
    """Independent damped swing from pelvis motion. Bunch the front
    over the working knee. The woven welt follows the same displacement."""
    start,stop=SKIRTS[p.k]
    assert stop<=len(v)
    x,y,z=v.T
    mask=np.zeros(len(v))
    mask[start:stop]=1.
    w=mask*ramp(z,.019,-.314)
    empty=np.zeros_like(w)
    # Integrate the free hem as a short damped pendulum.
    q,r=p.pose()
    yaw=np.arctan2(r[:,0,1,0],r[:,0,0,0])
    hips=move(T(p.root),p.loc-p.loc[0])/p.scale
    drive=xyz(hips[:,0],hips[:,1],yaw)
    motion=np.zeros_like(drive)
    omega=np.array([9.7,9.2,11.6])
    damping=np.array([.61,.57,.68])
    speed=np.zeros(3)
    state=drive[0].copy()
    for i,dt in enumerate(np.diff(p.f)/24.,1):
        speed+=dt*(omega**2*(drive[i]-state)-2.*omega*damping*speed)
        state+=dt*speed
        motion[i]=state-drive[i]
    a,b,c=motion.T
    sway=.018*np.tanh(a*32.)*p.gain
    swing=.012*np.tanh(b*38.)*p.gain
    twist=.078*np.tanh(c*12.)*p.gain
    yield 'Hem shift',xyz(w,empty,empty),sway
    yield 'Hem swing',xyz(empty,w,empty),swing
    yield 'Hem twist',xyz(-w*(y+.024),w*x,empty),twist
    phase=np.arctan2(x,-y-.024)
    flute=np.sin(7.*phase+.63)+.62*np.sin(11.*phase-1.25)
    relief=.004*((sway/.018)**2+.74*(twist/.078)**2)
    yield 'Hem folds',xyz(x*w*flute,y*w*flute,w*(1.+.57*flute)),relief
    for s,j in ((1,11),(-1,18)):
        advance=p.oldp[:,j,1]-q[:,j,1]
        relief=p.gain*np.clip(advance*9.,0.,1.)
        lobe=ramp(x*s,-.07,.142)*ramp(y,.04,-.142)*w
        if np.any(relief):
            yield ('Knee L' if s>0 else 'Knee R'),xyz(s*.003*lobe,-.014*lobe,.012*lobe),relief


def _detail(p,v,w,axes,curl,values,body):
    if body:
        p.fold={}
    for s,j in ((1,9),(-1,16)):
        original=p.gain
        for name,d,u in _articulate(p,v,w[:,j],axes[s],j,s):
            if d is None:
                # Replace the earlier single curl rather than stacking two.
                if curl[s] is None:continue
                original=p.gain-u
                d=-curl[s]
                u=u*values[s]
            yield name,d,u
        if p.k==491 or (p.k==489 and s>0):
            yield _grip(p,v,w[:,j],axes[s],j,s)
            if curl[s] is not None:
                tip=_index_tip(p,v,w,s,j,curl[s])
                yield 'Forefinger'+(' L' if s>0 else ' R'),tip,original*values[s]
    if body and p.k in SKIRTS:
        yield from _hem(p,v)


# Keep the original control before the shot, start the new performance
# half a frame before the first image and leave the final shutter clear.
OPEN=.5
END=92.
TEST_FRAMES=(-1.,0.,95.5,95.77,96.,96.25,100.,201.75,517.,1081.,1441.)


def _objects(sc,k):
    body=sc.objects[NAMES[k]]
    trim=sc.objects.get('Sea bathing • '+str(k))
    if trim is None:
        return (body,)
    assert trim.parent==body.parent
    return body,trim


def _name(k):
    return LABEL+' • '+str(k)


def _curves(p):
    """Write quarter frames on the private action. Preserve every later
    key, including subframe knots on the original blink curves."""
    action=p.rig.animation_data.action
    assert action.users==1 and LABEL not in action

    def splice(key,before,after,stop=END):
        delta=np.abs(after-before)
        axes=np.flatnonzero(np.max(delta,axis=0)>1.e-7)
        if not len(axes):
            return 0
        assert np.max(delta[p.f>=stop])<1.e-8,(p.k,key)
        if after.shape[1]==4:
            assert np.min(dot(after[1:],after[:-1]))>.97,(p.k,key)
        if key not in p.channels:
            axes=np.arange(after.shape[1])
            p.channels[key]={i:action.fcurves.new(key,index=int(i)) for i in axes}
        for i in axes:
            curve=p.channels[key][i]
            later=np.empty((0,2))
            first=before[0,i]
            if curve.keyframe_points:
                assert all(pt.interpolation=='LINEAR' for pt in curve.keyframe_points)
                source=P._keys(curve)
                assert source[0,0]>=1.-.01
                later=source[source[:,0]>=stop-.01]
                witness=[curve.evaluate(f) for f in TEST_FRAMES]
                first=witness[1]
            else:
                assert np.ptp(before[:,i])<1.e-8
                witness=[np.float32(first)]*len(TEST_FRAMES)
            use=p.f<stop
            cut=() if len(later) and abs(later[0,0]-stop)<.01 else (
                (stop,before[np.searchsorted(p.f,stop),i]),)
            rows=np.vstack(([(0.,first),(OPEN,after[0,i])],
                            np.column_stack((p.f[use],after[use,i])),
                            np.asarray(cut).reshape(-1,2),later))
            D._keys(curve,rows)
            assert np.array_equal(witness,[curve.evaluate(f) for f in TEST_FRAMES]),(
                p.k,key,i,witness,[curve.evaluate(f) for f in TEST_FRAMES])
            if len(later):
                assert np.array_equal(P._keys(curve)[-len(later):],later)
        return len(axes)

    written=splice('location',p._loc,p.loc)
    # Convert the difference to bone space. This avoids a round trip
    # through the fitted rest basis for every preserved quaternion.
    delta=p.q-p.orig
    delta[:,:,1:]=np.einsum('bji,tbj->tbi',p.rest,delta[:,:,1:])
    for j,key in enumerate(p.paths):
        written+=splice(key,p.raw[:,j],p.raw[:,j]+delta[:,j],
                        84. if j in (21,22) else END)
    for j,offset in p.socket.items():
        eye=p.rig.pose.bones[P.BONES[j]]
        key=eye.path_from_id('location')
        assert key not in p.channels and max(abs(x) for x in eye.location)<1.e-7
        written+=splice(key,np.zeros_like(offset),offset@p.rest[j])
    action[LABEL]=written
    action.update_tag()
    p.rig.update_tag()


def _control_tree(p,controls):
    """One set of controls drives the skin and the fine costume details.
    Stop evaluating the displacement fields when this shot is over."""
    tree=P._geo(_name(p.k))
    use=p.f<=END
    frames=np.r_[0.,OPEN,p.f[use]]
    offsets=[]
    for i,(label,u) in enumerate(controls.items()):
        assert np.max(abs(u[p.f>=END]))<1.e-9
        y=210-366*i
        source=P._named(tree,(-820,y),label)
        strength=D._track(tree,label,(-820,y-202),frames,np.r_[0.,u[0],u[use]])
        offsets.append(P._vec(tree,(-541,y),'SCALE',source,strength))
    x=-303
    while len(offsets)>1:
        offsets=[(P._vec(tree,(x,210-i*359),'ADD',a,offsets[i+1])
                  if i+1<len(offsets) else a) for i,a in enumerate(offsets) if i%2==0]
        x+=218
    feed=P._node(tree,'NodeGroupInput',(x-208,491)).outputs[0]
    frame=P._node(tree,'GeometryNodeInputSceneTime',(x-205,805)).outputs['Frame']
    active=P._math(tree,(x+20,802),'LESS_THAN',frame,END)
    place=P._node(tree,'GeometryNodeSetPosition',(x+35,252))
    P._wire(tree,place,'Geometry',feed)
    P._wire(tree,place,'Offset',offsets[0])
    switch=P._node(tree,'GeometryNodeSwitch',(x+323,565))
    switch.input_type='GEOMETRY'
    P._wire(tree,switch,'Switch',active)
    P._wire(tree,switch,'False',feed)
    P._wire(tree,switch,'True',place.outputs[0])
    out=P._node(tree,'NodeGroupOutput',(x+603,562))
    P._wire(tree,out,0,switch.outputs[0])
    tree.animation_data.action.name=tree.name
    assert all(link.is_valid for link in tree.links)
    return tree


def _prior(obj,v,f):
    """Read the coarse alternating curls on the original mesh."""
    shape=obj.data.shape_keys
    delta={1:None,-1:None}
    values={}
    if shape is not None:
        for s,side in ((1,'left'),(-1,'right')):
            block=shape.key_blocks.get('Curl • '+side)
            if block is None:
                continue
            co=np.empty(v.shape,'f')
            block.data.foreach_get('co',co.ravel())
            delta[s]=co-v
            curve=shape.animation_data.action.fcurves.find(block.path_from_id('value'))
            values[s]=np.interp(f,*P._keys(curve).T)
    return delta,values


def _install(p,objects):
    from firstranks import _hand_data
    controls={}
    for index,obj in enumerate(objects):
        if obj.data.users>1:
            obj.data=obj.data.copy()
        v,w=_hand_data(obj)
        delta,values=_prior(obj,v,p.f)
        for name,d,u in _detail(p,v,w,p.palms,delta,values,index==0):
            assert np.isfinite(d).all()
            if index==0:
                controls[name]=u
            else:
                assert np.allclose(controls[name],u,atol=1.e-6),(p.k,name)
            P._attr(obj,name,d)
        obj.data.update()
    tree=_control_tree(p,controls)
    for obj in objects:
        P._before_rig(obj,tree)


def verify(sc):
    """Validate the packed controls and the skinning order after reopening."""
    result={}
    for k in NAMES:
        objects=_objects(sc,k)
        action=objects[0].parent.animation_data.action
        assert action.users==1 and action[LABEL]>65
        name=_name(k)
        tree=objects[0].modifiers[name].node_group
        assert all(link.is_valid for link in tree.links)
        fields=[n.label for n in tree.nodes if n.type=='VALUE']
        curves=tree.animation_data.action.fcurves
        assert len(curves)==len(fields)>=5
        for curve in curves:
            keys=curve.keyframe_points
            assert len(keys)==int((END-1.)*4)+3
            assert keys[0].co[0]==0. and keys[-1].co[0]==END
            assert keys[0].co[1]==keys[-1].co[1]==0.
            assert all(curve.evaluate(f)==0. for f in TEST_FRAMES)
        for index,obj in enumerate(objects):
            assert obj.modifiers[name].node_group==tree
            stack=list(obj.modifiers)
            arm=next(i for i,m in enumerate(stack) if m.type=='ARMATURE')
            assert stack.index(obj.modifiers[name])<arm
            for field in fields:
                if index and field.startswith(('Hem ','Knee ')):
                    continue
                attr=obj.data.attributes.get(field)
                if index and attr is None and field.startswith('Original'):
                    continue
                assert attr is not None and attr.domain=='POINT' and attr.data_type=='FLOAT_VECTOR'
                assert len(attr.data)==len(obj.data.vertices)
        result[k]=dict(channels=int(action[LABEL]),controls=len(fields),
                       start=OPEN,end=int(END))
    return result


def apply(sc):
    """Stage the nine watchers on the existing landing and rail rigs."""
    from firstranks import _hand_data
    people={k:_objects(sc,k) for k in NAMES}
    if any(items[0].parent.animation_data.action.get(LABEL) for items in people.values()):
        return verify(sc)
    cast={}
    for k,objects in people.items():
        body=objects[0]
        p=B._sample(body,k,np.arange(1.,96.001,.25))
        p._loc=p.loc.copy()
        v,w=_hand_data(body,True)
        p.soles={j:v[w[:,j]>.6] for j in (12,19)}
        p.palms=_axes(p,v,w)
        cast[k]=p
    _direct(cast)
    for k,p in cast.items():
        _install(p,people[k])
        _curves(p)
    return verify(sc)
