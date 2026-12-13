"""A bather sideways on to the slide. Two other gestures on the same deck.

All measurements are in the performer's own axes – left, back and up.
The new hand, forearm and jersey controls are attached before skinning.
"""
from pathlib import Path
import numpy as np
from perch import (_x as X,_y as Y,_z as Z,_mv as move,
  _norm as length,_dot as dot,_unit as unit,_transpose as T,_xyz as xyz,
  _rotation as matrix,_basis as basis,_arc as arc,_ramp as ramp)
from toboggan import _through as path
import perch as P
import footboard as B
import shorecrowd as D
from frontwatch import _delta,_brace,_axes,_torso,_anchor
from firstranks import _hand_data
ACTORS={481:'Sun • at_rest  ·  481',502:'Sun • speak  ·  502',602:'Planks • speak  ·  602'}
LABEL='Glances across the water • '
SPAN=(145.,214.)
HOME=Path(__file__).resolve().parent/'sideglance'
def sample(sc,k):
    a=sc.objects[ACTORS[k]]
    g=a.parent
    ts=[P._keys(c)[:,0] for c in g.animation_data.action.fcurves]
    f=np.unique(np.concatenate([np.arange(145.,214.01,.25)]+[t[(t>145)&(t<214)] for t in ts]))
    p=B._sample(a,k,f)
    p._loc=p.loc.copy()
    p.gain=arc(f,145.,153.,206.,214.)
    p.shift=p.loc*0.;p.socket={}
    v,w=_hand_data(a,True)
    p.palms=_axes(p,v,w)
    p.body=a
    p.v,p.w=v,w
    return p
def squeeze(p,marks,face,slow,blink):
    _torso(p,marks)
    f=p.f
    for j,frac in ((4,.46),(5,.54)):
        a,b,c=path(f-(.72 if j==4 else .0),face)
        _delta(p,j,Z(a*frac)@X(-b*frac)@Y(c*frac),p.gain)
    for j in (23,24):
        a,b=path(f,slow)
        _delta(p,j,Z(a)@X(-b),p.gain)
    for j,scale in ((21,24.7),(22,-8.9)):
        a,b,c,d=blink
        _delta(p,j,X(arc(f,a,b,c,d)*scale),p.gain)

def hand_frame(long,inward):
    forward=unit(long)
    across=unit(np.cross(inward,forward))
    return np.stack((forward,across,np.cross(forward,across)),axis=-1)

def place(p,s,wrist,long,normal,pole,envelope):
    # Follow the elbow toward the wrist. The palm rolls away from the other
    # fingers rather than bending backward when the hand is lifted.
    j=7 if s>0 else 14
    hand=hand_frame(long,normal)@p.palms[s].T
    _brace(p,s,wrist,hand,pole=pole,w=envelope)

def ear(p):
    f=p.f
    squeeze(p,[(146.,0.,0.,0.),(153.,-3.1,1.,-.5),(165.,-6.2,6.75,-2.1),
       (172.,-4.,8.2,-4.52),(178.,-2.,7.,-1.),(188.,-1.42,3.4,.83),
       (196.,5.3,-.1,.8),(206.,2.53,1.51,-.3),(212.,0.,0.,0.)],
       [(146.,0.,0.,0.),(152.,-5.,1.8,-1.),(159.,6.,-9.,-5.),(166.,10.,-16.,-12.1),
        (172.,11.,-12.,-15.8),(176.,7.,-14.,-7.),(181.,3.,-8.,-10.),(189.,-4.6,-2.3,.6),
        (196.,16.,-8.,4.),(205.,21.,-6.,3.2),(213.,0.,0.,0.)],
       [(145.,0.,0.),(153.,3.,-4.),(158.,6.,-7.),(168.,1.,-.4),(176.,-5.,1.1),
        (187.,-9.,4.),(192.,11.,-4.3),(203.,3.,-2.),(212.,0.,0.)],
       (162.,164.2,165.8,168.3))
    g=arc(f,145.,148.6,208.,214.)
    # The free arm swings a little behind him, then floats forward for balance.
    a,b,c=path(f,[(149.,.298,-.064,-.014),(157.,.3,-.021,-.012),
      (167.,.314,.021,-.009),(173.,.32,.048,-.002),(187.,.309,-.005,-.015),
      (195.,.29,-.112,.009),(204.,.301,-.145,.013),(211.,.292,-.084,-.006)])
    q,r=p.pose()
    d=xyz(a-.019,b,c-.013)
    place(p,1,d,xyz(-.015,-.08-arc(f,178.,192.,200.,208.)*.3,-.989),
          xyz(-1.+f*0.,.25,.012),xyz(.45+f*0.,.91,-.42),g)
    k=arc(f,149.,166.,178.,196.)
    shrug=arc(f,154.,166.,178.,191.)
    _delta(p,13,Y(10.1*shrug)@Z(-1.4*shrug),g)
    q,r=p.pose()
    # Right hand comes round the front of the chest. The index and middle
    # fingers brush back the short wet hair, starting just in front of the ear.
    edge=arc(f,160.,166.,180.,186.)
    frame=arc(f,157.,166.,179.,189.)
    def key(points):
        return np.stack(path(f,points),axis=1)
    wrist=key([(149.,-.285,-.087,-.02),(151.,-.287,-.152,.008),(155.,-.279,-.276,.111),
          (159.,-.274,-.333,.316),(163.,-.252,-.25,.46),(166.,-.224,-.191,.52),
          (179.,-.258,-.25,.52),(185.,-.299,-.311,.397),(190.,-.229,-.297,.159),
          (196.,-.282,-.135,-.011),(202.,-.278,-.073,-.023),(209.,-.28,-.061,-.009)])
    dx,dy,dz=path(f,[(163.,-.117,-.169,-.017),(166.,-.114,-.126,-.014),
        (171.,-.112,-.113,-.009),(174.,-.1127,-.094,-.001),(179.,-.1156,-.078,-.008),(182.,-.147,-.114,-.016)])
    target=q[:,5]+move(r[:,5],xyz(dx,dy,dz))
    wrist+=edge[:,None]*(target-wrist)
    direction=key([(149.,.03,-.29,-1.),(152.,.152,-.64,-.75),(155.,.20,-1.,.052),
       (160.,.094,-.872,.63),(164.,.26,-.31,.91),(181.,.31,-.18,.9),(186.,.235,-.93,.52),
       (190.,.12,-.94,-.3),(195.,.17,-.58,-.9),(203.,.05,-.27,-1.),(211.,-.01,-.07,-.99)])
    finger=move(r[:,5],xyz(f*0.+.026,.514+.099*arc(f,163.,167.,177.,181.),.81))
    direction+=frame[:,None]*(finger-direction)
    toward=xyz(f*0.+1.,.101,-.043)
    toward+=frame[:,None]*(move(r[:,5],xyz(f*0.+1.,-.05,.016))-toward)
    pole=key([(149.,-.62,.79,-.24),(155.,-.54,.776,-.32),(160.,-.37,.14,-1.12),
         (167.,-.63,-.73,-1.25),(179.,-.42,-.87,-1.14),(185.,-.41,-.193,-.96),
         (193.,-.51,.84,-.49),(203.,-.62,.87,-.22)])
    place(p,-1,wrist,direction,toward,pole,g)
    p.flex={1:[(149.,.47),(160.,.65),(174.,.51),(193.,.94),(204.,.68)],
      -1:[(149.,.57),(156.,.46),(163.,.18),(169.,.33),(174.,.22),(181.,.4),(188.,.59),(196.,.97),(206.,.68)]}
    p.closed=g

def contact(p,v,w):
    # Pressure on the soft wool follows first the little finger and then
    # the heel of the hand. A short ridge rolls up under the white piping.
    pos=v-p.sk[3,0]
    x,y,z=pos.T
    region=ramp(y,-.096,-.161)*ramp(x,-.235,-.151)*ramp(x,.092,.027)
    point=pos-p.loc[0]*0.
    a=point-np.array([-.051,-.188,.053])
    b=point-np.array([-.089,-.199,.015])
    band=np.exp(-np.sum((a/[.074,.062,.075])**2,axis=1))
    rest=np.exp(-np.sum((b/[.082,.05,.061])**2,axis=1))
    # Reject the hands in bind space. Keep any cloth fibres and droplets with the fabric.
    region*=1.-ramp(w[:,[9,16]].sum(1),.15,.48)
    def wave(X,Y,Z):return xyz(X,Y,Z)*region[:,None]
    ridge=band*np.sin(105.*a[:,2]-.97+32.*a[:,0])
    down=wave(.0044*band,.0043*band-.0014*ridge,-.0031*band+.00062*ridge)
    back=wave(.008*rest,.005*rest+.0014*rest*np.sin(98.*b[:,0]+71.*b[:,2]),.0013*rest)
    curl=path(p.f,[(145.,0.),(159.,0.),(163.,.31),(166.,1.),(169.,.57),(176.,.14),(180.,0.),(214.,0.)])[0]
    pad=path(p.f,[(145.,0.),(164.,0.),(169.,.76),(172.,1.),(176.,.78),(183.,0.),(214.,0.)])[0]
    yield 'Edge of the braid',down,curl
    yield 'Across the ribs',back,pad
    x,y,z=((v-p.sk[16,0])@p.palms[-1]).T
    sel=ramp(w[:,16],.52,.88)
    thumb=ramp(-y,.032,.067)*ramp(x,.024,.067)
    bring=xyz(.002*thumb,-.275*(y-.003)*ramp(x,.081,.16)+.01*thumb,.002*thumb)
    yield 'Adjacent fingers',((bring*sel[:,None])@p.palms[-1].T),arc(p.f,146.,158.,184.,208.)

def details(p,objects):
    tree=P._geo(LABEL+str(p.k))
    terms=[]
    for m,ob in enumerate(objects):
        if ob.data.users>1:ob.data=ob.data.copy()
        v,w=_hand_data(ob)
        for h,s in ((9,1),(16,-1)):
            amount=path(p.f,p.flex[s])[0]
            g=p.closed
            for (key,d),wave in zip(D._hand_detail(p,v,w[:,h],p.palms[s],h,s),
                  (g,g*np.minimum(amount,1.),g*np.maximum(0.,amount-1.))):
                if np.max(abs(wave))<.00001:continue
                label='On deck • '+key
                P._attr(ob,label,d)
                if m:continue
                y=310-399*len(terms)
                field=P._named(tree,(-880,y),label)
                u=D._track(tree,label,(-882,y-206),p.f,wave)
                terms.append(P._vec(tree,(-586,y),'SCALE',field,u))
        if p.k==481:
            for label,d,u in contact(p,v,w):
                P._attr(ob,label,d)
                if m:continue
                y=310-399*len(terms)
                field=P._named(tree,(-880,y),label)
                control=D._track(tree,label,(-882,y-206),p.f,u)
                terms.append(P._vec(tree,(-586,y),'SCALE',field,control))
        ob.data.update()
    x=-362
    while len(terms)>1:
        terms=[P._vec(tree,(x,440-337*j),'ADD',a,terms[j+1]) if j+1<len(terms) else a for j,a in enumerate(terms) if j%2==0]
        x+=218
    P._finish_geo(tree,terms[0],x)
    for ob in objects:P._before_rig(ob,tree)
def bake(p):
    action=p.rig.animation_data.action
    assert LABEL not in action
    n=0
    delta=p.q-p.orig
    delta[:,:,1:]=np.einsum('bji,tbj->tbi',p.rest,delta[:,:,1:])
    for j,key in enumerate(p.paths):
        x=delta[:,j]
        if np.max(abs(x))<1.e-7:continue
        assert np.max(abs(x[[0,-1]]))<1.e-6
        x[[0,-1]]=0.
        updated=p.raw[:,j]+x
        dots=dot(unit(updated[1:]),unit(updated[:-1]))
        assert np.min(dots)>.93,(p.k,j,'angular jump',np.min(dots),p.f[np.argmin(dots)])
        for col in range(4):
            c=p.channels[key][col] if key in p.channels else action.fcurves.new(key,index=col)
            old=P._keys(c) if len(c.keyframe_points) else np.empty((0,2))
            data=np.r_[old[old[:,0]<145.],np.c_[p.f,updated[:,col]],old[old[:,0]>214.]]
            D._keys(c,data);n+=1
    action[LABEL]=n;action.update_tag();p.rig.update_tag()
    return n
def rehearse(p,sc):
    if p.k==602:ear(p)
    if p.k==481:jersey(p)
    if p.k==502:talk(p)
    obs=[p.body]
    if p.k==481:obs.append(sc.objects['Sea bathing • 481'])
    details(p,obs)
    return bake(p)

def jersey(p):
    f=p.f
    squeeze(p,[(145.,0.,0.,0.),(152.,3.,1.,-.9),(164.,-5.,3.2,-2.2),(175.,-2.1,1.4,.4),
       (185.,-8.5,.6,3.2),(194.,-4.2,-1.,2.5),(202.,-2.,1.6,-.9),(214.,0.,0.,0.)],
       [(145.,0.,0.,0.),(153.,-1.6,-2.,2.),(159.,-3.1,-13.1,2.6),(163.,-4.,-16.3,1.1),
        (172.,-7.,-2.1,-2.6),(181.,6.8,4.,.7),(190.,4.51,7.4,3.2),(198.,-2.,-4.6,1.2),
        (204.,-2.5,-6.3,1.7),(211.,6.,1.1,-1.9),(214.,0.,0.,0.)],
       [(145.,0.,0.),(151.,-1.,1.),(155.,-3.,-8.6),(162.,-12.,-5.6),
        (168.,-9.9,8.31),(174.,-4.5,1.),(183.,3.7,3.3),(191.,6.,-1.8),
        (199.,2.,-3.6),(207.,6.8,3.1),(214.,0.,0.)],
       (160.3,162.3,163.2,165.9))
    g=p.gain
    # Left wrist moves only by a few centimetres as his weight shifts.
    a,b,c=path(f,[(145.,0.,0.,0.),(155.,.002,-.042,.006),(166.,-.009,-.034,.017),
      (177.,-.004,-.009,.012),(185.,-.01,.041,.003),(194.,.008,.009,-.004),
      (202.,.009,-.055,.021),(210.,.011,-.024,.012),(214.,0.,0.,0.)])
    old=p.oldr[:,9]@p.palms[1]
    place(p,1,p.oldp[:,9]+xyz(a,b,c),
        old[:,:,0]+xyz(.12,-.053+f*0.,0.),old[:,:,2]+xyz(.04,.11+f*0.,.012),xyz(.46+f*0.,1.,.012),g)
    # When he looks down the fingers brush the wool inside the white braid.
    # Release the collar when the movement of the other bather catches his eye.
    grab=arc(f,148.,161.,180.,198.)
    adjust=arc(f,157.,167.,175.,185.)
    _delta(p,13,Y(-2.2*adjust)@Z(4.2*grab),g)
    q,r=p.pose()
    arm=arc(f,149.,161.,180.,197.)
    old=p.oldr[:,16]@p.palms[-1]
    dx,dy,dz=path(f,[(149.,-.184,-.294,-.076),(158.,-.182,-.256,-.034),
                     (164.,-.169,-.239,-.014),(169.,-.145,-.231,-.004),
                     (176.,-.123,-.235,.002),(183.,-.098,-.251,-.031),
                     (192.,-.174,-.321,-.126),(200.,-.241,-.298,-.283)])
    load=path(f,[(145.,0.),(157.,0.),(164.,.0076),(166.,.00766),(168.,.00685),(169.7,.00728),(171.4,.00744),(173.3,.00891),(175.,.00949),(177.,.00908),(178.5,.0084),(180.5,.0033),(182.,.0031),(187.,0.),(214.,0.)])[0]
    pos=q[:,3]+move(r[:,3],xyz(dx,dy+load,dz))
    target=p.oldp[:,16]+arm[:,None]*(pos-p.oldp[:,16])
    x,y,z=path(f,[(148.,.76,-.06,.38),(158.,.69,.103,.63),(165.,.625,.212,.767),
        (171.,.61,.192,.77),(176.,.703,.141,.676),(182.,.768,.116,.56),
        (191.,.686,-.46,-.204),(199.,.34,-.62,-.73)])
    aim=move(r[:,3],xyz(x,y,z))
    inward=move(r[:,3],xyz(.119+f*0.,1.,-.296))
    g2=arc(f,146.,158.,186.,203.)
    # Maintain the orientation inherited from the forearm as he lets go.
    direction=old[:,:,0]+g2[:,None]*(aim-old[:,:,0])
    palm=old[:,:,2]+g2[:,None]*(inward-old[:,:,2])
    phi=arc(f,149.,158.,183.,201.)
    pole=xyz(-.714*phi-.43,.34+.42*(1.-phi),-.23-.86*phi)
    place(p,-1,target,direction,palm,pole,g)
    p.flex={1:[(147.,.63),(159.,.79),(166.,1.03),(176.,.87),(184.,.41),
              (193.,.72),(202.,1.08),(211.,.83)],
           -1:[(151.,.53),(159.,.22),(166.,.25),(170.,.4),(174.,.27),
              (181.,.21),(189.,.82),(197.,1.14),(208.,.84)]}
    p.closed=g
def talk(p):
    f=p.f
    squeeze(p,[(145.,0.,0.,0.),(152.,1.6,2.,.4),(159.,5.,4.,.8),(165.,2.3,2.61,.4),
        (173.,-4.,1.8,-3.5),(182.,-7.4,4.1,-.6),(189.,-3.2,.7,1.1),
        (199.,-.6,-.6,1.),(211.,.7,1.3,0.),(214.,0.,0.,0.)],
        [(145.,0.,0.,0.),(151.,1.,-3.,-1.2),(157.,1.4,-9.,1.5),(163.,-.7,-3.,1.1),
         (169.,-4.1,1.,-.8),(175.,-19.1,-3.31,-2.3),(182.,-26.,-6.3,-4.7),
         (189.,-12.2,-1.61,.1),(198.,3.,3.4,.5),(209.,.5,-1.8,0.),(214.,0.,0.,0.)],
        [(145.,0.,0.),(150.,1.,-4.),(155.,2.,-2.),(164.,2.,-5.),(168.,-8.,-3.2),
         (172.,-12.,1.6),(180.,-4.4,2.7),(185.,6.4,3.1),(201.,1.7,-1.4),(214.,0.,0.)],
        (170.,172.4,173.4,176.3))
    g=p.gain
    # A shorter second beat toward the woman in red.
    mouth=path(f,[(149.,0.),(155.,.5),(160.,2.8),(162.,1.),(166.,3.5),(170.,.8),(177.,.69),
      (180.,4.2),(183.,1.2),(187.,2.77),(189.,3.7),(193.,.3),(198.,.8),(204.,0.)])[0]
    _delta(p,20,X(mouth),g)
    left=arc(f,156.,168.,181.,199.)
    direction=p.oldr[:,9]@p.palms[1]
    target=p.oldp[:,9]+xyz(-.021*left,-.064*left,.013*left)
    aim=direction[:,:,0]+xyz(.044*left,-.167*left,.07*left)
    palm=direction[:,:,2]+xyz(.06*left,.08*left,-.01*left)
    place(p,1,target,aim,palm,xyz(f*0.+.44,.94,-.24),g*arc(f,152.,164.,192.,203.))
    q,r=p.pose()
    def key(rows):return np.stack(path(f,rows),axis=1)
    wrist=key([(149.,-.312,-.087,.01),(156.,-.291,-.135,.034),(161.,-.24,-.226,.097),
       (165.,-.185,-.302,.191),(170.,-.133,-.35,.267),(175.,-.106,-.34,.25),
       (181.,-.16,-.341,.307),(186.,-.201,-.294,.22),(193.,-.296,-.17,.08),
       (201.,-.303,-.028,.022),(208.,-.285,-.07,.013)])
    aim=key([(149.,-.038,-.35,-.94),(157.,.21,-.51,-.74),(162.,.48,-.856,-.28),
         (168.,.64,-.76,.084),(172.,.63,-.72,.21),(176.,.62,-.83,-.044),
         (181.,.37,-.871,.414),(187.,.17,-.953,-.17),(194.,.042,-.61,-.8),(203.,-.02,-.331,-.954)])
    palm=key([(149.,.928,.42,.12),(157.,1.,.278,.04),(164.,.79,.49,.64),
        (169.,.5,.37,.81),(174.,.39,.43,.88),(181.,.76,.44,.613),(189.,.93,.6,.35),(202.,.88,.47,.04)])
    elbow=key([(148.,-.44,.83,-.2),(159.,-.683,.864,-.39),(170.,-.92,.37,-.976),
      (180.,-.57,.374,-.92),(188.,-.64,.27,-.84),(199.,-.49,.975,-.07)])
    place(p,-1,wrist,aim,palm,elbow,g)
    p.flex={1:[(148.,.61),(157.,.82),(171.,.94),(188.,1.11),(197.,.68),(206.,.52)],
        -1:[(148.,.68),(158.,.76),(166.,.43),(171.,.17),(176.,.57),(181.,.16),(187.,.26),(194.,1.17),(201.,.93),(209.,.57)]}
    p.closed=g
def verify(sc):
    items={}
    for k,name in ACTORS.items():
        body=sc.objects[name]
        action=body.parent.animation_data.action
        assert LABEL in action and action[LABEL]>44
        group=LABEL+str(k)
        tree=body.modifiers[group].node_group
        assert all(w.is_valid for w in tree.links)
        waves=tree.animation_data.action.fcurves
        assert len(waves)=={481:9,502:6,602:4}[k],(k,len(waves))
        for curve in waves:
            assert all(abs(curve.evaluate(t))<.000001 for t in (1.,143.,145.,214.,224.,1440.))
            keys=P._keys(curve)
            assert keys.shape[0]>=277 and np.isfinite(keys).all()
        for ob in ([body,sc.objects['Sea bathing • 481']] if k==481 else [body]):
            mod=list(ob.modifiers)
            assert mod.index(ob.modifiers[group])<next(m for m,z in enumerate(mod) if z.type=='ARMATURE')
            assert ob.modifiers[group].node_group==tree
            assert sum(1 for n in tree.nodes if n.type=='VALUE' and n.label in ob.data.attributes)==len(waves)
        p=sample(sc,k)
        j=np.searchsorted(p.f,171.)
        palm=p.oldp[j,16];ear=p.oldp[j,5]
        if k==602:assert np.linalg.norm(ear-palm)<.17
        if k==502:assert palm[2]>.20 and palm[1]<-.30
        if k==481:assert palm[2]>.30 and palm[1]<-.14
        items[k]=[int(action[LABEL]),len(waves)]
    return items
def apply(sc):
    for k,name in ACTORS.items():
        if LABEL in sc.objects[name].parent.animation_data.action:continue
        rehearse(sample(sc,k),sc)
    return verify(sc)
