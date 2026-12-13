"""Board eight, from the guard's invitation through the first footfall.

All changes are relative to the fitted figures from footboard.py.
Limb positions use metres. The control marks for the hand and foot
use millimetres in their own anatomical frames and angles in degrees.
"""
import numpy as np
import perch as P
import footboard as B
from perch import (_path as path, _ramp as ramp, _norm as length,
                   _unit as unit, _basis as basis, _xyz as xyz, _mv as move,
                   _rotation as matrix, _transpose as T, _dot as dot,
                   _x as X, _y as Y, _z as Z)


def _ease(x,lo,hi):
    u=np.clip((x-lo)/(hi-lo),0.,1.)
    return u**3*(10.+u*(-15.+6.*u))


def _arc(t,a,b,c,d):
    return _ease(t,a,b)*_ease(t,d,c)


def _rotate(local,pivot,turn,weight):
    """Blend rigid rotations into the skin around a knuckle."""
    q=P._q(turn)
    q*=np.where(q[:,:1]<0.,-1.,1.)
    a=1.+(q[:,0:1]-1.)*weight
    b=q[:,None,1:]*weight[None,:,None]
    x=local-pivot
    v=np.cross(b,x)
    return local+(2./(a*a+dot(b,b)))[:,:,None]*(a[:,:,None]*v+np.cross(b,v))


# The free right palm opens as the bather shifts onto the rear leg.
# Wrist travel, forearm pronation, palm slope, deviation and elbow lead.
_CUE=[
    (1020,0.,0.,0.,0.,0.,0.,0.),
    (1024,5.,3.,-4.,-5.,1.,-1.,-1.),
    (1028,-12.,14.,20.,-24.,5.,5.,2.),
    (1031,-27.,17.,17.,-40.,6.,11.,3.),
    (1034,-37.,7.,-12.,-36.,-5.,14.,4.),
    (1037,-26.,-6.,-36.,-26.,-11.,10.,1.),
    (1039,-14.,-4.,-34.,-22.,-10.,6.,-1.),
    (1042,4.,6.,-2.,-15.,-3.,1.,-3.),
    (1044,11.,8.,9.,-10.,3.,-4.,-2.),
    (1047,8.,1.,4.,-5.,3.,-4.,-1.),
    (1050,0.,0.,0.,0.,0.,0.,0.)]


def _guard(p):
    s=-1
    axes=B._palm_axes(p.k,s)
    f=p.f
    x,y,z,roll,tilt,sweep,lead=path(f,_CUE)
    dx=move(T(p.root),xyz(x,y,z)*.001)/p.scale
    # Solve about the old elbow plane. Carry part of the rotation back
    # through the forearm so the wrist can stay supple throughout the cue.
    a=p.oldp[:,15]-p.oldp[:,14]
    b=p.oldp[:,16]-p.oldp[:,15]
    ray=a+b+dx
    direction=unit(ray)
    old=unit(a+b)
    pole=unit(a-old*dot(old,a)[:,None])
    phi=np.deg2rad(lead)[:,None]
    pole=pole*np.cos(phi)+np.cross(direction,pole)*np.sin(phi)
    u,v=P._hinge(*p.lengths[14:16],ray,pole)
    upper=basis(u,v)@T(basis(a,b))@p.oldr[:,14]
    lower=basis(v,-u)@Z(-.54*roll)@T(basis(b,-a))@p.oldr[:,15]
    palm=p.oldr[:,16]@axes@Z(sweep)@Y(tilt)@X(roll)@axes.T
    p.set(14,T(p.oldr[:,13])@upper)
    p.set(15,T(upper)@lower)
    p.set(16,T(lower)@palm)
    steady=(p.f<=1020.)|(p.f>=1050.)
    p.q[steady]=p.orig[steady]
    p.audit['elbow']=np.rad2deg(np.arccos(np.clip(dot(unit(u),unit(v)),-1.,1.)))
    p.audit['reach']=length(ray)-p.lengths[14:16].sum()


# Independent flexion of index through little finger, fan, thumb
# opposition and flexion at the thumb's two outer joints.
_DIGITS=[
    (1020,.0,.0,.0,.0,.0,12.,4.,3.),
    (1024,.23,.32,.42,.46,.04,16.,11.,7.),
    (1027,-.56,-.29,.00,.19,.44,11.,4.,2.),
    (1030,-.72,-.63,-.52,-.34,.79,5.,-7.,1.),
    (1033,-.57,-.51,-.36,-.04,.69,9.,-3.,4.),
    (1036,-.29,-.14,.06,.25,.4,13.,6.,5.),
    (1039,-.58,-.23,.06,.23,.53,10.,4.,8.),
    (1042,-.41,.10,.3,.42,.32,16.,14.,13.),
    (1045,-.11,.19,.29,.31,.13,15.,11.,8.),
    (1048,-.16,-.07,.08,.19,.10,12.,4.,4.),
    (1050,.0,.0,.0,.0,.0,12.,4.,3.)]

# Metacarpophalangeal and interphalangeal joint centres, ordered
# from the index finger to the little finger.
_KNUCKLES=np.array([
    [[96.,-29.,-17.5],[133.,-33.,-16.],[157.,-35.,-9.]],
    [[96.,-4.,-12.],[138.,-5.,-11.],[165.,-5.,-4.]],
    [[93.,16.,-7.],[132.,18.,-7.],[155.,19.,1.]],
    [[84.,32.,1.],[112.,35.,5.],[132.,37.,11.]]
])


def _invite(f,q):
    """Relative to the existing released hand, which is steady here."""
    t,y,z=q.T
    control=path(f,_DIGITS)
    fan,swing,lift,thumb=control[4:]
    baseline=B._free_points(.001*q,-1,B.GUARD,.18)*1000.
    web=ramp(-y+.26*z-.12*(t-53.),28.,63.)*ramp(t,16.,45.)*ramp(t,114.,92.)
    target=np.zeros((len(f),len(t),3))
    sel=web>0.
    p=q[sel]
    u=web[sel]
    ip=u*ramp(-y[sel],69.,86.)
    mcp=u*ramp(-y[sel],44.,72.)
    p=_rotate(p,(75.,-79.,11.),X(-thumb),ip)
    p=_rotate(p,(58.,-59.,4.),X(-.52*lift)@Z(.32*swing),mcp)
    p=_rotate(p,(24.,-31.,2.),Z(swing)@X(-.77*lift),u)
    target[:,sel]=p-q[sel]

    width=6.6-4.4*ramp(t,94.,114.)
    middle=ramp(y+.17*z+22.,-width,width)
    width=5.5-4.6*ramp(t,97.,113.)
    line=3.65+1.9*ramp(t,113.,130.)+1.5*ramp(t,131.,168.)
    ring=ramp(y+.14*z-line,-width,width)
    width=7.-5.2*ramp(t,94.,111.)
    line=25.4+4.4*ramp(t,112.,132.)+6.*ramp(t,132.,149.)
    little=ramp(y+.52*z-line,-width,width)*ramp(t,154.,145.)
    groups=(1.-middle,middle-ring,ring-little,little)
    for k,boundary in enumerate(groups):
        a,b,c=_KNUCKLES[k]
        use=(t>a[0]-16.)&(boundary>0.)&(web<1.)
        x=t[use]
        near=(3.,7.5,8.2,10.)[k]+(9.,12.5,14.,15.)[k]*control[k]
        mid=(6.,10.,10.4,11.)[k]+(17.,20.,22.,25.)[k]*path(f-.37,_DIGITS)[k]
        end=(3.,5.5,6.,6.)[k]+(8.,10.5,12.,14.)[k]*path(f-.81,_DIGITS)[k]
        deviation=(-6.,-1.,2.6,8.)[k]*fan
        p=_rotate(q[use],c,Y(-end),ramp(x,c[0]-6.,c[0]+7.))
        p=_rotate(p,b,Y(-mid),ramp(x,b[0]-9.,b[0]+8.))
        p=_rotate(p,a,Z(deviation)@Y(-near),ramp(x,a[0]-14.,a[0]+15.))
        target[:,use]+=(p-q[use])*(boundary[use]*(1.-web[use]))[None,:,None]
    return (target+q-baseline)*ramp(t,21.,54.)[None,:,None]*_arc(f,1020.,1024.,1046.,1050.)[:,None,None]


# First step onto the canvas. Vertical load, independent toe motion
# and the slight increase in width of the weight-bearing forefoot.
_STEP={
    12:[ # time, spread, extension, toe grip, compression, roll, yaw
        (1020.,0.,0.,0.,0.,0.,0.),
        (1025.,.24,.0,.43,2.7,.0,.0),
        (1028.,.34,.0,.6,3.3,.0,.0),
        (1030.,.40,.0,.67,2.7,-.43,.0),
        (1031.5,.29,.0,.46,.0,-.73,.0),
        (1034.5,.08,-3.7,.67,.0,3.4,-2.3),
        (1037.5,.33,3.1,.25,.0,3.5,-2.6),
        (1040.5,.73,11.8,.07,.0,1.4,-1.2),
        (1042.5,.88,14.9,.0,.0,3.18,-.4),
        (1044.,.75,10.8,.03,.0,2.68,.0),
        (1044.8,.67,6.5,.12,2.5,1.52,.0),
        (1045.6,.72,1.2,.39,3.75,.36,.0),
        (1046.45,.91,.0,.93,4.35,.0,.0),
        (1047.35,.86,.0,.96,3.95,.0,.0),
        (1049.,.69,.0,.76,3.45,.0,.0),
        (1053.,.62,.0,.69,4.1,.0,.0),
        (1058.,.58,.0,.73,3.4,.0,.0)],
    19:[
        (1020.,.0,.0,.0,.0,.0,.0),
        (1026.,.28,.0,.31,2.4,.0,.0),
        (1031.,.45,.0,.63,3.4,.0,.0),
        (1036.,.63,.0,.77,4.1,.0,.0),
        (1040.,.54,.0,.68,3.45,.0,.0),
        (1042.,.65,.0,.9,4.0,.0,.0),
        (1043.8,.79,.0,1.,4.2,-.37,.0),
        (1045.,.59,.0,.83,3.35,-.74,.0),
        (1046.2,.41,.0,.45,.0,-1.1,.0),
        (1049.7,.32,-3.8,.46,.0,1.5,1.5),
        (1052.8,.53,4.6,.24,.0,2.5,2.3),
        (1056.8,.85,12.7,.08,.0,2.,1.),
        (1059.4,.69,9.1,.09,.0,1.34,.0),
        (1060.1,.62,5.2,.29,2.5,.81,.0),
        (1061.1,.78,1.2,.56,3.7,.15,.0),
        (1061.95,.85,.0,.89,4.22,.0,.0),
        (1065.8,.7,.0,.69,3.75,.0,.0),
        (1070.2,.59,.0,.65,3.52,.0,.0)]}


def _stride(j):
    """Resting pressure between the later strides along the board."""
    rows=_STEP[j].copy()
    s=1 if j==12 else -1
    for k,(a,b,c,d,*_) in enumerate(B._STEPS[j][1:]):
        reach=b-a
        duration=c-b
        stride=(1.,.89,.68)[k]*(1. if s>0 else .92)
        peak=10.1*stride
        rows.extend([
            (a,.65,.0,.79,3.95,.0,.0),
            (a+.33*reach,.72,.0,.91,4.14,-.41,.0),
            (b-.22*reach,.54,.0,.76,2.9,-.77,.0),
            (b+.05,.48,.0,.58,.0,-1.08,.0),
            (b+.32*duration,.21,-3.2*stride,.46,.0,2.3*stride,-s*2.1*stride),
            (b+.57*duration,.45,3.41*stride,.32,.0,3.25*stride,-s*1.5*stride),
            (b+.83*duration,.79,peak,.08,.0,2.*stride,-s*.43*stride),
            (c,.73,.77*peak,.09,.0,1.5*stride,.0),
            (c+.4*(d-c),.66,.36*peak,.18,2.87,.9*stride,.0),
            (d,.78,.05*peak,.63,3.8,.11,.0),
            (d+.84,.81,.0,.84,4.08,.0,.0)])
        if k+2<len(B._STEPS[j]):
            next_a=B._STEPS[j][k+2][0]
            rows.append(((d+next_a)*.5,.58,.0,.68,3.5,.0,.0))
    if j==19:rows.extend([(1127.,.68,.0,.76,3.6,.0,.0),(1135.,.47,.0,.58,2.82,.0,.0)])
    rows.extend([(1140.,.42,.0,.5,2.7,.0,.0),(1148.,.0,.0,.0,.0,.0,.0)])
    return rows


# Hinge centres under the five metatarsal heads and at the principal
# interphalangeal crease. The big toe acts as the last point of release.
_TOES=np.array([
    [[130.,-25.,-49.],[164.,-24.,-54.]],
    [[136., -4.,-49.],[169., -3.,-53.]],
    [[132., 13.,-51.],[163., 14.,-54.]],
    [[124., 29.,-51.],[151., 28.,-55.]],
    [[115., 42.,-52.],[143., 42.,-55.]]])


def _toe_masks(q):
    t,y,z=q.T
    masks=[]
    previous=np.ones(len(t))
    for line,tx,tz,neck in [(-12.15,.04,-.045,153.),(5.68,.015,.04,152.),
                            (21.02,.015,.025,143.),(35.30,-.02,-.01,137.)]:
        mid=line+tx*(t-160.)+tz*(z+55.)
        width=8.5-7.9*ramp(t,neck-10.,neck+8.)
        next_toe=ramp(y-mid,-width,width)
        masks.append(previous-next_toe)
        previous=next_toe
    masks.append(previous)
    return masks


def _flex(f,j,q,pitch):
    """Rotate each toe at its base, then trail its tip as the heel lifts."""
    t,y,z=q.T
    steps=_stride(j)
    gap,_,_,load,roll,yaw=path(f,steps)
    if j==12:
        yaw+=13.7*_arc(f,1036.,1043.4,1063.5,1070.)
        yaw+=3.1*_arc(f,1070.,1074.,1092.7,1098.5)
    else:
        yaw-=5.4*_arc(f,1050.,1058.4,1077.5,1083.9)
    rock=sum(_arc(f,a-2.,a,b,b+.39*(c-b)) for a,b,c,*_ in B._STEPS[j])
    lift=rock*np.maximum(pitch,0.)
    shift=np.zeros((len(f),len(q),3))
    for k,mask in enumerate(_toe_masks(q)):
        a,b=_TOES[k]
        use=(mask>0.)&(t>a[0]-16.)
        x=t[use]
        stagger=(.0,.09,.18,.26,.34)[k] if j==12 else .055*k
        toe=path(f-stagger,steps)
        bow=path(f-stagger-.18,steps)
        fan=(-6.8,-1.,1.25,4.,7.15)[k]*gap
        turn=(.94,.96,.91,.86,.8)[k]*lift
        turn+=(1.,.69,.49,.37,.23)[k]*toe[1]
        turn-=(.4,2.6,3.35,3.9,4.7)[k]*toe[2]
        if j==12:
            turn+=(8.25,4.6,2.3,.8,.24)[k]*_arc(f,1040.,1043.6,1045.,1046.84)
        curl=(1.2,4.8,6.,7.,7.9)[k]*bow[2]+(.09,.20,.24,.29,.4)[k]*bow[1]
        p=_rotate(q[use],b,Y(curl),ramp(x,b[0]-6.,b[0]+7.))
        p=_rotate(p,a,Z(fan)@Y(-turn),ramp(x,a[0]-16.,a[0]+20.))
        shift[:,use]+=(p-q[use])*mask[use][None,:,None]

    # The soft tissues give laterally at the heel and ball of the foot,
    # and the inside of the arch settles a little under the load.
    crush=load[:,None]*ramp(-z,23.,56.)
    heel=ramp(t,25.,-16.)
    fore=ramp(t,38.,108.)*ramp(t,156.,131.)
    side=(.43*heel*np.tanh(y/23.)+.34*fore*np.tanh((y-5.)/34.))
    shift[:,:,1]+=crush*side
    shift[:,:,2]-=crush*.48*ramp(y,27.,-20.)*ramp(t,-8.,45.)*ramp(t,115.,70.)
    shift*=_arc(f,1020.,1025.,1141.,1148.)[:,None,None]
    return shift,load,roll,yaw


def _sole_positions(p,foot,shin,local,w):
    """Skin the pad vertices about their shared ankle pivot."""
    v=np.empty_like(local)
    inverse=np.empty_like(local)
    W=p.root*p.scale[:,None,:]
    up=move(T(p.root),np.array((0.,0.,1.)))/p.scale
    for weight in np.unique(w):
        mask=w==weight
        blend=matrix(P._mix(P._q(shin),foot,weight))
        v[:,mask]=local[:,mask]@T(W@blend)
        inverse[:,mask]=move(T(blend),up)[:,None,:]
    return v,inverse


def _ankle(p,j):
    s=1 if j==12 else -1
    f=p.f
    axis=np.array(((0.,s,0.),(-1.,0.,0.),(0.,0.,1.)))
    ids=np.flatnonzero(p.weights[:,j]>.82)
    w=p.weights[ids,j]
    q=(p.points[ids]-p.sk[j,0])@axis*1000.
    use=(q[:,2]<-12.)|(q[:,0]>80.)
    ids,w,q=ids[use],w[use],q[use]
    oldfoot=p.oldr[:,j]
    R=p.root@oldfoot
    pitch=np.rad2deg(np.arctan2(R[:,2,1],R[:,2,2]))
    change,load,roll,yaw=_flex(f,j,q,pitch)
    local=(q+change)@axis.T
    old=np.broadcast_to(q@axis.T,local.shape)
    foot=T(p.root)@Z(yaw)@R@Y(s*roll)
    base=B._world(p,p.oldp[:,j])
    # The foot begins to travel as the last toe loses the canvas.
    # Remove the slight delay in the start of each level stride.
    steps=B._STEPS[j]
    for previous,step in zip(steps,steps[1:]):
        _,b,c=step[:3]
        shift=.53*ramp(f,b,c)+.47*_ease(f,b,c)-ramp(f,b+.048*(c-b),c-.048*(c-b))
        base[:,:2]+=shift[:,None]*(np.array(step[4:6])-previous[4:6])
    sole=q[:,2]<-35.
    oldrel,_=_sole_positions(p,oldfoot,p.oldr[:,j-1],old[:,sole],w[sole])
    first_crossing=1038. if j==12 else 1052.
    tier=np.where(f<first_crossing,B.DECK[p.k][int(j==19)],B.BOARD)
    press=_arc(f,1020.,1024.,1142.,1148.)
    # Let the toes clear the lip of the step before settling over the
    # canvas. Preserve the ankle's clearance on the following strides.
    airborne=sum(_arc(f,b+.12*(c-b),b+.37*(c-b),c-3.8,c-1.05)
                 for a,b,c,*_ in B._STEPS[j])
    support=press*(1.-airborne)
    # Preserve the resting world position of the pads through each
    # roll. The heel is the pivot on arrival and the big toe on departure.
    tip=(q[sole,0]>163.)&(q[sole,1]<-14.)&(q[sole,2]<-65.)
    heel=(q[sole,0]<-8.)&(q[sole,2]<-65.)
    def contact(shin):
        rel,inverse=_sole_positions(p,foot,shin,local[:,sole],w[sole])
        front=(rel[:,tip,:2]-oldrel[:,tip,:2]).mean(1)
        back=(rel[:,heel,:2]-oldrel[:,heel,:2]).mean(1)
        ankle=base.copy()
        for a,b,c,d,*_ in steps:
            out=_arc(f,a-.68,a+.45,b,b+.39*(c-b))
            arrival=_arc(f,c-3.7,c-.08,d,d+.5)
            for sample,at,weight in [(front,a,out),(back,d+.68,arrival)]:
                pin=np.array([np.interp(at,f,x) for x in sample.T])
                ankle[:,:2]-=(sample-pin)*(.001*weight)[:,None]
        dz=oldrel[:,:,2].min(1)-rel[:,:,2].min(1)
        ankle[:,2]+=(support*dz-load)*.001
        return ankle,rel,inverse
    def pressure(ankle,rel,inverse):
        gap=(ankle[:,2]-tier)[:,None]*1.e3+rel[:,:,2]
        x=ankle[:,0,None]+rel[:,:,0]*.001
        # A few lateral pads overhang the narrow seam between planks.
        edge,rise=((35.771004,.702) if j==12 else (35.463379,.563))
        gap-=rise*ramp(x,edge-.010,edge-.003)*(f<first_crossing)[:,None]
        minimum=.035*_arc(f,1020.,1020.3,1147.7,1148.)+.055*press
        height=minimum[:,None]-gap
        width=((.26+.94*ramp(load,.0,3.2))*press)[:,None]+1.e-10
        lift=np.maximum(height,0.)+np.maximum(width-np.abs(height),0.)**2/(4.*width)
        lift*=(press>0.)[:,None]
        displacement=change@axis.T
        displacement[:,sole]+=lift[:,:,None]*inverse
        return ids,displacement*.001
    return foot,contact,pressure


# Preparation over the rear forefoot, then an early bend of the lead
# knee and a short compression as weight travels onto the board.
_BALANCE=[
    # time, pelvis translation, yaw, roll, fold, left and right knee lead
    (1020.,0.,0.,0.,0.,0.,0.,0.,0.),
    (1026.,-3.,2.,-3.,.2,-.23,.21,.3,.2),
    (1031.,-10.,6.,-4.,.8,-.66,.43,1.2,-.38),
    (1036.,-15.,9.,-3.5,1.1,-.94,.3,1.7,-1.1),
    (1040.,-8.,5.,-2.,.5,-.5,.05,.9,-.8),
    (1043.,5.,-7.,-4.,-.33,.4,.33,-.42,-.1),
    (1045.,11.,-14.,-11.,-.78,1.,.88,-1.6,.8),
    (1046.,12.,-14.,-12.,-.84,1.12,1.05,-1.87,.92),
    (1048.,9.,-10.,-8.8,-.62,.89,.84,-1.35,.86),
    (1052.,8.,-3.,-4.,-.3,.46,.22,-.81,.51),
    (1056.,4.,3.,-3.,.0,.33,-.13,-.35,.28),
    (1059.,-3.,-1.,-5.,.52,-.3,.25,.4,-.3),
    (1061.,-7.,-6.,-8.4,.74,-.77,.67,1.,-1.4),
    (1064.,-8.,-2.,-5.6,.27,-.67,.27,1.1,-.87),
    (1068.,-6.,2.,-3.6,-.19,-.43,-.25,.72,-.4),
    (1072.,-2.,1.,-3.2,-.32,-.2,-.12,.43,.2),
    (1076.,5.,-3.,-6.4,-.58,.66,.52,-1.1,.86),
    (1079.,7.,-1.,-5.,-.31,.58,.15,-.81,.94),
    (1083.,5.,2.,-3.,.05,.28,-.25,-.43,.74),
    (1087.,1.,1.,-3.,.23,.0,-.1,.04,.3),
    (1091.,-6.,-4.,-6.8,.5,-.59,.53,.94,-1.2),
    (1094.,-7.,-2.,-5.,.26,-.49,.14,.81,-1.),
    (1099.,-4.,1.,-3.,-.12,-.23,-.3,.49,-.41),
    (1103.,1.,.0,-3.4,-.25,.0,.0,.15,-.1),
    (1106.,6.,-3.,-6.,-.44,.4,.36,-.9,.75),
    (1111.,5.,1.,-3.7,-.14,.32,-.08,-.49,.61),
    (1116.,1.,1.,-3.,.09,.1,-.11,-.12,.25),
    (1121.,-4.,-3.,-5.7,.41,-.37,.26,.74,-.8),
    (1125.,-4.,1.,-3.6,.22,-.23,.05,.53,-.57),
    (1131.,-.5,.0,-2.9,-.1,.0,-.11,.08,-.3),
    (1137.,2.,-2.,-4.,-.3,.2,.16,-.6,.4),
    (1140.,1.,.0,-2.7,-.1,.12,.08,-.3,.2),
    (1148.,0.,0.,0.,0.,0.,0.,0.,0.)]


def _balance(p):
    f=p.f
    a,b,c,turn,bank,pitch,left,right=path(f,_BALANCE)
    stance={j:_ankle(p,j) for j in (12,19)}
    left+=3.4*_arc(f,1036.,1043.,1046.,1051.)+5.2*_arc(f,1056.,1061.,1064.,1069.)
    right-=1.9*_arc(f,1054.,1059.,1062.,1067.)+2.*_arc(f,1070.,1075.,1078.,1082.)
    p.loc+=xyz(a,b,c)*.001
    pelvis=Z(turn)@Y(bank)@X(pitch)@p.oldr[:,0]
    p.set(0,pelvis)
    for j,weight in ((1,.4),(2,.3),(3,.2)):
        counter=Z(-turn*weight)@Y(-bank*weight*.58)@X(-pitch*weight*.28)
        p.set(j,counter@matrix(p.orig[:,j]))
    offsets=[]
    for j,lead in [(10,left),(17,right)]:
        foot,contact,pressure=stance[j+2]
        hip=move(pelvis,p.sk[j,0])
        old=p.oldp[:,j+1]-p.oldp[:,j]
        low=p.oldp[:,j+2]-p.oldp[:,j+1]
        n=unit(old+low)
        pole=move(Z(lead),unit(old-n*dot(old,n)[:,None]))
        shin=p.oldr[:,j+1]
        for _ in range(3):
            ankle,rel,inverse=contact(shin)
            ray=B._local(p,ankle)-hip
            u,v=P._hinge(*p.lengths[j:j+2],ray,pole)
            shin=basis(v,u)@T(basis(low,old))@p.oldr[:,j+1]
        upper=basis(u,-v)@T(basis(old,-low))@p.oldr[:,j]
        p.set(j,T(pelvis)@upper)
        p.set(j+1,T(upper)@shin)
        p.set(j+2,T(shin)@foot)
        offsets.append(pressure(ankle,rel,inverse))
        p.audit['slack '+str(j)]=p.lengths[j:j+2].sum()-length(ray)
    ids,offset=zip(*offsets)
    return np.concatenate(ids),np.concatenate(offset,axis=1)


# A packed table of local offsets on each original mesh. The first point
# attribute gives a row number, with -1 for all untouched vertices.
# Each following page contains adjacent quarter frames, sharing the
# boundary sample so interpolation can stay in a single page.
MARK='Balancing on board eight'
_BEGIN=1020.
_END={B.GUARD:1050.,B.SWIMMER:1148.}
_SKIN={B.GUARD:(1013.,1060.),B.SWIMMER:(_BEGIN,1148.)}
_NAMES={(B.GUARD,0):'A quiet signal • the free hand',
        (B.GUARD,1):'A quiet signal • drops',
        (B.SWIMMER,0):'Testing the step • soles and toes'}
_ROW='Board eight • row'
_PAGE='Board eight • offsets '


def _elbow(p,obj,points):
    """Spread the elbow fold along the inner arm during pronation.

    The source forearm becomes rigid a centimetre beyond its pivot.
    At this bend the skin on the inside otherwise doubles back through
    itself. Both limb rotations share this pivot, so the new weighting
    can be expressed as a local displacement before skinning.
    """
    near=P._group(obj,P.BONES[14])
    far=P._group(obj,P.BONES[15])
    total=near+far
    local=points-p.sk[15,0]
    a,b=unit(p.links[14:16])
    along=(local@unit(a+b))*1000.
    front=(local@unit(b-a))*1000.
    blend=ramp(front,-44.,24.)*ramp(abs(along),135.,75.)*ramp(total,.975,.9999)
    ids=np.flatnonzero((blend>0.)&(length(local)<.195))
    old=far[ids]/total[ids]
    smooth=ramp(along[ids]+11.,-116.,116.)
    weight=_arc(p.f,1013.,1018.,1055.5,1060.)
    new=old+weight[:,None]*(smooth-old)*blend[ids]
    _,rot=p.pose()
    upper=P._q(rot[:,14,None])
    lower=rot[:,15,None]
    before=matrix(P._mix(upper,lower,old[None,:]))
    after=matrix(P._mix(upper,lower,new))
    return ids,move(T(before)@after,local[ids])-local[ids]


def _guard_skin(p,obj):
    points=P._coords(obj)
    axis=B._palm_axes(B.GUARD,-1)
    weights=P._group(obj,P.BONES[16])
    q=(points-p.sk[16,0])@axis*1000.
    ids=np.flatnonzero((weights>.82)&(q[:,0]>21.))
    fingers=(_invite(p.f,q[ids])@axis.T)*.001
    arm,fold=_elbow(p,obj,points)
    return np.r_[ids,arm],np.concatenate((fingers,fold),axis=1)


def _write_curve(curve,f,x):
    """Retain every key and value outside the interval, including both ends."""
    keys=curve.keyframe_points
    old=P._keys(curve)
    inside=(old[:,0]>f[0])&(old[:,0]<f[-1])
    rows=old.copy()
    rows[inside,1]=np.interp(old[inside,0],f,x)
    keys.foreach_set('co',rows.ravel())
    # Half and whole frame source controls begin later in the walk.
    # Only the interior of this interval needs the finer cadence.
    for t in np.setdiff1d(f[1:-1],old[:,0]):
        value=float(np.interp(t,f,x))
        point=keys.insert(float(t),value,options={'FAST'})
        point.interpolation='LINEAR'
    curve.update()
    check=P._keys(curve)
    outside=(check[:,0]<=f[0])|(check[:,0]>=f[-1])
    assert np.array_equal(check[outside],old[~inside])
    assert np.array_equal(check[~outside,0],f[1:-1])
    assert np.array_equal(check[~outside,1],np.asarray(x[1:-1],'f'))
    return len(check)-len(old)


def _channels(p):
    action=p.rig.animation_data.action
    count=added=0
    d=p.q-p.orig
    d[:,:,1:]=np.einsum('bji,tbj->tbi',p.rest,d[:,:,1:])
    inside=(p.f>=_BEGIN)&(p.f<=_END[p.k])
    values=[(p.paths[j],p.raw[:,j]+d[:,j]) for j in range(len(p.paths))
            if np.abs(d[:,j]).max()>1.e-8]
    if p.k==B.SWIMMER:
        values.append(('location',p.loc))
    for name,x in values:
        assert np.isfinite(x).all()
        if x.shape[1]==4:
            assert np.min(dot(x[:-1],x[1:]))>.995
        for i,col in enumerate(x.T):
            added+=_write_curve(p.channels[name][i],p.f[inside],col[inside])
            count+=1
    action[MARK]=count
    action[MARK+' • inserted']=added
    action.update_tag()
    p.rig.update_tag()
    return count


def _contact_tree(name,first,last,count,stride,pages,domain):
    t=P._geo(name)
    node=lambda kind,where,label=None:P._node(t,kind,where,label)
    wire=lambda n,i,v:P._wire(t,n,i,v)
    math=lambda x,y,op,*a:P._math(t,(x,y),op,*a)
    feed=node('NodeGroupInput',(-1240,770)).outputs[0]
    f=node('GeometryNodeInputSceneTime',(-2070,180)).outputs['Frame']
    start=math(-1820,420,'GREATER_THAN',f,first)
    end=math(-1820,190,'LESS_THAN',f,last)
    active=math(-1590,412,'MULTIPLY',start,end)
    elapsed=math(-1820,-62,'SUBTRACT',f,first)
    time=math(-1590,-62,'MULTIPLY',elapsed,4.)
    if pages>1:
        div=math(-1350,-301,'DIVIDE',time,float(stride))
        page=math(-1140,-301,'FLOOR',div)
        p0=math(-916,-140,'MULTIPLY',page,float(stride))
        time=math(-705,-46,'SUBTRACT',time,p0)
        switch=node('GeometryNodeIndexSwitch',(-610,-692),'Offset page')
        switch.data_type='VECTOR'
        while len(switch.index_switch_items)<pages:switch.index_switch_items.new()
        wire(switch,'Index',page)
        for i in range(pages):
            value=P._named(t,(-945,-661-i*160),_PAGE+str(i))
            wire(switch,i+1,value)
        field=switch.outputs[0]
    else:
        field=P._named(t,(-611,-664),_PAGE+'0')
    nr=node('GeometryNodeInputNamedAttribute',(-450,346))
    nr.data_type='INT'
    nr.inputs['Name'].default_value=_ROW
    row=nr.outputs['Attribute']
    select=math(-197,430,'GREATER_THAN',row,-.5)
    left=math(-454,-42,'FLOOR',time)
    phase=math(-452,-242,'FRACT',time)
    i=math(-203,-55,'MULTIPLY_ADD',left,float(count),row)
    j=math(10,-318,'ADD',i,float(count))
    def sample(y,index,label):
        n=node('GeometryNodeSampleIndex',(235,y),label)
        n.data_type='FLOAT_VECTOR'
        n.domain=domain
        wire(n,'Geometry',feed)
        wire(n,'Value',field)
        wire(n,'Index',index)
        return n.outputs['Value']
    a=sample(178,i,'Previous sample')
    b=sample(-146,j,'Following sample')
    mix=node('ShaderNodeMix',(523,144),'Quarter frame')
    mix.data_type='VECTOR'
    wire(mix,0,phase)
    wire(mix,4,a)
    wire(mix,5,b)
    offset=node('GeometryNodeSetPosition',(777,470))
    wire(offset,'Geometry',feed)
    wire(offset,'Selection',select)
    wire(offset,'Offset',mix.outputs[1])
    gate=node('GeometryNodeSwitch',(1010,760),'During the step')
    gate.input_type='GEOMETRY'
    wire(gate,'Switch',active)
    wire(gate,'False',feed)
    wire(gate,'True',offset.outputs[0])
    out=node('NodeGroupOutput',(1290,750))
    wire(out,0,gate.outputs[0])
    assert t.name==name and all(link.is_valid for link in t.links)
    return t


def _store(obj,name,f,ids,offset):
    me=obj.data
    assert me.users==1 and _ROW not in me.attributes
    assert len(ids)==len(np.unique(ids))
    assert np.isfinite(offset).all() and np.abs(offset[[0,-1]]).max()<1.e-10
    ids=ids.astype('i')
    keep=np.max(np.abs(offset),axis=(0,2))>1.e-9
    ids=ids[keep]
    offset=np.asarray(offset[:,keep],dtype='f',order='C')
    offset[[0,-1]]=0.
    rows=np.full(len(me.vertices),-1,'i')
    rows[ids]=np.arange(len(ids))
    attr=me.attributes.new(_ROW,'INT','POINT')
    attr.data.foreach_set('value',rows)
    count=len(ids)
    options=[]
    for domain,capacity in [('CORNER',len(me.loops)),('FACE',len(me.polygons)),('POINT',len(me.vertices))]:
        stride=capacity//count-1
        if stride<1:continue
        pages=(len(f)-2)//stride+1
        # Keep page selection short without wasting a large corner
        # attribute on the few scattered droplets around the elbow.
        options.append((pages*(capacity+12000),domain,capacity,stride,pages))
    _,domain,capacity,stride,pages=min(options)
    for i in range(pages):
        start=i*stride
        data=offset[start:start+stride+1].reshape((-1,3))
        field=np.zeros((capacity,3),'f')
        field[:len(data)]=data
        attr=me.attributes.new(_PAGE+str(i),'FLOAT_VECTOR',domain)
        attr.data.foreach_set('vector',field.ravel())
    me.update()
    tree=_contact_tree(name,float(f[0]),float(f[-1]),count,stride,pages,domain)
    P._before_rig(obj,tree)


def _check_mesh(obj,name,frames):
    me=obj.data
    row=me.attributes[_ROW]
    assert row.data_type=='INT' and row.domain=='POINT'
    n=np.empty(len(me.vertices),'i')
    row.data.foreach_get('value',n)
    count=int(n.max())+1
    assert count and np.array_equal(np.sort(n[n>=0]),np.arange(count))
    attrs=[a for a in me.attributes if a.name.startswith(_PAGE)]
    stride=len(attrs[0].data)//count-1
    assert len(attrs)==(frames-2)//stride+1
    previous=None
    for i in range(len(attrs)):
        attr=me.attributes[_PAGE+str(i)]
        assert attr.domain==attrs[0].domain and attr.data_type=='FLOAT_VECTOR'
        v=np.empty((len(attr.data),3),'f')
        attr.data.foreach_get('vector',v.ravel())
        assert np.isfinite(v).all()
        m=min(stride+1,frames-i*stride)
        assert np.max(np.abs(v[m*count:]),initial=0.)==0.
        table=v[:m*count].reshape((m,count,3))
        if previous is None:assert not np.any(table[0])
        else:assert np.array_equal(previous,table[0])
        previous=table[-1].copy()
    assert not np.any(previous)
    arm=next(i for i,m in enumerate(obj.modifiers) if m.type=='ARMATURE')
    mod=obj.modifiers[name]
    assert obj.modifiers.find(name)==arm-1 and mod.show_render and mod.show_viewport
    t=mod.node_group
    assert t.name==name and t.users==1 and not t.animation_data
    assert all(link.is_valid for link in t.links)
    return {'vertices':count,'pages':len(attrs)}


def verify(sc):
    """Check the saved tables, fitted controls and modifier placement."""
    report={}
    for k,last in _END.items():
        objs=B._objects(sc,k)
        action=objs[0].parent.animation_data.action
        assert action.users==1 and action.get(B.MARK)
        channels=int(action[MARK])
        assert channels==(12 if k==B.GUARD else 43)
        first,finish=_SKIN[k]
        frames=round((finish-first)*4.)+1
        data=[_check_mesh(ob,_NAMES[k,i],frames) for i,ob in enumerate(objs) if (k,i) in _NAMES]
        report[k]={'channels':channels,'samples':frames,'interval':(first,finish),
                   'inserted_keys':int(action[MARK+' • inserted']),'details':data}
    return report


def apply(sc):
    """Refine the two existing performances. The saved motion is self-contained."""
    if any(sc.objects[B.FIGURE[k]].parent.animation_data.action.get(MARK) for k in _END):
        return verify(sc)
    for k,last in _END.items():
        objs=B._objects(sc,k)
        first,finish=_SKIN[k]
        f=np.arange(first,finish+.01,.25)
        p=B._sample(objs[0],k,f)
        if k==B.GUARD:
            _guard(p)
            assert np.max(p.audit['reach'][(f>=_BEGIN)&(f<=last)])<-.03
            for i,o in enumerate(objs):
                _store(o,_NAMES[k,i],f,*_guard_skin(p,o))
        else:
            _store(objs[0],_NAMES[k,0],f,*_balance(p))
            assert min(v.min() for v in p.audit.values())>.005
        _channels(p)
    return verify(sc)
