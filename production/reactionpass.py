"""Secondary performances for BRINE. Retain the lens, blocking, contacts and existing actions.

Frame 1 = 0 seconds. The perched bather uncrosses his arms under cover of the
underwater shot. All other new cues begin after the first 24 seconds.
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


def cue(t, points):
    """Non-uniform monotone cubic interpolation with stationary endpoints."""
    if t <= points[0][0]:
        return points[0][1]
    if t >= points[-1][0]:
        return points[-1][1]

    def tangent(i):
        if i == 0 or i == len(points) - 1:
            return 0.
        (a, y), (b, z), (c, w) = points[i-1:i+2]
        v, u = (z-y)/(b-a), (w-z)/(c-b)
        return 0. if v * u <= 0 else 2. * v * u / (v + u)

    for i, ((a, y), (b, z)) in enumerate(zip(points, points[1:])):
        if t <= b:
            u = (t - a) / (b - a)
            return (y + (z - y) * u*u*(3 - 2*u) +
                    (b-a)*u*(1-u)*((1-u)*tangent(i) - u*tangent(i+1)))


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

    def eyes(self, yaw, up=0., weight=1.):
        target = zq(clamp(yaw, -18., 18.)) @ xq(-clamp(up, -12., 12.))
        for name in EYES:
            self.blend(name, target, weight)

    def blink(self, *beats, squint=0.):
        # Close from the current position. Existing blinks are never doubled.
        amount = max([squint] + [arc(self.t, a-.079, a, a+.037, a+.154) for a in beats])
        for name, angle in zip(LIDS, (24.7, -8.9)):
            self.blend(name, xq(angle), amount)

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
        x, y, z = wrist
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


class Actor:
    def __init__(self, rig):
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

    def perform(self, seed, bounds, function):
        start, stop = bounds
        frames = np.arange(start, stop+1, dtype=np.float32)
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
            assert max(delta[0], delta[-1]) < .00002, (seed, name, delta[0], delta[-1])
            ix = np.flatnonzero(delta > .000002)
            i, j = max(ix[0]-1, 0), min(ix[-1]+1, len(frames)-1)
            edited[[i,j]] = original[[i,j]]
            assert np.all((edited[1:]*edited[:-1]).sum(1) > .75), (seed, name, 'quaternion discontinuity')
            self.replace(channel, frames[i:j+1], edited[i:j+1])
            changed.append(name)
        return changed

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
                rows = np.vstack((old[old[:,0] < frames[0]-.001], rows,
                                  old[old[:,0] > frames[-1]+.001]))
                c.keyframe_points.clear()
            else:
                c = self.action.fcurves.new(channel.path, index=axis)
            keys = c.keyframe_points
            keys.add(len(rows))
            keys.foreach_set('co', rows.ravel())
            keys.foreach_set('interpolation', np.full(len(rows), interp, dtype='i'))
            c.update()

# Each beat records a local cervical turn, a lift of the chin and a turn of
# the upper body. Values are measured from the *moving* chest, not the camera.
# The two sides of a splash deliberately have different timings and intentions.
# Entries contain fade times, turn keys, pitch keys, torso keys, eye direction
# before the turn, and the visible response to the splash.
WATER = {
    # Ring release. 239 notices the hanging man first. 240 catches the drop.
    239: ((24.04,24.62,26.09,26.98),
          ((24.03,32),(24.76,48),(25.36,45),(25.65,24),(25.99,46)),
          ((24.03,21),(24.89,29),(25.24,26),(25.55,3),(25.67,-3),(26.,8)),
          ((24.,0),(24.83,15),(25.38,13),(25.69,7),(26.05,14)), 1,
          (25.55, .77, 1)),
    240: ((24.30,24.96,25.98,26.84),
          ((24.2,-47),(25.04,-56),(25.57,-49),(25.83,-37),(26.02,-44)),
          ((24.2,26),(24.82,30),(25.28,20),(25.62,-1),(25.87,5)),
          ((24.3,0),(25.16,-20),(25.74,-15),(26.03,-13)), -1,
          (25.68, .43, -1)),
    # North slide. 234 sees the incoming rider and recoils. His companion
    # is turned away from the lip and looks over his shoulder at the sound.
    234: ((28.27,29.13,31.76,32.78),
          ((28.24,-45),(29.51,-54),(29.87,-43),(30.26,0),(30.43,26),
           (30.64,43),(31.06,24),(31.50,17),(31.83,25)),
          ((28.2,24),(29.36,31),(29.81,32),(30.19,24),(30.41,12),
           (30.56,-7),(30.78,3),(31.13,10),(31.55,5)),
          ((28.22,0),(29.43,-18),(29.89,-14),(30.38,4),(30.61,11),
           (31.03,6),(31.65,5)), -1,
          (30.47, 1., -1)),
    235: ((30.22,30.96,31.72,32.88),
          ((30.22,30),(30.92,52),(31.26,53),(31.66,39)),
          ((30.21,5),(30.61,-1),(31.05,4),(31.43,12),(31.72,5)),
          ((30.22,0),(30.86,20),(31.41,21),(31.76,13)), 1,
          (30.64, .55, 1)),
    # The two swimmers on the opposite side are partly cropped out as
    # the camera approaches. One follows the rider, the other only turns late.
    229: ((29.90,30.53,31.04,31.82),
          ((29.88,34),(30.47,50),(30.95,48)),
          ((29.88,12),(30.24,15),(30.66,2),(31.06,6)),
          ((29.90,0),(30.68,17),(31.12,15)), 1,
          (30.49, .47, 1)),
    230: ((28.32,28.98,30.65,31.48),
          ((28.34,15),(29.17,12),(29.74,-9),(30.38,-49),(30.71,-50)),
          ((28.33,23),(29.36,32),(29.78,26),(30.27,9),(30.67,6)),
          ((28.32,0),(29.14,3),(29.71,1),(30.45,-11)), 1,
          (30.54, .28, -1)),
    # Warm tank. The nearer swimmer looks back at the slide, shielding the
    # near shoulder. The other follows the moving rider across the pool.
    345: ((46.07,46.77,48.45,49.58),
          ((46.04,-42),(46.86,-53),(47.11,-47),(47.47,-25),
           (47.77,-4),(48.11,-16),(48.47,-11)),
          ((46.06,25),(46.72,32),(47.08,22),(47.37,8),
           (47.57,-5),(47.92,7),(48.38,5)),
          ((46.04,0),(46.92,-16),(47.42,-10),(47.83,-1),(48.26,-7)), -1,
          (47.49, .78, -1)),
    346: ((46.28,46.94,48.52,49.35),
          ((46.28,-32),(46.77,-41),(47.05,-26),(47.41,11),
           (47.84,19),(48.40,9)),
          ((46.28,22),(46.86,29),(47.32,17),(47.68,2),(48.38,8)),
          ((46.24,0),(46.90,-9),(47.54,3),(48.26,5)), -1,
          (47.68, .31, 1)),
    # Later slide. 336 is immediately beside the lip, while the two at the
    # far end catch the rider only after the first whitewater.
    336: ((54.48,55.19,56.56,57.37),
          ((54.47,34),(55.22,49),(55.58,37),(55.94,18),(56.39,26)),
          ((54.47,28),(55.12,38),(55.40,19),(55.73,2),(56.11,10)),
          ((54.47,0),(55.19,15),(55.77,9),(56.31,4)), 1,
          (55.66, .74, 1)),
    330: ((55.72,56.39,57.24,58.13),
          ((55.7,34),(56.44,51),(57.34,44)),
          ((55.7,9),(56.1,0),(56.52,6),(57.,10)),
          ((55.71,0),(56.56,19),(57.19,14)), 1,
          (56.02, .54, 1)),
    331: ((55.32,55.87,57.11,57.86),
          ((55.25,-20),(56.13,-29),(56.64,-15)),
          ((55.1,9),(56.06,3),(56.31,-2),(56.91,8)),
          ((55.3,0),(56.18,-7),(56.74,-3)), -1,
          (56.18, .32, -1)),
}


def water(k, p):
    t = p.t
    bounds, turn, tilt, torso, lead, response = WATER[k]
    a, b, c, d = bounds
    hit, amplitude, near = response
    active = arc(t, *bounds)
    # Shoulder starts after the initial turn of the eyes. The brace is
    # shorter than the recovery. Keep the original buoyancy and sculling.
    brace = arc(t, hit-.122, hit+.082, hit+.157, hit+.626) * amplitude
    recover = pulse(t, hit+.72, .197)*amplitude*active
    yaw = cue(t, turn)
    up = cue(t, tilt)
    p.body(cue(t, torso)*active, -3*active + 8.5*brace - 2.6*recover,
           -1.8*active*lead + near*5.3*brace)
    p.turn(yaw, up, -near*(1.9 + 8.6*brace) + 1.8*recover, .924*active)
    # Eye movement precedes head movement at both onset and the pass.
    flick = arc(t, max(24.02,a-.084), a+.044, a+.125, b+.14)
    gaze = max(flick, active)
    p.eyes(12.6*lead*flick + .81*(cue(t+.10,turn)-yaw) + .109*yaw*active,
           4.2*flick + .72*(cue(t+.09,tilt)-up) + .165*up*active, gaze)
    p.blink(hit, squint=.66*brace)
    p.jaw(1.48*active + 4.4*brace + 1.3*recover)
    p.shrug(near, 13.7*brace - 1.1*recover, 6.6*brace)
    p.shrug(-near, 5.5*brace, -2.1*brace)
    # Use the near arm to brace through the original scull, rather than
    # replacing the stroke or adding another impact in the baked water.
    name = 'Upper arm.L' if near > 0 else 'Upper arm.R'
    p.add(name, xq(-8.3*brace) @ yq(-near*5.9*brace))


def seated(p):
    """Roll the upper forearm clear, then let each palm settle over its own knee."""
    f,t = p.frame, p.t
    for s,a,b in ((1,465.,490.),(-1,476.,506.)):
        w = arc(f, a, b, 641.+5*s, 684.+5*s)
        # Let the lower arm pass under the raised wrist on the way out and
        # in again. The two hands never travel on the same horizontal plane.
        if s == 1:
            raised = arc(f,465.,475.,493.,510.) + arc(f,636.,652.,674.,689.)
            wrist = (.164+.018*raised, -.388-.031*raised,
                     .182+.247*raised+.002*math.sin(1.52*t+.64))
        else:
            raised = pulse(f,491.,7.3)+pulse(f,658.,8.3)
            wrist = (.128+.025*raised, -.350-.034*raised,
                     .137+.027*raised+.002*math.sin(1.52*t-.64))
        p.reach(s,wrist,w,pole=(.8,.50,-1),spin=-68+4*s,flex=-18.+2.*s,
                lift=-1.,protract=7.3,turn=1.5*s)

    # Lead with the shoulder. Compensate at the upper arm so the folded
    # forearm translates upward clear of the lower fingers before opening.
    rise = arc(f,465.,472.,481.,495.)
    if rise:
        for s,side,lift in ((1,'.L',19.5),(-1,'.R',-8.5)):
            ini = p.local('Collar' + side)
            p.shrug(s,lift*rise)
            p.add('Upper arm' + side,p.local('Collar' + side).inverted() @ ini)


def deck(k, p):
    t = p.t
    if k == 546:
        seated(p)
        return
    if k == 545:
        w = arc(t,24.05,24.53,25.02,25.85)
        p.glance(-21*w,-12*w,3.1*w)
        p.eyes(-12,-3,w)
        p.reach(-1,(.218,-.266,.218),w,spin=21,flex=4)
        p.free_arm(-1,7.6,7.3,(1.-w)*arc(t,24.,24.134,26.32,26.88))
    elif k == 550:
        # One excited word to the person on his left at the ring release.
        w = arc(t,24.12,24.74,25.27,26.07)
        accent = pulse(t,24.89,.19)
        p.reach(1,(.192,-.352-.038*accent,.395+.063*accent),w,
                spin=24,flex=5.+9*accent,lift=3.9,protract=10)
        p.free_arm(1,7.9,5.9,(1.-w)*arc(t,24.,24.18,26.44,26.85))
        p.glance(4*w,4*accent*w,-4*w)
        p.jaw((3.8+2.6*accent)*w)
        p.blink(25.49)
    elif k == 551:
        w = arc(t,25.2,25.53,25.77,26.25)
        p.glance(-6*w,-6.3*w,2*w)
        p.blink(25.54)
        p.jaw(4.6*w)
    elif k == 576:
        w = arc(t,27.63,28.49,29.22,30.23)
        wag = math.sin((t-28.47)*8.7)
        p.reach(-1,(.296+.029*wag,-.31,.577+.044*wag),w,
                spin=5,flex=-7*wag,lift=8,protract=12,turn=5*wag)
        p.free_arm(-1,7.8,6.5,(1.-w)*arc(t,27.04,27.52,30.29,30.49))
        p.jaw(5.5*w)
        p.blink(29.01)
    elif k == 559:
        # The figure below the high board was looking away from its entire arc.
        w = arc(t,31.84,32.76,35.31,36.41)
        p.turn(cue(t,((32.,22),(33.41,27),(34.33,45),(35.21,51))),
               cue(t,((32.,31),(33.58,39),(34.21,34),(34.58,16),(35.17,-15))),
               -3.5,w)
        p.eyes(7.,cue(t,((32.,10),(34.,9),(34.7,-7),(35.23,-2))),w)
        h = arc(t,32.38,33.25,34.23,35.33)
        p.reach(1,(.160,-.273,.431+.019*math.sin(t*4.2)),h,
                spin=0,flex=8,lift=4,protract=9)
        p.add('Upper arm.L', yq(-5.9*arc(t,31.68,32.18,35.55,36.5)))
        p.jaw(2.6*h+4.1*pulse(t,34.40,.20))
        p.blink(32.16,34.96)
    elif k == 582:
        # An anticipatory hand rises under the chest behind the second diver.
        w = arc(t,32.91,33.64,34.14,35.07)
        accent = pulse(t,33.925,.177)
        p.reach(-1,(.159+.041*accent,-.319,.337+.092*accent),w,
                spin=47,flex=-6+14*accent,lift=3.3,protract=6)
        p.glance(-3*w,3.1*w*accent,4.2*w)
        p.add('Upper arm.R', yq(5.8*arc(t,31.69,32.13,35.41,36.44)))
        p.jaw(4.7*w)
        p.blink(34.42)
    elif k == 583:
        # Keep both folded arms, shift attention from neighbor to diver.
        w = arc(t,31.92,32.58,32.91,33.51)
        p.glance(-21*w,4.6*w,-4*w)
        p.eyes(-14,2.,arc(t,31.83,32.27,32.85,33.34))
        p.blink(33.22)
    elif k == 622:
        # A small free-hand answer at the near rail before following the slide.
        w = arc(t,43.84,44.59,45.04,45.87)
        p.reach(-1,(.163,-.299,.307+.043*math.sin(t*6.9)),w,
                spin=32,flex=8,lift=2,protract=6)
        p.free_arm(-1,7.9,6.3,(1.-w)*arc(t,43.46,43.77,45.89,46.09))
        p.glance(-7*w,5.3*w,-4.5*w)
        p.jaw(w*(3.5+2.3*math.sin(t*19.2)))
        p.blink(45.04)
    elif k == 614:
        w = arc(t,47.66,48.29,49.15,50.23)
        p.glance(20*w,-8.3*w,5*w)
        p.eyes(13,-6,arc(t,47.56,47.92,49.06,49.82))
        p.blink(48.2)
    elif k == 615:
        w = arc(t,48.06,48.89,49.74,50.56)
        p.glance(37*w,-12*w,2*w)
        p.eyes(12,-3,arc(t,47.98,48.33,49.66,50.25))
        p.blink(48.49)
    elif k == 618:
        w = arc(t,45.87,46.65,48.31,49.52)
        p.turn(cue(t,((46.,-24),(46.76,-19),(47.56,20),(48.21,31))),
               cue(t,((46.,11),(46.6,5),(47.19,-17),(48.15,-13))),1.7,w)
        p.blink(47.45)
    elif k in (609,610,611):
        # All three sightlines move with the last rider, at different speeds.
        delay = {609:.0,610:.257,611:.108}[k]
        v = t-delay
        w = arc(v,51.69,52.82,56.51,57.89)
        if k == 609:
            a = ((52.,-20),(54.,-16),(54.95,8),(55.43,40),(55.89,55))
            b = ((52.,21),(54.1,22),(54.63,16),(55.29,-14),(55.95,-17))
            h = arc(t,52.64,53.51,54.6,55.78)
            p.reach(-1,(.198,-.236,.367+.041*math.sin(t*3.82)),h,
                    spin=9,flex=-11,lift=5,protract=9)
            p.free_arm(-1,7.8,5.5,(1.-h)*arc(t,51.4,52.04,56.64,57.95))
            p.jaw(4*h)
        elif k == 610:
            a = ((52.,-42),(54.05,-48),(54.8,-31),(55.42,5),(55.92,37))
            b = ((52.,24),(54.1,25),(54.69,12),(55.45,-10),(55.83,-14))
        else:
            a = ((52.,-19),(54.,-22),(54.98,-5),(55.51,29),(56.,46))
            b = ((52.,15),(54.38,14),(54.8,4),(55.44,-21),(56.,-20))
        p.turn(cue(v,a),cue(v,b),2.3 if k==610 else -2.6,.928*w)
        p.eyes(.13*cue(v,a)+.88*(cue(v+.105,a)-cue(v,a)),
               .16*cue(v,b)+.74*(cue(v+.1,b)-cue(v,b)),w)
        p.blink(53.06+delay*5.1,55.66+delay)


def gallery(k, p):
    """Short exchanges that follow the camera's pass from left to right."""
    t = p.t
    if k == 131:
        # The patron in white stays planted on both hands at the rail.
        w = arc(t,35.39,35.92,36.19,36.96)
        p.glance(14*w,5.4*w,-3.9*w)
        p.eyes(9,3.5,arc(t,35.31,35.57,36.14,36.62))
        p.blink(35.61)
    elif k == 132:
        w = arc(t,36.22,36.91,37.65,38.46)
        p.glance(19*w,8*w-5.2*pulse(t,37.29,.127),3.7*w)
        p.eyes(11,3.7,arc(t,36.13,36.6,37.45,38.19))
        p.blink(37.31)
    elif k == 133:
        w = arc(t,36.61,37.34,38.06,38.88)
        p.glance(-21*w,9.7*w-5.2*pulse(t,37.71,.15),-3.8*w)
        p.eyes(-11,3.5,arc(t,36.51,36.95,37.84,38.48))
        p.jaw(w*(2.1+1.62*math.cos(17.2*(t-37.62))))
        p.blink(37.95)
    elif k == 134:
        # Emphasize one phrase in the original open-palm gesture.
        w = arc(t,37.21,37.85,39.13,39.84)
        accent = pulse(t,38.16,.155) + .74*pulse(t,38.68,.175)
        p.glance(13*w,5*w-3.94*accent,-3.7*w)
        p.eyes(10,2.5,arc(t,37.14,37.44,39.06,39.48))
        p.add('Upper arm.L', xq(-8.4*accent) @ yq(-2.8*accent))
        p.add('Hand.L',zq(8.1*accent) @ xq(-6.9*accent))
        p.jaw(2.43*accent)
        p.blink(37.56,39.13)
    elif k == 135:
        # Listen, then a small double nod. Leave the hands behind the back.
        w = arc(t,37.12,37.92,39.04,39.79)
        nod = pulse(t,38.47,.151)+.65*pulse(t,38.837,.125)
        p.glance(-11*w,3.37*w-8.1*nod,3.52*w)
        p.eyes(-12,2.8,arc(t,37.02,37.46,38.94,39.53))
        p.blink(38.47)
        p.jaw(1.97*pulse(t,38.93,.13))
    elif k == 136:
        # Brief glance to the speaking couple before looking down over the rail.
        w = arc(t,38.15,38.81,39.19,39.95)
        down = arc(t,39.45,40.09,40.58,41.35)
        p.glance(-24*w+10*down,9.71*w-5.63*down,-4.5*w+2.3*down)
        p.eyes(-15*w+7*down,5*w-6*down,
               arc(t,38.05,38.25,40.57,41.1))
        p.blink(38.35,39.55)
    elif k == 137:
        # Turn to the neighboring chair and speak. The neighbor turns later.
        w = arc(t,38.83,39.77,40.52,41.6)
        p.turn(44.,8.6-4.8*pulse(t,40.13,.16),-4.7,w)
        p.eyes(16.,4.,arc(t,38.74,39.14,40.43,41.25))
        p.jaw(arc(t,39.61,39.88,40.35,40.71) *
              (3.+2.1*math.sin(18.6*t)+.82*math.cos(26.4*t)))
        p.blink(39.07,40.83)
    elif k == 138:
        w = arc(t,39.59,40.16,40.78,41.96)
        nod = pulse(t,40.67,.164)
        p.glance(-31*w,10.83*w-6.78*nod,4.36*w)
        p.eyes(-13.,5.5,arc(t,39.51,39.84,40.66,41.53))
        p.blink(40.67)
        p.jaw(2.85*pulse(t,40.94,.183))
    elif k == 139:
        w = arc(t,39.54,40.41,41.79,42.86)
        p.glance(31*w,9.*w,-3.6*w)
        p.eyes(17.,4.,arc(t,39.47,39.76,41.69,42.42))
        p.blink(40.01)
    elif k == 140:
        w = arc(t,40.17,41.04,41.74,42.47)
        p.glance(-17*w,8.8*w-4.7*pulse(t,41.49,.18),3.3*w)
        p.eyes(-11.,2.,arc(t,40.11,40.55,41.72,42.29))
        p.blink(41.44)
        p.jaw(arc(t,40.87,41.13,41.38,41.69)*(2.6+1.94*math.sin(t*17.3)))
    elif k == 141:
        w = arc(t,39.89,40.63,41.81,42.54)
        p.glance(13*w,9.9*w-6.*pulse(t,41.8,.18),-5*w)
        p.eyes(11.,5.,arc(t,39.81,40.22,41.64,42.35))
        p.blink(41.77)
    elif k == 142:
        w = arc(t,39.71,40.42,42.01,42.72)
        accent = pulse(t,40.83,.19)+.7*pulse(t,41.38,.23)
        p.glance(-14*w,3*w-4.88*accent,2.4*w)
        p.eyes(-9.,1.,arc(t,39.6,40.19,41.84,42.55))
        p.blink(40.18)
        p.jaw(2.*accent)


def frames(a, b):
    return (int(math.floor(FPS*a))+1, int(math.ceil(FPS*b))+1)


def plan():
    events = {k:(frames(max(24.,v[0][0]-.25),v[0][3]+.15),water) for k,v in WATER.items()}
    events[546] = ((465,704),deck)
    for a,b,group in ((24,26.9,(545,550,551)),(26.94,30.5,(576,)),
                       (31.5,36.62,(559,582,583)),(43.45,46.1,(622,)),
                       (45.51,50.91,(614,615,618)),(51.27,58.46,(609,610,611))):
        events.update({k:(frames(a,b),deck) for k in group})
    for a,b,group in ((35.,37.2,(131,)),(35.91,39.16,(132,133)),
                       (36.77,40.05,(134,135)),(37.85,41.58,(136,)),
                       (38.5,42.28,(137,138)),(39.23,43.16,(139,140,141,142))):
        events.update({k:(frames(a,b),gallery) for k in group})
    return events


def apply(sc):
    """Bake only the moving actor channels on this in-memory BRINE scene."""
    roles = {}
    for group in ('longpool','saline','deck','lookout','planks','north'):
        meta = json.loads((ROOT/'geometry'/'perf'/(group+'.json')).read_text())
        roles.update({m['seed']:m['name'] for m in meta['people']})
    changed = {}
    for seed,(bounds,fn) in plan().items():
        assert seed not in (242,556,557) and (seed == 546 or bounds[0] >= 577)
        r = sc.objects[roles[seed]].parent
        perf = Actor(r)
        changed[seed] = perf.perform(seed,bounds,fn)
        perf.action.update_tag()
        r.update_tag()
    print("Nearby reactions:",len(changed),"actors,",sum(map(len,changed.values())),
          "bone channels. No changes to apparatus, roots or legs.",flush=True)
    return changed
