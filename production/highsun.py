"""The two groups at the high board, after the toboggan passes.

Call apply(scene) once on SURF. Times are 24 fps frame numbers, angles are
degrees and distances are metres. The leg solver keeps the original ankle
locations and foot angles while the spectators shift their weight.
"""
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np
from mathutils import Quaternion, Vector

from firstboard import plant
from fitted import edit
from islanders import Pose, arc, clamp, ease, pulse, xq, yq, zq
from onlookers import actor, company
from signallead import Patron


FIRST = 766
LAST = {556: 904, 557: 907, 558: 910, 559: 911, 560: 913,
        578: 810, 579: 819, 580: 829, 581: 846, 582: 866, 583: 867, 584: 882}
ROOT = Path(__file__).resolve().parent


def stretch(a, f):
    curves = a.lookup.get('scale')
    return Vector(c.evaluate(f) for c in curves) if curves else Vector(a.rig.scale)


def scaled(v, s):
    return Vector(x*y for x, y in zip(v, s))


def unscaled(v, s):
    return Vector(x/y for x, y in zip(v, s))


def balance(k, f):
    """Pelvis motion in each bather's own axes, with +x toward their left."""
    if not FIRST < f < LAST[k]:
        return Vector((0., 0., 0.))
    if k == 556:
        load = arc(f, 768., 788., 791., 812.)
        rise = arc(f, 792., 815., 820., 842.)
        see = arc(f, 823., 841., 850., 872.)
        catch = arc(f, 843., 854., 860., 879.)
        reply = arc(f, 855., 875., 881., 903.)
        return Vector((-.064*load+.071*rise-.024*see+.046*catch-.057*reply,
                       -.014*load+.027*rise-.032*see+.049*catch-.017*reply,
                       -.012*load-.003*rise-.028*see-.014*pulse(f, 804., 5.4)
                       -.008*catch-.006*reply))
    if k == 557:
        nearer = arc(f, 768., 785., 789., 807.)
        away = arc(f, 789., 806., 815., 834.)
        back = arc(f, 819., 835., 843., 871.)
        toes = arc(f, 840., 854., 860., 879.)
        answer = arc(f, 854., 877., 883., 906.)
        return Vector((.057*nearer-.068*away+.042*back-.041*toes+.064*answer,
                       -.015*nearer+.024*away-.015*back-.04*toes+.015*answer,
                       -.01*nearer-.004*away-.014*back-.012*pulse(f, 844., 5.8)
                       -.022*toes-.006*answer))
    if k == 558:
        warn = arc(f, 767., 784., 793., 815.)
        watch = arc(f, 796., 817., 823., 842.)
        drop = arc(f, 823., 846., 851., 875.)
        search = arc(f, 848., 867., 881., 909.)
        return Vector((-.048*warn+.071*watch+.025*drop-.059*search,
                       -.022*warn+.018*watch-.035*drop-.022*search,
                       -.013*warn-.004*watch-.027*drop-.009*search))
    if k == 559:
        speak = arc(f, 770., 791., 799., 819.)
        turn = arc(f, 802., 821., 834., 864.)
        face = arc(f, 842., 862., 876., 910.)
        return Vector((-.044*speak+.055*turn-.048*face,
                       -.019*speak+.017*turn-.02*face,
                       -.011*speak-.008*turn-.018*pulse(f, 842., 6.)-.009*face))
    if k == 560:
        listen = arc(f, 767., 781., 786., 804.)
        turn = arc(f, 787., 810., 819., 848.)
        see = arc(f, 822., 839., 846., 871.)
        after = arc(f, 849., 871., 883., 912.)
        return Vector((.035*listen-.049*turn+.031*see-.033*after,
                       -.012*listen+.009*turn-.021*see+.018*after,
                       -.006*listen-.006*turn-.019*see-.004*after))
    return balcony_balance(k, f)


class Sightlines:
    """Read the jump without modifying the diver or baking in his path."""
    start = FIRST - 7

    def prepare(self, players):
        self.points = {}
        for k in (444, 556, 557, 559, 560, 578, 579, 582, 583):
            a = players[k]
            pts = []
            for f in range(self.start, max(LAST.values())+9):
                p = Pose(a, f)
                loc, rot = p.world()
                if k == 444:
                    # Follow the chest through rotation. Hold on the entry
                    # after the crown of the head disappears below the water.
                    local = p.pos('Head')*.39 + p.pos('Chest')*.61
                else:
                    local = (p.pos('Eye.L') + p.pos('Eye.R'))*.5 + balance(k, f)
                mark = loc + rot @ scaled(local, stretch(a, f))
                if k == 444:
                    if mark.z < .17:
                        mark.z = .17
                        mark.y = max(mark.y, 74.04)
                pts.append(mark)
            if k == 444:
                # Neck movement smooths the brief turn through vertical.
                kernel = np.array([1, 3, 6, 10, 13, 14, 13, 10, 6, 3, 1], dtype=float)
                kernel /= kernel.sum()
                pad = np.pad(np.asarray([tuple(v) for v in pts]), ((5, 5), (0, 0)), mode='edge')
                pts = [Vector(u) for u in sum(a*pad[j:j+len(pts)] for j, a in enumerate(kernel))]
            self.points[k] = pts

    def at(self, target, frame):
        if isinstance(target, tuple):
            return Vector(target)
        pts = self.points[target]
        u = clamp(frame-self.start, 0., len(pts)-1.00001)
        i = int(u)
        return pts[i].lerp(pts[i+1], u-i)


def watch(p, target, window, *, delay=1., cant=0., nod=0., gaze=.81):
    """Let the eyes arrive before the face, with one ray per eye."""
    f = p.frame
    a, b, c, d = window
    h = arc(f, a, b, c, d)
    e = arc(f, a-2.4, min(b, a+4.), c, d-1.2)
    if max(h, e) < 1.e-5:
        return
    loc, rot = p.world()
    scale = stretch(p.actor, f)
    def local(at):
        mark = p.actor.cast.at(target, at)
        return unscaled(rot.inverted() @ (mark-loc), scale) - p.shift
    def angles(ray):
        return degrees(atan2(ray.x, -ray.y)), degrees(atan2(ray.z, hypot(ray.x, ray.y)))
    ray = p.absolute('Chest').inverted() @ (local(f-delay) - p.pos('Head'))
    yaw, up = angles(ray)
    p.turn(yaw*gaze, up*.81+nod, cant, h)
    dest = local(f-.29*delay)
    inv = p.absolute('Head').inverted()
    for eye in ('Eye.L', 'Eye.R'):
        yaw, up = angles(inv @ (dest-p.pos(eye)))
        p.blend(eye, zq(clamp(yaw, -21.5, 21.5)) @ xq(-clamp(up, -16., 16.)), max(h, e))


def down(p, s, w, *, side=.26, front=.084, high=.006, spin=-12.):
    """A relaxed wrist. Leave some bend at the elbow."""
    p.reach(s, (side, -front, high), w, pole=(.47, 1., -.32),
            lift=-1.6, protract=-1.4, spin=spin)


def hip(p, s, w, *, side=.227, front=.097, high=.133, spin=5.):
    p.reach(s, (side, -front, high), w, pole=(1., 1.27, -.18),
            protract=-2.8, spin=spin, flex=-26., lift=-1.5)


# Position the palm in the plane just above the eyes. The rotation relates
# this bather's right wrist rest pose to the local frame of his forehead.
VISOR = Quaternion((.40221862, -.51690367, .02079696, .75537955)).normalized()


def shade(p):
    """Catch sight of the board in the glare. Uncover the eyes on takeoff."""
    f = p.frame
    load = arc(f, 769., 788., 796., 818.)
    rise = arc(f, 791., 815., 818., 839.)
    bend = arc(f, 823., 841., 849., 871.)
    brace = arc(f, 778., 798., 817., 842.)
    active = arc(f, 767., 778., 883., 903.)
    splash = arc(f, 843., 852., 855., 870.)
    reply = arc(f, 851., 873., 882., 902.)
    p.body(-13.6*load-10.3*rise+8.3*bend,
           -5.4*load-8.1*rise+10.7*bend, 5.3*load-5.6*rise+3.4*bend)
    p.body(8.2*splash-25.4*reply, -9.8*splash+2.8*reply, 7.3*splash-4.2*reply)
    watch(p, 444, (770., 785., 851., 868.), delay=2.1, gaze=.845,
          nod=1.8*load-2.4*pulse(f, 806., 3.7), cant=6.3*load-4.2*rise+2.7*bend)
    watch(p, 557, (854., 870., 882., 903.), delay=.4, nod=1.7-6.3*pulse(f, 875., 3.4), cant=-5.4)
    p.lids(778., 849., 862., squint=.27*load+.14*rise+.34*pulse(f, 844., 3.7))
    p.say((810., 3.2, 3.7), (816., 5.1, 4.8), (841., 3.4, 3.7),
          (855., 4.8, 4.), (870., 6.8, 3.1), (875.3, 4.7, 3.4))
    # First touch the hip with the free hand. The wrist rolls as the
    # weight comes back across the body towards that leg.
    down(p, 1, active, front=.084+.049*bend+.113*splash, side=.311+.013*load+.037*splash)
    hip(p, 1, brace, side=.238-.015*rise, front=.114+.009*load,
        high=.126+.035*rise, spin=7.-9.4*rise)

    cover = arc(f, 772., 791., 805.5, 826.)
    settle = ease(f, 791., 802.)
    peel = ease(f, 804., 813.)
    head = p.absolute('Head')
    spot = Vector((-.158+.018*settle-.044*peel,
                   -.212-.001*settle-.045*peel,
                   .121-.015*settle+.039*peel))
    high = p.pos('Head') + head @ spot
    low = Vector((-.3-.006*bend, -.097-.068*bend, .014+.041*bend))*p.actor.scale
    outside = 4.*cover*(1.-cover)
    wrist = low.lerp(high, cover) + Vector((-.118-.008*peel, -.272, .031))*outside
    p.reach(-1, (-wrist.x/p.actor.scale, wrist.y/p.actor.scale, wrist.z/p.actor.scale),
            active, pole=(.84, .84-.47*cover, -.54), spin=-7.+17.8*cover,
            lift=-1.+5.8*cover, protract=1.+6.*cover)
    orient = head @ xq(6.*settle-7.5*peel) @ yq(5.8-4.6*settle) @ VISOR
    p.blend('Hand.R', p.absolute('Forearm.R').inverted() @ orient, cover**2)
    # When the water rises he rolls one shoulder up and the palm out.
    check = arc(f, 839., 853., 856., 877.)
    p.reach(-1, (.177+.062*splash, -.291-.047*splash, .287+.096*splash),
            check, pole=(.66, .23, -1.), lift=5.6+3.4*splash, protract=7.1,
            spin=-16.-31.*splash, turn=-4.1, flex=4.7+7.*splash)


def companion(p):
    """Answer the man in blue, open the clasp and follow his gaze."""
    f = p.frame
    talk = arc(f, 767., 783., 786., 802.)
    turn = arc(f, 785., 805., 809., 830.)
    near = arc(f, 814., 831., 839., 864.)
    jump = arc(f, 826., 843., 848., 871.)
    breath = pulse(f, 812.8, 4.6)
    split = arc(f, 770., 779., 891., 906.)
    loose = arc(f, 775., 795., 882., 899.)
    peer = arc(f, 838., 855., 859., 877.)
    grin = arc(f, 856., 876., 885., 905.)
    explain = arc(f, 774., 787., 792., 808.)
    answer = pulse(f, 788.4, 2.8)
    palms = {1:(.012*split, -.038*split, .021*split),
             -1:(-.006*split, -.003*split, -.014*split)}
    p.weight(13.4*talk-15.3*turn+8.3*near+12.7*jump,
             -3.9*talk-8.4*turn-7.4*near+8.3*jump,
             -7.1*talk+5.5*turn-2.8*near+4.8*jump, fixed=palms)
    p.body(-4.8*peer+32.1*grin, 12.4*peer-3.7*grin, -5.2*peer+3.8*grin)
    watch(p, 556, (769., 779., 787., 800.), delay=.5,
          cant=-8.4, nod=2.6-7.1*answer, gaze=.83)
    watch(p, 444, (787., 802., 859., 876.), delay=1.45, gaze=.82,
          cant=1.4+5.8*turn-6.2*near, nod=1.3+2.6*breath)
    watch(p, 556, (860., 876., 886., 906.), delay=.7, cant=6.7,
          nod=1.7-8.2*pulse(f, 882., 4.1))
    p.lids(793.2, 840.5, 866.7, squint=.11*turn+.24*jump)
    p.say((779.5, 4.6, 3.), (784.4, 7., 2.7), (789.3, 5.7, 3.1),
          (814., 4.1, 6.2), (841.1, 5.4, 3.1),
          (859., 3.1, 4.2), (878., 5.2, 3.1), (882., 6.4, 3.5))
    down(p, 1, loose, side=.281+.043*near, front=.143-.046*turn+.138*peer, high=.015+.023*near+.027*peer)
    p.reach(1, (.294+.041*answer, -.321-.039*answer, .29+.049*answer), explain,
            pole=(.313, .44, -1.), spin=61.+21.*answer, lift=3.6, protract=6.3,
            flex=5.3*answer-4.6, turn=8.-12.*answer)
    down(p, -1, loose, side=.269+.023*turn, front=.115+.036*talk+.129*peer, high=.016+.054*peer)
    p.reach(1, (.348, -.282, .241), arc(f, 858., 876., 879., 896.),
            pole=(.71, .2, -1.), lift=4.3, protract=8., spin=67., flex=5.6)
    # His right hand gathers toward the chest as the feet leave the board.
    catch = arc(f, 797., 815., 840., 858.)
    hold = arc(f, 808., 824., 832., 846.)
    spot = Vector((-.182+.034*breath, -.271-.04*breath+.021*hold-.039*jump, -.031+.042*hold+.064*breath))
    wrist = (p.pos('Chest') + p.absolute('Chest') @ spot)/p.actor.scale
    p.reach(-1, (-wrist.x, wrist.y, wrist.z), catch, pole=(.57, .42, -1.),
            spin=-24.+21.*breath+16.*hold, lift=4.9, protract=6.4,
            flex=9.2+8.6*breath+7.4*hold, turn=8.)


def guard(p):
    """Clear the water below the flight, then turn back to see the entry."""
    f = p.frame
    warn = arc(f, 768., 787., 794., 812.)
    see = arc(f, 793., 811., 816., 834.)
    end = arc(f, 811., 833., 849., 875.)
    react = pulse(f, 843.8, 4.7)
    active = arc(f, 766., 778., 888., 909.)
    scan = arc(f, 842., 863., 879., 909.)
    p.body(-8.1*warn+5.4*see+28.9*end, 4.5*warn-20.6*see-8.7*end+8.4*react,
           -5.1*warn-8.1*see+5.4*end)
    p.body(17.1*scan, 8.7*scan, -5.6*scan)
    watch(p, (18.42, 75.17, .07), (769., 783., 793., 805.), nod=-1.9, cant=-6.3)
    watch(p, 444, (795., 811., 850., 865.), delay=1.3, gaze=.8,
          nod=4.6*see-4.1*react, cant=-4.4*see+3.8*end)
    watch(p, (20.26, 72.2, .13), (850., 867., 883., 909.), cant=-3.4, nod=-4.7)
    p.lids(800.4, 846.2, 875.5, squint=.14*warn+.17*end)
    p.say((781., 4.2, 4.), (786.3, 6.8, 3.3), (793.4, 3.2, 3.7))
    hip(p, 1, active, side=.246-.012*end-.016*scan, front=.12-.015*see-.006*end,
        high=.138+.019*warn-.012*scan, spin=4.-3.*scan)
    signal = arc(f, 773., 789., 794., 811.)
    press = pulse(f, 794., 3.8)
    down(p, -1, active, side=.284+.023*see, front=.114+.058*end+.113*scan,
         high=.007+.022*warn+.036*scan)
    p.reach(-1, (.349-.048*press, -.427-.046*press, .307-.129*press),
            signal, pole=(.71, .44, -1.), lift=4.1, protract=8.3,
            spin=-63.+9.4*press, flex=-5.8+9.3*press, turn=-4.8)


def storyteller(p):
    """Leave a remark unfinished when the woman beside him looks up."""
    f = p.frame
    speak = arc(f, 769., 787., 795., 816.)
    ahead = arc(f, 794., 814., 824., 847.)
    after = arc(f, 823., 842., 849., 870.)
    stop = arc(f, 772., 785., 791., 808.)
    accent = pulse(f, 788.2, 3.6)
    loose = arc(f, 767., 780., 889., 910.)
    speak_again = arc(f, 845., 868., 878., 910.)
    p.body(-10.6*speak+22.5*ahead+8.9*after,
           -2.7*speak-9.*ahead+3.8*after, 7.8*speak-4.6*ahead-4.1*after)
    p.body(-38.*speak_again, 4.4*speak_again, 3.9*speak_again)
    watch(p, 560, (768., 780., 798., 812.), delay=1.,
          nod=3.1*accent-4.7*pulse(f, 790., 3.), cant=4.6)
    watch(p, 444, (801., 821., 851., 867.), delay=2.7, gaze=.87,
          cant=-5.4+7.3*after, nod=1.2-2.8*after)
    watch(p, 560, (845., 866., 880., 910.), nod=-4.1*pulse(f, 872., 3.7), cant=3.3)
    p.lids(807.9, 854.3, squint=.09*ahead)
    p.say((783., 4.7, 3.1), (789., 6.2, 3.7), (793.6, 3.4, 2.7), (800.4, 4.1, 2.9),
          (866., 4.8, 3.7), (872., 6.4, 3.1), (878., 4.4, 3.4))
    down(p, -1, loose, side=.294+.017*speak, front=.112+.06*ahead,
         high=.012+.025*speak, spin=-8.6)
    down(p, 1, loose, side=.286, front=.119+.083*speak, high=.01+.036*speak)
    p.reach(1, (.318, -.277, .164), arc(f, 841., 858., 864., 884.),
            pole=(.66, .47, -1.), lift=2.7, protract=7.8, spin=-51., flex=-2.6)
    p.reach(1, (.154+.078*accent, -.381-.051*accent, .196+.081*accent),
            stop, pole=(.54, .62, -1.), spin=48.+24.*accent, lift=3.1, protract=9.,
            flex=6.-7.2*accent, turn=-4.6*accent)


def notice(p):
    """A short nod, then lift the chin past the speaker to the board."""
    f = p.frame
    nod = pulse(f, 784.9, 3.1)
    lean = arc(f, 768., 783., 786., 803.)
    turn = arc(f, 786., 804., 818., 842.)
    entry = arc(f, 820., 839., 849., 872.)
    lift = arc(f, 790., 804., 810., 826.)
    loose = arc(f, 767., 779., 889., 912.)
    back = arc(f, 849., 872., 887., 912.)
    p.body(11.6*lean-10.4*turn+6.7*entry,
           1.7*lean-6.9*turn+6.2*entry+3.7*nod, 5.6*lean-4.3*turn+3.7*entry)
    p.body(11.2*back, -3.1*back, -5.8*back)
    watch(p, 559, (769., 778., 786., 799.), nod=-7.3*nod, cant=-4.1, gaze=.78)
    watch(p, 444, (787., 802., 858., 877.), delay=1.3, gaze=.82,
          nod=2.8*turn-1.7*entry, cant=5.1-9.8*entry)
    p.say((781.8, 4.3, 2.9), (798.1, 6.2, 3.2), (803., 3.1, 3.1))
    watch(p, 559, (858., 874., 887., 912.), cant=-5.4, nod=1.2-5.2*pulse(f, 881., 4.7))
    p.lids(792.3, 861.5, squint=.16*turn)
    hip(p, 1, loose, side=.22+.012*lean+.004*entry-.004*back, front=.106, high=.132+.016*turn)
    down(p, -1, loose, side=.301, front=.128+.062*entry, high=.014)
    p.reach(-1, (.292-.046*turn, -.341, .363+.154*turn),
            lift, pole=(.49, .34, -1.), spin=24.-29.*turn, flex=8.6-5.1*turn,
            lift=5.4, protract=8.)


def balcony_balance(k, f):
    if k == 578:
        shift = arc(f, 767., 784., 789., 809.)
        return Vector((.039, -.014, -.008))*shift
    if k == 579:
        near = arc(f, 768., 783., 786., 804.)
        away = arc(f, 786., 801., 807., 818.)
        return Vector((-.036*near+.029*away, -.015*near, -.006*near-.005*away))
    if k == 580:
        lift = arc(f, 767., 785., 791., 809.)
        tip = arc(f, 789., 805., 813., 828.)
        return Vector((-.033*lift+.041*tip, -.011*lift-.013*tip, -.013*lift-.008*tip))
    if k == 581:
        nod = arc(f, 767., 786., 790., 811.)
        watch = arc(f, 789., 809., 819., 845.)
        return Vector((-.044*nod+.042*watch, .014*nod-.016*watch,
                       -.004*nod-.008*watch))
    if k == 582:
        talk = arc(f, 769., 783., 787., 805.)
        see = arc(f, 789., 806., 818., 837.)
        peer = arc(f, 819., 838., 844., 865.)
        return Vector((.044*talk-.071*see-.042*peer,
                       -.011*talk+.019*see-.031*peer,
                       -.007*talk-.008*see-.021*peer))
    if k == 583:
        hear = arc(f, 768., 785., 788., 805.)
        turn = arc(f, 790., 809., 815., 840.)
        dip = arc(f, 816., 837., 843., 866.)
        return Vector((-.064*hear+.071*turn+.047*dip,
                       .011*hear-.024*turn-.044*dip,
                       -.009*hear-.018*turn-.043*dip))
    wave = arc(f, 768., 782., 787., 801.)
    hold = arc(f, 792., 809., 817., 835.)
    clap = arc(f, 818., 835., 858., 879.)
    finish = arc(f, 850., 863., 867., 881.)
    return Vector((.031*wave-.046*hold+.057*clap-.08*finish,
                   .029*wave+.066*pulse(f, 791., 6.9)*wave-.017*hold-.025*clap,
                   -.011*wave-.009*hold-.013*clap-.005*finish))


def high_guard(p):
    """A brief answer from the guard as he goes out of view."""
    f = p.frame
    look = arc(f, 767., 783., 790., 808.)
    stand = arc(f, 766., 776., 800., 810.)
    p.body(22.7*look, -3.3*look, 4.8*look)
    watch(p, 579, (769., 782., 789., 808.), cant=6.1, nod=2.4)
    hip(p, 1, stand, side=.253, front=.128)
    down(p, -1, stand, side=.292, front=.143)
    p.say((779., 4.3, 3.1), (785., 5.1, 3.5))
    p.lids(788.9)


def by_guard(p):
    """Glance over to the guard, then catch the raised arms in the distance."""
    f = p.frame
    reply = arc(f, 767., 781., 784., 801.)
    turn = arc(f, 784., 800., 804., 818.)
    free = arc(f, 766., 778., 809., 819.)
    p.body(-13.6*reply+16.5*turn, .8*reply-4.7*turn, -4.1*reply+2.1*turn)
    watch(p, 578, (769., 778., 785., 797.), nod=-3.1, cant=3.7)
    watch(p, 444, (786., 801., 805., 818.), nod=1.2, cant=-3.8)
    down(p, 1, free, side=.301, front=.132)
    down(p, -1, free, side=.293, front=.141)
    p.reach(-1, (.347, -.247, .254), reply, pole=(.21, .77, -1.),
            lift=3.3, protract=8.1, spin=48., turn=-5.3)
    p.lids(790.)


def on_rail(p):
    """Shift from one supporting palm to the other with both wrists planted."""
    f = p.frame
    hear = arc(f, 767., 782., 786., 804.)
    lean = arc(f, 788., 804., 810., 828.)
    p.weight(-9.3*hear+7.6*lean, -2.1*hear+3.7*lean, 2.8*hear-4.7*lean,
             fixed={1: -p.shift, -1: -p.shift})
    watch(p, 579, (767., 779., 783., 799.), cant=-5.3)
    watch(p, 444, (784., 802., 810., 828.), cant=5.1)
    p.lids(787.3, squint=.12*lean)


def towel(p):
    """Make space for a better view. Keep clear of the towel at the neck."""
    f = p.frame
    turn = arc(f, 767., 787., 790., 812.)
    lean = arc(f, 790., 807., 817., 845.)
    arm = arc(f, 766., 778., 832., 846.)
    p.body(-14.3*turn+5.9*lean, -4.3*turn+4.8*lean, 6.3*turn-5.6*lean)
    watch(p, (15.21, 81.46, 6.49), (767., 780., 782., 798.), cant=1.3, nod=3.7)
    watch(p, 444, (781., 798., 822., 845.), delay=1.83, cant=4.2*lean)
    hip(p, 1, arm, side=.251, front=.13)
    down(p, -1, arm, side=.296, front=.104+.089*turn, high=.018+.05*turn)
    p.lids(793.1)
    p.say((777., 4.1, 3.3), (783., 6.2, 3.1))


def cheer(p):
    """A half-finished conversation, then a hand cups toward the mouth."""
    f = p.frame
    speak = arc(f, 767., 781., 787., 804.)
    see = arc(f, 787., 803., 816., 833.)
    cheer = arc(f, 792., 809., 815., 830.)
    lean = arc(f, 817., 837., 844., 865.)
    arms = arc(f, 766., 779., 851., 866.)
    beat = pulse(f, 812., 3.5)
    p.body(9.4*speak-9.6*see+3.2*lean, 3.8*speak+2.6*see+4.7*lean,
           -5.8*speak+6.9*see-4.1*lean)
    watch(p, 583, (767., 780., 786., 801.), delay=.8,
          cant=-4.9, nod=2.8-6.*pulse(f, 784., 3.4))
    watch(p, 444, (787., 801., 844., 865.), delay=1.2, cant=4.8*see-5.*lean,
          nod=3.7*beat-1.6)
    p.lids(791.4, 835., squint=.14*lean)
    p.say((777., 5.2, 3.), (782.6, 4.4, 3.2), (808., 3.9, 3.),
          (813., 7.4, 3.4), (817., 4.8, 3.2))
    down(p, 1, arms, side=.292-.017*see, front=.128+.069*lean, high=.007+.028*speak)
    down(p, -1, arms, side=.292, front=.123+.035*speak+.111*lean)
    spot = Vector((-.147-.011*beat, -.137-.008*beat, -.121+.009*beat))
    wrist = (p.pos('Head') + p.absolute('Head') @ spot)/p.actor.scale
    p.reach(-1, (-wrist.x, wrist.y, wrist.z),
            cheer, pole=(.54, .14, -1.), spin=-42., flex=7.4,
            lift=6.4, protract=7.8, turn=3.6)


def unfold(p):
    """Release the opposite elbow and lean out to see where he lands."""
    f = p.frame
    hear = arc(f, 767., 783., 788., 804.)
    begin = arc(f, 787., 807., 815., 836.)
    land = arc(f, 817., 837., 843., 866.)
    front = arc(f, 766., 777., 855., 867.)
    release = arc(f, 780., 794., 798., 814.) + arc(f, 834., 846., 851., 861.)
    opening = arc(f, 788., 808., 834., 851.)
    loose = arc(f, 793., 811., 840., 854.)
    # The upper hand lifts clear before the lower forearm swings down.
    p.body(-11.7*hear+8.4*begin-3.6*land, -4.2*hear-12.3*begin+3.1*land,
           -5.7*hear+6.3*begin-4.3*land)
    p.clear(1, 8.0, 32.0, front)
    p.clear(-1, .4, 17., front)
    for side, turn, pitch in (('.L', -14.5, -16.5), ('.R', -10., 34.)):
        q = p.absolute('Forearm'+side).inverted() @ p.absolute('Chest')
        p.add('Hand'+side, q @ zq(turn*front) @ yq(pitch*front) @ q.inverted())
    down(p, -1, opening, side=.305+.026*begin, front=.192+.111*land, high=.039+.037*land)
    down(p, 1, loose, side=.301, front=.168+.133*land, high=.017+.068*land)
    p.reach(1, (.055+.08*begin, -.403, .376-.045*begin),
            release, pole=(.51, .67, -1.), spin=14., lift=3.2,
            flex=3.8, turn=4.5, protract=8.2)
    watch(p, 582, (767., 779., 787., 801.), cant=6.2,
          nod=1.6-7.6*pulse(f, 786.2, 3.8))
    watch(p, 444, (789., 805., 846., 866.), delay=1.78, cant=-3.5+6.8*land)
    p.lids(794.1, 843., squint=.13*land)
    p.say((782.4, 4.6, 3.8), (788., 6.1, 2.8), (833., 4.8, 5.2))


CLAPS = (833.656, 840.928, 848.128, 855.64, 863.872, 871.24)


def contact_samples(player):
    """Keep one evaluated pose at each of the six existing audible beats."""
    # The source is sampled on half frames. Include the actual instants
    # of hand contact in the frames passed to the pose solver as well.
    for fc in player.channel('Hand.L').curves:
        rows = {pt.co.x: pt.co.y for pt in fc.keyframe_points}
        rows.update({f: fc.evaluate(f) for f in CLAPS})
        edit(fc, rows.items(), 'LINEAR')


def applause(p):
    """Finish the wave. Keep the six existing applause beats in time."""
    f = p.frame
    wave = arc(f, 768., 782., 786., 803.)
    wait = arc(f, 789., 807., 815., 833.)
    drop = arc(f, 815., 837., 845., 863.)
    settle = arc(f, 844., 858., 866., 881.)
    # Bring the planes of the two palms together so the fingers glance
    # along the other hand on contact, keeping the existing clap timing.
    meet = arc(f, 818., 830., 874., 881.)
    if meet:
        a, b, c, d, e, last = CLAPS
        # The first and last closures also have a brief wrist roll on
        # the neighboring whole frame, as one palm slides over the other.
        angle = float(np.interp(f, (a, 834., b, c, d, e, 871., last),
                                (11.31, 11.62, 10.75, 9.98, 9.6, 9.98, 11.14, 10.2)))
        for s, side in ((1, '.L'), (-1, '.R')):
            fore = p.absolute('Forearm'+side)
            correction = yq(-s*3.6*meet) @ zq(s*angle*meet)
            p.add('Hand'+side, fore.inverted() @ correction @ fore)
    p.body(-4.8*wave+7.9*wait+4.6*drop-4.3*settle,
           1.6*wave-4.6*pulse(f, 791.3, 5.8)+6.3*wait+7.4*drop-5.*settle, 4.5*wave-6.4*wait+4.1*drop)
    down(p, 1, arc(f, 785., 802., 816., 826.), side=.292, front=.14)
    down(p, -1, arc(f, 766., 775., 817., 827.), side=.284, front=.124)
    watch(p, 444, (768., 785., 854., 881.), delay=2.25, cant=-5.7*wave+4.4*wait-5.2*drop)
    p.say((783.6, 7.1, 3.3), (790., 3.9, 3.), (837., 5.5, 4.), (844., 6.2, 3.7))
    p.lids(797., 846.2, squint=.15*drop)


CUES = {556: shade, 557: companion, 558: guard, 559: storyteller, 560: notice,
        578: high_guard, 579: by_guard, 580: on_rail, 581: towel,
        582: cheer, 583: unfold, 584: applause}


def stage(k, p):
    if FIRST < p.frame < LAST[k]:
        p.shift = balance(k, p.frame)
        plant(p, p.shift)
        CUES[k](p)


# Each column follows a different moment in a gesture. The hand already
# has a relaxed pose supplied by the costume and expression modifiers.
# These are additional, asynchronous changes from that pose.
HANDS = {
    (556, -1): {
        'Tucked thumb': ((766, 0), (778, 1), (884, 1), (904, 0)),
        'Gather': ((768, 0), (777, .62), (784, .13), (792, 0), (802, .04), (814, .72),
                   (822, .35), (833, .59), (843, .31), (852, .03), (862, .28), (875, .61), (894, 0)),
        'Spread': ((779, 0), (788, .31), (796, .72), (804, .37), (810, 0),
                   (843, 0), (853, .75), (864, 0))},
    (556, 1): {
        'Gather': ((769, 0), (777, .43), (786, .06), (796, .22), (808, .08),
                   (821, .38), (830, .19), (838, .49), (846, .12), (859, .37), (871, .58), (889, 0))},
    (557, 1): {
        'Gather': ((778, 0), (782, .54), (789, .06), (796, .57), (805, .29),
                   (812, .55), (821, .22), (836, .69), (845, .12), (857, .53), (875, .16), (884, .49), (895, 0)),
        'Indicate': ((780, 0), (786, .43), (789, .71), (793, 0))},
    (557, -1): {
        'Gather': ((777, 0), (786, .35), (797, .72), (804, .29), (811, .76),
                   (816, .53), (824, .86), (832, .36), (843, .14), (855, .4), (870, .72), (889, 0)),
        'Spread': ((835, 0), (844, .55), (851, 0))},
    (558, 1): {
        'Gather': ((769, 0), (786, .11), (795, 0), (812, .19), (824, .04),
                   (838, .08), (853, .02), (868, .16), (882, .09), (903, 0))},
    (558, -1): {
        'Gather': ((767, 0), (775, .42), (785, .08), (791, .13), (795, 0),
                   (807, .71), (816, .28), (831, .59), (844, .24), (855, .33), (869, .52), (893, 0)),
        'Spread': ((781, 0), (787, .47), (794, .85), (802, 0))},
    (559, 1): {
        'Gather': ((770, 0), (777, .45), (782, .41), (788, .05), (795, .14),
                   (814, .68), (820, .24), (834, .44), (849, .19), (863, .11), (875, .54), (894, 0)),
        'Indicate': ((780, 0), (788, .85), (793, .41), (801, 0))},
    (559, -1): {
        'Gather': ((774, 0), (791, .48), (802, .14), (817, .33), (833, .19),
                   (841, .47), (867, .17), (878, .41), (898, 0))},
    (560, 1): {
        'Spread': ((769, 0), (782, .17), (793, .04), (810, .24), (836, .12),
                   (845, .29), (859, .04), (879, .23), (891, 0))},
    (560, -1): {
        'Gather': ((769, 0), (780, .48), (790, .17), (799, .1), (809, .46),
                   (817, .28), (829, .54), (840, .19), (855, 0)),
        'Indicate': ((795, 0), (804, .89), (812, 0))},
    (578, -1): {
        'Gather': ((767, 0), (774, .32), (783, .11), (791, .54), (801, 0))},
    (579, -1): {
        'Gather': ((767, 0), (775, .48), (784, .06), (793, .41), (802, .24), (814, 0)),
        'Spread': ((775, 0), (783, .64), (792, 0))},
    (579, 1): {
        'Gather': ((772, 0), (782, .28), (792, .16), (798, .57), (813, 0))},
    (580, -1): {
        'Spread': ((788, 0), (801, .45), (811, .16), (819, 0))},
    (580, 1): {
        'Spread': ((769, 0), (779, .48), (792, .06), (800, 0))},
    (581, -1): {
        'Gather': ((773, 0), (783, .14), (791, .57), (805, .27), (814, .49), (831, 0))},
    (581, 1): {
        'Gather': ((771, 0), (779, .28), (792, .13), (806, .43), (823, .24), (837, 0))},
    (582, 1): {
        'Gather': ((768, 0), (778, .32), (786, .12), (802, .47), (814, .2),
                   (822, .51), (837, .25), (850, .36), (858, 0))},
    (582, -1): {
        'Gather': ((772, 0), (784, .4), (797, .14), (807, .55), (814, .18),
                   (822, .77), (838, .09), (845, .39), (860, 0))},
    (583, -1): {
        'Gather': ((785, 0), (797, .25), (804, .69), (816, .38), (831, .71),
                   (842, .3), (856, 0))},
    (583, 1): {
        'Gather': ((783, 0), (794, .53), (803, .18), (822, .31), (830, .19),
                   (838, .64), (857, 0))},
    (584, -1): {
        'Gather': ((770, 0), (783, .44), (792, .19), (806, .57), (817, .15), (824, 0))},
    (584, 1): {
        'Gather': ((767, 0), (778, .31), (784, .05), (795, .46), (802, .63),
                   (813, .32), (823, 0)),
        'Spread': ((778, 0), (783, .58), (792, 0))}
}


def activation(f, curve):
    for (a, x), (b, y) in zip(curve, curve[1:]):
        if a <= f <= b:
            return x+(y-x)*ease(f, a, b)
    return 0.


def ramp(x, a, b):
    t = np.clip((x-a)/(b-a), 0., 1.)
    return t*t*(3.-2.*t)



def phalanges(faces, mask, original, aim, curl, oppose, effect):
    """Rotate each edge with both adjoining pads to preserve finger volume."""
    subset = faces[mask[faces].all(1)]
    index = np.full(len(mask), -1, dtype=int)
    index[mask] = np.arange(len(original))
    local = index[subset]
    edge = np.vstack([local[:, [0, 1]], local[:, [1, 2]], local[:, [2, 0]]])
    i, j = np.unique(np.vstack((edge, edge[:, ::-1])), axis=0).T
    length = len(original)
    a, b = np.cos(curl), np.sin(curl)
    u, v = np.cos(oppose), np.sin(oppose)
    rotate = np.stack((u*a, v, -u*b, -v*a, u, v*b, b, np.zeros(length), a),
                      axis=1).reshape(-1, 3, 3)
    source = original[i]-original[j]
    wish = .5*np.einsum('ijk,ik->ij', rotate[i]+rotate[j], source)-source
    w = 1./(1.+(np.linalg.norm(source, axis=1)/.009)**2)
    def gather(x):
        return np.column_stack([np.bincount(i, w*c, minlength=length) for c in x.T])
    hold = .057 + 18.*(1.-effect)**2
    inverse = (1./(hold+np.bincount(i, w, minlength=length)))[:, None]
    move = aim-original
    rhs = gather(wish) + hold[:, None]*move
    for _ in range(48):
        move = (rhs+gather(move[j]))*inverse
    # Preserve the orientation of even the narrow triangles at the
    # finger webs. Bending the joint can otherwise invert those faces.
    a, b, c = np.moveaxis(original[local], 1, 0)
    n = np.cross(b-a, c-a)
    area = np.linalg.norm(n, axis=1)
    n = np.einsum('ijk,ik->ij', rotate[local].mean(axis=1), n)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1.e-12)[:, None]
    for _ in range(7):
        a, b, c = np.moveaxis((original+move)[local], 1, 0)
        measure = np.einsum('ij,ij->i', np.cross(b-a, c-a), n)
        err = np.clip(measure, .79*area, 1.39*area)-measure
        active = abs(err) > 1.e-10
        if not np.any(active):
            break
        edges = np.stack((b-c, c-a, a-b), axis=1)
        grad = np.cross(edges[active], n[active, None])
        step = .74*err[active]/np.maximum((grad*grad).sum(axis=(1, 2)), 1.e-12)
        np.add.at(move, local[active], step[:, None, None]*grad)
    return move

def fingers(player, k, s, mesh, resting):
    """Independent rolling joints in the local plane of each palm."""
    j = 9 if s == 1 else 16
    w = mesh['w'][:, j].astype(float)
    kept = w > 21.
    pivot = mesh['sk'][j, 0]
    rest = mesh['v'] - pivot
    # Identify the longitudinal and transverse axes from this hand's
    # geometry. The positive third axis points toward the soft pads.
    H = np.asarray(player.arms[s][-1].to_matrix())
    palm = rest[w > 197] @ H.T
    distal = palm[:, 2] < max(-.188, np.percentile(palm[:, 2], 4.))
    forward = palm[distal].mean(0)
    forward /= np.linalg.norm(forward)
    normal = np.linalg.svd(palm-palm.mean(0), full_matrices=False)[2][-1]
    if normal[0]*s > 0.:
        normal *= -1.
    side = np.cross(normal, forward)
    side /= np.linalg.norm(side)
    axes = H.T @ np.column_stack((forward, s*side, np.cross(forward, side)))
    raw = rest[kept] @ axes
    size = raw[:, 0].max()/.202
    t, u, v = (raw/size).T
    x, y, z = ((resting[kept]-pivot) @ axes / size).T
    thumb = ramp(u, .047, .068)*ramp(t, .018, .052)
    little = ramp(u, -.023, -.03)
    index = ramp(u, .019, .027)
    effect = ramp(w[kept], 25., 177.)
    out = {}
    if (k, s) == (556, -1):
        # The source thumb fold also catches the radial edge of the
        # index finger. Let only the thumb turn around its own base.
        thumb = ramp(u, .053, .071)*ramp(t, .017, .054)
        fold = .56*thumb
        a, b = t-.0415, u-.0354
        co, si = np.cos(fold), np.sin(fold)
        x = .0415+a*co+b*si
        y = .0354+b*co-a*si-.121*(u-.004)*ramp(t, .107, .193)
        z = v-(.011+.003*index-.003*little)*ramp(t, .101, .174)-.003*thumb
        q = np.column_stack((x, y, z))
        raw_local = np.column_stack((t, u, v))
        q = raw_local+phalanges(mesh['f'], kept, raw_local, q, np.zeros_like(t), fold, effect)
        x, y, z = q.T
        change = np.zeros_like(rest)
        change[kept] = (q @ axes.T)*size+pivot-resting[kept]
        out['Tucked thumb'] = change
    for label in HANDS[k, s]:
        if label in out:
            continue
        if label == 'Gather':
            bend = .94+.26*little-.21*index
            opposition = .39
            opening = -.068
        elif label == 'Indicate':
            bend = .89+.12*little-1.28*index
            opposition = .33
            opening = .027
        else:
            bend = -.33+.13*little-.074*index
            opposition = -.13
            opening = .143
        r, h = x.copy(), z.copy()
        curl = np.zeros_like(x)
        # Proximal phalanges carry both distal joints. Start at the tips,
        # rolling the ring and small fingers farther than the index.
        for hinge, angle, width in ((.174, .252, .007), (.14, .47, .009), (.099, .37, .011)):
            center = hinge-(.015+.005*(hinge > .12))*little
            depth = .003-.014*ramp(u, -.03, .04)+.13*(hinge-.098)
            theta = angle*bend*ramp(t-center, -width, width)*(1.-thumb)
            curl += theta
            co, si = np.cos(theta), np.sin(theta)
            a, b = r-center, h-depth
            r = center+a*co-b*si
            h = depth+a*si+b*co
        g = y*(1.+opening*ramp(t, .098, .19)*(1.-thumb))
        # Oppose the thumb toward the index independently of the long
        # fingers. The hand shading the eyes already has a tucked thumb.
        theta = opposition*thumb*(.24 if (k, s) == (556, -1) else 1.)
        co, si = np.cos(theta), np.sin(theta)
        a, b = r-.057, g-.031
        q = np.column_stack((.057+a*co+b*si, .031+b*co-a*si, h+.026*theta))
        delta = np.zeros_like(rest)
        move = phalanges(mesh['f'], kept, np.column_stack((x, y, z)), q, curl, theta, effect)
        delta[kept] = (move @ axes.T)*(effect*size)[:, None]
        out[label] = delta
    return out


LOWER = (556, 557, 558, 559, 560)
DECK = 'Raised walkways • individual wet redwood planks'
COMPRESSION = .0035


def support(k):
    return ((FIRST, 0.), (779., 1.), (LAST[k]-17., 1.), (LAST[k], 0.))


def plank_tops(sc):
    """Find the individual boards beneath the five lower-deck positions."""
    plank = sc.objects[DECK]
    mesh = plank.data
    verts = np.empty((len(mesh.vertices), 3), dtype='f')
    mesh.vertices.foreach_get('co', verts.ravel())
    M = np.asarray(plank.matrix_world)
    xyz = verts @ M[:3, :3].T + M[:3, 3]
    mesh.calc_loop_triangles()
    tri = np.empty((len(mesh.loop_triangles), 3), dtype='i')
    mesh.loop_triangles.foreach_get('vertices', tri.ravel())
    faces = xyz[tri]
    lo, hi = faces.min(1), faces.max(1)
    local = ((lo[:, 0] < 22.1) & (hi[:, 0] > 23.1) & (hi[:, 1] > 74.1)
             & (lo[:, 1] < 80.9) & (lo[:, 2] > 1.22) & (hi[:, 2] < 1.24))
    assert local.any()
    return np.unique(np.column_stack(((hi[local, 1]+lo[local, 1])*.5, hi[local, 2])), axis=0)


def soles(player, k, mesh, tops):
    """Support each heel, forefoot and toe against the height of its plank."""
    source = Pose(player, 806.)
    loc, rot = source.world()
    assert np.allclose(stretch(player, 806.), 1.)
    delta = np.zeros_like(mesh['v'])
    # A few sole vertices share up to two percent of their weight with
    # the shin. Account for that small rotation when the knee bends.
    axes = {'Foot.L': [], 'Foot.R': []}
    for f in range(779, LAST[k]-15, 3):
        p = Pose(player, float(f))
        plant(p, balance(k, f))
        for foot in axes:
            lower = p.absolute(foot.replace('Foot', 'Shin'))
            axes[foot].append(tuple((rot @ lower).to_matrix()[2]))
    for name, col in (('Foot.L', 12), ('Foot.R', 19)):
        keep = mesh['w'][:, col] > 202
        foot = np.asarray(loc + rot @ source.pos(name))
        R = np.asarray((rot @ source.absolute(name)).to_matrix())
        local = mesh['v'][keep]-mesh['sk'][col, 0]
        pos = local @ R.T + foot
        nearest = np.abs(pos[:, 1, None]-tops[None, :, 0]).argmin(1)
        gap = pos[:, 2]-tops[nearest, 1]-COMPRESSION
        residual = local @ (np.asarray(axes[name])-R[2]).T
        gap += residual.min(1) * (1.-mesh['w'][keep, col]/255.)
        # Smooth only the last fraction of a millimetre of compression.
        dz = .00034*np.logaddexp(0., (-gap-.000062)/.00034)
        delta[keep] = dz[:, None]*R[2]
    return delta


def rest_shape(obj, k):
    """Start with the hand as it is during the close view."""
    data = obj.data
    xyz = np.empty((len(data.vertices), 3), dtype='f')
    data.vertices.foreach_get('co', xyz.ravel())
    for prefix in ('Pattern ', 'Palms '):
        attr = data.attributes.get(prefix+str(k))
        if attr is not None:
            d = np.empty_like(xyz)
            attr.data.foreach_get('vector', d.ravel())
            xyz += d
    return xyz


def anchors(mesh, body, trim, weights, s):
    """Attach the existing drops of water to points on the moving fingers."""
    from mathutils.bvhtree import BVHTree
    col = 9 if s == 1 else 16
    keep = np.flatnonzero(weights[:, col] > 18)
    faces = mesh['f']
    faces = faces[(mesh['w'][:, col][faces] > 18).all(1)]
    ix, local = np.unique(faces.ravel(), return_inverse=True)
    bvh = BVHTree.FromPolygons(body[ix].tolist(), local.reshape(-1, 3).tolist(), all_triangles=True)
    links = [bvh.find_nearest(tuple(x)) for x in trim[keep]]
    feet = np.array([tuple(r[0]) for r in links])
    tri = faces[[r[2] for r in links]]
    a, b, c = np.moveaxis(body[tri].astype(float), 1, 0)
    vec = np.stack((b-a, c-a), axis=2)
    uv = np.einsum('ijk,ik->ij', np.linalg.pinv(vec), feet-a)
    weights = np.column_stack((1.-uv.sum(axis=1), uv))
    return keep, tri, weights


def keys(obj, fields, name):
    if not fields:
        return
    # Some distant figures share the underlying body mesh. Keep this
    # gesture on one person without changing the other users' geometry.
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    assert obj.data.shape_keys is None
    base = np.empty((len(obj.data.vertices), 3), dtype='f')
    obj.data.vertices.foreach_get('co', base.ravel())
    import bpy
    obj.shape_key_add(name='Basis', from_mix=False)
    ad = obj.data.shape_keys.animation_data_create()
    action = bpy.data.actions.new(name)
    ad.action = action
    for title, delta, curve in fields:
        tag = obj.shape_key_add(name=title, from_mix=False)
        tag.data.foreach_set('co', np.ascontiguousarray(base+delta, dtype='f').ravel())
        tag.value = 0.
        fc = action.fcurves.new(tag.path_from_id('value'), index=0)
        a, b = int(curve[0][0]), int(curve[-1][0])
        edit(fc, [(float(f), activation(f, curve)) for f in range(a, b+1)], 'LINEAR')
    if hasattr(ad, "action_slot") and not ad.action_slot:
        ad.action_slot = action.slots[0]
    obj.data.update()


def details(sc, k, player, tops):
    if not any((k, s) in HANDS for s in (1, -1)):
        return
    owner = actor(sc, k)
    trim = sc.objects.get('Sea bathing • '+str(k))
    path = ROOT/'geometry'
    with np.load(path/'people'/(company()[k]['key']+'.npz')) as q:
        mesh = {tag:q[tag] for tag in ('v', 'w', 'sk', 'f')}
    body = rest_shape(owner, k)
    assert body.shape == mesh['v'].shape
    if trim is not None:
        drops = rest_shape(trim, k)
        with np.load(path/'close'/('detail%d.npz' % k)) as q:
            weights = q['w']
        assert len(drops) == len(weights)
    main, extras = [], []
    if k in LOWER:
        main.append(('On the wet boards', soles(player, k, mesh, tops), support(k)))
    for s, side in ((1, 'left'), (-1, 'right')):
        if (k, s) not in HANDS:
            continue
        if trim is not None:
            # The beads on the visor hand are stored on the uncurled
            # mesh. Match them there before moving the thumb into place.
            base = mesh['v'] if (k, s) == (556, -1) else body
            keep, tri, uv = anchors(mesh, base, drops, weights, s)
        for title, delta in fingers(player, k, s, mesh, body).items():
            curve = HANDS[k, s][title]
            field = title+' • '+side
            main.append((field, delta, curve))
            if trim is None:
                continue
            extra = np.zeros_like(drops)
            move = delta[tri]
            if title == 'Tucked thumb':
                move += body[tri]-base[tri]
            extra[keep] = np.einsum('ij,ijk->ik', uv, move)
            extras.append((field, extra, curve))
    keys(owner, main, 'By the high board • '+str(k))
    keys(trim, extras, 'Drops on the fingers • '+str(k))


def translate(k, player):
    curves = player.lookup['location']
    frames = set(range(FIRST, LAST[k]+1))
    for c in curves:
        frames.update(q.co.x for q in c.keyframe_points if FIRST < q.co.x < LAST[k])
    change = {}
    for f in sorted(frames):
        p = Pose(player, f)
        loc, rot = p.world()
        d = rot @ scaled(balance(k, f), stretch(player, f))
        if k in LOWER:
            d.z -= COMPRESSION*activation(f, support(k))
        change[f] = loc + d
    for j, c in enumerate(curves):
        rows = {q.co.x:q.co.y for q in c.keyframe_points}
        rows.update({f:pos[j] for f, pos in change.items() if FIRST < f < LAST[k]})
        for f in (FIRST, LAST[k]):
            rows.setdefault(f, c.evaluate(f))
        edit(c, rows.items(), 'LINEAR')


def expression(k, player):
    """Keep the eyelids and speech shapes in step with the new facial rotations."""
    import bpy
    import salon
    g = bpy.data.node_groups.get('Portrait modeling • '+str(k))
    if g is None:
        return
    labels = {q.label:q.outputs[0].path_from_id('default_value') for q in g.nodes if q.type == 'VALUE'}
    curves = g.animation_data.action.fcurves
    person = curves.find(labels['Person'])
    frames, weight = salon.values(player.rig, k, (FIRST, FIRST+9, LAST[k]+28))
    for j, label in enumerate(('Diction', 'Eyelids', 'Lip round'), 1):
        c = curves.find(labels[label])
        rows = {q.co.x:q.co.y for q in c.keyframe_points if q.co.x <= FIRST or q.co.x >= LAST[k]}
        for f, value in zip(frames, weight[:, j]):
            if not FIRST <= f <= LAST[k]:
                continue
            w = arc(f, FIRST, FIRST+9, LAST[k]-11, LAST[k])
            rows[float(f)] = (1.-w)*c.evaluate(f)+w*person.evaluate(f)*value
        edit(c, rows.items(), 'LINEAR')


def apply(sc):
    """Animate the twelve standing spectators and return counts of posed bones."""
    marks = Sightlines()
    players = {k: Patron(actor(sc, k).parent, marks) for k in CUES}
    marks.prepare({444: Patron(actor(sc, 444).parent, marks), **players})
    tops = plank_tops(sc)
    changed = {}
    for k, a in players.items():
        details(sc, k, a, tops)
        if k == 584:
            contact_samples(a)
        changed[k] = len(a.perform(k, (FIRST, LAST[k]), stage))
        translate(k, a)
        a.action.update_tag()
        a.rig.update_tag()
        expression(k, a)
    return changed
