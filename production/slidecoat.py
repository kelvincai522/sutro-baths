"""Secondary spray and the dark wet contact of the two late brass slides.

Install once on GLINT. This edits only the numbered late release samples of
the existing water mesh. The original release modifier, shaders, visibility,
performances and every exposure before the fifth slide remain untouched.
"""

from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
WATER = 'Fed sheets on the toboggans'
RELEASE = 'Release • wake from the brass'
BANK = 'Release sample '
TAG = 'Water at the seats'
FPS = 24.
G = 9.81

# Existing GLINT exposure format. Each carrier is a curled nine-point cross
# section with 34 stations followed by one empty row. The three equal arrays
# store position, movement per frame and (air content, optical weight, radius).
CARRIERS, STATIONS, SIDES = 32,34,9
SHEET = CARRIERS*(STATIONS+1)*SIDES
CAPACITY = 5320
STRIDE = SHEET+CAPACITY

# Plate origin, height, run, performance, seat depth and the measured offsets
# of each foot's lowest wet point from its animation joint, in metres.
RUNS = {
    5: (23.97,64.01,4.92,6.11,'featured',2,.107,
        ((-.029,.003,-.189),(-.095,.006,-.144)),1126,1152),
    3: (23.97,45.33,4.85,6.,'action',8,.091,
        ((-.097,-.001,-.096),(-.007,.007,-.19)),1324,1348),
}


def ease(x,a,b):
    k = np.clip((x-a)/(b-a),0.,1.)
    return k*k*(3.-2.*k)


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)


def norm(p):
    return np.linalg.norm(p,axis=-1)


def unit(v):
    return v/np.maximum(norm(v)[...,None],1.e-11)


def sleeves(rows):
    return rows[:SHEET].reshape(CARRIERS,STATIONS+1,SIDES,3)[:,:-1]


class Passage:
    def __init__(self,number):
        self.number = number
        x,y,height,length,kind,actor,self.depth,feet,self.begin,self.end = RUNS[number]
        self.feet = np.array(feet)
        self.origin = np.array([x+length,y,0.])
        self.length = length
        self.curve = (height-.148)/((.085*.5+.629-.085+.371*.5)*.371*length**2)
        with np.load(ROOT/'geometry'/'perf'/(kind+'_touch.npz')) as a:
            assert a['types'][actor]=='rider'
            p = a['p'][actor].astype(float)-self.origin
        seat = p[:,0,:]
        i, = np.flatnonzero((seat[:-1,0]<0.)&(seat[1:,0]>=0.)&
                            (seat[1:,2]>.19)&(seat[1:,2]<.34))
        self.cross = 1+i-seat[i,0]/(seat[i+1,0]-seat[i,0])
        self.v = FPS*(seat[i+1,0]-seat[i,0])
        self.t = (np.arange(len(p))+1-self.cross)/FPS
        self.joints = p
        self.hit = self.crossing(seat[:,2]-self.depth)
        self.kicks = [self.crossing(p[:,11+k,2]+self.feet[k,2]) for k in range(2)]
        self.lobes()
        self.launches()

    def crossing(self,z):
        i, = np.flatnonzero((z[:-1]>0.)&(z[1:]<=0.)&(self.t[:-1]>0.)&(self.t[:-1]<.314))[:1]
        return self.t[i]+z[i]/(z[i]-z[i+1])/FPS

    def body(self,t,k=0):
        return xyz(*(np.interp(t,self.t,self.joints[:,k,j]) for j in range(3)))

    def plate(self,x):
        q = np.clip(x,-.371*self.length,0.)
        return .148+self.curve*q*(x-.5*q)

    def lobes(self):
        # Fixed per-parcel variation for the free facets of the water.
        rng = np.random.default_rng(45751+self.number)
        track = np.arange(CARRIERS)[:,None]
        self.sg = np.where(track%2==0,-1.,1.)
        self.core = track<6
        self.bank = (track>=6)&(track<12)
        self.thread = (track>=12)&(track<26)
        self.outer = track>=26
        self.row = np.linspace(0.,1.,STATIONS)[None,:]
        self.a,self.b,self.c = rng.uniform(-np.pi,np.pi,(3,CARRIERS,1))
        self.period = rng.uniform(13.63,24.531,(CARRIERS,1))
        self.roll = np.linspace(0.,2.*np.pi,SIDES)[None,:]

    def fragment(self,p,t):
        """Stretch, neck and fold the existing film, including its wet creases."""
        centre = p[:,:,:-1].mean(axis=2)
        x,y,z = np.moveaxis(centre,-1,0)
        cx,cy,cz = self.body(t)
        u = self.row
        # The inner banks move with the seat. The outer two runnels flow off
        # the end continuously, so their phase travels with the water.
        age = np.where(self.outer,.246-.312*u,t-.159*(.74*u+.26*u*u))
        phase = np.where(self.outer,3.43*(t-age),u)
        r = self.period*phase+self.a
        rib = np.sin(r)+.579*np.cos(2.37*r+self.b)+.263*np.sin(4.037*r+self.c)
        turbulence = np.cos(1.49*r+self.c)+.377*np.sin(3.11*r+self.b)
        curl = np.sin(.672*r+self.c)+.484*np.cos(1.616*r+self.a)
        opening = ease(t,-.162,.031)*ease(t,self.hit+.14,self.hit+.013)
        pulse = opening*ease(x,-.226,.177)
        free = ease(age,-.006,.084)
        anchorage = np.exp(-((x-cx+.045)/.166)**4-((y-cy)/.19)**4-((z-cz+.071)/.095)**4)
        exposed = pulse*(.26+.74*free)*(1.-anchorage)
        strand = np.where(self.core,.193,np.where(self.bank,.814,np.where(self.outer,.59,1.)))
        separated = exposed*strand
        # Uneven lateral impulses, an undercut and twisted rims on opposite
        # sides of the sheet. Near the hip the original measured contact wins.
        kick = np.clip(.014+.043*free,0.,.055)
        dx = separated*(.036*curl+.014*rib)
        dy = self.sg*separated*kick*(.487+.727*turbulence+.339*rib)
        dz = separated*kick*(.683*curl+.411*rib-.341-.239*self.sg)
        shift = xyz(dx,dy,dz)
        gap = ease(rib-.417*turbulence,-.016,1.052)
        slit = ease(np.sin(2.213*r+self.c)+.671*curl,.179,1.18)
        weak = np.where(self.thread,.864,.658)
        damaged = (1.-(1.-gap)*(1.-slit*weak))*exposed
        damaged *= np.where(self.core,.291,np.where(self.outer,.52,1.))
        radial = p-centre[:,:,None,:]
        # Pinch the transverse area before cutting a hole.
        thin = 1.-.887*damaged
        tilt = separated*(.398*rib-.192*curl)
        a,b,c = np.moveaxis(radial,-1,0)
        co,si = np.cos(tilt)[:,:,None],np.sin(tilt)[:,:,None]
        shape = xyz(a,b*co-c*si,b*si+c*co)
        result = (centre+shift)[:,:,None,:]+shape*thin[:,:,None,None]
        # Where dark cloth is wet through the air is squeezed out. Leave a
        # refracting wet patch and avoid a continuous band of bright foam.
        pocket = np.exp(-((x-cx+.133)/.252)**4-((z-cz+.038)/.175)**4)
        pocket *= np.exp(-((np.abs(y-cy)-.101)/.251)**4)
        pocket *= ease(t,-.126,.012)*ease(t,self.hit+.082,self.hit-.038)
        return result,damaged,pocket,pulse,exposed,rib

    def contact(self,t,side):
        """A thin concave fold around each flank, rolling back into the fall."""
        x,y,z = self.body(t)
        u = np.linspace(0.,1.,STATIONS)
        phi = self.roll
        phase = .611*self.number+2.75*side
        wobble = np.sin(14.77*u+phase+19.38*t)+.531*np.sin(31.3*u-23.1*t+phase)
        tooth = np.maximum(0.,np.cos(22.61*u+phase-16.3*t)+.415*np.sin(46.7*u-phase))
        growth = ease(t,-.106,.059)
        tail = ease(u,.381,1.)
        # Leading edge touches the wet suit. The tail lags the seat.
        back = .061-(.309+.134*growth)*u-.035*tail*np.sin(phase+7.4*t)
        distance = .187-.053*ease(u,.069,.392)+(.029+.038*growth)*tail
        distance += .0075*wobble+.009*side*np.sin(6.7*u+phase)
        px = x+back
        py = y+side*distance
        base = z-self.depth+.002+.013*np.sin(6.93*u+phase)+.0051*wobble
        base -= tail*growth*.041
        bed = np.where(px<0.,self.plate(px)+.001,-.022)
        base = np.maximum(base,bed)
        rise = (.041+.015*growth)*(.954+.263*wobble+.361*tooth**2)
        fade = ease(u,-.041,.135)*ease(u,1.031,.617)
        rise *= .158+.842*fade
        centre = xyz(px,py,base+rise*.774)
        axis = unit(np.gradient(centre,axis=0))
        normal = unit(np.cross(axis,[0.,0.,1.]))*side
        up = unit(np.cross(normal*side,axis))
        lean = .596+.287*np.sin(7.82*u+phase)+.178*wobble
        span = up*np.cos(lean[:,None])+normal*np.sin(lean[:,None])
        breadth = unit(np.cross(span,axis))
        edge = np.cos(phi)
        q = rise[:,None]*edge
        depth = (.0027+.0041*fade+.00098*wobble)[:,None]
        bend = depth*np.sin(phi)+(.006+.005*fade[:,None])*edge**2
        wall = centre[:,None,:]+q[...,None]*span[:,None,:]+bend[...,None]*breadth[:,None,:]
        edge_air = ease(edge,.431,1.)
        sparkle = .235+.558*tooth[:,None]+.152*np.sin(22.3*u[:,None]+phase)
        air = np.clip(.019+.043*wobble[:,None]+edge_air*sparkle,.006,.924)
        appearance = ease(t,-.136,-.057)*ease(t,self.hit+.052,self.hit-.025)
        weight = appearance*(.244+.756*fade[:,None])*ease(wall[:,:,2],-.024,.032)
        weight *= 1.-.795*ease(edge,.273,.983)*ease(wobble,-.206,-1.23)[:,None]
        return wall,air,weight

    def film(self,p,u,c,t):
        point = sleeves(p)
        flow = sleeves(u)
        tone = sleeves(c)
        valid = point[:,:,0,0]>1.
        old = point.astype(float)-self.origin
        dt = .044
        modified,gap,pocket,pulse,open_air,rib = self.fragment(old,t)
        plus = self.fragment(old+dt*flow,t+dt/FPS)[0]
        minus = self.fragment(old-dt*flow,t-dt/FPS)[0]
        rate = (plus-minus)/(2.*dt)
        # The original glass shader separates refracted water from entrained air.
        clean = np.where(self.core,.573,.277)*pulse+.901*pocket+.281*gap
        air = tone[:,:,:,0]*np.maximum(.022,1.-clean[:,:,None])
        air += .136*open_air[:,:,None]*np.maximum(-rib[:,:,None],0.)
        transmission = (.118+.882*(1.-gap)**2)*(1.-.142*pulse)
        transmission *= 1.-np.where(self.core,.0,.611)*pocket
        transmission = np.where(self.core,np.maximum(transmission,.722),transmission)
        transmission *= 1.-.981*ease(gap,.708,.943)
        tone[:,:,:,0] = np.clip(air,.002,.979)
        tone[:,:,:,1] *= transmission[:,:,None]
        cut = (gap>.894)&~self.core
        valid &= ~cut
        point[:] = np.where(valid[:,:,None,None],modified+self.origin,0.)
        flow[:] = np.where(valid[:,:,None,None],rate,0.)
        # Two former cords become the wet rolling edges. Hand the original
        # thin cords back once the descending hips are below the surface.
        for i,side in ((14,-1.),(15,1.)):
            original = 1.-ease(t,-.208,-.137)*ease(t,self.hit+.133,self.hit+.053)
            if original>.0001:
                tone[i,:,:,1] *= original
                continue
            face,wet,coverage = self.contact(t,side)
            speed = (self.contact(t+dt/FPS,side)[0]-self.contact(t-dt/FPS,side)[0])/(2.*dt)
            visible = coverage.max(axis=1)>.012
            point[i] = np.where(visible[:,None,None],face+self.origin,0.)
            flow[i] = np.where(visible[:,None,None],speed,0.)
            tone[i,:,:,0] = wet
            tone[i,:,:,1] = coverage

    def launches(self):
        """Cast small groups from the folds, mouth, wet feet and heel impacts."""
        rng = np.random.default_rng(104839+self.number)
        draw = rng.uniform
        count = rng.integers
        blobs = []

        def group(n,s,p,v,scale=1.,scatter=1.,foam=.0,alpha=1.):
            # Each packet leaves an individual wet point with a range of sizes
            # and impulses. Keep the points clustered at the moment of release.
            dt = rng.normal(.0,.00263,n)
            q = p+rng.normal(.0,[.0074,.0061,.0056],(n,3))*scatter
            q += dt[:,None]*np.array(v)*.872
            speed = v+rng.normal(.0,[.418,.256,.294],(n,3))*scatter
            lean = draw(.91,1.087,n)
            speed *= lean[:,None]
            size = np.clip(rng.lognormal(-5.805,.53,n),.00074,.00688)*scale
            air = np.clip(draw(.247,.913,n)+foam,.095,.981)
            weight = alpha*draw(.671,.985,n)
            blobs.append(np.c_[q,speed,s+dt,size,air,weight])

        # The flanks arrest the water unequally as the weight leaves the brass.
        # These groups leave the actual edge of the concave wet fold.
        for i in range(26):
            side = -1. if i%2==0 else 1.
            s = draw(-.083,self.hit-.023)
            j = int(count(3,24))
            p = self.contact(s,side)[0][j,0]
            v = (self.contact(s+.0008,side)[0][j,0]-
                 self.contact(s-.0008,side)[0][j,0])/.0016
            v[0] = np.clip(v[0]*draw(.29,.973),2.07,9.231)
            v[1] = side*draw(.762,2.391)
            v[2] = np.clip(v[2],-1.159,.287)+draw(.42,2.173)
            group(count(6,19),s,p,v,draw(.843,1.169),draw(.81,1.31),.012)
        # Slower lateral ejections remain visible separately from the fast
        # central flow. The far bank has a slightly steeper launch angle.
        for i in range(28):
            side = -1. if i%2==0 else 1.
            s = draw(-.018,.109)
            y = side*draw(.153,.326)
            p = np.array([draw(.007,.082),y,draw(.169,.239)])
            speed = draw(1.83,6.531)
            v = np.array([speed,side*draw(.709,2.146),draw(1.213,3.17)+.4*side])
            group(count(4,14),s,p,v,draw(.79,1.17),draw(.781,1.198),.052)
        # Secondary drops leave fast, thinning ribbons beyond the pressure lip.
        for i in range(11):
            side = -1. if i%2 else 1.
            s = draw(.041,self.hit+.017)
            age = draw(.027,min(.141,s+.013))
            speed = draw(5.34,8.61)
            y = side*draw(.151,.257)
            vy,vz = side*draw(.35,1.03),draw(.64,1.596)
            p = np.array([speed*age,y+vy*age,.178+vz*age-.5*G*age*age])
            v = np.array([speed*draw(.44,.911),vy+side*draw(.352,1.121),
                          vz-G*age+draw(.157,1.533)])
            group(count(5,16),s,p,v,draw(.776,1.169),draw(.81,1.06))
        for k in range(2):
            side = 1.-2.*k
            impact = self.kicks[k]
            # A handful of beads leave the raised soles. The impact fan is
            # delayed until the measured low point of that foot meets the pool.
            for i in range(4):
                s = draw(-.011,impact-.014)
                p = self.body(s,k+11)+self.feet[k]
                v = (self.body(s+.001,k+11)-self.body(s-.001,k+11))/.002
                v[0] *= draw(.439,.832)
                v[1] += side*draw(.163,.661)
                v[2] += draw(-.287,.141)
                group(count(3,8),s,p,v,.812,.453,-.089,.861)
            for i in range(9):
                s = impact+draw(.0,.066)
                p = self.body(s,k+11)+self.feet[k]
                p[2] = draw(.009,.032)
                p[1] += side*draw(.01,.067)
                v = [draw(1.286,6.93),side*draw(.44,2.78),draw(.781,2.52)]
                group(count(6,18),s,p,v,draw(.76,1.216),draw(.86,1.385),.084)
        self.drops = np.vstack(blobs)
        self.drag = .267+.00274/self.drops[:,7]
        self.life = np.full(len(self.drops),.768)
        step = 1./240
        # A spray point cannot reappear after intersecting the pool or plate.
        for age in np.arange(0.,.768,step):
            xyz0,_ = self.ballistic(age)
            x,y,z = xyz0.T
            curb = np.where(np.abs(y)>.358,.155,.0)
            ground = np.where(x<0.,self.plate(x)+curb+.001,-.009)
            self.life[(z<ground)&(self.life>age)] = age

    def ballistic(self,t):
        d = self.drag
        movement = -np.expm1(-d*t)/d
        p = self.drops[:,:3]+self.drops[:,3:6]*movement[:,None]
        v = self.drops[:,3:6]*np.exp(-d*t)[:,None]
        p[:,2] -= G/d*(t-movement)
        v[:,2] -= G*movement
        return p,v

    def spray(self,p,u,c,t,frame):
        old = p[SHEET:].astype(float)-self.origin
        x,y,z = old.T
        cx,cy,cz = self.body(t)
        active = p[SHEET:,0]>1.
        # The brightest part of the old fan lay in front of the dark suit.
        # Reduce the projected volume here but keep its original trajectories.
        pulse = ease(t,-.136,.043)*ease(t,self.hit+.159,self.hit-.022)
        bank = pulse*ease(x,-.239,.125)*ease(x,1.89,1.237)
        seat = np.exp(-((x-cx+.137)/.308)**4-((z-cz+.017)/.217)**4)
        seat *= np.exp(-((y-cy)/.369)**4)*pulse
        lane = .5+.5*np.cos(13.44*x-11.8*y+21.74*z-69.37*t)
        width = 1.-bank*(.079+.143*lane)-.263*seat
        alpha = 1.-bank*(.062+.183*lane)-.504*seat
        w = c[SHEET:]
        w[:,2] *= np.where(active,width,1.)
        w[:,1] *= np.where(active,alpha,1.)
        w[:,0] *= np.where(active,1.-.352*seat-.204*lane*bank,1.)
        rows = self.drops
        age = t-rows[:,6]
        points,speed = self.ballistic(np.maximum(age,0.))
        radius = rows[:,7]*ease(age,-.002,.011)*ease(self.life-age,.0,.027)
        tail = ease(frame,self.end+.344,self.end-2.418)
        radius *= np.sqrt(tail)
        used = np.flatnonzero((age>=-.002)&(age<self.life)&(radius>.00018))
        free = np.flatnonzero(~active)[:len(used)]
        assert len(used)==len(free)
        p[SHEET:][free] = points[used]+self.origin
        u[SHEET:][free] = speed[used]/FPS
        w[free,0] = rows[used,8]
        w[free,1] = rows[used,9]*tail
        w[free,2] = radius[used]
        return len(used)

    def refine(self,bank,f):
        p,u,c = bank[:3*STRIDE].reshape(3,STRIDE,3)
        t = (f-self.cross)/FPS
        if -.222<t<self.hit+.147:
            self.film(p,u,c,t)
        added = self.spray(p,u,c,t,f)
        assert np.isfinite(bank).all()
        assert np.max(c[:,1])<=1.001 and np.min(c[:,1])>=0.
        return added


def apply(sc):
    """Refine GLINT's late exposure banks in place, preserving all earlier ones."""
    ob = sc.objects[WATER]
    if ob.get(TAG):
        raise RuntimeError('The late contact refinement is already installed')
    me = ob.data
    assert ob.modifiers.get(RELEASE) and me.users==1
    assert sc.render.fps==FPS and abs(sc.render.fps_base-1.)<1.e-6
    assert len(me.vertices)>=3*STRIDE
    assert np.allclose(np.asarray(ob.matrix_world),np.eye(4))
    bank = np.empty((len(me.vertices),3),'f')
    stats = {}
    for number in RUNS:
        run = Passage(number)
        changed = []
        for f in range(run.begin,run.end+1):
            a = me.attributes[BANK+str(f)]
            assert a.data_type=='FLOAT_VECTOR' and a.domain=='POINT'
            a.data.foreach_get('vector',bank.ravel())
            before = bank.copy()
            additions = run.refine(bank,f)
            if np.array_equal(before,bank):
                continue
            a.data.foreach_set('vector',bank.ravel())
            changed.append((f,additions))
        stats[number] = {'range':(changed[0][0],changed[-1][0]),
                         'foot_contact':tuple(round(float(run.cross+t*FPS),3) for t in run.kicks),
                         'peak_extra_drops':max(n for f,n in changed)}
    me.update()
    ob[TAG] = 'The folds below the two late riders feed sparse spray at the hip and heel.'
    return stats
