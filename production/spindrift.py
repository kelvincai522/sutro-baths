"""Fine spray and entrained air for the approach and first plunge.

Bake-time pass on SEAFOAM. The resulting scene uses standard Blender nodes
and shape keys only. The spray tables locate the birth of each fluid parcel.
They are not needed when opening or rendering the finished file.
"""
from pathlib import Path
import numpy as np
import bpy

CAST = 'Spray • cast water from hands, kicks and slide lips'
SEA = 'Seawater • capillary ripples and gravity waves'
BASE = 'Sea spray • fine droplets'
CLOUD = 'Drops and bubbles • '
WET = 'Spindrift • wet highlights'
VELOCITY = 'Flow velocity'
AGE = 'Time in air'
PARCEL = 'Water parcel'
GLINT = 'Reflected light'
START_FADE = 563.
END_FADE = 576.
ROOT = Path(__file__).resolve().parent / 'geometry' / 'spray'


def _read(items, key='co', n=3):
    a = np.empty((len(items), n), dtype='f')
    items.foreach_get(key, a.ravel())
    return a


def _write(items, values, key='co', dtype='f'):
    items.foreach_set(key, np.ascontiguousarray(values, dtype=dtype).ravel())


def _attr(me, name, value, kind='FLOAT'):
    a = me.attributes.new(name, kind, 'POINT')
    assert a.name == name
    _write(a.data, value, 'vector' if kind == 'FLOAT_VECTOR' else 'value',
           'i' if kind == 'INT' else 'f')


def _fade(f):
    s = np.clip((END_FADE - f) / (END_FADE - START_FADE), 0., 1.)
    return s*s*(3.-2.*s)


def _smooth(x, a, b):
    s = np.clip((x-a)/(b-a), 0., 1.)
    return s*s*(3.-2.*s)


def _flight(sp, f):
    # Reproduce the drag solution used by the FLIP breakup cache. Keep the
    # row index as a stable particle ID even as surrounding drops die.
    age = (f - 1) / 24. - sp[:, 7]
    rows = np.flatnonzero((age >= -.004) & (age < 1.27))
    t = age[rows]
    d = sp[rows, 8]
    travel = (1. - np.exp(-d*t)) / d
    z = sp[rows, 2] + sp[rows, 5]*travel - (9.81/d)*(t-travel)
    live = (z > -.041) & (z < 2.691)
    return rows[live], np.maximum(t[live], 0.)


class Entrainment:
    """Carry small pockets of air with the measured underwater current.

    The fluid cache draws a fresh Monte Carlo sample below the surface at
    each frame. Reuse part of those samples for several exposures so a
    turbulent wake can be tracked as the camera crosses the waterline.
    """
    def __init__(self, rng):
        self.rng = rng
        self.live = []

    def advance(self, p, u, radii, f, tail, influence):
        n = len(p)
        if not n:
            self.live.clear()
            return
        # Untouched positions are a fine foam veil underneath the persisting
        # air. Give that short-lived fraction much less optical weight.
        base = radii.copy()
        radii *= 1. + influence*(.306 - 1.)
        cursor = 0
        keep = []
        for birth, life, x, v, r, drag, phase in self.live:
            old = f-birth
            if old >= life or cursor >= n:
                continue
            t = old / 24.
            decay = np.exp(-drag*t)
            dt = (1. - decay)/drag
            buoyancy = np.clip(.074 + 46.*r, .11, .273)
            q = x + v*dt[:, None]
            w = v*decay[:, None]
            q[:, 2] += buoyancy*(t-dt)
            w[:, 2] += buoyancy*(1.-decay)
            q[:, 0] += .0023*(np.sin(phase+22.*t)-np.sin(phase))
            w[:, 0] += .0506*np.cos(phase+22.*t)
            m = min(len(x), n-cursor)
            ix = slice(cursor, cursor+m)
            # Dissolve at the top of the water and during the last samples.
            end = min(1., (life-old)*.428)
            cover = np.clip((.004-q[:m, 2])/.042, 0., 1.)
            p[ix] = q[:m]
            u[ix] = w[:m]
            radii[ix] = r[:m]*tail*end*cover
            cursor += m
            if old+1 < life:
                keep.append((birth, life, x[:m], v[:m], r[:m], drag[:m], phase[:m]))
        # Start in the still unassigned part of the original fluid sample.
        # The last birth is early enough to clear before the handoff.
        if f < START_FADE-8 and tail > .98:
            for life in (5, 8):
                m = min(max(0, int(.88*n)-cursor), int(.064*n))
                if m:
                    sl = slice(cursor, cursor+m)
                    rng = self.rng
                    r = (.00156*(base[sl]/.0023)**.74*rng.uniform(.78, 1.24, m)).astype('f')
                    keep.append((f, life, p[sl].copy(), u[sl].copy(), r,
                                 rng.uniform(2.65, 5.4, m), rng.uniform(0., 6.283, m)))
                    radii[sl] = r*.68
                    cursor += m
        self.live = keep


class Landings:
    """Event times and anchors of the larger drops returning to the pool.

    The base mesh has fixed horizontal coordinates. Associate each hit with
    a point of its refined patch here. Sample the actual moving position and
    normal of just that point at render time. No extra sea surface or BVH.
    """
    def __init__(self, water, sp, origin):
        d = sp[:, 8]
        vz = sp[:, 5]
        # Begin at the apex to avoid the other root when launched below z=0.
        lo = np.log1p(np.maximum(vz, 0.)*d/9.81)/d
        hi = np.full(len(sp), 1.42, 'f')
        for _ in range(18):
            t = (lo+hi)*.5
            travel = -np.expm1(-d*t)/d
            h = sp[:, 2]+vz*travel-9.81/d*(t-travel)
            lo = np.where(h>0., t, lo)
            hi = np.where(h>0., hi, t)
        xy = sp[:, :2]+sp[:, 3:5]*travel[:, None]
        self.time = sp[:, 7]+t
        drift = np.linalg.norm(xy-sp[:, :2], axis=1)
        w = 9.81*travel-vz*np.exp(-d*t)
        rng = np.random.default_rng(10440)
        count = len(sp)
        self.duration = rng.uniform(.057, .126, count)
        self.rate = rng.uniform(.108, .236, count)
        self.start = rng.uniform(.0022, .0050, count)
        self.angle = np.arctan2(sp[:, 4], sp[:, 3])+rng.uniform(-2.4, 2.4, count)
        keep = (drift>.265) & (w>1.25) & (sp[:, 6]>.00132)
        keep &= rng.random(count)<(.182+.163*_smooth(drift, .28, .87))
        # The stroke patch uses a half-turn about the vertical axis.
        base = _read(water.data.vertices)
        mid = np.flatnonzero((abs(base[:, 0]-origin[0])<.025)&(abs(base[:, 1]-origin[1])<.025))[-1]
        step = float(base[mid+1, 0]-base[mid, 0])
        stride = 1+int(np.flatnonzero(abs(base[mid+1:mid+1500, 0]-base[mid, 0])<.00005)[0])
        assert .01 < step < .022 and 120 < stride < 1100
        # Long-baseline differences avoid accumulating the float mesh error.
        dx = (base[mid+60, 0]-base[mid, 0])/60.
        dy = (base[mid+60*stride, 1]-base[mid, 1])/60.
        assert abs(dx-dy)<.0002
        world = origin-xy
        grid = np.rint((world-base[mid, :2])/[dx,dy]).astype('i')
        indices = np.clip(mid+grid[:,0]+stride*grid[:,1], 0, len(base)-1)
        accurate = np.max(abs(base[indices, :2]-world), axis=1)<.0092
        self.keep = keep & accurate
        self.indices = indices
        self.xy = origin-base[indices, :2]

    def seed(self, frame, p, u, radius, air_count):
        if not 527 <= frame <= 573:
            return None
        age = (frame-1)/24.-self.time
        hit = np.flatnonzero(self.keep & (age>0.) & (age<self.duration))
        # Draw only on the reserve used for the thinnest sub-surface mist.
        # Coherently advected air pockets occupy the other end of the sample.
        n = min(len(hit), int((len(p)-air_count)*.101))
        if not n:
            return None
        hit = hit[:n]
        sl = slice(-n, None)
        t = age[hit]
        p[sl, :2] = self.xy[hit]
        p[sl, 2] = .00039
        u[sl] = 0.
        radius[sl] = self.start[hit]+self.rate[hit]*t
        fade = _smooth(frame, 526., 533.)*_smooth(frame, 574., 567.)
        return sl, hit, t, fade

    def encode(self, seed, u, times, ids):
        sl, hit, t, fade = seed
        u[sl, 0] = self.rate[hit]
        u[sl, 1] = self.angle[hit]
        # Only a fraction of the moving rim catches the skylight.
        clarity = .62+.38*np.sin(self.angle[hit]*3.17)**2
        u[sl, 2] = fade*clarity*_smooth(t/self.duration[hit], 1., .25)
        ids[sl] = self.indices[hit]
        times[sl] = -2.-t


def _prepare(events, modifier, key, seed, water, rims):
    folder = ('detail_' if key in ('stroke', 'dive') else 'wave_') + key
    sp = np.load(ROOT / folder / 'spray.npy')
    rng = np.random.default_rng(seed)
    bubbles = Entrainment(rng)
    # A broad, skewed drop distribution. Compress the large tail most where
    # the camera passes close enough for individual drops to resolve.
    close = key in ('stroke', 'dive')
    radius = (.00159 if close else .00177)*(sp[:, 6]/.00223)**.745
    radius *= rng.uniform(.741, 1.226, len(sp))
    style = np.random.default_rng(seed+141091)
    erosion = style.uniform(.263, .714, len(sp))
    if key == 'stroke':
        first = events[0][1]
        assert abs(first.rotation_euler.z - np.pi) < .0001
        shores = Landings(water, sp, np.array(first.location[:2], dtype='f'))
    if key == 'dive':
        # A fan of outward momentum where the shoulders and toes plunge
        # through the surface. Each launch keeps the same azimuth and drag.
        theta = np.arctan2(sp[:, 1], sp[:, 0]+.09)
        theta += .29*np.sin(7.*theta+3.4*sp[:, 2])+style.normal(0., .424, len(sp))
        impulse = np.c_[np.cos(theta), np.sin(theta)]
        push = _smooth(sp[:, 5], .38, 2.7)*_smooth(sp[:, 2], .635, .086)
        push *= style.uniform(.09, 1.38, len(sp))
        impulse *= push[:, None]
    # The original per-event fade is already present in the radius attribute.
    n_air = n_bubbles = 0
    for frame, ob in sorted(events):
        contact = None
        me = ob.data
        assert me.users == 1 and all(k in me.shape_keys.key_blocks for k in ('Surface', 'Flow'))
        p = _read(me.vertices)
        u = (_read(me.shape_keys.key_blocks['Flow'].data) - p)*24.
        r = _read(me.attributes['bead'].data, 'value', 1).ravel()
        rows, time = _flight(sp, frame)
        a = len(rows)
        strength = _fade(frame)
        n_air += a
        n_bubbles += len(p)-a
        tail = 1.
        if a:
            tail = min(1., float(r[0] / sp[rows[0], 6]))
            assert np.max(np.abs(sp[rows, 6]*tail-r[:a])) < 2.e-6, ob.name
            r[:a] += strength*(radius[rows]*tail - r[:a])
            if close:
                distance = np.linalg.norm(p[:a,:2]-sp[rows,:2], axis=1)
                fall = _smooth(-u[:a,2], .467, 1.956)*_smooth(time, .148, .351)
                worn = fall*(.21+.79*_smooth(distance, .178, .632))
                r[:a] *= 1.-strength*erosion[rows]*worn
                if key == 'dive':
                    d = sp[rows, 8]
                    decay = np.exp(-d*time)
                    p[:a,:2] += impulse[rows]*((1.-decay)/d)[:,None]
                    u[:a,:2] += impulse[rows]*decay[:,None]
        if close:
            bubbles.advance(p[a:], u[a:], r[a:], frame, tail, strength)
            if key == 'stroke':
                contact = shores.seed(frame, p, u, r, a)
            _write(me.vertices, p)
            _write(me.shape_keys.key_blocks['Surface'].data, p)
            _write(me.shape_keys.key_blocks['Flow'].data, p+u/24.)
        else:
            r[a:] *= .565
        # Collapse of the air pocket flattens larger bubbles across the
        # buoyant direction, while ejected water follows the velocity axis.
        u[a:] *= .174
        u[a:, 2] += 1.
        times = np.full(len(p), -1., dtype='f')
        times[:a] = time
        ids = np.ones(len(p), dtype='i')
        ids[:a] = rows + seed
        if contact:
            shores.encode(contact, u, times, ids)
        _write(me.attributes['bead'].data, r, 'value')
        _attr(me, VELOCITY, u, 'FLOAT_VECTOR')
        _attr(me, AGE, times)
        _attr(me, PARCEL, ids, 'INT')
        me.update()
        ob.modifiers[0].node_group = rims if contact else modifier
    return len(events), int(n_air), int(n_bubbles)


class Graph:
    def __init__(self, t):
        self.t = t

    def node(self, name, x, y, label='', **settings):
        n = self.t.nodes.new(name)
        n.location = (x, y)
        n.label = label
        for k, v in settings.items():
            setattr(n, k, v)
        return n

    def set(self, n, i, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.t.links.new(value, n.inputs[i])
        else:
            n.inputs[i].default_value = value

    def call(self, name, x, y, values, label='', out=0, **settings):
        n = self.node(name, x, y, label, **settings)
        for i, v in values.items():
            self.set(n, i, v)
        return n.outputs[out]

    def math(self, op, x, y, *values, label=''):
        return self.call('ShaderNodeMath', x, y, dict(enumerate(values)), label, operation=op)

    def vec(self, op, x, y, a, b=None):
        inputs = {0:a}
        if b is not None:
            inputs[3 if op=='SCALE' else 1] = b
        return self.call('ShaderNodeVectorMath', x, y, inputs,
                         out='Value' if op in ('LENGTH','DOT_PRODUCT') else 'Vector', operation=op)

    def field(self, name, x, y, dtype='FLOAT'):
        return self.call('GeometryNodeInputNamedAttribute', x, y, {'Name':name}, data_type=dtype)

    def store(self, geom, field, value, x, y, dtype='FLOAT'):
        return self.call('GeometryNodeStoreNamedAttribute', x, y,
                         {'Geometry':geom,'Name':field,'Value':value}, domain='POINT', data_type=dtype)

    def ease(self, v, x, y, a, b, label=''):
        return self.call('ShaderNodeMapRange', x, y, {0:v, 1:a, 2:b, 3:0., 4:1.}, label,
                         data_type='FLOAT', interpolation_type='SMOOTHSTEP', clamp=True)

    def random(self, v, i, x, y, vec=False):
        n = self.node('FunctionNodeRandomValue', x, y, 'Persistent scattering', data_type='FLOAT_VECTOR' if vec else 'FLOAT')
        for q in n.inputs:
            if not q.enabled:
                continue
            if q.name == 'Min':
                q.default_value = (-1.,)*3 if vec else 0.
            if q.name == 'Max':
                q.default_value = (1.,)*3 if vec else 1.
        self.set(n, 'ID', v)
        self.set(n, 'Seed', i)
        return next(q for q in n.outputs if q.enabled)


def _material():
    # Cross-fade back to the existing shader for the last few exposures.
    # Negative values designate entrained air, with the reciprocal IOR.
    mat = bpy.data.materials[BASE].copy()
    mat.name = WET
    g = Graph(mat.node_tree)
    out = next(n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL')
    original = out.inputs[0].links[0].from_socket
    out.location = (1710, 187)
    ref = g.node('ShaderNodeAttribute', -1590, -705, attribute_name=GLINT).outputs['Fac']
    factor = g.math('ABSOLUTE', -1340, -423, ref)
    bubble = g.math('LESS_THAN', -1340, -765, ref, -.00001, label='Air under the water')
    ior = g.math('MULTIPLY_ADD', -1105, -702, bubble, -.5819, 1.3333)
    tr = g.math('MULTIPLY_ADD', -1105, -953, bubble, .135, .52)
    face = g.call('ShaderNodeLayerWeight', -1590, -1254, {0:.477}, out='Facing')
    gloss = g.math('MULTIPLY_ADD', -1105, -1215, face, .317, .142, label='Bright grazing angles')
    density = g.math('MULTIPLY_ADD', -878, -1510, bubble, -.201, .589)
    edge = g.math('MULTIPLY_ADD', -575, -1474, face, .454, density)
    # Freshly torn ligaments are aerated. Farther along the arc the clear
    # falling drops pick up only the glancing highlights from the windows.
    lifetime = g.node('ShaderNodeAttribute', -1910, -1996, attribute_name=AGE).outputs['Fac']
    motion = g.node('ShaderNodeAttribute', -1910, -2315, attribute_name=VELOCITY).outputs['Vector']
    vz = g.call('ShaderNodeSeparateXYZ', -1660, -2321, {0:motion}, out='Z')
    elapsed = g.ease(lifetime, -1396, -1980, .122, .349, 'Loss of entrained air')
    falling = g.ease(vz, -1396, -2378, -.422, -1.837)
    old = g.math('MULTIPLY', -1127, -1979, elapsed, falling)
    clarity = g.math('MULTIPLY_ADD', -874, -1954, old, -.558, 1.)
    parcel = g.node('ShaderNodeAttribute', -1910, -2725, attribute_name=PARCEL).outputs['Fac']
    freq = g.math('MULTIPLY', -1667, -2724, parcel, .618034)
    phase = g.math('FRACT', -1398, -2724, freq)
    jitter = g.math('MULTIPLY_ADD', -1118, -2724, phase, .338, .829)
    shimmer = g.math('MULTIPLY', -595, -2044, jitter, clarity)
    contact = g.math('LESS_THAN', -1120, -2380, lifetime, -1.5)
    dissolve = g.math('MULTIPLY_ADD', -870, -2316, vz, .736, -.984)
    rim = g.math('MULTIPLY_ADD', -630, -2373, contact, dissolve, 1.)
    glossiness = g.math('MULTIPLY', -361, -2203, rim, shimmer)
    opacity = g.math('MULTIPLY', -93, -1897, edge, glossiness)
    wet = g.call('ShaderNodeBsdfPrincipled', -274, -539,
                 {'Base Color':(.687,.841,.913,1.), 'Roughness':.116, 'Coat Weight':.203,
                  'IOR':ior, 'Transmission Weight':tr, 'Emission Color':(.737,.883,1.,1.),
                  'Emission Strength':gloss}, 'Air–water interface')
    clear = g.call('ShaderNodeBsdfTransparent', 72, -310, {0:(.995,.999,1.,1.)})
    layer = g.call('ShaderNodeMixShader', 431, -515, {0:opacity,1:clear,2:wet})
    shadow = next(n for n in g.t.nodes if n.type=='LIGHT_PATH').outputs['Is Shadow Ray']
    light = g.call('ShaderNodeMixShader', 783, -439, {0:shadow,1:layer,2:clear})
    mix = g.call('ShaderNodeMixShader', 1325, 185, {0:factor,1:original,2:light}, 'Dissolve at the end of the pass')
    g.set(out, 0, mix)
    mat.cycles.emission_sampling = 'NONE'
    return mat


def _new(title):
    t = bpy.data.node_groups.new(title, 'GeometryNodeTree')
    t.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    t.is_modifier = True
    return Graph(t)


def _satellites(g, cloud, stage, lag):
    """Resolve the finer trailing fragments of each parcel.

    Spread is an integral of a relative velocity with linear drag. The
    breakup index and parcel ID are constant across the entire flight.
    """
    age = g.field(AGE, -1140, -940)
    speed = g.field(VELOCITY, -1140, -1450, 'FLOAT_VECTOR')
    ident = g.field(PARCEL, -1140, -1803, 'INT')
    r = g.node('GeometryNodeInputRadius', -1140, -609).outputs[0]
    airborne = g.math('GREATER_THAN', -907, -832, age, -.005)
    number = g.math('MULTIPLY_ADD', -890, -544, r, 858., 1.27, label='Breakup by parent size')
    dup = g.node('GeometryNodeDuplicateElements', -615, -543, 'Fine spindrift', domain='POINT')
    g.set(dup, 'Geometry', cloud)
    g.set(dup, 'Selection', airborne)
    g.set(dup, 'Amount', number)
    rng = g.random(ident, dup.outputs['Duplicate Index'], -313, -1727, True)
    size = g.random(ident, dup.outputs['Duplicate Index'], -311, -1035)
    t = g.math('ADD', -919, -1120, age, lag)
    rate = g.math('MULTIPLY', -691, -1183, t, -2.82)
    exp = g.math('EXPONENT', -429, -1331, rate)
    travel = g.math('MULTIPLY_ADD', -100, -1367, exp, -1./2.82, 1./2.82, label='Relative air drag')
    length = g.vec('LENGTH', -906, -1487, speed)
    width = g.math('MULTIPLY_ADD', -648, -1567, length, .081, .128)
    divergence = g.math('MULTIPLY_ADD', 163, -1515, travel, width, .0049)
    spread = g.vec('SCALE', 392, -1611, rng, divergence)
    slip = g.math('MULTIPLY', 173, -1275, travel, -.145)
    tow = g.vec('SCALE', 409, -1321, speed, slip)
    delta = g.vec('ADD', 633, -1430, spread, tow)
    drift = g.call('GeometryNodeSetPosition', 897, -510,
                   {'Geometry':dup.outputs['Geometry'], 'Offset':delta}, 'Shearing away from the crest')
    ratio = g.math('MULTIPLY_ADD', 185, -952, size, .376, .306)
    radius = g.math('MULTIPLY', 445, -949, ratio, r)
    radius = g.math('MULTIPLY', 686, -928, radius, stage)
    # Fade dispersed spray at re-entry. No topology changes inside a shutter.
    pos = g.node('GeometryNodeInputPosition', 879, -1261).outputs[0]
    z = g.call('ShaderNodeSeparateXYZ', 1100, -1212, {0:pos}, out='Z')
    surface = g.ease(z, 1330, -1154, -.057, .008)
    radius = g.math('MULTIPLY', 1555, -953, radius, surface)
    return g.call('GeometryNodeSetPointRadius', 1793, -562, {'Points':drift, 'Radius':radius})


def _shapes(g, particles, stage, mat, fine):
    """Wetted fragments stretch in the direction of the fluid impulse.
    The oblate air pockets and larger drops have proper moving 3D surfaces.
    """
    r = g.node('GeometryNodeInputRadius', -1082, 1653).outputs[0]
    big = g.math('GREATER_THAN', -837, 1582, r, .00172 if fine else .00245)
    sel = g.node('GeometryNodeSeparateGeometry', -543, 1665, 'Resolvable drops', domain='POINT')
    g.set(sel, 0, particles)
    g.set(sel, 'Selection', big)
    age = g.field(AGE, -1094, 991)
    axis = g.field(VELOCITY, -1094, 681, 'FLOAT_VECTOR')
    speed = g.vec('LENGTH', -836, 698, axis)
    fresh = g.ease(age, -864, 1063, .238, .013, 'Surface tension')
    rate = g.math('MULTIPLY_ADD', -621, 916, fresh, .757, .243)
    dv = g.math('MULTIPLY', -626, 651, speed, .415)
    capped = g.math('MINIMUM', -399, 639, dv, 1.69)
    strain = g.math('MULTIPLY', -152, 828, capped, rate)
    air = g.math('LESS_THAN', -363, 1075, age, -.005)
    sign = g.call('GeometryNodeSwitch', 98, 870,
                  {'Switch':air,'False':strain,'True':-.213}, 'Buoyant flattening', input_type='FLOAT')
    stretch = g.math('MULTIPLY_ADD', 329, 882, stage, sign, 1.)
    width = g.math('POWER', 560, 893, stretch, -.333333)
    cross = g.math('MULTIPLY', 818, 940, r, width)
    length = g.math('MULTIPLY', 1033, 872, cross, stretch)
    dims = g.call('ShaderNodeCombineXYZ', 1244, 1068, {0:cross,1:cross,2:length})
    rot = g.call('FunctionNodeAlignRotationToVector', 1272, 693, {'Vector':axis}, 'Local velocity', axis='Z')
    sphere = g.call('GeometryNodeMeshIcoSphere', -398, 2278, {'Radius':1.,'Subdivisions':2 if fine else 1})
    normal = g.node('GeometryNodeInputPosition', -663, 2017).outputs[0]
    z = g.call('ShaderNodeSeparateXYZ', -402, 1978, {0:normal}, out='Z')
    taper = g.math('MULTIPLY_ADD', -188, 1985, z, .141, 1.)
    profile = g.call('ShaderNodeCombineXYZ', 18, 2058, {0:taper,1:taper,2:1.})
    coords = g.vec('MULTIPLY', 258, 2115, normal, profile)
    shape = g.call('GeometryNodeSetPosition', 490, 2272,
                   {'Geometry':sphere,'Position':coords}, 'Taper towards the tail')
    smooth = g.call('GeometryNodeSetShadeSmooth', 757, 2269, {'Geometry':shape, 'Shade Smooth':True}, domain='FACE')
    inst = g.call('GeometryNodeInstanceOnPoints', 1534, 1646,
                  {'Points':sel.outputs['Selection'], 'Instance':smooth,'Rotation':rot,'Scale':dims})
    mesh = g.call('GeometryNodeRealizeInstances', 1778, 1605, {'Geometry':inst}, 'Deforming motion blur')
    lit = g.call('GeometryNodeSetMaterial', 2018, 1581, {'Geometry':mesh, 'Material':mat})
    return sel.outputs['Inverted'], lit


def _join(g, parts, x, y, label):
    join = g.node('GeometryNodeJoinGeometry', x, y, label)
    for p in parts:
        g.set(join, 'Geometry', p)
    return join.outputs[0]


def _ripples(g, cloud, water, mat, lag):
    """Broken arcs in the tangent plane of the actual moving surface."""
    age = g.field(AGE, -1684, 3418)
    idx = g.field(PARCEL, -1693, 4272, 'INT')
    motion = g.field(VELOCITY, -1676, 2861, 'FLOAT_VECTOR')
    hit = g.math('LESS_THAN', -1434, 3422, age, -1.5)
    select = g.node('GeometryNodeSeparateGeometry', -1171, 3413, 'Drops returning to the pool', domain='POINT')
    g.set(select, 'Geometry', cloud)
    g.set(select, 'Selection', hit)
    seeds = g.store(select.outputs['Selection'], GLINT, 1., -937, 3470)
    sea = g.call('GeometryNodeObjectInfo', -1699, 4732,
                 {'Object':water, 'As Instance':False}, 'Moving surface', out='Geometry', transform_space='ORIGINAL')
    pos = g.node('GeometryNodeInputPosition', -1457, 4490).outputs['Position']
    normal = g.node('GeometryNodeInputNormal', -1434, 3934).outputs['Normal']
    anchor = g.call('GeometryNodeSampleIndex', -1206, 4696,
                    {'Geometry':sea, 'Value':pos,'Index':idx}, 'Contact elevation', domain='POINT', data_type='FLOAT_VECTOR')
    n = g.call('GeometryNodeSampleIndex', -1207, 4189,
               {'Geometry':sea, 'Value':normal,'Index':idx}, 'Surface normal', domain='POINT', data_type='FLOAT_VECTOR')
    height = g.vec('MULTIPLY', -925, 4709, anchor, (0., 0., 1.))
    # World to the local coordinates of the stroke patch.
    axis = g.vec('MULTIPLY', -941, 4112, n, (-1., -1., 1.))
    raised = g.call('GeometryNodeSetPosition', -652, 3465, {'Geometry':seeds,'Offset':height})
    tilt = g.call('FunctionNodeAlignRotationToVector', -667, 4215, {'Vector':axis}, axis='Z')
    parts = g.node('ShaderNodeSeparateXYZ', -1422, 2869)
    g.set(parts, 0, motion)
    angle = g.call('FunctionNodeAxisAngleToRotation', -618, 3894,
                   {'Axis':(0.,0.,1.), 'Angle':parts.outputs['Y']})
    turn = g.call('FunctionNodeRotateRotation', -389, 4177, {'Rotation':tilt, 'Rotate By':angle}, rotation_space='LOCAL')
    size = g.node('GeometryNodeInputRadius', -954, 3030).outputs[0]
    grow = g.math('MULTIPLY_ADD', -630, 3009, parts.outputs['X'], lag, size, label='Radial propagation')
    spread = g.math('MULTIPLY_ADD', -920, 2717, parts.outputs['Z'], .334, .644)
    cross = g.math('MULTIPLY', -383, 3003, grow, spread)
    fall = g.math('MULTIPLY', -393, 2749, parts.outputs['Z'], grow)
    lift = g.math('MULTIPLY', -169, 2780, fall, .514)
    scale = g.call('ShaderNodeCombineXYZ', 93, 2991, {0:grow, 1:cross, 2:lift})
    arc = g.call('GeometryNodeCurveArc', -453, 4657,
                 {'Resolution':17,'Radius':1.,'Start Angle':-.643,'Sweep Angle':3.614}, 'Capillary arc', mode='RADIUS')
    profile = g.call('GeometryNodeCurvePrimitiveCircle', -184, 4334,
                     {'Resolution':5,'Radius':.085}, mode='RADIUS')
    rim = g.call('GeometryNodeCurveToMesh', 49, 4618, {'Curve':arc, 'Profile Curve':profile})
    smooth = g.call('GeometryNodeSetShadeSmooth', 284, 4510,
                    {'Geometry':rim, 'Shade Smooth':True}, domain='FACE')
    inst = g.call('GeometryNodeInstanceOnPoints', 556, 4163,
                  {'Points':raised,'Instance':smooth,'Rotation':turn,'Scale':scale})
    mesh = g.call('GeometryNodeRealizeInstances', 799, 4067, {'Geometry':inst})
    lit = g.call('GeometryNodeSetMaterial', 1076, 4102, {'Geometry':mesh,'Material':mat})
    # The first few hundredths of a second can throw a couple of much
    # smaller droplets back up. Use their ballistic age within the shutter.
    start = g.math('SUBTRACT', -115, 3555, -2., age)
    fresh = g.math('LESS_THAN', 155, 3693, start, .073)
    dup = g.node('GeometryNodeDuplicateElements', 379, 3588, 'Secondary jets', domain='POINT')
    g.set(dup, 'Geometry', raised)
    g.set(dup, 'Selection', fresh)
    g.set(dup, 'Amount', 2)
    dt = g.math('ADD', 146, 3298, start, lag)
    direction = g.random(idx, dup.outputs['Duplicate Index'], 678, 3043, True)
    lateral = g.vec('MULTIPLY', 956, 2974, direction, (.287, .287, 0.))
    away = g.vec('SCALE', 1204, 2994, lateral, dt)
    ballistic = g.math('MULTIPLY_ADD', 721, 3326, dt, -4.905, .361)
    z = g.math('MULTIPLY', 958, 3297, dt, ballistic)
    up = g.vec('SCALE', 1212, 3325, (0.,0.,1.), z)
    offset = g.vec('ADD', 1468, 3353, up, away)
    jet = g.call('GeometryNodeSetPosition', 1748, 3598, {'Geometry':dup.outputs['Geometry'],'Offset':offset})
    s = g.math('MULTIPLY_ADD', 1477, 2975, parts.outputs['Z'], .00103, .00028)
    dots = g.call('GeometryNodeSetPointRadius', 2041, 3470, {'Points':jet,'Radius':s})
    return select.outputs['Inverted'], lit, dots


def _group(mat, hand=False, fine=True, water=None):
    title = ('Swimmers • thrown water' if hand else
             'Spindrift • entry and recovery' if fine else 'Spindrift • distant entries')
    g = _new('Spindrift • capillary arcs' if water else title)
    source = g.node('NodeGroupInput', -3720, 295).outputs[0]
    tm = g.node('GeometryNodeInputSceneTime', -3718, -1480).outputs['Frame']
    frame = g.math('ROUND', -3486, -1455, tm, label='Exposure')
    stage = g.ease(frame, -3246, -1510, END_FADE, START_FADE, 'Return to the original spray')
    sub = g.math('SUBTRACT', -3476, -1717, tm, frame)
    lag = g.math('MULTIPLY', -3213, -1798, sub, 1./24.)
    if hand:
        # This modifier runs after the existing cast-water rig. The cyclic
        # slide points and the original source geometry pass through intact.
        cycle = g.field('Cycle', -3729, -95)
        arc = g.field('Air time', -3722, -416)
        exists = g.math('GREATER_THAN', -3500, -367, arc, .001)
        once = g.math('LESS_THAN', -3479, -98, cycle, .0001)
        keep = g.math('MULTIPLY', -3263, -162, exists, once)
        split = g.node('GeometryNodeSeparateGeometry', -3049, 300, 'Hand and foot spray', domain='POINT')
        g.set(split, 0, source)
        g.set(split, 'Selection', keep)
        other = split.outputs['Inverted']
        launch = g.field('Launch', -3271, -931)
        sec = g.math('MULTIPLY_ADD', -3285, -639, frame, 1./24., -1./24.)
        age = g.math('SUBTRACT', -3035, -690, sec, launch)
        age = g.math('MAXIMUM', -2838, -746, age, 0.)
        jet = g.field('Jet', -2819, -1230, 'FLOAT_VECTOR')
        fall = g.vec('SCALE', -2571, -1090, (0., 0., -9.81), age)
        v = g.vec('ADD', -2328, -1027, jet, fall)
        ids = g.math('MULTIPLY', -2574, -1549, launch, 183724.)
        r0 = g.field('Radius at lip', -2800, 874)
        factor = g.math('MULTIPLY_ADD', -2553, 749, stage, -.353, 1.)
        radius = g.math('MULTIPLY', -2300, 818, r0, factor)
        cloud = g.call('GeometryNodeSetPointRadius', -2777, 265, {'Points':split.outputs['Selection'],'Radius':radius})
        cloud = g.store(cloud, AGE, age, -2508, 264)
        cloud = g.store(cloud, VELOCITY, v, -2251, 264, 'FLOAT_VECTOR')
        cloud = g.store(cloud, PARCEL, ids, -2044, 264, 'INT')
        glint = stage
    else:
        radii = g.field('bead', -3173, -181)
        cloud = g.call('GeometryNodeMeshToPoints', -2642, 283, {'Mesh':source,'Radius':radii})
        age = g.field(AGE, -2827, -619)
        gas = g.math('LESS_THAN', -2568, -549, age, -.005)
        sign = g.math('MULTIPLY_ADD', -2325, -461, gas, -2., 1.)
        glint = g.math('MULTIPLY', -2075, -415, sign, stage)
    cloud = g.store(cloud, GLINT, glint, -1725, 292)
    if water:
        cloud, arcs, dots = _ripples(g, cloud, water, mat, lag)
    micro = _satellites(g, cloud, stage, lag)
    small, bodies = _shapes(g, cloud, stage, mat, fine)
    mist = _join(g, (small, micro, dots) if water else (small,micro), 2130, 221, 'Suspended fines')
    # Point clouds share a single material. When the chutes are in this
    # component, retain their existing shader for the unresolved fines.
    mist = g.call('GeometryNodeSetMaterial', 2360, 244,
                  {'Geometry':mist, 'Material':bpy.data.materials[BASE] if hand else mat})
    parts = (other, mist, bodies) if hand else (mist, bodies)
    if water:
        parts += (arcs,)
    output = _join(g, parts, 2630, 680, 'Glints in the water')
    if hand:
        gate = g.math('LESS_THAN', 2501, 1130, frame, END_FADE)
        output = g.call('GeometryNodeSwitch', 2881, 779,
                        {'Switch':gate,'True':output,'False':source}, 'Untouched from frame 576', input_type='GEOMETRY')
    g.set(g.node('NodeGroupOutput', 3157, 728), 0, output)
    return g.t


def apply(sc):
    """Fit early spray without changing the sea, the slide rig, or the camera."""
    if bpy.data.materials.get(WET):
        raise RuntimeError('Spindrift has already been fitted to this scene')
    events = {}
    for ob in sc.objects:
        if ob.name.startswith(CLOUD):
            key, num = ob.name.split()[-2:]
            f = int(num)
            if f < END_FADE:
                events.setdefault(key, []).append((f, ob))
    mat = _material()
    near, far = _group(mat), _group(mat, fine=False)
    hand = _group(mat, hand=True)
    water = sc.objects[SEA]
    rims = _group(mat, water=water)
    tally = {}
    for i, (key, obs) in enumerate(sorted(events.items())):
        tally[key] = _prepare(obs, near if key in ('stroke','dive') else far,
                              key, 130062+787*i, water, rims)
    cast = sc.objects[CAST]
    cast.modifiers.new(hand.name, 'NODES').node_group = hand
    return tally
