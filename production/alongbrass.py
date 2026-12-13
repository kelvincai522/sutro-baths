"""Water displaced by a seated bather on the five visible brass inclines.

Install once with alongbrass.apply(sc) on BAY. One mesh holds the pressure
folds, returning side flows and spray for all five passages. A geometry node
group reads positions and derivatives for one shutter. No frame handler,
external cache, renderer script or change to the free discharge is needed.
"""
from pathlib import Path
import numpy as np
from spec import SLIDES, bed

ROOT = Path(__file__).resolve().parent
BASE = 'Fed sheets on the toboggans'
WATER = 'On the brass • pressure at the hips'
PASS = 'On the brass • motion and break-up'
BANK = 'On the brass • sample '
VELOCITY = 'On the brass • movement per frame'
# Existing surface interfaces from the free end of the chute.
GLASS = 'Release • water under the rider'
MIST = 'Release • airborne spray'
OPTICS = 'Lace and entrained air'
FPS = 24.
GRAVITY = 9.81
# Motion source, performer row, measured bottom clearance, and half-width at
# a height of 10 mm above the lowest part of the wet suit. Distances in metres.
RIDES = {
    2: ('action',7,.012,.102),
    6: ('action',10,.012,.102),
    1: ('featured',1,.008,.108),
    5: ('featured',2,.007,.098),
    3: ('action',8,.017,.099),
}
# Water skins use a closed nine-point cross section with a repeated seam.
# Each strip ends in an unoccupied ring that is removed with its incident faces.
N = 9
LENS = 29
SHOULDER = 47
TRAIL = 34
TONGUE = 16
FANS = 12
RINGS = (LENS+1)+2*(SHOULDER+1)+4*(TRAIL+1)+FANS*(TONGUE+1)
SHEET = RINGS*N
DROPS = 480
STRIDE = SHEET+DROPS
COUNT = STRIDE*3
CIRCLE = np.linspace(0.,2.*np.pi,N)[None,:]
CO,SI = np.cos(CIRCLE),np.sin(CIRCLE)
LAT = np.array([0.,1.,0.])


def ease(p,a,b):
    t = np.clip((p-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)


def unit(p):
    return p/np.maximum(1.e-10,np.linalg.norm(p,axis=-1,keepdims=True))


def lift(v):
    return np.asarray(v)[...,None]


def fly(p,v,d,t):
    """Free trajectory and instantaneous velocity, including size-dependent drag."""
    delta = -np.expm1(-d*t)/d
    q = p+v*lift(delta)
    q[...,2] -= GRAVITY*(t-delta)/d
    u = v*lift(np.exp(-d*t))
    u[...,2] -= GRAVITY*delta
    return q,u


class Incline:
    def __init__(self,k):
        self.id = k
        source,index,self.clearance,self.half = RIDES[k]
        x,y,h,ang,self.length = SLIDES[k]
        self.origin = np.array([x,y,0.])
        ca,sa = np.cos(ang),np.sin(ang)
        self.rotation = np.array([[ca,sa,0.],[-sa,ca,0.],[0.,0.,1.]])
        self.span = .984 if k<2 else .826
        self.feed = .423 if k<2 else .367
        self.rail = .526*self.span-.051
        self.edge = .485*self.span-.025
        self.phase = 1.53*k+.636
        # The performer follows the normal offset of the plate. Invert that
        # curve to locate the surface directly under the pelvic pivot.
        self.x = np.linspace(0.,self.length,4097)
        self.z = np.array([bed(h,self.length,u)[1] for u in np.linspace(0.,1.,len(self.x))])
        angle = np.arctan(np.gradient(self.z,self.x))
        angle[[0,-1]] = 0.
        self.arc = np.r_[0.,np.cumsum(np.hypot(np.diff(self.x),np.diff(self.z)))]
        self.angle = angle
        self.total = self.arc[-1]
        pivots = self.x-.116*np.sin(angle)
        # The plate itself consists of 62 straight spans below the flowing film.
        self.panel = np.array([bed(h,self.length,j/62.) for j in range(63)])
        with np.load(ROOT/'geometry'/'perf'/(source+'_touch.npz')) as f:
            assert f['types'][index]=='rider'
            joints = (f['p'][index].astype(float)-self.origin)@self.rotation.T
        seat = joints[:,0]
        self.f = np.arange(1,len(seat)+1,dtype=float)
        self.y = seat[:,1]
        self.s = np.interp(seat[:,0],pivots,self.arc)
        self.s += np.minimum(seat[:,0],0.)+np.maximum(seat[:,0]-self.length,0.)
        i, = np.flatnonzero((self.s[:-1]<self.total)&(self.s[1:]>=self.total)&
                            (seat[1:,2]>.19)&(seat[1:,2]<.34))
        self.exit = 1+i+(self.total-self.s[i])/(self.s[i+1]-self.s[i])
        start = np.flatnonzero((self.s[:-1]<.0)&(self.s[1:]>=.0)&(self.f[:-1]<self.exit))[-1]
        self.start = 1+start-self.s[start]/(self.s[start+1]-self.s[start])
        self.first = int(np.ceil(self.start+.142))
        self.last = int(np.floor(self.exit-.084))
        assert 34<self.last-self.first<48 and np.all(np.diff(self.s[start:i+2])>0.)
        self.fans = []
        self.scatter()

    def project(self,p):
        return p@self.rotation+self.origin

    def geometry(self,s):
        x = np.interp(s,self.arc,self.x)
        z = np.interp(s,self.arc,self.z)
        a = np.interp(s,self.arc,self.angle)
        ca,sa = np.cos(a),np.sin(a)
        return xyz(x,0.,z),xyz(ca,0.,sa),xyz(-sa,0.,ca)

    def section(self,s,y,height):
        centre,tangent,normal = self.geometry(s)
        return centre+lift(y)*LAT+lift(height)*normal

    def ground(self,x,y):
        board = np.interp(x,self.panel[:,0],self.panel[:,1])
        board += .011*np.minimum(1.,abs(y)/(.478*self.span))
        # The toe bead, raised edges and rolled brass rail arrest the splash.
        rim = np.where(abs(y)>self.rail,.179,np.where(abs(y)>self.edge,.061,0.))
        return board+rim

    def position(self,f):
        return np.interp(f,self.f,self.s)

    def seat(self,f):
        s = self.position(f)
        y = np.interp(f,self.f,self.y)
        v = FPS*(self.position(f+.5)-self.position(f-.5))
        speed = np.clip((v-.63)/8.12,0.,1.)
        rem = self.total-s
        # Pressure is progressively handed to the existing runout wave.
        taper = ease(rem,.045,1.12 if self.id in (3,5) else .83)
        start = ease(s,-.018,.139)
        return s,y,v,speed,start*taper

    def intake(self,s,side):
        # The supply enters beside the negative guard. The far bank is wetted
        # later as the incoming film widens and the seat diverts the flow.
        if side<0:
            return 1.
        return .158+.842*ease(s,.028,.781)

    def bed_fade(self,s):
        return ease(s,.002,.072)*ease(s,self.total-.011,self.total-.157)

    def lens(self,f):
        """Low, clear water in the narrow space between garment and metal."""
        centre,y,v,energy,amount = self.seat(f)
        u = np.linspace(0.,1.,LENS)[:,None]
        q = .142-(.34+.072*energy)*u
        s = centre+q
        window = ease(u,-.025,.23)*ease(u,1.024,.663)
        side = (self.half+.046)*(.249+.751*window)
        wobble = np.cos(q*22.17+.683*f+self.phase)
        width = side*(1.+.061*wobble)
        b = y+width*CO+.0043*np.sin(q*26.+.71*f)
        gap = self.clearance+.009+.0046*energy
        peak = (.003+.0097*window)+.38*gap*window
        d = peak+(.002+.43*gap*window)*SI+.0096*CO**4*window
        d += .00174*np.sin(11.*q+.67*f+2.*CIRCLE)
        p = self.section(s,b,d)
        air = .042+.114*CO**4+.046*window*(1.+wobble)
        opacity = amount*window*self.bed_fade(s)*(.748+.115*SI)*ease(q,.137,.074)
        return p,air,opacity

    def curl(self,f,side):
        """The rolling pressure edge wraps the thigh and falls back along the rail."""
        centre,y,v,energy,amount = self.seat(f)
        wet = self.intake(centre,side)
        t = (f-self.start)/FPS
        u = np.linspace(0.,1.,SHOULDER)[:,None]
        q = .196-(.543+.369*energy)*u
        s = centre+q
        phase = self.phase+side*1.946
        beat = np.sin((13.39+side*1.793)*t+phase)
        corrugation = (np.sin(26.21*q+17.1*t+phase)+.53*np.cos(45.3*q+25.66*t-phase)
                       +.367*np.sin(82.4*q+34.3*t+2.*phase))
        r = np.sin(40.1*q+24.3*t-phase)+.59*np.sin(69.1*q+15.3*t+phase)
        tooth = np.maximum(0.,r)**2
        front = ease(q,.197,.043)
        tail = ease(-q,.057,.441+.195*energy)
        fade = ease(u,-.01,.168)*ease(u,1.012,.693)
        pressure = np.exp(-((q+.023+.04*energy)/(.148+.082*energy))**2)*front
        height = (.029+.035*wet+.057*energy)*pressure
        height *= .953+.213*corrugation+.107*tooth+.154*beat
        height += (.009+.026*energy)*fade*(1.+.224*corrugation)
        height *= (.36+.64*wet)
        # Resting edge reaches the underside of the garment at approximately
        # 100–110 mm from the centreline. The outer edge curls away from it.
        inside = self.half+.001+.064*tail-.034*(1.-front)
        inside += .0044*corrugation+.0088*np.sin(12.*q+phase+8.*t)
        reach = (.052+.025*wet+.073*energy)*(.165+.835*fade)
        reach *= 1.+.142*beat+.117*r
        curve = .5+.5*CO
        rim = curve**2
        thickness = (.0027+.0059*fade+.00131*r)*SI*(-side)
        radius = inside+reach*(.514*curve+.486*rim)+thickness
        lift_edge = .63*curve+.37*np.sin(curve*1.81)
        d = .0042+height*lift_edge-.618*thickness
        d += .0031*np.sin(14.8*curve+56.67*q+27.*t+phase)*curve
        b = y+side*radius
        p = self.section(s,b,d)
        # The highest points are intermittently open. Clear shoulders and
        # dark refracted troughs alternate with small aerated streaks.
        fissure = np.cos(29.3*q+18.3*t+phase)+.744*np.sin(62.*q+13.1*t+5.1*curve)
        opening = ease(curve,.327,.924)*ease(fissure,.037,.974)
        alpha = amount*wet*fade*self.bed_fade(s)*(.811+.074*r)
        alpha = alpha*(1.-opening)*(.862+.096*curve)*(1.-.314*tail)
        air = .14+.457*curve**1.7+.097*corrugation+.123*np.sin(9.8*curve+43.1*q+phase+19.*t)
        air += .112*pressure+.046*beat
        return p,np.clip(air,.024,.917),alpha

    def return_flow(self,f,side,k):
        """Interrupted low ridges carried back from the two shoulders."""
        centre,y,v,energy,amount = self.seat(f)
        t = (f-self.start)/FPS
        wet = self.intake(centre,side)
        u = np.linspace(0.,1.,TRAIL)[:,None]
        lag = (.046+.067*k)+(.291+.674*energy)*u
        s = centre-lag
        phase = self.phase+1.873*side+3.91*k
        rib = np.cos(17.52*lag-16.1*t+phase)+.58*np.sin(34.11*lag-19.7*t-1.36*phase)
        taper = ease(u,-.031,.14)*ease(u,1.007,.619)
        out = ease(lag,.011,.461+.21*energy)
        loc = self.half+.047+out*(.103+.047*energy)+.062*k
        loc += .0089*rib+.0083*np.sin(6.528*lag+phase-8.43*t)
        width = (.026-.011*k)*(.364+.636*energy)*taper*(.819+.384*rib)
        b = y+side*loc+CO*width
        h = (.011+.016*energy)*taper*(.884+.413*rib-.212*k)
        d = .009+h*(.58+.42*SI)+.431*width*CO*rib*side
        p = self.section(s,b,d)
        ragged = ease(rib,-.632,.773)
        alpha = amount*wet*taper*self.bed_fade(s)*(.016+.582*ragged)
        alpha = alpha*ease(abs(b),self.rail-.004,self.rail-.029)*(.564+.407*energy)
        air = .131+.221*ragged+.185*abs(CO)**3+.092*np.sin(14.*u+2.1*SI+8.13*t)
        return p,air,alpha

    def scatter(self):
        """Generate pulses, then find each parcel's first return to the plate."""
        rng = np.random.default_rng(613429+109*self.id)
        for side in (-1.,1.):
            time = self.start+rng.uniform(.487,1.13)+(1.18 if side>0 else 0.)
            while time<self.exit-1.09:
                pulse = Pulse(self,side,time,rng)
                self.fans.append(pulse)
                energy = self.seat(time)[3]
                time += FPS*rng.uniform(.053,.127)*(1.185-.383*energy)
        self.drops = np.vstack([fan.drops for fan in self.fans])
        a,b,c = self.drops[:,:3],self.drops[:,3:6],self.drops[:,6]
        p = np.vstack([a]+[j.roots for j in self.fans])
        v = np.vstack([b]+[j.speed for j in self.fans])
        d = np.concatenate([c]+[j.drag for j in self.fans])
        step = 1./288
        life = np.full(len(v),.371)
        for dt in np.arange(0.,.372,step):
            x,y,z = fly(p,v,d,dt)[0].T
            floor = np.maximum(self.ground(x,y)+.0015,np.interp(x,self.x,self.z)+.0101)
            hit = (z<floor)|(x<.0)|(x>self.length-.013)|(abs(y)>self.rail+.185)
            life[(life>dt)&hit] = dt
        self.life = life[:len(a)]
        for pulse,contact in zip(self.fans,life[len(a):].reshape(-1,TONGUE)):
            pulse.lifetime = np.minimum(pulse.lifetime,contact)
        self.fans.sort(key=lambda p:p.start)

    def particles(self,f):
        rows = self.drops
        age = (f-rows[:,7])/FPS
        idx = (age>=-.003)&(age<self.life)&(self.life>.013)
        age = age[idx]
        r = rows[idx]
        p,v = fly(r[:,:3],r[:,3:6],r[:,6],np.maximum(age,0.))
        fade = ease(age,-.003,.016)*ease(self.life[idx]-age,.0,.032)
        fade *= ease(self.exit-f,.112,2.242)
        fade *= ease(self.length-p[:,0],.019,.194)
        # A shutter sample cannot carry a drop into the unsupported fall.
        radius = r[:,8]*fade
        end = abs(v[:,0])*(.219/FPS)+1.86*radius
        kept = (radius>.00016)&(p[:,0]>end)&(p[:,0]<self.length-.012-end)
        grade = xyz(r[:,9],r[:,10],radius)
        return p[kept],v[kept]/FPS,grade[kept]

    def bake(self,f,sample):
        sample.fill(0.)
        point,motion,tint = sample.reshape(3,STRIDE,3)
        first = 0
        def film(shape,*args):
            nonlocal first
            p,air,opacity = shape(f,*args)
            nr = len(p)
            target = slice(first,first+nr*N)
            first += (nr+1)*N
            if np.max(opacity)<.015:
                return
            dt = .063
            v = (shape(f+dt,*args)[0]-shape(f-dt,*args)[0])/(2.*dt)
            x,y,z = np.moveaxis(p,-1,0)
            weight = np.minimum(1.,opacity)*ease(z-self.ground(x,y),-.001,.0071)
            end = abs(v[:,:,0])*.219
            weight *= ease(x-end,.001,.024)*ease(self.length-x-end,.012,.059)
            valid = weight>.013
            q = np.where(valid[...,None],self.project(p),0.)
            u = np.where(valid[...,None],v@self.rotation,0.)
            point[target] = q.reshape(-1,3)
            motion[target] = u.reshape(-1,3)
            tint[target] = xyz(air,weight,0.).reshape(-1,3)
        film(self.lens)
        for side in (-1.,1.):
            film(self.curl,side)
            for k in range(2):
                film(self.return_flow,side,k)
        live = 0
        for pulse in self.fans:
            if pulse.start>f+.112:
                break
            if pulse.end>=f-.112:
                film(pulse.sheet)
                live += 1
        assert first<=SHEET,(f,self.id,first,live)
        p,v,c = self.particles(f)
        end = SHEET+len(p)
        assert end<=STRIDE,(f,self.id,len(p))
        point[SHEET:end] = self.project(p)
        motion[SHEET:end] = v@self.rotation
        tint[SHEET:end] = c
        assert np.isfinite(sample).all() and np.min(tint)>=0. and np.max(tint)<=1.001
        return int(np.count_nonzero(point[:SHEET,0])),len(p),live


class Pulse:
    """A rolling edge becomes a short film and a family of separate drops."""
    def __init__(self,body,side,f,rng):
        rand = rng.uniform
        self.body,self.side = body,side
        self.phase = rand(-np.pi,np.pi)
        self.kick = rand(.793,1.245)
        self.hold = rand(.539,.976)
        self.out = rand(.852,1.382)
        self.base = rand(-.064,.103)
        self.width = rand(.0161,.039)
        self.quality = rand(.694,.933)
        self.duration = rand(.053,.121)
        self.start = f
        self.r = np.linspace(1.,0.,TONGUE)
        self.launch = f+FPS*self.duration*self.r
        p,v,tangent,normal,energy,wet = self.lift_water(self.r)
        self.roots = p
        self.speed = v
        self.drag = np.full(TONGUE,.671)
        self.level = energy
        self.wet = wet
        self.peak = .5+.5*np.sin(10.1*self.r+1.36*self.phase)
        self.fray = self.phase+15.83*self.r+.83*np.sin(self.phase+7.91*self.r)
        lifespan = rand(.079,.161)+.034*energy
        self.lifetime = lifespan*(.893+.178*self.peak+.131*np.cos(self.fray))
        self.end = self.launch.max()+FPS*(np.max(self.lifetime)+.014)
        # Transverse basis of a thin folded sheet in the moving seat frame.
        driver = lift(np.maximum(.71,(1.-self.hold)*(.63+8.12*energy)))*tangent
        axis = unit(driver-.787*lift((v*LAT).sum(-1))*LAT-.841*lift((v*normal).sum(-1))*normal)
        across = unit(np.cross(normal,axis))
        high = unit(np.cross(axis,across))
        turn = side*(.53+.242*np.sin(self.fray)+.62*self.peak)
        self.across = across*lift(np.cos(turn))+high*lift(np.sin(turn))
        self.through = unit(np.cross(axis,self.across))
        # A few denser points are ejected from each moving tip. Others remain
        # in the fragmented sheet, then return to the brass under gravity.
        n = int(rand(14.,28.)*(.624+.723*np.mean(energy)))
        m = max(2,n//7)
        cluster = rng.integers(0,m,n)
        r = np.clip(rand(.017,.983,m)[cluster]+rng.normal(0.,.116,n),0.,1.)
        pos,jet,tangent,normal,level,wet = self.lift_water(r)
        pos += rng.normal(.0,[.0074,.0061,.0063],(n,3))
        speed = rand(.79,1.197,m)[cluster]
        jet += lift(rng.normal(.0,.493,n))*tangent
        jet += lift(rand(-.188,.336,n)*side)*LAT
        jet += lift(rand(-.19,.422,n)+.216*level)*normal
        jet *= lift(speed)
        size = np.clip(rng.lognormal(-5.976,.531,n),.00068,.00573)
        size *= (.866+.233*level)*(.62+.409*wet)
        drag = .318+.00241/size
        birth = self.start+FPS*(self.duration*r+rng.normal(0.,.00361,n))
        self.drops = np.c_[pos,jet,drag,birth,size,rand(.19,.883,n),
                           wet*rand(.652,.944,n)]

    def lift_water(self,r):
        time = self.start+FPS*self.duration*r
        centre,y,v,energy,amount = self.body.seat(time)
        wet = self.body.intake(centre,self.side)
        corrugation = np.sin(7.381*r+self.phase)+.513*np.cos(11.7*r-self.phase)
        s = centre+self.base+.011*corrugation
        p,t,n = self.body.geometry(s)
        b = self.body.half+.058+.041*energy+.013*np.cos(6.71*r-self.phase)
        h = .037+.035*energy+.008*corrugation
        p += lift(y+self.side*b)*LAT+lift(h)*n
        tangent = v*(self.hold+.092*corrugation)+.238
        outward = (.514+1.215*energy)*self.out*(1.+.146*corrugation)
        normal = (.407+1.078*energy)*self.kick*(1.+.157*corrugation)
        normal *= .687+.313*wet
        speed = lift(tangent)*t+lift(self.side*outward)*LAT+lift(normal)*n
        return p,speed,t,n,energy,wet*amount

    def sheet(self,f):
        age = (f-self.launch)/FPS
        elapsed = np.maximum(.0,age)
        location,velocity = fly(self.roots,self.speed,self.drag,elapsed)
        turn = self.fray+21.54*elapsed+.684*np.sin(6.4*self.r)
        crack = np.sin(turn)+.441*np.sin(1.826*turn+self.phase)
        squeeze = 1.-.786*ease(elapsed,.021,.122)*ease(crack,.055,.948)
        extent = (.821+.243*self.peak)*squeeze*(.63+.486*self.level)
        front = ease(self.r,-.058,.14)*ease(self.r,1.066,.865)
        width = self.width*extent*(.24+.76*front)
        thickness = .00297*extent*(.731+.269*front)
        radial = lift(width)*CO
        bend = lift(thickness)*SI+.262*lift(width)*CO**2
        p = location[:,None,:]+lift(radial)*self.across[:,None,:]+lift(bend)*self.through[:,None,:]
        alpha = self.wet*self.quality*ease(age,-.003,.018)*ease(self.lifetime-age,.0,.044)
        alpha *= (.293+.707*front)*(.655+.345*squeeze)
        alpha *= ease(self.body.exit-f,.206,2.673)
        hole = ease(np.sin(lift(turn)+CO*4.15),.39,.993)*lift(ease(age,.039,.123))
        air = .246+.379*abs(CO)**3+lift(.173*self.peak+.119*crack)
        return p,np.clip(air,.021,.864),lift(alpha)*(1.-hole)


class Builder:
    """Frame-indexed geometry. Only the current exposure has visible topology."""
    def __init__(self):
        import bpy
        self.bpy = bpy
        tree = bpy.data.node_groups.new(PASS,'GeometryNodeTree')
        for direction in ('INPUT','OUTPUT'):
            tree.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
        tree.is_modifier = True
        self.tree = tree

    def node(self,name,x,y,label='',**options):
        n = self.tree.nodes.new(name)
        n.location = (x,y)
        n.label = label
        for k,val in options.items():
            setattr(n,k,val)
        return n

    def set(self,node,k,v):
        if isinstance(v,self.bpy.types.NodeSocket):
            self.tree.links.new(v,node.inputs[k])
        else:
            node.inputs[k].default_value = v

    def op(self,name,x,y,inputs,label='',out=0,**options):
        n = self.node(name,x,y,label,**options)
        for k,v in inputs.items():
            self.set(n,k,v)
        return n.outputs[out]

    def math(self,operation,x,y,*args,label=''):
        return self.op('ShaderNodeMath',x,y,dict(enumerate(args)),label,operation=operation)

    def vec(self,operation,x,y,a,b=None):
        inputs = {0:a}
        if b is not None:
            inputs[3 if operation=='SCALE' else 1] = b
        return self.op('ShaderNodeVectorMath',x,y,inputs,
                       out='Value' if operation=='LENGTH' else 'Vector',operation=operation)

    def attribute(self,name,x,y):
        return self.op('GeometryNodeInputNamedAttribute',x,y,{'Name':name},data_type='FLOAT_VECTOR')

    def write(self,geo,key,value,x,y):
        return self.op('GeometryNodeStoreNamedAttribute',x,y,
                       {'Geometry':geo,'Name':key,'Value':value},data_type='FLOAT_VECTOR',domain='POINT')

    def evaluate(self,source,data,lag,spray):
        row = -693 if spray else 1535
        i = self.node('GeometryNodeInputIndex',-1610,row-509).outputs[0]
        if spray:
            i = self.math('ADD',-1387,row-473,i,SHEET)
        j = self.math('ADD',-1079,row-528,i,STRIDE)
        k = self.math('ADD',-1078,row-756,i,2*STRIDE)
        def read(index,h,label):
            return self.op('GeometryNodeSampleIndex',-806,row-h,
                           {'Geometry':source,'Index':index,'Value':data},label,
                           data_type='FLOAT_VECTOR',domain='POINT')
        point = read(i,207,'Surface or airborne drop')
        rate = read(j,554,'Movement during one frame')
        grade = read(k,941,'Entrained air, coverage, radius')
        drift = self.vec('SCALE',-528,row-583,rate,lag)
        pos = self.vec('ADD',-269,row-272,point,drift)
        if spray:
            domain = self.op('GeometryNodeMeshLine',-285,row+155,{'Count':DROPS},'Loose spray')
        else:
            domain = self.op('GeometryNodeMeshGrid',-281,row+201,{'Vertices X':RINGS,'Vertices Y':N},
                             'Water folds and rolled edges')
        wet = self.op('GeometryNodeSetPosition',19,row+181,{'Geometry':domain,'Position':pos})
        shaded = self.write(wet,OPTICS,grade,260,row+159)
        if spray:
            shaded = self.write(shaded,VELOCITY,rate,510,row+156)
        current = self.node('GeometryNodeInputPosition',84,row-347).outputs[0]
        x = self.op('ShaderNodeSeparateXYZ',326,row-388,{0:current},out='X')
        empty = self.math('LESS_THAN',562,row-389,x,1.)
        return self.op('GeometryNodeDeleteGeometry',774,row+122,
                       {'Geometry':shaded,'Selection':empty},'Separate torn edges',domain='POINT')

    def droplets(self,seeds,material):
        wet = self.attribute(OPTICS,958,-1123)
        motion = self.attribute(VELOCITY,993,-1681)
        r = self.op('ShaderNodeSeparateXYZ',1181,-1143,{0:wet},out='Z')
        speed = self.vec('LENGTH',1235,-1662,motion)
        # The shutter already displaces each drop. This modest elongation is
        # only the shape of the drop itself. Scaling preserves its volume.
        stretch = self.math('MULTIPLY_ADD',1459,-1621,speed,3.12,1.12)
        scale = self.math('POWER',1664,-1425,stretch,-1./3.)
        short = self.math('MULTIPLY',1863,-1119,r,scale)
        long = self.math('MULTIPLY',2071,-1344,short,stretch)
        size = self.op('ShaderNodeCombineXYZ',2278,-1091,{0:short,1:short,2:long})
        orient = self.op('FunctionNodeAlignRotationToVector',2082,-1673,
                         {'Vector':motion},'Direction of travel',axis='Z')
        sphere = self.op('GeometryNodeMeshIcoSphere',1510,-813,{'Radius':1.,'Subdivisions':2})
        rounded = self.op('GeometryNodeSetShadeSmooth',1750,-833,
                          {'Geometry':sphere,'Shade Smooth':True},domain='FACE')
        drops = self.op('GeometryNodeInstanceOnPoints',2526,-570,
                        {'Points':seeds,'Instance':rounded,'Rotation':orient,'Scale':size})
        mesh = self.op('GeometryNodeRealizeInstances',2789,-586,{'Geometry':drops},'Shutter motion')
        return self.op('GeometryNodeSetMaterial',3028,-590,{'Geometry':mesh,'Material':material})

    def build(self,glass,mist,windows):
        source = self.node('NodeGroupInput',-2634,1649).outputs[0]
        frame = self.node('GeometryNodeInputSceneTime',-2743,366).outputs['Frame']
        central = self.math('ROUND',-2483,488,frame,label='Exposure number')
        delta = self.math('SUBTRACT',-2248,196,frame,central,label='Time within shutter')
        prefix = self.node('FunctionNodeInputString',-2289,1453)
        prefix.string = BANK
        number = self.op('FunctionNodeValueToString',-2292,1176,{'Value':central,'Decimals':0})
        key = self.node('GeometryNodeStringJoin',-1994,1397,'Read a single frame')
        self.set(key,'Strings',number)
        self.set(key,'Strings',prefix.outputs[0])
        data = self.attribute(key.outputs[0],-1736,1494)
        skin = self.evaluate(source,data,delta,False)
        polished = self.op('GeometryNodeSetShadeSmooth',1098,1673,
                           {'Geometry':skin,'Shade Smooth':True},domain='FACE')
        film = self.op('GeometryNodeSetMaterial',1374,1672,{'Geometry':polished,'Material':glass})
        spray = self.droplets(self.evaluate(source,data,delta,True),mist)
        join = self.node('GeometryNodeJoinGeometry',3285,717)
        self.set(join,'Geometry',spray)
        self.set(join,'Geometry',film)
        enabled = None
        for i,(station,lo,hi) in enumerate(windows):
            cond = self.math('COMPARE',-1494+551*i,2619,central,(lo+hi)*.5,(hi-lo)*.5+.11,
                             label='Slide %d · %d–%d'%(station,lo,hi))
            enabled = cond if enabled is None else self.math('MAXIMUM',-1227+551*i,2634,enabled,cond)
        active = self.op('GeometryNodeSwitch',3557,1110,
                         {'Switch':enabled,'True':join.outputs[0]},'Only when occupied',input_type='GEOMETRY')
        self.set(self.node('NodeGroupOutput',3787,1129),0,active)
        assert all(link.is_valid for link in self.tree.links)
        return self.tree


def apply(sc):
    """Bake all five descents on BAY without changing the riders or runout."""
    import bpy
    if sc.objects.get(WATER):
        raise RuntimeError('Water along the brass is already installed')
    assert sc.render.fps==FPS and abs(sc.render.fps_base-1.)<1.e-6
    original = sc.objects[BASE]
    glass = bpy.data.materials[GLASS]
    mist = bpy.data.materials[MIST]
    me = bpy.data.meshes.new(WATER)
    me.vertices.add(COUNT)
    me.vertices.foreach_set('co',np.zeros(COUNT*3,'f'))
    me.update()
    values = np.empty((COUNT,3),'f')
    stats = {}
    windows = []
    for station in RIDES:
        run = Incline(station)
        uses = []
        for frame in range(run.first,run.last+1):
            n,nd,_ = run.bake(frame,values)
            if not n and not nd:
                continue
            key = BANK+str(frame)
            a = me.attributes.new(key,'FLOAT_VECTOR','POINT')
            assert a.name==key
            a.data.foreach_set('vector',values.ravel())
            uses.append((frame,n,nd))
        start,end = uses[0][0],uses[-1][0]
        assert len(uses)==end-start+1
        windows.append((station,start,end))
        stats[station] = {'range':(start,end),'peak_film':max(r[1] for r in uses),
                          'peak_drops':max(r[2] for r in uses)}
    me.update()
    tree = Builder().build(glass,mist,windows)
    ob = bpy.data.objects.new(WATER,me)
    original.users_collection[0].objects.link(ob)
    ob.modifiers.new(PASS,'NODES').node_group = tree
    ob.cycles.use_motion_blur = True
    ob.cycles.use_deform_motion = True
    ob['Brass slides'] = ('Rolling pressure folds and individual droplets on the incline only. '
                          'Sampled within the shutter from the passing rider and plate geometry.')
    return stats
