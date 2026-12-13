"""The last turn at the end of the board. Local coordinates in metres and degrees.

The men look up at the arc of the jump at different times. One tucks his arms
across his wet jersey. The second draws his hands in after a broad wave. The
third wipes water away from his ear before looking over the lip of the pool.
"""
import bpy
import numpy as np
from islanders import Actor, arc, ease, pulse, xq, yq, zq
from onlookers import actor
import perch as P
import footboard as B
import shorecrowd as D

LABEL='At the end of the board'
ROLES={535:(287,414),536:(303,422),537:(371,418),538:(316,428)}
def _line(f, keys):
    a=keys[0]
    for b in keys[1:]:
        if f<=b[0]:
            u=ease(f,a[0],b[0])
            return tuple(x+u*(y-x) for x,y in zip(a[1:],b[1:]))
        a=b
    return a[1:]

def _queue(p,f):
    # He stays clasped behind the post. Let the sternum clear the
    # attendant before craning his neck to see the descent.
    r=arc(f,292.,317.,333.,355.)
    watch=arc(f,355.,381.,391.,408.)
    gather=pulse(f,389.,6.1)*watch
    lift=pulse(f,398.,4.2)*watch
    yaw=5.7*r-6.2*watch+2.3*gather
    roll=-4.2*r+8.4*watch+2.1*gather
    bend=-2.*r+3.7*watch+2.6*gather-3.5*lift
    p.weight(yaw,bend,roll,fixed=(-1,1))
    p.glance(-.72*yaw, .83*bend+1.8*lift, -.51*roll)

def _cold(p,f):
    # Tuck one wrist inside the opposite elbow. The other hand comes
    # over the top several frames afterwards and rests higher.
    t=arc(f,311,338,350,377)
    breath=arc(f,349,373,391,413)
    lean=arc(f,378,393,396,418)
    startle=pulse(f,399.2,4.4)*lean
    r=arc(f,323,354,401,420)
    l=arc(f,312,365,402,420)
    yaw=-6.7*t+8.4*breath-4.6*lean
    cant=2.7*t+5.2*lean
    tilt=-1.7*breath+4.1*lean-3.8*startle
    p.weight(yaw,tilt,cant,free=(-1,),fixed={1:(.069*arc(f,304,313,406,422),-.033*arc(f,304,313,406,422),0.)})
    p.glance(-.62*yaw,.58*tilt+2.1*startle,-.53*cant)
    a,b,c,g=_line(f,[(323,.294,-.14,.04,-13.),
                     (337,.18,-.371,.124,-8.),
                     (354,-.012,- .289,.237,-21.),
                     (375,-.025,-.295,.246,-24.),
                     (391,-.014,-.297,.251,-28.),
                     (399,-.03,-.289,.251,-29.),
                     (408,.142,-.337,.18,-23.),
                     (420,.249,-.138,.047,-16.)])
    p.reach(-1,(a,b,c),r,pole=(1.06,-.81,-1.),lift=2.8+2.3*lean,protract=13.3,spin=g+4.8*r,flex=7.5,turn=-9.1)
    a,b,c,g=_line(f,[(328,.282,-.17,.119,-11.),
                     (352,.159,-.391,.369,-18.),
                     (368,-.027,-.299,.363,-14.),
                     (382,-.035,-.305,.37,-17.),
                     (395,-.028,-.308,.37,-19.),
                     (401,-.022,-.303,.373,-18.),
                     (412,.159,-.352,.31,-20.),
                     (420,.247,-.134,.131,-14.)])
    p.reach(1,(a,b,c),l,pole=(1.16,-.71,-1.),lift=3.8+3.5*lean,protract=15.4,spin=g-3.*l,flex=5.1,turn=1.7)

def _wave(p,f):
    # Keep the original wave. The descending wrist checks its fall on the
    # next breath. He unweights both shoulders just as the diver clears.
    w=arc(f,376.,386.,397.,414.)
    drop=pulse(f,391.2,4.7)*w
    spring=pulse(f,398.3,4.6)*w
    p.weight(-4.*w+7.8*spring, -.9*w+2.6*drop-4.3*spring, -6.4*w+3.7*drop)
    p.glance(2.8*w-4.7*spring, -1.3*w-1.7*drop+.9*spring, 4.7*w-2.*drop)
    p.jaw(4.4*drop+7.6*spring)
    x,y,z,g=_line(f,[(376,.344,-.348,.598,14.),
                     (384,.274,-.352,.181,16.),
                     (389,.185,-.412,.219,27.),
                     (397,.122,-.418,.332,32.),
                     (403,.204,-.357,.201,21.),
                     (412,.266,-.154,.01,17.)])
    p.reach(-1,(x,y,z),w,pole=(.7,.165,-1.),lift=1.6+3.8*spring,protract=8.4,spin=g,flex=-5.6+11.7*drop)
    x,y,z,g=_line(f,[(376,.259,-.14,.022,1.),
                     (386,.234,-.314,.256,15.),
                     (393,.146,-.425,.322,14.),
                     (398,.157,-.386,.346,16.),
                     (405,.252,-.313,.20,11.),
                     (414,.261,-.158,.04,-3.)])
    p.reach(1,(x,y,z),arc(f,376,390,399,414),pole=(.91,.14,-1.),lift=2.8+1.9*spring,
        protract=6.9+2.2*drop,spin=g,flex=-8.9*spring+5.1*drop,turn=3.1)

def _ear(p,f):
    raise_hand=arc(f,321.,344.,407.,426.)
    hear=arc(f,353.,369.,375.,387.)
    wipe=pulse(f,376.,4.9)*hear
    look=arc(f,381.,396.,405.,426.)
    jump=pulse(f,399.,5.9)*look
    yaw=-4.8*hear-9.1*look-3.8*jump
    tilt=3.2*hear+6.5*look-4.7*jump
    cant=-7.5*hear-2.*wipe+3.8*look
    p.weight(yaw,tilt,cant)
    p.glance(-.52*yaw, .82*tilt-2.3*wipe+1.3*jump, .43*cant-4.3*look)
    x,y,z,g=_line(f,[(321,.158,-.279,.357,7.),
                     (350,.173,-.293,.382,17.),
                     (361,.20,-.249,.432,7.),
                     (369,.253,-.191,.55,-13.),
                     (375,.282,-.167,.531,-18.),
                     (380,.245,-.22,.493,-14.),
                     (387,.31,-.248,.085,10.),
                     (394,.317,-.157,.019,7.),
                     (403,.33,-.145,.022,6.),(410,.317,-.179,.048,11.),
                     (420,.195,-.298,.314,15.),
                     (426,.154,-.279,.357,7.)])
    p.reach(-1,(x,y,z),raise_hand,pole=(.39,-.16,-1.),lift=3.1+4.2*hear,protract=5.6+3.2*hear,
           spin=g, flex=2.3+1.4*wipe,turn=-16.4*hear)
    x,y,z,g=_line(f,[(333,.052,-.24,.178,-22.),
                     (355,.147,-.297,.18,-15.),
                     (365,.262,-.232,.115,-4.),
                     (376,.32,-.123,.004,5.),
                     (391,.305,-.148,.017,4.),
                     (403,.264,-.193,.019,-14.),
                     (412,.257,-.177,.028,3.),
                     (424,.088,-.277,.184,-13.)])
    p.reach(1,(x,y,z),arc(f,333,361,410,426),pole=(.71,.38,-1.),lift=1.5,protract=4.,spin=g,flex=-2.2)

def _moment(k,p):
    {535:_queue,536:_cold,537:_wave,538:_ear}[k](p,p.frame)

def _digits(b,k):
    # Curl the two hands independently. Blend displacements before the
    # skinned deformation. The fingers on the outside of the hand lead.
    first,last=ROLES[k]
    f=np.arange(first,last+.001,.5)
    p=B._sample(b,k,f)
    w=P._arc(f,first,first+9.,last-10.,last)
    if k==536:
        l,r=[w*(.7+.57*P._arc(f,a,a+10.,396.,413.)) for a in (349.,330.)]
    elif k==537:
        l,r=[w*(.24+.96*P._pulse(f,a,4.91)) for a in (388.,384.)]
    else:
        l=w*(.65+.8*P._arc(f,353.,370.,416.,426.))
        r=w*(1.1-.44*P._arc(f,346.,364.,378.,388.)+.57*P._pulse(f,405.,7.8))
    v=P._coords(b)
    if b.data.users>1:b.data=b.data.copy()
    t=P._geo(LABEL+' • '+str(k))
    parts=[]
    for s,j,u in ((1,9,l),(-1,16,r)):
        weight=P._group(b,P.BONES[j])
        axis=D._axes(p,v,weight,j,s)
        for (title,delta),g in zip(D._hand_detail(p,v,weight,axis,j,s),(w,np.minimum(u,1.),np.maximum(u-1.,0.))):
            if max(g)<=1.e-4:continue
            assert np.isfinite(delta).all()
            P._attr(b,title,delta)
            h=300-len(parts)*325
            a=P._named(t,(-1050,h),title)
            value=D._track(t,title,(-1050,h-180),f,g)
            parts.append(P._vec(t,(-795,h),'SCALE',a,value))
    pos=-575
    while len(parts)>1:
        parts=[P._vec(t,(pos,300-i*295),'ADD',a,parts[i+1]) if i+1<len(parts) else a for i,a in enumerate(parts) if i%2==0]
        pos+=215
    P._finish_geo(t,parts[0],pos)
    P._before_rig(b,t)
    b.data.update()

def _outside(action):
    return {(c.data_path,c.array_index):np.array([c.evaluate(f) for f in (1,115,216,226,231.25,431.69,432.,445.,597.,1246.)]) for c in action.fcurves}

def apply(sc):
    for k,span in ROLES.items():
        b=actor(sc,k);r=b.parent;perf=Actor(r,None)
        ac=perf.action
        assert LABEL not in ac
        saved=_outside(ac)
        affected=perf.perform(k,span,_moment)
        assert len(affected)>5,(k,affected)
        after=_outside(ac)
        leaks=[(n,np.max(abs(a-after[n]))) for n,a in saved.items() if not np.array_equal(a,after[n])]
        assert not leaks,(k,leaks)
        ac[LABEL]=len(affected)
        ac.update_tag();r.update_tag()
        print('Gesture',k,len(affected),affected,flush=True)
        if k!=535:_digits(b,k)
    return verify(sc)

def verify(sc):
    counts={}
    for k,span in ROLES.items():
        b=actor(sc,k);a=b.parent.animation_data.action
        assert a.users==1 and a[LABEL]>=6
        counts[k]=int(a[LABEL])
        if k!=535:
            name=LABEL+' • '+str(k)
            assert name in b.modifiers
            t=b.modifiers[name].node_group
            assert all(l.is_valid for l in t.links)
            for c in t.animation_data.action.fcurves:
                assert c.evaluate(231.5)==0. and c.evaluate(431.5)==0.
    return counts
