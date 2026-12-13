"""Two overarm swimmers and a paired pull before the change to treading water.

At build time drive local gravity waves and entrained air with the measured
limb tracks. Store just the differences from the wide-pool solution. Playback
uses the existing connected water mesh and native Blender nodes throughout.
"""
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
WATER = 'Seawater • capillary ripples and gravity waves'
LAYER = 'Lane water • hands, shoulders and kicks'
PREFIX = 'Lane water • '
INDEX = PREFIX + 'sample number'
BANK = PREFIX + 'height, aeration, roughness'
VALUE = PREFIX + 'current sample'
# Actor, track row, swimming direction, initial and final blends, wake width,
# longitudinal influence, cooling time and fraction of aeration retained.
LANES = (
    (252,30, 1,( 19, 51,287,313),1.141,.935,1.125,.161),
    (225, 3,-1,(301,335,487,511),1.123,.933, .898,.105),
    (241,19, 1,(519,537,619,663),1.269,1.02,1.023,.036),
)
FPS = 24.
RATE = 2
DT = 1./(FPS*RATE)


def smooth(x, a, b):
    s = np.clip((x-a)/(b-a),0.,1.)
    return s*s*(3.-2.*s)


class Swimmer:
    """Turn the local coordinates so the forward direction is always +Y."""
    def __init__(self, config):
        self.number,who,self.sign,frames,self.width,self.reach,self.cool,self.mist = config
        self.start,self.wet,self.dry,self.end = frames
        self.crawl = self.number!=241
        with np.load(ROOT/'geometry'/'perf'/'longpool_touch.npz') as actions:
            assert actions['types'][who]==('overarm' if self.crawl else 'slow')
            assert actions['names'][who].endswith(str(self.number))
            actor = actions['p'][who].astype(float)
        chest = actor[self.start-1:self.end,1,:2]
        self.origin = .5*(chest.min(0)+chest.max(0))
        self.p = actor
        self.p[:,:,:2] = (actor[:,:,:2]-self.origin)*self.sign
        self.run = np.ptp(chest[:,1])
        self.aft = 1.53 if self.crawl else 1.04

    def edge(self, x, y):
        first = -.5*self.run-self.aft
        final = .5*self.run
        return np.hypot(x/(self.width+.19),(y-np.clip(y,first,final))/self.reach)

    def local(self, xy):
        return (xy-self.origin)*self.sign

    def region(self, vertices):
        # Use the actual top vertices, including the denser patch at the north slide.
        x,y = self.local(vertices[:,:2]).T
        mask = (vertices[:,2]==0.) & (self.edge(x,y)<1.)
        if self.number==225:
            # Stop clear of the higher density FLIP patch in the next lane.
            mask &= vertices[:,0]<9.31
        return np.flatnonzero(mask)


def wide_water(xy, atlas, start, end, epoch):
    """Read the same two samples as the wide-pool modifier, in metre space."""
    u,v = ((xy-[.042,3.063])/.07364-.5).T
    i,j = np.floor(u).astype('i'),np.floor(v).astype('i')
    s,t = (u-i)[:,None],(v-j)[:,None]
    def tile(n):
        row,col = divmod(n,11)
        x,y = i+640*col,j+1104*row
        left = (1.-t)*atlas[y,x,:3]+t*atlas[y+1,x,:3]
        right = (1.-t)*atlas[y,x+1,:3]+t*atlas[y+1,x+1,:3]
        return (1.-s)*left+s*right
    result = np.empty((end-start+1,len(xy),3),'f')
    assert start%2==end%2==1
    for f in range(start,end+1,2):
        result[f-start] = tile((f-epoch)//2)
    result[1::2] = .5*(result[::2][:-1]+result[2::2])
    result[:,:,0] = result[:,:,0]*.1734-.08704
    return result


class Waves:
    """Forced, damped gravity-capillary waves with a free downstream wake.

    The fine grid is fixed in world space. Propagate each Fourier component
    for one substep using the exact damped oscillator solution. Its equilibrium
    pressure follows the wetted parts of the swimmer. The zero mode stays fixed.
    """
    dx = .026

    def __init__(self, xy, lane):
        self.crawl = lane.crawl
        self.nx = 192
        self.ny = int(np.ceil((lane.run+8.)/(64*self.dx)))*64
        self.x0 = -.5*self.nx*self.dx
        self.y0 = -.5*self.ny*self.dx-.59
        self.x = np.arange(self.nx)*self.dx+self.x0
        self.y = np.arange(self.ny)*self.dx+self.y0
        self.load = np.zeros((self.ny,self.nx))
        self.h = np.fft.rfft2(self.load)
        self.v = self.h.copy()
        kx = np.fft.rfftfreq(self.nx,self.dx)
        ky = np.fft.fftfreq(self.ny,self.dx)
        k = 2.*np.pi*np.hypot(kx,ky[:,None])
        omega2 = 9.81*k+.000072*k**3
        loss = (.91+.00103*k*k)/lane.cool
        omega = np.sqrt(np.maximum(omega2-loss**2,1.e-12))
        d = np.exp(-loss*DT)
        sine = d*np.sin(omega*DT)/omega
        cosine = d*np.cos(omega*DT)
        self.hh,self.hv = cosine+loss*sine,sine
        self.vh,self.vv = -omega2*sine,cosine-loss*sine
        u,v = ((xy.astype(float)-[self.x0,self.y0])/self.dx).T
        self.i,self.j = np.floor(u).astype('i'),np.floor(v).astype('i')
        self.s,self.t = u-self.i,v-self.j

    def read(self, a):
        i,j,s,t = self.i,self.j,self.s,self.t
        return (1.-s)*((1.-t)*a[j,i]+t*a[j+1,i])+s*((1.-t)*a[j,i+1]+t*a[j+1,i+1])

    def pressure(self, p, rx, ry, amplitude, sideways=0., along=0.):
        x,y = p[:2]
        i = int((x-self.x0)/self.dx)
        j = int((y-self.y0)/self.dx)
        a,b = 2+int(rx*2.7/self.dx),2+int(ry*2.7/self.dx)
        xx,yy = slice(i-a,i+a+1),slice(j-b,j+b+1)
        u = (self.x[xx]-x)/rx
        v = (self.y[yy,None]-y)/ry
        self.load[yy,xx] += np.exp(-u*u-v*v)*(amplitude+u*sideways+v*along)

    def advance(self, pos, speed):
        self.load.fill(0.)
        chest,neck = pos[1:3]
        advance = np.clip(speed[1,1],0.,1.09)
        wet = np.exp(-((chest[2]+.024)/.146)**2)
        # The head parts the surface and draws a trough behind the shoulders.
        ram = advance*advance/(2.*9.81)
        self.pressure(neck,.131,.121,ram*.49+.003,0.,ram*.42)
        self.pressure(chest,.227,.189,wet*(.010+.16*ram),.002*speed[1,0],.82*ram)
        self.pressure(pos[0],.221,.271,-.181*ram*wet,0.,.164*ram*wet)
        for i,side in enumerate((-1.,1.)):
            shoulder = pos[3+i]
            roll = np.exp(-((shoulder[2]-.004)/.111)**2)
            edge = shoulder+[.048*side,-.022,0.]
            self.pressure(edge,.086,.110,roll*(.005+.32*ram),
                          side*roll*(.006+.091*ram),roll*.50*ram)
            # Sample a chain along each upper arm, forearm and hand. A
            # downward catch draws a hollow. The displaced water rolls out
            # of it after the fingers pass and the pressure drops away.
            for a,b,m,r in ((3,5,.54,.085),(5,5,0.,.073),
                            (5,7,.43,.065),(5,7,.76,.068),(7,7,0.,.059)):
                p = (1.-m)*pos[a+i]+m*pos[b+i]
                vx,vy,vz = (1.-m)*speed[a+i]+m*speed[b+i]
                contact = np.exp(-((p[2]-.008)/(1.22*r))**2)
                if contact<.002:
                    continue
                amplitude = (.0031+.019*np.tanh(vz*1.71))*contact
                self.pressure(p,r,r*1.13,amplitude,.010*vx*contact,.009*vy*contact)
            if self.crawl:
                # Only one foot emerges in each scissor kick. Its mate stays
                # below the surface, leaving a broad and much weaker swell.
                for w,r in ((.0,.123),(.61,.102),(1.,.077)):
                    j = (1.-w)*pos[9+i]+w*pos[11+i]
                    vx,vy,vz = (1.-w)*speed[9+i]+w*speed[11+i]
                    contact = np.exp(-((j[2]+.012)/(r*1.38))**2)
                    if contact>.005:
                        self.pressure(j,r,1.49*r,contact*(.004+.029*np.tanh(vz)),
                                      .008*vx*contact,.008*vy*contact)
        target = np.fft.rfft2(self.load)
        target[0,0] = 0.
        diff = self.h-target
        self.h = target+self.hh*diff+self.hv*self.v
        self.v = self.vh*diff+self.vv*self.v

    def surface(self):
        level = np.fft.irfft2(self.h)
        dhx,dhy = np.gradient(level,self.dx)
        return self.read(level),self.read(np.hypot(dhx,dhy))


class Air:
    """Persistent aerated streaks, tied to shoulder rolls and wet limb motion."""
    def __init__(self, lane):
        self.rng = np.random.default_rng(10905000+lane.number)
        self.cool = lane.cool
        self.crawl = lane.crawl
        self.live = np.empty((0,12))
        a,b = np.meshgrid(np.arange(-5,6),np.arange(-5,6))
        self.a,self.b = a.ravel(),b.ravel()

    def cast(self, f, pos, vel):
        rng = self.rng
        emit = []
        self.live = self.live[(f-self.live[:,0])<FPS*self.live[:,1]]
        points = ((3,3,0.),(5,5,0.),(5,7,.60),(7,7,0.))
        if self.crawl:
            points += ((9,11,.64),(11,11,0.))
        for i,side in enumerate((-1.,1.)):
            for a,b,m in points:
                p = (1.-m)*pos[a+i]+m*pos[b+i]
                v = (1.-m)*vel[a+i]+m*vel[b+i]
                vx,vy,vz = v
                shoulder = a==3
                speed = np.hypot(vx,vy)
                if shoulder:
                    wet = np.exp(-((p[2]-.007)/.092)**2)
                    strength = wet*(.85*speed+.57*abs(vz))
                    center = p[:2]+[side*.082,-.055]
                    flow = np.array([side*(.118+.226*speed),-.173*vy])
                elif a>=9:
                    wet = np.exp(-((p[2]+.025)/.098)**2)
                    strength = wet*(.216*speed+.847*abs(vz))
                    center = p[:2]
                    flow = .224*v[:2]+np.array([side*.16,-.207])
                else:
                    wet = np.exp(-((p[2]-.006)/.078)**2)
                    strength = wet*(.249*speed+1.08*abs(vz))
                    center = p[:2]
                    flow = .29*v[:2]+np.array([side*.098,0.])
                if strength<.072:
                    continue
                count = int((2.50 if shoulder else 3.45)*strength+rng.random())
                if not count:
                    continue
                pts = center+rng.normal(0.,[.032,.046] if shoulder else [.039,.031],(count,2))
                u = flow+rng.normal(0.,.174 if shoulder else .241,(count,2))
                spin = rng.uniform(-13.,13.,count)
                phase = rng.uniform(0.,2.*np.pi,count)
                drift = rng.normal([side*.058,-.034],.043,(count,2))
                width = rng.uniform(.023,.049,count)
                life = self.cool*rng.uniform(.39,1.34 if shoulder or a>=9 else 1.04,count)
                opacity = rng.uniform(.048,.174,count)*min(1.32,.404+.72*strength)
                emit.append(np.c_[np.full(count,f),life,pts,u,spin,phase,drift,width,opacity])
        if emit:
            self.live = np.concatenate([self.live]+emit)

    def surface(self, f, waves):
        # Horizontal drag brings the air into the surface current. Each tuft
        # then expands, rotates under local shear, and loses entrained air.
        birth,life,x,y,u,v,w,phi,a,b,r,alpha = self.live.T
        age = (f-birth)/FPS
        move = -np.expm1(-2.49*age)/2.49
        roll = phi+w*age
        x = x+u*move+a*age+.016*(np.cos(roll)-np.cos(phi))
        y = y+v*move+b*age+.016*(np.sin(roll)-np.sin(phi))
        strength = alpha*smooth(age,-.006,.031)*smooth(age/life,1.,.33)*np.exp(-.94*age)
        width = r+.019*age
        px,py = (x-waves.x0)/waves.dx,(y-waves.y0)/waves.dx
        i = np.rint(px).astype('i')[:,None]+self.a
        j = np.rint(py).astype('i')[:,None]+self.b
        d2 = (i-px[:,None])**2+(j-py[:,None])**2
        q = strength[:,None]*np.exp(-d2*(waves.dx/width[:,None])**2)
        density = np.bincount((i+waves.nx*j).ravel(),q.ravel(),minlength=waves.nx*waves.ny)
        return .688*np.tanh(waves.read(density.reshape(waves.ny,waves.nx))/.61)


def solve(world, old, lane):
    """Compute the local differences, leaving the pool's long waves intact."""
    p = lane.p
    xy = lane.local(world)
    v = FPS*np.gradient(p,axis=0)
    air = Air(lane)
    sea = Waves(xy,lane)
    result = np.zeros_like(old)
    x,y = xy.T
    edge = smooth(lane.edge(x,y),1.,.817)
    if lane.number==225:
        edge *= smooth(world[:,0],9.31,9.03)
    if lane.number==252:
        # The launch on the neighbouring board carries a local FLIP solution
        # at the very edge of this lane, including its own air and roughness.
        w = world
        launch = smooth(w[:,0],13.16,13.48)*smooth(w[:,1],25.48,25.74)*smooth(w[:,1],29.94,29.57)
    for k in range(max(1,lane.start-27)*RATE,lane.end*RATE+1):
        f,m = divmod(k,RATE)
        b = m/RATE
        pose = (1.-b)*p[f-1]+b*p[f]
        velocity = (1.-b)*v[f-1]+b*v[f]
        sea.advance(pose,velocity)
        air.cast(f+b,pose,velocity)
        if m or f<lane.start:
            continue
        h,slope = sea.surface()
        foam = air.surface(f,sea)
        dx,dy = x-pose[1,0],y-pose[1,1]
        # Taper the patch behind the dissipating waves and around the pull.
        distance = np.hypot(dx/lane.width,(dy-np.clip(dy,-lane.aft,.204))/lane.reach)
        amount = edge*smooth(distance,1.,.636)
        amount *= smooth(f,lane.start,lane.wet)*smooth(f,lane.end,lane.dry)
        if lane.number==252:
            amount *= 1.-launch*smooth(f,160.,172.)*smooth(f,238.,227.)
        height,wash,chop = old[f-lane.start].T
        wave = .068*np.tanh(h/.068)
        # Entrained water rises in broken ridges at the shoulder and collapses
        # when the bubbles disperse. The gliding swimmer leaves less froth.
        crest = foam*(.021+.041*np.clip(slope,0.,.65))
        target = .238*height+wave+crest
        stir = np.clip(.228*chop+.898*foam+1.87*slope,0.,1.)
        diff = result[f-lane.start]
        diff[:,0] = amount*(target-height)
        diff[:,1] = amount*(foam-(1.-lane.mist)*wash)
        diff[:,2] = amount*(stir-chop)
    return result


def compact(data, lane):
    """Store only the interval during which the wake crosses each vertex."""
    active = np.abs(data).max(axis=2)>6.e-5
    used = active.any(0)
    start = np.argmax(active,axis=0)[used]-1
    stop = len(data)-np.argmax(active[::-1],axis=0)[used]
    span = stop-start+1
    begin = span.cumsum()-span
    row = np.repeat(np.flatnonzero(used),span)
    dt = np.arange(len(row))-np.repeat(begin,span)
    fields = data[dt+np.repeat(start,span),row]
    fields[begin] = 0.
    fields[begin+span-1] = 0.
    lookup = np.column_stack((begin,start+lane.start,stop+lane.start))
    return used,lookup,fields


def modifier():
    """Interpolate the stored surface changes even between frame centres."""
    from spindrift import _new
    g = _new(LAYER)
    source = g.node('NodeGroupInput',-2871,841).outputs[0]
    frame = g.node('GeometryNodeInputSceneTime',-2914,-447).outputs['Frame']
    row = g.field(INDEX,-2881,265,'INT')
    use = g.math('GREATER_THAN',-2587,482,row,.5,label='Along the swimming lanes')
    values = g.field(BANK,-2601,792,'FLOAT_VECTOR')
    def sample(i,x,y,label):
        return g.call('GeometryNodeSampleIndex',x,y,
                      {'Geometry':source,'Value':values,'Index':i},label,
                      domain='POINT',data_type='FLOAT_VECTOR')
    rec = sample(row,-2359,267,'Position in the wake table')
    meta = g.node('ShaderNodeSeparateXYZ',-2145,238,'Location, first and last exposure')
    g.set(meta,0,rec)
    f = g.math('MAXIMUM',-2112,-212,frame,meta.outputs['Y'])
    tick = g.math('MINIMUM',-1903,-252,f,meta.outputs['Z'])
    integer = g.math('FLOOR',-1714,-136,tick)
    part = g.math('FRACT',-1723,-435,tick)
    left = g.math('ADD',-1502,164,integer,meta.outputs['X'])
    right = g.math('ADD',-1495,-54,left,1.)
    a = sample(left,-1157,561,'First sample')
    b = sample(right,-1157,51,'Next sample')
    d = g.vec('SUBTRACT',-917,-41,b,a)
    t = g.vec('SCALE',-676,-80,d,part)
    change = g.vec('ADD',-447,67,a,t)
    moved = g.call('GeometryNodeStoreNamedAttribute',-142,825,
                   {'Geometry':source,'Selection':use,'Name':VALUE,'Value':change},
                   'Differences from the wide-pool solution',domain='POINT',data_type='FLOAT_VECTOR')
    shifts = g.field(VALUE,-174,-159,'FLOAT_VECTOR')
    diff = g.node('ShaderNodeSeparateXYZ',54,-114)
    g.set(diff,0,shifts)
    affected = g.vec('LENGTH',30,308,shifts)
    use = g.math('GREATER_THAN',237,490,affected,0.,label='Only changed vertices')
    up = g.call('ShaderNodeCombineXYZ',283,205,{'Z':diff.outputs['X']})
    out = g.call('GeometryNodeSetPosition',556,773,
                 {'Geometry':moved,'Selection':use,'Offset':up},'Propagating gravity waves')
    for j,name in enumerate(('wash','chop')):
        x = 336+469*j
        p = g.field(name,x,-309)
        q = g.math('ADD',x+228,-284,p,diff.outputs[j+1])
        q.node.use_clamp = True
        out = g.call('GeometryNodeStoreNamedAttribute',x+459,718,
                     {'Geometry':out,'Selection':use,'Name':name,'Value':q},
                     'Aeration' if j==0 else 'Broken reflections',domain='POINT',data_type='FLOAT')
    live = g.math('COMPARE',1336,1042,frame,341.,322.)
    gate = g.call('GeometryNodeSwitch',1586,758,
                  {'Switch':live,'True':out,'False':source},'Only during the approach',input_type='GEOMETRY')
    clean = g.call('GeometryNodeRemoveAttribute',1847,774,
                   {'Geometry':gate,'Name':PREFIX+'*'},'Keep the original attributes',
                   pattern_mode='WILDCARD')
    g.set(g.node('NodeGroupOutput',2129,769),0,clean)
    assert all(link.is_valid for link in g.t.links)
    return g.t


def prepare(vertices, read):
    """Read each atlas once. Keep the source images and all shape keys unmodified."""
    lanes = [Swimmer(settings) for settings in LANES]
    for lane in lanes:
        lane.idx = lane.region(vertices)
        lane.xy = vertices[lane.idx,:2]
        lane.old = np.empty((lane.end-lane.start+1,len(lane.xy),3),'f')
        lane.old.fill(np.nan)
    for group in range(3):
        image = read(group)
        epoch = group*240+1
        for lane in lanes:
            a,b = max(epoch,lane.start),min(epoch+240,lane.end)
            if b>=a:
                lane.old[a-lane.start:b-lane.start+1] = wide_water(lane.xy,image,a,b,epoch)
        del image
    return lanes


def fill(lanes, count):
    data = []
    stats = {}
    for lane in lanes:
        diff = solve(lane.xy,lane.old,lane)
        assert np.isfinite(diff).all() and not diff[[0,-1]].any()
        used,meta,values = compact(diff,lane)
        data.append((lane.idx[used],meta,values))
        stats[lane.number] = dict(frames=(lane.start,lane.end),points=len(meta),
                                  samples=len(values),peak_metres=round(float(abs(diff[:,:,0]).max()),5))
        if lane.number==241:
            lane.level = lane.old[:,:,0]+diff[:,:,0]
        del lane.old,diff
    first = 1+sum(len(m) for sel,m,values in data)
    stop = first+sum(len(values) for sel,m,values in data)
    assert stop<count,(stop,count,stats)
    index = np.zeros(count,'i')
    cache = np.zeros((count,3),'f')
    cursor = 1
    for sel,meta,values in data:
        assert not index[sel].any()
        # Using the first exposure as a bias makes the subframe interpolation
        # independent of the length of the preceding trajectories.
        index[sel] = np.arange(cursor,cursor+len(meta))
        meta[:,0] += first-meta[:,1]
        cache[cursor:cursor+len(meta)] = meta
        cache[first:first+len(values)] = values
        first += len(values)
        cursor += len(meta)
    return index,cache,stats


CAST = 'Spray • cast water from hands, kicks and slide lips'


class Level:
    """Sample the triangle under a falling bead, including the long waves."""
    def __init__(self, lane, me, vertices):
        self.start = lane.start
        self.level = lane.level
        origin = vertices[0,:2]
        row = int(np.flatnonzero(vertices[:,1]!=origin[1])[0])
        dx = (vertices[row-1,0]-origin[0])/(row-1)
        dy = (vertices[600*row,1]-origin[1])/600.
        assert abs(dx-.052)<.0001 and abs(dy-.052)<.0001
        self.pitch = np.array([dx,dy])
        self.origin = origin
        self.row = row
        self.idx = np.full(len(vertices),-1,'i')
        self.idx[lane.idx] = np.arange(len(lane.idx))
        buf = np.empty_like(vertices)
        keys = me.shape_keys
        for k in keys.key_blocks[1:]:
            k.data.foreach_get('co',buf.ravel())
            curve = keys.animation_data.action.fcurves.find(k.path_from_id('value'))
            weight = np.array([curve.evaluate(f) for f in range(lane.start,lane.end+1)],'f')
            self.level += weight[:,None]*buf[lane.idx,2]

    def __call__(self, f, points):
        t = f-self.start
        k = np.floor(t).astype('i')
        tau = t-k
        u,v = ((points[:,:2]-self.origin)/self.pitch).T
        i,j = np.floor(u).astype('i'),np.floor(v).astype('i')
        s,t = u-i,v-j
        def z(x,y):
            index = self.idx[x+self.row*y]
            assert (index>=0).all()
            return self.level[k,index]*(1.-tau)+self.level[k+1,index]*tau
        return ((1.-np.maximum(s,t))*z(i,j)+np.minimum(s,t)*z(i+1,j+1)
                +np.maximum(s-t,0.)*z(i+1,j)+np.maximum(t-s,0.)*z(i,j+1))


def shedding(lane, level):
    """Water leaves the exposed fingers, then falls back into the moving waves."""
    rng = np.random.default_rng(3452241)
    world = lane.p.copy()
    world[:,:,:2] = world[:,:,:2]*lane.sign+lane.origin
    vel = FPS*np.gradient(world,axis=0)
    cast = []
    for f in range(526,609):
        for i,side in enumerate((-1.,1.)):
            # A short run of drops separates from the underside of a wet hand.
            # The water load diminishes quickly after it clears the surface.
            free = world[:f,7+i,2]>.061
            if free[-1]:
                age = f-1-np.flatnonzero(~free)[-1]
                wet = np.exp(-age/9.6)
                for j in range(rng.poisson(.38+8.7*wet)):
                    d = rng.random()
                    a = rng.uniform(.49,.994)
                    def sample(data):
                        line = (1.-d)*data[f-1]+d*data[f]
                        return (1.-a)*line[5+i]+a*line[7+i]
                    p = sample(world)+rng.normal([0.,0.,-.033],[.014,.012,.004])
                    v = sample(vel)*rng.uniform(.75,1.01)+rng.normal([0.,0.,-.074],[.099,.078,.079])
                    r = rng.uniform(.00129,.00374)*(.91+.158*wet)
                    cast.append([f+d,*p,*v,r,0.])
            # A few crests at the shoulder throw off a short sideways fan.
            p = world[f-1,3+i]
            speed = vel[f-1,3+i,1]
            peak = np.exp(-((p[2]-.007)/.054)**2)*smooth(speed,.28,.82)
            if rng.random()>.583*peak:
                continue
            center = p+[side*rng.uniform(.078,.146),rng.uniform(-.093,.016),0.]
            count = rng.integers(3,12)
            lift = rng.uniform(.212,.546)
            begin = f+rng.uniform(.143,.857)
            for j in range(count):
                q = center+rng.normal(0.,[.017,.033,0.])
                v = [side*rng.uniform(.106,.561),rng.uniform(-.248,.389),lift*rng.uniform(.64,1.29)]
                r = rng.uniform(.00193,.0049)
                cast.append([begin+rng.normal(0.,.074),*q,*v,r,1.])
    rows = np.array(cast)
    birth = rows[:,0]
    p = rows[:,1:4]
    v = rows[:,4:7]
    radius = rows[:,7]
    crest = rows[:,8]>.5
    height = level(birth,p)
    p[crest,2] = height[crest]+.0024
    keep = crest | (p[:,2]>height+.011)
    # First collision with the moving water. A drop must never reappear
    # after the wave which caught it falls away.
    life = np.zeros(len(rows))
    for dt in np.arange(1.,75.)/192.:
        live = np.flatnonzero(keep)
        if not len(live):
            break
        place = p[live]+dt*v[live]
        place[:,2] -= 4.905*dt*dt
        surface = level(birth[live]+dt*FPS,place)
        hit = live[place[:,2]<surface-.0037]
        life[hit] = dt
        keep[hit] = False
    active = life>.030
    rows = np.c_[p,v,radius,(birth-1.)/FPS,life][active]
    assert len(rows) and np.isfinite(rows).all()
    assert (rows[:,7:9].sum(1)*FPS+1.).max()<620.
    return rows


def add_beads(sc, rows):
    """Append one-shot seeds to the ballistic rig, preserving all previous rows."""
    me = sc.objects[CAST].data
    assert me==sc.objects['Running water • seven falls'].data and not me.shape_keys
    m = len(me.vertices)
    me.vertices.add(len(rows))
    for name,k,n in (('position',0,3),('Jet',3,3),('Radius at lip',6,1),
                     ('Launch',7,1),('Air time',8,1),('Cycle',9,1)):
        values = np.empty((len(me.vertices),n),'f')
        attr = me.attributes[name].data
        key = 'value' if n==1 else 'vector'
        attr.foreach_get(key,values.ravel())
        values[m:] = rows[:,k:k+n] if k<9 else 0.
        attr.foreach_set(key,values.ravel())
    me.update()


def apply(sc, beads=False):
    """Fit three separate wakes to PEARL. No new file, mesh, material or action."""
    o = sc.objects[WATER]
    if o.modifiers.get(LAYER) or INDEX in o.data.attributes or BANK in o.data.attributes:
        raise RuntimeError('The lane wakes are already fitted')
    assert sc.render.fps==FPS and abs(sc.render.fps_base-1.)<1.e-6
    assert np.allclose(o.matrix_world,np.eye(4)) and o.data.users==1
    me = o.data
    vertices = np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',vertices.ravel())
    def read(k):
        group = o.modifiers['Surface • Moving wakes '+str(k+1)].node_group
        image = next(node.inputs['Image'].default_value for node in group.nodes
                     if node.bl_idname=='GeometryNodeImageTexture')
        assert tuple(image.size)==(7040,12144) and image.colorspace_settings.name=='Non-Color'
        pixels = np.empty((image.size[1],image.size[0],4),'f')
        image.pixels.foreach_get(pixels.ravel())
        return pixels
    lanes = prepare(vertices,read)
    index,cache,stats = fill(lanes,len(vertices))
    if beads:
        lane = next(lane for lane in lanes if lane.number==241)
        rows = shedding(lane,Level(lane,me,vertices))
        add_beads(sc,rows)
        stats[241]['drips'] = len(rows)
    graph = modifier()
    lookup = me.attributes.new(INDEX,'INT','POINT')
    lookup.data.foreach_set('value',index)
    bank = me.attributes.new(BANK,'FLOAT_VECTOR','POINT')
    bank.data.foreach_set('vector',cache.ravel())
    me.update()
    o.modifiers.new(LAYER,'NODES').node_group = graph
    o['Lane water'] = ('Waves, small crests and entrained air follow the hand, shoulder and kick '
                       'tracks of swimmers 252, 225 and 241. The last paired pull dissolves into '
                       'the original waves as the swimmer stops.')
    return stats
