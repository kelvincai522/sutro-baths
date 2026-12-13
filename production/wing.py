"""Small western gulls turning over the reef. The flight is baked in half-frame steps."""
from finishes import *
from tideworks import switch,EXT
from shoreflight import path,flight,gulls

def plumage():
    return [basic('Gull • '+k,c,r,.0,spec=.294,emit=(.103,.131,.146),power=.31) for k,c,r in [
        ('breast','#e6e4dd',.656),('mantle','#5c6573',.561),('primaries','#24242b',.612),
        ('yellow bill','#eaae3c',.459),('gonys','#bd3825',.642),('iris','#241815',.31),
        ('feet','#bd8377',.541),('secondary','#a2a6a5',.714)]]
def quill(b,base,tip,width,mat,side,highlight=None):
    start=V(base);d=V(tip)-start
    half=Z.cross(d).normalized()*width
    pts=[]
    for t,amp in [(0.,.49),(.354,.978),(.654,.953),(.884,.7),(.99,.22),(1.,.019)]:
        mid=start+t*d+Z*(.0054*sin(pi*t))+half*(.23*sin(pi*t))
        pts.append([mid+half*amp*u+Z*z for u,z in [(-1,0),(-.15,.0039),(1.,0)]])
    b.grid(pts,mat,True,flip=True)
    if highlight is not None:
        p=pts[-2][1];b.ball(p+Z*.0029,(.009,.006,.00186),highlight,7,4)

def hull(b,p):
    white,grey,black,bill,patch,eye,foot,silver=p
    sec=[(-.24,.038,.011,.011),(-.216,.046,.044,.043),(-.187,.044,.054,.053),
        (-.143,.026,.051,.054),(-.108,.003,.062,.065),(-.083,-.003,.073,.071),
        (-.052,-.005,.082,.076),(.023,-.008,.079,.068),(.112,-.008,.063,.052),(.186,.002,.031,.03),(.234,.012,.009,.013)]
    b.grid([[(x*rw,y,z+v*rh) for x,v in circle(16)+circle(16)[:1]] for y,z,rw,rh in sec],white,flip=True)
    b.ball((0,-.182,.048),(.052,.069,.055),white,14,8)
    b.ball((0,.008,.027),(.073,.159,.036),grey,16,7)
    b.lathe((0,-.208,.033),[(0.,.019),(.063,.016),(.082,.014),(.091,.012),(.098,.005)],bill,11,axis=-Y,scale=(.862,1.))
    b.tube([(0,-.241,.047),(0,-.275,.046),(0,-.296,.041),(0,-.306,.032),(0,-.303,.022)],.01,bill,9,radii=[.012,.011,.009,.004,.002])
    for sign in [-1,1]:
        b.ball((.012*sign,-.286,.021),(.004,.008,.006),patch,7,5)
        b.ball((.0493*sign,-.195,.058),(.006,.008,.008),bill,8,6)
        b.ball((.0527*sign,-.197,.058),(.005,.0064,.0064),eye,8,6)
        b.tube([(.038*sign,.077,-.028),(.035*sign,.15,-.031),(.034*sign,.201,-.023)],.0059,foot,7)
        b.ball((.033*sign,.22,-.021),(.012,.045,.0046),foot,7,5)
    for i in range(-6,7):
        quill(b,(i*.004,.094,-.001),(i*.014,.315-.00093*i*i,.017-.001*abs(i)),.0151,white,1)

def flight_feathers(b,p,sign):
    white,grey,black,bill,patch,eye,foot,silver=p
    # The leading edge runs back at the elbow and forward at the wrist.
    rows=[(.026,-.122,.127,.025),(.101,-.093,.13,.026),
          (.182,-.075,.148,.0231),(.216,-.078,.133,.022),
          (.285,-.109,.087,.0194),(.363,-.132,.061,.017),
          (.42,-.128,.047,.0141),(.501,-.082,.04,.0111),
          (.582,-.008,.067,.006),(.617,.028,.054,.0045)]
    for side in [-1,1]:
        grid=[]
        for i,(u,le,te,h) in enumerate(rows):
            row=[]
            for f in (0.,.05,.162,.323,.553,.767,1.):
                zh=(.015+.019*sin((u-.025)*pi/.64)-.013*(u/.65)**2
                    +.0097*sin(f*pi) +side*h*sqrt(f)*(1.-f)*2.45-.021*f)
                row.append((sign*u,le*(1.-f)+te*f,zh))
            grid.append(row)
        b.grid(grid,grey if side==1 else white,True,flip=side*sign>0)
    for ix in range(14):
        t=ix/13
        back=.175-.064*t+.014*sin(2.*pi*t)
        quill(b,((.056+t*.269)*sign,-.017-.014*t,.02),((.08+t*.31)*sign,back,.001+.002*t),.019,silver,sign)
    tips=[(.696,.092),(.671,.108),(.646,.117),(.621,.125),(.596,.131),(.561,.126),(.53,.121),(.492,.115),(.462,.109),(.432,.109),(.403,.115),(.377,.119)]
    for i,(x,y) in enumerate(tips):
        u=i/(len(tips)-1)
        x0=.494-.141*u
        quill(b,(sign*x0,-.069,.027-.01*u),(sign*x,y,.002-u*.002),.021,black if i<7 else silver,sign,white if i<4 else None)

def reshape(v,active,theta=None,glide=0.):
    out=v.copy()
    T=v[active]
    if theta is None:
        rates=(.172+glide*.073,.212+glide*.039,-.167+glide*.103,-.238+glide*.174)
        twist=.0;lift=0.
    else:
        c=math.cos(theta);s=math.sin(theta)
        # Elbow leads. The wrist flexes into recovery and the primaries twist and lag.
        lift=.5-.5*s
        rates=(.18+.665*c,.168+.76*math.cos(theta-.191),-.169+.85*math.cos(theta-.48)-.22*lift,-.201+1.073*math.cos(theta-.736)-.128*lift)
        twist=.119*math.sin(theta-.672)+.053
    root=.039
    widths=np.abs(T[:,0])
    oldY=T[:,1]
    x=np.minimum(widths,root);z=T[:,2].copy()
    for angle,lo,hi in zip(rates,[root,.19,.366,.552],[.19,.366,.552,1.]):
        a=np.clip(widths-lo,0.,hi-lo)
        x+=a*math.cos(angle);z+=a*math.sin(angle)
    hinge=np.clip((widths-.297)/.353,0.,1.)
    z+=hinge*(oldY+.036)*twist
    x*=1.-(.127*lift)*np.clip((widths-.147)/.328,0.,1.)
    y=oldY+.091*hinge*lift
    out[active]=np.column_stack((np.sign(T[:,0])*x,y,z))
    return out
def prime(idx,p):
    b=B('Western gull • %02d'%(idx+1),EXT)
    hull(b,p)
    j=len(b.verts)
    for s in [-1,1]:flight_feathers(b,p,s)
    v=np.float32(b.verts);selection=slice(j,len(b.verts))
    b.verts=reshape(v,selection).tolist()
    o=b.finish()
    o.rotation_mode='XYZ'
    scale=gulls[idx][5]
    o.scale=(scale,)*3
    o['Wingspan, meters']=round(1.392*scale,3)
    a,b=flight(idx)
    frames=np.arange(a-2.,b+2.05,.5)
    coords,ang,speed,theta,beat=path(idx,frames)
    animate(o,'location',frames,coords)
    animate(o,'rotation_euler',frames,ang[:,::-1])
    o.shape_key_add(name='In the wind')
    keys=o.data.shape_keys
    def add(label,model,amount):
        sk=o.shape_key_add(name=label,from_mix=False)
        sk.data.foreach_set('co',np.ascontiguousarray(model,dtype='f').ravel())
        animate(keys,'key_blocks["'+label+'"].value',frames,amount)
    tt=(frames-a)/24.
    move=np.sin(tt*3.361+.832*idx)*np.cos(tt*1.452)
    for j,sign in enumerate([-1,1]):
        add(['Glide • lowered','Glide • lifted'][j],reshape(v,selection,glide=sign),(1.-beat)*np.clip(move*sign,0.,1.))
    phases=16
    ind=theta*phases/(2*pi)
    for j in range(phases):
        coeff=beat*np.clip(1.-np.abs((ind-j+.5*phases)%phases-.5*phases),0.,1.)
        add('Wingbeat • %02d'%j,reshape(v,selection,TAU*j/phases),coeff)
    o.visible_diffuse=False
    switch(o,a,b)
    o['Track']='Bank and heading follow the local velocity and crosswind. Shape keys drive the elbow, wrist and outer primaries.'
    print(o.name,'visible',a,b,'verts',len(o.data.vertices),'length',round(.625*scale,3),flush=True)
    return o
def assemble():
    p=plumage()
    return [prime(i,p) for i in range(len(gulls))]
