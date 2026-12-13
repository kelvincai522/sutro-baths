"""Bathers beside the 75 and 85 degree rails. Use apply(scene) once on SUNRISE.

Only four single-user upper-body actions and the matching moving portrait
weights are changed. Feet, clothes, props, facial proportions and earlier
animation are inherited. Distances are metres, angles are in degrees.
"""
import math
from pathlib import Path
import json

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

ROOT = Path(__file__).resolve().parent
DEG = math.pi / 180.0
ARMS = ('Collar', 'Upper arm', 'Forearm', 'Hand')
LIDS = ('Lids upper', 'Lids lower')
EYES = ('Eye.L', 'Eye.R')


def xq(a):
    return Quaternion((1, 0, 0), a * DEG)


def yq(a):
    return Quaternion((0, 1, 0), a * DEG)


def zq(a):
    return Quaternion((0, 0, 1), a * DEG)


def clamp(x, lo=0., hi=1.):
    return min(max(x, lo), hi)


def ease(t, a, b):
    u = clamp((t - a) / (b - a))
    return u * u * (3 - 2 * u)


def arc(t, a, b, c, d):
    return ease(t, a, b) * ease(t, d, c)


def pulse(t, when, width):
    return math.exp(-((t - when) / width) ** 2)


def basis(down, forward):
    z = -down.normalized()
    x = (-forward).cross(z).normalized()
    y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_quaternion()


def reach_basis(data, s):
    names = [part + ('.L' if s > 0 else '.R') for part in ARMS]
    u, f, h = [data.bones[n].tail_local - data.bones[n].head_local for n in names[1:]]
    U = basis(u, f).inverted()
    F = xq(u.angle(f) / DEG) @ U
    H = basis(h, U.inverted() @ Vector((0, -1, 0))).inverted()
    return names, u.length, f.length, U, F, H


class Channel:
    """Transport the existing pose between the edit axes and the body axes."""
    def __init__(self, rig, name, lookup):
        pb = rig.pose.bones[name]
        assert pb.rotation_mode == 'QUATERNION'
        self.path = pb.path_from_id('rotation_quaternion')
        self.rest = pb.bone.matrix_local.to_quaternion()
        self.unrest = self.rest.inverted()
        self.base = pb.rotation_quaternion.copy()
        self.curves = lookup.get(self.path, ())
        assert len(self.curves) in (0, 4)
        assert all(not c.modifiers for c in self.curves)

    def sample(self, frame):
        if not self.curves:
            return self.base.copy()
        return Quaternion([fc.evaluate(frame) for fc in self.curves])

    def get(self, frame):
        return self.rest @ self.sample(frame).normalized() @ self.unrest

    def edited(self, frame, q):
        value = (self.unrest @ q @ self.rest).normalized()
        # Stay on the same quaternion branch as the action either side.
        src = self.sample(frame)
        if value.dot(src) < 0:
            value.negate()
        # Linear interpolation between quaternion keys very slightly changes
        # the length. Match it so inserting an identical pose is a true no-op.
        return Quaternion(tuple(q * src.magnitude for q in value))


class Pose:
    def __init__(self, actor, frame):
        self.actor = actor
        self.frame = frame
        self.authored = {}
        self.source = {}

    def local(self, name):
        if name in self.authored:
            return self.authored[name]
        if name not in self.source:
            self.source[name] = self.actor.channel(name).get(self.frame)
        return self.source[name]

    def blend(self, name, target, weight):
        if weight <= 1.e-6:
            return
        self.authored[name] = self.local(name).slerp(target, clamp(weight))

    def add(self, name, delta):
        self.authored[name] = delta @ self.local(name)

    def absolute(self, name):
        b = self.actor.data.bones[name]
        return (self.absolute(b.parent.name) @ self.local(name)
                if b.parent else self.local(name))

    def pos(self, name):
        bone = self.actor.data.bones[name]
        if not bone.parent:
            return bone.head_local.copy()
        parent = bone.parent.name
        return self.pos(parent) + self.absolute(parent) @ (bone.head_local - bone.parent.head_local)

    def turn(self, yaw, up=0., cant=0., weight=1.):
        # Anatomical turn relative to the upper chest. Limit cervical rotation.
        yaw = clamp(yaw, -59., 59.)
        up = clamp(up, -38., 41.)
        self.blend('Neck', zq(.445*yaw) @ xq(-.43*up) @ yq(.47*cant), weight)
        self.blend('Head', zq(.555*yaw) @ xq(-.57*up) @ yq(.53*cant), weight)

    def body(self, yaw=0., lean=0., cant=0.):
        # Leave the pelvis and the whole leg chain in the original performance.
        for name, share in (('Lumbar', .19), ('Ribs', .44), ('Chest', .37)):
            self.add(name, zq(share*yaw) @ xq(share*lean) @ yq(share*cant))

    def shrug(self, side, lift, forward=0.):
        self.add('Collar.L' if side > 0 else 'Collar.R',
                 zq(-side*forward) @ yq(-side*lift))

    def world(self):
        a=self.actor
        def vector(attr):
            return [c.evaluate(self.frame) for c in a.lookup[attr]] if attr in a.lookup else getattr(a.rig,attr)
        return Vector(vector('location')), Quaternion(vector('rotation_quaternion')).normalized()

    def watch(self, target, window, *, cant=0., nod=0., gaze=.82, offset=(0,0,0), lag=0.):
        """Aim the neck in chest space. The eyes lead, then fix the actual mark."""
        f=self.frame
        a,b,c,d=window
        w=arc(f,a,b,c,d)
        ahead=arc(f,a-2.5,min(a+2.1,b),c-.5,max(c+.6,d-3.))
        if max(w,ahead)<.00001:
            return
        loc,rot=self.world()
        mark=self.actor.cast.at(target,f-lag) + Vector(offset)
        # A conversational eyeline wanders from eye to eye, with an
        # occasional short glance to a speaking mouth.
        if isinstance(target,int) and (mark-loc).length<3.25:
            u=.27*(f-a)+target
            along=(mark-loc).cross(Vector((0,0,1))).normalized()
            mark+=along*(.017*math.tanh(3.8*math.sin(.61*u)))
            mark.z-=.038*pulse(f,b+7.+target%9,4.4)
        local=rot.inverted() @ (mark-loc)
        ray=self.absolute('Chest').inverted() @ (local-self.pos('Head'))
        az=math.degrees(math.atan2(ray.x,-ray.y))
        el=math.degrees(math.atan2(ray.z,math.hypot(ray.x,ray.y)))
        self.turn(az*gaze, el*.828+nod, cant, w)
        # Separate origins give a subtle degree of convergence when talking
        # at close quarters. Never force an extreme eye rotation.
        head=self.absolute('Head').inverted()
        for name in EYES:
            aim=head @ (local-self.pos(name))
            h=math.degrees(math.atan2(aim.x,-aim.y))
            v=math.degrees(math.atan2(aim.z,math.hypot(aim.x,aim.y)))
            eye=zq(clamp(h,-20.,20.)) @ xq(-clamp(v,-14.,14.))
            self.blend(name,eye,max(w,ahead))

    def lids(self, *beats, squint=0.):
        # Do not add a second blink when there already is one nearby.
        f=self.frame
        chan=self.actor.channel('Lids upper')
        close=squint
        for hit in beats:
            if hit-2.2<=f<=hit+4.3:
                if any(chan.get(hit+v).x>.12 for v in (-5,-3,-1,1,3,5)):
                    continue
                close=max(close,arc(f,hit-2.,hit,hit+.81,hit+3.89))
        for name,angle in zip(LIDS,(24.7,-8.9)):
            if close>.0001 and abs(self.local(name).x)<abs(xq(angle*close).x):
                self.blend(name,xq(angle*close),1.)

    def soften(self, window):
        # Suppress a second scripted blink which falls within a few frames
        # of the original spontaneous closure.
        for name in LIDS:
            self.blend(name, xq(0.), arc(self.frame, *window))

    def speak(self, window, beats, gap=.6):
        # Spacing and changing vowel lengths matter more than regular beats.
        f=self.frame
        opening=gap+sum(a*pulse(f,c,w) for c,a,w in beats)
        self.blend('Jaw',xq(opening),arc(f,*window))

    def arm(self, side, point, *, pole, spin=0., flex=0., bend=0., hold=None,
            roll=1.):
        """Two-bone reach. The upper arm determines the elbow plane and the
        forearm shares a fraction of pronation. A rail fixes the hand's world
        orientation independently from the moving shoulder.
        """
        names,l1,l2,U,F,H=self.actor.arms[side]
        collar,upper,fore,hand=names
        start=self.pos(upper)
        dest=Vector(point)-start
        axis=dest.normalized()
        preferred=Vector((side*pole[0],pole[1],pole[2]))
        out=(preferred-axis*preferred.dot(axis)).normalized()
        reach=clamp(dest.length,abs(l1-l2)+.001,l1+l2-.001)
        along=(reach*reach+l1*l1-l2*l2)/(2*reach)
        u=axis*along+out*math.sqrt(max(0.,l1*l1-along*along))
        v=axis*reach-u
        up=basis(u,v) @ U
        frame=basis(v,-u)
        elbow=frame @ zq(side*spin*.339) @ F
        palm=frame @ zq(side*spin) @ xq(-flex) @ yq(side*bend) @ H
        if hold is not None:
            palm=hold.slerp(palm,clamp(roll))
        self.blend(upper,self.absolute(collar).inverted() @ up,1.)
        self.blend(fore,up.inverted() @ elbow,1.)
        self.blend(hand,elbow.inverted() @ palm,1.)

    def grip(self, side, lift=0., *, gesture=None, release=0., roll=0.,
             pole=(.75,.29,-1.), spin=-58., flex=0., bend=0.):
        """Follow one fixed place on the pipe. Fingers clear the rail
        vertically before any twist or sideways movement of the forearm.
        """
        k=self.actor.k
        x,dy,dz,az,tilt,roll_bias=GRIPS[k,side]
        # The marks are offset along the bar. While the spectators are still
        # out of shot, have them shift one grip at a time, with the other held.
        if k in (610,620) and self.frame<974:
            src_x=(30.348 if k==610 else 31.129)+.214*side
            a=907 if side<0 else 941
            w=ease(self.frame,a,a+29)
            x=src_x+(x-src_x)*w
            lift+=.019*arc(self.frame,a-4,a+7,a+21,a+31)
            pole=tuple(u+(v-u)*w for u,v in zip((.75,.29,-1.),pole))
        y=49.792 if k<620 else 68.472
        loc,r=self.world()
        point=r.inverted() @ (Vector((x,y+dy,2.092+dz))-loc)
        point.z+=lift
        H=self.actor.arms[side][-1]
        hold=(r.inverted() @ zq(side*az) @ xq(tilt) @ yq(side*(7.+roll_bias))
              @ xq(-71.) @ zq(-side*67.) @ H)
        if gesture is not None:
            point=point.lerp(Vector(gesture),clamp(release))
        self.arm(side,point,pole=pole,hold=hold,spin=spin,flex=flex,bend=bend,
                 roll=roll)


class Actor:
    def __init__(self, rig, cast):
        self.cast = cast
        self.data = rig.data
        self.action = rig.animation_data.action
        assert self.action.users == 1, 'The performance must be single-user'
        self.rig = rig
        self.lookup = {}
        for fc in self.action.fcurves:
            self.lookup.setdefault(fc.data_path, []).append(fc)
        for cs in self.lookup.values():
            cs.sort(key=lambda fc: fc.array_index)
        self.channels = {}
        self.arms = {side:reach_basis(self.data, side) for side in (-1, 1)}

    def channel(self, name):
        if name not in self.channels:
            self.channels[name] = Channel(self.rig, name, self.lookup)
        return self.channels[name]

    def perform(self,k,action):
        # Subframes preserve a stable planted palm in the shutter interval.
        a,b=(1180,1392) if k<620 else (1040,1220)
        frames=np.r_[np.arange(901,a),np.arange(a,b,.5),np.arange(b,1442)].astype('f')
        poses=[]
        for f in frames:
            p=Pose(self,float(f))
            action(k,p)
            poses.append(p)
        changed=[]
        for name in sorted(set().union(*(p.authored.keys() for p in poses))):
            ch=self.channel(name)
            before=np.asarray([tuple(ch.sample(float(f))) for f in frames],dtype='f')
            after=before.copy()
            for j,p in enumerate(poses):
                if name in p.authored:
                    after[j]=ch.edited(p.frame,p.authored[name])
            delta=np.max(np.abs(after-before),axis=1)
            assert delta[0]<.00001,(k,name,delta[0])
            use=np.flatnonzero(delta>.000003)
            if not len(use):
                continue
            i=max(0,int(use[0])-1)
            j=min(len(frames)-1,int(use[-1])+1)
            after[i]=before[i]
            if j>use[-1]:
                after[j]=before[j]
            dots=(after[:-1]*after[1:]).sum(axis=1)
            assert abs(dots).min()>.89,(k,name,frames[abs(dots).argmin()],dots[abs(dots).argmin()])
            if dots.min()<0.:
                after[1:]*=np.cumprod(np.where(dots<0.,-1.,1.))[:,None]
                assert dots[i:j].size and (after[j]@before[j]>0. or j==len(frames)-1)
            for axis in range(4):
                fc=ch.curves[axis] if ch.curves else self.action.fcurves.new(ch.path,index=axis)
                splice(fc,frames[i:j+1],after[i:j+1,axis])
            changed.append(name)
        self.action.update_tag()
        self.rig.update_tag()
        return changed


def splice(fc,frames,values):
    """Keep the original key times and values outside the performance."""
    old=np.empty((len(fc.keyframe_points),2),'f')
    fc.keyframe_points.foreach_get('co',old.ravel())
    patch=np.stack((frames,values),axis=1).astype('f')
    seq=np.vstack((old[old[:,0]<frames[0]-.001],patch,old[old[:,0]>frames[-1]+.001]))
    points=fc.keyframe_points
    points.clear()
    points.add(len(seq))
    points.foreach_set('co',seq.ravel())
    linear=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    points.foreach_set('interpolation',np.full(len(seq),linear,dtype='i'))
    fc.update()


def expression(a):
    # Match the three secondary facial responses in the existing portrait
    # nodes. The static facial profile and all vector fields are untouched.
    frames=np.arange(1027,1412,dtype='f')
    def degrees(name):
        ch=a.channel(name)
        return np.array([ch.get(float(f)).to_euler().x/DEG for f in frames])
    def smooth(v):
        u=np.clip(v,0.,1.)
        return u*u*(3.-2.*u)
    jaw=degrees('Jaw')
    tilt=-.5*(degrees('Eye.L')+degrees('Eye.R'))
    shut=smooth(degrees('Lids upper')/24.7)
    speech=smooth((jaw-.023)/5.)
    diction=.67*speech+.33*np.roll(speech,1)
    phase=frames.astype(float)*.59+a.k*42.8
    vowels=.587*np.cos(phase)+.36*np.sin(phase*.589)+.45*np.cos(phase*1.684)
    lips=.576*diction*vowels+.373*(np.roll(speech,1)-np.roll(speech,-1))+.061*np.sin(phase*.413)
    return {'Diction':diction,'Eyelids':(1.-shut)*np.clip(tilt/10.,-1.,1.),'Lip round':lips}


def sync(k,before,after):
    group=bpy.data.node_groups['Portrait modeling • '+str(k)]
    action=group.animation_data.action
    frames=np.arange(1027,1412,dtype='f')
    # Both existing close-up portraits are at full strength in this interval.
    for label,new in after.items():
        socket=next(n.outputs[0] for n in group.nodes if n.type=='VALUE' and n.label==label)
        path=socket.path_from_id('default_value')
        fc=next(c for c in action.fcurves if c.data_path==path)
        use=np.flatnonzero(abs(new-before[label])>.00001)
        if not len(use):
            continue
        i=int(use[0])-1
        j=int(use[-1])+1
        assert i>=0 and j<len(frames)
        new[i]=fc.evaluate(float(frames[i]))
        new[j]=fc.evaluate(float(frames[j]))
        splice(fc,frames[i:j+1],new[i:j+1])
    group.update_tag()
    action.update_tag()


# Separate reaches and wrist cants, measured to the facets of the existing
# 54 mm handrail. Positive side is anatomical left.
GRIPS={
    (610, 1):(30.493,.031,.07362, 7.,0.,0.),
    (610,-1):(30.067,.034,.07724, 4.,3.,-4.),
    (611, 1):(31.616,.033,.07417, 2.,0.,-1.),
    (620, 1):(31.406,.037,.07691, 8.,2.,-3.),
    (620,-1):(30.957,.035,.07404, 1.,0.,1.),
}


class Ensemble:
    def __init__(self,sc,roles):
        perf=ROOT/'geometry'/'perf'
        records=json.loads((perf/'planks.json').read_text())['people']
        self.cast={}
        for m in records:
            k=m['seed']
            if k in roles:
                a=Actor(sc.objects[m['name']].parent,self)
                a.k=k
                self.cast[k]=a
        assert self.cast.keys()==roles.keys()
        self.marks={}
        # Follow each actual rider. Short binocular pursuit lags are specific
        # to the spectator. When a rider dives, keep watching the waterline.
        for name,file,idx in (('warm','featured',2),('south','action',8)):
            with np.load(perf/(file+'_touch.npz')) as tracks:
                samples=tracks['p'][idx,:,1].copy()
            samples[:,2]=np.maximum(.06,samples[:,2])
            smooth=np.pad(samples,((2,2),(0,0)),mode='edge')
            samples=sum(w*smooth[j:j+len(samples)] for j,w in enumerate((1,3,5,3,1)))/13.
            self.marks[name]=(1,1,[Vector(v) for v in samples])
        for k,a in self.cast.items():
            self.place(k,a)
        for k in (611,610,621,620):
            self.place(k,self.cast[k],roles[k])

    def place(self,k,a,action=None):
        eyes=[]
        hand=[]
        start,end=(1143,1412) if k<620 else (1001,1260)
        for f in range(start,end+2,2):
            p=Pose(a,f)
            if action is not None:
                action(k,p)
            loc,r=p.world()
            eyes.append(loc+r@((p.pos('Eye.L')+p.pos('Eye.R'))*.5))
            if k==611:
                hand.append(loc+r@p.pos('Hand.R'))
        self.marks[k]=(start,2,eyes)
        if hand:
            self.marks['hand']=(start,2,hand)

    def at(self,target,f):
        if isinstance(target,tuple):
            return Vector(target)
        start,step,ref=self.marks[target]
        u=clamp((f-start)/step,0.,len(ref)-1.001)
        i=int(u)
        return ref[i].lerp(ref[i+1],u-i)


def leaning(k,p):
    """By the 75 degree sign. Finish a remark and take the rail in both hands."""
    f=p.frame
    ready=ease(f,914,970)
    ask=arc(f,1028,1057,1080,1105)
    over=arc(f,1081,1107,1123,1147)
    dive=arc(f,1116,1136,1138,1160)
    recoil=pulse(f,1148.2,5.3)
    answer=arc(f,1156,1180,1196,1231)
    accent=pulse(f,1073.8,4.6)+.62*pulse(f,1082.2,3.6)
    p.body(14.5*ask-13.2*over+9.7*dive+9.2*answer,
           1.4*ready-4.7*ask+5.4*over+8.4*dive-5.6*recoil-4.7*answer,
           3.3*ask-3.9*over+6.5*dive-1.5*recoil+3.4*answer)
    p.watch(621,(1032,1057,1082,1117),cant=-4.4,nod=-5.*accent+2.6*pulse(f,1067,4.8))
    p.watch('warm',(1085,1118,1152,1179),lag=1.8,cant=2.1*over-3.8*dive,nod=4.2*recoil)
    p.watch(621,(1158,1182,1197,1229),cant=5.4,nod=3.9*pulse(f,1183.2,5.7))
    p.lids(1093.,1146.,squint=.11*over+.23*recoil)
    p.soften((1151,1154,1158,1162))
    p.speak((1053,1064,1083,1092),((1066.6,3.4,3.2),(1073.3,6.5,3.3),(1081.,4.3,3.4)),gap=.71)
    p.speak((1130,1146,1196,1211),((1147.2,6.9,3.9),(1155.2,4.3,4.6),
            (1173.5,3.1,3.3),(1179.6,6.4,2.4),(1187.8,4.7,3.3)),gap=.54)
    if f<902:
        return
    p.shrug(-1,-2.2*ask+2.2*over+2.6*dive+5.5*recoil,4.3*ask-1.6*over)
    p.grip(-1,pole=(1.13-.18*over,.44+.34*ask+.28*over-.14*dive,-.87))
    # Before he puts his hand back, clear the curved top of the rail and
    # rotate the palm to address the taller man beside him.
    lift=arc(f,1032,1044,1097,1108)
    free=arc(f,1037,1055,1080,1101)
    twist=arc(f,1038,1058,1077,1103)
    hand=(.367+.047*accent,-.241-.043*accent,.264+.056*accent)
    p.shrug(1,4.5*free+3.4*accent-1.7*over+3.1*recoil,4.1*free+2.3*over)
    p.grip(1,.077*lift,gesture=hand,release=free,roll=twist,
           pole=(.89-.38*free,.32+.25*dive,-1.),
           spin=-58.+(146.+10.*accent)*twist,flex=15.+3.5*accent,bend=-11.)


def companion(k,p):
    """A quiet answer, a gesture at the approaching splash, then a laugh."""
    f=p.frame
    listen=arc(f,1037,1060,1075,1096)
    point=arc(f,1087,1109,1122,1140)
    lean=arc(f,1110,1132,1137,1152)
    flinch=pulse(f,1144.6,4.5)
    grin=arc(f,1146,1166,1181,1203)
    laugh=pulse(f,1159.9,3.4)+.75*pulse(f,1166.6,3.2)
    p.body(-12.4*listen-5.2*point+13.9*lean-10.2*grin,
           -3.5*listen+7.1*point+12.8*lean-5.7*flinch-3.4*grin+2.8*laugh,
           -6.2*listen+2.1*point-4.7*lean+4.1*flinch-3.9*grin)
    p.watch(620,(1031,1058,1080,1103),cant=4.2,nod=-7.4*pulse(f,1073.3,4.4))
    p.watch('warm',(1080,1103,1144,1174),lag=2.9,cant=-5.1+8.6*lean,nod=4.1*flinch)
    p.watch(620,(1145,1169,1188,1211),cant=-4.7,nod=5.8*laugh)
    p.lids(1085.,1143.,squint=.17*lean+.31*laugh)
    p.soften((1155,1157,1162,1166))
    p.speak((1069,1075,1093,1101),((1076.,4.5,2.6),(1082.8,3.5,3.4),(1089.,5.3,2.6)),gap=.58)
    p.speak((1127,1144,1194,1219),((1145.4,4.,4.2),(1153.1,3.6,3.1),
            (1159.8,7.7,3.1),(1166.9,6.1,3.3),(1173.8,2.,3.9)),gap=.45)
    if f<902:
        return
    # Keep the elbow of the resting arm bent. Move the opposite wrist
    # out past the side of his shorts before turning the palm upward.
    wind=arc(f,1053,1084,1169,1214)
    raised=arc(f,1083,1116,1157,1191)
    beat=pulse(f,1119.3,5.1)
    p.shrug(1,-1.9*listen+3.5*flinch+2.5*laugh,-2.1*grin)
    # First separate the hands behind his back. Give the fingertips
    # enough clearance to pass round the waist on their different paths.
    open_l=ease(f,914,954)
    open_r=ease(f,905,942)
    front_l=ease(f,947,979)
    front_r=ease(f,933,971)
    hip=ease(f,974,1012)
    loose=ease(f,968,1005)
    pelvis=p.absolute('Pelvis')
    palm=pelvis @ zq(-44.) @ xq(-24.) @ yq(-28.5) @ p.actor.arms[1][-1]
    left=Vector((.113+.233*open_l,.226-.056*open_l-.252*front_l,
                 .089+.035*open_l+.016*front_l))
    left=left.lerp(pelvis @ Vector((.241,-.083,.140)),hip)
    p.arm(1,left,pole=(1.+.12*open_l,.13+.89*front_l,-1.+.81*front_l),
          spin=18.-11.*front_l,flex=9.-21.*front_l,bend=-15.*front_l,hold=palm,roll=1.-hip)
    sweep=arc(f,1118,1139,1146,1167)
    x=-.289-.028*wind+.014*raised+.037*flinch+.105*sweep
    y=-.058-.046*wind-.192*raised-.024*beat+.079*flinch-.046*sweep
    z=.044+.068*wind+.116*raised+.046*beat+.098*flinch+.058*sweep+.013*laugh
    right=Vector((-.107-.237*open_r,.162-.025*open_r-.196*front_r,
                  .048+.041*open_r-.034*front_r))
    right=right.lerp(Vector((x,y,z)),loose)
    p.shrug(-1,2.*wind+1.4*raised+6.4*flinch,3.6*wind+4.6*raised)
    p.arm(-1,right,pole=(1.-.09*front_r-.47*raised,.13+.58*front_r-.49*raised,
                         -1.+.61*front_r-.67*raised),
          spin=18.+5.*front_r-7.*wind+39.*raised+16.*flinch-18.*sweep,
          flex=9.-22.*front_r+9.*wind+19.*raised+5.*beat,
          bend=-19.*front_r+13.*wind-7.*raised+8.*flinch)


def listener(k,p):
    """The closer pair. Carry the weight on alternate arms and follow a glance."""
    f=p.frame
    ready=ease(f,917,970)
    down=arc(f,1168,1198,1211,1237)
    listen=arc(f,1204,1234,1252,1284)
    look=arc(f,1248,1279,1314,1338)
    plunge=arc(f,1308,1331,1335,1353)
    startle=pulse(f,1340.5,5.5)
    answer=arc(f,1344,1369,1386,1409)
    nod=pulse(f,1241.4,4.5)
    p.body(15.2*listen-9.8*look+6.8*plunge+11.3*answer,
           6.4*ready+6.1*down-3.3*listen+1.9*nod+2.6*look+3.9*plunge-5.7*startle-2.6*answer,
           -5.*down+3.8*listen-5.7*look+3.5*plunge+3.7*answer)
    p.watch((31.32,46.9,.06),(1164,1198,1203,1231),cant=-4.3)
    p.watch(611,(1200,1231,1247,1276),cant=3.1,nod=-5.8*nod+3.8*pulse(f,1233.5,4.5))
    p.watch('hand',(1241,1253,1256,1279),cant=-2.2,offset=(-.057,-.06,.026))
    p.watch('south',(1248,1289,1348,1373),lag=2.55,cant=-3.4+7.1*plunge,nod=4.2*startle)
    p.watch(611,(1349,1374,1385,1408),cant=-5.1,nod=-5.6*pulse(f,1380.,4.6))
    p.lids(1259.,1339.,squint=.13*down+.12*look)
    p.speak((1223,1234,1250,1258),((1236.,3.5,3.2),(1242.,2.3,2.6),(1248.,4.,2.2)),gap=.64)
    p.speak((1330,1342,1388,1398),((1340.,6.6,4.),(1361.7,3.6,2.6),
            (1367.2,5.2,2.),(1372.5,3.8,3.2),(1380.,4.1,3.6)),gap=.63)
    if f<902:
        return
    p.shrug(1,-2.2*listen+1.9*look+4.2*startle-2.1*plunge,5.3*listen+1.7*look)
    p.shrug(-1,-.8*down+1.3*listen-2.8*look+2.2*plunge+4.1*startle,4.1*look+2.1*down)
    p.grip(1,pole=(1.1-.21*plunge,.44+.52*listen+.35*plunge,-.89))
    p.grip(-1,pole=(.57,.88-.46*listen,-.93))


def caller(k,p):
    """One hand remains on the bar. The other directs attention up the slide."""
    f=p.frame
    ready=ease(f,913,962)
    talk=arc(f,1169,1198,1233,1256)
    indicate=arc(f,1226,1246,1262,1284)
    turn=arc(f,1241,1265,1307,1335)
    lean=arc(f,1310,1334,1337,1358)
    flinch=pulse(f,1343.5,5.1)
    after=arc(f,1351,1379,1391,1407)
    pitch=pulse(f,1219.7,5.)
    p.body(-8.9*talk+3.7*indicate+8.1*turn+20.3*lean-12.6*after,
           5.2*ready+4.2*talk-5.6*indicate+3.8*turn+6.5*lean-5.3*flinch,
           3.5*talk+3.1*indicate-4.9*turn+2.3*lean-4.6*after)
    p.watch(610,(1168,1199,1243,1264),cant=5.7,nod=-5.5*pitch+3.2*pulse(f,1227.9,4.9))
    p.watch('south',(1243,1266,1350,1379),lag=1.2,cant=-3.2+7.*lean,nod=5.7*flinch)
    p.watch(610,(1356,1378,1391,1406),cant=-5.,nod=-5.*pulse(f,1389.,5.1))
    p.lids(1211.,1342.,squint=.1*talk+.16*turn+.12*lean)
    p.soften((1263,1266,1269,1272))
    p.speak((1192,1206,1248,1263),((1207.,3.8,3.),(1214.3,5.2,2.9),
            (1220.3,6.7,3.1),(1226.7,4.3,2.5),(1235.,3.1,2.6),
            (1242.7,5.9,3.3),(1251.1,3.6,3.)),gap=.76)
    p.speak((1329,1340,1381,1397),((1343.5,6.5,3.2),(1349.7,3.7,3.7),
            (1355.9,5.4,2.8),(1374.,2.4,3.6)),gap=.56)
    if f<902:
        return
    # Open the two elbows separately and bring the near wrist over
    # the handrail before the spectators enter the frame.
    open_out=ease(f,903,922)
    entry=arc(f,923,944,972,992)
    grip=ease(f,945,977)
    p.shrug(1,2.2*talk-2.4*lean+3.3*flinch,2.9*turn+4.9*lean)
    prepare=(.276+.011*open_out,-.013-.056*open_out,-.040+.05*open_out+.196*ready)
    p.grip(1,.095*entry,gesture=prepare,release=1.-grip,roll=1.-grip,
           pole=(.18+.57*open_out,.94-.11*open_out-.2*ready,-.06-.2*open_out-.74*ready),
           spin=3.+20.*open_out-40.*ready-41.*grip,flex=-4.-9.*open_out+13.*ready,
           bend=-10.-8.*open_out+18.*ready)
    # A short movement off the hip builds into a wider directional gesture.
    open_hand=arc(f,1203,1226,1260,1296)
    accent=pulse(f,1220.,4.7)+.83*pulse(f,1248.2,4.7)
    sweep=arc(f,1228,1251,1257,1283)
    rise=arc(f,1310,1334,1347,1382)
    out=.011*open_hand+.081*sweep+.013*accent
    x=-.225-.024*open_out-out+.013*rise
    y=-.111-.015*open_out-.126*open_hand-.123*sweep-.035*accent-.126*rise
    z=.125+.010*open_out+.116*open_hand+.108*sweep+.045*accent+.096*rise+.064*flinch
    p.shrug(-1,2.4*open_hand+2.8*sweep+3.7*flinch,4.8*open_hand+8.5*sweep+5.1*rise)
    pole=(1.+.02*open_out-.985*sweep,1.28-.11*open_out-.74*open_hand-.18*sweep-.38*rise,
          -.13*open_out-.87*open_hand-.62*rise)
    p.arm(-1,(x,y,z),pole=pole,spin=5.+2.*open_out+39.*open_hand-85.*sweep+28.*rise,
          flex=-27.+6.*open_out+33.3*open_hand-3.4*sweep+31.*rise,
          bend=-10.*(1.-open_out)-5.2*accent-6.5*sweep-8.*rise)


def apply(sc):
    """Bake four performances on the current in-memory SUNRISE scene."""
    roles={610:listener,611:caller,620:leaning,621:companion}
    group=Ensemble(sc,roles)
    changes={}
    for k,fn in roles.items():
        a=group.cast[k]
        portrait='Portrait modeling • '+str(k) in bpy.data.node_groups
        if portrait:
            before=expression(a)
        changes[k]=a.perform(k,fn)
        if portrait:
            current=Actor(a.rig,group)
            current.k=k
            sync(k,before,expression(current))
    print('Rail spectators',len(changes),'actors',sum(map(len,changes.values())),
          'animated bones',flush=True)
    return changes
