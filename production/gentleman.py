"""Two onlookers above the baths.

The armature edits are layered onto the existing turn and conversation.
The individual knuckles and the suit are keyed in bind space in front of
the skinning modifier. The scene needs no drivers, Python or external
files after installation.
"""
from pathlib import Path
from math import pi
import numpy as np
from mathutils import Vector, Quaternion
from reactionpass import Actor, Pose, arc, cue, xq, yq, zq
from turning import arm, support, vec
from perch import (_attr, _before_rig, _coords, _geo,
                   _named, _node, _wire, _vec, _ramp, _pulse,
                   _dot, _norm, _unit)

HERE = Path(__file__).resolve().parent / 'gentleman'
TABLE = HERE / 'poses.npz'
PEOPLE = {142:'The north clock • explain  ·  142',141:'The north clock • bow  ·  141'}
PASS = 'Following the gesture'
FIRST, LAST = 850, 1095
SETTLING = (852.,865.,1076.,1093.)
SPOKEN = 'The speaker • hand and coat'
WATCH = 'The listener • gathered sleeves'
TIMES = np.unique(np.r_[np.arange(SETTLING[0],SETTLING[-1]+.25,.5),
                        np.arange(949.,1050.1,.25)])

# Additional turn, lean, inclination, and left and right collarbone lift
# and reach. Angles in degrees, time in frames. The hips and the shoes stay
# in place. The upper body leads the outstretched hand by several frames.
_POSTURE = [
    (951,0,0,0,0,0,0,0),
    (957,-.95,.21,-1.25, .55,1.2,-1.44,-1.1),
    (963,-3.26,2.3,-3.16, 3.84,4.87,-2.4,-2.4),
    (968,-3.1,2.17,-2.54, 3.79,5.9,-2.8,-2.9),
    (974,-1.23,.32,-.2, -.47,2.9,.68,-1.3),
    (980,2.48,1.44,2.45, -.88,5.7,3.18,-2.8),
    (985,2.79,.7,1.86, 1.25,4.34,1.4,-1.74),
    (992,.2,-1.8,-1.1, 3.38,.14,-1.6,-.62),
    (997,-1.39,-.78,-2.4, 1.53,-1.92,-.46,1.56),
    (1004,-.48,1.27,-1.5, -.9,1.4,2.61,2.32),
    (1011,.58,.62,.96, .3,3.7,.6,-1.11),
    (1017,.8,-.17,1.47, -1.31,.8,-1.23,-1.31),
    (1024,-.45,.64,.22, .33,-1.46,.26,.57),
    (1031,-.2,.13,-.33, -.25,.32,.46,.12),
    (1040,0,0,0, 0,0,0,0),
]

# Wrist displacement, elbow pole displacement, arm roll and wrist yaw
# and pitch in the actor's axes. Metres are converted from millimetres.
# The first arc is addressed to the listener. The second turns toward the
# pool, then eases into a half-open palm as the listener replies.
_SPEAK = [
    (951,0,0,0, 0,0,0, 0,0,0),
    (958,5,1,0, 0,0,0, 1,0,0),
    (962,-4,2,14, 5,-1,1, 5,-3,3),
    (967,-31,13,54, 15,-12,3, 4,-11,7),
    (971,-35,20,49, 16,-4,1, -4,-12,5),
    (976,-18,25,51, 9,13,-4, 26,-27,3),
    (981,1,24,67, -3,22,-8, 49,-58,7.6),
    (985,5,27,51, -3,16,-6, 42,-55,7.),
    (990,-3,22,22, -13,9,-4, 8,-29,4.4),
    (995,6,28,15, -23,7,-5, -21,-12,1.2),
    (1000,17,9,17, -13,4,-3, -35,-7,-1),
    (1006,15,8,42, -1,5,-2, -45,-6,2.3),
    (1012,-10,14,21, 8,-3,4, -41,-11,2.1),
    (1017,-8,27,-21, 3,-7,3, -19,-10,-2),
    (1022,2,15,-12, 2,-4,0, -3,-1,-2),
    (1026,12,7,1, 0,0,0, 3,1,0),
    (1031,7,1,0, 0,0,0, 0,0,0),
    (1038,0,0,0, 0,0,0, 0,0,0),
]

# The listener's sleeves and shoulders settle at different times. The
# two wrists make the same movement about their common midpoint while
# keeping the upper hand just over the back of the lower one.
_REPLY = [
    (951,0,0,0, 0,0,0,0, 0,0,0,0),
    (960,.2,.46,-.18, -.27,.26,.61,.8, 0,0,1,0),
    (968,1.16,.9,1.42, .48,-1.2,2.83,2.74, 3,-4,8,.9),
    (976,.5,.51,1.09, 1.4,-1.51,1.91,1.2, 6,-4,14,1.4),
    (983,-.9,-.61,-.84, 1.23,.3,-1.68,-1.32, -1,-6,5,.4),
    (990,-1.38,1.31,-1.4, -.72,1.4,-1.41,-.21, -7,-5,1,-1.6),
    (997,.56,.61,.22, -.9,.71,.68,1.5, 2,-6,6,.31),
    (1004,1.25,1.67,1.63, 1.4,.16,1.35,2.71, 9,-9,17,1.4),
    (1009,.83,1.24,1.89, 2.42,.6,3.14,3.52, 13,-7,24,1.65),
    (1016,.72,-.78,.98, .76,-1.,.2,1.2, 8,-9,10,.68),
    (1023,-1.21,.2,-.32, -.86,-.91,-.84,-1.36, -3,-6,-1,-1.4),
    (1031,-.6,.62,-.8, .36,.46,-.11,-.8, -5,-2,2,-.81),
    (1043,0,0,0, 0,0,0,0, 0,0,0,0),
]


def _speaker(p):
    f=p.frame
    if not 951.<f<1040.:return
    l,r=arm(p,1),arm(p,-1)
    yaw,lean,cant,la,lb,ra,rb=vec(_POSTURE,f)
    p.body(yaw,lean,cant)
    p.shrug(1,la,lb)
    p.shrug(-1,ra,rb)
    # The other arm hangs under its shoulder and follows the weight
    # shift without stiffening out along the line of the collarbone.
    other=arc(f,955.,969.,974.,991.)
    late=arc(f,980.,997.,1007.,1028.)
    swing=zq(yaw*.54)@xq(-2.31*other+.49*late)@yq(.96*other+1.5*late)
    p.authored['Upper arm.R']=p.absolute('Collar.R').inverted()@swing@r[2][1]
    p.add('Forearm.R',xq(-3.14*other-2.6*late))
    p.add('Hand.R',yq(4.5*other-2.73*late))
    if f>=1038.:return
    x,y,z,i,j,k,swivel,sweep,pitch=vec(_SPEAK,f)
    reach=arc(f,956.,962.,1023.,1029.)
    # Start and end with a pendular arm. The wrist then describes an
    # independent arc while the elbow bends and the shoulder rises.
    natural=p.pos('Hand.L')
    shift=(natural-l[1][3])*(1.-reach)+Vector((x,y,z))*.001
    support(p,l,shift,bias=Vector((i,j,k))*(.001*reach))
    old=l[2][2]
    fore=p.absolute('Forearm.L')
    hand=p.absolute('Hand.L')
    direction=(p.pos('Hand.L')-p.pos('Forearm.L')).normalized()
    # Roll the radius with the hand to avoid twisting all at the cuff.
    twist=Quaternion(direction,swivel*pi/180.)
    follow=fore@old.inverted()
    palm=twist@zq(sweep)@yq(pitch)@follow@hand
    radius=Quaternion(direction,.69*swivel*pi/180.)@fore
    p.authored['Forearm.L']=p.absolute('Upper arm.L').inverted()@radius
    p.authored['Hand.L']=radius.inverted()@palm


def _listener(p):
    f=p.frame
    if not SETTLING[0]<f<SETTLING[-1]:return
    l,r=arm(p,1),arm(p,-1)
    yaw,lean,cant,la,lb,ra,rb,x,y,z,spin=vec(_REPLY,f)
    if 951.<f<1043.:
        p.body(yaw,lean,cant)
        p.shrug(1,la,lb)
        p.shrug(-1,ra,rb)
    center=.5*(l[1][3]+r[1][3])
    rot=zq(spin)@xq(-.83*spin)
    depth=cue(f,[(852,38.7),(873,39.5),(901,40.5),(923,40.),(944,39.5),
                 (966,39.8),(975,40.3),(982,40.9),(992,42.1),(1008,40.9),
                 (1021,40.7),(1035,38.7),(1047,37.7),(1068,36.3),(1093,37.)])
    # Let the little finger rest against the other hand, then ease
    # the pressure as she starts to answer.
    depth-=cue(f,[(852,0.),(865,1.36),(898,1.74),(925,1.31),(949,1.48),
                  (957,1.13),(963,.58),(970,.06),(975,.0),(982,.28),
                  (990,1.21),(994,1.08),(1001,.18),(1006,0.),(1013,.28),
                  (1025,1.54),(1035,1.27),(1044,1.43),(1067,1.05),
                  (1076,1.2),(1093,0.)])
    seat=rot@Vector((4.,depth,-36.))*(.001*arc(f,*SETTLING))
    room=arc(f,852.,865.,959.,966.)+arc(f,1022.,1033.,1076.,1093.)
    y-=23.*room
    z+=11.*room
    for s,original in ((1,l),(-1,r)):
        gap=original[1][3]-center
        change=rot@gap-gap+Vector((x,y,z))*.001
        change+=seat*(.36 if s==1 else -.64)
        support(p,original,change,tilt=rot,bias=(s*z*.00056,y*.00032,0.))


def _settle(p):
    # Leave room between the empty hands and the trousers at the
    # beginning of the lift and when the arms hang down once more.
    f=p.frame
    if not SETTLING[0]<f<SETTLING[-1]:return
    for side,keys in (
        ('.L',[(852,0.),(865,7.52),(886,6.92),(906,7.63),(927,7.12),
               (951,7.85),(955.8,6.3),(963,0.),(1021,0.),(1026,2.4),
               (1032,7.38),(1040,7.68),(1055,8.26),(1076,7.31),(1093,0.)]),
        ('.R',[(852,0.),(865,2.76),(905,4.85),(931,4.34),(950,4.64),
               (955,3.04),(962,0.),(1017,0.),(1023,2.61),(1031,3.48),
               (1040,5.),(1055,6.13),(1076,4.47),(1093,0.)])):
        angle=cue(f,keys)*(-1. if side=='.L' else 1.)
        if abs(angle)<1.e-7:continue
        joint='Upper arm'+side
        p.authored[joint]=p.absolute('Collar'+side).inverted()@yq(angle)@p.absolute(joint)


def _animate(o,k):
    actor=Actor(o.parent)
    actor.radius=0.
    poses=[]
    for f in TIMES:
        p=Pose(actor,float(f))
        (_speaker if k==142 else _listener)(p)
        if k==142:_settle(p)
        poses.append(p)
    assert actor.radius<.00002,(k,'arm extension',actor.radius)
    names=sorted(set().union(*(p.authored.keys() for p in poses)))
    assert not set(names).difference({s+suffix for s in ('Collar','Upper arm','Forearm','Hand')
                                     for suffix in ('.L','.R')}|{'Lumbar','Ribs','Chest'})
    for name in names:
        ch=actor.channel(name)
        assert len(ch.curves)==4
        before=np.array([tuple(ch.sample(float(f))) for f in TIMES],dtype='f')
        after=before.copy()
        for i,p in enumerate(poses):
            if name in p.authored:
                after[i]=ch.edited(p.frame,p.authored[name])
        assert np.array_equal(before[[0,-1]],after[[0,-1]])
        assert np.min((after[1:]*after[:-1]).sum(1))>.98,(k,name)
        edited=np.flatnonzero([name in p.authored for p in poses])
        piece=slice(edited[0]-1,edited[-1]+2)
        actor.replace(ch,TIMES[piece],after[piece])
    actor.action.update_tag()
    actor.rig.update_tag()
    actor.action[PASS]=len(names)
    return len(names)


def _read(mesh,key):
    p=np.empty((len(mesh.vertices),3),'f')
    mesh.attributes[key].data.foreach_get('vector',p.ravel())
    return p.astype(float)


def _tails(v,tri,mat,turn,pull):
    """Ease the front over the two thighs, clear of the watch chain."""
    # The six rings below the waist are a separate panel on this coat.
    shell=(mat==7)&(tri.min(1)>=23548)&(tri.max(1)<23764)
    ids=np.unique(tri[shell])
    assert np.array_equal(ids,np.arange(23548,23764))
    result=np.zeros_like(v)
    q=v[ids].reshape(6,36,3)
    a=q-q.mean(axis=1,keepdims=True)
    radii=np.ptp(q[:,:,:2],axis=1)*.5
    unit=_unit(a[:,:,:2]/radii[:,None,:]**2)
    angle=np.arctan2(a[:,:,0]/radii[:,0,None],-a[:,:,1]/radii[:,1,None])
    t=np.abs(angle)
    x,y,z=q.transpose(2,0,1)
    # A little extra fullness on the forward leg and two bias folds.
    base=np.array([.020,.020,.016,.008,.004,0.])[:,None]
    flare=base*(.89-.13*np.sign(x))*_pulse(t,.742,.579)
    ridge=.0038*np.sin(7.*angle+3.*z)+.0026*np.sin(11.*angle+3.15+z)
    bottom=_ramp(z,.06,-.11)
    relief=.012*_pulse(t,.81,.463)*_pulse(z,-.04,.09)-.0055*_pulse(t,.01,.128)
    waist=np.array([.002,.002,.005,.010,.012,0.])[:,None]
    drape=flare+(relief+ridge)*bottom-_pulse(t,1.57,.36)*waist
    delta=np.zeros_like(q)
    delta[:,:,:2]=unit*drape[:,:,None]
    delta[:,:,2]=bottom*(.0045*np.cos(2.*angle+.62)+.0034*np.sin(5.*angle))
    # Cutaway ends below the last button, held inside the fitted waist.
    opening=np.array([.122,.121,.083,.039,0.,0.])[:,None]
    delta[:,:,2]+=opening*np.exp(-(t/.22)**1.15)
    delta[4,:,2]=.013
    delta[5,:,2]=.004
    result[ids]=delta.reshape(-1,3)
    # The soft edge follows the turn a little later than the waist.
    lag=bottom*(.0017+.0008*np.sin(4.*angle-.65))
    swing=lag[:,:,None]*np.stack((-unit[:,:,1],unit[:,:,0]),axis=2)
    turn[ids,:2]+=swing.reshape(-1,2)
    pull[ids,2]+=(bottom*.0021*np.sin(2.*angle+.31)).ravel()
    # Tuck the surplus trouser fabric beneath the tails. The taper
    # stops on the upper thighs before the crease down to the knee.
    trousers=(mat==8)&(v[tri,2].max(1)>-.22)
    band=(mat==7)&(tri.max(1)<23548)&(v[tri,2].min(1)<.17)&(np.abs(v[tri,0]).max(1)<.28)
    inset=np.unique(tri[trousers|band])
    x,y,z=v[inset].T
    angle=np.arctan2(np.abs(x),-(y+.026))
    inward=-_unit(np.stack((x*.74,y+.026),axis=-1))
    keep=_ramp(z,-.26,-.13)*_ramp(z,.116,.077)
    length=.008+.017*np.where(x<0.,1.,.65)*_pulse(angle,.92,.62)*_ramp(z,.042,-.099)
    length+=.0025*_pulse(z,.015,.067)+.008*_pulse(z,.081,.021)
    length-=.005*(1.-_ramp(y,.035,-.067))
    length+=.009*_pulse(angle,1.54,.44)*_pulse(z,.027,.103)
    length*=keep*_ramp(np.hypot(x,y+.026),.044,.095)
    result[inset,:2]=inward*length[:,None]
    assert np.max(_norm(result))<.135
    return result


def _garment(o,k):
    """Fit moving folds to the existing tailored bind pose.

    Wrinkles follow the curved elbow seam. The fabric at the front of the
    coat runs in a different direction, between the button and the armhole.
    Leave the cuff, the shirtfront, the pinned pocket square and all head
    and skin vertices alone.
    """
    male=k==142
    me=o.data
    raw=_coords(o)
    v=raw+_read(me,'Gather')+_read(me,'Atelier • cut')
    tri=np.empty((len(me.polygons),3),'i')
    mat=np.empty(len(tri),'i')
    me.polygons.foreach_get('vertices',tri.ravel())
    me.polygons.foreach_get('material_index',mat)
    triangles=tri[mat==7 if male else np.isin(mat,[7,9])]
    ix=np.unique(triangles)
    ix=ix[(np.abs(v[ix,0])>.034)&(v[ix,2]>.09)&(v[ix,2]<.593)]
    points=v[ix]
    bones=o.parent.data.bones
    weight=np.zeros((len(ix),len(o.vertex_groups)))
    for row,i in enumerate(ix):
        for g in me.vertices[int(i)].groups:weight[row,g.group]=g.weight
    a,b,c=v[triangles].transpose(1,0,2)
    area=np.cross(b-a,c-a)
    n=_unit(np.stack([np.bincount(triangles.ravel(),np.repeat(s,3),minlength=len(v))
                      for s in area.T],axis=1))[ix]
    edges=np.vstack([triangles[:,[0,1]],triangles[:,[1,2]],triangles[:,[2,0]]])
    edges=np.vstack([edges,edges[:,::-1]])
    edges=edges[_norm(v[edges[:,0]]-v[edges[:,1]])<.042]
    i,j=edges.T
    count=np.bincount(i,minlength=len(v))
    def average(raw):
        return np.stack([np.bincount(i,a[j],minlength=len(v)) for a in raw.T],axis=1)/np.maximum(1,count[:,None])
    smooth=v.copy()
    for _ in range(3):
        smooth=np.where((count>0)[:,None],.41*smooth+.59*average(smooth),smooth)
    soften=smooth[ix]-points
    profile,folds,bias,pull=[np.zeros_like(points) for _ in range(4)]
    # Station along the biceps and forearm, with zero at the elbow. The
    # two longitudinal axes project to unit length on this oblique plane.
    for s,side in ((1,'.L'),(-1,'.R')):
        start,elbow,wrist=[np.array(bones[t+side].head_local) for t in ('Upper arm','Forearm','Hand')]
        upper=_unit(elbow-start)
        lower=_unit(wrist-elbow)
        axis=(upper+lower)/(1.+upper@lower)
        outward=_unit(np.cross(upper,lower))
        if outward[0]*s<0.:outward=-outward
        inner=_unit(lower-upper)
        station=(points-elbow)@axis
        bend=n@inner
        plane=n@outward
        x,y,z=points.T
        x=x*s
        g=[o.vertex_groups[t+side].index for t in ('Upper arm','Forearm','Hand')]
        arm_weight=weight[:,g].sum(1)
        length=_norm(wrist-elbow)
        room=_ramp(length-station,.044,.098)*_ramp((wrist-points)@lower,.04,.085)
        arm=_ramp(arm_weight,.12,.84)*room*_ramp(x,.114,.175)
        load=arm*_ramp(station,-.24,-.156)*_ramp(station,.24,.16)
        face=.24+.76*_ramp(bend,-.77,.7)
        def seam(a,mid,w,sign=1.):
            return _pulse(a,mid,w)-.76*_pulse(a,mid+sign*w*1.07,w*.72)
        p=station+.029*plane+.009*np.sin(8.*bend-1.7*plane+s)
        q=station-.022*plane+.012*np.sin(3.*bend+2.*plane+s*.97)
        if male:
            # Take in the wool against two tapering cylinders. The cuff
            # and the allowance over the shoulder do not change radius.
            e=points-elbow
            biceps=e-np.outer(e@upper,upper)
            radius=e-np.outer(e@lower,lower)
            blend=_ramp(station,-.051,.059)
            tube=biceps+(radius-biceps)*blend[:,None]
            radial=_unit(tube)
            outer=radial@outward
            amount=_ramp(arm_weight,.38,.90)*_ramp(x,.112,.183)
            amount*=_ramp(station,-.237,-.164)*_ramp(station,.198,.135)
            allowance=.0585-.0023*_ramp(station,-.119,-.013)
            allowance-=.0066*_ramp(station,.031,.152)
            allowance+=.0021*(1.-outer*outer)
            tuck=np.clip(.85*(allowance-_norm(tube)),-.011,.0016)
            line=(tube@outward)+.23*station+.009*np.sin(21.*station+s*.77)
            longfold=.0037*seam(line,-.016,.019)*_pulse(station,-.131,.126)
            profile+=radial*(amount*(tuck+longfold))[:,None]
            along=e@lower
            crease1=along+.56*(tube@inner)+.081*(tube@outward)
            crease2=along-.44*(tube@inner)-.055*(tube@outward)
            rolling=_ramp(outer,-.21,.71)*amount*_ramp(station,.026,.078)
            upperfold=.0066*seam(crease1,.101,.024,-1.)
            cufffold=.0058*seam(crease2,.139,.019)
            profile+=radial*(rolling*(.46*upperfold+.6*cufffold))[:,None]
            if s==1:
                folds+=radial*(rolling*(.57*upperfold+.46*cufffold))[:,None]
                bias+=radial*(rolling*.0039*seam(crease1,.13,.023))[:,None]
            # Bias seams reach the visible outer side of the sleeve.
            p+=.013*outer+.007*(radial@inner)
            q-=.009*outer-.011*(radial@inner)
            face=.42+.69*_ramp(bend,-.72,.66)
        # Diagonals at different inclinations meet on the inside of the
        # arm. The sleeve is smoother over the extended back of the elbow.
        crook=(.0061*seam(p,-.108,.027)+.0089*seam(q,-.051,.022,-1.)
              +.0087*seam(p,-.007,.021)+.0078*seam(q,.047,.022)
              +.0062*seam(p,.106,.025,-1.)+.0048*seam(q,.157,.020))
        drift=(.0047*seam(q,-.083,.025)+.0042*seam(p,-.033,.021)
              +.0053*seam(q,.007,.027,-1.)+.0043*seam(p,.071,.019)
              +.0044*seam(q,.122,.026,-1.))
        part=(crook*face+.0016*_pulse(station,-.042,.091))*load
        if male:
            part/=(1.+(part/.0135)**4)**.25
        compress=-.0034*load*face*np.tanh(11.*station)*_pulse(station,0.,.108)
        cup=n*part[:,None]+axis*compress[:,None]
        shifted=n*(load*drift*(.71+.29*face))[:,None]
        if male and s==1:
            folds+=1.21*cup
            bias+=1.16*shifted
        else:
            profile+=cup*(.41 if male else .42)
            bias+=s*shifted*(.51 if male else .78)
            if not male:folds+=.48*cup
        # Round off the stiff projection at the tip of each shoulder.
        # The outer fabric drops under its own weight and lifts late
        # when the fabric beneath it is compressed.
        offset=(points-start)@upper
        cap=_ramp(arm_weight,.045,.64)*_ramp(x,.104,.182)*_pulse(offset,.015,.11)
        cap*=_ramp(z,.586,.546)
        shoulder=(x-start[0]*s)-.31*(z-start[2])-.16*(y-start[1])
        fwd=_ramp(n[:,1],.43,-.74)
        if male:
            seamline=shoulder+.012*np.sin(13.*offset+s*.45)
            fluting=.0036*seam(seamline,.012,.021)-.0029*_pulse(seamline,.066,.034)
            puff=.0055*seam(offset+.032*plane,.078,.034)+.0026*seam(seamline,.046,.018)
            profile+=cap[:,None]*(1.09*soften+n*fluting[:,None])
            profile[:,2]-=cap*.0062*_ramp(n[:,2],-.1,.7)
            pull+=s*cap[:,None]*(n*puff[:,None]+[s*.0012,-.0013,.0027])
            bias+=s*n*(.0035*cap*fwd*seam(offset-.048*plane,.105,.03,-1.))[:,None]
        else:
            angle=np.arctan2(n@inner,plane)
            pleat=.0056*np.sin(6.*angle-9.*offset+s)+.0021*np.cos(3.*angle+13.*offset-.2)
            profile+=cap[:,None]*(.35*soften+n*(.46*pleat-.0016)[:,None])
            folds+=cap[:,None]*(n*(.81*pleat+.0028)[:,None]+[s*.001,-.0002,.0041])
            pull+=s*cap[:,None]*(n*(.0043*np.sin(6.*angle-8.*offset+s+.95))[:,None]+[0.,.0011,.0029])
        # Long tension folds continue across the front of the coat.
        panel=_ramp(-y,.022,.105)*_ramp(z,.09,.188)*_ramp(z,.475,.359)
        panel*=_ramp(x,.052,.097)*_ramp(x,.225,.172)*_ramp(arm_weight,.51,.07)
        panel*=_ramp(x-.375*(z-.151),.002,.039)
        if s==1 and male:
            panel*=1.-_pulse(z,.344,.028)*_pulse(x,.126,.035)
        slope=z-.73*x+.022*np.cos(12.*x+1.3*s)
        light=.0048*seam(slope,.169,.029,-1.)+.0034*seam(slope,.089,.023)
        firm=.0049*seam(slope,.225,.031)+.0036*seam(slope,.132,.025,-1.)
        profile+=n*(panel*light*.67)[:,None]
        pull+=s*n*(panel*firm)[:,None]
        folds+=n*(panel*light*(.89 if s==1 else -.315))[:,None]
    if male:
        # The cut is closest to the skin at the top of the deltoid. Reserve
        # room for the largest inward movement of every moving crease.
        x,y,z=points.T
        guard=_ramp(abs(x),.164,.206)*_ramp(z,.422,.468)*_ramp(y,-.122,-.071)
        room=np.abs(_dot(pull,n))+np.abs(_dot(bias,n))+np.maximum(0.,-_dot(folds,n))
        reserve=np.maximum(0.,room-_dot(profile,n)+.0018)*guard
        profile+=n*reserve[:,None]
        # Pitch the top of the pad down towards the sleeve head.
        # The crease stops short of the neck and the upper arm opening.
        crown=_pulse(np.abs(x),.182,.037)*_pulse(y,-.009,.068)*_ramp(z,.508,.545)
        profile[:,2]-=.0104*crown
        profile[:,0]-=.0016*np.sign(x)*crown
    total=[]
    for x in (profile,folds,bias,pull):
        field=np.zeros_like(v)
        field[ix]=x
        field[ix]=.76*x+.24*average(field)[ix]
        assert np.max(_norm(field))<.018
        total.append(field)
    if male:
        total.append(_tails(raw,tri,mat,total[2],total[3]))
    return total


def _cuffs(o,k):
    """Seat the linen inside the coat and the ribbon over the dress sleeve."""
    v=_coords(o)
    mesh=o.data
    t=np.empty((len(mesh.polygons),3),'i')
    m=np.empty(len(t),'i')
    mesh.polygons.foreach_get('vertices',t.ravel())
    mesh.polygons.foreach_get('material_index',m)
    trim=t[m==(9 if k==142 else 10)]
    bones=o.parent.data.bones
    field=np.zeros_like(v)
    for side in ('.L','.R'):
        wrist=np.array(bones['Hand'+side].head_local)
        elbow=np.array(bones['Forearm'+side].head_local)
        d=_unit(wrist-elbow)
        near=_norm(v-wrist)<.096
        strip=trim[near[trim].all(1)]
        ids=np.unique(strip)
        assert len(ids)==112
        p=v[ids]-wrist
        radial=_unit(p-np.outer(p@d,d))
        if k==142:
            # The sleeve curves across the wrist. Keep the hidden edge
            # several millimetres inside and let the bias of the cuff
            # determine where the visible edge lies.
            t=np.searchsorted(ids,strip)
            e=np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
            e,n=np.unique(np.sort(e,1),axis=0,return_counts=True)
            e=e[n==1]
            outside=(p@d>-.0028)[e]
            assert (outside[:,0]==outside[:,1]).all() and outside[:,0].sum()==50
            def distance(lines):
                a,b=p[lines].transpose(1,0,2)
                u=b-a
                v=p[:,None,:]-a[None,:,:]
                t=np.clip((v*u).sum(-1)/(u*u).sum(-1),0.,1.)
                return np.linalg.norm(v-u*t[:,:,None],axis=2).min(1)
            back=distance(e[~outside[:,0]])
            front=distance(e[outside[:,0]])
            along=back/(back+front)
            field[ids]=(.0006+.0081*along)[:,None]*d-.0024*radial
        else:
            field[ids]=.00035*d+.00115*radial
    return field


def _fabric(k):
    # One or two frames of delay as the sleeves pull taut and settle.
    if k==142:
        rows=[
            (852,0,0,0,0),(865,.77,.04,.03,-.02),(892,.78,.07,-.02,-.06),
            (937,.83,.05,.01,.07),(957,.88,.04,.03,.14),(963,.95,.39,.18,.62),
            (968,1.,.91,.14,1.),(972,1.,.98,-.21,.53),(977,1.,.77,.44,-.13),
            (982,1.,.68,1.,-.47),(986,1.,.82,.84,-.26),
            (991,1.,.99,.25,.32),(996,1.,.94,-.56,.34),
            (1001,1.,.72,-.42,-.17),(1007,1.,.54,-.92,-.47),
            (1013,1.,.73,-.61,-.24),(1018,1.,.79,-.29,-.23),
            (1024,1.,.31,.13,.08),(1030,.86,.035,-.016,-.11),
            (1037,.82,.03,.0,.03),(1056,.81,.07,.09,-.07),
            (1076,.77,.06,-.021,.07),(1093,0,0,0,0)]
    else:
        rows=[
            (852,0,0,0,0),(865,.74,.16,-.03,.011),(897,.81,.19,.06,.05),
            (943,.78,.17,.0,.04),(961,.82,.16,-.082,-.061),(968,1.,.39,.29,-.58),
            (974,1.,.89,.65,-.28),(981,1.,.83,.21,.27),
            (990,1.,.24,-.37,.65),(996,1.,.18,-.17,.17),
            (1005,1.,.66,.37,-.42),(1010,1.,.99,.31,-.69),
            (1017,1.,.67,-.14,.14),(1024,1.,.32,-.28,.39),
            (1031,.79,.14,.041,-.12),(1039,.74,.17,.08,-.03),
            (1054,.72,.18,.04,.12),(1076,.82,.11,-.03,.08),(1093,0,0,0,0)]
    f=np.arange(FIRST+2,LAST-1,dtype=float)
    return f,np.array([vec(rows,t) for t in f])


def _channels(o,k):
    # The hand offsets come from the fifteen original finger joints.
    # They are relative to the older hand expression, still in the stack.
    # A second set of offsets gathers the inside of the moving elbow.
    # These keep the rings of wool in order as the upper and lower parts
    # of the sleeve approach one another during flexion.
    points=_coords(o)
    if k==142:
        assert len(points)==25216
        sets=(('Knuckles','ids','displacements','frame','gain',19,1506,.36),
              ('Inner elbow','pleatids','pleatvectors','pleattimes','pleatgains',11,414,.2))
        with np.load(TABLE) as table:
            for label,ix,values,times,weights,count,n,min_x in sets:
                ids,data,frames,gain=(table[key] for key in (ix,values,times,weights))
                assert data.shape==(count,n,3) and gain.shape==(len(frames),count)
                assert len(ids)==n and np.min(points[ids,0])>min_x
                for i,delta in enumerate(data):
                    field=np.zeros(points.shape,'f')
                    field[ids]=delta
                    yield '%s %02d'%(label,i+1),field,frames,gain[:,i]
    f,channels=_fabric(k)
    # Preserve the pad thickness on the other hands. The fingers on
    # these hands gather slightly as the wrists and shoulders move.
    with np.load(TABLE) as table:
        ids=table['rest%d'%k]
        field=np.zeros((len(o.data.vertices),3),'f')
        field[ids]=table['fit%d'%k]
        flex=np.zeros_like(field)
        flex[ids]=table['grip%d'%k]
        times=table['tempo%d'%k]
        gain=table['action%d'%k]
    assert np.min(np.abs(points[ids,0]))>.29
    settled=np.array([arc(t,*SETTLING) for t in f])
    yield 'Resting fingertips',field,f,settled
    yield 'Loose grip',flex,times,gain
    yield 'Linen cuffs' if k==142 else 'Wrist ribbon',_cuffs(o,k),f,settled
    labels=('Cut of the coat' if k==142 else 'Shape of the bodice',
            'Fold at the elbow','Turning the sleeve','Weight on the shoulder')
    if k==142:
        labels+=('Coat tails',)
        channels=np.column_stack((channels,settled))
    for lab,x,curve in zip(labels,_garment(o,k),channels.T):
        yield lab,x,f,curve


def _weight(tree,label,where,frames,values):
    import bpy
    n=_node(tree,'ShaderNodeValue',where,label)
    socket=n.outputs[0]
    assert values[0]==values[-1]==0. and FIRST<frames[0]<frames[-1]<LAST
    rows=np.ascontiguousarray(np.column_stack((frames,values)),'f')
    assert np.all(np.isfinite(rows)) and np.all(np.diff(rows[:,0])>0.)
    socket.default_value=0.
    socket.keyframe_insert(data_path='default_value',frame=float(rows[0,0]),group=label)
    fc=tree.animation_data.action.fcurves.find(socket.path_from_id('default_value'))
    fc.extrapolation='CONSTANT'
    keys=fc.keyframe_points
    linear=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    keys.add(len(frames)-1)
    keys.foreach_set('co',rows.ravel())
    keys.foreach_set('interpolation',np.full(len(rows),linear,'i'))
    fc.update()
    return socket


def _modifier(o,k):
    name=SPOKEN if k==142 else WATCH
    t=_geo(name)
    channels=[]
    for i,(label,field,f,value) in enumerate(_channels(o,k)):
        y=512-i*328
        assert np.max(np.abs(field))>0. and np.isfinite(field).all()
        _attr(o,label,field)
        strip=_named(t,(-2060,y),label)
        gain=_weight(t,label,(-2060,y-177),f,value)
        channels.append((_vec(t,(-1821,y-21),'SCALE',strip,gain),y))
    x=-1584
    while len(channels)>1:
        level=[]
        for i in range(0,len(channels),2):
            a,y=channels[i]
            if i+1<len(channels):
                b,z=channels[i+1]
                y=.5*(y+z)
                a=_vec(t,(x,y),'ADD',a,b)
            level.append((a,y))
        channels=level
        x+=220
    delta,y=channels[0]
    # Bypass all displacement computation on either side of the shot.
    feed=_node(t,'NodeGroupInput',(x-311,y+535)).outputs[0]
    place=_node(t,'GeometryNodeSetPosition',(x,y+355))
    _wire(t,place,'Geometry',feed)
    _wire(t,place,'Offset',delta)
    time=_node(t,'GeometryNodeInputSceneTime',(x-290,y-74)).outputs['Frame']
    inside=[]
    for i,(op,f) in enumerate((('GREATER_THAN',FIRST),('LESS_THAN',LAST))):
        n=_node(t,'ShaderNodeMath',(x-50,y-104-i*241))
        n.operation=op
        _wire(t,n,0,time)
        _wire(t,n,1,float(f))
        inside.append(n.outputs[0])
    test=_node(t,'FunctionNodeBooleanMath',(x+180,y-135))
    test.operation='AND'
    _wire(t,test,0,inside[0])
    _wire(t,test,1,inside[1])
    switch=_node(t,'GeometryNodeSwitch',(x+426,y+510))
    switch.input_type='GEOMETRY'
    _wire(t,switch,'Switch',test.outputs[0])
    _wire(t,switch,'False',feed)
    _wire(t,switch,'True',place.outputs[0])
    _wire(t,_node(t,'NodeGroupOutput',(x+704,y+529)),0,switch.outputs[0])
    assert all(link.is_valid for link in t.links)
    t.animation_data.action.name=t.name
    o.data.update()
    _before_rig(o,t)


def apply(sc):
    if any(PASS in sc.objects[s].parent.animation_data.action for s in PEOPLE.values()):
        return verify(sc)
    for k,s in PEOPLE.items():
        o=sc.objects[s]
        assert o.parent.animation_data.action.get('The exchange at the clock',0)>0
        if o.data.users>1:o.data=o.data.copy()
        _animate(o,k)
        _modifier(o,k)
    return verify(sc)


def verify(sc):
    info={}
    for k,s in PEOPLE.items():
        o=sc.objects[s]
        action=o.parent.animation_data.action
        name=SPOKEN if k==142 else WATCH
        assert action[PASS]==11 and action.users==1
        mods=list(o.modifiers)
        t=o.modifiers[name].node_group
        assert mods.index(o.modifiers[name])<next(i for i,m in enumerate(mods) if m.type=='ARMATURE')
        assert all(link.is_valid for link in t.links)
        labels=[n.inputs['Name'].default_value for n in t.nodes if n.bl_idname=='GeometryNodeInputNamedAttribute']
        assert all(o.data.attributes.get(key) for key in labels)
        curves=t.animation_data.action.fcurves
        assert len(curves)==len(labels) and len(labels)==(38 if k==142 else 7)
        for c in curves:
            assert c.extrapolation=='CONSTANT' and c.keyframe_points[0].co.x>FIRST
            assert c.keyframe_points[-1].co.x<LAST
            assert all(c.evaluate(f)==0. for f in (1,FIRST-.01,FIRST,LAST,LAST+.01,1440))
        info[k]=(action[PASS],len(curves))
    return info
