"""A conversation at the clock. Run apply(scene) once on PEARL.

The blocking, props, face profiles and the motion outside frames 820 to 1060
are retained. The ordinals here are source cast IDs. Positions are metres in
the actor's frame and angles are degrees.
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
    return names, u.length, f.length, F, H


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

    def source_pose(self):
        return Pose(self.actor, self.frame)

    def world(self):
        a=self.actor
        def vector(attr):
            return [c.evaluate(self.frame) for c in a.lookup[attr]] if attr in a.lookup else getattr(a.rig,attr)
        return Vector(vector('location')), Quaternion(vector('rotation_quaternion')).normalized()

    def watch(self, target, window, *, cant=0., nod=0., gaze=.82, offset=(0,0,0)):
        """Aim the neck in chest space. The eyes lead, then fix the actual mark."""
        f=self.frame
        a,b,c,d=window
        w=arc(f,a,b,c,d)
        ahead=arc(f,a-2.5,min(a+2.1,b),c-.5,max(c+.6,d-3.))
        if max(w,ahead)<.00001:
            return
        loc,rot=self.world()
        mark=self.actor.cast.at(target,f) + Vector(offset)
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
        self.turn(az*gaze, el*.796+nod, cant, w)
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

    def wrist(self, side, point, motion=0., *, pole=(.83,.36,-1.),
              spin=0., flex=0., bend=0., orient=None, room=0., rotate=None):
        """Solve the elbow in the current chest pose, then orient the hand.

        At zero motion the wrist tracks the fixed contact point exactly,
        independently of the bend of the arm. Use the same solution on the
        way back to the rail so the heel of the palm arrives before the arm
        takes weight again.
        """
        src=self.source_pose()
        names,l1,l2,F,H=self.actor.arms[side]
        clav,upper,fore,hand=names
        shoulder=self.pos(upper)
        dest=Vector(point)-shoulder
        axis=dest.normalized()
        bias=src.pos(fore)-shoulder+Vector((side*room,0.,0.))
        preferred=Vector((side*pole[0],pole[1],pole[2]))
        # Interpolate the projected bending directions, keeping elbow
        # placement independent of both arm length and forearm twist.
        out0=(bias-axis*bias.dot(axis)).normalized()
        out1=(preferred-axis*preferred.dot(axis)).normalized()
        out=out0.lerp(out1,clamp(motion)).normalized()
        reach=clamp(dest.length,abs(l1-l2)+.001,l1+l2-.001)
        along=(reach*reach+l1*l1-l2*l2)/(2*reach)
        u=axis*along+out*math.sqrt(max(0.,l1*l1-along*along))
        v=axis*reach-u
        u0=src.pos(fore)-src.pos(upper)
        v0=src.pos(hand)-src.pos(fore)
        up=basis(u,v) @ basis(u0,v0).inverted() @ src.absolute(upper)
        frame=basis(v,-u)
        fore0=frame @ basis(v0,-u0).inverted() @ src.absolute(fore)
        fore1=frame @ zq(side*spin*.339) @ F
        hand0=src.absolute(hand)
        if rotate is not None:
            hand0=rotate @ hand0
        hand1=frame @ zq(side*spin) @ xq(-flex) @ yq(side*bend) @ H
        roll=clamp(motion if orient is None else orient)
        new_f=fore0.slerp(fore1,roll)
        new_h=hand0.slerp(hand1,roll)
        self.authored[upper]=self.absolute(clav).inverted() @ up
        self.authored[fore]=up.inverted() @ new_f
        self.authored[hand]=new_f.inverted() @ new_h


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
        frames=np.r_[np.arange(819,875),np.arange(875,1008,.5),np.arange(1008,1062)].astype('f')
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
            assert max(delta[0],delta[-1])<.00002,(k,name,delta[0],delta[-1])
            use=np.flatnonzero(delta>.000003)
            if not len(use):
                continue
            i=max(0,int(use[0])-1)
            j=min(len(frames)-1,int(use[-1])+1)
            after[i]=before[i]
            after[j]=before[j]
            dots=(after[:-1]*after[1:]).sum(axis=1)
            assert dots.min()>.86,(k,name,frames[dots.argmin()],dots.min())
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
    frames=np.arange(819,1062,dtype='f')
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
    frames=np.arange(819,1062,dtype='f')
    # The source portrait weights have reached unity by frame 814. Their
    # closing fade starts after 1084, outside this interval.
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


class Ensemble:
    def __init__(self,sc,roles):
        people=json.loads((ROOT/'geometry'/'perf'/'north.json').read_text())['people']
        self.cast={}
        for m in people:
            k=m['seed']
            if k in roles:
                a=Actor(sc.objects[m['name']].parent,self)
                a.k=k
                self.cast[k]=a
        assert self.cast.keys()==roles.keys()
        self.marks={}
        for k,a in self.cast.items():
            self.place(k,a)
        # The interlocutors follow the new placement of the face and the
        # raised hand. Rehearse them in the order each line is delivered.
        for k in (134,136,135,137,138):
            self.place(k,self.cast[k],roles[k])

    def place(self,k,a,action=None):
        eyes=[]
        hands=[]
        for f in range(819,1062,2):
            p=Pose(a,f)
            if action is not None:
                action(k,p)
            loc,rot=p.world()
            eyes.append(loc+rot@((p.pos('Eye.L')+p.pos('Eye.R'))*.5))
            if k==136:
                hands.append(loc+rot@p.pos('Hand.R'))
        self.marks[k]=eyes
        if hands:
            self.marks['gesture']=hands

    def at(self,target,f):
        if isinstance(target,tuple):
            return Vector(target)
        ref=self.marks[target]
        v=clamp((f-819)/2.,0,len(ref)-1.001)
        i=int(v)
        return ref[i].lerp(ref[i+1],v-i)


def woman(k,p):
    """The lady in pink finishes a sentence and holds for a reply."""
    f=p.frame
    breath=arc(f,857,879,889,909)
    line=arc(f,881,905,923,948)
    settle=arc(f,918,940,949,978)
    first=pulse(f,910.7,4.7)
    last=pulse(f,922.5,4.1)
    p.body(-4.6*breath+7.8*line+2.3*settle,
           -2.6*breath+5.9*line-3.8*settle+1.4*first,4.4*line-3.7*settle)
    p.watch(135,(855,886,925,956),cant=-4.2+6.3*settle,
            nod=-6.1*first+3.1*pulse(f,918,3.9)-4.4*last)
    p.watch('gesture',(919,938,944,967),cant=4.2)
    p.soften((897,900,905,908))
    p.lids(squint=.105*line)
    p.speak((891,900,931,945),((900.2,3.8,2.7),(905.3,2.5,1.9),(911.,6.4,3.1),
             (917.4,3.3,2.4),(923.1,5.7,2.8),(930.2,3.1,2.9)),gap=.71)
    # Preserve her original lift and the hinge of the elbow. Vary the height
    # and the openness of each beat, with a short pause before she lowers it.
    w=arc(f,828,855,1015,1048)
    up=arc(f,895,909,919,939)
    flick=arc(f,907,916,923,937)
    drop=arc(f,919,932,935,950)
    p.shrug(1,2.1*up+3.6*first,3.4*last)
    p.add('Upper arm.R',yq(6.1*w+1.9*line) @ xq(-3.2*w+3.*settle))
    p.add('Upper arm.L',yq(-5.7*w+4.3*up) @ xq(-3.8*w-8.1*up-4.8*last+5.8*drop))
    p.add('Forearm.L',xq(-15.8*up-9.7*first+5.1*last+8.8*settle+16.2*drop) @ zq(8.6*flick))
    p.add('Hand.L',zq(-7.1*up+13.3*flick+21.2*drop) @ xq(-7.4*first+8.1*last))


def carnation(k,p):
    """The man in the boater listens, nods once, then follows the new voice."""
    f=p.frame
    w=arc(f,828,858,1018,1051)
    listen=arc(f,862,896,913,937)
    look=arc(f,916,944,954,988)
    meet=arc(f,928,945,956,986)
    nod=pulse(f,915.4,4.4)
    yaw=-6.8*listen+17.1*look+10.6*meet
    lean=4.9*listen+2.4*nod-3.3*look+2.3*meet
    cant=-3.1*listen+3.1*look
    p.body(yaw,lean,cant)
    p.shrug(-1,-2.5*listen-2.7*meet,2.3*meet)
    p.watch(134,(846,882,913,948),cant=4.4,nod=-9.*nod+2.2*pulse(f,921.8,3.1))
    p.watch('gesture',(913,940,942,962),cant=-3.3,offset=(0,-.081,.062),
            nod=3.2*pulse(f,939.,4.1))
    p.watch(136,(933,947,954,982),cant=-2.2,nod=-6.9*pulse(f,946.8,7.7))
    p.soften((909,912,916,919))
    p.lids(885,squint=.084*listen)
    p.speak((900,908,916,927),((910.4,2.8,3.1),(916.,1.9,2.5)),gap=.41)
    # Rest the two hands together behind his back without interleaving the fingers.
    if w:
        old=p.source_pose()
        for s,name in ((1,'Hand.L'),(-1,'Hand.R')):
            local=old.pos(name)+Vector((.003*s*w,(.034*s+.022)*w+.019*meet,.018*s*w))
            swing=zq(.86*yaw)
            local=swing @ local + Vector((.002*cant,-.0019*lean,.002*nod))
            p.wrist(s,local,room=.054*w+(.102 if s<0 else .024)*meet,rotate=swing)


def gentleman(k,p):
    """Keep the left palm planted. Speak with the other and settle back."""
    f=p.frame
    if f<820 or f>1060:
        return
    observe=arc(f,851,877,897,916)
    turn=arc(f,894,920,939,966)
    lean=arc(f,937,959,981,1007)
    beat=pulse(f,928.8,4.2)+.61*pulse(f,939.1,3.7)
    recoil=pulse(f,946.,6.1)
    p.body(3.5*observe-20.9*turn-6.8*lean,-6.7*turn+3.2*observe+3.9*lean+1.8*beat,
           -2.4*observe+4.3*turn-3.1*lean)
    p.watch((28.4,71.,.1),(867,881,892,914),cant=3.7)
    p.watch(134,(893,918,939,963),cant=-4.1+3.2*beat,
            nod=3.8*pulse(f,920.,4.4)-4.8*beat+3.5*recoil,gaze=.695)
    p.watch((18.8,65.6,.12),(941,962,981,1011),cant=4.8)
    p.soften((916,919,924,927))
    p.lids(881,squint=.126*turn+.112*lean)
    p.speak((912,919,942,953),((920.,3.4,3.2),(927.8,6.1,3.),
            (933.2,2.6,2.1),(939.1,4.3,3.1),(944.8,2.4,2.8)),gap=.74)
    src=p.source_pose()
    # The source hand mesh already has the fingers bent over the edge.
    # Set the cuff back from the wood and keep the pads on the top bevel.
    left=src.pos('Hand.L')+Vector((0.,-.011,.0032))
    right=src.pos('Hand.R')+Vector((0.,-.011,.0032))
    p.shrug(1,-1.6*turn+.9*lean,2.4*turn)
    p.wrist(1,left,rotate=xq(3.))
    # First clear the outer lip vertically. Unroll the wrist only after the
    # fingertips are clear. Reverse this sequence to take weight again.
    motion=arc(f,908,924,942,961)
    lift=arc(f,902,913,956,968)
    roll=arc(f,905,927,941,961)
    withdraw=arc(f,938,950,954,962)
    wrist=Vector((-.376-.059*beat+.078*withdraw,-.378-.037*beat+.055*withdraw,
                   .341+.042*beat-.060*withdraw+.009*recoil))
    position=right.lerp(wrist,motion)
    position.z+=.081*lift*(1.-motion)
    p.shrug(-1,2.2*lift+2.6*motion+2.8*beat,4.6*motion+3.3*beat)
    p.wrist(-1,position,motion,pole=(.07,.37,-1.),
            spin=105.+15.2*beat,flex=11.1+3.8*beat,bend=-27.4+2.2*beat,
            orient=roll,rotate=xq(3.))


def seated(k,p):
    """One woman relays the remark. Her neighbor leans in and answers later."""
    f=p.frame
    w=arc(f,834,862,1014,1044)
    if k==137:
        heed=arc(f,887,910,926,951)
        tell=arc(f,930,954,975,1006)
        chuckle=pulse(f,968.1,3.5)+.66*pulse(f,975.,3.2)
        p.body(-10.3*heed+15.6*tell,3.2*heed+4.1*tell-4.7*chuckle,
               -3.2*heed+5.6*tell)
        p.watch(136,(881,911,923,965),cant=-3.7)
        p.watch(138,(930,966,981,1012),cant=5.2-3.1*chuckle,
                nod=-4.8*pulse(f,959.2,4.8)+5.*chuckle)
        p.lids(squint=.29*chuckle)
        p.speak((946,952,980,992),((954.8,3.3,3.),(961.4,4.9,3.2),
                (968.4,6.7,2.4),(975.1,4.8,2.5),(983.1,2.8,3.5)),gap=.83)
    else:
        down=arc(f,874,907,939,964)
        lean=arc(f,946,968,984,1014)
        nod=pulse(f,973.4,4.1)+.73*pulse(f,982.,3.7)
        p.body(4.8*down-9.7*lean,6.7*down-4.8*lean+3.4*nod,3.3*down-5.3*lean)
        p.watch((30.92,73.3,.12),(868,902,940,962),cant=-3.1)
        p.watch(137,(936,963,988,1017),cant=-5.3,nod=-7.7*nod)
        p.soften((984,988,993,997))
        p.lids(911,squint=.14*lean)
        p.speak((969,978,995,1004),((979.4,3.2,3.6),(987.8,4.5,3.1),
                (994.1,2.8,2.6)),gap=.6)
    if w:
        src=p.source_pose()
        for s,name in ((1,'Hand.L'),(-1,'Hand.R')):
            wrist=src.pos(name)+Vector((s*.019*w,-.014*w,.047*w))
            if k==137 and s==1:
                up=arc(f,934,959,975,1001)
                flick=arc(f,945,960,974,991)
                accent=pulse(f,965.,5.1)
                lift=Vector((.143+.027*accent,-.246-.038*accent,
                             .446+.032*accent+.016*chuckle))
                wrist=wrist.lerp(lift,up)
                p.shrug(s,5.8*up+3.2*chuckle,5.1*up)
                p.wrist(s,wrist,up,pole=(.84,.08,-1.),spin=-8.+12.4*accent,
                        flex=3.1,bend=-5.,orient=flick,room=.028*w)
            else:
                p.wrist(s,wrist,room=.022*w)


def apply(sc):
    """Bake the performances into the existing five single-user actions."""
    roles={134:woman,135:carnation,136:gentleman,137:seated,138:seated}
    group=Ensemble(sc,roles)
    changes={}
    for k,fn in roles.items():
        a=group.cast[k]
        before=expression(a)
        changes[k]=a.perform(k,fn)
        current=Actor(a.rig,group)
        current.k=k
        sync(k,before,expression(current))
    print('Clock gallery',len(changes),'actors',sum(map(len,changes.values())),
          'animated bones, with the existing portrait expression curves synchronized.',flush=True)
    return changes
