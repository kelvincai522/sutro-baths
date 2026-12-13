"""Follow the shoulder blades, collarbones and chest of the two men on the last walk."""
import bpy,numpy as np
from perch import (_geo,_ramp,_coords,_pulse,_xyz,_dot,_attr,_finish_geo,_node,
    _named,_wire,_track,_vec,_math)
from pummel import light,weave

IDS={626:'Planks • hip  ·  626',627:'Life saver  ·  627',628:'Planks • rail  ·  628'}
GLOW='White of the water • the last walk'
MARKS=[(1,0.),(948.375,0.),(961,.14),(993,.947),(1044,.98),(1139,1.),(1441,1.)]
TWIST=[(1,17.4),(948.375,17.4),(986,2.368),(1032,2.2),(1112,2.38),(1441,2.38)]
YOKE = 'Clock gallery • the shoulder seams'
WARP = ('Shoulder anchors','Shoulder interpolation','Contact at shoulder')


def _strap_mask(pts):
    x,y,z = pts.T
    side = _ramp(abs(x),.135,.158)
    chest = .68*_ramp(z,.297,.365)+.26*_ramp(z,.345,.410)
    return np.maximum(chest,.94*side*_ramp(z,.264,.319))


def _strap_height(pts):
    x,y,z = pts.T
    under = _ramp(abs(x),.134,.175)*_ramp(z,.417,.363)
    # The wool bridges the ridge of the clavicle. Give it a longer curve
    # than the mesh of the skin directly underneath.
    hollow = _pulse(abs(x),.085,.038)*_pulse(z,.451,.040)*_ramp(y,-.068,-.106)
    return .00264+.00140*_ramp(z,.53,.398)-.00171*under+.0098*hollow


def _yoke_fields(actor,k):
    # Locate each attachment once on the undeformed skin. Use the same
    # triangle as the shoulder rotates so the suit can't jump to the arm.
    from mathutils.bvhtree import BVHTree
    v = _coords(actor)
    polys = actor.data.polygons
    mat = np.empty(len(polys),'i')
    tris = np.empty((len(polys),3),'i')
    polys.foreach_get('material_index',mat)
    polys.foreach_get('vertices',tris.ravel())
    ind = np.unique(tris[mat>=6])
    weight = _strap_mask(v)
    ind = ind[weight[ind]>.0001]
    skin = tris[mat==0]
    skin = skin[(v[skin,2]>.145).any(1)&(v[skin,2]<.664).any(1)]
    mesh = BVHTree.FromPolygons(v,skin,all_triangles=True)
    closest = [mesh.find_nearest(point) for point in v[ind]]
    tri = skin[[r[2] for r in closest]]
    nearest = np.array([r[0][:] for r in closest])
    a,b,c = v[tri].transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    coeff = _xyz(*[_dot(normal,np.cross(s-nearest,u-nearest))
                   for s,u in ((b,c),(c,a),(a,b))])/_dot(normal,normal)[:,None]
    coeff = np.clip(coeff,0.,1.)
    coeff /= coeff.sum(axis=1,keepdims=True)
    assert np.isfinite(coeff).all()
    thick = _strap_height(v)
    rim = np.intersect1d(ind,tris[mat==7]) if k==626 else []
    if len(rim):
        edge = BVHTree.FromPolygons(v,tris[mat==6],all_triangles=True)
        # Keep the turned piping proud of the wet jersey.
        distance = np.array([edge.find_nearest(pt)[-1] for pt in v[rim]])
        fold=.00062+.00151*(1.-np.exp(-distance/.00276))
        thick[rim] += fold
    side=_ramp(abs(v[:,0]),.132,.165)*_ramp(v[:,2],.412,.366)*_ramp(v[:,2],.236,.328)
    thick=thick*(1.-side)+side*(.00082 if k==626 else .00064)
    weight=np.maximum(weight,.991*side)
    for label,items in zip(WARP,(tri,coeff,_xyz(weight[ind],thick[ind],0.))):
        field = np.zeros_like(v)
        field[ind] = items
        _attr(actor,label,field)
    actor.data.update()


def _yoke_tree():
    t = _geo(YOKE)
    feed = _node(t,'NodeGroupInput',(-2230,1370)).outputs[0]
    pos = _node(t,'GeometryNodeInputPosition',(-2240,1125)).outputs[0]
    normal = _node(t,'GeometryNodeInputNormal',(-2240,930)).outputs[0]
    def channels(label,y):
        field = _named(t,(-2240,y),label)
        node = _node(t,'ShaderNodeSeparateXYZ',(-2032,y))
        _wire(t,node,0,field)
        return node.outputs
    anchor = channels(WARP[0],590)
    bary = channels(WARP[1],179)
    mask,height,_ = channels(WARP[2],-527)
    def sample(point,index,x,y):
        read = _node(t,'GeometryNodeSampleIndex',(x,y))
        read.domain = 'POINT'
        read.data_type='FLOAT_VECTOR'
        _wire(t,read,'Geometry',feed)
        _wire(t,read,'Value',point)
        _wire(t,read,'Index',index)
        return read.outputs['Value']
    def interpolate(point,y):
        pieces = []
        for i in range(3):
            source = sample(point,anchor[i],-1705,y-i*367)
            pieces.append(_vec(t,(-1480,y-60-i*367),'SCALE',source,bary[i]))
        pair = _vec(t,(-1222,y-161),'ADD',pieces[0],pieces[1])
        return _vec(t,(-960,y-440),'ADD',pair,pieces[2])
    a = interpolate(pos,1780)
    b = interpolate(normal,527)
    n = _node(t,'ShaderNodeVectorMath',(-712,143))
    n.operation='NORMALIZE'
    _wire(t,n,0,b)
    surface = _vec(t,(-464,184),'SCALE',n.outputs[0],height)
    target = _vec(t,(-209,751),'ADD',a,surface)
    delta = _vec(t,(44,731),'SUBTRACT',target,pos)
    touch = _track(t,'Water in the wool',(-482,-314),[
        (1.,0.),(948.5,0.),(986.,1.),(1441.,1.)])
    strength = _math(t,(-196,-156),'MULTIPLY',touch,mask)
    offset = _vec(t,(285,377),'SCALE',delta,strength)
    return _finish_geo(t,offset,542)



def fit(sc):
    yoke=_yoke_tree()
    for k in [626,627]:
        o=sc.objects[IDS[k]]
        if o.data.users>1:o.data=o.data.copy()
        _yoke_fields(o,k)
        o.modifiers.new(YOKE,'NODES').node_group=yoke
        o.update_tag()
    return yoke
def shade(sc):
    people=list(IDS)
    names={i:{'name':n} for i,n in IDS.items()}
    tones={626:(.916,.879,.855),627:(1.008,.977,.953),628:(.969,.915,.899)}
    tally=light.palette(sc,names,people,MARKS,GLOW,tones)
    for k,name in IDS.items():
        o=sc.objects[name]
        for sl in o.material_slots:
            if sl.material and "jersey" in sl.material.name:
                ad=sl.material.node_tree.animation_data
                if ad and ad.action and ad.action.users>1:
                    ad.action=ad.action.copy()
        count=weave.sew(o,TWIST)
        print('Wool',k,count,tally[k],flush=True)
        tally[k].append(count)
    return tally
def apply(sc):
    fit(sc)
    return shade(sc)
def verify(sc):
    for k in (626,627):
        actor=sc.objects[IDS[k]]
        assert actor.modifiers[YOKE].node_group==bpy.data.node_groups[YOKE]
        assert all(name in actor.data.attributes for name in WARP)
    for name in IDS.values():
        assert any(m.type=='NODES' and m.node_group.name==light.dye.SUPPORT for m in sc.objects[name].modifiers)
    assert GLOW+' • flesh' in bpy.data.node_groups and GLOW+' • wool' in bpy.data.node_groups
    return len(IDS)
