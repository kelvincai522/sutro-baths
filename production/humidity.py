"""Cloth, foliage and architectural wear for the second half of BRINE.

All alterations are embedded in mesh data and shader nodes. The first pass of
the camera is protected by zero-valued relative shape keys and a single
animated shader control. There are no drivers, callbacks or external assets.
"""
import math
import numpy as np
import bpy
from finishes import node, connect, calc, vec, rgb

TOWELS = 'Rental towels • selvage, woven bands and fringe'
FRONT = 'Clapboard front • box bays and return cornice'
RAILS = 'Handrails and access steps'
GALLERY = (FRONT, 'North tank • catwalk and signage', 'Eastern promenade • doors and veranda')
HAND = 'Folded over the rail'
CLOTH = 'Tied damask'
LEAF = 'Palm habit'
AIR = 'Air through the gallery'
TINT = 'Fibre and sap'
EDGE = 'Painted arrises'
FADE = 'Gallery • details after the plunge'
PAINT = {
    '03 · Ivory enamel woodwork': ((.31,.188,.093),.92),
    '03 · Buttercream siding': ((.247,.131,.069),.73),
    '03 · Bottle green shutters': ((.179,.090,.042),.68),
    '04 · Ochre balusters': ((.195,.080,.030),.65),
}
PIPES = '05 · Warm white | pipes'


def _points(me):
    v=np.empty((len(me.vertices),3),np.float32)
    me.vertices.foreach_get('co',v.ravel())
    return v


def _attribute(me, name, values, domain='POINT'):
    a=me.attributes.new(name=name,type='FLOAT_VECTOR',domain=domain)
    assert a.name == name and len(a.data) == len(values)
    a.data.foreach_set('vector',np.ascontiguousarray(values,np.float32).ravel())


def _faces(me):
    v=np.empty(len(me.loops),np.int32)
    n=np.empty(len(me.polygons),np.int32)
    i=np.empty_like(n)
    me.loops.foreach_get('vertex_index',v)
    me.polygons.foreach_get('loop_total',n)
    me.polygons.foreach_get('material_index',i)
    return v, n, i


def _spans(me, prefix):
    v,n,i=_faces(me)
    which=[j for j,m in enumerate(me.materials) if m.name.startswith(prefix)]
    used=np.unique(v[np.repeat(np.isin(i,which),n)])
    return np.split(used,np.flatnonzero(np.diff(used)>1)+1)


def _animate(owner, prop, keys):
    for f,w in keys:
        setattr(owner,prop,float(w))
        owner.keyframe_insert(data_path=prop,frame=f)
    # Scene evaluation is left to the caller. Remain in the opening state
    # until the next depsgraph update, even when constructing the keys at F1.
    setattr(owner,prop,0.)


def _shape(ob,name,dst,first=585,last=668):
    assert ob.data.users == 1 and not ob.data.shape_keys
    ob.shape_key_add(name='Basis',from_mix=False)
    k=ob.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',np.ascontiguousarray(dst,np.float32).ravel())
    _animate(k,'value',[(first,0.),(last,1.)])
    ob.data.shape_keys.animation_data.action.name='Gallery • '+ob.name


def _current(ob,base,delta,seed):
    # The two keys are additive. Only a few millimetres of residual motion
    # reach the loose ends, independent of the broad change of silhouette.
    k=ob.shape_key_add(name=AIR,from_mix=False)
    k.slider_min=-1.
    k.data.foreach_set('co',np.ascontiguousarray(base+delta,np.float32).ravel())
    rng=np.random.default_rng(seed)
    keys=[(667,0.)]
    sign=rng.choice([-1.,1.])
    while keys[-1][0]<1440:
        keys.append((keys[-1][0]+int(rng.integers(34,81)),sign*rng.uniform(.21,.93)))
        sign *= -1
    _animate(k,'value',keys)


def _gate():
    g=bpy.data.node_groups.new(FADE,'ShaderNodeTree')
    g.interface.new_socket(name='Presence',in_out='OUTPUT',socket_type='NodeSocketFloat')
    out=node(g,'NodeGroupOutput',110,120)
    w=node(g,'ShaderNodeValue',-170,120)
    w.label='Surface detail'
    _animate(w.outputs[0],'default_value',[(585,0.),(669,1.)])
    g.animation_data.action.name=FADE
    connect(g,out,0,w)
    return g


def _read(t,name,x,y):
    a=node(t,'ShaderNodeAttribute',x,y,attribute_name=name)
    return a.outputs['Vector']


def _pigment(mat,gate):
    """Signed pigment multipliers default to neutral on unmodified meshes."""
    t=mat.node_tree
    b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    src=b.inputs['Base Color'].links[0].from_socket
    sinks=tuple(l.to_socket for l in src.links)
    x,y=b.location
    for n in t.nodes:
        if n.location.x >= x-10:
            n.location.x+=367
    a=_read(t,TINT,x-456,y+564)
    mul=vec(t,'ADD',a,(1.,1.,1.),x-219,y+563)
    gate_node=node(t,'ShaderNodeGroup',x-223,y+325,node_tree=gate)
    color=rgb(t,'MULTIPLY',src,mul,gate_node,x+43,y+137)
    # On the palms the same pigment feeds both reflection and transmitted light.
    for s in sinks:
        t.links.new(color,s)


def _linens(ob):
    """Warp both sides, braids and fringe of each towel in the same domain."""
    me=ob.data
    v=_points(me)
    assert len(v)==31*3704
    dyed=np.zeros_like(v)
    dst=v.copy()
    # Rail bays are not all the same width. Avoid posts, bathers' hands
    # and the lettering on the two long enamel warning signs.
    centres={3:36.98,4:38.667,5:41.59,7:25.20,11:29.98,12:32.65,
             15:26.49,16:30.94,17:38.89,18:26.948,22:41.928,25:38.87,
             26:41.21,27:32.60}
    widths={3:.78,4:.468,7:.73,8:.64,10:1.04,11:.84,12:.68,13:.99,
            14:.79,15:.54,16:.89,17:.61,18:.83,19:.57,20:1.04,21:.71,
            22:.83,23:.92,24:.52,25:.78,26:.58,27:.92,28:.56,29:.98,30:.78}
    for j,a in enumerate(v.reshape(-1,2,1852,3)):
        rng=np.random.default_rng(14090+j)
        u=rng.uniform
        x,y,z=np.moveaxis(a,-1,0).astype(np.float64)
        xc=x[:,:30].mean()
        yc=y[0,-46]
        zc=2.092
        width=widths.get(j,u(.66,1.02))
        spread=u(-.045,.079)
        phase,phase2=u(0,6.28,2)
        # The upper selvages of both sides share a crown over the pipe.
        t=(x-xc)/(.5*np.ptp(x[:,:30]))
        below=np.maximum(0.,zc-z)
        side=np.array([[-1.],[1.]])
        old_h=np.mean(below[:,:30],axis=1,keepdims=True)
        fall=below/old_h
        bias=u(-.096,.092)
        lengths=np.clip(old_h+side*bias,.258,.558)
        if j in (8,14,19,24,28): lengths[:,0]=u(.242,.306),u(.497,.55)
        if j in (11,16,21,26,30): lengths[:,0]=u(.476,.546),u(.244,.333)
        skew=u(-.071,.057)
        if j in (12,18,23,25,29): skew=u(.059,.081)*rng.choice([-1.,1.])
        # An off-centre pinch folds one of the free corners back slightly.
        pinch=np.exp(-((t-u(-.85,.85))/u(.19,.43))**2)
        crest=u(.009,.038)*pinch
        gather=.0086*np.sin(4.76*t+phase)+.0037*np.cos(8.51*t+phase2)
        hem=fall*(skew*t+crest+.012*np.cos(3.22*t+phase)+u(-.022,.027)*t*t)
        xx=centres.get(j,xc)+(x-xc)*(width+spread*fall)+gather*width
        xx+=fall*(u(-.028,.026)+side*u(-.018,.019))
        zz=z+(old_h-lengths)*fall+side*hem
        # Decouple the broad fold pattern from the original fine cotton
        # ripples. At the top the cloth remains in contact with the pipe.
        radius=np.hypot(y-yc,np.maximum(0.,z-zc))
        q=np.clip(below/.128,0.,1.)
        depth=u(.009,.021)*np.cos(u(3.,7.)*t+phase+.9*fall)
        depth+=.006*np.cos(12.*t+phase2+.91*fall)+crest*.43
        radius=np.maximum(radius,.0285)
        upper=radius*.62+.0128+.0041*np.sin(6.16*t+phase2)
        lower=.055+(radius-.052)*u(.31,.75)+depth+.007*fall
        dr=np.maximum(.030,upper*(1.-q)+q*lower)
        # The free edges can bulge, but they stay clear of the lower tube.
        dy=(y-yc)*dr/np.maximum(np.hypot(y-yc,np.maximum(0.,z-zc)),1.e-6)
        zz=np.where(z>zc,zc+(z-zc)*dr/radius,zz)
        out=dst[j*3704:(j+1)*3704].reshape(a.shape)
        out[:,:,0]=xx
        out[:,:,1]=yc+dy
        out[:,:,2]=zz
        # A slightly cooler, heavier band where the wet lower hem hangs.
        load=u(.01,.29)
        damp=load+u(.04,.16)*np.clip((fall-.53)*2.55+depth*7.,0.,1.)
        warm=u(-.063,.046)
        rgbd=dyed[j*3704:(j+1)*3704].reshape(a.shape)
        rgbd[:,:,0]=warm-damp*.96
        rgbd[:,:,1]=warm*.63-damp*.86
        rgbd[:,:,2]=-warm*.46-damp*.67
    _attribute(me,TINT,dyed)
    # During this short interval the relevant rails have moved off screen.
    _shape(ob,HAND,dst,657,670)
    me.update()
    return 31


def _curtains(ob):
    me=ob.data
    v=_points(me)
    out=v.copy()
    air=np.zeros_like(v)
    tint=np.zeros_like(v)
    panels=[p for p in _spans(me,'Drawing room • ') if len(p)==23*40]
    assert len(panels)==16
    # The crown, window frame, tie-back and rod remain in place. Different
    # openings on opposite sides avoid mirror symmetry in the sash windows.
    openings=[-.24,.061,.146,-.09,.108,-.295,-.17,.142,
              -.185,.189,-.07,.24,-.31,.077,.12,-.274]
    t=np.linspace(0.,1.,23)[:,None]
    s=np.linspace(0.,1.,40)[None,:]
    for j,ids in enumerate(panels):
        rng=np.random.default_rng(19440+j)
        u=rng.uniform
        a=v[ids].reshape(23,40,3).astype(np.float64)
        x,y,z=np.moveaxis(a,-1,0)
        dx=x-x[:,:1]
        upper=(1.-np.minimum(t/.605,1.))**1.29
        lower=np.clip((t-.605)/.395,0.,1.)
        sag=u(-.067,.102)*np.sin(np.pi*t/.605)*(t<.605)
        opening=1.+openings[j]*upper+sag+u(-.147,.169)*lower
        phi=u(-3.,3.)
        xx=x+dx*(opening-1.)+dx*.035*np.sin(7.*s+phi+2.25*t)
        pinch=1.-np.exp(-((t-.601)/.108)**2)
        yy=y+pinch*(.0054*np.sin(19.*s+phi+4.*t)+.0025*np.sin(48.*s-1.32*t))
        zz=z+pinch*(.009*np.sin(8.*s+phi)*np.sin(np.pi*t)+u(-.017,.012)*s*t**5)
        out[ids]=np.stack((xx,yy,zz),axis=-1).reshape(-1,3)
        w=air[ids].reshape(23,40,3)
        w[:,:,0]=.0033*lower*s*np.cos(phi+3.*s)
        w[:,:,1]=.0019*pinch*np.sin(t*np.pi)*s*np.cos(phi+4.*s)
        air[ids]=w.reshape(-1,3)
        # Vary each bolt of fabric, including a narrowly woven inner border.
        ivory=np.array([1.09,1.035,.94])
        olive=np.array([.819,.937,.892])
        shift=ivory if (j//2)%3==1 else olive
        tones=u(.42,.87)*(shift-1.)+u(-.076,.033)
        edge=np.exp(-((s-.941)/.019)**2)+.77*np.exp(-((s-.998)/.019)**2)
        tones=tones+.026*np.sin(s[...,None]*81.+.6*t[...,None])
        tint[ids]=(tones-edge[...,None]*np.array([.18,.195,.214])).reshape(-1,3)
    _attribute(me,TINT,tint)
    _shape(ob,CLOTH,out)
    _current(ob,v,air,9383)
    me.update()
    return len(panels)


def _palm(ob,index):
    # These are instances of the same nursery plants. Give each hero plant
    # its own foliage without changing its hidden master or any other user.
    ob.data=ob.data.copy()
    me=ob.data
    me.name='Gallery • Kentia %02d'%(index+1)
    spans=_spans(me,'07 · Palm | ')
    assert len(spans)==1 and len(spans[0])%717==0
    ids=spans[0]
    v=_points(me)
    dst=v.copy()
    air=np.zeros_like(v)
    col=np.zeros_like(v)
    rng=np.random.default_rng(79130+index)
    u=rng.uniform
    spread=u(-.089,.064)
    age=u(-.074,.099)
    branches=ids.reshape(-1,717)
    world=np.array(ob.matrix_world)
    yaxis=world[1,:3]
    invy=yaxis/(yaxis@yaxis)
    fixtures=np.array([25.65,33.07,38.01,45.43])
    # Rachis section, followed by 16 opposite pairs of pinnate leaflets.
    for j,ix in enumerate(branches):
        a=v[ix].astype(np.float64)
        stem=a[:45].reshape(9,5,3).mean(axis=1)
        base=stem[0]
        along=stem[-1]-base
        along[2]=0.
        along/=np.linalg.norm(along)
        across=np.array([-along[1],along[0],0.])
        # Each frond has its own pitch, spread and twist. The base is pinned.
        yaw=u(-.145,.145)
        tilt=u(-.131,.119)+spread
        f=a-base
        l=f@along
        h=f[:,2].copy()
        f+=np.outer(l*(math.cos(tilt)-1.)+h*math.sin(tilt),along)
        f[:,2]=h*math.cos(tilt)-l*math.sin(tilt)
        rot=np.array([[math.cos(yaw),math.sin(yaw)],[-math.sin(yaw),math.cos(yaw)]])
        f[:,:2]=f[:,:2]@rot
        # Vary leaf length and width, curve the blade and slightly stagger
        # its paired tips. Keep the root of each blade fixed on the midrib.
        blade=f[45:].reshape(32,7,3,3)
        t=np.array([0.,.177,.338,.52,.713,.881,1.])[None,:,None,None]
        centres=blade.mean(axis=2,keepdims=True)
        delta=centres-centres[:,0:1]
        length=u(.82,1.10,(32,1,1,1))
        width=u(.62,1.04,(32,1,1,1))
        whorl=np.sign((delta[:,-1,0]@across))[:,None,None,None]
        yaw2=u(-.214,.207,(32,1,1,1))
        spin=np.cross(np.array([0.,0.,1.]),delta)
        traj=delta*np.cos(yaw2)+spin*np.sin(yaw2)
        traj[:,:,:,2]=delta[:,:,:,2]
        steep=u(-.027,.038,(32,1,1,1))
        traj[:,:,:,2:3]-=steep*t**2
        warp=u(-.081,.055,(32,1,1,1))
        traj+=warp*np.sin(t*math.pi)*across*.104
        twist=u(-.43,.54,(32,1,1,1))*t*whorl
        margin=blade-centres
        axis=delta[:,-1:]
        axis=axis/np.maximum(1.e-7,np.linalg.norm(axis,axis=-1,keepdims=True))
        turned=margin*np.cos(twist)+np.cross(axis,margin)*np.sin(twist)
        turned+=axis*(axis*margin).sum(-1,keepdims=True)*(1.-np.cos(twist))
        blade[:]=centres[:,0:1]+traj*length+turned*(1.+t**.64*(width-1.))
        # Stagger partners a few millimetres along the stem. Looking along
        # the gallery the opposed pairs otherwise read like repeated chevrons.
        stems=f[:45].reshape(9,5,3).mean(axis=1)
        intervals=(8*np.repeat(np.linspace(.2,.985,16),2)).astype(int)
        blade+=(stems[intervals+1]-stems[intervals])[:,None,None,:]*u(-.079,.072,(32,1,1,1))
        # At the ends of the balcony a few older fronds grow against the
        # windows or reach towards the visitors. Shorten their reach evenly
        # from the root, without pressing the tips into a flat plane.
        xyz=(f+base)@world[:3,:3].T+world[:3,3]
        front=80.925 if index==6 else 80.17
        near_lamp=(np.abs(xyz[:,0:1]-fixtures[None,:]).min(1)<.209)
        near_lamp&=(xyz[:,2]>6.67)&(xyz[:,2]<7.68)
        back=82.034 if np.any(near_lamp & (xyz[:,1]>82.02)) else 82.459
        y0=base@yaxis+world[1,3]
        reach=f@yaxis
        q=min(1.,(back-y0)/max(.001,reach.max()),(y0-front)/max(.001,-reach.min()))
        if q<1.:
            # Lift shortened tips slightly to retain the natural arc.
            pull=reach*(1.-q)
            f-=np.outer(pull,invy)
            f[:,2]+=.126*np.abs(pull)/ob.scale.z
        dst[ix]=f+base
        # Indoor air moves tips by millimetres, at slower, unequal rates.
        travel=np.clip(np.linalg.norm(f,axis=1),0.,1.)**1.9
        air[ix]=np.outer(travel,across*u(-.005,.005)+[0.,0.,u(-.0035,.0035)])
        # Amber tips on a few dry outer blades, and a lighter central rib.
        maturity=1.-j/len(branches)
        patina=age+u(-.079,.096)+.068*maturity
        pale=u(-.097,.087,(32,1,1,1))
        tip=np.clip((t-u(.70,.94,(32,1,1,1)))*5.8,0.,1.)**1.45
        dry=(rng.random((32,1,1,1))<(.046+.114*maturity))*tip
        rib=np.array([-.043,.114,-.039])[None,None,:,None]
        c=patina*np.array([1.48,.61,-.54])+pale+rib
        c=c+dry*np.array([1.53,.216,-.267])
        col[ix[45:]]=c.reshape(-1,3)
    _attribute(me,TINT,col)
    _shape(ob,LEAF,dst)
    _current(ob,v,air,2293+index*479)
    me.update()
    return len(branches)


def _exposure(ob, rail=False):
    """Encode distance to the long edges of each board, in actual metres.

    Using face corners retains a separate local frame for every slat. No ray
    query or bevel shading is needed. Round pipes use a smooth exposure
    gradient instead, avoiding a seam at each polygon on their circumference.
    """
    me=ob.data
    v=_points(me)
    ids,n,i=_faces(me)
    elig=[k for k,m in enumerate(me.materials) if (m.name==PIPES if rail else m.name in PAINT)]
    faces=np.flatnonzero((n==4)&np.isin(i,elig))
    start=np.cumsum(n,dtype=np.int32)-n
    corners=start[faces,None]+np.arange(4)
    q=v[ids[corners]]
    ab=q[:,1]-q[:,0]
    ad=q[:,3]-q[:,0]
    w=np.linalg.norm(ab,axis=1)
    h=np.linalg.norm(ad,axis=1)
    data=np.zeros((len(ids),3),np.float32)
    if rail:
        normal=np.cross(ab,ad)
        normal=normal/np.maximum(np.linalg.norm(normal,axis=1)[:,None],1.e-7)
        # Stronger handling at the upper part of the enamel handrail.
        contact=np.clip(.26+.53*normal[:,2:3],.18,.81)
        foot=np.clip((1.572-q[:,:,2])*3.55,0.,1.)
        data[corners,1]=.0105*(1.-contact)*(1.-.54*foot)
        data[corners,2]=.74+.15*foot
    else:
        # Skip curved details, bevels and tiny fittings.
        ok=np.abs(q[:,1]+q[:,3]-q[:,0]-q[:,2]).max(axis=1)<.00005
        edge=np.minimum(w,h)*.5
        ok&=(edge>.012)&(edge<.372)&(np.maximum(w,h)>.158)
        signs=np.where((w<h)[:,None],[-1.,1.,1.,-1.],[-1.,-1.,1.,1.])
        seed=31237+sum(map(ord,ob.name))
        rng=np.random.default_rng(seed)
        ageing=rng.uniform(.29,.97,len(faces))
        # Damp splashes at the lower ends of posts. Keep the mouldings in
        # the clock recess and above its arch slightly more sheltered.
        z=q[:,:,2]
        lower=np.maximum(np.clip((1.72-z)*1.78,0.,1.),
                         np.clip((5.21-z)*2.77,0.,1.)*(z>4.8))
        data[corners,0]=edge[:,None]*signs
        data[corners,1]=edge[:,None]
        data[corners,2]=ok[:,None]*np.minimum(.99,ageing[:,None]+.18*lower)
    _attribute(me,EDGE,data,'CORNER')
    me.update()
    return int(np.count_nonzero(data[:,2]))//4


def _edge_group(gate):
    t=bpy.data.node_groups.new('Gallery • enamel at the edges','ShaderNodeTree')
    for name in ('Drip','Grain'):
        t.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketFloat')
    t.interface.new_socket(name='Wear',in_out='OUTPUT',socket_type='NodeSocketFloat')
    src=node(t,'NodeGroupInput',-1377,32)
    dst=node(t,'NodeGroupOutput',1157,294)
    pos=_read(t,EDGE,-1688,689)
    split=node(t,'ShaderNodeSeparateXYZ',-1394,643)
    connect(t,split,0,pos)
    u,half,mask=split.outputs
    def madd(a,b,c,x,y,clip=False):
        q=calc(t,'MULTIPLY_ADD',a,b,c,x=x,y=y)
        q.node.use_clamp=clip
        return q
    dist=calc(t,'SUBTRACT',half,calc(t,'ABSOLUTE',u,x=-1203,y=765),x=-988,y=675)
    rim=madd(dist,-95.24,1.,-787,615,True)
    # Reuse both salt.py noise lookups. Erode the paint in small, broken
    # patches rather than drawing a line along every edge of the architecture.
    wet,grit=src.outputs[:2]
    film=madd(wet,.52,-.207,-737,-117,True)
    patch=madd(wet,.68,grit,-771,132)
    resistance=madd(rim,.251,patch,-520,332)
    chips=madd(resistance,7.83,-8.55,-320,415,True)
    strength=madd(chips,.831,film,-73,227)
    local=calc(t,'MULTIPLY',mask,strength,x=163,y=373)
    timed=node(t,'ShaderNodeGroup',167,79,node_tree=gate)
    wear=calc(t,'MULTIPLY',local,timed,x=435,y=310)
    connect(t,dst,0,wear)
    return t


def _wear(mat,chips,color,amount):
    t=mat.node_tree
    b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    textures=[n for n in t.nodes if n.type=='TEX_NOISE']
    def existing(scale):
        return next(n for n in textures if abs(n.inputs['Scale'].default_value-scale)<.0001).outputs['Fac']
    base=b.inputs['Base Color'].links[0].from_socket
    gloss=b.inputs['Roughness'].links[0].from_socket
    x,y=b.location
    b.location.x+=567
    next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location.x+=567
    patch=node(t,'ShaderNodeGroup',x-283,y+801,node_tree=chips)
    connect(t,patch,0,existing(8.481))
    connect(t,patch,1,existing(68.4))
    strength=calc(t,'MULTIPLY',patch,amount,x=x-19,y=y+700)
    new=rgb(t,'MIX',base,color,strength,x+240,y+347)
    rough=calc(t,'MULTIPLY_ADD',strength,.23,gloss,x=x+232,y=y+65)
    connect(t,b,'Base Color',new)
    connect(t,b,'Roughness',rough)


def apply(sc):
    """Add the interior detail pass to a freshly opened BRINE scene."""
    if FADE in bpy.data.node_groups:
        raise RuntimeError('The gallery detail pass is already present')
    objs=sc.objects
    palms=sorted((o for o in objs if o.name.startswith('Kentia • ')
                  and abs(o.location.y-81.53)<.01),key=lambda o:o.location.x)
    assert len(palms)==8
    assert all(ob.data.shape_keys is None for ob in [objs[FRONT],objs[TOWELS],*palms])
    linens=_linens(objs[TOWELS])
    curtains=_curtains(objs[FRONT])
    leaves=sum(_palm(ob,j) for j,ob in enumerate(palms))
    gate=_gate()
    tissues=set(objs[TOWELS].data.materials)
    tissues.update(m for m in objs[FRONT].data.materials if m.name.startswith('Drawing room • '))
    tissues.update(m for ob in palms for m in ob.data.materials if m.name.startswith('07 · Palm | '))
    for mat in sorted(tissues,key=lambda m:m.name):
        _pigment(mat,gate)
    edges=sum(_exposure(objs[name]) for name in GALLERY)
    pipes=_exposure(objs[RAILS],rail=True)
    chips=_edge_group(gate)
    for name,(tone,amt) in PAINT.items():
        _wear(bpy.data.materials[name],chips,tone,amt)
    _wear(bpy.data.materials[PIPES],chips,(.178,.059,.025),.83)
    # Evaluate the current shot again, without moving the playhead.
    sc.frame_set(sc.frame_current,subframe=sc.frame_subframe)
    return dict(towels=linens,panels=curtains,palms=len(palms),fronds=leaves,
                painted_faces=edges,rail_faces=pipes,materials=len(tissues)+len(PAINT)+1)
