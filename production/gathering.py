"""The two women walking across the deck. Installation only.

The six numerical tables in gathering/ are needed once, at installation.
Pose keys, cloth offsets and strand guides are then native Blender data.
"""

import hashlib
from pathlib import Path
import numpy as np

_ROOT=Path(__file__).resolve().with_name('gathering')
_CAST=(496,497)
_FIRST,_LAST=145.,214.
_F=np.arange(_FIRST,_LAST+.01,.25)
_BONES=tuple(joint+'.'+side for side in 'LR'
             for joint in ('Upper arm','Forearm','Hand','Thigh','Shin','Foot'))
_ACTION='On the deck • supporting foot'
_ROW='Running stitch • panel'
_PAGE='Running stitch • sample '


def _keys(curve):
    values=np.empty((len(curve.keyframe_points),2),'f')
    curve.keyframe_points.foreach_get('co',values.ravel())
    return values


def _geo(label):
    import bpy
    tree=bpy.data.node_groups.new(label,'GeometryNodeTree')
    for side in ('INPUT','OUTPUT'):
        tree.interface.new_socket(name='Geometry',in_out=side,socket_type='NodeSocketGeometry')
    return tree


def _node(tree,kind,position,caption=None):
    node=tree.nodes.new(kind)
    node.location=position
    if caption:
        node.label=caption
    return node


def _wire(tree,node,key,src):
    if hasattr(src,'is_output'):
        tree.links.new(src,node.inputs[key])
    else:
        node.inputs[key].default_value=src


def _math(tree,position,op,*args):
    node=_node(tree,'ShaderNodeMath',position)
    node.operation=op
    for i,arg in enumerate(args):
        _wire(tree,node,i,arg)
    return node.outputs[0]


def _vec(tree,position,op,a,b):
    node=_node(tree,'ShaderNodeVectorMath',position)
    node.operation=op
    _wire(tree,node,0,a)
    _wire(tree,node,3 if op=='SCALE' else 1,b)
    return node.outputs[0]


def _named(tree,position,name,vector=True):
    node=_node(tree,'GeometryNodeInputNamedAttribute',position)
    node.data_type='FLOAT_VECTOR' if vector else 'FLOAT'
    node.inputs['Name'].default_value=name
    return node.outputs['Attribute']


def _body(sc,k):
    return sc.objects['Walking to the tanks  ·  '+str(k)]


def _paths(rig):
    yield 'location',rig.location
    for name in _BONES:
        bone=rig.pose.bones[name]
        yield bone.path_from_id('rotation_quaternion'),bone.rotation_quaternion


def _curves(rig):
    action=rig.animation_data.action
    assert action.users==1
    for path,base in _paths(rig):
        for i in range(len(base)):
            curve=action.fcurves.find(path,index=i)
            assert curve is not None and not curve.modifiers
            yield curve


def _poses(obj,k):
    """Keep all source controls beyond both cuts, including shutter handles."""
    rig=obj.parent
    action=rig.animation_data.action
    with np.load(_ROOT/('pose%d.npz'%k)) as data:
        source,pose=data['source'],data['target']
    assert np.isfinite(pose).all() and np.array_equal(pose[[0,-1]],source[[0,-1]])
    curves=list(_curves(rig))
    assert pose.shape==source.shape==(len(_F),len(curves))
    extra=0
    digest=hashlib.blake2b(digest_size=16)
    for curve,old,new in zip(curves,source.T,pose.T):
        keys=curve.keyframe_points
        before=_keys(curve)
        assert np.array_equal(old,np.interp(_F,*before.T).astype('f'))
        if 'Hand.' in curve.data_path:
            # The palm is held constant across the shot. Bound both ends
            # of that hold before adding the changes in wrist orientation.
            assert np.all(old==old[0])
        else:
            assert _FIRST in before[:,0] and _LAST in before[:,0]
        inner=(before[:,0]>_FIRST)&(before[:,0]<_LAST)
        update=before.copy()
        update[inner,1]=np.interp(before[inner,0],_F,new)
        keys.foreach_set('co',update.ravel())
        for t in np.setdiff1d(_F,before[:,0]):
            key=keys.insert(float(t),float(new[round((t-_FIRST)*4)]),options={'FAST'})
            key.interpolation='LINEAR'
        curve.update()
        after=_keys(curve)
        outside=(after[:,0]<_FIRST)|(after[:,0]>_LAST)
        keep=(before[:,0]<_FIRST)|(before[:,0]>_LAST)
        assert np.array_equal(after[outside],before[keep])
        assert np.array_equal(after[~outside,0],_F)
        assert np.array_equal(after[~outside,1],new)
        digest.update(after[~outside])
        extra+=len(keys)-len(before)
    action[_ACTION]=extra
    action['Walking controls']=digest.hexdigest()
    action.update_tag()
    rig.update_tag()


def _objects(sc,k):
    return _body(sc,k),sc.objects['Sea bathing • '+str(k)]


def _tree_name(k,index):
    return ('Damp wool • ' if index==0 else 'Water on the fingers • ')+str(k)


def _tree(name,domain,width,stride,pages):
    # Per-sample displacement is measured in the posed object's coordinates.
    # The final sample in a field also starts the following field so that
    # the interpolation crosses each boundary without a discontinuity.
    t=_geo(name)
    node=lambda kind,x,y,caption=None:_node(t,kind,(x,y),caption)
    wire=lambda n,key,value:_wire(t,n,key,value)
    math=lambda x,y,op,*args:_math(t,(x,y),op,*args)
    feed=node('NodeGroupInput',-1280,910).outputs[0]
    frame=node('GeometryNodeInputSceneTime',-2230,165).outputs['Frame']
    inside=math(-1720,630,'MULTIPLY',
                math(-1980,648,'GREATER_THAN',frame,_FIRST),
                math(-1980,429,'LESS_THAN',frame,_LAST))
    ticks=math(-1733,100,'MULTIPLY',math(-1980,100,'SUBTRACT',frame,_FIRST),4.)
    if pages>1:
        section=math(-1230,-200,'FLOOR',math(-1500,-196,'DIVIDE',ticks,float(stride)))
        base=math(-968,-140,'MULTIPLY',section,float(stride))
        ticks=math(-714,111,'SUBTRACT',ticks,base)
        table=node('GeometryNodeIndexSwitch',-599,-553,'Samples in this section')
        table.data_type='VECTOR'
        while len(table.index_switch_items)<pages:
            table.index_switch_items.new()
        wire(table,'Index',section)
        for page in range(pages):
            wire(table,1+page,_named(t,(-949,-456-page*177),_PAGE+str(page)))
        field=table.outputs[0]
    else:
        field=_named(t,(-766,-510),_PAGE+'0')
    index=node('GeometryNodeInputNamedAttribute',-425,577)
    index.data_type='INT'
    index.inputs['Name'].default_value=_ROW
    row=index.outputs['Attribute']
    enabled=math(-161,587,'GREATER_THAN',row,-.5)
    phase=math(-416,-217,'FRACT',ticks)
    left=math(-168,80,'MULTIPLY_ADD',math(-418,114,'FLOOR',ticks),float(width),row)
    right=math(32,-253,'ADD',left,float(width))
    def lookup(y,address,caption):
        n=node('GeometryNodeSampleIndex',259,y,caption)
        n.data_type='FLOAT_VECTOR'
        n.domain=domain
        wire(n,'Geometry',feed)
        wire(n,'Value',field)
        wire(n,'Index',address)
        return n.outputs['Value']
    mix=node('ShaderNodeMix',529,233,'Between quarter frames')
    mix.data_type='VECTOR'
    wire(mix,0,phase)
    wire(mix,4,lookup(251,left,'Previous sample'))
    wire(mix,5,lookup(-98,right,'Next sample'))
    place=node('GeometryNodeSetPosition',811,508)
    wire(place,'Geometry',feed)
    wire(place,'Selection',enabled)
    wire(place,'Offset',mix.outputs[1])
    gate=node('GeometryNodeSwitch',1070,810,'Only during the walk')
    gate.input_type='GEOMETRY'
    wire(gate,'Switch',inside)
    wire(gate,'False',feed)
    wire(gate,'True',place.outputs[0])
    out=node('NodeGroupOutput',1321,801)
    wire(out,0,gate.outputs[0])
    assert t.name==name and all(link.is_valid for link in t.links)
    return t


def _storage(mesh,width):
    domains=[('POINT',mesh.vertices),('FACE',mesh.polygons),('CORNER',mesh.loops)]
    candidates=[]
    for domain,items in domains:
        size=len(items)
        stride=size//width-1
        if stride<1:
            continue
        pages=(len(_F)-2)//stride+1
        # Prefer fewer input fields when two domains use similar space.
        candidates.append((pages*(size+14000),domain,size,stride,pages))
    return min(candidates)[1:]


def _bind(obj,name,ids,deltas):
    me=obj.data
    assert me.users==1 and _ROW not in me.attributes
    width=len(ids)
    assert len(np.unique(ids))==width and ids.min()>=0 and ids.max()<len(me.vertices)
    assert deltas.shape==(len(_F),width,3) and np.isfinite(deltas).all()
    assert not np.any(deltas[[0,-1]])
    row=np.full(len(me.vertices),-1,'i')
    row[ids]=np.arange(width)
    attr=me.attributes.new(_ROW,'INT','POINT')
    attr.data.foreach_set('value',row)
    digest=hashlib.blake2b(row.tobytes(),digest_size=16)
    domain,size,stride,pages=_storage(me,width)
    for page in range(pages):
        start=page*stride
        data=deltas[start:start+stride+1].reshape(-1,3)
        field=np.zeros((size,3),'f')
        field[:len(data)]=data
        digest.update(field)
        attr=me.attributes.new(_PAGE+str(page),'FLOAT_VECTOR',domain)
        attr.data.foreach_set('vector',field.ravel())
    me.update()
    t=_tree(name,domain,width,stride,pages)
    t['Sample digest']=digest.hexdigest()
    # Keep the garment downstream of skinning and ahead of the shader's
    # measurement of the changing area of each patch.
    arm=next(i for i,m in enumerate(obj.modifiers) if m.type=='ARMATURE')
    modifier=obj.modifiers.new(name,'NODES')
    modifier.node_group=t
    obj.modifiers.move(len(obj.modifiers)-1,arm+1)
    obj.update_tag()


def _inspect(obj,name):
    arm=next(i for i,m in enumerate(obj.modifiers) if m.type=='ARMATURE')
    assert obj.modifiers.find(name)==arm+1
    modifier=obj.modifiers[name]
    tree=modifier.node_group
    assert modifier.show_render and modifier.show_viewport
    assert tree.name==name and tree.users==1 and not tree.animation_data
    assert all(link.is_valid for link in tree.links)
    me=obj.data
    row=np.empty(len(me.vertices),'i')
    mask=me.attributes[_ROW]
    assert mask.data_type=='INT' and mask.domain=='POINT'
    mask.data.foreach_get('value',row)
    digest=hashlib.blake2b(row.tobytes(),digest_size=16)
    width=int(row.max())+1
    assert width>0 and np.array_equal(np.sort(row[row>=0]),np.arange(width))
    domain,size,stride,pages=_storage(me,width)
    assert sum(a.name.startswith(_PAGE) for a in me.attributes)==pages
    previous=None
    for page in range(pages):
        attr=me.attributes[_PAGE+str(page)]
        assert attr.domain==domain and attr.data_type=='FLOAT_VECTOR'
        values=np.empty((size,3),'f')
        attr.data.foreach_get('vector',values.ravel())
        digest.update(values)
        count=min(stride+1,len(_F)-page*stride)
        assert np.isfinite(values).all() and not np.any(values[width*count:])
        table=values[:width*count].reshape(count,width,3)
        if previous is None:
            assert not np.any(table[0])
        else:
            assert np.array_equal(previous,table[0])
        previous=table[-1].copy()
    assert not np.any(previous) and digest.hexdigest()==tree['Sample digest']
    return {'vertices':width,'fields':pages,'domain':domain}


_CORE='Chignon • winding'
_GUIDE='Chignon • lengths'
_FLEX='Chignon • tips'
_COLOR='Chignon • tones'
_PIGMENT='Windblown • tint'
_FIBER='Windblown • chestnut and umber'


def _style(k,trim):
    return ('Held by pins • ' if trim else 'Gathered at the nape • ')+str(k)


def _thread_material():
    import bpy
    assert _FIBER not in bpy.data.materials
    mat=bpy.data.materials.new(_FIBER)
    mat.use_nodes=True
    mat.diffuse_color=(.064,.029,.018,1.)
    tree=mat.node_tree
    bsdf=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    attr=_node(tree,'ShaderNodeAttribute',(-586,314),'Natural variation')
    attr.attribute_name=_PIGMENT
    _wire(tree,bsdf,'Base Color',attr.outputs['Color'])
    for key,value in [('Roughness',.437),('Specular IOR Level',.248),('Sheen Weight',.061),
                      ('Sheen Roughness',.553),('Coat Weight',.038),('Coat Roughness',.323)]:
        bsdf.inputs[key].default_value=value
    return mat


def _envelope(t,x,y,lo,hi):
    frame=_node(t,'GeometryNodeInputSceneTime',(x,y)).outputs['Frame']
    def smooth(a,b,z):
        n=_node(t,'ShaderNodeMapRange',(x+273,z))
        n.interpolation_type='SMOOTHSTEP'
        n.clamp=True
        _wire(t,n,0,frame)
        _wire(t,n,1,a)
        _wire(t,n,2,b)
        return n.outputs[0]
    grow=smooth(lo,149.75,y+211)
    return frame,_math(t,(x+543,y+120),'MULTIPLY',grow,smooth(hi,208.25,y-124))


def _blend_geometry(t,x,y,gain,feed,shaped):
    gate=_node(t,'GeometryNodeSwitch',(x,y),'This crossing only')
    gate.input_type='GEOMETRY'
    _wire(t,gate,'Switch',_math(t,(x-248,y+121),'GREATER_THAN',gain,0.))
    _wire(t,gate,'False',feed)
    _wire(t,gate,'True',shaped)
    _wire(t,_node(t,'NodeGroupOutput',(x+291,y)),0,gate.outputs[0])
    assert all(link.is_valid for link in t.links)


def _knot(name):
    t=_geo(name)
    _,gain=_envelope(t,-1300,15,_FIRST,_LAST)
    feed=_node(t,'NodeGroupInput',(-669,475)).outputs[0]
    delta=_named(t,(-705,-201),_CORE)
    displace=_vec(t,(-422,19),'SCALE',delta,gain)
    place=_node(t,'GeometryNodeSetPosition',(-135,91))
    _wire(t,place,'Geometry',feed)
    _wire(t,place,'Offset',displace)
    _blend_geometry(t,344,474,gain,feed,place.outputs[0])
    return t


def _strands(name,material,count,steps,anchor,wound):
    """Rebuild the wound locks relative to four points already bound to the head.

    These reference points pass through the original portrait and rig modifiers.
    The first part of the table holds rest coordinates. Two short time series
    at its end give the response of the free tufts above and behind the ear.
    """
    t=_geo(name)
    node=lambda kind,x,y,caption=None:_node(t,kind,(x,y),caption)
    wire=lambda n,key,value:_wire(t,n,key,value)
    m=lambda x,y,op,*args:_math(t,(x,y),op,*args)
    vec=lambda x,y,op,a,b:_vec(t,(x,y),op,a,b)
    feed=node('NodeGroupInput',-2887,1312).outputs[0]
    frame,gain=_envelope(t,-3113,-875,_FIRST+.4,_LAST-.4)
    ticks=m(-2560,-1225,'MULTIPLY',m(-2840,-1288,'SUBTRACT',frame,_FIRST),4.)
    first=m(-2293,-1181,'FLOOR',ticks)
    part=m(-1901,-1014,'FRACT',ticks)
    vertex=node('GeometryNodeInputIndex',-2593,117).outputs[0]
    table=_named(t,(-2670,-441),_GUIDE)
    def read(x,y,attribute,address,label):
        n=node('GeometryNodeSampleIndex',x,y,label)
        n.data_type='FLOAT_VECTOR'
        n.domain='POINT'
        wire(n,'Geometry',feed)
        wire(n,'Value',attribute)
        wire(n,'Index',address)
        return n.outputs['Value']
    coord=read(-1846,-310,table,vertex,'Head coordinates')
    flex=read(-2225,103,_named(t,(-2610,327),_FLEX),vertex,'Radius and spring')
    split=node('ShaderNodeSeparateXYZ',-1912,83,'Girth, temple, nape')
    wire(split,0,flex)
    for j in (0,1):
        start=count+j*len(_F)
        y=-1167-706*j
        lerp=node('ShaderNodeMix',-1321,y+149,'Loose temples' if not j else 'Beneath the knot')
        lerp.data_type='VECTOR'
        wire(lerp,0,part)
        for i in (0,1):
            index=m(-2047,y-i*317,'ADD',first,float(start+i))
            wire(lerp,4+i,read(-1682,y-i*314,table,index,'Damped motion'))
        wind=vec(-1058,y+244,'SCALE',lerp.outputs[1],split.outputs[1+j])
        coord=vec(-831+248*j,-308-179*j,'ADD',coord,wind)
    axes=node('ShaderNodeSeparateXYZ',-294,-316,'Local frame')
    wire(axes,0,coord)
    position=node('GeometryNodeInputPosition',-2242,705).outputs[0]
    origin=read(-1740,1168,position,int(anchor[0]),'Ear')
    target=origin
    for j in range(3):
        y=855-310*j
        other=read(-1604,y,position,int(anchor[1+j]),('Far ear','Forehead','Crown')[j])
        axis=vec(-1200,y,'SUBTRACT',other,origin)
        contribution=vec(16+258*j,495-317*j,'SCALE',axis,axes.outputs[j])
        target=vec(252+269*j,964-164*j,'ADD',target,contribution)
    line=node('GeometryNodeMeshLine',841,1251,'One line for every wisp')
    wire(line,'Count',count)
    place=node('GeometryNodeSetPosition',1114,1068)
    wire(place,'Geometry',line.outputs[0])
    wire(place,'Position',target)
    def store(x,geom,prop,value,kind):
        save=node('GeometryNodeStoreNamedAttribute',x,1068)
        save.domain='POINT'
        save.data_type=kind
        wire(save,'Geometry',geom)
        wire(save,'Name',prop)
        wire(save,'Value',value)
        return save.outputs[0]
    radius=m(1119,137,'MULTIPLY',split.outputs[0],gain)
    lines=store(1386,place.outputs[0],'Pin • radius',radius,'FLOAT')
    pigment=read(1244,-302,_named(t,(841,-349),_COLOR),vertex,'Natural variation')
    if wound:
        # Ease from the exposed chestnut shell to the shadowed coils as
        # their density increases during the opening steps.
        knot=m(797,-688,'LESS_THAN',vertex,float(wound))
        blend=node('ShaderNodeMapRange',789,-987,'Chestnut lining')
        blend.interpolation_type='SMOOTHSTEP'
        blend.clamp=True
        wire(blend,0,frame)
        wire(blend,1,154.8)
        wire(blend,2,146.)
        wire(blend,4,.91)
        light=m(1082,-710,'MULTIPLY_ADD',blend.outputs[0],knot,1.)
        pigment=vec(1445,-437,'SCALE',pigment,light)
    lines=store(1663,lines,_PIGMENT,pigment,'FLOAT_VECTOR')
    end=m(1543,584,'MODULO',node('GeometryNodeInputIndex',1222,495).outputs[0],float(steps))
    divide=node('GeometryNodeDeleteGeometry',1915,1064,'Separate the locks')
    divide.domain='EDGE'
    divide.mode='EDGE_FACE'
    wire(divide,'Geometry',lines)
    wire(divide,'Selection',m(1743,579,'GREATER_THAN',end,steps-1.5))
    paths=node('GeometryNodeMeshToCurve',2188,1083)
    wire(paths,'Mesh',divide.outputs[0])
    profile=node('GeometryNodeCurvePrimitiveCircle',2103,646)
    wire(profile,'Resolution',3)
    wire(profile,'Radius',1.)
    shape=node('GeometryNodeCurveToMesh',2460,1075)
    wire(shape,'Curve',paths.outputs[0])
    wire(shape,'Profile Curve',profile.outputs[0])
    wire(shape,'Scale',_named(t,(2103,416),'Pin • radius',False))
    wire(shape,'Fill Caps',True)
    smooth=node('GeometryNodeSetShadeSmooth',2723,1106)
    smooth.domain='FACE'
    wire(smooth,'Geometry',shape.outputs[0])
    tint=node('GeometryNodeSetMaterial',2977,1112)
    wire(tint,'Geometry',smooth.outputs[0])
    wire(tint,'Material',material)
    join=node('GeometryNodeJoinGeometry',3273,1336)
    wire(join,'Geometry',tint.outputs[0])
    wire(join,'Geometry',feed)
    _blend_geometry(t,3784,1468,gain,feed,join.outputs[0])
    return t


def _style_fields(obj,tree,names,data=None):
    me=obj.data
    digest=hashlib.blake2b(digest_size=16)
    for key,name in names:
        if data is not None:
            assert name not in me.attributes
            values=np.ascontiguousarray(data[key],'f')
            assert values.shape==(len(me.vertices),3)
            prop=me.attributes.new(name,'FLOAT_VECTOR','POINT')
            prop.data.foreach_set('vector',values.ravel())
        else:
            prop=me.attributes[name]
            values=np.empty((len(me.vertices),3),'f')
            assert prop.domain=='POINT' and prop.data_type=='FLOAT_VECTOR'
            prop.data.foreach_get('vector',values.ravel())
        assert np.isfinite(values).all()
        digest.update(values)
    if data is not None:
        tree['Pattern digest']=digest.hexdigest()
        me.update()
    else:
        assert tree['Pattern digest']==digest.hexdigest()


def _style_names(trim):
    if trim:
        return [('motion',_GUIDE),('curl',_FLEX),('color',_COLOR)]
    return [('offset',_CORE)]


def _hair(body,trim,k,material):
    with np.load(_ROOT/('comb%d.npz'%k)) as data:
        count,steps=int(data['count']),int(data['steps'])
        anchors=data['anchor']
        assert len(set(anchors))==4 and np.all(anchors>=0)
        assert max(anchors)<len(trim.data.vertices)
        assert count+2*len(_F)<=len(trim.data.vertices) and count%steps==0
        core=_knot(_style(k,False))
        wound=int(data['wound']) if k==497 else 0
        assert 0<=wound<count and wound%steps==0
        cap=_strands(_style(k,True),material,count,steps,anchors,wound)
        cap['Locks']=count//steps
        cap['Length']=steps
        for obj,tree in [(body,core),(trim,cap)]:
            _style_fields(obj,tree,_style_names(obj==trim),data)
            mod=obj.modifiers.new(tree.name,'NODES')
            mod.node_group=tree
            if obj==body:
                arm=next(i for i,m in enumerate(obj.modifiers) if m.type=='ARMATURE')
                obj.modifiers.move(len(obj.modifiers)-1,arm)
            obj.update_tag()


def _check_style(body,trim,k):
    for obj in (body,trim):
        detail=obj==trim
        name=_style(k,detail)
        mod=obj.modifiers[name]
        arm=next(i for i,m in enumerate(obj.modifiers) if m.type=='ARMATURE')
        assert obj.modifiers.find(name)==arm+(2 if detail else -1)
        assert mod.show_viewport and mod.show_render
        t=mod.node_group
        assert t.name==name and t.users==1 and not t.animation_data
        assert all(link.is_valid for link in t.links)
        _style_fields(obj,t,_style_names(detail))
    assert t['Locks']>0 and t['Length']>1
    assert t['Locks']*t['Length']+2*len(_F)<=len(trim.data.vertices)
    mat=next(n for n in t.nodes if n.bl_idname=='GeometryNodeSetMaterial').inputs['Material'].default_value
    assert mat.name==_FIBER and mat.use_nodes
    return int(t['Locks'])


def verify(sc):
    """Inspect the embedded controls and tables without reading the study files."""
    report={}
    for k in _CAST:
        body,trim=_objects(sc,k)
        rig=body.parent
        assert rig==trim.parent
        action=rig.animation_data.action
        assert action[_ACTION]==12106
        curves=list(_curves(rig))
        assert len(curves)==51
        digest=hashlib.blake2b(digest_size=16)
        for curve in curves:
            values=_keys(curve)
            select=(values[:,0]>=_FIRST)&(values[:,0]<=_LAST)
            assert np.array_equal(values[select,0],_F) and np.isfinite(values[select,1]).all()
            digest.update(values[select])
        assert digest.hexdigest()==action['Walking controls']
        report[k]={'interval':(_FIRST,_LAST),'samples':len(_F),'curves':len(curves),
                   'skirt, collar and fingers':_inspect(body,_tree_name(k,0)),
                   'droplets':_inspect(trim,_tree_name(k,1)),
                   'loose hair':_check_style(body,trim,k)}
    return report


def apply(sc):
    """Install two walks in the existing characters. No runtime callbacks or external cache."""
    if any(_ACTION in _body(sc,k).parent.animation_data.action for k in _CAST):
        return verify(sc)
    hair=_thread_material()
    for k in _CAST:
        body,trim=_objects(sc,k)
        _poses(body,k)
        with np.load(_ROOT/('walk%d.npz'%k)) as data:
            _bind(body,_tree_name(k,0),data['bodyids'],data['body'])
            _bind(trim,_tree_name(k,1),data['beadsids'],data['beads'])
        _hair(body,trim,k,hair)
    return verify(sc)
