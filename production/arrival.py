"""A conversation on the steps and a spectator at the warm plunge.

Installation uses the two existing rig actions. The close of the fingers,
the roll of the forearm skin and the follow-through of the skirt are fitted
in bind space, in front of each armature. Both sets of controls become
ordinary linear keys in the scene. Playback needs no Python, drivers or files.
"""
from pathlib import Path
import numpy as np
from perch import (BONES, _attr, _before_rig, _geo, _keys, _math,
                   _named, _node, _vec, _wire)

TABLE = Path(__file__).resolve().parent / 'arrival' / 'poses.npz'
PASS = 'Arrival at the warm plunge'
TRIM = 'Sea bathing • 485'
BEADS = 'On the steps • beads of salt water'
FIRST = 145.
LAST = {485:194., 601:214.}
PEOPLE = {485:'On the steps  ·  485', 601:'Planks • at_rest  ·  601'}
MODIFIER = {485:'On the steps • counting off a point',
            601:'At the rail • turn toward the spillway'}
VERTICES = {485:19431, 601:27125}
RIG_CHANNELS = {485:40, 601:95}
FIELDS = {
    485:(('fingers','Speaking hand',17), ('rest','Relaxed wrist',9),
         ('elbow','Inside of the elbow',7)),
    601:(('fingers','Painted handrail',17), ('rest','Free hand',10),
         ('elbow','Turning the forearm',7), ('hem','Weight of the wool',5),
         ('belt','Easing the waistband',1))}


def _linear():
    import bpy
    return bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value


def _put(curve,rows):
    rows = np.ascontiguousarray(rows,'f')
    assert np.all(np.diff(rows[:,0])>.011) and np.isfinite(rows).all()
    points = curve.keyframe_points
    points.clear()
    points.add(len(rows))
    points.foreach_set('co',rows.ravel())
    points.foreach_set('interpolation',np.full(len(rows),_linear(),'i'))
    curve.update()
    assert np.array_equal(_keys(curve),rows)


def _edit(curve,frames,change,source):
    """Keep each source key, including the off-frame stride controls."""
    assert len(curve.modifiers)==0 and curve.extrapolation=='CONSTANT'
    old = _keys(curve)
    t,x = old.T
    modes = np.empty(len(t),'i')
    curve.keyframe_points.foreach_get('interpolation',modes)
    assert np.all(modes==_linear())
    assert change[0]==change[-1]==0.
    assert np.allclose(np.interp(frames,t,x),source,atol=2.e-6,rtol=0.)
    # A nonconstant segment cannot be split outside the edit and still
    # promise exact float values at shutter times. Use its existing keys.
    for edge in (frames[0],frames[-1]):
        i = np.searchsorted(t,edge)
        assert (i<len(t) and t[i]==edge) or i==0 or i==len(t) or x[i]==x[i-1]
    union = np.union1d(frames,t)
    delta = np.interp(union,frames,change,left=0.,right=0.)
    rows = np.column_stack((union,np.interp(union,t,x)+delta)).astype('f')
    existing = np.searchsorted(union,t)
    keep = delta[existing]==0.
    assert np.array_equal(rows[existing[keep]],old[keep])
    return rows


def _plan(actor,k,table):
    rig = actor.parent
    action = rig.animation_data.action
    assert action.users==1 and len(actor.data.vertices)==VERTICES[k]
    assert MODIFIER[k] not in actor.modifiers
    assert [g.name for g in actor.vertex_groups]==list(BONES)
    channels = {(c.data_path,c.array_index):c for c in action.fcurves}
    tag = str(k)
    f = table[tag+'Frame']
    assert f[0]==FIRST and f[-1]==LAST[k]
    jobs = []
    def prepare(path,d,src):
        for axis in range(d.shape[1]):
            if np.max(np.abs(d[:,axis]))<=1.e-8:
                continue
            c = channels[path,axis]
            jobs.append((c,_edit(c,f,d[:,axis],src[:,axis])))
    # The spectator pivots over fixed feet and draws back as the splash
    # reaches her. The speaker's pelvis and his two collarbones stay on
    # the source tracks while the forearm traces the two speech beats.
    prepare('location',table[tag+'Pelvis'],table[tag+'Origin'])
    delta = table[tag+'Rig']
    source = table[tag+'Source']
    for j,name in enumerate(BONES):
        pb = rig.pose.bones[name]
        assert pb.rotation_mode=='QUATERNION'
        prepare(pb.path_from_id('rotation_quaternion'),delta[:,j],source[:,j])
    assert len(jobs)==RIG_CHANNELS[k]
    return jobs


def _fields(actor,k,table):
    s = str(k)
    f = table[s+'Shape']
    assert f[0]==FIRST and f[-1]==LAST[k]
    for key,label,rank in FIELDS[k]:
        ids = table[s+key+'Vertices']
        data = table[s+key+'Mode']
        weights = table[s+key+'Motion']
        assert data.shape==(rank,len(ids),3) and weights.shape==(len(f),rank)
        assert np.all(np.diff(ids)>0) and 0<=ids[0]<ids[-1]<len(actor.data.vertices)
        assert np.all(weights[[0,-1]]==0.)
        for i,d in enumerate(data):
            v = np.zeros((len(actor.data.vertices),3),'f')
            v[ids] = d
            yield f'{label} {k} · {i+1:02d}',v,f,weights[:,i]


def _weight(tree,name,where,frames,values):
    node = _node(tree,'ShaderNodeValue',where,name)
    socket = node.outputs[0]
    socket.default_value = 0.
    socket.keyframe_insert(data_path='default_value',frame=FIRST,group=name)
    path = socket.path_from_id('default_value')
    curve = tree.animation_data.action.fcurves.find(path)
    curve.extrapolation = 'CONSTANT'
    _put(curve,np.column_stack((frames,values)))
    return socket


def _modifier(actor,k,table):
    tree = _geo(MODIFIER[k])
    terms = []
    for i,(name,v,f,gain) in enumerate(_fields(actor,k,table)):
        assert np.isfinite(v).all() and np.max(abs(v))>0.
        _attr(actor,name,v)
        y = 615-i*337
        field = _named(tree,(-2190,y),name)
        control = _weight(tree,name,(-2190,y-178),f,gain)
        terms.append((_vec(tree,(-1940,y-28),'SCALE',field,control),y))
    x = -1680
    while len(terms)>1:
        level = []
        for i in range(0,len(terms),2):
            field,y = terms[i]
            if i+1<len(terms):
                other,z = terms[i+1]
                y = .5*(y+z)
                field = _vec(tree,(x,y),'ADD',field,other)
            level.append((field,y))
        terms = level
        x += 223
    d,y = terms[0]
    # The false branch passes through every vertex and attribute untouched
    # outside the shot, including fractional shutter samples at the cuts.
    feed = _node(tree,'NodeGroupInput',(x-270,y+503)).outputs[0]
    place = _node(tree,'GeometryNodeSetPosition',(x,y+305))
    _wire(tree,place,'Geometry',feed)
    _wire(tree,place,'Offset',d)
    time = _node(tree,'GeometryNodeInputSceneTime',(x-270,y-117)).outputs['Frame']
    after = _math(tree,(x-54,y-117),'GREATER_THAN',time,FIRST)
    before = _math(tree,(x-54,y-373),'LESS_THAN',time,LAST[k])
    test = _node(tree,'FunctionNodeBooleanMath',(x+176,y-153))
    test.operation = 'AND'
    _wire(tree,test,0,after)
    _wire(tree,test,1,before)
    switch = _node(tree,'GeometryNodeSwitch',(x+421,y+458))
    switch.input_type = 'GEOMETRY'
    _wire(tree,switch,'Switch',test.outputs[0])
    _wire(tree,switch,'False',feed)
    _wire(tree,switch,'True',place.outputs[0])
    _wire(tree,_node(tree,'NodeGroupOutput',(x+694,y+502)),0,switch.outputs[0])
    assert all(link.is_valid for link in tree.links)
    tree.animation_data.action.name = tree.name
    actor.data.update()
    _before_rig(actor,tree)


def _follow(trim,body,table):
    """Bind each complete bead to one triangle without stretching the bead."""
    assert trim.parent==body.parent and len(trim.data.vertices)==62984
    ids = table['DropIds']
    assert len(ids)==2944 and np.all(np.diff(ids)>0)
    if trim.data.users>1:
        trim.data = trim.data.copy()
    t = _geo(BEADS)
    feed = _node(t,'NodeGroupInput',(-1910,1070)).outputs[0]
    pos = _node(t,'GeometryNodeInputPosition',(-1920,733)).outputs[0]
    src = _node(t,'GeometryNodeObjectInfo',(-1920,507),'Moving skin')
    src.transform_space = 'RELATIVE'
    _wire(t,src,'Object',body)
    _wire(t,src,'As Instance',False)
    def split(key,label,y):
        data = np.zeros((len(trim.data.vertices),3),'f')
        data[ids] = table[key]
        _attr(trim,label,data)
        separate = _node(t,'ShaderNodeSeparateXYZ',(-1610,y))
        _wire(t,separate,'Vector',_named(t,(-1900,y),label))
        return separate.outputs
    tri = split('DropTriangle','Wet skin · triangle',-70)
    bary = split('DropWeight','Wet skin · barycentric',-485)
    rel = split('DropLocal','Wet skin · bead position',-885)
    points = []
    sites = []
    for i in range(3):
        y = 735-363*i
        sample = _node(t,'GeometryNodeSampleIndex',(-1280,y))
        sample.data_type = 'FLOAT_VECTOR'
        sample.domain = 'POINT'
        _wire(t,sample,'Geometry',src.outputs['Geometry'])
        _wire(t,sample,'Value',pos)
        _wire(t,sample,'Index',tri[i])
        u = sample.outputs['Value']
        points.append(u)
        sites.append(_vec(t,(-996,y),'SCALE',u,bary[i]))
    base = _vec(t,(-504,606),'ADD',_vec(t,(-761,663),'ADD',*sites[:2]),sites[2])
    def normalized(x,y,value):
        n = _node(t,'ShaderNodeVectorMath',(x,y))
        n.operation = 'NORMALIZE'
        _wire(t,n,0,value)
        return n.outputs[0]
    a,b,c = points
    x = normalized(-752,-302,_vec(t,(-1002,-302),'SUBTRACT',b,a))
    y = _vec(t,(-1002,-590),'SUBTRACT',c,a)
    z = normalized(-237,-432,_vec(t,(-501,-481),'CROSS_PRODUCT',x,y))
    y = _vec(t,(12,-354),'CROSS_PRODUCT',z,x)
    goal = base
    for i,v in enumerate((x,y,z)):
        r = _vec(t,(283,196-233*i),'SCALE',v,rel[i])
        goal = _vec(t,(574+225*i,456),'ADD',goal,r)
    # Only the moving drops are selected. All hair, eyelashes and other
    # surface details in the same trim are passed through unchanged.
    select = _math(t,(599,865),'GREATER_THAN',tri[0],.5)
    time = _node(t,'GeometryNodeInputSceneTime',(281,-786)).outputs['Frame']
    begin = _math(t,(563,-593),'SUBTRACT',time,FIRST)
    end = _math(t,(563,-841),'SUBTRACT',LAST[485],time)
    duration = _math(t,(789,-636),'MINIMUM',begin,end)
    gain = _math(t,(1019,-562),'MULTIPLY',duration,4.)
    fade = _math(t,(1260,-468),'MINIMUM',gain,1.)
    enabled = _math(t,(1526,-489),'GREATER_THAN',duration,0.)
    offset = _vec(t,(1261,310),'SUBTRACT',goal,pos)
    d = _vec(t,(1522,149),'SCALE',offset,fade)
    apply = _node(t,'GeometryNodeSetPosition',(1780,809))
    _wire(t,apply,'Geometry',feed)
    _wire(t,apply,'Selection',select)
    _wire(t,apply,'Offset',d)
    switch = _node(t,'GeometryNodeSwitch',(2046,1028))
    switch.input_type = 'GEOMETRY'
    _wire(t,switch,'Switch',enabled)
    _wire(t,switch,'False',feed)
    _wire(t,switch,'True',apply.outputs[0])
    _wire(t,_node(t,'NodeGroupOutput',(2304,1094)),0,switch.outputs[0])
    assert all(link.is_valid for link in t.links)
    trim.data.update()
    trim.modifiers.new(BEADS,'NODES').node_group = t
    trim.update_tag()


def apply(sc):
    people = {k:sc.objects[name] for k,name in PEOPLE.items()}
    if any(PASS in o.parent.animation_data.action for o in people.values()):
        return verify(sc)
    trim = sc.objects[TRIM]
    assert trim.parent==people[485].parent and BEADS not in trim.modifiers
    with np.load(TABLE,allow_pickle=False) as table:
        jobs = {k:_plan(o,k,table) for k,o in people.items()}
        for k,o in people.items():
            if o.data.users>1:
                o.data = o.data.copy()
            for curve,rows in jobs[k]:
                _put(curve,rows)
            _modifier(o,k,table)
            action = o.parent.animation_data.action
            action[PASS] = len(jobs[k])
            action.update_tag()
            o.parent.update_tag()
        _follow(trim,people[485],table)
    return verify(sc)


def verify(sc):
    """Inspect the embedded controls without evaluating or changing the scene."""
    result = {}
    for k,name in PEOPLE.items():
        o = sc.objects[name]
        action = o.parent.animation_data.action
        assert action.users==1 and action[PASS]==RIG_CHANNELS[k]
        assert len(o.data.vertices)==VERTICES[k]
        mods = list(o.modifiers)
        m = o.modifiers[MODIFIER[k]]
        assert mods.index(m)<next(i for i,u in enumerate(mods) if u.type=='ARMATURE')
        tree = m.node_group
        assert all(wire.is_valid for wire in tree.links)
        attrs = [n.inputs['Name'].default_value for n in tree.nodes
                 if n.bl_idname=='GeometryNodeInputNamedAttribute']
        assert all(o.data.attributes[s].domain=='POINT' and
                   o.data.attributes[s].data_type=='FLOAT_VECTOR' for s in attrs)
        curves = tree.animation_data.action.fcurves
        assert len(set(attrs))==len(curves)==sum(x[2] for x in FIELDS[k])
        for c in curves:
            assert c.extrapolation=='CONSTANT'
            assert c.keyframe_points[0].co.x==FIRST and c.keyframe_points[-1].co.x==LAST[k]
            assert all(c.evaluate(f)==0. for f in (1.,144.99,FIRST,LAST[k],214.,214.01,1440.))
        result[k] = (int(action[PASS]),len(curves))
    trim = sc.objects[TRIM]
    mods = list(trim.modifiers)
    m = trim.modifiers[BEADS]
    assert mods.index(m)>next(i for i,u in enumerate(mods) if u.type=='ARMATURE')
    t = m.node_group
    assert all(wire.is_valid for wire in t.links)
    assert all(trim.data.attributes[n.inputs['Name'].default_value].domain=='POINT'
               for n in t.nodes if n.bl_idname=='GeometryNodeInputNamedAttribute')
    refs = [n.inputs['Object'].default_value for n in t.nodes
            if n.bl_idname=='GeometryNodeObjectInfo']
    assert refs==[sc.objects[PEOPLE[485]]]
    return result
