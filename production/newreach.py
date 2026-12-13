"""A short left catch, an easy breath to the right and a longer recovery.

The original animation is kept at both ends. Wrist, elbow and toe positions
are measured from the new rig and sampled directly for the water calculation.
"""
from pathlib import Path
import numpy as np
from slowpull import xyz, unit, inverse, move, matrix, quaternion, X,Y,Z, line, blend, PARENTS
from toboggan import _BONES, _rows, _ease, _through
BODY='overarm  ·  252'
CUT=(145.,214.)
BASE=Path(__file__).resolve().parent/'salute'
def source(rig,start=145.,stop=214.):
    f=np.arange(start,stop+.01,.25)
    g={}
    for c in rig.animation_data.action.fcurves:g.setdefault(c.data_path,[]).append(c)
    knots=_rows(g['location'][0])[:,0]
    f=np.unique(np.r_[f,knots[(knots>start)&(knots<stop)]])
    q=[rig.pose.bones[k] for k in _BONES]
    sk=np.array([[p.bone.head_local[:],p.bone.tail_local[:]] for p in q])
    axes=np.array([np.array(p.bone.matrix_local.to_3x3()) for p in q])
    paths=['location','rotation_quaternion']+[b.path_from_id('rotation_quaternion') for b in q]
    def grid(key):
        if key not in g:
            return np.broadcast_to(np.asarray(q[paths.index(key)-2].rotation_quaternion),(len(f),4)).copy()
        a=sorted(g[key],key=lambda c:c.array_index)
        assert not any(c.modifiers for c in a)
        assert all(c.keyframe_points[0].interpolation=='LINEAR' for c in a)
        return np.array([[c.evaluate(float(t)) for c in a] for t in f])
    pos,root=map(grid,paths[:2])
    raw=np.stack([grid(key) for key in paths[2:]],axis=1)
    rot=raw.copy()
    rot[:,:,1:]=np.einsum('taj,akj->tak',raw[:,:,1:],axes)
    return dict(f=f,sk=sk,pos=pos,root=root,rot=rot),g,axes,paths,raw

def marks(sk,pos,root,rot):
    world=matrix(rot)
    ori=np.zeros_like(world[...,0]);ori[:,0]=pos
    world[:,0]=matrix(root)@world[:,0]
    for j in range(1,len(sk)):
        par=PARENTS[j]
        ori[:,j]=ori[:,par]+move(world[:,par],sk[j,0]-sk[par,0])
        world[:,j]=world[:,par]@world[:,j]
    def pt(j,x):
        return ori[:,j]+move(world[:,j],x)
    def end(j,scale):
        return pt(j,scale*(sk[j,1]-sk[j,0]))
    scale=sk[5,0,2]/.632
    touch=np.stack([pos,pt(3,[0.,-.066,.089]),pt(5,np.array([0.,-.124,.013])*scale),
        ori[:,7],ori[:,14],ori[:,8],ori[:,15],end(9,.99),end(16,.99),
        ori[:,11],ori[:,18],end(12,1.02),end(19,1.02)],axis=1)
    return touch,ori,world

def retime(f,q,h):
    a=np.asarray(h)
    assert np.all(np.diff(a)>.0) and a.min()>=f[0] and a.max()<=f[-1]
    ii=np.clip(np.searchsorted(f,h)-1,0,len(f)-2)
    u=((h-f[ii])/(f[ii+1]-f[ii])).reshape(-1,*[1]*(q.ndim-1))
    return q[ii]+u*(q[ii+1]-q[ii])

def swing(axis,degrees):
    """Axis-angle rotation, supplied in the swimmer's current local basis."""
    a=np.deg2rad(degrees/2.)
    return matrix(np.c_[np.cos(a),unit(axis)*np.sin(a)[:,None]])

def movement(f,sk,pos,root,rot):
    gate=line(f,145.,151.,207.,214.)
    # Hold the first catch briefly. The kick brings the right arm through
    # early. On the next reach he takes longer to put the left hand in.
    def curve(*rows):
        return _through(f,[(145.,0.),*rows,(214.,0.)])[0]
    advance=curve((151.,.16),(157.,-.78),(162.,.24),(171.,1.51),
                  (178.,1.03),(187.,-1.68),(194.,-2.41),(203.,.05),(208.,.75))
    armLead=curve((151.,.35),(158.,-.16),(165.,.48),(174.,-.27),
                  (184.,-.45),(189.,.17),(196.,.65),(203.,-.24),(209.,.18))
    r=retime(f,root,f+advance*.797)
    q=retime(f,rot,f+advance*.747)
    # Both arms and the scissor kick follow distinct curves. Preserve the
    # entire length of every bone, including the short metacarpals.
    for left,s in ((6,1.),(13,-1.)):
        a=advance+s*armLead
        q[:,left:left+4]=retime(f,rot[:,left:left+4],f+a)
        foot=left+4
        kick=curve((152.,.68),(166.,-1.31),(175.,.8),(180.,1.56),(190.,.32),(201.,-1.39),(207.,-.23))
        q[:,foot:foot+3]=retime(f,rot[:,foot:foot+3],f+kick+(s*.78)*armLead)
    # Speed variation is strongest during the propulsive sweep. Preserve
    # average progress down the lane and the position at the cut.
    y=curve((151.,.015),(162.,-.025),(170.,-.033),(181.,.075),(191.,.031),(200.,-.017))
    x=curve((153.,-.008),(168.,.048),(177.,.064),(187.,.017),(197.,-.04),(204.,-.013))
    drift=retime(f,pos,f+advance*.79)
    p=pos.copy()
    p[:,0]=drift[:,0]+x
    p[:,1]+=y
    p[:,2]=drift[:,2]
    roll=curve((152.,-1.),(157.,2.),(163.,-2.),(168.,-8.83),(173.,-5.1),(180.,2.),
               (189.,6.),(194.,8.61),(199.,1.14),(205.,-.34),(210.,.91))
    rock=curve((154.,.31),(159.,-2.2),(168.,1.21),(179.,-1.17),(187.,-2.34),(195.,1.23),(203.,-.52))
    r=blend(r,Y(roll)@matrix(r)@X(rock),gate)
    arm1=curve((151.,-.91),(164.,2.),(170.,-5.),(179.,3.),(193.,7.4),(200.,1.),(206.,-.84))
    # The smaller waves of torsion reach the ribs after the hips.
    for j,frac in ((1,.19),(2,.37),(3,.44)):
        q[:,j]=blend(q[:,j],matrix(q[:,j])@Z(frac*arm1),gate)
    breath=line(f,155.,164.,170.,180.)
    dip=line(f,179.,189.,198.,207.)
    # One breath towards the open water then rotate down to watch the catch.
    yaw=curve((153.,6.),(158.,-5.),(165.,-53.),(170.,-57.4),(176.,-19.),(180.,2.2),(188.,-4.6),(195.,7.03),(201.,-3.),(207.,3.1))
    lift=curve((154.,1.3),(158.,-5.),(167.,4.5),(173.,2.),(180.,-5.2),(187.,-21.),(194.,-28.9),(200.,-15.7),(205.,-3.),(209.,.27))
    for j,frac in ((4,.45),(5,.55)):
        q[:,j]=blend(q[:,j],Z(frac*yaw)@matrix(q[:,j])@X(-frac*lift),gate)
    for j in (23,24):
        eyes=np.interp(f+.93,f,yaw)-yaw
        q[:,j]=blend(q[:,j],matrix(q[:,j])@Z(eyes*.86)@X(4.6*dip),gate)
    q[:,20]=blend(q[:,20],X(5.15*breath+1.6*line(f,149.,150.,151.,155.)),gate)
    for j,amount in ((21,24.7),(22,-8.9)):
        lids=.43*line(f,156.,159.,160.,164.)+.86*line(f,187.,192.,199.,206.)
        q[:,j]=blend(q[:,j],X(amount*lids),gate)
    # Steer the elbow about the shoulder-to-wrist axis, keep the hand's
    # direction separate so that the outside thumb does not lead the entry.
    def humerus(j,angle,raise_,wide,soft,turn):
        b=matrix(q)
        fore=move(b[:,j+1],sk[j+2,0]-sk[j+1,0])
        span=move(b[:,j],fore+sk[j+1,0]-sk[j,0])
        shift=swing(span,angle)
        palm=b[:,j+2]
        before=b[:,j]@b[:,j+1]@palm
        b[:,j]=shift@b[:,j]
        per=inverse(b[:,j]@b[:,j+1])@before
        b[:,j+2]=per@X(soft)@Z(turn)
        # Additional rotations in world-space vary the crown, recovery height
        # and width of the catch, including where the hand meets the wave.
        joint=marks(sk,p,r,q)[2][:,j-1]
        b[:,j]=inverse(joint)@Z(wide)@X(raise_)@joint@b[:,j]
        for a in (j,j+2):q[:,a]=blend(q[:,a],b[:,a],gate)
    right=line(f,155.,162.,168.,177.)
    early=line(f,146.,149.,152.,157.)
    late=line(f,178.,189.,195.,203.)
    humerus(7,-3.*early+16.7*late,-4.*early+6.5*late,-1.*early+4.81*late,
            -3.5*early-10.8*late,3.2*early-6.7*late)
    humerus(14,-8.34*right,3.7*right,-4.15*right,7.4*right,6.3*right)
    # Left instep stays deeper. Brief right heel break at the crest.
    tuck=line(f,165.,173.,178.,188.)
    for j,side in ((10,1.),(17,-1.)):
        q[:,j]=blend(q[:,j],matrix(q[:,j])@X((1.20*side+1.69)*tuck)@Y(2.4*side*tuck),gate)
        q[:,j+1]=blend(q[:,j+1],matrix(q[:,j+1])@X((-.4+1.5*side)*tuck),gate)
        q[:,j+2]=blend(q[:,j+2],matrix(q[:,j+2])@X((3.82+1.71*side)*tuck),gate)
    # Match the mean displacement at the sternum and leave a small dip after
    # the entry. Breathing and yaw remain free at the mouth.
    chest=marks(sk,drift,retime(f,root,f+advance*.79),retime(f,rot,f+advance*.79))[0][:,1]
    new=marks(sk,p,r,q)[0][:,1]
    p[:,2]+=(chest[:,2]-new[:,2]+.017*breath-.013*dip-.011*line(f,152.,155.,157.,161.))*gate
    return p,r,q
def replace(c,f,v):
    import bpy
    old=_rows(c)
    assert not c.modifiers and abs(c.evaluate(float(f[0]))-v[0])<1.e-6 and abs(c.evaluate(float(f[-1]))-v[-1])<1.e-6
    rows=np.r_[old[old[:,0]<f[0]],np.c_[f,v],old[old[:,0]>f[-1]]].astype('f')
    assert np.isfinite(rows).all() and np.diff(rows[:,0]).min()>.000001
    pts=c.keyframe_points;pts.clear();pts.add(len(rows))
    pts.foreach_set('co',rows.ravel())
    mode=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    pts.foreach_set('interpolation',np.full(len(rows),mode,'i'))
    c.update()
    assert len(c.keyframe_points)==len(rows)
def portrait(body,f,q):
    n=body.modifiers.get('Portrait modeling')
    if n is None:return 0
    graph=n.node_group
    action=graph.animation_data.action
    assert action.users==1
    curves={v.label:action.fcurves.find(v.outputs[0].path_from_id('default_value')) for v in graph.nodes if v.bl_idname=='ShaderNodeValue'}
    jaw=matrix(q[:,20])
    lids=matrix(q[:,21])
    part=_ease(np.degrees(np.arctan2(jaw[:,2,1],jaw[:,2,2])),.4,6.9)
    lag=np.interp(f-.86,f,part)
    eye=matrix(q[:,23])
    shapes={'Diction':.73*part+.27*lag,'Lip round':.6*lag+.33*(lag-part),
       'Eyelids':-np.clip(eye[:,2,1]*5.7,-1.,1.)*(1.-_ease(lids[:,2,1],0.,.42))}
    for label,target in shapes.items():
        c=curves[label]
        current=np.array([c.evaluate(float(t)) for t in f])
        v=current+(target-current)*line(f,145.,155.,201.,214.)
        replace(c,f,v)
    action.update_tag();graph.update_tag()
    return len(shapes)
def apply(sc):
    body=sc.objects[BODY];rig=body.parent
    assert rig.rotation_mode=='QUATERNION'
    assert rig.animation_data.action.users==1
    assert 'New breath' not in rig
    data,g,axes,paths,raw=source(rig)
    with np.load(BASE/'poses.npz') as d:
        for k,x in data.items():
            assert np.allclose(x,d[k],atol=.000001,rtol=.000003),(k,np.max(abs(x-d[k])))
    f=data['f']
    p,r,q=movement(**data)
    def write(path,a,b):
        if np.max(abs(b-a))<1.e-8:return 0
        assert np.max(abs(a[[0,-1]]-b[[0,-1]]))<1.e-7
        if b.shape[-1]==4:assert np.min(np.sum(b[:-1]*b[1:],axis=-1))>.875,(path,np.min(np.sum(b[:-1]*b[1:],axis=-1)))
        for c in g[path]:replace(c,f,b[:,c.array_index])
        return len(g[path])
    n=write(paths[0],data['pos'],p)+write(paths[1],data['root'],r)
    for j,path in enumerate(paths[2:]):
        d=q[:,j]-data['rot'][:,j]
        d[:,1:]=d[:,1:]@axes[j]
        n+=write(path,raw[:,j],raw[:,j]+d)
    face=portrait(body,f,q)
    rig['New breath']='He breathes on the right, then lowers his head for a longer left catch.'
    rig.animation_data.action.update_tag();rig.update_tag()
    return n,face,len(f)
def verify(sc):
    rig=sc.objects[BODY].parent
    assert 'New breath' in rig
    a=source(rig)[0]
    with np.load(BASE/'poses.npz') as d:
        after=movement(**d)
        assert np.max(abs(a['f']-d['f']))<.00001
        err=max(float(np.max(abs(q-a[k]))) for k,q in zip(('pos','root','rot'),after))
    assert err<.000009,err
    touch=marks(a['sk'],a['pos'],a['root'],a['rot'])[0]
    surface=touch[:,2,2]
    assert surface.min()<-.025 and surface.max()>.080
    return {'max_error':err,'mouth':tuple(np.around([surface.min(),surface.max()],3).tolist())}
