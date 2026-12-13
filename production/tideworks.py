"""Surf, rockwork and the coast in the closing view. Units are meters in the hall frame."""
from finishes import *
from surface import prop_time
from pacific import EXT
OUTSIDE=ROOT/'coast'
TURN=1041
def switch(o,start=TURN,stop=1443):
    for ch in ('hide_render','hide_viewport'):
        animate(o,ch,[1,start-1,start,stop,stop+1],[1,1,0,0,1],mode='CONSTANT')
    o['Detail from frame']=start
    return o
def coastmat():
    m,t=mat('Sea stack • salt, rust and lichen','#615d55')
    g=node(t,'ShaderNodeNewGeometry',-2072,217)
    p=g.outputs['Position']
    q=vec(t,'MULTIPLY',p,(1.57,.97,.58),-1800,130)
    bedding=vec(t,'DOT_PRODUCT',p,(.65,-.49,.527),-1771,504)
    v=noise(t,q,1.32,5.44,.678,-1540,99)
    seam=calc(t,'SINE',calc(t,'MULTIPLY_ADD',bedding,17.4,calc(t,'MULTIPLY',v,6.,x=-1236,y=380),x=-1018,y=478),x=-825,y=482)
    kn=noise(t,q,.236,4.54,.643,-1236,-215)
    a=calc(t,'MULTIPLY_ADD',v,.342,calc(t,'MULTIPLY',kn,.659,x=-930,y=-46),x=-701,y=113)
    val=calc(t,'MULTIPLY_ADD',seam,.044,a,x=-505,y=92)
    color=ramp(t,val,[(0.,'#192328'),(.284,'#342f2c'),(.46,'#4e4a41'),(.625,'#695745'),(.679,'#7a7569'),(.737,'#958c76'),(.783,'#beb7a0'),(.86,'#ddd6c6'),(1.,'#f3f0de')],-284,33)
    br=noise(t,p,9.091,3.24,.73,-623,-397)
    normal=bump(t,v,.124,.64,-274,-405,bump(t,br,.041,.48,-471,-727))
    h=ramp(t,val,[(0.,(.141,.193,.226)),(.494,(.232,.317,.379)),(.781,(.396,.493,.517)),(1.,(.52,.618,.65))],-249,535)
    b=bsdf(t,color,.698,.012,normal,spec=.315,emit=h,power=1.025,x=289,y=225)
    finish(t,b);m.cycles.emission_sampling='NONE'
    return m
def far_hills():
    # A narrow haze band in the north-west, seen low in the panorama.
    m,t=mat('Peninsula • through marine haze','#b3c3c7')
    shader=node(t,'ShaderNodeEmission',0,0)
    g=node(t,'ShaderNodeNewGeometry',-1270,60)
    p=g.outputs['Position']
    z=vec(t,'DOT_PRODUCT',p,(0,0,.025),-1038,260)
    n=noise(t,p,.022,4.,.52,-1001,-116)
    h=calc(t,'MULTIPLY_ADD',n,.43,z,x=-651,y=68)
    c=ramp(t,h,[(0.,(4.42,4.64,4.85)),(.26,(3.59,3.86,4.26)),(.6,(2.04,2.58,3.21)),(1.,(2.87,3.17,3.63))],-362,104)
    connect(t,shader,'Color',c);connect(t,shader,'Strength',1.235)
    finish(t,shader);m.cycles.emission_sampling='NONE'
    a=np.linspace(.03,1.65,1834)
    g=np.random.default_rng(189782)
    z=sum(np.cos(a*k+g.uniform(0,6.28))*q for k,q in [(38,1.6),(19,2.3),(83,1.15),(227,.51),(441,.31),(1037,.23),(1800,.18)])
    H=(5.41*np.exp(-((a-.44)/.12)**2)+14.9*np.exp(-((a-.744)/.203)**2)+18.36*np.exp(-((a-.94)/.12)**2)+15.6*np.exp(-((a-1.232)/.18)**2)+1.+z)
    x=-751*np.cos(a);y=751*np.sin(a)+35.
    b=B('Pacific • haze along the far horizon',EXT)
    b.grid([list(zip(x,y,zs)) for zs in [-65+z,H]],m,sm=False)
    o=b.finish()
    o.visible_glossy=False
    return o
def surfmat():
    m,t=mat('Open water • inshore breakers','#75979c')
    g=node(t,'ShaderNodeNewGeometry',-2092,643)
    p=g.outputs['Position']
    z=vec(t,'DOT_PRODUCT',p,(0,0,1),-1754,862)
    trans=node(t,'ShaderNodeVectorMath',-1726,215,operation='ADD');connect(t,trans,0,p)
    prop_time(trans.inputs[1],(0.,0.,0.),(-75.,-5.,0.))
    rough=noise(t,trans,.513,5.71,.62,-1448,164,w=.1);prop_time(rough.inputs['W'],0.,12.7)
    rr=vec(t,'MULTIPLY',p,(1.,.61,.83),-1627,-448)
    small=noise(t,rr,3.13,3.5,.556,-1291,-533,w=.1);prop_time(small.inputs['W'],.2,28.71)
    stain=noise(t,p,.173,3.7,.68,-1287,-124)
    mix0=calc(t,'MULTIPLY_ADD',rough,.655,calc(t,'MULTIPLY',small,.345,x=-912,y=-212),x=-659,y=-46)
    mix1=calc(t,'MULTIPLY_ADD',stain,.21,calc(t,'MULTIPLY',mix0,.79,x=-531,y=-216),x=-362,y=-115)
    # Whitecaps trail across steep water, with gaps at two spatial scales.
    a=calc(t,'MULTIPLY_ADD',z,.354,1.047,x=-1492,y=772)
    b=calc(t,'MULTIPLY_ADD',mix0,1.216,a,x=-587,y=713)
    crest=ramp(t,b,[(0.,0.),(.741,.027),(.84,.113),(.885,.334),(.927,.897),(.98,1.),(1.,1.)],-347,735)
    tint=ramp(t,mix1,[(0.,(.101,.264,.354)),(.394,(.222,.487,.516)),(.51,(.392,.679,.757)),(.715,(.61,.84,.93)),(1.,(.879,1.13,1.13))],-144,82)
    distance=vec(t,'LENGTH',vec(t,'ADD',p,(0,-63,0),-1070,1142),None,-849,1142)
    haze=ramp(t,calc(t,'MULTIPLY',distance,.0027,x=-599,y=1223),[(0.,.067),(.128,.143),(.4,.426),(.624,.737),(1.,1.)],-269,1261)
    sea=rgb(t,'MIX',tint,(4.17,4.352,4.57),crest,211,355)
    c=rgb(t,'MIX',sea,(4.19,4.49,4.72),haze,474,542)
    normal=bump(t,small,.179,.814,-124,-593,bump(t,rough,.374,.71,-357,-654))
    b=bsdf(t,(.051,.163,.194),.232,.288,normal,coat=.291,emit=c,power=1.01,x=784,y=448)
    finish(t,b,x=1161,y=379);m.cycles.emission_sampling='NONE'
    return m
def breakers():
    x=np.concatenate((np.float32([-3100,-1250,-645,-415,-298,-214]),np.linspace(-181,-.378,322,dtype='f')))
    y=np.concatenate((np.float32([-3418,-1412,-718,-294,-129,-50]),np.linspace(-18,191,271,dtype='f'),np.float32([240,420,871,1500,3200])))
    xx,yy=np.meshgrid(x,y)
    idx=np.arange(xx.size,dtype='i').reshape(xx.shape)
    a=idx[:-1,:-1].ravel();n=len(x)
    f=np.column_stack((a,a+1,a+1+n,a+n)).astype('i')
    v=np.column_stack((xx.ravel(),yy.ravel(),-np.ones(xx.size,'f')*2.742))
    o=fastmesh('Pacific • ocean swell breaking toward shore',v,f,sms=True,mat=[surfmat()],co=EXT)
    o.shape_key_add(name='Mean tide');keys=o.data.shape_keys
    X,Y=v[:,0],v[:,1]
    u=np.random.default_rng(229)
    frames=np.arange(-2,1445,2)
    sig=np.clip((X+192.)/27.,0.,1.)*np.clip((Y+22.)/26.,0.,1.)*np.clip((197.-Y)/23.,0.,1.)
    sig*=np.clip((-X-1.)/19.,.26,1.)
    sig*=1.+.39*np.exp(-((X+39.)**2+(Y-117.)**2)/85.)+.28*np.exp(-((X+81.)**2+(Y-112.)**2)/214.)
    sig*=1.-.44*np.exp(-((X+17.)**2/245.+(Y-50.)**2/2180.))
    for j,(length,amp,phase) in enumerate([(38.2,.396,.245),(20.83,.263,-.11),(13.63,.197,.22),(8.41,.119,-.273),(4.629,.096,.538),(3.18,.063,-.342)]):
        k=TAU/length;omega=sqrt(9.81*k*math.tanh(k*5.7))
        out=np.zeros_like(v,dtype='c8')
        for li in range(6):
            ang=phase+u.normal(0.,.243)
            dx=math.cos(ang);dy=math.sin(ang)
            pr=k*(dx*X+dy*Y)+u.uniform(0.,TAU)
            wave=(amp/math.sqrt(6))*sig*np.exp(1j*pr)
            out[:,2]+=wave
            out[:,0]+=.743j*dx*wave
            out[:,1]+=.743j*dy*wave
        for l,offset in enumerate([out.real,out.imag]):
            nm='Swell %d • '%(j+1)+['crest','drift'][l]
            key=o.shape_key_add(name=nm,from_mix=False);key.slider_min=-1;key.slider_max=1
            key.data.foreach_set('co',np.asarray(v+offset,dtype='f').ravel())
            animate(keys,'key_blocks["'+nm+'"].value',frames,np.cos(omega*(frames-1030)/24.-l*pi*.5))
    o['Wave periods']='Six wavelengths from 3.18 to 38.2 meters. Crossing waves form foam where the crest lifts in the lee of the rocks.'
    return o
def sluice():
    # A low sea wall, the curved end of the collection tank and the shadow
    # below the lip of the sluice are occasionally visible over the sash.
    stone=basic('Tide gate • pale concrete','#817764',.779,emit=(.317,.371,.39),power=.97)
    timber=basic('Tide gate • blackened boards','#42352a',.687,emit=(.185,.217,.218),power=.8)
    b=B('Sea wall • overflow channel at the point',EXT)
    coords=[(-8.,24.),(-8.3,41.1),(-8.1,58.),(-7.56,72.),(-7.22,83.),(-7.84,96.),(-8.7,104.),(-10.8,109.4),(-14.16,112.4),(-19.8,113.6),(-23.76,113.4),(-26.48,113.74)]
    for j,((x,y),(u,v)) in enumerate(zip(coords,coords[1:])):
        z0=.148 if j>6 else -.132
        b.beam((x,y,z0-2.53),(u,v,z0-2.53),1.42,4.91,stone)
        b.beam((x,y,z0),(u,v,z0),1.54,.27,stone)
        b.beam((x,y,z0+.19),(u,v,z0+.19),.96,.114,timber)
    for x in [-24.76,-26.24]:
        b.beam((x,113.39,-.8),(x-4,120.81,.79),.55,3.1,stone)
        b.beam((x,113.39,.826),(x-4,120.81,2.39),.63,.18,stone)
        b.col(x-3.3,119.8,.09,4.6,.116,timber)
    b.beam((-28.49,119.8,4.47),(-27.14,119.8,4.47),.22,.24,timber)
    b.span((-12.65,-7.,-3.),(-6.5,115.24,-1.798),stone)
    return b.finish()
def tidecoast():
    early=[bpy.data.objects[k] for k in ['Sea • southern arm to Lands End','Land’s End • surf rocks']]
    for o in early:
        for ch in ('hide_viewport','hide_render'):animate(o,ch,[1,TURN-1,TURN],[0,0,1],mode='CONSTANT')
    stone=coastmat()
    added=[]
    for i,(n,sel) in enumerate([('lobos','Point Lobos • eroded channel and bluffs'),('reef','Intertidal rock • outer ledge'),('revetment','Stone embankment • west glass')]):
        info=np.load(OUTSIDE/(n+'_ground.npz'))
        o=fastmesh(sel,info['v'],info['f'],sms=True,mat=[stone],co=EXT)
        o['Detail']='An interpretation of the outline visible through the glass. See N56, N66, T06, T16 and T18 in the reference guide.'
        added.append(o)
    added.extend([sluice(),breakers(),far_hills()])
    for o in added:
        o.visible_diffuse=False;o.visible_shadow=False
        switch(o)
    return added
