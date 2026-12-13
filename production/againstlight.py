"""Spectators beside the north slide, for the interval F653–778.

Call apply(scene) after highsun.apply(scene) on SURF. All times are at
24 fps. The apparatus, the rider and the other swimmers remain unchanged.
"""
from math import exp
from pathlib import Path

import numpy as np
from mathutils import Quaternion, Vector

from firstboard import plant
from fitted import edit
import highsun as H
from islanders import Pose, arc, ease, pulse, xq, yq, zq
from onlookers import actor, company
from signallead import Patron


ROOT = Path(__file__).resolve().parent
FIRST, LAST = 653, 778
DECK = (556, 557, 558, 559, 560)
BALCONY = tuple(range(570, 585))
STANDING = DECK + BALCONY
WET_BOARDS = 'On the wet boards'
THUMB = 'Tucked thumb • right'
RIDER = 79


def settle(k, f):
    """Settle the foot pads on the same boards used in the following shot."""
    return ease(f, FIRST, 666.)*(1.-(1.-H.activation(LAST, H.support(k)))*ease(f, 773., LAST))


def pressure(k, f):
    if k not in DECK:
        return 0.
    return -H.COMPRESSION*(settle(k, f)-H.activation(f, H.support(k)))


# Each row gives the approach, hold and release of a weight transfer,
# followed by its displacement in the bather's local axes in millimetres.
# The knee solver accounts for the entire displacement at both ankles.
STEPS = {
    570: ((653, 670, 675, 692, -48, 14, -8), (677, 693, 699, 721, 53, -19, -18)),
    571: ((654, 670, 676, 690, 49, -24, -14), (674, 691, 697, 719, -74, 19, -8)),
    572: ((653, 670, 681, 702, 62, -30, -28), (680, 702, 712, 735, -46, -17, -20)),
    573: ((654, 675, 678, 697, -58, 21, -11), (677, 697, 706, 739, 69, -31, -28)),
    574: ((653, 671, 677, 695, 29, -41, -54), (677, 697, 706, 733, -63, -31, -34)),
    575: ((654, 673, 680, 701, -62, -11, -24), (679, 699, 710, 745, 65, -20, -9)),
    576: ((653, 671, 684, 702, -91, 31, -61), (680, 698, 710, 741, -33, -60, -37)),
    577: ((654, 673, 685, 704, 84, -40, -10), (685, 703, 712, 740, 32, -57, -30)),
    578: ((653, 671, 680, 704, -56, 17, -10), (678, 701, 711, 740, 71, -33, -28)),
    579: ((653, 674, 679, 695, 66, -22, -24), (678, 695, 715, 743, -53, 23, -12)),
    580: ((653, 671, 683, 709, 16, -55, -93), (685, 706, 720, 744, -65, -26, -21)),
    581: ((653, 669, 678, 697, 67, -22, -10), (677, 698, 718, 744, -79, 18, -22)),
    582: ((654, 673, 684, 704, -77, -17, -12), (685, 707, 718, 742, 55, -34, -27)),
    583: ((653, 674, 679, 695, 53, 15, -8), (677, 695, 714, 741, -64, -27, -19)),
    584: ((653, 674, 687, 704, -41, 19, -11), (687, 707, 714, 743, 59, -26, -34)),
    556: ((653, 671, 679, 704, 69, -26, -16), (683, 706, 714, 736, -55, 27, -11),
          (709, 731, 738, 757, 59, -32, -29), (735, 755, 759, 778, -47, 22, -9)),
    557: ((653, 670, 683, 701, -54, -18, -16), (681, 703, 711, 732, 67, 22, -12),
          (707, 727, 734, 752, -48, -33, -23), (734, 753, 762, 778, 53, 12, -9)),
    558: ((654, 670, 679, 698, 38, 19, -7), (678, 699, 714, 734, -71, -23, -16),
          (715, 734, 741, 762, 49, -41, -36), (738, 760, 765, 778, -47, 14, -8)),
    559: ((653, 676, 685, 704, 66, 7, -14), (682, 706, 714, 733, -49, 8, -11),
          (710, 729, 733, 752, 48, -32, -21), (734, 754, 760, 778, 45, -12, -11)),
    560: ((653, 668, 681, 700, -61, -26, -14), (680, 701, 709, 731, 48, -33, -18),
          (710, 730, 739, 759, -49, 16, -16), (736, 755, 763, 778, -63, -34, -23)),
}


def balance(k, f):
    v = Vector((0., 0., 0.))
    for a, b, c, d, x, y, z in STEPS[k]:
        v += Vector((x, y, z))*(.001*arc(f, a, b, c, d))
    if k in HOLD:
        v *= ease(f, FIRST, 665.+(k*5)%7)
    return v


def point(p, local):
    loc, rot = p.world()
    return loc + rot @ H.scaled(local, H.stretch(p.actor, p.frame))


def relative(p, mark):
    loc, rot = p.world()
    return H.unscaled(rot.inverted() @ (mark-loc), H.stretch(p.actor, p.frame))-p.shift


class Eyes:
    """A first rehearsal lets a speaker address the other person's shifted face."""
    def __init__(self, rider):
        self.tracks = {RIDER: rider}

    def prepare(self, players, refine=True):
        for k, a in players.items():
            track = []
            for f in range(FIRST, LAST+1):
                p = Pose(a, float(f))
                eye = (p.pos('Eye.L')+p.pos('Eye.R'))*.5
                track.append(point(p, eye+balance(k, f)))
            self.tracks[k] = track
        if not refine:
            return
        result = {}
        for k, a in players.items():
            if k not in CONTACTS:
                continue
            track = []
            for f in range(FIRST, LAST+1):
                p = Pose(a, float(f))
                stage(k, p)
                eye = (p.pos('Eye.L')+p.pos('Eye.R'))*.5
                track.append(point(p, eye+p.shift))
            result[k] = track
        self.tracks.update(result)

    def at(self, target, f):
        if isinstance(target, tuple):
            return Vector(target)
        track = self.tracks[target]
        t = min(max(f-FIRST, 0.), len(track)-1.0001)
        i = int(t)
        return track[i].lerp(track[i+1], t-i)


def flight(rider):
    # Just a sightline. No keys on the rider are changed.
    track = []
    for f in range(FIRST, LAST+1):
        p = Pose(rider, float(f))
        v = point(p, p.pos('Head')*.732+p.pos('Chest')*.268)
        v.z = max(v.z, .13)
        track.append(v)
    return track


def look(p, target, times, *, delay=.7, cant=0., nod=0., gaze=.82):
    H.watch(p, target, times, delay=delay, cant=cant, nod=nod, gaze=gaze)


def reach(p, s, wrist, w, *, pole, lift=1., protract=5., spin=-15., flex=-3., turn=0.):
    """Keep a few degrees of flexion as the free arm nears full extension."""
    if w < 1.e-5:
        return
    names, upper, lower = p.actor.arms[s][:3]
    clavicle, arm = names[:2]
    q = p.absolute('Chest') @ zq(-s*protract) @ yq(-s*lift)
    bones = p.actor.data.bones
    shoulder = p.pos(clavicle)+q @ (bones[arm].head_local-bones[clavicle].head_local)
    dest = Vector((wrist[0]*s, wrist[1], wrist[2]))*p.actor.scale
    length = (dest-shoulder).length
    miss = length-(upper+lower-.021)
    draw = .5*(miss+(miss*miss+.00046)**.5)
    v = dest.lerp(shoulder, draw/length)/p.actor.scale
    p.reach(s, (s*v.x, v.y, v.z), w, pole=pole, lift=lift, protract=protract,
            spin=spin, flex=flex, turn=turn)


def rest(p, s, w=1., *, side=.299, front=.125, high=.017, spin=-9., flex=-4., turn=0.):
    reach(p, s, (side, -front, high), w, pole=(.49, 1., -.32),
            lift=-1.7, protract=-1.4, spin=spin, flex=flex, turn=turn)


def hip(p, s, w=1., *, side=.238, front=.125, high=.14, spin=4., flex=-26.):
    reach(p, s, (side, -front, high), w, pole=(1., 1.31, -.18),
            protract=-2.9, spin=spin, flex=flex, lift=-1.7)


def close(p, s, where, spot, w, **options):
    """Wrist target attached to the moving ribs or face."""
    v = (p.pos(where)+p.absolute(where) @ Vector(spot))/p.actor.scale
    reach(p, s, (s*v.x, v.y, v.z), w, **options)


# The wood top runs along X. The palms rest on the front lip.
HOLD = {572: (4.241, 3.814), 574: (8.071, 7.752), 580: (15.410, 15.019)}


def handhold(k, s, x, f):
    height = 5.8077 if k == 574 else 5.8072
    if k == 572 and s > 0:
        height += .0012*arc(f, 655., 660., 666., 671.)
    return Vector((x, 81.278, height))


def lean(p, k, yaw, pitch, cant):
    p.body(yaw, pitch, cant)
    # Keep the plane of the palm still while the elbow bends outward.
    for s, side, x in zip((1, -1), ('.L', '.R'), HOLD[k]):
        palm = handhold(k, s, x, p.frame)
        v = relative(p, palm)/p.actor.scale
        aim = p.source_pose().absolute('Hand'+side)
        p.reach(s, (s*v.x, v.y, v.z), 1., pole=(.91, 1.12, -.38),
                lift=-5., protract=7.8, spin=-63.)
        p.blend('Hand'+side, p.absolute('Forearm'+side).inverted() @ aim, 1.)


def land_palms(p, source, k, weight):
    """Seat the hand through a blend without sending an elbow through the rail."""
    if weight < .000001 or weight > .999999:
        return
    for s, side, x in zip((1, -1), ('.L', '.R'), HOLD[k]):
        if s < 0 and ((k == 572 and p.frame < 699.) or (k == 580 and p.frame < 712.)):
            continue
        a, b, c, hand = ('Collar'+side, 'Upper arm'+side, 'Forearm'+side, 'Hand'+side)
        rest = source.pos(hand)-p.shift
        rail = relative(p, handhold(k, s, x, p.frame))
        dest = rest.lerp(rail, weight)
        if k == 574 and s > 0:
            # Lift the fingers clear of the post as this grip slides inwards.
            dest.z += .062*(4.*weight*(1.-weight))**1.45
        origin, elbow, palm = p.pos(b), p.pos(c), p.pos(hand)
        upper, lower = elbow-origin, palm-elbow
        axis = (dest-origin).normalized()
        distance = min((dest-origin).length, upper.length+lower.length-.000009-.00189*weight**2)
        out = Vector((.91*s, 1.12, -.38)) if k == 574 else upper
        pole = (out-axis*axis.dot(out)).normalized()
        reach = (distance**2+upper.length_squared-lower.length_squared)/(2.*distance)
        arm = axis*reach + pole*max(0., upper.length_squared-reach**2)**.5
        fore = axis*distance-arm
        u = upper.rotation_difference(arm) @ p.absolute(b)
        v = lower.rotation_difference(fore) @ p.absolute(c)
        p.authored[b] = p.absolute(a).inverted() @ u
        p.authored[c] = u.inverted() @ v
        p.authored[hand] = v.inverted() @ source.absolute(hand)


def listening(p):
    """Back on one leg. A short reply to the man next to him."""
    f = p.frame
    hear = arc(f, 654., 672., 676., 692.)
    answer = arc(f, 672., 685., 690., 715.)
    no = pulse(f, 678.7, 2.95)
    p.body(24.*hear-5.4*answer, -5.7*hear+6.1*answer, -5.2*hear+3.3*answer)
    hip(p, 1, side=.248-.026*hear, front=.127-.033*hear, high=.137+.033*hear,
        spin=7.+8.*hear, flex=-26.-8.*hear)
    rest(p, 1, arc(f, 677., 690., 711., 738.), side=.296, front=.119)
    rest(p, -1, side=.29-.014*answer, front=.096+.013*answer, high=.024+.129*answer)
    look(p, 571, (654., 667., 692., 716.), nod=3.1-7.6*no,
         cant=5.2*hear-2.9*no, gaze=.78)
    p.lids(669.)
    p.say((679.3, 5.6, 2.7), (684.2, 7.4, 3.1))


def speaker(p):
    """Measure a distance with the palm and break off at the sound of a call."""
    f = p.frame
    speak = arc(f, 654., 669., 677., 694.)
    hear = arc(f, 673., 693., 700., 723.)
    accent = pulse(f, 675.5, 3.7)
    give = arc(f, 656., 669., 680., 696.)
    p.body(-14.4*speak+47.5*hear, 7.2*speak-8.6*hear, 8.2*speak-7.4*hear)
    rest(p, 1, side=.281+.053*hear, front=.117+.14*hear, high=.014+.032*speak)
    rest(p, -1, side=.29, front=.132)
    reach(p, -1, (.293+.047*accent, -.314-.055*accent, .246+.076*accent),
            give, pole=(.42, .51, -1.), spin=66.+23.*accent,
            flex=6.1*accent-3.8, turn=8.7, lift=4.2, protract=9.6)
    look(p, 570, (653., 666., 697., 706.), nod=1.5-6.8*accent, cant=-6.6)
    look(p, 572, (673., 698., 705., 722.), cant=5.4, nod=1.8)
    p.say((664.1, 4.6, 2.7), (669.6, 7.9, 3.2), (675.1, 6.8, 2.6), (679.1, 3.3, 2.8))
    p.lids(683.8)


# The finger pads run along the arc of the brow in head-local axes.
BRUSH = Quaternion((.071865, -.760416, .503071, .404379)).normalized()


def wipe(p):
    """One hand leaves the rail to brush away water at the temple."""
    f = p.frame
    left = arc(f, 653., 670., 679., 700.)
    right = arc(f, 679., 698., 712., 735.)
    up = arc(f, 653., 673.5, 680., 704.)
    sweep = ease(f, 671.5, 681.)
    lean(p, 572, -7.1*left+6.4*right, 4.7*left+3.8*right, 5.6*left-3.2*right)
    look(p, (4.97, 76.08, .31), (653., 670., 679., 696.), nod=-4.6, cant=-6.7)
    look(p, RIDER, (681., 700., 719., 737.), delay=3.8, cant=3.9)
    p.lids(674.3, 701., squint=.37*left)
    # Lead with the knuckles as the fingers unhook from the wood.
    base = relative(p, Vector((HOLD[572][1], 81.278, 5.8072)))
    spot = Vector((-.173-.046*sweep, -.1128+.048*sweep, .031+.048*sweep))
    end = p.pos('Head')+p.absolute('Head') @ spot
    v = base.lerp(end, up)+Vector((-.112, -.04, .118))*(4.*up*(1.-up))
    v /= p.actor.scale
    reach(p, -1, (-v.x, v.y, v.z), arc(f, 653., 662., 688., 701.),
            pole=(.68, .38, -1.), spin=-11.-24.*up,
            turn=7.4*up, flex=10.6*up, lift=6.9*up, protract=6.+2.6*up)
    aim = p.absolute('Head') @ zq(-33.-9.*sweep) @ yq(-1.) @ xq(-1.) @ BRUSH
    p.blend('Hand.R', p.absolute('Forearm.R').inverted() @ aim, arc(f, 662., 672., 681., 696.))


def onlooker(p):
    """Check on a friend before turning towards the chute."""
    f = p.frame
    near = arc(f, 654., 674., 678., 697.)
    turn = arc(f, 678., 697., 708., 735.)
    ask = pulse(f, 680.4, 3.2)
    p.body(-34.8*near+25.1*turn, -7.4*near+8.6*turn, -7.1*near+6.8*turn)
    rest(p, 1, side=.294, front=.147+.052*near, high=.018+.046*near)
    rest(p, -1, side=.279+.036*ask, front=.156+.064*near, high=.018+.052*near)
    p.shrug(-1, 4.8*ask, -2.*ask)
    look(p, 572, (653., 669., 707., 714.), cant=-8.6, nod=3.6-7.8*ask)
    look(p, RIDER, (681., 707., 716., 736.), delay=2.6, cant=5.6, nod=1.4)
    p.say((673.2, 4.7, 3.7), (680., 8.2, 3.1), (685., 4.1, 3.2))
    p.lids(689.2)


def braced(p):
    """Switch supporting elbows while the neighbour speaks into his ear."""
    f = p.frame
    near = arc(f, 653., 671., 678., 698.)
    look_down = arc(f, 677., 696., 709., 735.)
    dip = pulse(f, 680.2, 3.2)
    lean(p, 574, 8.7*near-5.5*look_down, 1.6*near+6.6*look_down,
         1.8*near+4.6*look_down)
    look(p, 575, (654., 670., 699., 707.), nod=4.6-8.4*dip, cant=-9., gaze=.88)
    look(p, RIDER, (678., 699., 717., 735.), delay=1.6, nod=3.1, cant=4.7)
    p.lids(667.4, 686.8, squint=.14*look_down)
    p.say((680., 4.9, 2.3), (684.7, 4.7, 2.55))


def aside(p):
    """Half-turn to share a remark, then look back across the open rail."""
    f = p.frame
    talk = arc(f, 653., 670., 678., 697.)
    back = arc(f, 673., 695., 712., 740.)
    beat = pulse(f, 669.7, 3.7)
    p.body(-38.*talk+17.1*back, 7.9*talk-5.6*back, -10.*talk+4.8*back)
    hip(p, 1, side=.232, front=.117+.012*talk, high=.134+.025*back, spin=5., flex=-25.)
    rest(p, -1, side=.31, front=.156+.056*back, high=.018+.011*back)
    reach(p, -1, (.218+.053*beat, -.294-.036*beat, .343+.055*beat),
            arc(f, 654., 665., 673., 690.), pole=(.44, .26, -1.),
            spin=14.2+31.*beat, lift=6.3, protract=8., flex=5.8, turn=6.1)
    look(p, 574, (653., 667., 697., 706.), nod=2.3-5.9*beat, cant=8.8)
    look(p, RIDER, (673., 697., 719., 740.), delay=2.75, cant=-6.8, nod=3.5)
    p.say((667.4, 4.4, 3.1), (673.5, 8., 3.3), (678.6, 5.4, 2.1), (701., 3.3, 4.8))
    p.lids(705.1, squint=.19*talk)


def starter(p):
    """A crouch, a lifted arm and a downward sweep as the rider leaves."""
    f = p.frame
    wait = arc(f, 653., 669., 679., 696.)
    go = arc(f, 673., 691., 693., 711.)
    bend = arc(f, 688., 705., 712., 738.)
    clap = pulse(f, 688.8, 2.7)
    p.body(-9.2*wait-12.3*go+4.8*bend,
           -5.9*wait-6.1*go+7.7*bend, -15.2*wait-7.4*go+4.7*bend)
    rest(p, 1, side=.296+.048*go, front=.118-.046*go+.067*bend,
         high=.014+.063*go+.035*bend, spin=-13.-18.*go)
    rest(p, -1, side=.294, front=.176+.14*bend, high=.048+.064*bend)
    reach(p, -1, (.38+.036*wait+.032*go, -.251+.057*go-.075*clap,
                 .213+.077*wait+.583*go-.054*clap),
            arc(f, 664., 682., 693., 710.), pole=(.72, .35, -1.),
            spin=-18.-42.*go+16.*clap, lift=5.8+11.1*go, protract=9.3,
            turn=-4.2+9.1*clap, flex=6.1+4.2*go)
    look(p, RIDER, (653., 669., 719., 740.), delay=1.3, cant=5.7*wait-4.8*bend,
         nod=3.2*wait-6.4*clap)
    p.lids(701.6, squint=.09*wait)


def peering(p):
    """Look past the shoulder of the starter from a second row."""
    f = p.frame
    see = arc(f, 653., 673., 688., 709.)
    lean_in = arc(f, 681., 704., 714., 742.)
    p.body(4.1*see+5.2*lean_in, -5.3*see+4.6*lean_in, 12.6*see+6.7*lean_in)
    folded(p, 1.)
    look(p, RIDER, (656., 673., 721., 743.), delay=3.6, cant=6.2*see-6.8*lean_in,
         nod=3.1-6.2*pulse(f, 690.4, 3.6))
    p.lids(683.7, 707.6, squint=.19*see)
    p.say((687., 4.1, 2.6), (692., 5.6, 3.1))


def folded(p, w):
    p.clear(1, 7.8, 26.1, w)
    p.clear(-1, .45, 17.2, w)
    q = p.absolute('Upper arm.R').inverted() @ p.absolute('Chest')
    p.add('Forearm.R', q @ yq(14.*w) @ q.inverted())
    for side, turn, pitch in (('.L', -18., -15.5), ('.R', 2., 11.)):
        q = p.absolute('Forearm'+side).inverted() @ p.absolute('Chest')
        p.add('Hand'+side, q @ zq(turn*w) @ yq(pitch*w) @ q.inverted())


def check_line(p):
    """At the head of the chute. Hold the queue until the rider is clear."""
    f = p.frame
    wait = arc(f, 653., 670., 681., 702.)
    follow = arc(f, 679., 699., 716., 741.)
    palm = arc(f, 654., 666., 677., 694.)
    settle_arm = pulse(f, 675.1, 3.6)
    p.body(-6.4*wait+4.1*follow, -5.1*wait+5.9*follow, -4.2*wait+4.6*follow)
    rest(p, -1, side=.287-.011*wait, front=.096+.064*follow, high=.019+.061*follow)
    hip(p, 1, side=.241, front=.111, high=.147+.041*follow, spin=11., flex=-20.)
    reach(p, 1, (.408+.046*settle_arm, -.182-.012*settle_arm, .452-.067*settle_arm),
          palm, pole=(.52, .81, -1.), lift=3.7, protract=6.3,
          spin=-58.+21.*settle_arm, flex=-32., turn=-8.4)
    look(p, 576, (653., 666., 688., 699.), nod=3.-6.7*pulse(f, 673., 2.8), cant=-6.1)
    look(p, RIDER, (670., 688., 725., 747.), delay=1.25, nod=2.4, cant=4.3*follow)
    p.say((668., 5.6, 2.9), (673.6, 7.9, 3.7), (679., 4.2, 2.3))


def point_it_out(p):
    """Indicate the rider's path. The forefinger leads the hand down the chute."""
    f = p.frame
    see = arc(f, 653., 669., 678., 704.)
    drop = arc(f, 680., 701., 714., 737.)
    tip = pulse(f, 688.2, 4.3)
    sweep = arc(f, 668., 688., 696., 717.)
    p.body(19.1*see+7.8*drop, 2.7*see+9.3*drop, 6.4*see-6.1*drop)
    rest(p, 1, side=.292+.045*see, front=.143+.068*drop, high=.017+.06*drop)
    rest(p, -1, side=.311, front=.124, high=.024+.041*drop)
    reach(p, 1, (.283-.178*drop+.051*tip, -.454-.121*drop-.059*tip, .354-.274*drop-.035*tip),
          sweep, pole=(.57, .38, -1.), lift=5.4-4.1*drop, protract=11.,
          spin=-29.-16.*tip+7.*drop, flex=-3.1+6.2*tip, turn=-7.1*drop)
    look(p, 580, (653., 676., 699., 706.), nod=2.9, cant=5.1)
    look(p, RIDER, (676., 699., 713., 733.), delay=2.3, cant=-6.8*see+2.9*drop,
         nod=-3.1*tip+1.4)
    look(p, 578, (706., 720., 722., 741.), nod=-3.8, cant=6.3)
    p.lids(712.1, squint=.14*see)
    p.say((709., 6.1, 3.9), (716.4, 4.2, 3.1))


def duck(p):
    """Look round the raised hand next door, then put weight through both arms."""
    f = p.frame
    listen = arc(f, 653., 671., 683., 709.)
    low = arc(f, 685., 707., 719., 744.)
    check = pulse(f, 682., 3.6)
    lean(p, 580, -8.*listen+7.3*low, 12.*listen+9.3*low, -3.*listen-4.1*low)
    # Lean onto the right forearm. The fingers clear the rail first.
    place = arc(f, 654., 672., 682., 704.)
    a = Vector((15.019, 81.278, 5.8072))
    b = Vector((15.139, 81.055, 5.68))
    mark = a.lerp(b, place)
    mark.z += .083*4.*place*(1.-place)+.058*arc(f, 653., 658., 659., 665.)
    v = relative(p, mark)/p.actor.scale
    reach(p, -1, (-v.x, v.y, v.z), arc(f, 653., 661., 693., 702.),
          pole=(.35, .31, -1.), lift=-6., protract=13., spin=-38., turn=-5., flex=17.)
    flat = p.absolute('Forearm.R').inverted() @ p.source_pose().absolute('Hand.R')
    p.blend('Hand.R', flat, 1.-arc(f, 659., 669., 690., 700.))
    look(p, 579, (653., 670., 677., 695.), cant=-8.1, nod=4.1-8.3*check)
    look(p, RIDER, (678., 697., 724., 746.), cant=3.1, nod=5.6, delay=3.1)
    p.lids(684.6, 718., squint=.17*low)
    p.say((679.3, 6.3, 3.1), (685., 4.9, 2.7))


def remark(p):
    """Finish a story, the back of the wrist turning on the last word."""
    f = p.frame
    talk = arc(f, 653., 669., 678., 698.)
    turn = arc(f, 675., 697., 715., 742.)
    accent = pulse(f, 674.6, 4.2)
    p.body(21.3*talk-14.7*turn, -8.9*talk-3.1*turn, 8.1*talk-6.7*turn)
    hip(p, 1, side=.243, front=.11+.023*turn, high=.148+.018*turn,
        spin=10., flex=-24.)
    rest(p, -1, side=.302, front=.154+.053*turn, high=.013+.051*turn)
    reach(p, -1, (.121+.079*accent, -.361-.054*accent, .197+.118*accent),
          arc(f, 655., 669., 679., 697.), pole=(.68, .51, -1.),
          lift=3.1, spin=31.-43.*accent, protract=9.5, flex=-4.+12.*accent, turn=5.3)
    look(p, 582, (653., 666., 708., 716.), cant=3.4, nod=3.9-4.2*accent)
    look(p, RIDER, (675., 708., 726., 747.), delay=3.6, nod=5.6, cant=1.5)
    p.say((665.2, 6.3, 2.8), (670., 4.5, 2.4), (675., 7.9, 4.2))
    p.lids(708., squint=.18*talk)


def mirth(p):
    """A short laugh, shoulders catching the breath before the head comes down."""
    f = p.frame
    join = arc(f, 654., 672., 684., 704.)
    inspect = arc(f, 684., 706., 715., 741.)
    laugh = pulse(f, 678.4, 3.4) + .69*pulse(f, 684.1, 3.6)
    p.body(-15.2*join-2.6*inspect, -7.8*join-6.1*laugh+4.9*inspect, -4.1*join+5.2*inspect)
    rest(p, 1, side=.332+.037*laugh, front=.171+.131*inspect, high=.018+.056*inspect)
    rest(p, -1, side=.321, front=.211+.103*inspect, high=.038+.047*inspect)
    close(p, -1, 'Chest', (-.219+.055*laugh, -.288-.021*laugh, -.128+.076*laugh),
          arc(f, 656., 676., 685., 702.), pole=(.68, .3, -1.),
          lift=3.4+4.1*laugh, protract=10.1, spin=-18., turn=-6., flex=9.6)
    p.shrug(1, 5.7*laugh, 2.4*laugh)
    look(p, 581, (653., 670., 682., 697.), nod=1.1+7.7*laugh, cant=-7.6)
    look(p, RIDER, (687., 704., 721., 742.), delay=4.2, nod=2.1, cant=8.6)
    p.lids(673.9, squint=.43*join+.23*laugh)
    p.say((677.3, 8.8, 3.1), (683.1, 10.3, 3.3), (687.7, 5.4, 3.5))


def neighbour(p):
    """Shift the folded arms and lean towards the source of the laugh."""
    f = p.frame
    listen = arc(f, 656., 678., 684., 704.)
    see = arc(f, 685., 705., 714., 742.)
    rise = pulse(f, 685., 5.1)
    p.body(-4.1*listen-7.6*see, -7.2*listen+4.3*see, -8.8*listen+3.6*see)
    p.clear(1, 8.+2.6*rise, 24.9+1.3*rise, 1.)
    p.clear(-1, .4, 17.+.9*rise, 1.)
    q = p.absolute('Upper arm.R').inverted() @ p.absolute('Chest')
    p.add('Forearm.R', q @ yq(10.) @ q.inverted())
    for side, turn, pitch in (('.L', -14.5+8.*rise, -16.5), ('.R', -2.7, 18.)):
        q = p.absolute('Forearm'+side).inverted() @ p.absolute('Chest')
        p.add('Hand'+side, q @ zq(turn) @ yq(pitch) @ q.inverted())
    look(p, 582, (655., 676., 686., 701.), nod=.6-6.4*rise, cant=8.7)
    look(p, RIDER, (688., 703., 723., 744.), delay=4.3, cant=-4.8)
    p.lids(695.2, squint=.19*listen)
    p.say((683., 4.2, 3.3), (688.3, 6.8, 3.2), (693.2, 3.6, 2.1))


def stretch(p):
    """Shake out a wrist and roll one shoulder on the far side of the board."""
    f = p.frame
    back = arc(f, 653., 674., 686., 705.)
    dip = arc(f, 684., 704., 716., 744.)
    roll = pulse(f, 687.1, 5.4)
    flick = pulse(f, 697.1, 4.2)
    p.body(14.2*back-21.8*dip, -6.3*back+6.9*dip, -5.7*back+8.7*dip)
    rest(p, 1, side=.275+.059*back, front=.103+.021*dip, high=.024+.093*dip)
    rest(p, -1, side=.294, front=.123, high=.029+.043*dip)
    reach(p, -1, (.317+.073*flick, -.161-.061*roll, .071+.119*roll-.046*flick),
          arc(f, 665., 682., 697., 715.), pole=(.54, .46, -1.), lift=4.7+7.7*roll,
          protract=6.3-5.2*roll, spin=19.-41.*flick, flex=-7.+23.*flick, turn=8.4*roll)
    p.shrug(1, -4.8*roll+3.8*flick, 1.9*roll)
    look(p, (23.6, 79.1, 2.4), (654., 670., 708., 718.), nod=3.1, cant=-4.6)
    look(p, RIDER, (679., 708., 725., 746.), delay=3.9, cant=6.1)
    p.lids(678.3, 710.4, squint=.23*dip)


EAST = {578: check_line, 579: point_it_out, 580: duck, 581: remark,
        582: mirth, 583: neighbour, 584: stretch}


def blue_jersey(p):
    """Stay with the rider. Turn and nod to the neighbour at the splash."""
    f = p.frame
    see = arc(f, 653., 671., 681., 703.)
    lean_in = arc(f, 681., 706., 718., 741.)
    entry = arc(f, 712., 730., 734., 752.)
    turn = arc(f, 733., 753., 758., 778.)
    first = pulse(f, 731.2, 4.6)
    yes = pulse(f, 754.4, 3.1)
    p.body(7.1*see+4.3*lean_in+14.6*entry-18.2*turn, -6.8*see+6.1*lean_in-5.4*entry-6.3*turn,
           -5.9*see+7.3*lean_in+3.2*entry-5.1*turn)
    rest(p, 1, side=.315+.022*see+.032*entry, front=.127+.112*lean_in+.047*turn,
         high=.011+.042*lean_in+.037*entry, spin=-19.+11.*turn)
    hip(p, -1, side=.229+.027*entry, front=.089+.026*lean_in,
        high=.139+.026*see, spin=-6., flex=-28.)
    rest(p, -1, arc(f, 690., 714., 727., 745.), side=.299, front=.194+.086*entry, high=.056)
    reach(p, -1, (.349+.032*yes, -.281-.044*yes, .188+.061*yes),
          arc(f, 723., 747., 760., 778.), pole=(.44, .57, -1.),
          lift=2.4, protract=6.9, spin=24.-19.*yes, turn=-4.5*yes, flex=4.7)
    look(p, RIDER, (653., 670., 736., 753.), delay=2.4, cant=-6.1*see+5.6*lean_in,
         nod=1.9*see-4.8*first)
    look(p, 557, (733., 750., 756., 774.), delay=.45, cant=3.9, nod=3.1-6.4*yes)
    p.lids(735.1, 766.3, squint=.11*lean_in)
    p.say((733., 3.7, 4.1), (748., 4.9, 2.9), (753.6, 6.8, 3.), (758.1, 4.2, 2.8))


def ask_guard(p):
    """An open question for the guard. Draw the hands together at the reply."""
    f = p.frame
    ask = arc(f, 654., 670., 684., 702.)
    search = arc(f, 683., 702., 712., 739.)
    arrive = arc(f, 707., 730., 735., 752.)
    share = arc(f, 736., 754., 761., 778.)
    accent = pulse(f, 677.8, 3.6)
    answer = pulse(f, 743.4, 3.4)
    p.body(-9.1*ask+6.3*search+12.1*arrive+18.2*share,
           -5.4*ask+4.3*search-5.2*arrive+3.1*share,
           6.4*ask-3.7*search-2.8*arrive+5.1*share)
    rest(p, 1, side=.301+.029*search, front=.157+.1*search, high=.027+.057*search)
    reach(p, 1, (.144+.044*answer, -.341-.058*answer, .166+.095*arrive-.037*answer),
          arc(f, 706., 727., 749., 770.), pole=(.65, .52, -1.),
          lift=3.6, protract=7.3, spin=-18.+22.*answer, flex=6.7, turn=4.3)
    rest(p, -1, side=.298, front=.146+.077*arrive, high=.015+.054*arrive)
    reach(p, -1, (.288+.042*accent, -.337-.05*accent, .224+.075*accent),
          arc(f, 655., 671., 679., 698.), pole=(.72, .58, -1.),
          lift=4.1, protract=7.2, spin=49.+31.*accent, turn=6.8, flex=-2.3)
    close(p, -1, 'Chest', (-.207, -.323-.043*answer, -.093+.047*answer),
          arc(f, 728., 744., 757., 773.), pole=(.69, .59, -1.),
          lift=2.1, protract=6.1, spin=11.4, flex=4.3, turn=-6.2)
    look(p, 558, (653., 672., 704., 714.), nod=3.2-7.3*accent, cant=6.1)
    look(p, RIDER, (681., 704., 739., 759.), delay=3.6, cant=-5.1+6.3*arrive)
    look(p, 556, (734., 753., 776., 778.), delay=.5, nod=2.3-5.1*answer, cant=-6.6)
    p.say((741.8, 6.1, 3.1), (747., 3.8, 3.1))
    p.lids(705.4, 753.3, squint=.12*arrive)


def watch_water(p):
    """Look over the landing and follow the rider through the foam."""
    f = p.frame
    scan = arc(f, 654., 673., 682., 703.)
    turn = arc(f, 679., 699., 716., 734.)
    entry = arc(f, 712., 731., 740., 761.)
    away = arc(f, 736., 755., 764., 778.)
    examine = pulse(f, 741.8, 5.6)
    p.body(-7.2*scan+5.4*turn+14.3*entry+6.9*away, -4.3*scan-6.2*turn+2.4*entry+5.7*away,
           3.4*scan-4.6*turn+3.9*entry-5.1*away)
    hip(p, 1, side=.242+.009*(1.-ease(f, 663., 671.)), front=.11+.009*entry,
        high=.142+.024*scan-.015*entry, spin=9., flex=-31.)
    rest(p, -1, side=.302+.024*turn, front=.118+.056*scan+.118*entry,
         high=.026+.043*turn+.05*entry)
    hip(p, -1, arc(f, 655., 673., 680., 704.), side=.238, front=.112, high=.131, spin=12., flex=-26.)
    reach(p, -1, (.223+.039*examine, -.289-.052*examine, .139+.034*examine),
          arc(f, 720., 738., 747., 766.), pole=(.58, .76, -1.),
          lift=1.6, protract=4.3, spin=-46.-13.*examine, turn=5.9, flex=-4.)
    look(p, (15.11, 81.42, .12), (653., 670., 682., 704.), cant=-3.6, nod=.9)
    look(p, RIDER, (683., 704., 741., 760.), delay=1.6, nod=1.8-4.6*examine,
         cant=4.1*turn-4.3*entry)
    look(p, (17.21, 74.8, .08), (738., 755., 762., 777.), cant=-4.8)
    p.lids(701.3, 746.1, squint=.18*entry)


def slow_turn(p):
    """Miss the start while talking. Catch the last few feet of the slide."""
    f = p.frame
    talk = arc(f, 653., 675., 683., 704.)
    catch = arc(f, 686., 705., 716., 739.)
    splash = arc(f, 710., 729., 735., 754.)
    back = arc(f, 736., 754., 761., 778.)
    beat = pulse(f, 671., 3.6)
    laugh = pulse(f, 736., 4.8)
    p.body(-4.1*talk+6.7*catch+8.3*splash-18.8*back,
           -7.7*talk+4.7*catch-5.1*splash+4.6*back,
           8.5*talk-6.2*catch+4.3*splash-2.7*back)
    rest(p, -1, side=.312+.017*talk+.06*arc(f, 750., 759., 763., 772.),
         front=.123-.168*catch-.181*splash-.223*back,
         high=.023+.061*talk+.019*back, spin=-11.-14.*catch)
    close(p, -1, 'Chest', (-.119+.034*beat, -.253-.034*beat, -.137+.123*beat),
          arc(f, 655., 669., 675., 695.), pole=(.75, .59, -1.), lift=3.4,
          protract=8.4, spin=21.4+26.*beat, turn=-4.1*beat, flex=-5.1)
    rest(p, 1, side=.296, front=.158+.086*talk+.076*catch, high=.012+.056*catch)
    reach(p, 1, (.289-.104*splash, -.291-.109*catch-.041*laugh,
                 .107+.147*splash+.072*laugh),
          arc(f, 693., 715., 737., 757.), pole=(.51, .4, -1.),
          lift=3.9, protract=7.4, spin=14.-37.*catch+31.*laugh, turn=-8.*splash, flex=7.2)
    look(p, 560, (654., 671., 708., 721.), nod=3.6*beat-2., cant=-6.6, gaze=.86)
    look(p, RIDER, (685., 709., 758., 768.), delay=3.4, nod=-4.1*laugh, cant=5.6*splash)
    look(p, 560, (734., 758., 776., 778.), nod=3.1, cant=3.7)
    p.lids(744.8, squint=.27*laugh)


def describe(p):
    """Trace the slope with one finger. Take a breath as the rider hits the pool."""
    f = p.frame
    speak = arc(f, 653., 668., 682., 702.)
    rise = arc(f, 679., 698., 706., 725.)
    show = arc(f, 694., 708., 713., 730.)
    breath = arc(f, 718., 730., 736., 754.)
    reply = arc(f, 737., 754., 761., 777.)
    yes = pulse(f, 756., 3.6)
    p.body(6.1*speak-6.7*rise-8.3*show+10.4*reply,
           -3.1*speak-4.8*rise-3.1*breath+5.3*reply,
           -4.6*speak+4.3*rise+6.7*breath-7.3*reply)
    hip(p, 1, side=.222+.007*speak+.003*show, front=.095-.013*speak+.011*rise+.007*show,
        high=.137+.016*rise, spin=6., flex=-23.)
    rest(p, 1, arc(f, 712., 731., 737., 758.), side=.302, front=.176, high=.041)
    rest(p, -1, side=.294+.027*breath, front=.133+.073*reply, high=.019+.043*reply)
    reach(p, -1, (.323+.144*show, -.326-.064*show, .319-.172*show),
          arc(f, 677., 695., 713., 730.), pole=(.72, .31, -1.),
          lift=3.1+4.1*rise, protract=9.3, spin=5.1-39.*show, turn=8.3-15.*show,
          flex=8.6*rise-7.1*show)
    look(p, 559, (653., 668., 701., 719.), nod=2.3-5.8*pulse(f, 676., 3.4), cant=-7.1)
    look(p, RIDER, (678., 699., 755., 766.), delay=1.9, nod=1.5-4.1*breath, cant=4.1-7.1*breath)
    look(p, 559, (735., 755., 776., 778.), nod=1.4-6.6*yes, cant=-4.9)
    p.lids(744.3, 760.1, squint=.19*breath)
    p.say((752., 4.1, 2.5), (757., 6.3, 3.1))


LOWER = {556: blue_jersey, 557: ask_guard, 558: watch_water, 559: slow_turn, 560: describe}


WEST = {570: listening, 571: speaker, 572: wipe, 573: onlooker,
        574: braced, 575: aside, 576: starter, 577: peering}

CUES = {**WEST, **EAST, **LOWER}

CONTACTS = {570, 571, 572, 574, 575, 576, 578, 579, 580, 581, 582, 583, 556, 557, 558, 559, 560}


# There is contact with the thighs in several of the arriving poses.
# Let a wrist take a short arc around the side of the hip as it comes free.
CLEARANCE = {
    556: ((1, 6.1, 2.7, 658., 659., 667.), (-1, 4.6, 1.9, 659., 660., 670.)),
    558: ((1, 5.6, 3.1, 658., 659., 667.), (-1, 4.7, 3.7, 659., 660., 667.)),
    559: ((-1, 4.7, .8, 657., 658., 665.),),
    560: ((1, 6.3, 4.2, 658., 659., 667.), (-1, 4.1, 3.1, 659., 660., 668.)),
    571: ((1, 5.1, .9, 660., 661., 669.),),
    573: ((-1, 4.2, 6.7, 657., 658., 665.),),
    575: ((1, 5.2, 3.4, 658., 659., 667.),),
    576: ((1, 4.9, .7, 659., 661., 669.),),
    579: ((-1, 4.6, 1.3, 658., 660., 669.),),
}


def stage(k, p):
    f = p.frame
    p.shift = balance(k, f)
    p.extra = Vector((0., 0., pressure(k, f)))
    if not FIRST < f < LAST or k not in CUES:
        return
    plant(p, p.shift)
    legs = set(p.authored)
    CUES[k](p)
    original = p.source_pose()
    opening = ease(f, FIRST, 672. if k == 574 else 665.+(k*5)%7)
    if k in WEST:
        closing = ease(f, 711.+(k-570)*2., 746.+(k-570))
    else:
        closing = ease(f, 741. if k in BALCONY else 752., 774.)
    # Carry the arm movement into the next take. At the end of the
    # transfer the existing arm motion and its velocity resume.
    join = None
    if k in H.CUES and k != 580 and f > 731.:
        to_next = ease(f, 731. if k in BALCONY else 751., 777.)
        if to_next:
            span = 2.45 if k in (556, 558) else .98
            join = Pose(p.actor, LAST-span*(1.-exp((f-LAST)/span)))
    for name, value in tuple(p.authored.items()):
        if name in legs:
            continue
        source = original.local(name)
        arm = name.startswith(('Collar.', 'Upper arm.', 'Forearm.', 'Hand.'))
        blend = opening
        if arm and k in DECK:
            end = 665. if k == 556 and name.endswith('.R') else 662.5+(k*3)%4
            blend = ease(f, FIRST, end)
        if arm and k in (577, 583):
            blend = ease(f, FIRST, 662.7 if k == 577 else 665.)
        if arm and k == 572 and name.endswith('.R'):
            blend = ease(f, FIRST, 671.5)
        q = source.slerp(value, blend)
        if join is not None and arm:
            q = q.slerp(join.local(name), to_next)
        elif closing:
            track = k in (557, 559, 560) and name.startswith(('Head', 'Neck', 'Eye.'))
            q = q.slerp(source, ease(f, 769., LAST) if track else closing)
        p.authored[name] = q.normalized()

    for side, out, forward, a, b, c in CLEARANCE.get(k, ()):
        p.clear(side, out, forward, arc(f, FIRST, a, b, c))
    if k in HOLD:
        land_palms(p, original, k, opening*(1.-closing))


# Phalanges. A raised index, a loose hand, a fan of fingers and a rail
# grip have different hinges. The asymmetric timing also gives a hand
# time to open before the elbow extends, or trail behind it on a return.
DIGITS = {
    (570, 1): {'Gather': ((668, .34), (682, .57), (691, .31), (706, .49))},
    (570, -1): {'Gather': ((666, .54), (681, .12), (694, .38), (705, .28))},
    (571, 1): {'Gather': ((669, .46), (681, .19), (697, .53), (711, .33))},
    (571, -1): {'Gather': ((664, .31), (674, 0.), (681, .14), (693, .67), (710, .41)),
                'Spread': ((666, 0.), (674, .85), (681, 0.))},
    (572, 1): {'Grip': ((668, .55), (679, .89), (696, .48), (704, .7), (720, .29))},
    (572, -1): {'Gather': ((662, .56), (671, 0.), (681, 0.), (689, .41), (698, 0.)),
                'Grip': ((696, 0.), (705, .6), (711, .41), (721, .58))},
    (573, 1): {'Gather': ((665, .48), (681, .18), (695, .45), (711, .25))},
    (573, -1): {'Gather': ((669, .44), (680, .16), (692, .58), (705, .3))},
    (574, 1): {'Grip': ((666, .36), (682, .71), (692, .45), (710, .82), (719, .27))},
    (574, -1): {'Grip': ((669, .8), (679, .47), (693, .74), (707, .59))},
    (575, 1): {'Gather': ((671, .23), (683, .38), (697, .18), (709, .33))},
    (575, -1): {'Gather': ((663, .27), (670, .09), (681, .44), (698, .66), (717, .33)),
                'Spread': ((661, 0.), (670, .64), (677, 0.))},
    (576, 1): {'Gather': ((668, .37), (682, .16), (691, .04), (706, .51), (720, .29))},
    (576, -1): {'Gather': ((671, .51), (681, 0.), (694, 0.), (707, .63), (722, .31)),
                'Spread': ((673, 0.), (684, .91), (689, .48), (694, .83), (703, 0.))},
    (577, 1): {'Gather': ((671, .24), (683, .19), (694, .36), (714, .21))},
    (577, -1): {'Gather': ((667, .32), (679, .21), (689, .44), (707, .29))},
    (578, 1): {'Spread': ((660, .14), (666, .84), (676, .51), (681, .72), (692, 0.)),
               'Gather': ((701, .04), (715, .23), (731, .17), (756, .36))},
    (578, -1): {'Gather': ((668, .49), (689, .32), (703, .59), (723, .31), (745, .46), (764, .3))},
    (579, 1): {'Indicate': ((670, .04), (683, .64), (690, .96), (697, .79), (710, 0.)),
               'Gather': ((667, .37), (681, .11), (699, .03), (715, .57), (731, .19), (750, .32), (761, .12))},
    (579, -1): {'Gather': ((671, .47), (683, .21), (697, .49), (719, .23), (743, .4), (761, .21))},
    (580, 1): {'Grip': ((666, .4), (683, .76), (701, .33), (713, .63), (741, .24))},
    (580, -1): {'Grip': ((666, .4), (675, .84), (689, .29), (699, .15), (712, .69), (729, .37), (746, .54))},
    (581, 1): {'Gather': ((670, .27), (681, .52), (695, .25), (712, .36), (737, .23), (760, .37))},
    (581, -1): {'Gather': ((665, .35), (675, .01), (684, .46), (696, .3), (716, .56),
                            (733, .36), (755, .51), (765, .22))},
    (582, 1): {'Gather': ((671, .44), (679, .17), (690, .53), (708, .26), (726, .41),
                           (747, .17), (763, .46))},
    (582, -1): {'Gather': ((666, .23), (677, .69), (686, .43), (699, .17), (711, .46),
                            (729, .28), (744, .41), (762, .24))},
    (583, 1): {'Gather': ((671, .21), (685, .37), (704, .17), (717, .28), (743, .23))},
    (583, -1): {'Gather': ((666, .37), (680, .24), (693, .44), (716, .21), (739, .33))},
    (584, 1): {'Gather': ((673, .46), (682, .22), (696, .41), (712, .18), (729, .43), (758, .31))},
    (584, -1): {'Gather': ((671, .44), (686, .73), (697, .03), (705, .44), (715, .26),
                            (739, .51), (758, .29))},
    (556, 1): {'Gather': ((669, .48), (684, .21), (701, .52), (721, .32),
                           (731, .13), (745, .39), (755, .54), (768, .3))},
    (556, -1): {'Gather': ((668, .26), (688, .34), (704, .51), (718, .32),
                            (731, .08), (746, .49), (755, .18), (766, .56)),
                'Spread': ((722, 0.), (731, .46), (741, 0.))},
    (557, 1): {'Gather': ((670, .57), (682, .26), (702, .43), (719, .18),
                           (733, .51), (744, .29), (758, .46), (767, .19))},
    (557, -1): {'Gather': ((663, .43), (674, .07), (681, .16), (693, .53),
                            (707, .38), (724, .18), (739, .47), (746, .18), (763, .51)),
                'Spread': ((668, 0.), (677, .73), (685, 0.))},
    (558, 1): {'Gather': ((671, .25), (688, .14), (709, .28), (731, .09), (746, .29), (764, .17))},
    (558, -1): {'Gather': ((674, .23), (693, .52), (713, .27), (727, .49), (739, .03),
                            (748, .08), (761, .54)), 'Spread': ((733, 0.), (742, .47), (751, 0.))},
    (559, 1): {'Gather': ((667, .41), (682, .23), (699, .55), (716, .32), (728, .47),
                           (737, .07), (753, .48), (764, .18))},
    (559, -1): {'Gather': ((662, .56), (671, .11), (682, .47), (696, .24),
                            (713, .52), (729, .23), (743, .45), (757, .19), (767, .42))},
    (560, 1): {'Spread': ((667, .13), (678, .34), (693, .11), (710, .27),
                           (722, .09), (734, .51), (745, .21), (758, .33))},
    (560, -1): {'Gather': ((668, .51), (682, .29), (693, .04), (711, 0.),
                            (724, .57), (739, .22), (753, .51), (763, .21)),
                'Indicate': ((681, 0.), (695, .83), (702, .57), (710, .94), (722, 0.))},
}


def palm(player, side, mesh, body, fields):
    """Find each hand's own longitudinal, transverse and palmar axes."""
    j = 9 if side == 1 else 16
    w = mesh['w'][:, j].astype(float)
    kept = w > 21.
    pivot = mesh['sk'][j, 0]
    v = mesh['v'] - pivot
    axes = np.asarray(player.arms[side][-1].to_matrix())
    points = v[w > 197] @ axes.T
    tip = points[:, 2] < max(-.188, np.percentile(points[:, 2], 4.))
    direction = points[tip].mean(0)
    direction /= np.linalg.norm(direction)
    normal = np.linalg.svd(points-points.mean(0), full_matrices=False)[2][-1]
    if normal[0]*side > 0.:
        normal *= -1.
    across = np.cross(normal, direction)
    across /= np.linalg.norm(across)
    axes = axes.T @ np.column_stack((direction, side*across, np.cross(direction, across)))
    raw = v[kept] @ axes
    size = raw[:, 0].max()/.202
    t, u, _ = (raw/size).T
    local = (body[kept]-pivot) @ axes/size
    x, y, z = local.T
    thumb = H.ramp(u, .047, .068)*H.ramp(t, .018, .052)
    small = H.ramp(u, -.022, -.031)
    index = H.ramp(u, .018, .026)
    radial = H.ramp(u, -.013, .019)
    for field in fields:
        extent = H.ramp(w[kept], 25., 177.)
        if field == 'Grip':
            # Stop the curl short of the knuckles on the wood.
            extent *= H.ramp(t, .091, .124)*(1.-thumb)
            bend = .53+.18*small-.28*index
            spread, fold = -.03, 0.
        elif field == 'Gather':
            bend = .89+.32*small-.24*index-.09*radial
            spread, fold = -.076, .42
        elif field == 'Spread':
            bend = -.29+.14*small-.08*index
            spread, fold = .147, -.12
        else:
            assert field == 'Indicate'
            bend = .94+.23*small-1.24*index
            spread, fold = .036, .31
        r, h = x.copy(), z.copy()
        curl = np.zeros_like(x)
        for hinge, angle, width in ((.174, .234, .008), (.14, .49, .009), (.099, .37, .011)):
            if field == 'Grip' and hinge < .123:
                continue
            center = hinge-(.015+.005*(hinge > .12))*small
            depth = .003-.014*H.ramp(u, -.03, .04)+.13*(hinge-.098)
            theta = angle*bend*H.ramp(t-center, -width, width)*(1.-thumb)
            curl += theta
            co, si = np.cos(theta), np.sin(theta)
            a, b = r-center, h-depth
            r, h = center+a*co-b*si, depth+a*si+b*co
        g = y*(1.+spread*H.ramp(t, .10, .188)*(1.-thumb))
        theta = fold*thumb
        co, si = np.cos(theta), np.sin(theta)
        a, b = r-.057, g-.031
        aim = np.column_stack((.057+a*co+b*si, .031+b*co-a*si, h+.029*theta))
        delta = np.zeros_like(v)
        move = H.phalanges(mesh['f'], kept, local, aim, curl, theta, extent)
        delta[kept] = (move @ axes.T)*(extent*size)[:, None]
        yield field, delta


# The first number favours one side of the face. Then come separate
# accents for the eyebrows and the cheeks, in step with the jaw keys.
MUSCLES = {
    570: (-.43, ((671, .53), (679, .11), (685, .74), (698, .21)),
          ((669, .33), (682, .72), (694, .23))),
    571: (.25, ((666, .47), (674, .83), (683, .25), (697, .56)),
          ((669, .61), (677, .35), (690, .05))),
    572: (-.17, ((664, .4), (672, .06), (682, .25), (702, .67)),
          ((677, .21), (686, .43), (700, .1))),
    573: (.38, ((667, .32), (679, .97), (690, .21), (704, .44)),
          ((673, .24), (681, .56), (697, .09))),
    574: (.16, ((669, .69), (678, .27), (684, .82), (697, .29)),
          ((670, .13), (681, .67), (691, .44), (710, .15))),
    575: (-.55, ((667, .28), (672, .87), (680, .47), (702, .14)),
          ((669, .71), (677, .86), (687, .18), (705, .4))),
    576: (.37, ((672, .46), (682, .92), (696, .48), (707, .16)),
          ((675, .31), (690, .88), (703, .49), (717, .71))),
    577: (-.34, ((671, .17), (684, .46), (691, .83), (709, .23)),
          ((681, .23), (691, .78), (705, .37))),
    578: (-.49, ((667, .66), (676, .32), (687, .73), (704, .14)),
          ((673, .37), (686, .07), (708, .24))),
    579: (.42, ((665, .56), (674, .87), (685, .14), (697, .59), (716, .26)),
          ((666, .69), (680, .42), (698, .17), (716, .74))),
    580: (.12, ((667, .49), (677, .88), (689, .26), (709, .44)),
          ((674, .18), (683, .58), (701, .11))),
    581: (-.38, ((666, .48), (674, .81), (687, .14), (707, .41)),
          ((668, .47), (677, .71), (686, .41), (703, .18))),
    582: (.27, ((667, .31), (675, .73), (684, .19), (703, .65)),
          ((667, .24), (677, .93), (682, .72), (687, .96), (698, .42), (710, .16))),
    583: (.46, ((671, .31), (685, .84), (699, .28), (716, .4)),
          ((676, .32), (687, .84), (701, .38), (714, .21))),
    584: (-.24, ((671, .42), (684, .13), (705, .62)),
          ((671, .14), (681, .54), (691, .11), (711, .36))),
    556: (-.34, ((673, .42), (705, .17), (725, .68), (735, .21), (751, .71), (760, .27)),
          ((672, .17), (708, .3), (731, .63), (744, .38), (754, .74), (762, .37))),
    557: (.47, ((670, .23), (677, .77), (704, .16), (722, .66), (744, .48), (757, .79)),
          ((671, .43), (682, .27), (703, .09), (734, .73), (746, .37), (761, .56))),
    558: (.26, ((670, .17), (700, .56), (716, .22), (731, .47), (747, .14)),
          ((672, .11), (708, .04), (740, .22), (756, .09))),
    559: (-.51, ((670, .68), (683, .29), (703, .73), (719, .43), (735, .66), (751, .24)),
          ((667, .43), (675, .69), (692, .14), (713, .27), (737, .96), (747, .71), (760, .39))),
    560: (.31, ((670, .32), (683, .82), (700, .36), (714, .17), (728, .86), (757, .51)),
          ((665, .24), (677, .67), (687, .43), (707, .14), (734, .57), (748, .28), (758, .71))),
}


def expression_shapes(k, base, mesh):
    """Measure features in a frame centred between the two eye pivots."""
    asymmetry, brows, cheeks = MUSCLES[k]
    a, b = mesh['sk'][23:25, 0]
    size = abs(a[0]-b[0])/.062
    x, y, z = ((base-.5*(a+b))/size).T
    sign = np.tanh(x/.019)
    side = abs(x)
    front = H.ramp(y, .051, .003)*H.ramp(side, .092, .052)
    def spot(horizontal, vertical, width, height):
        return front*np.exp(-((side-horizontal)/width)**2-((z-vertical)/height)**2)
    # Lift the lateral brow more than the root, above the lid crease.
    lift = spot(.037, .013, .033, .029)*H.ramp(z, -.004, .011)
    lift *= .92+asymmetry*sign
    arch = np.column_stack((.00081*sign*lift, -.00077*lift, .0058*lift))
    # Draw the corners of the mouth up and back. Move the cheek pad
    # and the outer corner of the eye as part of the same contraction.
    corner = spot(.025, -.071, .016, .017)*(.97-asymmetry*sign*.54)
    cheek = spot(.043, -.041, .027, .027)*(.95-asymmetry*sign*.37)
    eye = spot(.055, -.012, .019, .012)
    smile = np.column_stack((sign*(.0036*corner+.0016*cheek),
                              .0022*corner-.0027*cheek+.0008*eye,
                              .0059*corner+.0036*cheek+.0015*eye))
    yield 'Raised brows', arch*size, brows
    yield 'Cheeks', smile*size, cheeks


# The group at the left has no separate portrait or tailored costume in
# SURF. Set the width of the relaxed middle, rib cage and shoulder on those
# figures. These parameters are fractional changes to their resting shape.
PROFILE = {
    570: (.068, .056, .059), 571: (-.088, -.032, -.057),
    572: (.114, .043, .016), 573: (-.063, -.048, -.046),
    574: (-.041, .025, .071), 575: (.128, .067, .027),
    576: (.041, .064, .078), 577: (-.084, -.045, -.038),
    578: (-.022, .056, .057),
}


def chest_shape(k, base, mesh):
    """One continuous field for skin, fabric, braid and the printed letters."""
    waist, ribs, shoulders = PROFILE[k]
    scale = mesh['sk'][5, 0, 2]/.639
    x, y, z = (base/scale).T
    width = abs(x)
    middle = np.exp(-((z-.089)/.183)**2)*H.ramp(width, .285, .158)
    upper = np.exp(-((z-.387)/.132)**2)*H.ramp(width, .293, .163)
    cap = np.exp(-((z-.49)/.097)**2-((width-.205)/.085)**2)
    draw = H.ramp(y, -.021, -.104)
    flank = waist*middle+ribs*upper
    shape = np.column_stack((x*(flank+shoulders*cap),
                             .93*y*flank-.037*draw*waist*middle,
                             .081*shoulders*cap-.017*flank))
    ready = 666+(k*3)%7
    curve = ((ready, .91), (ready+13, .99), (ready+27, .89), (ready+45, .96), (724, .93))
    yield 'Carriage', shape*scale, curve


def field_value(k, f, label, marks, old=0.):
    if label == WET_BOARDS:
        return settle(k, f)
    if label == THUMB:
        return ease(f, FIRST, 668.)
    end = (748. if k in WEST or label == 'Carriage' else 775.)
    curve = ((FIRST, 0.),) + marks + ((end, 0.),)
    value = H.activation(f, curve)
    return value+(old-value)*ease(f, 762., 775.)


def motion_fields(player, k, mesh, body, drops=None, weights=None):
    """Reuse the later hand poses where present, including the attached beads."""
    main, trim = [], []
    if k in DECK:
        main.append((WET_BOARDS, None, ()))
    if k == 556:
        main.append((THUMB, None, ()))
        trim.append((THUMB, None, ()))
    for s, side in ((1, 'left'), (-1, 'right')):
        gestures = DIGITS[k, s]
        defined = H.HANDS.get((k, s), {})
        prepare = [name for name in gestures if name not in defined]
        fields = dict(palm(player, s, mesh, body, prepare)) if prepare else {}
        if drops is not None and fields:
            keep, tri, uv = H.anchors(mesh, body, drops, weights, s)
        for title, marks in gestures.items():
            name = title+' • '+side
            delta = fields.get(title)
            main.append((name, delta, marks))
            if drops is None:
                continue
            extra = None
            if delta is not None:
                extra = np.zeros_like(drops)
                extra[keep] = np.einsum('ij,ijk->ik', uv, delta[tri])
            trim.append((name, extra, marks))
    main.extend(expression_shapes(k, body, mesh))
    if drops is not None:
        trim.extend(expression_shapes(k, drops, mesh))
    if k in PROFILE:
        main.extend(chest_shape(k, body, mesh))
    return main, trim


def controls(obj, k, fields):
    import bpy
    if obj.data.users > 1:
        assert obj.data.shape_keys is None
        obj.data = obj.data.copy()
    data = obj.data
    base = np.empty((len(data.vertices), 3), dtype='f')
    data.vertices.foreach_get('co', base.ravel())
    if data.shape_keys is None:
        obj.shape_key_add(name='Basis', from_mix=False)
        ad = data.shape_keys.animation_data_create()
        ad.action = bpy.data.actions.new('At the rail • '+str(k))
    ad = data.shape_keys.animation_data
    keys, action = data.shape_keys.key_blocks, ad.action
    for label, delta, marks in fields:
        if delta is None:
            key = keys[label]
            fc = action.fcurves.find(key.path_from_id('value'))
            assert fc is not None
            rows = {q.co.x: q.co.y for q in fc.keyframe_points}
        else:
            assert label not in keys
            key = obj.shape_key_add(name=label, from_mix=False)
            key.data.foreach_set('co', np.ascontiguousarray(base+delta, dtype='f').ravel())
            key.value = 0.
            fc = action.fcurves.new(key.path_from_id('value'), index=0)
            rows = {}
        frames = set(range(FIRST, LAST+1))
        frames.update(f for f in rows if FIRST < f < LAST)
        for f in frames:
            old = fc.evaluate(f) if delta is None else 0.
            rows[f] = field_value(k, f, label, marks, old) if FIRST < f < LAST else old
        edit(fc, rows.items(), 'LINEAR')
    if hasattr(ad, 'action_slot') and not ad.action_slot:
        ad.action_slot = action.slots[0]
    data.update()


def details(sc, k, player):
    owner = actor(sc, k)
    trim = sc.objects.get('Sea bathing • '+str(k))
    path = ROOT/'geometry'
    with np.load(path/'people'/(company()[k]['key']+'.npz')) as source:
        mesh = {name: source[name] for name in ('v', 'w', 'sk', 'f')}
    body = H.rest_shape(owner, k)
    assert body.shape == mesh['v'].shape
    drops = weights = None
    if trim is not None:
        drops = H.rest_shape(trim, k)
        with np.load(path/'close'/('detail%d.npz' % k)) as source:
            weights = source['w']
        assert len(drops) == len(weights)
    main, extras = motion_fields(player, k, mesh, body, drops, weights)
    controls(owner, k, main)
    if trim is not None:
        controls(trim, k, extras)


def translate(k, player):
    curves = player.lookup['location']
    frames = set(range(FIRST+1, LAST))
    for c in curves:
        frames.update(q.co.x for q in c.keyframe_points if FIRST < q.co.x < LAST)
    change = {}
    for f in sorted(frames):
        p = Pose(player, f)
        loc, rot = p.world()
        d = rot @ H.scaled(balance(k, f), H.stretch(player, f))
        d.z += pressure(k, f)
        change[f] = loc+d
    for j, c in enumerate(curves):
        rows = {q.co.x: q.co.y for q in c.keyframe_points}
        rows.update({f: v[j] for f, v in change.items()})
        for f in (FIRST, LAST):
            rows.setdefault(f, c.evaluate(f))
        edit(c, rows.items(), 'LINEAR')


def speech(k, player):
    """Track the jaw and line of sight with the rig's portrait controls."""
    import bpy
    import salon
    group = bpy.data.node_groups.get('Portrait modeling • '+str(k))
    if group is None:
        return
    labels = {n.label: n.outputs[0].path_from_id('default_value')
              for n in group.nodes if n.type == 'VALUE'}
    curves = group.animation_data.action.fcurves
    person = curves.find(labels['Person'])
    frames, weight = salon.values(player.rig, k, (FIRST, FIRST+7, LAST+28))
    for j, label in enumerate(('Diction', 'Eyelids', 'Lip round'), 1):
        c = curves.find(labels[label])
        rows = {q.co.x: q.co.y for q in c.keyframe_points if q.co.x <= FIRST or q.co.x >= LAST}
        for f, value in zip(frames, weight[:, j]):
            if FIRST <= f <= LAST:
                w = arc(f, FIRST, FIRST+9, LAST-11, LAST)
                rows[float(f)] = (1.-w)*c.evaluate(f)+w*person.evaluate(f)*value
        edit(c, rows.items(), 'LINEAR')


def apply(sc):
    """After highsun.apply, return the number of posed bones per spectator."""
    cast = Eyes(flight(Patron(sc.objects['Bather   79'].parent, None)))
    players = {k: Patron(actor(sc, k).parent, cast) for k in STANDING}
    cast.prepare(players)
    changed = {}
    for k, player in players.items():
        details(sc, k, player)
        changed[k] = len(player.perform(k, (FIRST, LAST), stage))
        translate(k, player)
        player.action.update_tag()
        player.rig.update_tag()
        speech(k, player)
    return changed
