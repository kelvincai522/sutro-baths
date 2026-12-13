"""Smooth the left shoulder of the springboard diver during his entry.

Use apply(sc) once after catchturn.apply(sc). At full reach the upper
arm passes through a half-turn relative to the chest. Signed quaternion
averages can then choose opposite arcs at neighboring skin points. This
animated local correction uses the same arc along the bone chain and
returns each point to the incoming performance before water contact.
The board, skeleton, hands, feet and all mesh indices stay unchanged.
"""
import numpy as np
from catchturn import BODY, DETAIL, bake
from slowpull import matrix, move, quaternion
from swanfall import (
    deltoid, jersey, nearby, node, pose, shoulder_mask, skin_transforms, vectors,
)
from toboggan import _BONES, _ease, _rot, _rows


KNOTS = np.array([407., 411.5, 415., 418.5])
GROUP = 'Spring dive • shoulder seam'
FIELDS = ('First', 'Second', 'Third', 'Fourth', 'Return', 'Fold', 'Timing')


def rig_samples(rig):
    # Evaluate only the existing linear channels. Avoid advancing any
    # other object or simulation in the scene.
    action = rig.animation_data.action
    ts = np.r_[KNOTS, 418.]

    def read(path, count):
        curves = [action.fcurves.find(path, index=i) for i in range(count)]
        return np.stack([np.interp(ts, *_rows(c).T) for c in curves], axis=1)

    names = [rig.pose.bones[n] for n in _BONES]
    sk = np.array([[tuple(b.bone.head_local), tuple(b.bone.tail_local)] for b in names])
    rest = np.array([np.asarray(b.bone.matrix_local.to_3x3()) for b in names])
    q = np.stack([read(b.path_from_id('rotation_quaternion'), 4) for b in names], axis=1)
    q[..., 1:] = np.einsum('fji,jki->fjk', q[..., 1:], rest)
    points, frames = pose(sk, q)
    root = matrix(read('rotation_quaternion', 4)[-1])
    height = read('location', 3)[-1, 2]
    return sk, points, frames, root[2], height


def original_surface(sk, joints, rotation, weights, rest):
    # Match the original armature's running dual-quaternion average in
    # vertex-group order at the end of the reach.
    q = quaternion(rotation)
    t = joints-move(rotation, sk[:, 0])
    twin = _rot(np.column_stack([np.zeros(len(q)), t]), q)
    a = np.zeros((len(rest), 4))
    b = np.zeros_like(a)
    for k in range(len(q)):
        selected = weights[:, k] > 0.
        if not selected.any():
            continue
        sign = np.where(a[selected] @ q[k] < 0., -1., 1.)
        value = (weights[selected, k]*sign)[:, None]
        a[selected] += value*q[k]
        b[selected] += value*twin[k]
    offset = _rot(b, a*[1., -1., -1., -1.])[..., 1:]/np.sum(a*a, axis=1, keepdims=True)
    return move(matrix(a), rest)+offset


def armhole(rest, A, R, t, sk, faces, materials):
    # The swimmer's suit and the binding along the shoulder are separate
    # surfaces. Fit both over the relaxed deltoid in the posed frame.
    v = move(R, rest)+t
    skin = faces[materials == 0]
    cloth = np.unique(faces[np.isin(materials, [6, 7, 8])])
    mask = shoulder_mask(rest)
    cloth = cloth[mask[cloth] > .0001]
    ids = np.unique(skin)
    ids = ids[mask[ids] > .0001]
    ix, w = nearby(rest[ids], rest[cloth])
    k = ids[ix]
    correction = deltoid(sk, v, rest, skin, mask)
    field = (correction[k]*w[..., None]).sum(1)
    follow = move(R[k], rest[cloth, None])+t[k]+correction[k]
    fit = ((follow-v[cloth, None])*w[..., None]).sum(1)
    correction[cloth] = (.70*field+.18*fit)*mask[cloth, None]
    correction += jersey(rest, cloth, skin, v+correction, A[3])
    rib = rest[cloth]
    radius = np.sum(rib*rib, axis=1)
    smooth = np.exp(-(radius[:, None]+radius[None, :]-2.*(rib @ rib.T))/(.017**2))
    smooth /= smooth.sum(1, keepdims=True)
    c = correction[cloth]
    correction[cloth] = .42*c+.58*smooth @ c
    x, y, z = rib.T
    pit = np.exp(-((z-.348)/.064)**2-((x-.166)/.062)**2-(y/.118)**2)
    correction[cloth] += (.0065*pit)[:, None]*A[3, :, 0]
    return .42*correction


def focus(rest):
    x, y, z = rest.T
    return (_ease(x, .025, .104)*_ease(x, .327, .217)
            *_ease(z, .257, .321)*_ease(z, .607, .584))


def weights(obj, ids):
    assert tuple(g.name for g in obj.vertex_groups) == tuple(_BONES)
    w = np.zeros((len(ids), len(_BONES)))
    vertices = obj.data.vertices
    for k, i in enumerate(ids):
        for g in vertices[int(i)].groups:
            w[k, g.group] = g.weight
    assert w.sum(1).min() > .9
    return w


def coefficients(samples, rest, w, poses, skin):
    sk, pts, frames, up, height = samples
    # Solve a local cubic through the four shoulder poses. The armature
    # handles the much larger ballistic rotation and displacement.
    u = (KNOTS-413.)/6.
    basis = np.vander(u, 4, increasing=True)
    size = np.shape(poses)
    coeff = np.linalg.solve(basis, np.asarray(poses).reshape(4, -1)).reshape(size)
    final = original_surface(sk, pts[-1], frames[-1], w, rest)
    delta = final-np.einsum('i,ijk->jk', (5./6.)**np.arange(4), coeff)
    distance = np.linalg.norm(delta, axis=1)
    # Estimate the descent past the top of the contact band at 27.4 cm
    # per frame. Inside the armhole the skin folds under the red binding.
    # The fabric follows a slightly shorter arc and settles last.
    altitude = final @ up+height
    end = np.clip(418.+(altitude-.219)/.274, 416., 419.35)
    x, y, z = rest.T
    opening = (_ease(x, .120, .154)*_ease(z, .415, .383)*_ease(z, .299, .334)
               *_ease(y, -.109, -.044)*_ease(y, .110, .065)*_ease(end, 418.23, 418.55))
    pad = np.clip((.22-.02*opening)*(distance-.021), 0., .050)*skin
    lift = np.clip((.32+.12*opening)*(distance-.010), 0., .030)*(1.-skin)
    fold = (4.*(lift-pad))[:, None]*frames[-1, 3, :, 0]
    width = (.36+4.14*distance)*(1.-.12*opening)*(1.-.18*opening*(1.-skin))
    width += .08*_ease(distance, .14, .18)*(1.-opening)
    timing = np.column_stack([focus(rest), (end-413.)/6., 6./width])
    return [*coeff, delta, fold, timing]


def install(obj, ids, fields):
    mesh = obj.data
    assert mesh.users == 1
    for label, values in zip(FIELDS, fields):
        key = 'Seam • '+label
        assert key not in mesh.attributes and np.isfinite(values).all()
        data = np.zeros((len(mesh.vertices), 3), dtype='f')
        data[ids] = values
        attr = mesh.attributes.new(name=key, domain='POINT', type='FLOAT_VECTOR')
        attr.data.foreach_set('vector', data.ravel())
    mesh.update()


def model(body, beads, samples):
    sk, points, frames, _, _ = samples
    mesh = body.data
    rest = vectors(mesh)+vectors(mesh, 'Tension 54')+vectors(mesh, 'Person 54')
    assert len(rest) == 19455
    faces = np.empty((len(mesh.polygons), 3), dtype=np.int32)
    materials = np.empty(len(faces), dtype=np.int32)
    mesh.polygons.foreach_get('vertices', faces.ravel())
    mesh.polygons.foreach_get('material_index', materials)
    skin = np.zeros(len(rest), dtype=float)
    skin[faces[materials == 0]] = 1.
    w = weights(body, np.arange(len(rest)))
    shaped, fields = [], []
    for p, A in zip(points[:-1], frames[:-1]):
        R, t = skin_transforms(sk, p, A, w)
        field = armhole(rest, A, R, t, sk, faces, materials)
        fields.append(field)
        shaped.append(move(R, rest)+t+field)
    ids = np.flatnonzero(focus(rest) > 0.)
    attrs = coefficients(samples, rest[ids], w[ids], np.asarray(shaped)[:, ids], skin[ids])
    install(body, ids, attrs)
    if beads is None:
        return len(ids), 0

    # Use the same fold on the details, keeping each bead's own binding
    # to the bones and its small offset from the fabric or skin.
    detail = vectors(beads.data)+vectors(beads.data, 'Person 54')
    patch = np.flatnonzero(focus(detail) > 0.)
    v = detail[patch]
    ww = weights(beads, patch)
    near, mix = nearby(rest[ids], v, count=5)
    anchors = ids[near]
    bound = (skin[anchors]*mix).sum(1)
    posed = []
    for p, A, field in zip(points[:-1], frames[:-1], fields):
        R, t = skin_transforms(sk, p, A, ww)
        offset = (field[anchors]*mix[..., None]).sum(1)
        posed.append(move(R, v)+t+offset)
    attrs = coefficients(samples, v, ww, posed, bound)
    install(beads, patch, attrs)
    return len(ids), len(patch)


def deformation():
    import bpy

    group = bpy.data.node_groups.new(GROUP, 'GeometryNodeTree')
    group.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    group.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    wire = group.links.new
    source = node(group, 'NodeGroupInput', 310, 1180, 'Posed surface')
    output = node(group, 'NodeGroupOutput', 1670, 1110, 'Shoulder and trim')

    def control(label, x, y, f, amount):
        socket = node(group, 'ShaderNodeValue', x, y, label).outputs[0]
        socket.default_value = 0.
        socket.keyframe_insert(data_path='default_value', frame=float(f[0]), group='Water entry')
        curve = group.animation_data.action.fcurves.find(socket.path_from_id('default_value'))
        bake(curve, f, amount)
        return socket

    def field(index, x, y):
        label = FIELDS[index]
        n = node(group, 'GeometryNodeInputNamedAttribute', x, y, label)
        n.data_type = 'FLOAT_VECTOR'
        n.inputs['Name'].default_value = 'Seam • '+label
        return n.outputs[0]

    def scalar(operation, label, x, y, a, b):
        n = node(group, 'ShaderNodeMath', x, y, label)
        n.operation = operation
        wire(a, n.inputs[0])
        wire(b, n.inputs[1])
        return n.outputs[0]

    def step(label, x, y, phase, start, end, u=0., v=1.):
        n = node(group, 'ShaderNodeMapRange', x, y, label)
        n.data_type = 'FLOAT'
        n.interpolation_type = 'SMOOTHSTEP'
        wire(phase, n.inputs['Value'])
        n.inputs['From Min'].default_value = start
        n.inputs['From Max'].default_value = end
        n.inputs['To Min'].default_value = u
        n.inputs['To Max'].default_value = v
        return n.outputs[0]

    def vector(operation, label, x, y, a, b):
        n = node(group, 'ShaderNodeVectorMath', x, y, label)
        n.operation = operation
        wire(a, n.inputs[0])
        wire(b, n.inputs['Scale'] if operation == 'SCALE' else n.inputs[1])
        return n.outputs[0]

    f = np.arange(407., 419.51, .125)
    live = control('During descent', -2450, -560, f, _ease(f, 407., 412.25)*_ease(f, 419.50, 419.36))
    clock = control('Time relative to 413', -2450, 136, f, (f-413.)/6.)
    current = field(3, -2450, 840)
    for i, k in enumerate((2, 1, 0)):
        x = -2150+465*i
        term = vector('SCALE', 'Time', x, 837, current, clock)
        base = field(k, x, 558)
        current = vector('ADD', 'Reach', x+232, 805, term, base)

    timing = field(6, -2450, -112)
    split = node(group, 'ShaderNodeSeparateXYZ', -2150, -115, 'Patch, end and rate')
    wire(timing, split.inputs[0])
    mask, end, rate = split.outputs
    t = scalar('SUBTRACT', 'Until immersion', -1900, -36, clock, end)
    phase = scalar('MULTIPLY', 'Phase', -1660, -66, t, rate)
    u = step('Return to the stroke', -1420, -26, phase, -1., -.09)
    off = step('Release', -1420, -415, phase, -.09, 0., 1., 0.)
    travel = vector('SCALE', 'Settle', -706, 320, field(4, -941, 280), u)
    term = scalar('MULTIPLY', 'Square', -1178, -190, u, u)
    arc = scalar('SUBTRACT', 'Fold', -941, -106, u, term)
    fold = vector('SCALE', 'Flex the binding', -470, -107, field(5, -708, -158), arc)
    target = vector('ADD', 'Return', -456, 738, current, travel)
    target = vector('ADD', 'Shape', -194, 685, target, fold)
    position = node(group, 'GeometryNodeInputPosition', -187, 297, 'Armature position')
    shift = vector('SUBTRACT', 'Adjustment', 54, 620, target, position.outputs[0])
    active = scalar('MULTIPLY', 'Near shoulder', -714, -520, mask, live)
    strength = scalar('MULTIPLY', 'Influence', -191, -332, active, off)
    offset = vector('SCALE', 'Skin and sleeve', 363, 540, shift, strength)
    edit = node(group, 'GeometryNodeSetPosition', 840, 860, 'Shoulder')
    wire(source.outputs[0], edit.inputs['Geometry'])
    wire(offset, edit.inputs['Offset'])
    bypass = node(group, 'GeometryNodeSwitch', 1330, 1105, 'During reach')
    bypass.input_type = 'GEOMETRY'
    active = node(group, 'ShaderNodeMath', 841, 316, 'Active')
    active.operation = 'GREATER_THAN'
    active.inputs[1].default_value = 0.
    wire(live, active.inputs[0])
    wire(active.outputs[0], bypass.inputs['Switch'])
    wire(source.outputs[0], bypass.inputs['False'])
    wire(edit.outputs[0], bypass.inputs['True'])
    wire(bypass.outputs[0], output.inputs[0])
    assert all(link.is_valid for link in group.links)
    group.animation_data.action.update_tag()
    group.update_tag()
    return group


def apply(sc):
    body = sc.objects[BODY]
    beads = sc.objects.get(DETAIL)
    rig = body.parent
    assert beads is None or beads.parent == rig
    assert 'Catch • Glide' in body.data.attributes
    samples = rig_samples(rig)
    sizes = model(body, beads, samples)
    group = deformation()
    for obj in (body, beads):
        if obj is None:
            continue
        assert obj.modifiers[-1].type == 'ARMATURE'
        modifier = obj.modifiers.new(GROUP, 'NODES')
        modifier.node_group = group
        obj.update_tag()
    return dict(frames=(407., 419.5), points=sizes)
