"""A moving fit for the two men talking at the clock.

Measurements in metres. The garment follows the existing armature and
the fingertips, cuffs, collar, neck and face keep the original animation.
Everything needed for playback lives inside Blender.
"""
from math import sin
import numpy as np


def _smooth(x, start, end):
    t = np.clip((x-start)/(end-start), 0., 1.)
    return t*t*(3.-2.*t)


def _gauss(x, at, width):
    return np.exp(-((x-at)/width)**2)


def _length(v):
    return np.maximum(np.linalg.norm(v,axis=-1),1.e-10)


def _unit(v):
    return v/_length(v)[...,None]


def _dot(a,b):
    return np.sum(a*b,axis=-1)


def _rotate(q,v,back=False):
    axis = -q[:,1:] if back else q[:,1:]
    cross = 2.*np.cross(axis,v)
    return v + q[:,:1]*cross + np.cross(axis,cross)


class _Coat:
    def __init__(self, number, bind, triangles, material, weights, joints):
        self.number = number
        self.back = number==135
        self.s = _length(joints[7]-joints[8])/.25
        self.w = weights
        self.arm = weights[:,7:10].sum(1)+weights[:,14:17].sum(1)
        self.bind = bind
        self.joints = joints
        self.panel = triangles[material==7]
        self.lapel = np.unique(triangles[material==12])
        self.shirt = triangles[material==9]
        self.pin = triangles[material==11]
        self.c = np.unique(self.panel)
        assert len(self.lapel)==376 and len(self.c)==5348
        self.safety = np.minimum(*[_length(bind-joints[j]) for j in (9,16)])
        self.tag = np.zeros_like(bind)
        self.wool = np.zeros_like(bind)
        self.gesture = np.zeros_like(bind)
        self.d = np.zeros_like(bind)

    def pose(self, v, bones, q):
        self.chest = bones[3,:3,:3]
        self.pivot = bones[3,:3,3]
        def local(p):
            return (p-self.pivot)@self.chest/self.s
        self.p = local(v)
        self.bones = local((bones[:,:3,:3]@self.joints[:,:,None])[:,:,0]+bones[:,:3,3])
        self.q = _unit(self.w@q)

    def back_to_bind(self,d):
        return _rotate(self.q, d@self.chest.T*self.s,True)

    def placed(self,d):
        return _rotate(self.q,d)@self.chest/self.s

    def fit(self):
        """Cut the sleeves, then press the two front panels over the waistcoat."""
        ids = self.c
        p = self.p[ids]
        b = self.bind[ids]/self.s
        x, y, z = p.T
        sx = np.sign(b[:,0])
        ax = np.abs(b[:,0])
        w = self.arm[ids]
        chest = _smooth(w,.46,.025)
        keep = _smooth(self.safety[ids]/self.s,.076,.128)
        keep *= _smooth(ax,.060,.111)
        keep *= _smooth(b[:,2],.126,.177)
        # The shoulder blade under the back seam and the forward roll of
        # the working shoulder need the full original seam allowance.
        protect = _gauss(ax,.222,.071)*_gauss(b[:,1],.043,.057)*_gauss(b[:,2],.492,.073)
        keep *= 1.-np.minimum(1.,1.28*protect)
        if not self.back:
            front = _gauss(b[:,0],-.189,.054)*_gauss(b[:,1],-.088,.039)*_gauss(b[:,2],.512,.058)
            keep *= 1.-np.minimum(1.,1.28*front)
        delta = np.zeros_like(p)
        shade = np.zeros(len(ids))
        relief = np.zeros(len(ids))

        # Slope from the base of the collar, retaining a little padding
        # above the deltoid. The sleeve narrows below the cap.
        cap = _smooth(ax,.09,.195)*_smooth(b[:,2],.418,.554)
        delta[:,2] -= (.0224 if self.back else .0194)*cap
        delta[:,0] -= sx*.0035*cap
        for shoulder, side in ((7,1.),(14,-1.)):
            take = np.flatnonzero((b[:,0]*side>.07)&(w>.003)&(keep>0.))
            i = ids[take]
            wp = w[take]
            xx,yy,zz = p[take].T
            h,e,r = self.bones[shoulder:shoulder+3]
            up,lo = _unit(e-h),_unit(r-e)
            before = (p[take]-e)@up
            after = (p[take]-e)@lo
            s1 = _smooth(before+after,-.158,.162)
            t = before*(1.-s1)+after*s1
            along = t+_length(e-h)
            a = p[take]-e-before[:,None]*up
            f = p[take]-e-after[:,None]*lo
            tube = a*(1.-s1[:,None])+f*s1[:,None]
            out = _unit(tube)
            bend = out@_unit(lo-up)
            outer = side*out[:,0]
            front = -out[:,1]
            sleeve = _smooth(wp,.52,.976)*_smooth(along,.012,.103)
            # Constrain thickness, particularly on the side of the forearm
            # that bunches when the hand is raised.
            radius = .055 if self.back else .0565
            radius -= .0035*_smooth(t,-.167,-.069)
            radius -= .006*_smooth(t,.052,.139)
            radius += .0022*(1.-outer**2)
            width = np.clip(.84*(radius-_length(tube)),-.016,.002)
            offset = out*(sleeve*width)[:,None]
            if self.back:
                # Take out the barrel shape in front of both elbows.
                tuck = _smooth(wp,.44,.93)*_gauss(along,.192,.152)
                offset[:,0] -= side*.010*tuck
                offset[:,1] -= .005*tuck
            # The side seam travels in a shallow curve over the sleeve cap.
            line = (wp-.54)*.094 + (xx*side-.176)*.41
            line += .154*(.50-zz)+.064*yy
            seam = _smooth(zz,.332,.445)*_smooth(zz,.59,.559)
            seam *= _smooth(wp,.19,.41)*_smooth(wp,.92,.68)
            seam *= _smooth(yy,.05,-.042)
            rim = _gauss(line,.009,.008)
            joint = _gauss(line,-.002,.007)
            offset[:,1] += seam*(.004*joint-.002*rim)
            relief[take] += seam*(.25*rim-.27*joint)
            shade[take] += seam*(.15*rim-.36*joint)
            # A bias fold from the sleeve head softens into a second one
            # where the elbow gathers. Compressed cloth is fuller inside.
            phase = .713*self.number+side*2.18
            slant = tube[:,0]*side
            depth = tube[:,1]
            pocket = _smooth(bend,-.75,.46)
            stress = (.53+.66*pocket)*(.97 if self.back else 1.01)
            stress *= .95+.085*front
            ridge = np.zeros(len(t))
            density = np.zeros(len(t))
            for j,(place,tilt,roll,span,height) in enumerate((
                    (-.153,.54,.43,.019,.0056),
                    (-.097,-.43,.21,.020,.0069),
                    (-.046,.39,-.32,.015,.0094),
                    (.006,.22,.57,.017,.0092),
                    (.061,-.34,.31,.014,.0074),
                    (.114,-.24,-.45,.015,.0059))):
                u = t-place+tilt*slant+roll*depth
                u += .0083*np.sin(phase+j*1.87+24*depth-13*slant)
                amplitude = stress*(.77+.26*np.cos(phase+1.42*j+22.*slant+9.*depth))
                peak = _gauss(u,.003,span)
                trough = _gauss(u,-.020,span*.68)
                ridge += amplitude*height*(peak-.71*trough)
                density += amplitude*(.143*peak-.494*trough)
            # Lengthwise pull below the sleeve head. Keep the front of the
            # stretched sleeve comparatively smooth under the forward reach.
            track = slant+.21*along+.19*depth+.006*np.sin(31.*along+phase)
            tension = _gauss(along,.12,.081)*(.59+.41*np.abs(front))
            height = _gauss(track,.028,.022)-.44*_gauss(track,.054,.012)
            ridge += .0058*tension*height
            density += tension*(.143*height-.237*_gauss(track,.054,.011))
            offset += out*(ridge*sleeve)[:,None]
            shade[take] += density*sleeve
            relief[take] += ridge*44.*sleeve
            delta[take] += offset

        # Hold up the jacket front between lapel and armhole while the
        # shoulders roll back. The flower sits on the free edge of the roll.
        if self.back:
            plane = _gauss(np.abs(x),.124,.053)*_gauss(z,.440,.073)
            front = _smooth(y,.031,-.04)*_smooth(w,.89,.48)
            bridge = _smooth(y,-.164,-.097)
            delta[:,1] -= plane*front*bridge*.018
            delta[:,0] += sx*plane*front*.005
        # The fitted waist is taken in under the arms only. Keep clear of
        # the stud line, breast welt and the turn at the bottom of each lapel.
        edge = _smooth(ax,.094,.177)
        tuck = _gauss(b[:,2],.251,.125)*chest*edge
        delta[:,0] -= sx*tuck*(.011 if self.back else .013)
        # Bias pulls spread from the button. The right and left sides are
        # individually fitted so they do not mirror across the opening.
        bx,by,bz = b.T
        front = chest*_smooth(by,.048,-.091)
        room = _smooth(ax,.038,.089)*_smooth(bz,.370,.294)*_smooth(by,.012,-.056)
        side = np.sign(bx)
        wave = (self.number*.787+side*3.78)
        fold = np.zeros(len(x))
        dark = np.zeros(len(x))
        for j,(start,tilt,span,width,amp) in enumerate((
                (.149,-.32,.102,.013,.0031),
                (.158,.235,.108,.018,.0048),
                (.187,.76,.100,.017,.0059),
                (.258,.64,.074,.014,.0037))):
            reach = ax-.016
            height = start+tilt*reach+.012*np.cos(wave+j*1.7+17.*reach)
            height -= 1.74*(reach-.069)**2+.13*(by+.134)+.12*reach*side
            d = bz-height
            envelope = _gauss(reach,.107,span)*(.88+.19*np.sin(wave+2.3*j))
            raised = _gauss(d,.003,width)
            tucked = _gauss(d,-.018,width*.71)
            fold += amp*envelope*(raised-.68*tucked)
            dark += envelope*(.15*raised-.44*tucked)
        norm = _unit(np.column_stack((.64*x,y+.019,.08*(z-.24))))
        delta += norm*(front*room*fold)[:,None]
        relief += front*room*fold*44.
        shade += front*room*dark
        self.d[ids] = delta
        edge = self.panel[:,(0,1,1,2,2,0)].reshape(-1,2)
        aa,bb = np.vstack((edge,edge[:,::-1])).T
        count = np.maximum(1., np.bincount(aa,minlength=len(self.d)))[:,None]
        for _ in range(2):
            avg = np.column_stack([np.bincount(aa,v[bb],len(self.d)) for v in self.d.T])/count
            self.d[ids] += (.21+.10*chest[:,None])*(avg[ids]-self.d[ids])
        self.d[ids] *= keep[:,None]
        self.wool = self.back_to_bind(self.d)
        self.tag[ids,0] = np.clip(shade*keep,-.59,.31)
        self.tag[ids,1] = np.clip(relief*keep,-.56,.62)
        self.tag[ids,2] = _smooth(bz,.126,.19)*_smooth(self.safety[ids],.060,.108)
        return self.wool

    def lapels(self):
        # Each roll consists of three points across, with a separate strip
        # of five points for the piping. Carry that strip with its lip.
        base = np.zeros_like(self.wool)
        moving = np.zeros_like(base)
        row = np.arange(22,dtype=float)
        for j in (0,1):
            idx = self.lapel[j*176:j*176+66].reshape((22,3))
            pipe = self.lapel[j*176+66:(j+1)*176].reshape((22,5))
            u = np.array([[0.,.5,1.]])
            lower = _smooth(row,12.,16.)
            upper = _smooth(row,22.,19.)
            rise = (lower*upper)[:,None]
            if self.back:
                press = (.0027+.0066*u)*rise
                press += .0028*_gauss(row[:,None],20.7,1.15)*(1.-u)
                active = (.003+.012*u)*rise if not j else np.zeros_like(press)
                if j:
                    # The lower end of the flower sprig is tucked into the
                    # notch on this side, leaving the flower itself in front.
                    press *= 1.-.85*_gauss(row[:,None],16.1,1.65)
                    press += .0045*_gauss(row[:,None],18.7,1.26)*u
            else:
                press = (.0031+.005*u)*rise
                press += .0057*_gauss(row[:,None],19.8,1.05)*(1.-u)
                active = (.008+.013*u)*rise if not j else np.zeros_like(press)
                if not j:
                    active += .008*_gauss(row[:,None],18.8,1.4)*(1.-u)
            base[idx,1] -= press
            moving[idx,1] -= active
            base[pipe,1] -= press[:,2,None]
            moving[pipe,1] -= active[:,2,None]
            self.tag[idx,2] = .91
            self.tag[pipe,2] = .91
        self.wool += self.back_to_bind(base)
        self.gesture = self.back_to_bind(moving)

    def range(self):
        return (922,939,958,978) if self.back else (902,918,945,961)

    def final(self,f):
        a,b,c,d = self.range()
        peak = _smooth(f,a,b)*_smooth(f,d,c)
        return self.wool+self.gesture*peak


def _carnation(bind, flower):
    """Raise the head from the velvet while leaving the stem in the buttonhole."""
    delta = np.zeros_like(bind)
    z = bind[flower,2]
    delta[flower,1] -= .0177*_smooth(z,.380,.414)
    return delta


# All construction code below is independent of the original wardrobe scripts.
# At playback the named vectors and editable weight keys are self-contained.
_GALLERY = (865,885,1035,1062)
_ROLES = {
    135: 'The north clock • back  ·  135',
    136: 'The north clock • rail  ·  136'
}


def _node(tree,kind,x,y,**attr):
    n = tree.nodes.new(kind)
    n.location = (x,y)
    for key,value in attr.items():
        setattr(n,key,value)
    return n


def _link(tree,sock,node,idx):
    if isinstance(sock,(float,int)):
        node.inputs[idx].default_value = sock
    else:
        tree.links.new(sock,node.inputs[idx])


def _control(tree,label,frames,x,y):
    n = _node(tree,'ShaderNodeValue',x,y,label=label)
    p = n.outputs[0]
    for f,v in zip(frames,(0.,1.,1.,0.)):
        p.default_value = v
        p.keyframe_insert(data_path='default_value',frame=f,group=label)
    curve = next(c for c in tree.animation_data.action.fcurves
                 if c.data_path==p.path_from_id('default_value'))
    points = curve.keyframe_points
    for i,key in enumerate(points):
        # Horizontal tangents with cubic ease over the full interval.
        key.interpolation='BEZIER'
        key.handle_left_type=key.handle_right_type='FREE'
        f,v=key.co
        key.handle_left=(f-(f-frames[i-1])/3. if i else f-1.,v)
        key.handle_right=(f+(frames[i+1]-f)/3. if i+1<len(points) else f+1.,v)
    curve.update()
    return p


def _vector(tree,operation,a,b,x,y):
    n = _node(tree,'ShaderNodeVectorMath',x,y,operation=operation)
    _link(tree,a,n,0)
    _link(tree,b,n,3 if operation=='SCALE' else 1)
    return n.outputs[0]


def _number(tree,operation,x,y,*args):
    n = _node(tree,'ShaderNodeMath',x,y,operation=operation)
    for j,v in enumerate(args):
        _link(tree,v,n,j)
    return n.outputs[0]


def _attribute(o,name,val):
    mesh=o.data
    assert name not in mesh.attributes and np.isfinite(val).all()
    a=mesh.attributes.new(name=name,type='FLOAT_VECTOR',domain='POINT')
    assert a.name==name and len(a.data)==len(val)
    a.data.foreach_set('vector',np.ascontiguousarray(val,dtype=np.float32).ravel())
    mesh.update()


def _group(coat,cut,gesture):
    import bpy
    name='Clock gallery • pressed jacket '+str(coat.number)
    tree=bpy.data.node_groups.new(name,'GeometryNodeTree')
    for direction in ('INPUT','OUTPUT'):
        tree.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
    tree.is_modifier=True
    src=_node(tree,'NodeGroupInput',-560,490)
    dst=_node(tree,'NodeGroupOutput',431,490)
    def named(key,y):
        n=_node(tree,'GeometryNodeInputNamedAttribute',-1240,y,data_type='FLOAT_VECTOR')
        n.inputs['Name'].default_value=key
        return n.outputs[0]
    body=named(cut,222)
    motion=named(gesture,-33)
    beat=_control(tree,'Turn of the lapel',coat.range(),-1240,-311)
    blend=_vector(tree,'SCALE',motion,beat,-942,-40)
    total=_vector(tree,'ADD',body,blend,-688,147)
    weight=_control(tree,'North gallery',_GALLERY,-655,-210)
    d=_vector(tree,'SCALE',total,weight,-361,82)
    shift=_node(tree,'GeometryNodeSetPosition',-39,480)
    _link(tree,src.outputs[0],shift,'Geometry')
    _link(tree,d,shift,'Offset')
    _link(tree,shift.outputs[0],dst,'Geometry')
    tree.animation_data.action.name=name
    return tree


def _insert(o,tree):
    arm=next(i for i,m in enumerate(o.modifiers) if m.type=='ARMATURE')
    mod=o.modifiers.new('Press at the clock','NODES')
    mod.node_group=tree
    o.modifiers.move(len(o.modifiers)-1,arm)
    assert o.modifiers[arm]==mod
    o.data.update()


def _finish(mat,name,number,facing=False):
    """Keep the original weave in warp coordinates and roll light over the gathers."""
    assert mat.users==1 and not mat.node_tree.animation_data
    tree=mat.node_tree
    surf=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    original={key:surf.inputs[key].links[0].from_socket
              for key in ('Base Color','Normal','Roughness')}
    x,y=surf.location[:]
    if not facing:
        weave=original['Base Color'].node
        assert weave.type=='GROUP' and weave.node_tree.name.startswith('Atelier • Worsted')
    for n in tree.nodes:
        if n.type in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED'):
            n.location.x+=1080
    layer=_node(tree,'ShaderNodeAttribute',x-1340,y-1520,attribute_name=name)
    split=_node(tree,'ShaderNodeSeparateXYZ',x-1061,y-1521)
    _link(tree,layer.outputs['Vector'],split,0)
    pressure,depth,zone=split.outputs[:3]
    amount=_control(tree,'North gallery',_GALLERY,x-1061,y-1764)
    w=_number(tree,'MULTIPLY',x-813,y-1567,amount,zone)
    if not facing:
        # The source material already carries a two-colour check or a chalk
        # stripe. Keep both registered on the old yarn directions.
        for j,key in enumerate(('Warp','Check')):
            pitch=weave.inputs[key]
            if not pitch.default_value:
                continue
            boost=pitch.default_value*(.87 if number==135 else .73)
            value=_number(tree,'MULTIPLY_ADD',x-584,y-1230-j*270,
                          w,boost,pitch.default_value)
            _link(tree,value,weave,key)
    if facing:
        factor=.81 if number==136 else .887
        rough=-.068
    else:
        factor=1.067 if number==136 else 1.075
        rough=.041
    dye=_number(tree,'MULTIPLY_ADD',x+67,y-455,pressure,1.12,factor)
    color=_node(tree,'ShaderNodeMixRGB',x+650,y+3,blend_type='MULTIPLY')
    _link(tree,w,color,0)
    _link(tree,original['Base Color'],color,1)
    _link(tree,dye,color,2)
    _link(tree,color.outputs[0],surf,'Base Color')
    response=_number(tree,'MULTIPLY_ADD',x+651,y-253,w,rough,original['Roughness'])
    _link(tree,response,surf,'Roughness')
    if not facing:
        # The coarse wrinkle field is sampled at the same vertices as the
        # silhouette. It adds fabric relief on top of the original nap.
        gain=_number(tree,'MULTIPLY',x+169,y-922,w,.62)
        n=_node(tree,'ShaderNodeBump',x+648,y-588)
        n.inputs['Distance'].default_value=.0108
        _link(tree,gain,n,'Strength')
        _link(tree,depth,n,'Height')
        _link(tree,original['Normal'],n,'Normal')
        _link(tree,n.outputs['Normal'],surf,'Normal')
    tree.animation_data.action.name='Clock gallery • '+('satin roll ' if facing else 'wool folds ')+str(number)
    assert all(link.is_valid for link in tree.links)
    tree.update_tag()


def _vertices(me):
    pts=np.empty((len(me.vertices),3),np.float32)
    me.vertices.foreach_get('co',pts.ravel())
    return pts.astype(float)


def _faces(me):
    assert len(me.loops)==3*len(me.polygons)
    tris=np.empty((len(me.polygons),3),np.int32)
    slots=np.empty(len(tris),np.int32)
    me.loops.foreach_get('vertex_index',tris.ravel())
    me.polygons.foreach_get('material_index',slots)
    return tris,slots


def _measure(o,number,deps):
    posed=o.evaluated_get(deps)
    rig=posed.parent
    me=o.data
    names=[g.name for g in o.vertex_groups]
    assert names[3]=='Chest' and names[7]=='Upper arm.L' and names[14]=='Upper arm.R'
    weights=np.zeros((len(me.vertices),len(names)))
    for v in me.vertices:
        for g in v.groups:
            weights[v.index,g.group]=g.weight
    weights/=np.maximum(weights.sum(axis=1,keepdims=True),1.e-12)
    joints=np.array([list(rig.data.bones[n].head_local) for n in names])
    trans=[rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted() for n in names]
    bones=np.array([np.array(m) for m in trans])
    quat=np.array([list(m.to_quaternion()) for m in trans])
    tris,slots=_faces(me)
    coat=_Coat(number,_vertices(me),tris,slots,weights,joints)
    coat.pose(_vertices(posed.data),bones,quat)
    coat.fit()
    coat.lapels()
    assert np.min(_length(weights[coat.c]@quat))>.65
    keep = np.unique(tris[~np.isin(slots,[7,12])])
    for field in (coat.wool,coat.gesture):
        assert not field[keep].any()
        assert not field[coat.safety<.067].any()
        assert np.max(_length(field))<.044
    return coat


def apply(sc):
    """Fit two existing clock-gallery jackets in the finished, packed scene."""
    import bpy
    start,sub=sc.frame_current,sc.frame_subframe
    n_obj=len(bpy.data.objects)
    try:
        sc.frame_set(930)
        deps=bpy.context.evaluated_depsgraph_get()
        fitted=[]
        for k,key in _ROLES.items():
            o=sc.objects[key]
            assert 'Press at the clock' not in o.modifiers
            fitted.append((o,_measure(o,k,deps)))
        report={}
        for o,coat in fitted:
            k=coat.number
            cut='Jacket • ease '+str(k)
            gesture='Jacket • roll '+str(k)
            thread='Jacket • press '+str(k)
            _attribute(o,cut,coat.wool)
            _attribute(o,gesture,coat.gesture)
            _attribute(o,thread,coat.tag)
            group=_group(coat,cut,gesture)
            _insert(o,group)
            if coat.back:
                pin=sc.objects['North gallery • dress details '+str(k)]
                assert pin.parent==o.parent
                tri,slot=_faces(pin.data)
                slots=[j for j,m in enumerate(pin.material_slots)
                       if m.material.name.startswith(('Balcony • Carnation','Balcony • Fresh leaves'))]
                flower=np.unique(tri[np.isin(slot,slots)])
                assert len(flower)==1918 and len(slots)==3
                _attribute(pin,cut,_carnation(_vertices(pin.data),flower))
                _insert(pin,group)
            for slot in (7,12):
                assert o.material_slots[slot].link=='OBJECT'
                _finish(o.material_slots[slot].material,thread,k,slot==12)
            report[k]=dict(garment_vertices=int((_length(coat.wool)>1.e-7).sum()),
                           maximum_mm=round(float(_length(coat.wool+coat.gesture).max())*1000.,2))
        assert len(bpy.data.objects)==n_obj
    finally:
        sc.frame_set(start,subframe=sub)
        bpy.context.view_layer.update()
    return report
