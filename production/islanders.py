"""The sundeck and the first plunge, frames 1 to 441 inclusive.

Run apply(scene) once on SEAFOAM. Only the individual armature actions change.
Motion is in the body's own axes, in metres, degrees and 24 fps frame numbers.
"""
import math
from pathlib import Path
import json

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

ROOT = Path(__file__).resolve().parent
FPS = 24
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
        self.t = (frame-1) / FPS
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

    def glance(self, yaw=0., up=0., cant=0.):
        # Preserve the existing moving eyeline, including any applause cues.
        self.add('Neck', zq(.44*yaw) @ xq(-.43*up) @ yq(.4*cant))
        self.add('Head', zq(.56*yaw) @ xq(-.57*up) @ yq(.6*cant))

    def jaw(self, extra):
        if extra > .001:
            self.add('Jaw', xq(extra))

    def body(self, yaw=0., lean=0., cant=0.):
        # Leave the pelvis and the whole leg chain in the original performance.
        for name, share in (('Lumbar', .19), ('Ribs', .44), ('Chest', .37)):
            self.add(name, zq(share*yaw) @ xq(share*lean) @ yq(share*cant))

    def free_arm(self, side, opening, forward, activity):
        # Bring the wrist forward of the hip during the lead and return.
        name = 'Upper arm.L' if side > 0 else 'Upper arm.R'
        self.add(name, xq(-forward*activity) @ yq(-side*opening*activity))

    def shrug(self, side, lift, forward=0.):
        self.add('Collar.L' if side > 0 else 'Collar.R',
                 zq(-side*forward) @ yq(-side*lift))

    def reach(self, side, wrist, weight, *, pole=(.83,.38,-1), lift=1.,
              protract=5., spin=-15., flex=-3., turn=0.):
        """Two-link IK, in the actor's coordinate system with the hip as origin."""
        if weight <= .00001:
            return
        names, l1, l2, U, F, H = self.actor.arms[side]
        clav, upper, fore, hand = names
        chest = self.absolute('Chest')
        new_collar = zq(-side*protract) @ yq(-side*lift)
        shoulder = self.pos(clav) + chest @ new_collar @ (self.actor.data.bones[upper].head_local -
                                                          self.actor.data.bones[clav].head_local)
        x, y, z = (v * self.actor.scale for v in wrist)
        d = Vector((x*side, y, z)) - shoulder
        axis = d.normalized()
        pole = Vector((pole[0]*side, pole[1], pole[2]))
        out = (pole - axis*axis.dot(pole)).normalized()
        dist = clamp(d.length, abs(l1 - l2) + .002, l1+l2-.002)
        along = (dist*dist + l1*l1 - l2*l2) / (2*dist)
        u = axis*along + out*math.sqrt(max(0., l1*l1-along*along))
        f = axis*dist - u
        fore_base = basis(f, -u)
        target_u = basis(u, f) @ U
        target_f = fore_base @ zq(side*spin*.339) @ F
        target_h = fore_base @ zq(side*spin) @ xq(-flex) @ yq(side*turn) @ H
        self.blend(clav, new_collar, weight)
        self.blend(upper, (chest @ new_collar).inverted() @ target_u, weight)
        self.blend(fore, target_u.inverted() @ target_f, weight)
        self.blend(hand, target_f.inverted() @ target_h, weight)


    def source_pose(self):
        return Pose(self.actor, self.frame)

    def world(self):
        a=self.actor
        def vector(attr):
            return [c.evaluate(self.frame) for c in a.lookup[attr]] if attr in a.lookup else getattr(a.rig,attr)
        return Vector(vector('location')), Quaternion(vector('rotation_quaternion')).normalized()

    def watch(self, target, window, *, delay=0., cant=0., nod=0., gaze=.82, offset=(0,0,0)):
        """Aim the neck in chest space. The eyes lead, then fix the actual mark."""
        f=self.frame
        a,b,c,d=window
        w=arc(f,a,b,c,d)
        ahead=arc(f,a-2.5,min(a+2.1,b),c-.5,max(c+.6,d-3.))
        if max(w,ahead)<.00001:
            return
        loc,rot=self.world()
        mark=self.actor.cast.at(target,f-delay) + Vector(offset)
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

    def say(self, *syllables):
        f=self.frame
        self.jaw(sum(a*pulse(f,t,width) for t,a,width in syllables))

    def weight(self, yaw=0., lean=0., cant=0., *, fixed=(), free=(), elbow_space=0.):
        """Shift the upper body's weight over the existing planted feet.

        Re-solve planted wrists on hips and thighs. Rotate loose arms back
        towards gravity as the shoulders move out of level.
        """
        if max(abs(yaw),abs(lean),abs(cant))<.00001 and not isinstance(fixed,dict):
            return
        old=self.source_pose()
        self.body(yaw,lean,cant)
        for s in fixed:
            names,l1,l2,U,F,H=self.actor.arms[s]
            clav,up,fore,hand=names
            sh=self.pos(up)
            dest=old.pos(hand)-sh
            if isinstance(fixed,dict):
                dest+=Vector(fixed[s])
            axis=dest.normalized()
            pole=old.pos(fore)-sh+Vector((s*elbow_space,0,0))
            out=(pole-axis*axis.dot(pole)).normalized()
            dist=clamp(dest.length,abs(l1-l2)+.00002,l1+l2-.00002)
            along=(dist*dist+l1*l1-l2*l2)/(2*dist)
            u=axis*along+out*math.sqrt(max(0.,l1*l1-along*along))
            v=axis*dist-u
            # Transport the old anatomical twist in the elbow's bending plane.
            u0=old.pos(fore)-old.pos(up)
            v0=old.pos(hand)-old.pos(fore)
            new_u=basis(u,v) @ basis(u0,v0).inverted() @ old.absolute(up)
            new_f=basis(v,-u) @ basis(v0,-u0).inverted() @ old.absolute(fore)
            self.authored[up]=self.absolute(clav).inverted() @ new_u
            self.authored[fore]=new_u.inverted() @ new_f
            self.authored[hand]=new_f.inverted() @ old.absolute(hand)
        for s in free:
            self.add('Upper arm.L' if s>0 else 'Upper arm.R',
                     yq(-.71*cant) @ xq(-.74*lean))

    def clear(self, s, opening, forward, w):
        """Clear the hip on the way to a hand gesture and on the return."""
        if abs(w)>.00001:
            self.free_arm(s,opening,forward,w)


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
        self.scale = self.data.bones['Head'].head_local.z / .632
        self.arms = {side:reach_basis(self.data, side) for side in (-1, 1)}

    def channel(self, name):
        if name not in self.channels:
            self.channels[name] = Channel(self.rig, name, self.lookup)
        return self.channels[name]

    def perform(self, seed, bounds, function):
        start, stop = bounds
        # Preserve any fractional performance keys, including claps and
        # the precise timing of a bather stepping off the ladder.
        frames = np.arange(start, stop+1, dtype='f')
        for name in ('Head','Hand.R','Hand.L','Chest'):
            cs = self.channel(name).curves
            if not cs:
                continue
            tmp = np.empty((len(cs[0].keyframe_points),2),dtype='f')
            cs[0].keyframe_points.foreach_get('co',tmp.ravel())
            frac = tmp[(tmp[:,0]>start)&(tmp[:,0]<stop),0]
            frames = np.unique(np.r_[frames,frac])
        frames = frames[np.r_[True,np.diff(frames)>.011]]
        poses = []
        for f in frames:
            p = Pose(self, float(f))
            function(seed, p)
            poses.append(p)
        touched = set().union(*(p.authored.keys() for p in poses))
        changed = []
        for name in sorted(touched):
            channel = self.channel(name)
            original = np.array([tuple(channel.sample(float(f))) for f in frames], dtype=np.float32)
            edited = original.copy()
            for j, pose in enumerate(poses):
                if name in pose.authored:
                    edited[j] = channel.edited(pose.frame, pose.authored[name])
            # Keep boundary samples verbatim. Preserve sparse runs on either side.
            delta = np.max(np.abs(edited - original), axis=1)
            if delta.max() < .000003:
                continue
            assert (start==1 or delta[0]<.00002) and delta[-1]<.00002, (seed,name,delta[0],delta[-1])
            ix = np.flatnonzero(delta > .000002)
            i, j = max(ix[0]-1, 0), min(ix[-1]+1, len(frames)-1)
            if frames[i] != 1 or delta[i] <= .000002:
                edited[i] = original[i]
            edited[j] = original[j]
            assert np.all((edited[1:]*edited[:-1]).sum(1) > .75), (seed, name, 'quaternion discontinuity')
            # Some nominally stationary channels have one long source ramp
            # extending across F442. Even tiny differences in interpolation
            # would propagate beyond the opening, so keep that channel intact.
            if not self.inherits(channel,frames[j]):
                continue
            self.replace(channel, frames[i:j+1], edited[i:j+1])
            changed.append(name)
        return changed

    @staticmethod
    def inherits(channel, end):
        for c in channel.curves:
            old=np.empty((len(c.keyframe_points),2),dtype='f')
            c.keyframe_points.foreach_get('co',old.ravel())
            ix=int(np.searchsorted(old[:,0],442.))
            if 0<ix<len(old) and old[ix,0]>442 and old[ix-1,0]<end-.001:
                if old[ix,1]!=old[ix-1,1]:
                    return False
        return True

    def replace(self, channel, frames, quats):
        # All the source keys are linear. Keep the original times and float values
        # outside the affected interval, including keys at fractional frames.
        interp = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
        for axis in range(4):
            rows = np.column_stack((frames, quats[:,axis])).astype('f')
            if channel.curves:
                c = channel.curves[axis]
                old = np.empty((len(c.keyframe_points),2), dtype='f')
                c.keyframe_points.foreach_get('co', old.ravel())
                rows = np.vstack((old[old[:,0] < frames[0]-.011], rows,
                                  old[old[:,0] > frames[-1]+.011]))
                c.keyframe_points.clear()
            else:
                c = self.action.fcurves.new(channel.path, index=axis)
            keys = c.keyframe_points
            keys.add(len(rows))
            keys.foreach_set('co', rows.ravel())
            keys.foreach_set('interpolation', np.full(len(rows), interp, dtype='i'))
            c.update()


class Rehearsal(Pose):
    """Solve just the upper spine and head to locate interested neighbors."""
    def weight(self,yaw=0.,lean=0.,cant=0.,**kwargs):
        self.body(yaw,lean,cant)

    def skip(self,*args,**kwargs):
        pass

    clear=reach=shrug=say=lids=jaw=skip


class Marks:
    """Fixed references for the three jumps and sampled partner eyelines."""
    def __init__(self, sc, events):
        perf=ROOT/'geometry'/'perf'
        self.actors={}
        self.targets={}
        for g in ('deck','sun','planks','longpool','southpool'):
            people=json.loads((perf/(g+'.json')).read_text())['people']
            for m in people:
                k=m['seed']
                if k in events:
                    self.actors[k]=Actor(sc.objects[m['name']].parent,self)
        assert self.actors.keys()==events.keys()
        for label,series,i in (('cove','action',0),('jump','action',1),('dive','featured',0)):
            with np.load(perf/(series+'_touch.npz')) as data:
                q=data['p'][i,:452,1,:].astype('f')
            q[:,2]=np.maximum(.12,q[:,2])
            # Briefly keep looking at the entry, even after he has slipped under.
            span=(1,2,3,3,2,1)
            pad=np.pad(q,((2,3),(0,0)),mode='edge')
            self.targets[label]=(1,[Vector(v) for v in sum(
                weight*pad[j:j+len(q)] for j,weight in enumerate(span))/sum(span)])
        # Use the original heads for a stable mark, independent of edit order.
        for k,a in self.actors.items():
            pts=[]
            for f in range(1,452,4):
                p=Pose(a,f)
                loc,rot=p.world()
                pts.append(loc + rot @ ((p.pos('Eye.L')+p.pos('Eye.R'))*.5))
            self.targets[k]=(4,pts)
        # A forward lean moves the eyes by several centimetres at talking
        # distance. Feed the leaned positions back to both partners together.
        leaned={}
        for k,a in self.actors.items():
            (start,stop),fn=events[k]
            pts=list(self.targets[k][1])
            for j in range(len(pts)):
                f=4*j+1
                if start<=f<=stop:
                    p=Rehearsal(a,f)
                    fn(k,p)
                    loc,rot=p.world()
                    pts[j]=loc + rot @ ((p.pos('Eye.L')+p.pos('Eye.R'))*.5)
            leaned[k]=(4,pts)
        self.targets.update(leaned)

    def at(self,target,frame):
        if isinstance(target,tuple):
            return Vector(target)
        stride,pts=self.targets[target]
        u=clamp((frame-1)/stride,0.,len(pts)-1.0001)
        i=int(u)
        return pts[i].lerp(pts[i+1],u-i)


def hips(w, *sides, out=.018, front=.015):
    # Keep each palm outside the fabric as it rests against the hip.
    return {s:(s*out*w,-front*w,.002*w) for s in sides}


def clasp(w, direction=1.):
    # Layer the two palm planes when one hand holds the other behind the back.
    return {s:(0.,direction*s*.0315*w,direction*s*.0165*w) for s in (-1,1)}


def cove(k,p):
    """The first jump. A conversation under the sign and the wet stair landing."""
    f=p.frame
    if k==493:
        # He listens to the neighbor, then checks the noise to his right.
        listen=arc(f,-30,-2,29,55)
        turn=arc(f,40,67,72,102)
        w=ease(f,118,100)
        p.weight(16*listen-7*turn,2.6*listen,-4.1*listen+2.9*turn,
                 fixed=hips(w,-1),free=(1,))
        p.clear(1,8.4,4.2,w)
        p.watch(494,(-20,-3,33,56),cant=-2.,nod=-6*pulse(f,22,3.9))
        p.watch('cove',(44,69,78,105),cant=4.)
        p.lids(42)
    elif k==494:
        w=ease(f,104,83)
        speech=arc(f,-21,-3,23,45)
        beat=pulse(f,9,4.2)+.71*pulse(f,21,3.8)
        p.weight(-6.*speech,4.*speech,2.7*speech,free=(1,-1))
        p.clear(1,8.9,5.7,w)
        p.clear(-1,6.,8.,w*(1.-speech))
        p.reach(-1,(.18,-.32-.044*beat,.296+.073*beat),speech,
                spin=42,flex=7.+12*beat,lift=2,protract=7)
        p.watch(493,(-30,-6,49,82),cant=2.4,nod=-3.8*beat)
        p.say((5,3.,3),(11,4.8,2.3),(17,2.8,3),(23,3.7,2.8))
        p.lids(38)
    elif k==491:
        # Both palms stay planted on the railing.
        p.watch('cove',(7,36,68,97),delay=1.9,cant=4.1)
        p.lids(16)
    elif k==492:
        w=ease(f,130,108)
        peer=arc(f,33,63,86,119)
        p.weight(-5*peer,6.6*peer,-4.2*peer,free=(1,-1))
        p.clear(1,9.5,6.8,w)
        p.clear(-1,7.5,10.,w)
        p.watch(491,(-27,-2,17,47),cant=-4.5)
        p.watch('cove',(24,51,86,116),delay=3.4,nod=-4*pulse(f,54,3.8))
        p.lids(37)
        p.say((53,4,6.6),(65,2,4.7))
    elif k==489:
        # The attendant weighs forward, then scans the other bathers.
        w=ease(f,169,147)
        peer=arc(f,24,51,76,107)
        scan=arc(f,88,124,139,164)
        p.weight(-9*scan,7.4*peer,-2.8*peer+4.3*scan,
                 fixed=hips(w,1,-1))
        p.watch('cove',(1,21,78,110),delay=1.7,cant=-3.)
        p.watch(299,(85,113,140,165),cant=2.2)
        p.lids(61,100)
    elif k==490:
        w=ease(f,173,143)
        p.clear(-1,7.9,5.4,w)
        # Let the elbow flex on the way over the cap rail in either direction.
        over=arc(f,32,38,40,48)+arc(f,92,99,101,109)
        tuck=arc(f,36,39,40,45)+arc(f,95,99,101,104)
        if over:
            p.weight(fixed={1:(-.045*tuck,.048*tuck,.086*over)})
        p.clear(1,8.8,5.2,w*(1-arc(f,35,39,100,105)))
        p.glance(-14*arc(f,96,114,130,152),5*arc(f,96,114,130,152),-3.8*arc(f,17,38,77,93))
        p.say((48,3.1,4.1),(56,2.1,3.))
        p.lids(48)
    elif k==488:
        # Do not touch the original applause beat. The shift comes afterwards.
        w=arc(f,86,96,167,191)
        turn=arc(f,96,123,134,174)
        p.weight(-12*turn,3.5*turn,-4.4*turn,free=(1,-1))
        p.clear(1,8.6,4.7,w)
        p.clear(-1,8.4,10.5,w)
        p.watch(487,(90,119,134,164),cant=-4.2)
        p.say((128,3.6,3.7),(136,2.7,3.4))
        p.lids(95)
    elif k==485:
        # The man arriving from the steps catches the woman in the white cap.
        w=arc(f,81,96,199,214)
        answer=arc(f,119,141,164,197)
        beat=pulse(f,147,4.4)+.71*pulse(f,158,3.8)
        p.weight(7.2*answer,4.6*answer,-3.5*answer,free=(-1,1))
        p.clear(-1,6.1,8.3,w)
        p.clear(1,6.5,4.1,w*(1-answer))
        p.reach(1,(.211,-.285-.044*beat,.216+.068*beat),answer,
                spin=49,flex=-5.+17*beat,lift=3.3,protract=6.3)
        p.watch(486,(68,98,117,136),cant=2.5)
        p.watch(487,(115,135,171,205),cant=-5.2,nod=-4.4*beat)
        p.lids(117,170)
        p.say((137,2.8,3.3),(146,4.1,3.),(152,3.,2.2),(159,4.2,3.8))
    elif k==486:
        w=ease(f,214,194)
        turn=arc(f,75,110,146,175)
        p.weight(-21*turn,2.8*turn,-3.5*turn,fixed=hips(w,-1,out=.046,front=.034),free=(1,))
        p.clear(1,10.4,8.4,w)
        p.watch('cove',(-13,17,62,92),delay=2.,cant=-3.)
        p.watch(485,(68,103,146,183),cant=4.6,nod=-5.5*pulse(f,119,4.7))
        p.lids(79,153)
        p.say((108,4.1,4.2),(115,2.6,2.7))
    elif k==487:
        # Lower hand holds the upper one in front of the skirt.
        w=ease(f,213,184)
        answer=arc(f,80,111,150,183)
        held={s:(.003*s*w,(-.031-.026*s)*w,.016*s*w) for s in (-1,1)}
        p.weight(-5.*answer,6.1*answer-3.6*pulse(f,161,6.2),4.8*answer,fixed=held)
        p.watch(486,(31,53,76,108),cant=4.)
        p.watch(485,(81,111,162,199),cant=-4.3,
                nod=-6.6*pulse(f,136,4.2)-4.1*pulse(f,145,3.3))
        p.say((155,2.3,3.1),(162,4.7,5.1))
        p.lids(93,137)


def veranda(k,p):
    """The rail at the foot of the central floor, then two passing bathers."""
    f=p.frame
    if k==479:
        # He stays folded. Give the upper elbow room over the lower wrist.
        w=ease(f,285,256)
        twist=arc(f,-22,9,62,114)
        down=arc(f,111,146,179,215)
        p.weight(13.2*twist,4.2*down-1.6*twist,-3.1*down+2.6*twist)
        for s in (-1,1):
            h=.237+s*.064+.005*math.sin(f*.072+s)+.012*twist
            p.reach(s,(-.071,-.284-.016*down+.007*s,h),w,pole=(1.12,-.275,-1.),
                    spin=-10,flex=-4.,lift=.7+3.4*twist,protract=14.5)
        p.watch('cove',(-17,9,69,105),delay=2.1,cant=3.9)
        p.watch(304,(96,133,172,214),cant=-4.2,nod=-3*pulse(f,156,5.1))
        p.lids(54,113)
    elif k==480:
        # First speak into the near man's ear. Hear the second jump behind him.
        w=ease(f,279,249)
        offer=arc(f,64,96,126,146)
        turn=arc(f,136,169,199,230)
        beat=pulse(f,98,4.8)+.75*pulse(f,113,3.4)
        p.weight(5.4*offer-14*turn,5.3*offer+2.4*turn,-4.1*offer+5.2*turn,
                 fixed=hips(w,-1),free=(1,))
        p.clear(1,7.5,6.1,w*(1-offer))
        p.reach(1,(.178+.016*beat,-.235-.044*beat,.294+.057*beat),offer,
                spin=31.,turn=4.7*beat,lift=3.,protract=7.)
        p.watch(479,(47,79,122,154),cant=-4.4,nod=-4.7*beat)
        p.watch('jump',(131,160,200,227),delay=2.3,cant=3.9)
        p.lids(72,136,207)
        p.say((88,2.8,3.1),(95,4.9,3.5),(101,2.1,3.3),(112,4.3,3.9))
    elif k==481:
        # Sunlit man at the corner of the board draws a hand up to his strap.
        w=ease(f,285,248)
        lean=arc(f,86,120,149,180)
        catch=arc(f,121,151,179,212)
        listen=arc(f,150,183,202,234)
        brace=pulse(f,181,5.4)
        p.weight(6.6*lean-12.9*listen,-3.5*lean+4.7*listen,4.1*lean-5.4*listen,free=(1,-1))
        p.clear(1,10.2,5.5,w)
        p.clear(-1,8.1,9.5,w*(1-catch))
        p.reach(-1,(.126,-.24-.015*brace,.365+.024*brace+.014*math.sin((f-150)*.237)),
                catch,spin=-13.,flex=4.,lift=3.6+2.3*brace,protract=6.8)
        p.watch(482,(92,115,147,174),cant=4.5)
        p.watch(480,(151,181,204,231),cant=-2.7,nod=-4.*brace)
        p.say((142,2.1,3.6),(181,3.44,5.2))
        p.lids(105,157,214)
    elif k==482:
        p.watch('cove',(19,42,65,99),delay=3.4,cant=-2.)
        # The neighbor is over her shoulder. Keep the hands on the rail.
        p.watch(483,(102,132,151,177),cant=3.8,nod=-7*pulse(f,148,3.7))
        p.lids(53,108)
        p.say((143,3.1,3.7),(151,2.5,2.6))
    elif k==483:
        w=ease(f,269,236)
        talk=arc(f,99,127,149,180)
        accent=pulse(f,126,4.4)+.71*pulse(f,137,4.3)
        p.weight(-7.8*talk,4.1*talk,-3.8*talk,free=(-1,))
        p.clear(-1,8.4,5.8,w)
        p.clear(1,10.,5.5-9.4*arc(f,75,81,87,95),w*ease(f,77,91)*(1-talk))
        p.reach(1,(.158,-.249-.012*accent,.315+.052*accent),talk,
                spin=41.,lift=3.6,flex=4.+14.*accent,protract=5.2)
        p.watch(482,(85,111,176,210),cant=-5.+7.*ease(f,144,162),nod=-3.*accent)
        p.lids(89,158)
        p.say((117,2.5,3.4),(125,5.2,3.2),(131,2.,2.6),(137,3.4,3.2))
    elif k==484:
        w=ease(f,280,236)
        peer=arc(f,101,139,175,209)
        p.weight(-8.2*peer,6.*peer,4.6*peer,fixed=clasp(w))
        p.watch(483,(89,117,165,206),cant=5.9,nod=-5*pulse(f,163,4.7))
        p.lids(99,163)
    elif k==496:
        p.watch(497,(91,122,151,182),cant=-4.,nod=-4.9*pulse(f,135,4.1))
        p.say((128,4.,3.6),(135,3.,3.2),(143,3.6,4.7))
        p.lids(101,161)
    elif k==497:
        p.watch(496,(123,149,164,197),cant=5.,nod=-6*pulse(f,158,4.2))
        p.say((158,3.6,3.2),(168,4.,5.1))
        p.lids(130)
    elif k==506:
        p.watch(511,(118,151,201,234),cant=-5.,nod=-8*pulse(f,198,3.8))
        p.lids(143,198)
        p.say((204,4.5,5.2),(214,3.2,3.6))
    elif k==507:
        p.watch(511,(163,200,222,248),cant=5.6,nod=-6.2*pulse(f,213,3.6))
        p.lids(174,225)
    elif k==511:
        w=ease(f,314,278)
        point=arc(f,143,171,208,239)
        beat=pulse(f,175,5.2)+.56*pulse(f,191,4.3)
        p.weight(-5.8*point,7.3*point,-4.8*point,free=(1,-1))
        p.clear(1,7.,7.6,w)
        p.clear(-1,7.9,6.8,w*(1.-point))
        p.reach(-1,(.217,-.366-.06*beat,.214+.063*beat),point,
                lift=3.2,protract=9.,spin=55.,flex=-2.+13*beat)
        p.watch(506,(123,148,182,227),cant=3.4,nod=-4*beat)
        p.watch(507,(177,197,220,254),cant=-2.8)
        p.lids(182)
        p.say((168,4.6,3.7),(176,3.5,3.1),(188,5.1,4.1),(195,2.3,3.3))

def landing(k,p):
    """The board by the column, the climber and the three men by the ladder."""
    f=p.frame
    if k==514:
        lean=arc(f,145,177,195,221)
        check=arc(f,194,224,237,262)
        w=ease(f,290,268)
        p.weight(-8*lean,6.8*lean+3.6*check,-4.7*lean+3.2*check,fixed=hips(w,1,-1))
        # Keep his original gaze through the take-off, then peer down into the shallows.
        p.watch(258,(192,225,242,270),cant=3.3,nod=-4.*pulse(f,234,4.9))
        p.lids(182,207)
        p.say((183,3.,6.1))
    elif k==515:
        # Already clear of the rungs. One sweep of the left hand by his wet hair.
        w=arc(f,161,168,300,324)
        wipe=arc(f,189,218,225,256)
        cross=arc(f,210,232,255,284)
        turn=arc(f,209,241,266,294)
        p.weight(17.8*turn,6.8*wipe+1.6*turn,-5.4*wipe+4.*cross,free=(-1,1))
        p.clear(-1,5.,3.5,w)
        p.clear(1,6.2,5.7,w*(1.-wipe))
        hand=(.109+.133*cross,-.298+.118*cross,.743+.059*cross+.0035*pulse(f,218,4.1))
        p.reach(1,hand,wipe,pole=(.94,.48,-.9),lift=13.+3.1*cross,
                protract=10.-4.*cross,spin=-18.+12.*cross,flex=8.4-10.*cross,turn=-11.)
        p.watch((23.73,25.79,1.83),(171,192,215,242),cant=-3.8)
        p.watch(516,(210,241,261,292),cant=4.2,nod=-7*pulse(f,255,4.2))
        p.say((250,4.2,3.4),(256,2.8,3.6))
        p.lids(203,231,269)
    elif k==516:
        # The lower forearm stays across the ribs. The upper one opens into
        # a reply as the climber turns, then the man looks out over the tank.
        w=ease(f,365,313)
        reply=arc(f,195,225,243,274)
        look=arc(f,199,231,246,273)
        down=arc(f,250,282,290,324)
        beat=pulse(f,224,4.)+.64*pulse(f,238,4.5)
        p.weight(18.9*look-6.7*down,4.6*down-2.8*reply,4.5*look-4.6*down)
        wrist=(.019+.135*reply,-.253-.063*reply-.018*beat,.148+.041*reply+.048*beat)
        p.reach(1,wrist,w,pole=(.78,-.02,-1.),lift=2.2*reply,protract=10.-5.*reply,
                spin=-21.+61.*reply,flex=1.+7.5*beat)
        upper=(.101+.021*reply,-.264+.031*reply,.412+.033*reply+.016*math.sin(f*.117))
        p.reach(-1,upper,w,pole=(.85,.09,-1.),spin=-13.,flex=2.1,protract=8.,lift=4.8)
        p.watch(515,(192,219,244,269),cant=-4.2,nod=-4.4*beat)
        p.watch(257,(255,282,297,329),cant=3.2)
        p.say((212,2.4,3.3),(219,3.4,2.6),(224,4.7,3.3),(236,3.6,4.2))
        p.lids(199,249,277)
    elif k==517:
        # Hold the earlier pointing arm briefly at half height as he checks
        # the swimmer, then drop it. Attend to the neighbor who answers.
        w=ease(f,359,327)
        hang=arc(f,211,238,248,268)
        turn=arc(f,244,272,287,310)
        accent=pulse(f,239,4.5)
        p.weight(-17.5*turn,4.8*hang+1.5*turn,-4.9*turn+2.3*hang,free=(1,-1))
        p.clear(1,8.1,6.,w)
        p.clear(-1,7.7,6.,w*(1-hang)*(1-arc(f,146,169,196,217)))
        p.reach(-1,(.211,-.316-.032*accent,.169+.037*accent),hang,
                spin=27.,flex=3.,protract=6.,lift=2.)
        p.watch(255,(212,235,244,269),cant=-4.,nod=-5.6*accent)
        p.watch(518,(247,272,286,315),cant=3.7,nod=-5*pulse(f,284,4.7))
        p.say((233,2.9,3.7),(240,4.2,3.9),(286,3.1,3.3))
        p.lids(221,254)
    elif k==518:
        # The listener bends slightly towards him. An open palm marks a reply.
        w=ease(f,362,335)
        lean=arc(f,230,263,280,304)
        answer=arc(f,244,264,276,299)
        beat=pulse(f,263,4.1)+.67*pulse(f,274,3.6)
        p.weight(8.4*lean,6.1*lean,-4.5*lean,free=(1,-1))
        p.clear(1,8.5,7.2,w*(1.-answer))
        p.clear(-1,7.6,4.,w)
        p.reach(1,(.147+.038*beat,-.293-.038*beat,.193+.071*beat),answer,
                spin=51.,turn=5.3*beat,lift=2.6,flex=8.6*beat,protract=7.)
        p.watch(515,(183,207,226,254),cant=3.8)
        p.watch(517,(229,247,282,316),cant=-5.8,nod=-4.7*beat)
        p.say((254,3.,3.),(263,4.2,3.3),(274,3.8,3.3))
        p.lids(234,280)
    elif k==519:
        w=ease(f,357,329)
        up=arc(f,204,231,251,275)
        lean=arc(f,261,284,299,324)
        p.weight(6.2*up-8.3*lean,-4.3*up+4.*lean,4.7*up-3.3*lean,
                 fixed=hips(w,-1),free=(1,))
        p.clear(1,8.6,5.3,w)
        p.watch(515,(187,219,244,269),cant=-3.,offset=(0.,0.,-.36))
        p.watch(518,(248,271,298,326),cant=5.8,nod=-6.6*pulse(f,283,4.))
        p.lids(218,253,283)
    elif k==529:
        # She answers the swimmer from her seat, keeping her wrists over her knees.
        w=ease(f,385,357)
        lean=arc(f,227,254,275,301)
        turn=arc(f,249,282,300,333)
        sit={1:(0.,0.,0.),-1:(-.022*w,-.008*w,.018*w)}
        p.weight(-5.1*lean-9.8*turn,5.3*lean+2.6*turn,-3.6*turn,fixed=sit)
        p.watch(256,(212,240,269,292),cant=-4.1,nod=-4.*pulse(f,257,4.3))
        p.watch(255,(259,285,303,335),cant=4.2,nod=-5.6*pulse(f,293,4.7))
        p.say((250,3.4,3.),(256,4.3,3.6),(267,2.9,4.4),(295,4.7,5.8))
        p.lids(227,274,312)
    elif k==530:
        w=ease(f,395,358)
        look=arc(f,251,278,294,322)
        back=arc(f,300,333,344,369)
        p.weight(9.2*look-14.4*back,4.9*look+2.2*back,-4.5*look+4.1*back,
                 fixed=clasp(w,-1.))
        p.watch(529,(244,271,291,322),cant=-5.6)
        p.watch('dive',(296,332,351,382),delay=2.5,cant=3.)
        p.lids(256,305)
    elif k==531:
        # Retain the right-handed signal already in the performance.
        w=ease(f,395,371)
        turn=arc(f,252,280,299,327)
        out=arc(f,300,336,352,381)
        p.weight(9.*turn-13.7*out,3.8*turn+4.*out,3.7*turn-5.1*out,free=(1,))
        p.clear(1,11.3,7.4,w)
        p.clear(-1,10.3,8.7,w*ease(f,304,321))
        p.watch(256,(221,251,269,291),cant=3.2)
        p.watch(529,(263,284,297,332),cant=-2.2)
        p.watch('dive',(303,344,352,386),delay=3.,cant=-4.9)
        p.lids(256,309)

def springboard(k,p):
    """The high point of the opening move. Leave the actual dive untouched."""
    f=p.frame
    if k==532:
        # At the top of the stairs he addresses his neighbor before the dive.
        w=arc(f,265,279,402,429)
        tell=arc(f,286,311,326,349)
        peer=arc(f,332,358,375,406)
        beat=pulse(f,313,4.4)+.47*pulse(f,323,3.8)
        p.weight(7.5*tell+3.8*peer,3.8*tell+5.4*peer,3.5*tell-4.2*peer,free=(1,-1))
        p.clear(-1,8.2,6.,w)
        p.clear(1,7.4,5.2,w*(1.-tell))
        p.reach(1,(.156+.028*beat,-.265-.033*beat,.232+.083*beat),tell,
                pole=(.73,.4,-1.),lift=2.5,protract=6.7,spin=44.,flex=11.*beat)
        p.watch(533,(276,303,328,356),cant=-3.4,nod=-4.1*beat)
        p.watch('dive',(331,355,389,412),delay=3.1,cant=4.6)
        p.lids(287,341,381)
        p.say((306,2.8,3.6),(313,4.7,3.1),(322,3.5,4.3))
    elif k==533:
        # The woman in red looks away from the water, reacts to a remark,
        # then turns toward the board. Her palms stay on the sides of the skirt.
        w=ease(f,439,403)
        down=arc(f,235,259,283,304)
        answer=arc(f,286,310,320,349)
        board=arc(f,326,361,386,419)
        nod=pulse(f,315,4.)+.75*pulse(f,324,3.3)
        p.weight(15.8*answer-18.7*board,6.*down-3.9*answer+4.*board,
                 -3.2*down+4.7*answer-3.1*board,
                 fixed=hips(w,1,-1,out=.043,front=.031))
        p.watch(250,(225,255,283,310),cant=-3.2,gaze=.69)
        p.watch(532,(282,305,317,353),cant=4.7,nod=-6.9*nod,gaze=.59)
        p.watch('dive',(323,363,389,421),cant=-4.7,delay=2.8)
        p.lids(293,334,373)
        p.say((315,2.7,3.2),(324,3.8,5.1))
    elif k==534:
        # The man on the open floor catches the conversation, then leans out
        # to follow the diver. One wrist comes up, the other hangs loose.
        w=ease(f,435,399)
        heed=arc(f,263,292,311,337)
        rise=arc(f,311,339,356,391)
        look=arc(f,318,350,377,418)
        breath=pulse(f,354,11.)
        p.weight(-5.7*heed-18.6*look,4.2*heed-3.5*rise+6.8*look,
                 -3.7*heed+4.9*look,free=(1,-1))
        p.clear(1,9.4,6.,w)
        p.clear(-1,8.2,9.,w*(1.-rise))
        p.reach(-1,(.175,-.276-.035*breath,.299+.039*breath),rise,
                lift=4.,protract=6.6,spin=2.,flex=3.1-8.3*breath)
        p.watch(533,(246,281,314,341),cant=3.6)
        p.watch('dive',(312,342,383,414),cant=-4.9,delay=3.1)
        p.say((299,2.8,3.6),(345,3.4,8.6),(368,2.1,7.8))
        p.lids(271,321,374)
    elif k==535:
        # A small forward shift against the springboard's movement. Palms
        # behind his back now lie one over the other without passing through.
        w=ease(f,437,414)
        turn=arc(f,308,343,383,417)
        dip=pulse(f,389,6.3)
        p.weight(-7.*turn,5.3*turn+2.8*dip,-3.8*turn,fixed=clasp(w))
        p.watch('dive',(302,338,404,432),delay=1.1,cant=4.2,nod=-2.3*dip)
        p.lids(316,391)
    elif k==536:
        # The attendant briefly checks the queue, then follows the jumper.
        w=ease(f,440,419)
        glance=arc(f,287,317,332,358)
        lean=arc(f,349,377,403,428)
        p.weight(10.*glance,-3.*glance+6.*lean,4.3*glance-3.4*lean,
                 fixed=hips(w,1),free=(-1,))
        p.clear(-1,9.8,6.4,w)
        p.watch(535,(284,312,330,357),cant=3.9)
        p.watch('dive',(337,366,400,431),delay=1.8,cant=-2.1)
        p.lids(298,341,397)
    elif k==537:
        # Preserve the broad wave and the applause. Only loosen the resting arm
        # and let the smile begin with the pre-jump signal.
        loose=ease(f,407,398)
        p.clear(1,7.8,5.9,loose)
        p.clear(-1,8.5,6.7,loose*(1-arc(f,322,338,376,389)))
        p.watch(536,(275,307,319,346),cant=-4.6)
        p.watch('dive',(322,344,382,409),delay=1.3,cant=3.3,nod=-3.9*pulse(f,355,4.1))
        p.say((346,2.4,4.),(354,4.4,5.2),(366,2.6,4.3))
        p.lids(330,384)
    elif k==538:
        # Loosen the old crossed-arm silhouette. Separate the elbows and lift
        # the upper palm as the diver takes off, just behind the diving board.
        w=ease(f,441,415)
        up=arc(f,362,385,407,433)
        turn=arc(f,267,302,324,350)
        brace=pulse(f,397,5.2)
        p.weight(11.8*turn,4.3*turn+4.1*up-3.4*brace,4.4*turn-2.7*up)
        p.reach(1,(.046+.025*up,-.248-.038*turn,.154+.037*up),w,
                pole=(.75,.09,-1.),protract=9.5,spin=-23.,lift=1.4)
        p.reach(-1,(.122+.045*up,-.286-.045*up-.034*brace,.336+.086*up+.039*brace),w,
                pole=(.69,-.09,-1.),protract=8.9,spin=11.+18.*up,flex=9.*brace,lift=3.+4.2*up)
        p.watch(537,(258,299,323,354),cant=-3.9)
        p.watch('dive',(334,365,410,438),cant=3.7,delay=2.,nod=2.9*brace)
        p.lids(273,337,389)
        p.say((382,2.,5.2),(399,3.7,9.2))
    elif k==539:
        # With both hands still needed at the ladder he watches his footing.
        p.watch((22.68,46.83,1.23),(339,363,387,409),cant=4.2,gaze=.67)
        p.watch(540,(388,408,417,439),cant=-3.3,gaze=.49)
        p.lids(361,396)
    elif k==540:
        w=arc(f,237,282,419,440)
        turn=arc(f,296,320,339,363)
        follow=arc(f,355,390,414,439)
        p.weight(-11.1*turn+10.5*follow,4.7*follow,-3.6*turn+2.9*follow,
                 fixed=hips(w,1,out=.044,front=.033),free=(-1,))
        p.clear(-1,10.3,8.6,w)
        p.watch(541,(283,316,339,366),cant=-3.6)
        p.watch(248,(341,377,389,409),cant=3.2)
        p.watch('dive',(384,406,419,440),delay=2.9,cant=4.5)
        p.lids(303,361,412)
    elif k==541:
        w=arc(f,257,286,420,440)
        signal=arc(f,319,348,367,396)
        beat=pulse(f,350,4.1)+.72*pulse(f,362,3.6)
        lean=arc(f,384,406,418,440)
        p.weight(6.6*signal,5.4*lean+3.4*signal,4.3*signal-3.8*lean,free=(1,-1))
        p.clear(1,10.4,7.6,w)
        p.clear(-1,10.4,6.3,w*(1.-signal))
        p.reach(-1,(.198,-.294-.024*beat,.254+.062*beat),signal,
                protract=6.3,lift=1.6,spin=52.,flex=5.4+8.1*beat)
        p.watch(540,(293,325,362,394),cant=4.3,nod=-3.1*beat,offset=(0.,0.,-.13))
        p.watch(247,(364,388,398,419),cant=-3.2)
        p.watch(540,(398,416,423,440),cant=1.6,nod=-4.7*pulse(f,424,3.5))
        p.lids(314,377,421)
        p.say((341,3.6,4.),(349,2.2,2.6),(362,4.,4.4))
    elif k==542:
        w=arc(f,256,303,421,439)
        lean=arc(f,342,379,419,440)
        p.weight(11.9*lean,5.6*lean,-3.2*lean,fixed=clasp(w,-1.))
        p.watch(245,(334,367,397,431),cant=3.5)
        p.watch(248,(396,416,423,441),cant=-3.4)
        p.lids(350,420)
    elif k==543:
        w=arc(f,251,283,415,440)
        lean=arc(f,366,396,419,440)
        p.weight(4.7*lean,6.2*lean,4.1*lean,free=(1,-1))
        p.clear(1,8.7,7.7,w)
        p.clear(-1,9.7,5.9,w)
        p.watch(542,(311,331,346,368),cant=4.5)
        p.watch(244,(346,381,408,437),cant=-4.1)
        p.lids(329,376)
# Target, attention curve, visual delay, body turn, cant, reaction, strength,
# shoulder closer to the splash. Smaller reactions indicate greater distance
# or swimmers still occupied with their companions.
WATER={
    297:('cove',(35,59,77,111),2.4, 12.,-2.4,51.5,.58,1),
    299:('cove',(-11,18,63,95),1.8,-11.,3.2,46.4,.41,-1),
    300:('cove',(32,61,75,102),3.2,-8.,-2.6,53.7,.12,-1),
    301:('cove',(3,27,47,79),2.,8.7,2.9,47.8,.23,1),
    304:('cove',(38,68,81,114),3.,4.9,3.,50.,0.,1),
    258:('jump',(160,187,207,237),2.9,-11.,-3.6,182.3,.66,-1),
    259:('jump',(119,156,183,214),1.8,12.,2.3,179.7,.38,1),
    260:('jump',(124,152,185,221),1.1,-6.9,4.5,179.1,.28,-1),
    257:('jump',(147,172,197,234),2.1,10.,-4.1,182.5,.36,1),
    255:('jump',(106,136,173,203),3.2,4.8,2.5,183.3,.12,1),
    249:('dive',(321,358,385,419),2.4,-12.,4.3,417.8,0.,-1),
    243:('dive',(364,398,419,441),2.7,4.,-3.4,420.6,.11,1),
    245:('dive',(386,412,422,440),3.5,8.,-3.,421.9,.24,1),
    246:('dive',(341,382,419,441),2.3,-9.,3.2,419.1,.45,-1),
    247:('dive',(322,358,424,441),1.7,10.,-2.7,418.5,.62,1),
    248:('dive',(369,398,421,440),3.4,8.,3.7,422.6,.34,1),
}


def water(k,p):
    """Treading bathers react with the neck, chest and nearer shoulder."""
    f=p.frame
    if k in WATER:
        mark,window,lag,yaw,cant,hit,size,near=WATER[k]
        a,b,c,d=window
        w=arc(f,a,b,c,d)
        torso=arc(f,a+3.6,b+3.1,c+.8,d)
        brace=size*arc(f,hit-2.9,hit+1.4,hit+3.2,min(hit+14.5,d-.1))
        recovery=size*pulse(f,hit+13.,4.3)*w
        # Keep both palms on the existing scull. The tiny lift in the nearer
        # shoulder lands just after the blink and relaxes before the turn.
        if brace or recovery:
            p.shrug(near,9.2*brace-1.4*recovery,4.6*brace)
            p.shrug(-near,3.3*brace,-1.6*brace)
        p.weight(yaw*torso,-2.8*torso+7.9*brace-1.8*recovery,
                 near*(4.6*brace-1.4*torso),fixed=(1,-1))
        p.watch(mark,window,delay=lag,cant=cant-near*7.8*brace,
                nod=-6.8*brace+3.8*recovery)
        if size>.13:
            p.lids(hit,squint=.63*brace)
            p.jaw(4.4*brace+1.8*recovery)
    if k==244:
        p.watch(243,(313,352,380,409),cant=3.2)
        p.glance(-18.*arc(f,391,409,419,441),6.6*arc(f,391,409,419,441))
        p.lids(333,404)
    elif k==298:
        # The jump is behind her. She keeps looking at the other swimmer.
        brace=arc(f,47,52,55,68)
        p.shrug(-1,6.3*brace)
        p.weight(-5.1*brace,4.8*brace,-2.9*brace,fixed=(1,-1))
        p.watch(299,(19,41,69,102),cant=-3.,nod=-7.4*brace)
        p.lids(50)
        p.say((54,4.7,4.),(65,2.4,5.2))
    elif k==261:
        brace=arc(f,180,185,188,201)
        p.shrug(1,6.9*brace)
        p.weight(3.7*brace,5.1*brace,3.1*brace,fixed=(1,-1))
        p.watch(260,(109,138,176,209),cant=4.1,nod=-4.6*pulse(f,156,4.))
        p.glance(-18.6*brace,-4.3*brace,-3.7*brace)
        p.lids(184)
        p.say((145,3.6,4.),(155,2.8,3.9))
    elif k==255:
        heed=arc(f,251,281,296,327)
        if heed:
            p.weight(10.6*heed,-3.6*heed,-1.9*heed,fixed=(1,-1))
        p.watch(256,(199,220,239,260),cant=3.)
        p.watch(529,(247,274,296,327),cant=-4.8,nod=-5.5*pulse(f,291,4.1))
        p.lids(255,293)
        p.say((283,3.5,3.),(289,4.7,3.4),(299,2.7,4.4))
    elif k==256:
        heed=arc(f,216,245,257,280)
        p.weight(-7.2*heed,-3.7*heed,3.1*heed,fixed=(1,-1))
        p.watch(529,(213,238,255,279),cant=4.1,nod=-4.7*pulse(f,250,3.8))
        p.watch(255,(259,284,299,327),cant=-3.6)
        p.lids(221,270)
        p.say((238,4.6,4.5),(245,2.8,3.6))
    elif k==249:
        p.watch(250,(247,273,306,332),cant=-3.6,nod=-5.5*pulse(f,296,4.))
        p.lids(275,330)
        p.say((289,3.5,3.5),(296,4.4,3.8),(306,2.4,3.1))
    elif k==250:
        up=arc(f,287,310,326,349)
        board=arc(f,329,360,379,415)
        p.weight(4.7*up+9.3*board,-5.2*up-3.7*board,-3.2*up+1.9*board,fixed=(1,-1))
        p.watch(533,(271,298,321,349),cant=3.4,nod=-5.6*pulse(f,311,4.4))
        p.watch('dive',(326,353,378,416),cant=-4.7,delay=3.5)
        p.say((304,3.,4.7),(310,4.6,4.3))
        p.lids(287,336)

def court(k,p):
    """Conversations beyond the landing. Moving feet and rails are untouched."""
    f=p.frame
    if k==495:
        p.watch('cove',(-12,9,38,72),cant=3.1,delay=2.4)
        p.lids(33)
    elif k==498:
        p.watch(496,(104,132,145,174),cant=3.8,nod=-5.9*pulse(f,144,3.4))
        p.lids(119)
        p.say((136,3.4,3.3),(143,2.8,2.7))
    elif k==500:
        w=ease(f,247,222)
        turn=arc(f,94,121,151,180)
        held={s:(.003*s*w,(-.050+.026*s)*w,-.016*s*w) for s in (-1,1)}
        p.weight(6.4*turn,3.7*turn,-3.6*turn,fixed=held,elbow_space=.07*w)
        p.watch(501,(52,84,99,134),cant=4.1)
        p.watch(502,(94,119,153,179),cant=-3.8,nod=-6.2*pulse(f,142,4.1))
        p.lids(105,142)
        p.say((77,3.3,3.8),(87,3.6,4.9))
    elif k==501:
        w=ease(f,247,225)
        lean=arc(f,78,102,121,155)
        p.weight(12.7*lean,3.9*lean,3.7*lean,fixed=hips(w,1,out=.044,front=.032),free=(-1,))
        p.clear(-1,9.1,7.1,w)
        p.watch(500,(60,94,111,138),cant=4.6)
        p.watch(502,(111,133,171,205),cant=-3.8,nod=-6.5*pulse(f,156,4.6))
        p.lids(76,129,166)
    elif k==502:
        w=ease(f,249,221)
        point=arc(f,96,119,146,166)
        beat=pulse(f,125,4.4)+.6*pulse(f,137,4.3)
        p.weight(7.1*point,3.7*point,-3.4*point,free=(1,-1))
        p.clear(-1,8.1,6.8,w)
        p.clear(1,8.1,6.1,w*(1-point))
        p.reach(1,(.147,-.257-.034*beat,.284+.077*beat),point,
                protract=7.4,spin=39.,lift=2.,flex=12.*beat)
        p.watch(500,(78,103,128,155),cant=3.3,nod=-4.*beat)
        p.watch(501,(128,153,178,206),cant=-3.7)
        p.lids(91,140)
        p.say((114,2.6,3.6),(124,4.6,5.2),(136,3.8,4.))
    elif k==508:
        p.watch('cove',(1,24,63,88),delay=2.3,cant=2.1)
        p.watch(502,(91,118,140,174),cant=-3.5)
        p.lids(53,112)
    elif k==601:
        p.watch(500,(77,126,149,188),cant=4.)
        p.watch(507,(164,205,222,264),cant=-4.3,nod=-5.4*pulse(f,214,4.3))
        p.lids(111,175,215)
    elif k==602:
        p.watch(500,(67,108,135,169),cant=-3.7)
        p.watch(601,(134,171,186,221),cant=4.6)
        p.lids(81,147)

def plan():
    groups=[
        ((1,80),court,(495,)),((85,196),court,(498,)),((1,250),court,(500,501,502)),
        ((1,229),court,(508,)),((55,286),court,(601,602)),((294,441),water,(243,244)),
        ((1,293),landing,(514,)),((156,331),landing,(515,)),
        ((1,367),landing,(516,517,518,519)),((1,399),landing,(529,530,531)),
        ((246,432),springboard,(532,)),((1,441),springboard,(533,534,535,536,537,538)),
        ((323,441),springboard,(539,)),((225,441),springboard,(540,541,542,543)),
        ((1,126),water,(297,298,299,300,301,304)),
        ((92,247),water,(257,258,259,260,261)),((95,339),water,(255,256)),
        ((230,427),water,(249,250)),((304,441),water,(245,246,247,248)),
        ((1,285),veranda,(479,480,481,482,483,484)),
        ((1,214),cove,(485,486,487,488,489,490,491,492,493,494)),
        ((70,215),veranda,(496,497)),
        ((104,271),veranda,(506,507)),((1,316),veranda,(511,)),
    ]
    return {k:(window,action) for window,action,ids in groups for k in ids}


def apply(sc):
    """Add only the early secondary cues to the loaded scene, once."""
    events=plan()
    marks=Marks(sc,events)
    changed={}
    for k,(window,fn) in events.items():
        assert window[1]<=441 and k not in (242,556,557) and not 441<=k<=451
        perf=marks.actors[k]
        changed[k]=perf.perform(k,window,fn)
        perf.action.update_tag()
        perf.rig.update_tag()
    print('Sundeck reactions',len(changed),'actors,',sum(map(len,changed.values())),
          'animated bones. Original performance from frame 442.',flush=True)
    return changed
