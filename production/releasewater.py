"""Contact sheets and broken rim jets for the three late toboggan exits.

A bake-time addition for PEARL. The existing slide-water mesh carries the
samples. Its last modifier reads the exposure and the derivative of each
surface or drop within that exposure. No handler, external cache or custom
shader is needed to play or render the resulting Blender file.
"""
from pathlib import Path
import numpy as np
import bpy

ROOT = Path(__file__).resolve().parent
BED = 'Fed sheets on the toboggans'
PASS = 'Release • wake from the brass'
BANK = 'Release sample '
SHEEN = 'Lace and entrained air'
LINE = 'Release • edges of the film'
GLASS = 'Release • water under the rider'
MIST = 'Release • airborne spray'
FPS = 24.
# Rail, origin, heading, plate height and length, performance, visible interval.
EXITS = {
    1: (11.735,81.2,-np.pi*.5,5.010,6.52,'featured',1,721,735),
    5: (23.97,64.01,0.,4.92,6.11,'featured',2,1118,1152),
    3: (23.97,45.33,0.,4.85,6.,'action',8,1320,1348),
}
COLUMNS = 9
CARRIERS = 32
SAMPLES = 34
RINGS = CARRIERS*(SAMPLES+1)
SHEET = RINGS*COLUMNS
DROPS = 5320
STRIDE = SHEET+DROPS


def ease(x, lo, hi):
    t = np.clip((x-lo)/(hi-lo), 0., 1.)
    return t*t*(3.-2.*t)


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1.e-9)


class Exit:
    """Native coordinates are along and across the lip, measured in metres."""
    def __init__(self, station):
        self.number = station
        x,y,angle,h,d,key,actor,self.begin,self.end = EXITS[station]
        co,si = np.cos(angle), np.sin(angle)
        self.basis = np.array([[co,si,0.],[-si,co,0.],[0.,0.,1.]])
        self.origin = np.array([x+d*co,y+d*si,0.])
        self.curb = .414 if station==1 else .364
        self.length = d
        self.bend = (h-.148)/((.085*.5+.629-.085+.371*.5)*.371*d*d)
        with np.load(ROOT/'geometry'/'perf'/(key+'_touch.npz')) as data:
            assert data['types'][actor]=='rider'
            joints = self.local(data['p'][actor])
        p = joints[:,0,:]
        k, = np.flatnonzero((p[:-1,0]<0.) & (p[1:,0]>=0.) &
                            (p[1:,2]>.19) & (p[1:,2]<.34))
        self.cross = 1+k-p[k,0]/(p[k+1,0]-p[k,0])
        self.speed = FPS*(p[k+1,0]-p[k,0])
        assert 8.7 < self.speed < 9.65
        self.pelvis = p
        self.seconds = (np.arange(len(p))+1-self.cross)/FPS
        self.hip = .060+.475*abs(joints[k,9,1]-joints[k,10,1])
        self.floor = .091 if station==3 else .107
        self.lift = self.pose(0.,2)-self.floor
        assert .139 < self.lift < .19
        # The first true water contact follows the seat below the surface.
        a = np.flatnonzero((p[:-1,2]>self.floor)&(p[1:,2]<=self.floor)&
                           (self.seconds[:-1]>.06)&(self.seconds[:-1]<.3))[0]
        self.impact = self.seconds[a]+(self.floor-p[a,2])/(p[a+1,2]-p[a,2])/FPS
        self._streams()
        self._cast()
        self._tears()

    def local(self, p):
        return (p-self.origin)@self.basis.T

    def world(self, p):
        return p@self.basis+self.origin

    def pose(self, t, axis=0):
        return np.interp(t,self.seconds,self.pelvis[:,axis])

    def plate(self, x):
        q = np.clip(x,-.371*self.length,0.)
        return .148+self.bend*q*(x-.5*q), self.bend*q

    def intensity(self, f):
        rise = 2.52 if self.number==1 else 4.55
        return ease(f,self.begin-.6,self.begin-.6+rise)*ease(f,self.end+.6,self.end-4.6)

    def _streams(self):
        """A stretched central film flanked by fast shoulders and narrow cords.

        Each row represents a later launch. Width, speed and air entrainment
        vary both across the film and along its rolling edge.
        """
        rng = np.random.default_rng(641203+self.number)
        # lateral position, half width, thickness, tilt, upward and lateral
        # impulse, time of first release, speed ratio, launch span, foam.
        bank = np.array([
            [.15,.033,.0029,.07,.063,.025,-.002,1.002,.166,.096],
            [.53,.039,.0036,.16,.135,.068,-.005,.990,.201,.143],
            [.80,.023,.0049,.46,.335,.203,-.009,.996,.149,.208],
            [1.01,.039,.0053,.81,.674,.482,-.013,.987,.155,.287],
            [1.26,.024,.0032,.51,.851,.754,-.009,.932,.129,.235],
            [1.43,.017,.0031,.83,1.44,.944,.002,.906,.123,.297],
            [1.15,.006,.0049,.62,1.88,.785,-.009,.964,.082,.467],
            [.91,.008,.0046,.76,1.14,.615,-.003,.853,.131,.442],
            [1.03,.005,.0036,.75,.58,.727,-.023,1.035,.111,.624],
            [1.32,.004,.0031,.31,.67,1.63,-.014,.901,.108,.514],
            [1.38,.006,.0047,.95,1.39,1.17,-.015,.821,.083,.562],
            [.84,.003,.0025,.69,1.69,.933,.004,.947,.107,.553],
            [1.09,.005,.0038,.79,2.16,1.29,.004,.777,.068,.681],
            [1.49,.026,.0023,.42,.28,.265,0.,.489,.282,.177],
            [1.71,.006,.0046,.33,.21,.144,0.,.527,.278,.424],
            [1.94,.011,.0037,.12,.157,.079,0.,.445,.287,.276],
        ])
        table = np.repeat(bank,2,axis=0)
        assert len(table)==CARRIERS
        self.side = np.tile([-1.,1.],len(bank))[:,None]
        self.outer = np.arange(CARRIERS)[:,None]>=26
        self.core = np.arange(CARRIERS)[:,None]<6
        self.cord = (np.arange(CARRIERS)[:,None]>=12)&~self.outer
        table[:,0] += rng.normal(0.,.024,len(table))
        table[:,1:3] *= rng.uniform(.83,1.147,(len(table),2))
        table[:,3:6] *= rng.uniform(.823,1.182,(len(table),3))
        table[:,6] += rng.uniform(-.003,.0027,len(table))
        table[:,7] *= rng.uniform(.974,1.016,len(table))
        self.table = [v[:,None] for v in table.T]
        self.phase = rng.uniform(0.,np.pi*2,(CARRIERS,1))
        self.dist = np.linspace(0.,1.,SAMPLES)[None,:]
        th = np.linspace(0.,np.pi*2,COLUMNS)
        self.y_ring = np.cos(th)[None,None,:]
        self.z_ring = np.sin(th)[None,None,:]

    def streams(self, t):
        arm,w,depth,tilt,dz,dy,delay,speed,span,foam = self.table
        u = self.dist
        seed = self.phase
        sg = self.side
        # Water entrained by the seat can briefly approach the rider speed,
        # while the water next to the rails is still a gravity-fed runnel.
        discharge = delay+span*(.74*u+.26*u*u)
        age = t-discharge
        age = np.where(self.outer,.246-.312*u,age)
        release = np.where(self.outer,t-age,discharge)
        slow = 3.87+.266*np.sin(2.31*seed)
        retention = np.exp(-np.maximum(release,0.)/.081)
        v = slow+(self.speed*speed-slow)*retention
        v = np.where(self.outer,self.speed*speed,v)
        disturbed = np.exp(-((release-.011)/.060)**2)
        r = 65.1*release+seed
        lobe = np.sin(r)+.49*np.sin(1.939*r+seed)+.213*np.cos(4.47*r-2.*seed)
        fine = np.sin(2.14*r+.71*seed)*np.cos(3.535*r)
        flow = np.maximum(age,0.)
        on_plate = np.minimum(age,0.)
        x = self.pose(on_plate)+flow*v
        x = np.where(self.outer,age*v,x)
        h,slope = self.plate(x)
        # Smoothly accelerate the last two centimetres across the tangent.
        edge = ease(x,-.126,.072)
        shoulder = ease(arm,.48,1.08)
        excitation = .28+.72*disturbed
        amplitude = (.004+.013*shoulder)*(.39+.61*edge)
        q = arm*self.hip
        q = np.where(self.outer,q+.028*disturbed,q)
        q += .008*np.sin(13.*x+seed)*ease(-x,.0,.56)
        q += dy*flow*(.72+.28*disturbed)+amplitude*(.69*lobe+.22*fine)
        y = sg*q+.0067*np.sin(9.3*x+seed)+self.pose(np.clip(release,-.052,.082),1)
        # The ends remain in the wet cloth at release. Other strands roll up
        # and out as pressure is relieved. Downward acceleration is 9.81 m/s².
        raised = (.012+.033*shoulder)*disturbed
        launch_h = .1585+raised+.004*lobe
        launch_h = np.where(self.core,self.lift-.004+.0063*arm,launch_h)
        launch_h = np.where(self.outer,.167+.043*disturbed+.0045*lobe,launch_h)
        lift = dz*excitation
        lift = np.where(self.outer,dz+.249*disturbed,lift)
        z = h+launch_h-.148+lift*flow-4.905*flow*flow
        z += .0075*lobe*(.3+shoulder)*edge+.0036*fine
        z += (.025*shoulder+.004)*disturbed*(1.-edge)
        # As the seat approaches the receiving pool it outruns the trailing
        # film. Capillary necks break at different ages across the two banks.
        # The remaining short ends lag and curl down into the ordinary fall.
        rip = 112.*release+seed+.69*np.sin(32.1*release+seed)
        phase = ease(t,self.impact-.075,self.impact-.003)
        tension = np.where(self.outer,0.,phase*ease(flow,.012,.110))
        neck = .57+.31*np.sin(1.326*rip+seed)+.227*np.cos(2.52*rip)
        limit = self.impact-.049+.0146*np.sin(seed+.831*rip)+.006*np.cos(2.11*rip)
        torn = 1.-ease(tension*(.58+neck),.473,1.02)
        torn *= 1.-np.where(self.outer,0.,phase*ease(flow,limit-.031,limit+.012))
        sag = tension*np.clip((flow-.063)*.874,0.,.102)
        z -= sag*(.76+.37*neck)
        x -= 1.21*sag
        y += sg*tension*.023*np.sin(rip*1.37+seed)
        # Thin film pulled into crests. Changes of thickness and twist follow
        # the individual parcels downstream, so a crest moves with the water.
        twist = sg*(tilt+.203*np.sin(rip)+.13*lobe+.067*np.sin(4.8*rip))
        pull = np.maximum(.39,1.-.36*ease(flow,.024,.186))
        chop = np.clip(.91+.271*np.cos(rip)+.184*np.sin(2.79*rip)+.136*fine,.12,1.48)
        front = ease(u,-.015,.055)*ease(u,1.012,.864)
        fade = np.where(self.outer,1.,ease(release,.223,.092))
        taper = (.094+.906*front)*(.025+.975*fade)
        # A few separated ligaments neck down until the ends pinch off.
        weak = np.where(self.cord,.36+.64*ease(np.sin(1.49*rip+seed),-.984,-.287),1.)
        width = w*chop*pull*taper*weak
        thickness = depth*(.84+.125*lobe+.124*fine)*taper*weak*pull
        width *= (.225+.775*torn)*(1.-.382*tension)
        thickness *= .441+.559*torn
        axis = np.stack((x,y,z),axis=2)
        forward = unit(-np.gradient(axis,axis=1))
        lateral = unit(np.cross([0.,0.,1.],forward))
        above = unit(np.cross(forward,lateral))
        c = np.cos(twist)[:,:,None]
        s = np.sin(twist)[:,:,None]
        across = lateral*c+above*s
        normal = above*c-lateral*s
        bend = .134*width*np.sin(.754*rip)
        radial_y = width[:,:,None]*self.y_ring
        radial_z = thickness[:,:,None]*self.z_ring+bend[:,:,None]*self.y_ring**2
        points = axis[:,:,None,:]+radial_y[:,:,:,None]*across[:,:,None,:]+radial_z[:,:,:,None]*normal[:,:,None,:]
        # A soft edge follows the cylindrical bend and catches the reflected roof.
        rim = abs(self.y_ring)**5
        aeration = np.clip(foam*(.851+.238*lobe+.271*fine)+.139*shoulder*disturbed,.041,.928)
        brightness = np.clip(aeration[:,:,None]+rim*(.19+.18*chop[:,:,None]),0.,.984)
        strength = np.where(self.outer,np.ones_like(x),ease(x,-2.333,-.572)*ease(release,.209,.129))
        strength *= ease(z,-.071,.028)*torn
        active = (strength>.008)&(width>.00016)
        return points,brightness,strength,active

    def _cast(self):
        """Cast small families from the pressure ridges and from re-entry."""
        rng = np.random.default_rng(781030+self.number)
        n = DROPS
        roll = rng.uniform
        normal = rng.normal
        pos = np.zeros((n,3))
        jet = np.zeros_like(pos)
        launch = np.zeros(n)
        def families(k, low, high, count, jitter):
            group = rng.integers(0,count,k)
            sg = rng.choice([-1.,1.],count)[group]
            birth = roll(low,high,count)[group]+normal(0.,jitter,k)
            def sample(a,b,sigma):
                return roll(a,b,count)[group]+normal(0.,sigma,k)
            return birth,sg,sample
        # A cast from a wet rail inherits the plate's downhill tangent.
        i,j = 0,1280
        t,sg,r = families(j-i,-.224,-.003,64,.0058)
        x = self.pose(t)+r(-.033,.131,.016)
        z,slope = self.plate(x)
        y = sg*(self.hip+r(-.022,.047,.012))
        v = r(5.61,9.93,.49)
        pos[i:j] = np.c_[x,y,z+r(.023,.081,.011)]
        jet[i:j] = np.c_[v,sg*r(.335,1.574,.221),v*slope+r(.59,2.24,.259)]
        launch[i:j] = t
        # A ligament tears from a free edge, then fragments independently.
        i,j = j,3150
        t,sg,r = families(j-i,-.020,.137,83,.0061)
        w = np.exp(-((t-.008)/.084)**2)
        x = r(.001,.054,.012)
        y = sg*(self.hip+r(-.039,.097,.011))
        pos[i:j] = np.c_[x,y,r(.165,.228,.012)]
        jet[i:j] = np.c_[r(3.32,4.806,.334)+w*r(2.016,5.417,.664),
                         sg*r(-.094,1.636,.215),r(.294,1.422,.312)+w*r(.051,1.061,.165)]
        launch[i:j] = t
        # Once the descending hip reaches sea level it drives a low trailing fan.
        i,j = j,4320
        t,sg,r = families(j-i,self.impact-.006,self.impact+.147,58,.0065)
        x = self.pose(t)+r(-.149,.157,.032)
        y = self.pose(t,1)+sg*r(.113,.244,.017)
        pos[i:j] = np.c_[x,y,r(.009,.063,.019)]
        jet[i:j] = np.c_[r(1.74,6.81,.613),sg*r(.657,2.428,.379),r(.65,2.64,.396)]
        launch[i:j] = t
        # Unpressurised scatter at the two rails continues between bursts.
        i,j = j,n
        t,sg,r = families(j-i,(self.begin-self.cross)/FPS-.235,
                          (self.end-self.cross)/FPS,137,.014)
        pos[i:j] = np.c_[r(.008,.064,.009),sg*r(.211,self.curb-.01,.01),r(.159,.188,.009)]
        jet[i:j] = np.c_[r(3.787,5.462,.32),sg*r(-.061,.482,.116),r(-.104,.746,.188)]
        launch[i:j] = t
        # Linear air drag varies with diameter. Solve first contact against the
        # brass, the curb or the pool, never reviving a drop once it has struck.
        radii = np.clip(rng.lognormal(-6.044,.482,n),.00072,.00546)
        self.drag = .258+.00209/radii
        self.radius = radii
        self.jet = jet
        self.source = pos
        self.launch = launch
        self.lace = roll(.153,.843,n)
        self.life = np.zeros(n)
        for dt in np.arange(0.,.843,1./288):
            p,_v = self.ballistic(np.full(n,dt))
            bed = self.plate(p[:,0])[0]
            floor = np.where(p[:,0]<0.,bed+np.where(abs(p[:,1])>self.curb,.152,.002),-.016)
            self.life += ((self.life>dt-.00001)&(p[:,2]>=floor))/288.

    def ballistic(self, age):
        d = self.drag
        e = np.exp(-d*age)
        interval = (1.-e)/d
        p = self.source+self.jet*interval[:,None]
        p[:,2] -= 9.81/d*(age-interval)
        v = self.jet*e[:,None]
        v[:,2] -= 9.81*interval
        return p,v

    def _tears(self):
        # Small packets leave the actual rims as they neck. They continue
        # on independent trajectories, accompanied by a low jet from the
        # wet seat. A second random stream keeps the initial contact intact.
        rng = np.random.default_rng(9357+self.number)
        bursts = []
        for family in range(57):
            n = int(rng.integers(12,31))
            if family<36:
                s = self.impact-rng.uniform(.015,.067)
                line = int(rng.integers(4,24))
                k = int(rng.integers(2,17))
                def point(t):
                    return self.streams(t)[0][line,k,:-1].mean(axis=0)
                p = point(s)
                v = (p-point(s-.00125))/.00125
                v[0] = np.clip(v[0],3.225,7.43)
                v[1] = np.sign(p[1])*rng.uniform(.27,1.46)
                v[2] = np.clip(v[2],-1.42,.74)+rng.uniform(.0,.651)
            else:
                s = self.impact+rng.uniform(-.034,.056)
                side = rng.choice([-1.,1.])
                p = np.array([self.pose(s)-rng.uniform(.022,.145),
                              side*rng.uniform(.085,.256),rng.uniform(.008,.039)])
                v = np.array([rng.uniform(.719,4.245),side*rng.uniform(.57,2.123),
                              rng.uniform(.924,2.752)])
            q = p + rng.normal(0.,[.014,.009,.008],(n,3))
            u = v + rng.normal(0.,[.472,.326,.292],(n,3))
            time = np.maximum(s+rng.normal(0.,.004,n),self.impact-.067)
            size = np.clip(rng.lognormal(-5.651,.422,n),.00141,.00672)
            bursts.append(np.c_[q,u,time,size,rng.uniform(.34,.95,n)])
        self.bursts = np.vstack(bursts)

    def _free(self,t,opacity,a,b,c,active):
        q = self.bursts
        age = t-q[:,6]
        tau = -np.expm1(-age*1.047)/1.047
        p = q[:,:3]+q[:,3:6]*tau[:,None]
        v = q[:,3:6]*np.exp(-age[:,None]*1.047)
        p[:,2] -= (9.81/1.047)*(age-tau)
        v[:,2] -= 9.81*tau
        r = q[:,7]*ease(age,0.,.016)*ease(p[:,2],-.012,.021)
        which = np.flatnonzero((age>0.)&(age<.672)&(r>.00015))
        dst = np.flatnonzero(~active)[:len(which)]
        assert len(dst)==len(which)
        a[SHEET:][dst] = self.world(p[which])
        b[SHEET:][dst] = (v[which]@self.basis)/FPS
        c[SHEET:,0][dst] = q[which,8]
        c[SHEET:,1][dst] = opacity
        c[SHEET:,2][dst] = r[which]
        return len(dst)

    def bake(self, frame, data):
        # Three equal banks hold shutter centre, movement per frame and
        # optical properties. Rows of zeros separate the closed cross sections.
        t = (frame-self.cross)/FPS
        opacity = self.intensity(frame)
        p,air,strength,live = self.streams(t)
        dt = .067
        motion = (self.streams(t+dt/FPS)[0]-self.streams(t-dt/FPS)[0])/(2.*dt)
        data.fill(0.)
        a,b,c = data[:3*STRIDE].reshape(3,STRIDE,3)
        view = (CARRIERS,SAMPLES+1,COLUMNS,3)
        sites = a[:SHEET].reshape(view)[:,:-1]
        rates = b[:SHEET].reshape(view)[:,:-1]
        shades = c[:SHEET].reshape(view)[:,:-1]
        sites[live] = self.world(p[live])
        rates[live] = motion[live]@self.basis
        shades[:,:,:,0] = air
        shades[:,:,:,1] = strength[:,:,None]*opacity
        age = t-self.launch
        active = (age>=-.004)&(age<self.life)&(self.life>.020)
        pp,v = self.ballistic(np.maximum(age,0.))
        r = self.radius*ease(self.life-age,0.,.026)*ease(age,-.009,.014)
        active &= r>.00015
        a[SHEET:][active] = self.world(pp[active])
        b[SHEET:][active] = (v[active]@self.basis)/FPS
        c[SHEET:,0] = self.lace
        c[SHEET:,1] = opacity
        c[SHEET:,2] = r
        fine = self._free(t,opacity,a,b,c,active)
        assert np.isfinite(data).all()
        return int(live.sum())*COLUMNS,int(active.sum())+fine


class Graph:
    def __init__(self, tree):
        self.tree = tree

    def node(self, typ, x, y, label='', **params):
        n = self.tree.nodes.new(typ)
        n.location = (x,y)
        n.label = label
        for k,v in params.items():
            setattr(n,k,v)
        return n

    def link(self, n, i, v):
        if isinstance(v,bpy.types.NodeSocket):
            self.tree.links.new(v,n.inputs[i])
        else:
            n.inputs[i].default_value = v

    def op(self, typ, x, y, params, label='', out=0, **props):
        n = self.node(typ,x,y,label,**props)
        for i,v in params.items():
            self.link(n,i,v)
        return n.outputs[out]

    def math(self, fn, x, y, *items, label=''):
        return self.op('ShaderNodeMath',x,y,dict(enumerate(items)),label,operation=fn)

    def vec(self, fn, x, y, a, b=None):
        params = {0:a}
        if b is not None:
            params[3 if fn=='SCALE' else 1] = b
        return self.op('ShaderNodeVectorMath',x,y,params,
                       out='Value' if fn=='LENGTH' else 'Vector',operation=fn)

    def attr(self, name, x, y):
        return self.op('GeometryNodeInputNamedAttribute',x,y,
                       {'Name':name},data_type='FLOAT_VECTOR')

    def write(self, geometry, name, field, x, y):
        return self.op('GeometryNodeStoreNamedAttribute',x,y,
                       {'Name':name,'Geometry':geometry,'Value':field},
                       domain='POINT',data_type='FLOAT_VECTOR')


def interface(drops=False):
    """Refracting centres, a bright foamy rim, and coloured transmitted shadows."""
    mat = bpy.data.materials.new(MIST if drops else GLASS)
    mat.use_nodes = True
    mat.diffuse_color = (.455,.728,.798,1.)
    mat.cycles.emission_sampling = 'NONE'
    mat.node_tree.nodes.clear()
    g = Graph(mat.node_tree)
    wet = g.node('ShaderNodeAttribute',-1870,734,'Foam and optical weight',attribute_name=SHEEN)
    ch = g.node('ShaderNodeSeparateXYZ',-1635,729)
    g.link(ch,0,wet.outputs['Vector'])
    air,weight = ch.outputs[0],ch.outputs[1]
    face = g.op('ShaderNodeLayerWeight',-1625,396,{0:.46},out='Facing')
    pos = g.node('ShaderNodeNewGeometry',-1881,-184).outputs['Position']
    tex = g.op('ShaderNodeTexNoise',-1601,-133,
               {'Vector':pos,'Scale':146.2 if drops else 85.3,'Detail':2.38,'Roughness':.601},
               'Fine capillary roughness',out='Fac')
    perturbed = g.op('ShaderNodeBump',-1320,-88,
                     {'Height':tex,'Strength':.24,'Distance':.00074 if drops else .00186})
    glint = g.math('MULTIPLY_ADD',-1369,446,face,.317,.093,label='Grazing light')
    strength = g.math('MULTIPLY_ADD',-1108,403,air,.524 if drops else .376,glint)
    foam = g.math('MULTIPLY_ADD',-1351,795,air,.631 if drops else .913,.25 if drops else -.131)
    churn = g.math('MULTIPLY_ADD',-1036,746,tex,.213,foam,label='Broken edge')
    clarity = g.math('MULTIPLY_ADD',-772,1001,face,.194,.786 if drops else .864)
    alpha = g.math('MULTIPLY',-535,992,weight,clarity)
    clear = g.op('ShaderNodeBsdfGlass',-778,532,
                 {'Color':(.838,.951,.968,1.),'IOR':1.333,'Roughness':.052,'Normal':perturbed},
                 'Clear core')
    aerated = g.op('ShaderNodeBsdfPrincipled',-789,162,
                   {'Base Color':(.646,.828,.895,1.),'Roughness':.136,
                    'Transmission Weight':.306,'Coat Weight':.212,'IOR':1.333,
                    'Emission Color':(.782,.904,1.,1.),'Emission Strength':strength,
                    'Normal':perturbed},'Entrained air')
    water = g.op('ShaderNodeMixShader',-249,467,{0:churn,1:clear,2:aerated})
    ray = g.node('ShaderNodeLightPath',-199,1251).outputs['Is Shadow Ray']
    shade = g.op('ShaderNodeBsdfTransparent',-142,183,
                 {0:(.907,.952,.964,1.) if drops else (.751,.858,.889,1.)},'Under the film')
    surface = g.op('ShaderNodeMixShader',163,459,{0:ray,1:water,2:shade})
    pass_through = g.op('ShaderNodeBsdfTransparent',187,798,{0:(1.,1.,1.,1.)})
    result = g.op('ShaderNodeMixShader',510,706,{0:alpha,1:pass_through,2:surface})
    g.link(g.node('ShaderNodeOutputMaterial',824,712),'Surface',result)
    return mat


def sample(g, source, values, lag, spray):
    """Build a mesh from exposure samples, retaining the motion within the shutter."""
    y = -1020 if spray else 1290
    i = g.node('GeometryNodeInputIndex',-1439,y-479).outputs[0]
    if spray:
        i = g.math('ADD',-1204,y-467,i,SHEET)
    j = g.math('ADD',-902,y-488,i,STRIDE)
    k = g.math('ADD',-902,y-747,i,2*STRIDE)
    def vector(index,x,y,label):
        return g.op('GeometryNodeSampleIndex',x,y,{'Geometry':source,'Value':values,
                    'Index':index},label,data_type='FLOAT_VECTOR',domain='POINT')
    p = vector(i,-674,y-177,'Exposure centre')
    v = vector(j,-676,y-515,'Motion')
    wet = vector(k,-673,y-858,'Aeration')
    drift = g.vec('SCALE',-328,y-540,v,lag)
    position = g.vec('ADD',-87,y-241,p,drift)
    if spray:
        body = g.op('GeometryNodeMeshLine',-103,y+221,{'Count':DROPS},'Individual drops')
    else:
        # The grid is indexed with its Y coordinate fastest. A blank row
        # separates every pair of tubes and the ring repeats its seam point.
        body = g.op('GeometryNodeMeshGrid',-137,y+193,{'Vertices X':RINGS,'Vertices Y':COLUMNS},
                    'Curled sheets and water threads')
    surface = g.op('GeometryNodeSetPosition',207,y+222,
                   {'Geometry':body,'Position':position})
    painted = g.write(surface,SHEEN,wet,467,y+225)
    if spray:
        painted = g.write(painted,LINE,v,730,y+223)
    pos = g.node('GeometryNodeInputPosition',352,y-258).outputs[0]
    x = g.op('ShaderNodeSeparateXYZ',571,y-267,{0:pos},out='X')
    empty = g.math('LESS_THAN',782,y-281,x,1.)
    return g.op('GeometryNodeDeleteGeometry',1022,y+194,
                {'Geometry':painted,'Selection':empty},'Discard inactive samples',domain='POINT')


def spray_mesh(g, seeds, mist):
    prop = g.attr(SHEEN,1101,-1320)
    vel = g.attr(LINE,1098,-1922)
    r = g.op('ShaderNodeSeparateXYZ',1333,-1325,{0:prop},out='Z')
    speed = g.vec('LENGTH',1323,-1956,vel)
    stretch = g.math('MULTIPLY_ADD',1546,-1919,speed,3.16,1.123)
    tangent = g.op('FunctionNodeAlignRotationToVector',2071,-1907,
                   {'Vector':vel},'Align to the ballistic axis',axis='Z')
    inv = g.math('POWER',1769,-1718,stretch,-.3333333)
    a = g.math('MULTIPLY',1996,-1460,r,inv)
    b = g.math('MULTIPLY',2221,-1558,a,stretch)
    size = g.op('ShaderNodeCombineXYZ',2452,-1425,{0:a,1:a,2:b})
    unit = g.op('GeometryNodeMeshIcoSphere',1598,-1152,{'Radius':1.,'Subdivisions':2})
    round_shape = g.op('GeometryNodeSetShadeSmooth',1843,-1150,
                       {'Geometry':unit,'Shade Smooth':True},domain='FACE')
    cast = g.op('GeometryNodeInstanceOnPoints',2719,-850,{'Points':seeds,
                'Instance':round_shape,'Scale':size,'Rotation':tangent},'Independent spray')
    mesh = g.op('GeometryNodeRealizeInstances',2977,-852,{'Geometry':cast},'Subframe motion')
    return g.op('GeometryNodeSetMaterial',3211,-853,{'Geometry':mesh,'Material':mist})


def assembly(glass, mist):
    tree = bpy.data.node_groups.new(PASS,'GeometryNodeTree')
    for mode in ('INPUT','OUTPUT'):
        tree.interface.new_socket(name='Geometry',in_out=mode,socket_type='NodeSocketGeometry')
    tree.is_modifier = True
    g = Graph(tree)
    original = g.node('NodeGroupInput',-2639,2143).outputs[0]
    timer = g.node('GeometryNodeInputSceneTime',-2598,412).outputs['Frame']
    f = g.math('ROUND',-2398,527,timer,label='Exposure')
    lag = g.math('SUBTRACT',-2179,262,timer,f,label='Time within shutter')
    txt = g.op('FunctionNodeValueToString',-2161,1271,{'Value':f,'Decimals':0})
    prefix = g.node('FunctionNodeInputString',-2172,1588)
    prefix.string = BANK
    name = g.node('GeometryNodeStringJoin',-1912,1420,'Read the active exposure')
    g.link(name,'Strings',txt)
    g.link(name,'Strings',prefix.outputs[0])
    values = g.attr(name.outputs[0],-1635,1441)
    plate = g.op('GeometryNodeRemoveAttribute',1422,2246,
                 {'Geometry':original,'Name':BANK+'*'},'Pass on the original water',
                 pattern_mode='WILDCARD')
    sheets = sample(g,original,values,lag,False)
    polished = g.op('GeometryNodeSetShadeSmooth',1321,1458,
                    {'Geometry':sheets,'Shade Smooth':True},domain='FACE')
    film = g.op('GeometryNodeSetMaterial',1574,1452,{'Geometry':polished,'Material':glass})
    drops = spray_mesh(g,sample(g,original,values,lag,True),mist)
    merge = g.node('GeometryNodeJoinGeometry',3501,1005,'Runnels, stretched film, and spray')
    # Multi-input sockets use most recently connected geometry first.
    for piece in (drops,film,plate):
        g.link(merge,'Geometry',piece)
    active = None
    for i,(station,settings) in enumerate(EXITS.items()):
        lo,hi = settings[-2:]
        valid = g.math('COMPARE',-1805+510*i,2877,f,(lo+hi)*.5,(hi-lo)*.5+.12,
                       label='Run %d · %d–%d'%(station,lo,hi))
        active = valid if active is None else g.math('MAXIMUM',-1562+510*i,2891,active,valid)
    output = g.op('GeometryNodeSwitch',3781,1451,
                  {'Switch':active,'True':merge.outputs[0],'False':plate},
                  'Only during a crossing',input_type='GEOMETRY')
    g.link(g.node('NodeGroupOutput',4051,1476),0,output)
    assert all(link.is_valid for link in tree.links)
    return tree


def apply(sc):
    """Apply once to PEARL. Reuse the existing slide mesh and its visibility."""
    ob = sc.objects[BED]
    me = ob.data
    if ob.modifiers.get(PASS) or any(a.name.startswith(BANK) for a in me.attributes):
        raise RuntimeError('Release water is already installed')
    assert sc.render.fps==FPS and abs(sc.render.fps_base-1.)<1.e-6
    assert len(me.vertices)>=3*STRIDE and me.users==1
    assert np.allclose(np.asarray(ob.matrix_world),np.eye(4))
    samples = np.empty((len(me.vertices),3),'f')
    result = {}
    for station in EXITS:
        run = Exit(station)
        stats = []
        for f in range(run.begin,run.end+1):
            stats.append(run.bake(f,samples))
            attr = me.attributes.new(BANK+str(f),'FLOAT_VECTOR','POINT')
            attr.data.foreach_set('vector',samples.ravel())
        result[station] = {'range':(run.begin,run.end),'release':round(run.cross,4),
                           'seat_contact':round(run.cross+FPS*run.impact,4),
                           'peak_drops':int(np.max(np.asarray(stats)[:,1]))}
    me.update()
    graph = assembly(interface(),interface(True))
    ob.modifiers.new(PASS,'NODES').node_group = graph
    ob['Rider water'] = ('Water accelerated by the descending rider tears into curved films, '
                         'narrow cords and spray. Release samples carry positions, '
                         'movement within one exposure and local aeration.')
    return result
