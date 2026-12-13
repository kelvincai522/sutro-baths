"""Bathers by the far springboard, after splashwatch.

The two men who start with clasped hands have different reasons to let go.
Only upper-body rotations change. The hip, leg chains, deck marks and board
remain in their existing actions.
"""

from mathutils import Vector

from islanders import Pose, Rehearsal, arc, basis, clamp, ease, pulse, yq, zq
from onlookers import actor
from signallead import Patron


FIRST = 550
LAST = {447: 646, 553: 646, 554: 658, 555: 646, 556: 646, 557: 646}


class Sightlines:
    """Sample both sides of a conversation before replacing either action."""

    def __init__(self):
        self.points = {}

    def at(self, target, frame):
        if isinstance(target, tuple):
            return Vector(target)
        points = self.points[target]
        u = clamp(frame - FIRST, 0., len(points) - 1.00001)
        j = int(u)
        return points[j].lerp(points[j+1], u-j)

    def sample(self, players, rehearse=False):
        marks = {}
        for k, player in players.items():
            points = []
            for f in range(FIRST, max(LAST.values())+1):
                p = Rehearsal(player, f) if rehearse else Pose(player, f)
                if rehearse and f < LAST[k]:
                    stage(k, p)
                loc, rotation = p.world()
                eyes = loc + rotation @ ((p.pos('Eye.L') + p.pos('Eye.R'))*.5)
                if k == 443:
                    # Hold the gaze just above the surface on submersion.
                    eyes.z = max(.12, eyes.z)
                points.append(eyes)
            marks[k] = points
        self.points.update(marks)


def board(p):
    """The next diver rolls his shoulders, then sees the release."""
    f = p.frame
    breath = arc(f, 552., 569., 572., 589.)
    back = arc(f, 561., 577., 581., 596.)
    look = arc(f, 580., 600., 611., 640.)
    bend = arc(f, 597., 613., 623., 645.)
    loose = arc(f, 550., 561., 636., 646.)
    p.weight(-4.6*breath + 21.4*look, -3.3*breath + 4.1*look + 7.1*bend,
             -3.8*breath + 4.7*look - 2.1*bend, free=(-1, 1))
    p.shrug(1, 6.8*breath, -6.2*back + 3.3*bend)
    p.shrug(-1, 4.8*breath, -4.4*back)
    p.clear(1, 8.1 + 2.9*breath, 5.6*loose - 13.6*back + 6.7*look, loose)
    p.clear(-1, 7.4 + 1.7*breath + 4.9*look, 1.7*loose - 7.1*back - 6.7*look, loose)
    p.watch((18.98, 68.72, 1.495), (553., 566., 573., 589.), cant=-3.3, nod=4.8*breath)
    p.watch(443, (582., 597., 617., 643.), delay=1.5, cant=3.1 - 6.3*bend)
    p.lids(578., 611., squint=.1*look)


def behind_board(p):
    """Peer around the diver, still cradling the opposite elbow."""
    f = p.frame
    watch = arc(f, 556., 578., 598., 617.)
    after = arc(f, 602., 621., 628., 645.)
    p.body(6.4*watch - 6.7*after, .9*watch + 2.2*after, -10.6*watch + 5.7*after)
    p.watch(447, (554., 570., 588., 605.), cant=5.4, nod=1.1)
    p.watch(443, (602., 616., 626., 644.), delay=3.2, cant=3.6)
    fold = arc(f, 550., 562., 632., 646.)
    # Bring the crossed forearms forward of the jersey at different heights.
    p.clear(1, 4.1, 19.9, fold)
    p.clear(-1, .1, 23.4, fold)
    for side, turn, pitch in (('.L', -14.5, -16.5), ('.R', 11.8, 1.9)):
        q = p.absolute('Forearm'+side).inverted() @ p.absolute('Chest')
        p.add('Hand'+side, q @ zq(turn*fold) @ yq(pitch*fold) @ q.inverted())
    p.lids(599.4)


# Align the middle finger and the back of 554's left hand with the tangent
# of his temple. The two rest directions are measured on this bather's mesh.
PALM = (basis(Vector((-.415, .46, .806)), Vector((1., -.05, .18))) @
        basis(Vector((.0615, -.1168, -.1274)), Vector((.677, -.293, .675))).inverted())


def brush_hair(p):
    """Wipe water back over the ear, then look towards the splash."""
    f = p.frame
    roll = arc(f, 557., 578., 599., 616.)
    brush = arc(f, 561.6, 582., 597., 619.)
    sweep = ease(f, 582., 597.)
    loose = arc(f, 552., 569., 635., 657.)
    settle = arc(f, 603., 619., 631., 653.)
    split = arc(f, 550., 554., 653., 658.)
    # The upper palm leaves the lower one before the wrists move apart.
    palms = {1: ((.008 + .09*(1.-split))*split, -.048*split, .036*split),
             -1: (0., 0., -.014*split)}
    p.weight(-11.*roll + 6.*settle, 8.*roll + 3.8*settle, 3.3*roll - 5.7*settle,
             fixed=palms if split else ())
    p.turn(-18., -4.8 + 2.1*sweep, 9., roll)
    p.watch(443, (603., 619., 631., 653.), delay=3.6, cant=-4.7)
    p.lids(583.8, 617., squint=.19*roll)

    # Let the other arm fall toward the thigh. The lifting hand first
    # passes in front of the chest and travels farther out on its return.
    # Leave both elbows slightly bent when the arms settle.
    p.reach(-1, (.269 - .009*roll + .014*settle,
                 -.078 - .039*roll - .041*settle + .022*pulse(f, 591., 7.5),
                 -.012 - .002*settle), loose, pole=(.37, 1., -.46),
            spin=-8.5 + 3.4*roll, lift=-2., protract=-1.)
    p.reach(1, (.305 + .018*pulse(f, 610., 5.3) - .009*settle,
                -.23 + .11*settle, .128 - .110*settle),
            arc(f, 554., 573., 632., 654.), pole=(.61, .74, -1.),
            lift=1., spin=-13., protract=4.)
    if brush > .00001:
        # Follow the head during contact, peeling the palm away before
        # the elbow goes down. The wrist target is already in rig metres.
        spot = Vector((.165 + .011*sweep + .0023*pulse(f, 590., 4.2)
                       + .076*ease(f, 597., 605.),
                       -.148 + .069*sweep, -.044 + .032*sweep))
        head = p.absolute('Head')
        wrist = p.pos('Head') + head @ spot
        p.reach(1, wrist/p.actor.scale, brush, pole=(.24, -.9, -1.),
                spin=19. + 4.*sweep, lift=8., protract=8.2)
        p.blend('Hand.L', p.absolute('Forearm.L').inverted() @ head @ PALM, brush**3)


def clasp_behind(p):
    """The next man's joined hands rise behind him as he leans forward."""
    f = p.frame
    turn = arc(f, 552., 575., 582., 600.)
    lean = arc(f, 590., 607., 618., 639.)
    hold = arc(f, 550., 559., 635., 646.)
    lift = arc(f, 587., 604., 611., 633.)
    relax = arc(f, 605., 625., 635., 646.)
    if hold:
        # Draw both hands in to the small of the back. The upper palm
        # rolls inward as the hands settle together again.
        offsets = {
            s: ((s*.006 - .056)*hold - .014*lean,
                (s*(.035 + .004*lean) - .070)*hold - .02*lift - .029*lean - .017*relax,
                (s*(.025 + .004*lean) - .019)*hold + .033*lift)
            for s in (-1, 1)
        }
        p.weight(-4.4*turn + 8.1*lean, -3.4*turn + 2.4*lean,
                 3.7*turn - 5.3*lean, fixed=offsets)
        fore = p.absolute('Forearm.L')
        pitch = 5.2*hold - 2.7*lean + 3.6*arc(f, 620., 631., 635., 646.)
        p.add('Hand.L', fore.inverted() @ zq(13.3*hold + 7.*lean) @ yq(pitch) @ fore)
    p.watch((11.735, 81.2, 5.2), (554., 571., 584., 601.), nod=1.5, cant=-4.4)
    p.watch((17.3, 74.3, .16), (593., 611., 622., 645.), nod=-2.6, cant=4.3)
    p.lids(590.3, squint=.1*lean)


LANE = (15.1, 74.2, .09)


def speaker(p):
    """Set one hand at the hip and indicate a spot in the lane with the other."""
    f = p.frame
    address = arc(f, 556., 572., 591., 605.)
    side = arc(f, 585., 602., 611., 635.)
    hip = arc(f, 573., 592., 614., 638.)
    unfold = arc(f, 571., 589., 616., 638.)
    lift = arc(f, 585., 598., 606., 620.5)
    push = arc(f, 595., 603., 606., 616.)
    split = arc(f, 550., 557., 633., 643.)
    slip = pulse(f, 576., 3.2)
    palms = {1: ((.006 + .09*(1.-split))*split, -.043*split - .012*slip,
                 .032*split + .007*slip),
             -1: (0., .006*split, -.021*split)}
    p.weight(6.6*address - 15.*side, -3.6*address + 1.5*side,
             3.6*address - 8.4*side, fixed=palms if split else ())
    p.reach(1, (.227, -.099, .131 - .013*side), hip, pole=(1., 1.28, 0.),
            protract=-3., spin=5., flex=-28., lift=-1.4)
    p.reach(-1, (.249, -.213, .061), unfold, pole=(.79, .56, -1.), spin=-11., lift=-2.)
    p.reach(-1, (.286 + .112*push, -.304 - .061*push, .277 - .065*push), lift,
            pole=(.32, .53, -1.), spin=53. - 48.*push, flex=8.6*push,
            turn=6.2 - 4.9*push, lift=3.6, protract=8.3)
    p.watch(556, (554., 569., 589., 606.), cant=-6.3, nod=1.7 - 4.1*pulse(f, 583., 3.2))
    p.watch(LANE, (589., 601., 617., 641.), cant=4.6, nod=-2.8 + 3.2*pulse(f, 603., 4.8))
    p.say((570.3, 4.2, 2.6), (576.5, 6.7, 3.3), (582.6, 4.4, 2.8),
          (594.2, 5.8, 3.6), (600., 7.3, 3.9))
    p.lids(565., 594., squint=.09*side)


def listener(p):
    """Look back to hear the remark, nod, then follow the hand."""
    f = p.frame
    hear = arc(f, 562., 580., 592., 614.)
    see = arc(f, 593., 611., 625., 645.)
    nod = pulse(f, 589.2, 3.6)
    arms = arc(f, 550., 560., 634., 646.)
    p.weight(-32.4*hear + 7.8*see, -6.2*hear - 3.4*see + 1.8*nod,
             -7.8*hear + 4.7*see, free=(-1, 1))
    p.clear(1, 1.7, 2.9, arms - .57*hear)
    p.clear(-1, 13.3, 8.6, arms - .54*hear)
    p.watch(557, (559., 578., 595., 612.), cant=3.7, nod=1.6 - 9.3*nod, gaze=.85)
    p.watch(LANE, (598., 613., 625., 645.), cant=-4.8, nod=2.4)
    p.shrug(1, 4.7*hear, -3.7*hear)
    p.say((587.2, 6.2, 3.), (592.8, 3.8, 2.1))
    p.lids(569., 603.)


CUES = {447: board, 553: behind_board, 554: brush_hair,
        555: clasp_behind, 556: listener, 557: speaker}


def stage(k, p):
    if FIRST < p.frame < LAST[k]:
        CUES[k](p)


def apply(sc):
    marks = Sightlines()
    players = {k: Patron(actor(sc, k).parent, marks) for k in LAST}
    partners = {k: players[k] for k in (447, 556, 557)}
    # The ring performer supplies only an eyeline. Rehearse the partners
    # together so a change of lean also changes the other man's gaze.
    marks.sample({443: Patron(actor(sc, 443).parent, marks), **partners})
    marks.sample(partners, rehearse=True)
    changed = {}
    for k, player in players.items():
        names = player.perform(k, (FIRST, LAST[k]), stage)
        assert names and all(n.startswith(('Lumbar', 'Ribs', 'Chest', 'Neck', 'Head',
                                          'Eye.', 'Lids ', 'Jaw', 'Collar.', 'Upper arm.',
                                          'Forearm.', 'Hand.')) for n in names), (k, names)
        player.action.update_tag()
        player.rig.update_tag()
        changed[k] = len(names)
    return changed
