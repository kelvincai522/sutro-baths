"""Spring diver, from the breakout to the second catch.

Coordinates within each fitted hand are millimetres along the middle
finger, across towards the little finger, and into the palm. Both
thumbs have their own measured rest pose. Times are 24 fps frames.

The original bone animation and every waterline sample outside this
gesture remain intact. Both meshes carry the motion data internally.
The skin stays in its original vertex order for sampling the wake.
"""
import numpy as np
import catchturn as C
import perch as P
from perch import (_x as X, _y as Y, _z as Z, _xyz as xyz, _norm as length,
                   _unit as unit, _transpose as T, _mv as move, _dot as dot,
                   _ramp as ramp, _path as path)

FIRST,LAST=432.5,504.5
# The left hand returns first, before the lowest part of its wrist
# emerges. The right hand finishes its own recovery independently.
BOUNDS={1:(FIRST,438.,499.6,503.),-1:(FIRST,438.,497.,LAST)}

# Carpometacarpal, knuckle, interphalangeal joint, pad.
THUMBS={
    1:((33.,-31.,4.),(65.4,-55.6,28.2),(86.9,-68.2,45.),(97.86,-79.19,61.55)),
   -1:((32.,-31.,4.),(59.6,-60.6,25.6),(76.,-78.9,42.9),(86.78,-94.48,60.48))
}
# Knuckle, two interphalangeal joints and the centre of the tip.
DIGITS=np.array([
    [(103.,-44.,-10.),(144.,-48.7,-2.7),(168.,-49.2,5.),(182.45,-48.45,9.67)],
    [(103.,-18.,-14.),(148.,-18.7,-9.8),(174.,-18.3,-3.),(197.9,-17.6,2.5)],
    [(99.,5.,-16.),(141.,6.,-14.2),(168.,9.,-5.),(188.51,11.,-.43)],
    [(90.,26.,-14.),(122.,29.6,-9.6),(143.,32.2,-3.),(153.43,34.1,1.3)]
])

# Frame, lateral position and depth of the thumb pad, flexion at the
# two distal joints, and rotation of the nail about the thumb's axis.
# The thumb yields sideways at entry, then comes in under the index
# metacarpal as the forearm loads. It loosens first on the recovery.
THUMB={
    1:[
        (433,-71.,36.,11.,3.,5.),(438,-65.,24.,5.,0.,-2.),
        (442,-67.,28.,6.,3.,1.),(445,-70.,31.,12.,4.,2.),
        (448,-64.,20.,6.,-1.,-3.),(450.8,-61.,15.,4.,3.,-6.),
        (454,-66.,25.,9.,5.,1.),(456.6,-71.,33.,15.,9.,5.),
        (458.6,-68.,37.,17.,10.,10.),(460.8,-67.,44.,21.,14.,15.),
        (464.6,-73.,47.,25.,17.,17.),(467.6,-72.,38.,15.,8.,12.),
        (470.2,-66.,27.,9.,2.,4.),(473.7,-64.,23.,5.,-.5,-3.),
        (476.2,-67.,31.,8.,1.,2.),(480,-63.,17.,4.,0.,-3.),
        (484,-65.,27.,8.,6.,-1.),(488.5,-75.,48.,16.,6.,5.),
        (493,-77.,55.,17.,4.,4.),(495.3,-76.9,42.,11.,4.,4.),
        (498.6,-87.5,29.,7.,1.,-2.),(499.9,-89.,27.,8.,0.,-4.),
        (503,-89.,28.,8.,1.,-3.)],
   -1:[
        (433,-80.,39.,12.,4.,2.),(439,-72.,26.,4.,-2.,-3.),
        (442,-76.,34.,11.,3.,2.),(445,-83.,41.,18.,8.,8.),
        (448,-85.,47.,23.,13.,14.),(450.4,-79.,36.,16.,9.,11.),
        (452.6,-72.,29.,6.,1.,2.),(454.9,-66.,16.5,2.,-3.,-4.),
        (456.4,-68.,22.,5.,0.,-3.),(458.9,-76.,40.,17.,11.,10.),
        (460.5,-73.,32.,11.,2.,3.),(462.5,-68.,21.,6.,-1.,-4.),
        (464.5,-66.,18.,4.,3.,-6.),(466.7,-67.,18.,7.,5.,-3.),
        (469.1,-66.,25.,10.,6.,-.5),(471.3,-72.,23.,8.,4.,4.),
        (474.5,-75.,29.,15.,9.,8.),(478,-77.,34.,17.,12.,8.),
        (481.7,-83.,47.,22.,13.,16.),(485,-88.,51.,25.,15.,17.),
        (489,-91.,56.,18.,11.,10.),(492,-90.,55.,12.,4.,6.),
        (495,-87.,54.,9.,2.,1.),(500,-90.,57.,15.,7.,6.),
        (504,-92.,58.,16.,3.,3.)]
}

# The fingertip heights are marked separately. The index begins the
# downward reach, then the other fingers take pressure in succession.
# Depths in mm, fan, extra flexion in degrees at the middle joint.
FINGERS={
    1:[
        (433,-6,-12,-10,-3,.34,-4.),(438,-7,-11,-9,-8,.21,-4.),
        (442,6,-6,-9,-2,.52,1.),(445,13,3,-5,1,.83,4.),
        (448,4,-5,-10,-1,.43,1.),(450.4,8,-1,-5,5,.18,.5),
        (453,12,7,4,9,.56,4.),(455.4,6,5,9,13,.76,5.),
        (458,-4,-6,3,8,.93,-2.),(459.7,3,5,10,15,.95,4.),
        (461.7,15,19,23,19,.48,11.),(464.4,26,31,30,22,.21,18.),
        (467.3,19,26,28,21,.52,13.),(470.3,3,9,13,17,.75,5.),
        (473.7,-7,-10,-9,-3,.19,-4.),(476,-2,-7,-11,-7,.34,-3.),
        (478.4,7,1,-6,0,.73,4.),(482,10,4,1,7,.28,3.),
        (485.4,6,4,8,14,.43,4.),(488.7,8,10,11,9,.77,4.),
        (493,4,-1,3,11,.79,0.),(495.6,5,0,3,7,.6,.5),
        (498.8,-4,-10,-5,0,.34,-3.),(500.35,-5,-8,-4,0,.23,-4.),
        (503,-4,-6,-3,1,.28,-2.)],
   -1:[
        (433,-4,-10,-11,-5,.22,-3.),(438,-7,-11,-12,-4,.36,-3.),
        (442,1,-2,1,8,.77,2.),(445,15,13,13,13,.59,11.),
        (448.2,23,25,20,17,.24,13.),(450.5,11,15,16,15,.58,8.),
        (452.4,-7,-5,-1,4,.33,-1.),(454.1,-5,-11,-10,-4,.16,-5.),
        (455.6,5,-8,-11,-5,.22,-3.),(457.2,11,1,-9,-1,.42,1.),
        (459.2,10,8,-5,4,.68,6.),(461.6,12,5,-5,7,.54,4.),
        (463.6,8,-1,-9,2,.31,1.),(465.3,6,-4,-6,5,.16,1.),
        (467.9,4,-1,0,8,.46,3.),(470.1,3,4,9,15,.69,5.),
        (472.5,12,9,4,8,.43,4.),(475,5,0,2,12,.72,2.),
        (478,-2,1,6,15,.93,2.),(480.7,16,13,16,17,.58,11.),
        (484.1,24,24,22,17,.25,14.),(488,16,14,12,11,.42,8.),
        (491,0,5,9,10,.57,2.),(494,3,-4,-7,1,.21,-2.),
        (497,13,5,1,7,.69,4.),(501,8,1,-1,6,.45,4.),
        (504,10,3,0,2,.65,2.)]
}

# Transverse arch, palm roll and the independent drift of the index
# and little fingers. Leave the hand bone and the wrist track untouched.
PRESSURE={
    1:[
        (433,2.,-.4,0.,0.),(439,2.,.8,1.,0.),(445,3.,1.8,-1.,1.),
        (448,4.,.8,-1.,.4),(451,5.,-1.4,1.,-.8),
        (455,3.4,-2.,-1.,.7),(458,1.,.4,-1.,1.),
        (462,3.5,1.4,.8,-1.),(465,5.,2.1,1.,-.8),
        (469,3.,-.4,-1.,1.),(474,1.,-.6,1.,0.),
        (478,2.5,1.,-.7,.6),(482,4.2,-1.8,.5,-.6),
        (489,3.5,-1.2,0.,1.),(496,3.,.7,-1.,1.),(504,4.,0.,0.,0.)],
   -1:[
        (433,2.,-.6,0.,0.),(439,1.,.9,1.,.7),(444,3.,2.,-.4,1.),
        (448,4.6,1.5,1.,-.6),(452,2.,-.8,-1.,.5),
        (454.7,1.,-.3,.8,-.6),(457,2.4,.7,-1.,-.5),
        (459.,2.7,-.3,-1.1,1.),(462,4.6,-.5,-.6,.6),
        (465.5,5.1,-2.,.9,-.6),(468,3.6,-1.,.6,-.8),
        (471,4.2,1.6,-.6,1.),(475,2.7,.7,-.3,.6),
        (478,1.8,-.8,-1.,1.),(484,4.8,1.9,1.,-.7),
        (488,3.8,1.5,-.4,.4),(494,1.,-1.,0.,0.),
        (498,3.,.2,-1.,.4),(504,4.,-.7,0.,0.)]
}


def _basis(ray):
    a=unit(ray)
    b=unit(np.cross(np.array([0.,0.,1.]),a))
    return np.stack((a,b,np.cross(a,b)),axis=-1)


def _blend_rotate(r,q,w):
    """Spatially weight a rotation, preserving the volume of the web."""
    v=P._q(r)
    v*=np.where(v[:,:1]<0.,-1.,1.)
    a=1.+(v[:,0:1]-1.)*w
    b=v[:,None,1:]*w[None,:,None]
    k=np.cross(b,q)
    return q+(2./(a*a+dot(b,b)))[:,:,None]*(a[:,:,None]*k+np.cross(b,k))


def _thumb(f,q,side,web):
    a,b,c,tip=np.array(THUMBS[side])
    across,depth,flex,ip,twist=path(f,THUMB[side])
    # Fit the knuckle to the thenar eminence, then aim the second link
    # to the pad. Leave space for the web between thumb and index.
    pressure=ramp(depth,49.,14.)
    dy=b[1]-a[1]+(1.7 if side>0 else 3.3)*pressure-.057*flex
    dz=b[2]-a[2]-1.4-10.*pressure
    knuckle=xyz(np.sqrt(length(b-a)**2-dy*dy-dz*dz),dy,dz)
    cmc=_basis(knuckle)@X(.43*twist)@_basis(b-a).T
    distal=_basis(tip-c)
    outer=distal@Z(.87*ip)@Y(-.49*ip)@distal.T
    chord=move(outer,tip-c)+c-b
    dy=across-knuckle[:,1]-a[1]
    dz=depth-knuckle[:,2]-a[2]
    target=xyz(np.sqrt(dot(chord,chord)-dy*dy-dz*dz),dy,dz)
    inner=T(cmc)@_basis(target)@X(twist)@T(_basis(chord))
    far=ramp((q-c)@unit(tip-c),-8.,8.)
    near=ramp((q-b)@unit(c-b),-26.,27.)
    p=_blend_rotate(outer,q-c,web*far)+c
    p=_blend_rotate(inner,p-b,web*near)+b
    return _blend_rotate(cmc,p-a,web)+a-q


def _digit(q,mark,across,depth,bend,delay):
    a,b,c,tip=mark
    t=q[:,0]
    # Curl at the last joint first. This lets each preceding phalanx
    # carry the one beyond it, including at the reversal in the air.
    ip=Y(-.56*delay)
    pip=Y(-bend)
    xy=_blend_rotate(ip,q-c,ramp(t,c[0]-6.,c[0]+7.))+c
    xy=_blend_rotate(pip,xy-b,ramp(t,b[0]-8.,b[0]+9.))+b
    chord=move(pip,move(ip,tip-c)+c-b)+b-a
    dy=across-a[1]
    dz=depth-a[2]
    target=xyz(np.sqrt(dot(chord,chord)-dy*dy-dz*dz),dy,dz)
    align=_basis(target)@T(_basis(chord))
    return _blend_rotate(align,xy-a,ramp(t,a[0]-14.,a[0]+14.))+a-q


def _shape(f,q,side):
    """Articulate the hand in its own rest plane. All distances in mm."""
    t,y,z=q.T
    arch,turn,lead,tail=path(f,PRESSURE[side])
    if side>0:
        # Flatten the wet hand as it sweeps past the left thigh. Start
        # the roll low in the palm. Leave the carpus and forearm alone.
        sweep=C.arc(f,495.,499.,500.2,503.5)
        turn+=5.9*sweep
        arch-=1.65*sweep
    web=ramp(.71*z-.70*y-.32*(t-53.),11.,66.)*ramp(t,6.,41.)*ramp(t,145.,111.)
    result=np.zeros((len(f),len(q),3))
    sel=web>0.
    result[:,sel]=_thumb(f,q[sel],side,web[sel])
    # The four web spaces end at different distances from the wrist.
    # Let skin between the first knuckles blend, then separate fully.
    width=6.-5.25*ramp(t,94.,118.)
    m=ramp(y,-33.-width,-33.+width)
    line=-7.1+.65*ramp(t,120.,144.)
    r=ramp(y,line-width,line+width)
    line=17.+4.*ramp(t,111.,147.)
    h=ramp(y,line-width,line+width)
    groups=(1.-m,m-r,r-h,h)
    values=path(f,FINGERS[side])
    fan=values[4]
    spread=(-38.-7.8*fan+lead,-16.5-.8*fan,
            7.+2.5*fan,26.8+5.1*fan+tail)
    for i,mask in enumerate(groups):
        lag=(0.,.35,.70,1.05)[i]
        depth=values[i]
        across=spread[i]
        bend=path(f-lag,FINGERS[side])[5]
        delay=path(f-lag-.62,FINGERS[side])[5]
        scale=(.78,1.,1.12,1.22)[i]
        use=(mask>0.)&(t>DIGITS[i,0,0]-15.)&(web<1.)
        d=_digit(q[use],DIGITS[i],across,depth,bend*scale,delay*scale)
        result[:,use]+=d*(mask[use]*(1.-web[use]))[None,:,None]
    # Curve the transverse arch under load, principally on the ulnar
    # side. Keep the carpus fixed to the original forearm.
    across=np.clip((y+8.)/39.,-1.,1.)*(1.-web)
    angle=np.deg2rad((turn[:,None]+arch[:,None]*across)*ramp(t,7.,88.))
    co=np.cos(angle)
    si=np.sin(angle)
    u=result[:,:,1]+y+8.
    h=result[:,:,2]+z+4.
    result[:,:,1]+=u*(co-1.)-h*si
    result[:,:,2]+=u*si+h*(co-1.)
    if side>0 and np.any(sweep>0.):
        use=t>6.
        ix=np.ix_(sweep>0.,use)
        pivot=np.array([9.,-7.,-4.])
        rel=q[use]-pivot
        result[ix]=_blend_rotate(Y(7.7*sweep[sweep>0.]),result[ix]+rel,
                                 ramp(t[use],6.,62.))-rel
    return result


# Keep the revision separate from the original performance. Set Position
# receives only the difference, immediately before the existing armature.
SAMPLE_RATE=4
SERIES='Catch and release'
INDEX=SERIES+' • hand vertex'
PARTS=((C.BODY,'hands','CORNER'),(C.DETAIL,'droplets','FACE'))


def _motion(obj,side,frames,ids):
    """Displacement already present from the earlier hand controls."""
    hand='L' if side>0 else 'R'
    labels={name+' '+hand:'Catch • '+name for name in ('Thumb','Finger spread','Reach')}
    key='Flexion '+hand+' 54'
    labels[key]=key
    delta=np.zeros((len(frames),len(ids),3))
    values=np.empty((len(obj.data.vertices),3),'f')
    for mod in obj.modifiers:
        if mod.type=='ARMATURE':
            break
        if mod.type!='NODES':
            continue
        group=mod.node_group
        for node in group.nodes:
            if node.type!='VALUE' or node.label not in labels:
                continue
            attr=labels.pop(node.label)
            if attr not in obj.data.attributes:
                # Some detail meshes have no beads on the four fingers.
                assert attr=='Catch • Finger spread' and obj.name==C.DETAIL
                continue
            ch=node.outputs[0].path_from_id('default_value')
            curve=group.animation_data.action.fcurves.find(ch)
            weights=np.array([curve.evaluate(float(f)) for f in frames])
            obj.data.attributes[attr].data.foreach_get('vector',values.ravel())
            delta+=weights[:,None,None]*values[ids]
    assert not labels
    return delta


def _indices(obj,kind):
    me=obj.data
    if kind=='edges':
        elements=me.edges
        arity=2
    else:
        me.calc_loop_triangles()
        elements=me.loop_triangles
        arity=3
    result=np.empty((len(elements),arity),'i')
    elements.foreach_get('vertices',result.ravel())
    return result


def _components(edges,mask):
    """Find intact beads of water, each a small connected surface."""
    adjacent={}
    for a,b in edges[mask[edges].all(1)].tolist():
        adjacent.setdefault(a,[]).append(b)
        adjacent.setdefault(b,[]).append(a)
    while adjacent:
        seed=next(iter(adjacent))
        found=[]
        stack=[seed]
        while stack:
            p=stack.pop()
            if p in adjacent:
                found.append(p)
                stack.extend(adjacent.pop(p))
        yield np.array(sorted(found))


def _frame(a,b,c):
    x=unit(b-a)
    z=unit(np.cross(x,c-a))
    return np.stack((x,np.cross(z,x),z),axis=-1)


def _wrist(obj,frames,j):
    # Hand and forearm share the same pivot. In forearm space the dual
    # quaternion blend reduces to a normalized blend against the identity.
    rig=obj.parent
    bone=rig.pose.bones[P.BONES[j]]
    key=bone.path_from_id('rotation_quaternion')
    curves=rig.animation_data.action.fcurves
    values=[curves.find(key,index=i) for i in range(4)]
    q=unit(np.array([[curve.evaluate(float(f)) for curve in values] for f in frames]))
    q[:,1:]=q[:,1:]@np.array(bone.bone.matrix_local.to_3x3()).T
    q*=np.where(q[:,:1]<0.,-1.,1.)
    def rotate(mesh,ids):
        index=mesh.vertex_groups[P.BONES[j]].index
        weights=np.array([sum(g.weight for g in mesh.data.vertices[i].groups
                              if g.group==index) for i in ids])
        mixed=q[:,None,:]*weights[None,:,None]
        mixed[:,:,0]+=1.-weights
        return P._rotation(mixed)
    return rotate


def _carry(body,detail,root,rotate,ids,v,polys,posed,beads,clusters):
    """Transport each droplet with its own local skin triangle."""
    from mathutils.bvhtree import BVHTree
    surface=BVHTree.FromPolygons(v.tolist(),polys.tolist(),all_triangles=True)
    centers=np.array([beads[g].mean(0) for g in clusters])
    nearest=[surface.find_nearest(p) for p in centers]
    assert max(hit[3] for hit in nearest)<.001
    contact=np.array([hit[0][:] for hit in nearest])
    tri=polys[[hit[2] for hit in nearest]]
    a,b,c=np.moveaxis(v[tri],1,0)
    rest=_frame(a,b,c)
    # Barycentric anchors follow the stretching skin. Keep each bead's
    # profile round by rotating its vertices as a unit about its anchor.
    normal=np.cross(b-a,c-a)
    inv=normal/dot(normal,normal)[:,None]
    u=dot(np.cross(contact-a,c-a),inv)
    w=dot(np.cross(b-a,contact-a),inv)
    weights=xyz(1.-u-w,u,w)
    # At the wrist the skin and beads have different armature weights.
    # Follow the posed triangle, then undo the bead's own skin transform.
    skin=rotate(body,ids[tri.ravel()])
    moved=move(skin,posed[:,tri.ravel()]-root).reshape(len(posed),len(tri),3,3)
    inverse=T(rotate(detail,[g[0] for g in clusters]))
    rotation=inverse@_frame(*np.moveaxis(moved,2,0))
    pin=root+move(inverse,np.sum(moved*weights[None,:,:,None],axis=2))
    return np.concatenate([
        pin[:,k,None,:]+((beads[g]-contact[k])@rest[k])@T(rotation[:,k])
        for k,g in enumerate(clusters)],axis=1)


def _samples(body,detail):
    """Build the bind-space quarter frames without advancing the scene."""
    frames=FIRST+np.arange(1+int((LAST-FIRST)*SAMPLE_RATE))/SAMPLE_RATE
    v,beads=map(P._coords,(body,detail))
    tris=_indices(body,'triangles')
    edges=_indices(detail,'edges')
    result=[[],[]]
    for side,j in ((1,9),(-1,16)):
        gain=C.arc(frames,*BOUNDS[side])[:,None,None]
        root=np.array(body.parent.data.bones[P.BONES[j]].head_local)
        axes=C.PALM[side]
        depth=(v-root)@axes[:,0]
        ids=np.flatnonzero((side*v[:,0]>.431)&(depth>-.025))
        q=(v[ids]-root)@axes*1000.
        assert np.max(abs(q[:,1:]))<110. and 195.<q[:,0].max()<215.
        # The original thumb, extension and spread remain at the wrist.
        # Replace them gradually across the heel of the hand.
        old=_motion(body,side,frames,ids)
        target=_shape(frames,q,side)@axes.T*.001
        change=target-old*ramp(q[:,0],6.,49.)[None,:,None]
        use=q[:,0]>6.
        assert not np.any(change[:,~use])
        result[0].append((ids[use],change[:,use]*gain))

        along=(beads-root)@axes[:,0]
        mask=(side*beads[:,0]>.431)&(along>-.025)
        clusters=[g for g in _components(edges,mask) if along[g].max()>.006]
        ix=np.concatenate(clusters)
        remap=np.full(len(v),-1,'i')
        remap[ids]=np.arange(len(ids))
        poly=remap[tris]
        target=_carry(body,detail,root,_wrist(body,frames,j),ids,v[ids],
                      poly[(poly>=0).all(1)],v[ids]+old+change*gain,beads,clusters)
        change=target-beads[ix]-_motion(detail,side,frames,ix)
        contact=C.arc(frames,FIRST,433.,503.75,LAST)[:,None,None]
        result[1].append((ix,change*contact))
    return [(np.concatenate([i for i,x in part]),
             np.concatenate([x for i,x in part],axis=1).astype('f')) for part in result]


def _name(part):
    return SERIES+' • '+part


def _size(me,domain):
    return len(me.loops if domain=='CORNER' else me.polygons)


def _page(part,k):
    return _name(part)+' %02d'%(k+1)


def _store(obj,part,domain,ids,offsets):
    """Pack adjacent instants together. Each page shares its last
    instant with the next page so shutter samples can cross the seam.
    """
    me=obj.data
    size=_size(me,domain)
    stride=size//len(ids)-1
    assert stride>0 and len(ids)==len(np.unique(ids))
    rows=np.full(len(me.vertices),-1,'i')
    rows[ids]=np.arange(len(ids))
    assert INDEX not in me.attributes
    slot=me.attributes.new(INDEX,'INT','POINT')
    slot.data.foreach_set('value',rows)
    fields=[]
    for k,start in enumerate(range(0,len(offsets)-1,stride)):
        key=_page(part,k)
        attr=me.attributes.new(key,'FLOAT_VECTOR',domain)
        assert attr.name==key
        field=np.zeros((size,3),'f')
        section=offsets[start:start+stride+1].reshape(-1,3)
        field[:len(section)]=section
        attr.data.foreach_set('vector',field.ravel())
        fields.append(key)
    me.update()
    return fields,stride


def _play(part,domain,count,fields,stride):
    """Look up the two neighboring samples and interpolate in bind space."""
    t=P._geo(_name(part))
    node=lambda kind,x,y,label=None:P._node(t,kind,(x,y),label)
    calc=lambda x,y,op,*args:P._math(t,(x,y),op,*args)
    geometry=node('NodeGroupInput',-975,920).outputs[0]
    frame=node('GeometryNodeInputSceneTime',-1970,980).outputs['Frame']
    start=calc(-1720,1230,'GREATER_THAN',frame,FIRST)
    end=calc(-1720,1020,'LESS_THAN',frame,LAST)
    active=calc(-1480,1170,'MULTIPLY',start,end)

    delta=calc(-1720,750,'SUBTRACT',frame,FIRST)
    tick=calc(-1490,740,'MULTIPLY',delta,float(SAMPLE_RATE))
    slot=node('GeometryNodeInputNamedAttribute',-938,280,'Hand and bead vertices')
    slot.data_type='INT'
    slot.inputs['Name'].default_value=INDEX
    row=slot.outputs['Attribute']
    selection=calc(-673,300,'GREATER_THAN',row,-.5)
    if len(fields)>1:
        page=calc(-1260,716,'DIVIDE',tick,float(stride))
        page=calc(-1030,711,'FLOOR',page)
        base=calc(-807,700,'MULTIPLY',page,float(stride))
        tick=calc(-585,700,'SUBTRACT',tick,base)
        choose=node('GeometryNodeIndexSwitch',-610,-203,'Motion across the stroke')
        choose.data_type='VECTOR'
        while len(choose.index_switch_items)<len(fields):
            choose.index_switch_items.new()
        P._wire(t,choose,'Index',page)
        for i,key in enumerate(fields):
            values=P._named(t,(-980,-142-180*i),key)
            P._wire(t,choose,i+1,values)
        field=choose.outputs[0]
    else:
        field=P._named(t,(-611,-221),fields[0])

    n=calc(-342,695,'FLOOR',tick)
    fraction=calc(-116,703,'SUBTRACT',tick,n)
    offset=calc(-340,457,'MULTIPLY',n,float(count))
    first=calc(-111,407,'ADD',row,offset)
    second=calc(128,50,'ADD',first,float(count))

    def read(index,y,label):
        sample=node('GeometryNodeSampleIndex',382,y,label)
        sample.data_type='FLOAT_VECTOR'
        sample.domain=domain
        P._wire(t,sample,'Geometry',geometry)
        P._wire(t,sample,'Index',index)
        P._wire(t,sample,'Value',field)
        return sample.outputs['Value']
    before=read(first,544,'Quarter frame')
    after=read(second,213,'Following quarter frame')
    blend=node('ShaderNodeMix',648,583,'Shutter interpolation')
    blend.data_type='VECTOR'
    for socket,value in ((0,fraction),(4,before),(5,after)):
        P._wire(t,blend,socket,value)
    position=node('GeometryNodeSetPosition',889,704,'Before armature deformation')
    P._wire(t,position,'Geometry',geometry)
    P._wire(t,position,'Selection',selection)
    P._wire(t,position,'Offset',blend.outputs[1])
    switch=node('GeometryNodeSwitch',1121,920,'Only during the catch and recovery')
    switch.input_type='GEOMETRY'
    P._wire(t,switch,'Switch',active)
    P._wire(t,switch,'False',geometry)
    P._wire(t,switch,'True',position.outputs[0])
    P._wire(t,node('NodeGroupOutput',1360,913),0,switch.outputs[0])
    assert all(link.is_valid for link in t.links)
    return t


def verify(sc):
    """Check the two independent modifiers and their packed sample ranges."""
    result={}
    for name,part,domain in PARTS:
        obj=sc.objects[name]
        me=obj.data
        mod=obj.modifiers[_name(part)]
        stack=list(obj.modifiers)
        assert mod.show_viewport and mod.show_render
        assert stack[stack.index(mod)+1].type=='ARMATURE'
        t=mod.node_group
        assert t.users==1 and all(link.is_valid for link in t.links)
        slots=me.attributes[INDEX]
        assert slots.domain=='POINT' and slots.data_type=='INT'
        rows=np.empty(len(me.vertices),'i')
        slots.data.foreach_get('value',rows)
        ids=np.flatnonzero(rows>=0)
        assert np.array_equal(np.sort(rows[ids]),np.arange(len(ids)))
        assert (abs(P._coords(obj)[ids,0])>.431).all()
        controls={n.operation:n.inputs[1].default_value for n in t.nodes
                  if n.type=='MATH' and n.operation in ('GREATER_THAN','LESS_THAN')
                  and n.inputs[1].default_value>1.}
        assert controls=={'GREATER_THAN':FIRST,'LESS_THAN':LAST}
        switch,=[n for n in t.nodes if n.bl_idname=='GeometryNodeSwitch']
        assert switch.inputs['False'].links[0].from_node.type=='GROUP_INPUT'
        assert switch.inputs['True'].links[0].from_node.bl_idname=='GeometryNodeSetPosition'
        readers=[n for n in t.nodes if n.bl_idname=='GeometryNodeSampleIndex']
        assert len(readers)==2 and all(n.domain==domain for n in readers)
        size=_size(me,domain)
        stride=size//len(ids)-1
        steps=int((LAST-FIRST)*SAMPLE_RATE)
        cache=np.empty((size,3),'f')
        prev=0.
        peak=breakout=0.
        for k,start in enumerate(range(0,steps,stride)):
            attr=me.attributes[_page(part,k)]
            assert attr.domain==domain and attr.data_type=='FLOAT_VECTOR'
            attr.data.foreach_get('vector',cache.ravel())
            assert np.isfinite(cache).all() and np.all(cache[:len(ids)]==prev)
            hi=min(stride,steps-start)*len(ids)
            prev=cache[hi:hi+len(ids)].copy()
            magnitude=length(cache)
            peak=max(peak,magnitude.max())
            # Distinguish the visible stroke from the later brush
            # past the thigh, where the thumb has farther to travel.
            n=min(stride,int((490.-FIRST)*SAMPLE_RATE)-start)+1
            if n>0:
                breakout=max(breakout,magnitude[:n*len(ids)].max())
        assert np.all(prev==0.) and .005<breakout<.025 and peak<.075
        result[part]=dict(points=len(ids),frames=steps+1,first=FIRST,last=LAST,
                          through_490_mm=round(float(breakout)*1000.,3),
                          peak_mm=round(float(peak)*1000.,3))
    return result


def apply(sc):
    """Install the stroke once on the original, individually skinned meshes."""
    objects=[sc.objects[name] for name,_,_ in PARTS]
    if any(_name(part) in sc.objects[name].modifiers for name,part,_ in PARTS):
        return verify(sc)
    assert objects[0].parent==objects[1].parent
    assert all(o.data.users==1 and INDEX not in o.data.attributes for o in objects)
    samples=_samples(*objects)
    for obj,(_,part,domain),(ids,offsets) in zip(objects,PARTS,samples):
        fields,stride=_store(obj,part,domain,ids,offsets)
        P._before_rig(obj,_play(part,domain,len(ids),fields,stride))
    return verify(sc)
