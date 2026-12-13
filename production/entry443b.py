"""Foot entry from the travelling rings with an uneven, shearing bow wave.

Install on PEARL before saving the scene. All time samples, shape velocities
and materials are stored in Blender. Neither the performer nor the camera is
edited. This pass is independent of the flumes and the overarm swimmer.
"""
from pathlib import Path
import numpy as np
import bpy

ROOT = Path(__file__).resolve().parent
SEA = 'Seawater • capillary ripples and gravity waves'
DROPS = 'Drops and bubbles • rings   '
SKIN = 'Sheet • rings   '
MOTION = 'Flying rings • foot entry and closing wake'
PATCH = 'Entry 443 • site'
ATLAS = 'Entry 443 • offsets'
PROP = 'Entry • entrained air and size'
VELOCITY = 'Entry • metre velocity'
WALL = 'Entry • thin crowns'
AEROSOL = 'Entry • spray and fine air'
ORIGIN = np.array([19.8,62.43,0.])
HZ = 24.
GRAVITY = 9.81
START, STOP, RATE = 604,662,4

# Surface crossings measured on the clothed mesh. Each half of the table
# stores the centre and the two radii in the horizontal plane, in metres.
SECTIONS = np.array([
 [604.20,.060,-.148,.032,.023, .036,.156,.034,.025],
 [604.56,.102,-.163,.077,.048, .125,.165,.109,.049],
 [605.00,.162,-.165,.093,.048, .166,.171,.093,.045],
 [606.00,.124,-.156,.056,.043, .135,.158,.055,.044],
 [607.00,.043,-.150,.069,.058, .079,.151,.068,.059],
 [608.00,-.064,-.134,.077,.069, -.021,.131,.068,.062],
 [609.00,-.067,-.119,.117,.094, -.040,.120,.109,.092],
 [610.00,-.042,-.109,.127,.101, -.038,.112,.129,.102],
 [611.00,-.078,-.096,.151,.105, -.073,.098,.150,.107],
 [612.50,-.170,-.085,.156,.114, -.168,.091,.157,.114],
])
# Vertex heights of the head before the correction in soundings.py.
HEAD = np.array([
 [610,-.182,-.009,.828],[611,-.237,-.009,.618],[612,-.281,-.008,.427],
 [613,-.323,-.004,.273],[614,-.367,.003,.172],[615,-.409,.011,.137],
 [616,-.451,.019,.148],[618,-.524,.033,.184],[620,-.587,.037,.226],
 [625,-.684,-.014,.289],[630,-.714,-.058,.269],[638,-.844,.078,.308],
 [646,-1.192,.243,.264],
])


def ease(x,a,b):
    q = np.clip((x-a)/(b-a),0.,1.)
    return q*q*(3.-2.*q)


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)


def unit(x):
    return x/np.maximum(1.e-8,np.linalg.norm(x,axis=-1,keepdims=True))


def read(collection,key='co',n=3):
    out = np.empty((len(collection),n),'f')
    collection.foreach_get(key,out.ravel())
    return out


def write(collection,values,key='co',dtype='f'):
    collection.foreach_set(key,np.ascontiguousarray(values,dtype=dtype).ravel())


def attribute(mesh,name,values,kind='FLOAT_VECTOR'):
    a = mesh.attributes.new(name,kind,'POINT')
    assert a.name==name and len(a.data)==len(values)
    write(a.data,values,'vector' if kind=='FLOAT_VECTOR' else 'value','i' if kind=='INT' else 'f')


def section(frame,side):
    offset = 1 if side<0 else 5
    return tuple(np.interp(frame,SECTIONS[:,0],SECTIONS[:,j]) for j in range(offset,offset+4))


def head(frame):
    # Only the relative vertical change is read. The actor rig remains separate.
    from soundings import offset
    x,y,z = [np.interp(frame,HEAD[:,0],HEAD[:,k]) for k in (1,2,3)]
    return x,y,z+offset(frame)


def contact(side):
    return 604.262 if side<0 else 604.325


def sea_sample(x,y,f):
    """Pressure ridges at the feet, outgoing crests, and the closing cavity.

    Output channels are a vertical offset, aeration and the amount by which
    the old height inside the cavity gives way to a new local surface.
    """
    dz = np.zeros_like(x)
    foam = np.zeros_like(x)
    cover = np.zeros_like(x)
    if f<=604.2 or f>=STOP:
        return xyz(dz,foam,cover)
    def ring(start,cx,cy,initial,speed,amplitude,width,white,shape,phase):
        age = (f-start)/HZ
        if age<=0. or age>2.35:
            return
        a = (x-cx)/shape
        b = y-cy
        theta = np.arctan2(b,a)
        rough = .176*np.sin(5.1*phase+7.*theta)+.158*np.cos(13.*theta+phase)+.092*np.sin(23.*theta+phase*9.)
        rad = np.hypot(a,b)
        # The rapidly opening pressure front slows to a gravity wave.
        bend = 1.+.087*np.sin(3.*theta+phase)+.074*np.cos(2.*theta-2.31*phase)
        lead = initial+speed*(age+.149*(1.-np.exp(-age/.14)))*bend
        span = width*(1.+.652*age)
        r = (rad-lead)/span+rough
        decay = ease(age,0.,.043)*np.exp(-.997*age)/(1.+.697*age)
        structure = np.exp(-r*r)-.486*np.exp(-.723*(r+1.54)**2)+.215*np.exp(-.64*(r+3.33)**2)
        dz[:] += amplitude*decay*(1.+rough*.684)*structure
        foam[:] = np.maximum(foam,white*decay*np.exp(-1.54*age)*np.exp(-.652*(r+.572)**2)*(1.+.67*rough))
    for side in (-1,1):
        hit = contact(side)
        cx,cy,rx,ry = section(f,side)
        a = ease(f,hit,605.13)*ease(f,611.47,609.13)
        if a:
            # The liquid turns sharply up along the passing shin. The two
            # crests meet between the legs as the knees reach the surface.
            u,v = (x-cx)/(rx+.018),(y-cy)/(ry+.022)
            angle = np.arctan2(v,u)
            d = np.hypot(u,v)+.093*np.sin(5.*angle+.413*f+side)
            shoulder = np.exp(-((d-1.252)/.691)**2)
            depth = np.exp(-(d/.857)**2)
            wet = (.041+.023*ease(f,605.,609.))*a
            dz += wet*(shoulder-.341*depth)*(1.+.193*np.cos(4.*angle+.46*f))
            foam = np.maximum(foam,a*.702*shoulder)
        ring(hit,.061 if side<0 else .037,side*.152,.05,1.071,.039,.061,.595,
             1.12,side+.13)
        ring(hit+.557,.172,side*.165,.059,.866,.027,.053,.486,1.05,side+1.82)
        ring(607.41+.084*side,-.031,side*.154,.084,1.238,.043,.078,.524,
             1.033,2.41+side)
        # Two hands follow the body, well away from the pressure at the feet.
        ring(611.755-.052*side,-.571-.034*side,.667*side,.058,1.063,.035,.069,.501,
             1.23,4.61+side)
    ring(609.13,-.018,.0,.161,1.297,.060,.107,.742,.918,3.131)
    ring(611.169,-.142,.008,.288,1.418,.054,.116,.639,.817,2.135)
    ring(614.422,-.326,-.011,.174,1.116,.050,.127,.612,.946,1.195)
    ring(619.35,-.238,.012,.092,.948,.041,.119,.428,.913,3.044)
    ring(630.37,-.714,-.057,.129,.881,.020,.087,.198,1.038,4.884)
    # Where the retained simulation followed the old head position the cavity
    # must close over the submerged swimmer and reopen with the revised rise.
    if 612.2<f<639.:
        hx,hy,hz = head(f)
        d = np.hypot((x-hx)*.947,(y-hy)*1.071)
        filled = ease(hz,.258,-.005)*ease(f,612.2,614.93)*ease(f,638.2,632.6)
        cover = .967*filled*np.exp(-(d/.354)**4)
        roll = .0086*np.sin(11.*x-14.*y-.356*f)+.0057*np.sin(6.1*x+19.8*y+.489*f)
        reconnect = .019-.016*ease(f,622.,629.)+roll
        dz += cover*(reconnect-.913*dz)
        wake = .56*ease(f,613.,615.1)*ease(f,629.,618.)
        foam = np.maximum(foam,wake*np.exp(-(d/.436)**2))
    # A shedding wake remains behind the westward-moving body.
    if 608.3<f<637.:
        w = ease(f,608.3,612.2)*ease(f,637.,620.)
        centre = -.053-.0312*(f-609.)
        t = np.exp(-((x-centre-.128)/.514)**2-(y/.308)**2)
        dz += w*.025*t*(1.-cover)*np.sin(20.*x+13.71*y-1.145*f)
        foam = np.maximum(foam,.341*w*t)
    # Short crossing waves ride the longer bore. Their periods follow the
    # gravity-wave dispersion relation, and their influence stays local.
    if 605.<f<639.:
        dt = (f-605.)/HZ
        rise = ease(f,605.,610.)*ease(f,639.,620.)
        centre = -.033*min(f-605.,18.)
        wake = np.exp(-((x-centre+.17)/.871)**2-(y/.839)**2)
        m = (.731*np.sin(21.*x+7.09*y-14.81*dt+.516*np.cos(11.*y+8.12*x))
             +.535*np.sin(-13.2*x+23.81*y-16.47*dt)
             +.427*np.cos(22.17*x-28.9*y-18.84*dt+.913*np.sin(9.35*x))
             +.245*np.cos(40.18*x+18.2*y-20.79*dt))
        wet = rise*np.minimum(1.,wake+1.16*foam)*(1.-cover)
        dz += wet*(.0218*m+.00595*(m*m-.485))
        foam *= 1.+.247*wet*(m-.419)
        foam = np.maximum(foam,.584*wet*ease(m,.43,1.79))
    edge = ease(np.maximum(abs(x),abs(y)),2.32,1.945)*ease(f,STOP,653.)
    dz = .155*np.tanh(dz/.155)
    return xyz(edge*dz,edge*np.minimum(foam,.946),edge*cover)


class Graph:
    def __init__(self, tree):
        self.tree = tree

    @classmethod
    def modifier(cls, name):
        tree = bpy.data.node_groups.new(name,'GeometryNodeTree')
        for key in ('INPUT','OUTPUT'):
            tree.interface.new_socket(name='Geometry',in_out=key,socket_type='NodeSocketGeometry')
        tree.is_modifier = True
        return cls(tree)

    def node(self,typ,x,y,label='',**settings):
        n = self.tree.nodes.new(typ)
        n.location = (x,y)
        n.label = label
        for k,v in settings.items():
            setattr(n,k,v)
        return n

    def set(self,n,k,v):
        if isinstance(v,bpy.types.NodeSocket):
            self.tree.links.new(v,n.inputs[k])
        else:
            n.inputs[k].default_value = v

    def call(self,typ,x,y,items,label='',out=0,**settings):
        n = self.node(typ,x,y,label,**settings)
        for k,v in items.items():
            self.set(n,k,v)
        return n.outputs[out]

    def math(self,op,x,y,*values,label=''):
        return self.call('ShaderNodeMath',x,y,dict(enumerate(values)),label,operation=op)

    def vec(self,op,x,y,a,b=None):
        params = {0:a}
        if b is not None:
            params[3 if op=='SCALE' else 1] = b
        return self.call('ShaderNodeVectorMath',x,y,params,
                         out='Value' if op=='LENGTH' else 'Vector',operation=op)

    def field(self,name,x,y,typ='FLOAT_VECTOR'):
        return self.call('GeometryNodeInputNamedAttribute',x,y,{'Name':name},data_type=typ)

    def output(self,value,x,y):
        self.set(self.node('NodeGroupOutput',x,y),0,value)
        assert all(a.is_valid for a in self.tree.links)
        return self.tree


def wake(sea):
    """Use a compact lookup inside the existing 5.2 cm water grid."""
    me = sea.data
    p = read(me.vertices)
    p -= ORIGIN
    sel = np.flatnonzero((np.abs(p[:,0])<2.344)&(np.abs(p[:,1])<2.344)&(p[:,2]>-.25))
    n = len(sel)
    assert 7000<n<9200 and n*((STOP-START)*RATE+1)<len(p)
    index = np.zeros(len(p),'i')
    index[sel] = np.arange(1,n+1)
    attribute(me,PATCH,index,'INT')
    cache = np.zeros((len(p),3),'f')
    q = p[sel].astype(float)
    for k in range((STOP-START)*RATE+1):
        cache[k*n:(k+1)*n] = sea_sample(q[:,0],q[:,1],START+k/RATE)
    assert np.isfinite(cache).all()
    attribute(me,ATLAS,cache)
    me.update()
    g = Graph.modifier(MOTION)
    surface = g.node('NodeGroupInput',-2365,807).outputs[0]
    frame = g.node('GeometryNodeInputSceneTime',-2367,208).outputs['Frame']
    site = g.field(PATCH,-2359,-506,'INT')
    data = g.field(ATLAS,-1346,-790)
    sel = g.math('GREATER_THAN',-2104,-709,site,0.,label='Entry area')
    v = g.math('MULTIPLY_ADD',-2085,53,frame,RATE,-START*RATE,label='Quarter-frame samples')
    lo = g.math('FLOOR',-1853,82,v)
    mix = g.math('FRACT',-1853,-193,v)
    off = g.math('SUBTRACT',-1873,-519,site,1.)
    a = g.math('MULTIPLY_ADD',-1609,128,lo,n,off)
    b = g.math('ADD',-1587,-260,a,n)
    def sample(point,y):
        return g.call('GeometryNodeSampleIndex',-1098,y,
                      {'Geometry':surface,'Value':data,'Index':point},'Wake and froth',
                      data_type='FLOAT_VECTOR',domain='POINT')
    p0,p1 = sample(a,282),sample(b,-108)
    diff = g.vec('SUBTRACT',-844,108,p1,p0)
    frac = g.vec('SCALE',-622,32,diff,mix)
    blend = g.vec('ADD',-418,236,p0,frac)
    ch = g.node('ShaderNodeSeparateXYZ',-181,307,'Height, foam, closure')
    g.set(ch,0,blend)
    start = g.node('GeometryNodeInputPosition',-595,-513).outputs[0]
    z = g.call('ShaderNodeSeparateXYZ',-342,-505,{0:start},out='Z')
    fill = g.math('MULTIPLY',94,-434,ch.outputs['Z'],z)
    delta = g.math('SUBTRACT',328,-361,ch.outputs['X'],fill)
    rise = g.vec('SCALE',550,-192,(0.,0.,1.),delta)
    lifted = g.call('GeometryNodeSetPosition',799,919,
                    {'Geometry':surface,'Selection':sel,'Offset':rise},'Moving ring waves')
    wash = g.field('wash',322,407,'FLOAT')
    foam = g.math('MAXIMUM',584,382,ch.outputs['Y'],wash)
    wet = g.call('GeometryNodeStoreNamedAttribute',1043,874,
                 {'Geometry':lifted,'Name':'wash','Selection':sel,'Value':foam},
                 'White water',data_type='FLOAT',domain='POINT')
    old = g.field('chop',521,-562,'FLOAT')
    turbulence = g.math('MULTIPLY',756,-465,ch.outputs['Y'],.879)
    new = g.math('MAXIMUM',958,-420,old,turbulence)
    crest = g.call('GeometryNodeStoreNamedAttribute',1311,827,
                   {'Geometry':wet,'Name':'chop','Selection':sel,'Value':new},
                   'Ripple detail',data_type='FLOAT',domain='POINT')
    active = g.math('COMPARE',1281,1361,frame,(START+STOP)*.5,(STOP-START)*.5,
                    label='Only at the rings')
    result = g.call('GeometryNodeSwitch',1645,910,
                    {'Switch':active,'False':surface,'True':crest},input_type='GEOMETRY')
    clean = g.call('GeometryNodeRemoveAttribute',1887,918,
                   {'Geometry':result,'Name':'Entry 443 • *'},pattern_mode='WILDCARD')
    sea.modifiers.new(MOTION,'NODES').node_group = g.output(clean,2124,897)
    return n


class SurfaceBatch:
    """Triangular water skins with instantaneous material velocities."""
    def __init__(self,f):
        self.frame = f
        self.points = []
        self.motion = []
        self.faces = []
        self.shading = []
        self.count = 0

    def patch(self,shape,*params):
        f = self.frame
        p,white,alpha = shape(f,*params)
        if np.max(alpha)<.023:
            return
        dt = .061
        u = (shape(f+dt,*params)[0]-shape(f-dt,*params)[0])*(HZ/(2*dt))
        m,n = p.shape[:2]
        i = np.arange(m*n,dtype='i').reshape(m,n)[:-1,:-1].ravel()
        faces = np.stack((i,i+1,i+n+1,i,i+n+1,i+n),axis=1).reshape(-1,3)
        # Breaks at the top of the film are empty space, not a flat cutout.
        # Keep topology constant at all times within the same exposure.
        select = (alpha>.018)&(p[:,:,2]>-.251)
        faces = faces[np.all(select.ravel()[faces],axis=1)]
        if not len(faces):
            return
        use = np.zeros(m*n,bool)
        use[faces] = True
        mapped = np.cumsum(use,dtype='i')-1+self.count
        self.faces.append(mapped[faces])
        self.points.append(p.reshape(-1,3)[use])
        self.motion.append(u.reshape(-1,3)[use])
        self.shading.append(xyz(white,alpha,0.).reshape(-1,3)[use])
        self.count += int(use.sum())

    def particles(self,p,u,r,air,weight):
        mask = r>.00011
        if not np.any(mask):
            return
        self.points.append(p[mask])
        self.motion.append(u[mask])
        self.shading.append(xyz(air,weight,r)[mask])

    def finish(self):
        p = np.vstack(self.points)
        u = np.vstack(self.motion)
        # The retained water objects use the local impact frame, rotated by pi.
        p[:,:2] *= -1.
        u[:,:2] *= -1.
        data = np.vstack(self.shading)
        tris = np.vstack(self.faces) if self.faces else np.zeros((0,3),'i')
        assert np.isfinite(p).all() and np.isfinite(u).all() and np.isfinite(data).all()
        return p,u,data,tris


def crown(f,side):
    """Rolled edges of the two cavities. A crest lags the foot that made it."""
    start = contact(side)
    elapsed = f-start
    centre = np.linspace(0.,1.,13)[:,None]
    r = np.concatenate([centre,centre[::-1]],axis=0)
    exterior = np.where(np.arange(len(r))[:,None]<len(centre),1.,-1.)
    theta = np.linspace(-np.pi,np.pi,101)[None,:]
    phi = (.314+.063*side)*elapsed+side*2.41
    lip = np.sin(5.*theta+phi)+.647*np.sin(12.*theta-.37*phi)+.382*np.sin(21.*theta+1.95*phi)
    tips = np.maximum(0.,np.cos(9.*theta-.34*phi)+.523*np.sin(17.*theta+phi))**2
    # The leading side throws tighter upward tongues. The heel on the other
    # side pulls a wider and lower sheet that shreds between the calves.
    outward = np.sin(theta)*side
    shear = np.cos(theta+.168*elapsed+.639*side)
    windward = np.sin(2.*theta-.233*elapsed+1.284*side)
    height = np.interp(elapsed,[0.,.32,.76,1.8,2.9,4.,4.83,5.8,6.7,7.8],
                      [.002,.027,.059,.124,.148,.173,.185,.168,.088,.005])
    asym = .853+.138*side+.045*ease(elapsed,.51,4.23)
    peak = .021+height*asym*(1.+.142*lip+.141*outward+.198*tips-.237*shear+.164*windward)
    onset = ease(elapsed,.01,.48)*ease(elapsed,7.6,5.75)
    cx,cy,rx,ry = section(np.maximum(start,f-r*np.minimum(.72*elapsed,1.23)),side)
    bend = (.019+.159*ease(elapsed,.0,4.12))*(1.+.132*lip+.122*outward+.137*windward-.117*side)
    turn = theta+.094*np.sin(4.*theta-phi)*r+.018*np.cos(14.*theta+phi)
    width = bend*(1.-np.cos(r*1.741))+.013
    thickness = exterior*(.00189+.0068*(1.-r)+.00114*np.cos(13.*theta+phi))
    x = cx+(rx+width+thickness)*np.cos(turn)-.052*r*ease(elapsed,.0,3.)
    y = cy+(ry+.91*width+thickness)*np.sin(turn)+.019*r*shear*ease(elapsed,.71,2.633)
    z = -.101+(peak+.101)*np.sin(r*1.613)+.0091*lip*r
    z += .012*np.sin(13.*theta-4.*r+phi)*r*r
    # The crown pulls into pointed tongues, leaving open windows above the rim.
    split = np.sin(8.*theta+phi)+.526*np.sin(19.*theta-phi+7.*r)+.62*shear
    cut = ease(r,.32,.897)*ease(split,-.296,.895)
    holes = ease(r,.224,.81)*ease(np.cos(theta*13.+11.*r+.57*phi)+.54*windward,.347,1.02)
    merge = 1.-ease(-outward,.18,.851)*ease(elapsed,.65,3.2)*r
    clarity = (.653+.097*r+.131*windward+.057*side)*(.861+.131*exterior)
    alpha = onset*clarity*merge*(1.-cut)*(1.-holes)
    air = np.clip(.121+.121*lip+.393*ease(r,.68,1.)+.121*np.sin(8.*r+theta*5.),.019,.852)
    return xyz(x,y,z),air,alpha


def belt(f):
    """The thigh cavities coalesce and the upper body then presses the lip out."""
    age = f-608.45
    zeta = np.linspace(0.,1.,14)[:,None]
    r = np.concatenate([zeta,zeta[::-1]])
    sign = np.where(np.arange(len(r))[:,None]<len(zeta),1.,-1.)
    a = np.linspace(0.,np.pi*2,137)[None,:]
    th = a+.097*np.sin(6.*a+age*.271)*r
    p = np.sin(7.*a+.523*age)+.56*np.sin(13.*a-age*.491)+.427*np.cos(24.*a+.69*age)
    cusp = np.maximum(0.,np.sin(5.*a-.558*age)+.52*np.cos(11.*a))**2
    gain = ease(age,.0,1.77)*ease(age,8.45,5.22)
    asym = np.cos(2.*a-.533*age)+.451*np.sin(3.*a+.371*age)
    reach = (.085+.162*ease(age,0.,5.62))*(1.+.139*p+.127*asym)
    shift = sign*(.00218+.0057*(1.-r))
    dist = reach*(1.-np.cos(1.628*r))
    x = -.031-.0435*age+(.137+dist+shift)*np.cos(th)+.074*r
    y = (.226+dist+shift)*np.sin(th)
    height = .041+gain*(.142+.045*p+.048*cusp+.032*np.sin(a)**2+.041*asym+.026*np.sin(a))
    z = -.154+(.154+height)*np.sin(r*1.659)+.0171*r*np.sin(16.*a+6.*r+age*.49)
    neck = ease(r,.354,.908)*ease(p,-.103,1.091)
    windows = ease(r,.261,.83)*ease(np.sin(17.*a-9.9*r+.313*age)+.575*asym,.295,1.037)
    airmix = np.clip(.161+.32*ease(r,.613,.973)-.119*p+.166*np.sin(11.*a-8.*r),.037,.802)
    alpha = gain*(.623+.095*p+.124*asym)*(.92+.08*sign)*(1.-neck)*(1.-windows)
    return xyz(x,y,z),airmix,alpha


class Ejecta:
    """A short, irregular rim sheet and the spray stripped from its edge."""
    def __init__(self,rng,frame,centre,radius,bearing,aperture,speed,up,duration,
                 strength,count,advect=-.73,flight=1.):
        self.frame = frame
        self.cx,self.cy = centre
        self.r = radius
        self.bearing = bearing
        self.arc = aperture
        self.speed = speed
        self.up = up
        self.duration = duration
        self.strength = strength
        self.advect = advect
        self.flight = flight
        self.noise = rng.uniform(-np.pi,np.pi)
        self.side = rng.uniform(-.41,.41)
        self.lifetime = rng.uniform(.076,.157)*flight
        self.threads = 0
        if frame<611.61:
            # An oblique foot strike opens the trailing fan much further than
            # the leading bank. Carry this bias into both sheets and droplets.
            flank = np.sign(self.cy)
            skew = np.sin(2.71*self.noise+.418*frame)
            swell = np.cos(3.17*self.noise+.661*frame)
            self.bearing += .258*swell+.083*skew
            self.arc *= 1.-.156*flank+.123*swell
            self.advect -= .253+.289*skew
            self.speed *= .988-.113*flank+.131*skew
            self.up *= .889+.146*flank+.096*swell
            self.strength *= .821+.132*swell
            self.duration *= .969+.17*skew
            self.lifetime *= .902+.122*swell
            self.threads = 1+int(skew>.177)
        elif frame<615.:
            self.threads = int(self.noise>-.48)
        self.halo = self.seed(rng,count)

    def origin(self,angle,offset,leading):
        direction = self.bearing+self.arc*angle
        c,s = np.cos(direction),np.sin(direction)
        h = self.noise+3.94*angle
        wobble = np.sin(h+.61*leading)+.581*np.sin(2.371*h-1.53*leading)
        x = self.cx+self.r*c+self.advect*offset
        y = self.cy+self.r*s+self.side*offset
        z = .012+.0091*wobble
        spread = self.speed*(1.+.18*wobble+.072*np.cos(19.*angle+self.noise))
        rise = self.up*(.847+.17*leading)*np.maximum(.43,1.+.18*wobble+.081*np.cos(21.*angle+self.noise))
        vx = spread*c+self.advect*.49
        vy = spread*s+self.side*.38
        return xyz(x,y,z),xyz(vx,vy,rise)

    def seed(self,rng,count):
        groups = max(3,count//17)
        k = rng.integers(0,groups,count)
        angle = rng.uniform(-1.14,1.14,groups)[k]+rng.normal(0.,.148,count)
        lead = np.clip(rng.uniform(.12,1.,groups)[k]+rng.normal(0.,.152,count),.0,1.)
        offset = (1.-lead)*self.duration
        pos,vel = self.origin(angle,offset,lead)
        pos += rng.normal(0.,[.011,.011,.009],pos.shape)
        vel += rng.normal(0.,[.253,.244,.341],vel.shape)*self.flight
        vel[:,2] += rng.uniform(.03,.682,count)*self.flight
        speed = rng.uniform(.82,1.24,groups)[k]
        vel *= speed[:,None]
        vel[:,2] = np.minimum(vel[:,2],4.54)
        radius = np.clip(rng.lognormal(-5.953,.534,count),.00066,.00539)
        radius *= (.821+.242*self.strength)*(.835+.316*lead)
        delay = np.maximum(.0,offset+rng.normal(.001,.0053,count))
        born = self.frame+HZ*delay
        grade = rng.uniform(.261,.893,count)
        drag = .354+.00228/radius
        return np.c_[pos,vel,radius,born,drag,grade]

    def filament(self,f,branch):
        """A short capillary ligament on an edge of the separating sheet."""
        r = np.linspace(0.,1.,17)[:,None]
        phi = np.linspace(0.,2.*np.pi,7)[None,:]
        phase = 1.911*self.noise+branch*2.31
        edge = (1.-2.*branch)*(.842+.196*np.sin(phase))
        angle = edge+.051*np.cos(3.73*r+phase)
        offset = self.duration*(1.013-r)*(.874+.097*np.sin(phase))
        age = (f-self.frame)/HZ-offset
        t = np.maximum(0.,age)
        p,v = self.origin(angle,offset,r)
        v[:,:,2] += .063+.272*r*r
        d = 1.124
        travel = -np.expm1(-t*d)/d
        p += v*travel[:,:,None]
        p[:,:,2] -= GRAVITY/d*(t-travel)
        tangent = unit(np.gradient(p,axis=0))
        lateral = unit(np.cross(tangent,[0.,0.,1.]))
        cross = np.cross(tangent,lateral)
        k = np.sin(24.7*r+phase+6.136*t)+.368*np.sin(11.02*r-phase)
        radius = (.00291-.00122*r+.0013*k+.00174*ease(r,.897,1.))
        radius *= 1.-.43*ease(t,.036,.129)
        n = np.cos(phi)[:,:,None]*lateral+np.sin(phi)[:,:,None]*cross
        point = p+radius[:,:,None]*n
        vanish = self.lifetime+.051+.019*np.sin(phase)
        broken = ease(t,.042,.143)*ease(k,.063,-.631)
        weight = ease(age,.001,.014)*ease(t,vanish+.026,vanish-.017)
        weight *= (.815-.087*np.sin(phase))*(1.-broken)*ease(r,1.057,.951)
        colour = .452+.139*r+.115*k+.097*np.sin(phi+phase)
        return point,colour,weight+np.zeros_like(phi)

    def membrane(self,f):
        r = np.linspace(0.,1.,13)[:,None]
        angle = np.linspace(-1.,1.,15)[None,:]
        lobe = np.sin(6.22*angle+self.noise)+.42*np.cos(13.4*angle-self.noise)
        offset = self.duration*(1.-r)+.0022*lobe
        age = (f-self.frame)/HZ-offset
        a = np.maximum(age,0.)
        p,v = self.origin(angle,offset,r)
        d = .947
        travel = -np.expm1(-d*a)/d
        p += v*travel[:,:,None]
        p[:,:,2] -= (GRAVITY/d)*(a-travel)
        p[:,:,2] += .0051*np.sin(17.*angle+self.noise+16.*r)
        # Thin sectors tear before the denser rim. The centre of each sector
        # has a clearer, refracting core than its newly aerated tips.
        breakup = self.lifetime*(.86+.177*lobe+.13*r)
        alpha = ease(age,-.002,.012)*ease(age,breakup+.044,breakup-.016)*self.strength
        alpha *= .571+.281*r
        alpha *= 1.-ease(np.sin(r*9.+lobe*3.+self.noise),.311,.971)*ease(age,.035,.126)
        alpha *= .853+.147*np.cos(self.noise+2.16*angle-.817*r)
        bright = np.clip(.134+.306*np.abs(angle)**3+.217*r+.117*lobe+.091*np.sin(r*14.+lobe),.037,.932)
        return p,bright,alpha


class Entry:
    def __init__(self):
        rng = np.random.default_rng(811443)
        self.lobes = []
        self.rand = rng.uniform
        def launch(*args,**kwargs):
            self.lobes.append(Ejecta(rng,*args,**kwargs))
        for side in [-1,1]:
            # Toes, heel and calf produce successive fronts. Leading and
            # trailing banks have different angular spreads and heights.
            hit = contact(side)
            bank = np.pi*.5*side
            for i,(lag,turn,rate,up,n) in enumerate([
                    (.0,1.34,1.83,2.37,89),(.08,.46,1.16,2.91,109),
                    (.22,-.65,1.72,2.51,83),(.38,-1.41,1.14,1.734,62),
                    (.61,2.29,1.24,1.61,54),(1.10,.939,1.462,2.08,81),
                    (1.63,.145,1.891,2.354,99),(2.08,-.81,1.613,1.796,64),
                    (2.51,1.169,1.314,2.222,78),(3.06,.217,1.524,2.311,75),
                    (3.43,-1.162,1.742,2.138,64)]):
                birth = hit+lag+self.rand(.0,.148)
                x,y,rx,ry = section(birth,side)
                launch(birth,(x,y),.5*(rx+ry)+.014,bank+turn*side+self.rand(-.16,.152),
                       self.rand(.194,.434),rate*self.rand(.814,1.15),
                       up*self.rand(.844,1.126)*(1.+.068*side),self.rand(.043,.097),
                       self.rand(.606,.964),n,advect=self.rand(-1.14,-.21))
            # Interrupted outward sheets along the thighs and waistband.
            for i in range(6):
                birth = 608.41+i*.491+self.rand(-.193,.21)
                x,y,_,_ = section(birth,side)
                launch(birth,(x,y),.102,bank+self.rand(-1.18,1.031),
                       self.rand(.192,.571),self.rand(1.024,2.116),
                       self.rand(1.688,3.28),self.rand(.067,.165),self.rand(.61,.958),
                       int(self.rand(82,143)),advect=self.rand(-1.268,-.526))
            # Hands strike much later, roughly 65 centimetres from the centre.
            for i in range(3):
                turn = (-1.016,.13,1.44)[i]+self.rand(-.19,.21)
                launch(611.649+.115*i-.09*side,(-.568-.033*side,.674*side),.067,
                       bank+turn,self.rand(.312,.635),self.rand(.67,1.36),
                       self.rand(1.12,2.228),self.rand(.036,.099),.67,65,
                       advect=-.55,flight=.796)
        # Closing cavity and a much smaller wake on resurfacing.
        for i in range(7):
            launch(614.987+.654*i,(-.262+.028*np.cos(i),.032*np.sin(i)),
                   .103,2.41*i,.419,self.rand(.37,.978),self.rand(1.151,2.317),
                   self.rand(.061,.109),.569,77,advect=-.265,flight=.921)
        for i in range(4):
            f = 630.79+.522*i
            x,y,_ = head(f)
            launch(f,(x,y),.116,1.57*i+.143,.37,self.rand(.452,.884),
                   self.rand(.391,.827),.053,.485,28,advect=-.318,flight=.415)
        self.spray = np.vstack([e.halo for e in self.lobes])
        self.retained = np.load(ROOT/'geometry'/'spray'/'wave_rings'/'spray.npy')

    def fresh(self,batch):
        f = batch.frame
        if f<=612:
            for side in (-1,1):
                batch.patch(crown,side)
        if 608<=f<=617:
            batch.patch(belt)
        for plume in self.lobes:
            if plume.frame<=f<plume.frame+HZ*(plume.duration+plume.lifetime+.114):
                batch.patch(plume.membrane)
                for k in range(plume.threads):
                    batch.patch(plume.filament,k)
        age = (f-self.spray[:,7])/HZ
        active = (age>=-.004)&(age<1.02)
        rows = self.spray[active]
        if not len(rows):
            return
        t = age[active]
        d = rows[:,8]
        decay = np.exp(-d*t)
        travel = (1.-decay)/d
        p = rows[:,:3]+rows[:,3:6]*travel[:,None]
        u = rows[:,3:6]*decay[:,None]
        p[:,2] -= (GRAVITY/d)*(t-travel)
        u[:,2] -= GRAVITY*travel
        scale = ease(t,-.007,.013)*ease(p[:,2],-.037,.023)
        scale *= 1.-.304*ease(-u[:,2],.64,2.79)*ease(t,.142,.481)
        radius = rows[:,6]*scale
        alpha = .762+.202*rows[:,9]-.267*ease(t,.273,.746)
        batch.particles(p,u,radius,rows[:,9],alpha)

    def legacy(self,batch,ob):
        """Keep the simulated trajectory and measured velocity of each old drop.

        Launch times identify spray stripped from the previous early resurfacing.
        Suppressing that spray by source avoids deleting drops in mid-flight.
        """
        frame = batch.frame
        me = ob.data
        p = read(me.shape_keys.key_blocks['Surface'].data)
        u = (read(me.shape_keys.key_blocks['Flow'].data)-p)*HZ
        p[:,:2] *= -1.
        u[:,:2] *= -1.
        r = read(me.attributes['bead'].data,'value',1).ravel()
        source = self.retained
        age = (frame-1)/HZ-source[:,7]
        ids = np.flatnonzero((age>=-.004)&(age<1.27))
        t,d = age[ids],source[ids,8]
        travel = (1.-np.exp(-d*t))/d
        height = source[ids,2]+source[ids,5]*travel-GRAVITY/d*(t-travel)
        ids = ids[(height>-.041)&(height<2.691)]
        n = len(ids)
        tail = min(1.,(648-frame)*.128)
        assert np.allclose(r[:n],source[ids,6]*tail,atol=1.e-6)
        spray = source[ids]
        fx,fy,fz = head(spray[:,7]*HZ+1.)
        dist = np.hypot(fx+spray[:,0],fy+spray[:,1])
        early = ease(fz,.139,-.031)*np.exp(-(dist/.537)**4)
        # Persistent variations in size, aeration and reflectivity.
        seed = .5+.5*np.sin(ids*7.43+np.sin(ids*4.37)*9.3)
        air = np.full(len(p),-.248)
        alpha = np.full(len(p),.644)
        air[:n] = .253+.512*seed
        alpha[:n] = (.764+.166*seed)*(1.-.87*early)
        r[:n] *= (.624+.29*seed)*(1.-.77*early)
        r[n:] *= .742
        batch.particles(p,u,r,air,alpha)

    def trim(self,frame,ob):
        """Reduce the old upward-moving skin where the new swimmer is below it."""
        x,y,z = head(frame)
        submerged = ease(z,.134,-.027)
        if submerged<=.0:
            return
        me = ob.data
        p = read(me.vertices)
        dist = np.hypot(x+p[:,0],y+p[:,1])
        mask = submerged*np.exp(-(dist/.471)**4)
        skin = me.attributes['skimming'].data
        weight = read(skin,'value',1).ravel()
        write(skin,weight*(1.-.899*mask),'value')
        me.update()


def optics(spray):
    """Thin refracting water with fine entrainment on upward-facing rims."""
    mat = bpy.data.materials.new(AEROSOL if spray else WALL)
    mat.use_nodes = True
    mat.diffuse_color = (.48,.71,.764,1.)
    mat.cycles.emission_sampling = 'NONE'
    mat.node_tree.nodes.clear()
    g = Graph(mat.node_tree)
    packed = g.node('ShaderNodeAttribute',-2084,686,'Air, coverage, radius',attribute_name=PROP)
    parts = g.node('ShaderNodeSeparateXYZ',-1868,699)
    g.set(parts,0,packed.outputs['Vector'])
    air,weight = parts.outputs[0],parts.outputs[1]
    if spray:
        bubble = g.math('LESS_THAN',-1631,963,air,0.)
        ior = g.math('MULTIPLY_ADD',-1396,936,bubble,-.583,1.333,label='Air below the surface')
        grade = g.math('ABSOLUTE',-1627,668,air)
    else:
        grade,ior = air,1.333
    facing = g.call('ShaderNodeLayerWeight',-1607,364,{0:.482},out='Facing')
    coord = g.node('ShaderNodeNewGeometry',-1892,-116).outputs['Position']
    noise = g.call('ShaderNodeTexNoise',-1627,-106,
                  {'Vector':coord,'Scale':118.2 if spray else 71.7,'Detail':2.17,'Roughness':.569},
                  'Capillary texture',out='Fac')
    normal = g.call('ShaderNodeBump',-1364,-85,
                    {'Height':noise,'Strength':.24,'Distance':.00083 if spray else .00203})
    glint = g.math('MULTIPLY_ADD',-1370,338,facing,.391,.082,label='Grazing light')
    strength = g.math('MULTIPLY_ADD',-1108,374,grade,.544 if spray else .462,glint)
    foam = g.math('MULTIPLY_ADD',-1346,654,grade,.836 if spray else 1.113,.135 if spray else -.17)
    matte = g.math('MULTIPLY_ADD',-1087,728,noise,.286,foam,label='Aerated edges')
    density = g.math('MULTIPLY_ADD',-1065,1151,facing,.207,.785 if spray else .85)
    alpha = g.math('MULTIPLY',-603,1058,density,weight)
    clear = g.call('ShaderNodeBsdfGlass',-776,607,
                 {'Color':(.876,.959,.974,1.),'IOR':ior,'Roughness':.056,'Normal':normal},
                 'Refracted pool')
    white = g.call('ShaderNodeBsdfPrincipled',-768,234,
                  {'Base Color':(.662,.827,.864,1.),'Roughness':.133,'Coat Weight':.242,
                   'IOR':1.333,'Transmission Weight':.321,'Emission Color':(.79,.912,1.,1.),
                   'Emission Strength':strength,'Normal':normal},'Light scattered by air')
    water = g.call('ShaderNodeMixShader',-431,579,{0:matte,1:clear,2:white})
    shadow = g.node('ShaderNodeLightPath',-342,1506).outputs['Is Shadow Ray']
    transmitted = g.call('ShaderNodeBsdfTransparent',-207,352,
                         {0:(.902,.953,.967,1.) if spray else (.776,.88,.901,1.)})
    shaded = g.call('ShaderNodeMixShader',86,607,{0:shadow,1:water,2:transmitted})
    transparent = g.call('ShaderNodeBsdfTransparent',39,909,{0:(1.,1.,1.,1.)})
    output = g.call('ShaderNodeMixShader',357,791,{0:alpha,1:transparent,2:shaded})
    g.set(g.node('ShaderNodeOutputMaterial',615,788),'Surface',output)
    return mat


def water_geometry(wall,mist):
    """Keep small points, realize the larger ballistic drops as moving ellipsoids."""
    g = Graph.modifier('Flying rings • fragments, droplets and entrained air')
    base = g.node('NodeGroupInput',-1394,647).outputs[0]
    prop = g.field(PROP,-1637,131)
    parts = g.node('ShaderNodeSeparateXYZ',-1385,192,'Air, coverage, radius')
    g.set(parts,0,prop)
    r = parts.outputs['Z']
    select = g.math('GREATER_THAN',-1156,132,r,0.)
    split = g.node('GeometryNodeSeparateGeometry',-905,583,domain='POINT')
    g.set(split,'Geometry',base)
    g.set(split,'Selection',select)
    skin = g.call('GeometryNodeSetMaterial',1279,988,
                  {'Geometry':split.outputs['Inverted'],'Material':wall},'Curved water skins')
    large = g.math('GREATER_THAN',-899,24,r,.00186)
    lofted = g.math('GREATER_THAN',-910,-182,parts.outputs['X'],0.)
    realized = g.math('MULTIPLY',-679,106,large,lofted)
    tier = g.node('GeometryNodeSeparateGeometry',-416,525,domain='POINT')
    g.set(tier,'Geometry',split.outputs['Selection'])
    g.set(tier,'Selection',realized)
    fine = g.call('GeometryNodeMeshToPoints',618,665,
                  {'Mesh':tier.outputs['Inverted'],'Radius':r},'Mist and bubble trails')
    tiny = g.call('GeometryNodeSetMaterial',1286,654,{'Geometry':fine,'Material':mist})
    vel = g.field(VELOCITY,-1397,-476)
    speed = g.vec('LENGTH',-1152,-470,vel)
    raw = g.math('MULTIPLY_ADD',-916,-439,speed,.301,1.)
    stretch = g.math('MINIMUM',-703,-414,raw,2.438)
    inv = g.math('POWER',-455,-266,stretch,-.3333333)
    short = g.math('MULTIPLY',-194,-233,r,inv)
    long = g.math('MULTIPLY',54,-337,short,stretch)
    dims = g.call('ShaderNodeCombineXYZ',318,-261,{0:short,1:short,2:long},'Conserve volume')
    along = g.call('FunctionNodeAlignRotationToVector',248,-528,{'Vector':vel},
                   'Align to instantaneous velocity',axis='Z')
    sphere = g.call('GeometryNodeMeshIcoSphere',-197,87,{'Radius':1.,'Subdivisions':2})
    smooth = g.call('GeometryNodeSetShadeSmooth',40,104,
                     {'Geometry':sphere,'Shade Smooth':True},domain='FACE')
    cast = g.call('GeometryNodeInstanceOnPoints',688,334,
                  {'Points':tier.outputs['Selection'],'Instance':smooth,
                   'Scale':dims,'Rotation':along},'Ballistic drops')
    solid = g.call('GeometryNodeRealizeInstances',999,327,{'Geometry':cast})
    drop = g.call('GeometryNodeSetMaterial',1286,317,{'Geometry':solid,'Material':mist})
    join = g.node('GeometryNodeJoinGeometry',1572,793)
    for site in (skin,tiny,drop):
        g.set(join,0,site)
    return g.output(join.outputs[0],1806,813)


def install(ob,group,batch):
    """Rebuild the timed datablock in place, retaining its original exposure."""
    p,u,shading,tris = batch.finish()
    me = ob.data
    assert me.users==1 and len(ob.modifiers)==1
    keys = me.shape_keys
    meta = (keys.name,keys.animation_data.action,keys.animation_data.action_slot)
    ob.shape_key_clear()
    me.clear_geometry()
    me.vertices.add(len(p))
    write(me.vertices,p)
    if len(tris):
        me.loops.add(3*len(tris))
        me.polygons.add(len(tris))
        write(me.loops,tris,'vertex_index','i')
        write(me.polygons,3*np.arange(len(tris),dtype='i'),'loop_start','i')
        write(me.polygons,np.ones(len(tris),bool),'use_smooth',bool)
    me.update(calc_edges=True)
    attribute(me,PROP,shading)
    attribute(me,VELOCITY,u)
    ob.shape_key_add(name='Surface',from_mix=False)
    slide = ob.shape_key_add(name='Flow',from_mix=False)
    slide.slider_min = -1.
    write(slide.data,p+u/HZ)
    new = me.shape_keys
    new.name = meta[0]
    ad = new.animation_data_create()
    ad.action = meta[1]
    ad.action_slot = meta[2]
    ob.modifiers[0].node_group = group
    return len(p),len(tris)


def apply(sc):
    """Fit the entry to PEARL once. All playback data is saved in the scene."""
    sea = sc.objects[SEA]
    if sea.modifiers.get(MOTION) is not None:
        raise RuntimeError('Entry 443 is already installed')
    frames = range(605,648)
    objects = [sc.objects[DROPS+('%04d'%f)] for f in frames]
    event = Entry()
    grid = wake(sea)
    group = water_geometry(optics(False),optics(True))
    pts = faces = 0
    for f,ob in zip(frames,objects):
        batch = SurfaceBatch(f)
        event.fresh(batch)
        event.legacy(batch,ob)
        n,m = install(ob,group,batch)
        pts += n
        faces += m
        if f>605:
            event.trim(f,sc.objects[SKIN+('%04d'%f)])
    return {'water_sites':grid,'exposures':len(frames),'launches':len(event.spray),
            'points':pts,'triangles':faces,'objects_added':0}
