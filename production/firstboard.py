"""The queue at the first springboard, before the underwater passage.

Only armature keys are touched. Stature and the static marks stay constant
while the people are on camera. The two women visible through the cut keep
their original marks and proportions throughout.
"""
from math import sqrt

import numpy as np
from mathutils import Quaternion, Vector

from fitted import edit
from islanders import Actor, arc, basis, ease, pulse
from onlookers import actor

DECK = 1.23

# Shoulder width, depth and height about the walking surface, then the
# change of mark in metres. Both life savers keep their posts. The frames
# are past the right edge of the moving frame, including the nearer arm.
MARKS = {
    530: ((.961, .982, 1.028), (.458, -.176), 352),
    531: ((1.045, 1.067, .966), (0., 0.), 359),
    533: ((.956, .983, .975), (.037, -.041), 402),
    534: ((1.091, 1.089, .956), (.188, -.057), 391),
    535: ((.984, .969, 1.031), (.569, -.016), 402),
    536: ((1.068, 1.052, .993), (0., 0.), 408),
    537: ((1.041, 1.034, .963), (.152, -.055), 417),
    538: ((.967, .971, 1.053), (-.054, .018), 423),
}


def transfer(f):
    """Shift toward the forward foot as the board dips, then straighten."""
    wait = arc(f, 281., 306., 317., 339.)
    ready = arc(f, 359., 386., 395., 416.)
    crouch = pulse(f, 391.7, 6.8) * ready
    return Vector((.043*wait - .084*ready,
                   .009*wait - .027*ready,
                   -.004*wait - .009*ready - .026*crouch))


def plant(p, shift):
    """Bend the knees under the translated pelvis, retaining each foot pose."""
    if shift.length_squared < 1.e-13:
        return
    old = p.source_pose()
    for suffix in ('.L', '.R'):
        thigh, shin, foot = ('Thigh'+suffix, 'Shin'+suffix, 'Foot'+suffix)
        a = old.pos(shin) - old.pos(thigh)
        b = old.pos(foot) - old.pos(shin)
        to_ankle = a + b - shift
        distance = to_ankle.length
        assert abs(a.length - b.length) < distance < a.length + b.length
        axis = to_ankle.normalized()
        # Keep the knee in its original bending plane as the ankle angle changes.
        line = (a+b).normalized()
        front = a - line*line.dot(a)
        pole = (front - axis*axis.dot(front)).normalized()
        along = (distance**2 + a.length_squared - b.length_squared)/(2.*distance)
        upper = axis*along + pole*sqrt(max(0., a.length_squared - along**2))
        lower = to_ankle - upper
        up = basis(upper, -lower) @ basis(a, -b).inverted() @ old.absolute(thigh)
        low = basis(lower, upper) @ basis(b, a).inverted() @ old.absolute(shin)
        p.authored[thigh] = p.absolute('Pelvis').inverted() @ up
        p.authored[shin] = up.inverted() @ low
        p.authored[foot] = low.inverted() @ old.absolute(foot)


def cues(k, p):
    f = p.frame
    if k == 530:
        # A little farther from the edge, looking back at the seated bather.
        reply = arc(f, 244., 271., 291., 322.)
        p.glance(-7.6*reply, -1.8*reply, -2.2*reply)
    elif k == 536:
        # The man he checks on is now farther up the queue.
        check = arc(f, 284., 312., 330., 357.)
        hold = ease(f, 419., 404.)
        p.weight(12.8*check, .9*check, -1.6*check,
                 fixed={1:(.025*hold, -.019*hold, .002*hold)}, free=(-1,))
        p.glance(6.4*check, 1.6*check, 2.4*check)
    elif k == 537:
        # The right hand still waves. He loads his front leg and draws his
        # left hand in as the board flexes. Both palms clear the thighs on
        # the way into the existing half-frame applause keys.
        plant(p, transfer(f))
        wait = arc(f, 286., 307., 316., 338.)
        face = arc(f, 368., 387., 399., 417.)
        dip = pulse(f, 392.1, 6.2)*face
        breath = pulse(f, 399.8, 4.5)*face
        yaw = 8.1*wait - 17.6*face
        lean = 3.1*wait + 6.9*face + 4.8*dip - 3.4*breath
        cant = -4.2*wait + .9*face
        p.weight(yaw, lean, cant, free=(-1, 1))
        p.glance(-.71*yaw, .91*lean - 2.7*dip + 1.8*breath, -.67*cant)
        gather = arc(f, 371., 388., 398., 415.)
        swing = arc(f, 396., 404., 410., 418.)
        p.clear(-1, 9.8, 8.3, swing)
        p.clear(1, 9.6, 8.7, swing*(1.-gather))
        p.reach(1, (.187 + .021*breath, -.298 - .036*dip,
                    .158 + .074*breath + .026*dip), gather,
                pole=(.82,.26,-1.), lift=2.7, protract=6.2,
                spin=-17., flex=-3.7 + 6.1*breath)
    elif k == 540:
        # She inclines toward her friend, then shifts away to see the water.
        listen = arc(f, 288., 316., 336., 362.)
        see = arc(f, 360., 381., 401., 425.)
        yaw = -6.7*listen + 8.1*see
        lean = 3.8*listen + 2.9*see
        cant = -5.1*listen + 4.6*see
        p.weight(yaw, lean, cant, fixed=(1,), free=(-1,))
        p.glance(-.68*yaw, .84*lean, -.54*cant)
    elif k == 541:
        # As she looks down she shakes the water from her left fingers.
        # Her original right-hand reply has already started to subside.
        bend = arc(f, 375., 392., 401., 422.)
        lift = arc(f, 372., 390., 399., 418.)
        flick = pulse(f, 395.4, 3.1)*lift
        p.weight(-8.2*bend, 6.4*bend, -5.3*bend, free=(1,-1))
        p.glance(4.7*bend, 3.1*bend, 2.3*bend)
        p.reach(1, (.19, -.304-.034*flick, .133-.051*flick), lift,
                pole=(.73,.32,-1.), spin=-31.-18.*flick,
                lift=2.4, protract=5.1, flex=-3.2-12.7*flick, turn=-4.9*flick)


def place(perf, k):
    size, move, leave = MARKS[k]
    finish = min(431, leave+12)
    action = perf.action

    def amount(f):
        return ease(f, finish, leave)

    def delta(f):
        if k != 537 or not (281. < f < 416.):
            return Vector((0.,0.,0.))
        # Translation goes through the same local stretch and facing as
        # the posed leg chains. This leaves the soles fixed on the planks.
        curves = perf.lookup.get('rotation_quaternion')
        rot = Quaternion(tuple(c.evaluate(f) for c in curves)) if curves else perf.rig.rotation_quaternion
        return rot.normalized() @ Vector(tuple(x*s for x,s in zip(transfer(f),size)))

    for i in range(3):
        scale = action.fcurves.find('scale', index=i)
        if scale is None:
            assert abs(perf.rig.scale[i] - 1.) < .00001
            scale = action.fcurves.new('scale', index=i)
            saved = {}
        else:
            saved = {q.co.x:q.co.y for q in scale.keyframe_points}
            assert all(abs(y - 1.) < .00001 for f,y in saved.items() if f <= finish)
            assert abs(scale.evaluate(finish) - 1.) < .00001
        frames = {1., *range(leave,finish+1)}
        scales = {f:y for f,y in saved.items() if f>finish}
        scales.update({f:1.+amount(f)*(size[i]-1.) for f in frames})
        edit(scale, scales.items(), 'LINEAR')

        c = perf.lookup['location'][i]
        locations = {q.co.x:q.co.y for q in c.keyframe_points}
        if k == 537:
            frames.update(np.arange(281.,416.5,.5))
        for f in frames:
            locations.setdefault(float(f), c.evaluate(f))
        for f,value in locations.items():
            if f >= finish:
                continue
            offset = move[i] if i<2 else (value-DECK)*(size[2]-1.)
            locations[f] = value + amount(f)*offset + delta(f)[i]
        edit(c, locations.items(), 'LINEAR')


def apply(sc):
    windows = {530:(242,325), 536:(1,422), 537:(278,420),
               540:(286,427), 541:(370,424)}
    changed = {}
    for k in (*MARKS,540,541):
        perf = Actor(actor(sc,k).parent,None)
        if k in windows:
            changed[k] = perf.perform(k,windows[k],cues)
        if k in MARKS:
            place(perf,k)
        perf.action.update_tag()
        perf.rig.update_tag()
    print('First springboard',len(MARKS),'standing marks,',
          sum(map(len,changed.values())),'animated channels',flush=True)
    return changed
