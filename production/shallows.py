"""Shallow sculling and advancing wakes for the approach to the first board.

The body tracks are sampled from the armatures, including the small shoulder
and torso turns in RIBBON. A local gravity-capillary solver runs at build time.
Each patch is fitted on the connected water and stored inside its mesh. Playback
uses stock Geometry Nodes and the two existing wide-pool atlases.
"""
import numpy as np

WATER = 'Seawater • capillary ripples and gravity waves'
TITLE = 'Shallows • sculling and swimming'
PREFIX = 'Shallows • '
BANK = PREFIX+'surface history'
LOOKUP = PREFIX+'sample number'
SURFACE = PREFIX+'local waves'
FPS = 24.
LAST = 423
# Fast arm recoveries are stored at full shutter cadence. Slower sculls
# interpolate at the same half-rate as the original water.
FAST = {223,241,242,251,262}
# First visible disturbance, full strength, start of decay, return to original.
# Numbers correspond to the performers, with separate phases for every pair.
WINDOWS = (
    ((223,), (171,209,345,381)),
    ((224,), (1,1,87,119)),
    ((238,239,240), (209,253,399,LAST)),
    ((241,), (123,181,401,LAST)),
    ((242,), (171,213,401,LAST)),
    ((243,244), (125,171,403,LAST)),
    ((245,246,247,248), (103,153,403,LAST)),
    ((249,250), (91,141,399,LAST)),
    ((251,), (1,1,207,245)),
    ((253,254), (25,67,349,373)),
    ((255,256,257), (15,59,327,355)),
    ((258,259,260,261,262), (1,1,221,249)),
    ((287,), (1,1,71,93)),
    ((288,289,290), (1,1,81,107)),
    ((291,292,293,294), (1,1,107,133)),
    ((295,), (1,1,39,63)),
    ((297,298,299,300,301), (1,1,141,167)),
    ((302,303,304), (1,1,165,187)),
)


def ease(x,a,b):
    t = np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def matrices(q):
    """Batched quaternion rotation from the existing action channels."""
    a,b,c,d = (q/np.linalg.norm(q,axis=1)[:,None]).T
    return np.stack((1.-2.*(c*c+d*d), 2.*(b*c-a*d), 2.*(b*d+a*c),
                     2.*(b*c+a*d), 1.-2.*(b*b+d*d), 2.*(c*d-a*b),
                     2.*(b*d-a*c), 2.*(c*d+a*b), 1.-2.*(b*b+c*c)),axis=-1).reshape(-1,3,3)


def contact(rig):
    """World positions in metres, sampled without advancing the shot or its modifiers."""
    assert rig.type=='ARMATURE' and rig.rotation_mode=='QUATERNION' and not rig.parent
    n = LAST+4
    curves = {}
    for c in rig.animation_data.action.fcurves:
        curves.setdefault(c.data_path,{})[c.array_index] = c

    def read(path,static):
        data = np.tile(np.array(static,dtype=float),(n,1))
        for axis,curve in curves.get(path,{}).items():
            data[:,axis] = [curve.evaluate(f) for f in range(1,n+1)]
        return data

    root = read('location',rig.location)
    world = matrices(read('rotation_quaternion',rig.rotation_quaternion))
    joints = {}
    bones = rig.data.bones
    def joint(name):
        if name not in joints:
            bone = bones[name]
            base = np.asarray(bone.head_local)
            if bone.parent:
                pos,rot = joint(bone.parent.name)
                base = base-np.asarray(bone.parent.head_local)
            else:
                pos,rot = root,world
            pose = rig.pose.bones[name]
            q = read(pose.path_from_id('rotation_quaternion'),pose.rotation_quaternion)
            # Use an orthonormal rest basis even on a long chain of joints.
            rest = np.asarray(bone.matrix_local.to_quaternion().to_matrix(),dtype=float)
            joints[name] = pos+rot@base,rot@rest@matrices(q)@rest.T
        return joints[name]

    def point(name,offset=None):
        p,r = joint(name)
        if offset is not None:
            p = p+r@np.asarray(offset)
        return p

    points = np.empty((n,16,3))
    points[:,0] = root
    size = bones['Head'].head_local.z/.632
    points[:,1] = point('Chest',[0.,-.066,.089])
    points[:,2] = point('Head',[0.,-.037*size,.009*size])
    points[:,13] = point('Neck')
    for i,side in enumerate(('.L','.R')):
        for k,stem in ((3,'Upper arm'),(5,'Forearm'),(9,'Shin'),(14,'Hand')):
            points[:,k+i] = point(stem+side)
        for k,stem,distance in ((7,'Hand',.84),(11,'Foot',1.02)):
            b = bones[stem+side]
            points[:,k+i] = point(stem+side,(b.tail_local-b.head_local)*distance)
    return points


def tracks(sc):
    actors = {}
    for obj in sc.objects:
        k = obj.name.split('  ·  ')
        if len(k)==2 and k[0] in ('Treading water','breast','slow','overarm') and k[1].isdigit():
            actors[int(k[1])] = obj.parent
    wanted = {number for people,_ in WINDOWS for number in people}
    return {number:contact(actors[number]) for number in sorted(wanted|{252})}


def prior_stroke(body):
    """Continue the first scull backwards to warm up the surface at frame 1."""
    # Match both position and velocity. Remove drift over the preceding cycle.
    speed = np.gradient(body,axis=0)
    arm = body[:,3:9]-body[:,1,None]
    options = np.arange(29,48)
    merit = np.mean((arm[options]-arm[0])**2,axis=(1,2))
    merit += 8.*np.mean((speed[options,3:9]-speed[0,3:9])**2,axis=(1,2))
    beat = options[merit.argmin()]
    old = body[beat-28:beat].copy()
    old -= body[beat]-body[0]
    return old


class Eddies:
    """Small intermittent groups of bubbles moving with the local current."""
    def __init__(self,rng):
        self.rng = rng
        self.live = np.empty((0,12))
        self.burst = []
        u,v = np.meshgrid(np.arange(-3,4),np.arange(-3,4))
        self.u,self.v = u.ravel(),v.ravel()

    def release(self,f,p,v,side,strength,lift):
        # A submerged hand affects surface pressure, but cannot throw white
        # water into the air. Only wetted edges near the surface emit froth.
        if strength<.025:
            return
        rng = self.rng
        count = rng.poisson(strength)
        if not count:
            return
        points = p[:2]+rng.normal(0.,(.026,.025),(count,2))
        flow = v[:2]*rng.uniform(.16,.39,(count,1))+side*rng.uniform(.05,.26,(count,1))
        flow += rng.normal(0.,.143,(count,2))
        radius = rng.uniform(.021,.051,count)
        intensity = rng.uniform(.048,.152,count)*lift
        life = rng.uniform(.32,1.08,count)
        turn = rng.uniform(-11.2,11.2,count)
        phase = rng.uniform(0.,2.*np.pi,count)
        drift = side*rng.uniform(.026,.092,(count,1))+rng.normal(0.,.046,(count,2))
        born = f+rng.uniform(-.596,.31,count)
        self.burst.append(np.c_[born,life,points,flow,drift,turn,phase,radius,intensity])

    def advect(self,f,grid):
        self.live = self.live[f-self.live[:,0]<FPS*self.live[:,1]]
        if self.burst:
            self.live = np.concatenate([self.live]+self.burst)
            self.burst = []
        born,life,x,y,vx,vy,ax,ay,turn,phase,radius,density = self.live.T
        age = np.maximum(0.,(f-born)/FPS)
        drag = -np.expm1(-3.2*age)/3.2
        direction = phase+turn*age
        # Initial transfer of momentum, rotation in the shear and slow decay.
        x = x+drag*vx+ax*age+.016*(np.cos(direction)-np.cos(phase))
        y = y+drag*vy+ay*age+.016*(np.sin(direction)-np.sin(phase))
        alpha = density*ease(age,0.,.082)*ease(age/life,1.,.32)*np.exp(-1.32*age)
        weight = radius+.024*age
        spread = weight**2+.000416
        px,py = (x-grid.x[0])/grid.pitch[0],(y-grid.y[0])/grid.pitch[1]
        i = np.rint(px).astype('i')[:,None]+self.u
        j = np.rint(py).astype('i')[:,None]+self.v
        d2 = ((px[:,None]-i)*grid.pitch[0])**2+((py[:,None]-j)*grid.pitch[1])**2
        q = (alpha*weight**2/spread)[:,None]*np.exp(-d2/spread[:,None])
        inside = (i>=0)&(j>=0)&(i<grid.nx)&(j<grid.ny)
        field = np.bincount((i+grid.nx*j)[inside],q[inside],minlength=grid.nx*grid.ny)
        return .469*np.tanh(field.reshape(grid.ny,grid.nx)/.46)


class ShortWaves:
    """Anisotropic packets released by the roll and by upward sculling.

    A waterline contact parts immediately. A moving palm transfers momentum
    to the underside of the surface over a longer distance, with a delay.
    """
    def __init__(self,number):
        self.rng = np.random.default_rng(259730+number)
        self.charge = self.rng.uniform(0.,1.,(2,2))
        self.live = []
        m,n = np.meshgrid(np.arange(-14,15),np.arange(-14,15))
        self.u,self.v = m.ravel(),n.ravel()
        self.energy = self.rng.uniform(.92,1.08)
        self.aeration = self.rng.uniform(.91,1.09)

    def lift(self,f,source,hand,side,p,v,effort,energy):
        """A faster sweep releases more wavelets before the hand turns."""
        self.charge[source,hand] += effort/FPS
        if self.charge[source,hand]<1.:
            return
        self.charge[source,hand] -= 1.
        rng = self.rng
        speed = np.linalg.norm(v[:2])
        direction = .73*v[:2]/max(.25,speed)+side*rng.uniform(.51,1.03)
        angle = np.arctan2(direction[1],direction[0])+rng.normal(0.,.77)
        unit = np.array([np.cos(angle),np.sin(angle)])
        if source==0:
            # The broken crest is outboard of the wet cloth. Individual
            # shoulders roll through the water at different times.
            lag = rng.uniform(.002,.041)
            xy = p[:2]+side*rng.uniform(.02,.083)
            size = rng.uniform(.188,.304)
            level = rng.uniform(.016,.028)
            air = rng.uniform(.151,.337)
            opening = rng.uniform(.963,2.91)
        else:
            # A broad boil follows the scull. Very little air accompanies
            # the smaller crests above the submerged forearm and palm.
            depth = max(.0,-p[2]-.041)
            lag = .026+depth*rng.uniform(.42,.78)
            xy = p[:2]+lag*.48*v[:2]
            size = rng.uniform(.215,.321)
            level = rng.uniform(.017,.029)
            air = rng.uniform(.019,.084)
            opening = rng.uniform(.737,2.10)
        xy += rng.normal(0.,.023,2)
        drift = v[:2]*rng.uniform(.19,.38)+side*.07
        speed = np.linalg.norm(drift)
        drift *= min(1.,.52/max(speed,1.e-4))
        entry = f+FPS*lag-self.charge[source,hand]*FPS/effort
        gain = energy*self.energy*level
        aeration = self.aeration*air*energy
        self.live.append([entry,*xy,*drift,*unit,size,gain,aeration,opening,
                          rng.uniform(-.88,1.27),rng.uniform(.96,1.29),
                          rng.uniform(-.13,.13),rng.uniform(.38,2.64)])

    def advance(self,f,p,v,side):
        self.live = [e for e in self.live if f-e[0]<FPS*1.17]
        for i,d in enumerate((side,-side)):
            shoulder = p[3+i]
            velocity = v[3+i]
            # Wet shoulder to base of neck. When the shoulder is deeper,
            # the head and the neck still part the water.
            wet = np.exp(-((shoulder[2]+.048)/.087)**2)
            reach = .406+.47*wet
            contact = p[13]+reach*(shoulder-p[13])
            move = v[13]+reach*(velocity-v[13])
            speed = np.linalg.norm(move[:2])
            strength = .412+.62*wet+.506*abs(move[2])+.35*speed
            count = 2.97+2.91*speed+2.73*abs(move[2])
            self.lift(f,0,i,d,contact,move,count,strength)
            elbow = p[5+i]
            palm = p[7+i]
            pos = .38*elbow+.62*palm
            vel = .38*v[5+i]+.62*v[7+i]
            speed = np.linalg.norm(vel[:2])
            momentum = .452*speed+max(vel[2],0.)+.238*abs(vel[2])
            near = np.exp(-max(0.,-pos[2]-.192)/.252)
            strength = near*(.64+1.16*momentum)
            count = near*(3.94+4.88*momentum)
            self.lift(f,1,i,d,pos,vel,count,strength)

    def sample(self,f,grid):
        if not self.live:
            return np.zeros_like(grid.load),np.zeros_like(grid.load)
        rows = np.asarray(self.live)
        born,x,y,u,v,ex,ey,length,height,gas,opening,phase,aspect,bend,detail = rows.T[:,:,None]
        time = np.maximum(0.,(f-born)/FPS)
        drift = -np.expm1(-3.2*time)/3.2
        x = x+u*drift
        y = y+v*drift
        i = np.rint((x-grid.x[0])/grid.pitch[0]).astype('i')+self.u
        j = np.rint((y-grid.y[0])/grid.pitch[1]).astype('i')+self.v
        dx = grid.x[0]+i*grid.pitch[0]-x
        dy = grid.y[0]+j*grid.pitch[1]-y
        along = dx*ex+dy*ey
        cross = dy*ex-dx*ey
        r = np.sqrt(along**2+(cross*aspect)**2+.00087)
        direction = np.exp(opening*(along/r-1.))
        # The wave group and the individual gravity-capillary crests within
        # it have different speeds. Crests form, travel ahead and dissolve.
        k = 2.*np.pi/length
        omega = np.sqrt(9.81*k+.000072*k**3)
        group = (9.81+.000216*k*k)/(2.*omega)
        s = r-.108+cross*bend
        packet = np.exp(-((s-group*time)/(.151+.068*time))**2)
        age = ease(time,0.,.111)*ease(time,1.17,.646)*np.exp(-1.382*time)
        envelope = packet*direction*age
        angle = k*s-omega*time+phase
        wave = np.cos(angle)
        positive = np.maximum(wave,0.)**2
        # Entrained air catches on short sections of a curling crest.
        broken = (.57+.43*np.sin(detail+32.*cross-3.47*time))**2
        lift = height*envelope*wave
        bubbles = gas*envelope*positive*broken
        inside = (i>=0)&(j>=0)&(i<grid.nx)&(j<grid.ny)
        sites = (i+grid.nx*j)[inside]
        def add(q):
            a = np.bincount(sites,weights=q[inside],minlength=grid.nx*grid.ny)
            return a.reshape(grid.ny,grid.nx)
        return add(lift),add(bubbles)


class Patch:
    """Forced, damped Fourier modes on a fixed patch of the surface."""
    def __init__(self, number, window, poses, x,y):
        self.number = number
        self.stride = 1 if number in FAST else 2
        self.start,self.full,self.fade,self.stop = window
        self.body = poses[number]
        self.nearby = poses[252]
        # Break the broad shoulder highlights most clearly on the near
        # sculling groups. The length swimmers already have a separate pull.
        if number in (223,224,241,242,251,287):
            self.shear = None
            self.ripple = 0.
        else:
            self.shear = ShortWaves(number)
            self.ripple = (.772 if number<=240 else .904 if number<=248 else
                           1.24 if number in (249,250) else
                           1.32 if 288<=number<=295 else 1.067)
            if self.stop==LAST:
                # Let each pair settle at its own shoulder recovery instead
                # of letting all disturbance vanish in one common phase.
                phases = np.arange(406,415,2)
                h = self.body[:,3:5,2]
                rise = FPS*np.gradient(h,axis=0)
                effort = (h[phases-1]+.152)*5.+rise[phases-1]
                mid = int(phases[np.argmax(effort.max(1))])
                self.stop = min(LAST,mid+11)
                self.fade = mid*2-self.stop
        self.pitch = np.array([(x[-1]-x[0])/(len(x)-1),(y[-1]-y[0])/(len(y)-1)],float)
        self.rng = np.random.default_rng(111746+number)
        self.air = Eddies(self.rng)
        self.effort = self.rng.uniform(.87,1.18)
        self.fizz = self.rng.uniform(.81,1.21)
        pos = self.body[max(0,self.start-30):self.stop,1,:2]
        center = .5*(pos.max(0)+pos.min(0))
        ix,iy = np.rint((center-[x[0],y[0]])/self.pitch).astype('i')
        self.nx,self.ny = np.ceil((np.ptp(pos,axis=0)+4.60)/(16*self.pitch)).astype(int)*16
        self.x0,self.y0 = ix-self.nx//2,iy-self.ny//2
        self.x = x[self.x0:self.x0+self.nx]
        self.y = y[self.y0:self.y0+self.ny]
        assert len(self.x)==self.nx and len(self.y)==self.ny
        self.rows = (np.arange(self.nx,dtype='i')+self.x0
                     +len(x)*(np.arange(self.ny,dtype='i')+self.y0)[:,None])
        self.load = np.zeros((self.ny,self.nx))
        self.h = np.fft.rfft2(self.load)
        self.v = self.h.copy()
        # Deep water dispersion. An exponential loss removes the short chop
        # before the longer gravity waves left by the shoulders.
        u = np.fft.rfftfreq(self.nx,self.pitch[0])
        v = np.fft.fftfreq(self.ny,self.pitch[1])
        k = 2.*np.pi*np.hypot(u,v[:,None])
        w2 = 9.81*k+.000072*k**3
        decay = self.rng.uniform(.92,1.18)+.00132*k*k
        w = np.sqrt(np.maximum(1.e-12,w2-decay**2))
        e = np.exp(-decay/FPS)
        s,c = e*np.sin(w/FPS)/w,e*np.cos(w/FPS)
        self.hh,self.hv = c+decay*s,s
        self.vh,self.vv = -w2*s,c-decay*s

    def pressure(self,p,v,r,effort,skin=0.):
        """Broaden and weaken a submerged moving source with depth."""
        x,y,z = p
        depth = max(-z-.56*r,0.)
        high = max(z-.64*r,0.)
        wet = np.exp(-depth/(r+.124)-(high/(.57*r+.015))**2)
        if wet<.018:
            return
        width = r+.327*depth
        a = int(np.ceil(2.95*width/self.pitch[0]))
        i = int(round((x-self.x[0])/self.pitch[0]))
        j = int(round((y-self.y[0])/self.pitch[1]))
        xx,yy = slice(max(0,i-a),i+a+1),slice(max(0,j-a),j+a+1)
        vx,vy,vz = v
        speed = np.hypot(vx,vy)
        # Dynamic head from the horizontal speed. An entering hand presses
        # down, and its recovery draws a crest back through the waterline.
        speed_cap = np.sqrt(1.+(speed/1.72)**2)
        push = .058*speed/speed_cap**2+.006/speed_cap
        lift = .0167*np.tanh(2.74*vz)+skin+.147*speed*push
        u,w = (self.x[xx]-x)/width,(self.y[yy,None]-y)/width
        self.load[yy,xx] += wet*effort*np.exp(-u*u-w*w)*(lift+push*(vx*u+vy*w))

    def force(self,f,p,v,side,flat):
        self.load.fill(0.)
        neck = .57*p[13]+.43*p[2]
        nv = .57*v[13]+.43*v[2]
        self.pressure(neck,nv,.106,.884,.0041)
        self.pressure(p[1],v[1],.197,.913,-.0017)
        if flat>.02:
            self.pressure(p[0],v[0],.222,.62*flat,-.009)
        for i,direction in enumerate((side,-side)):
            shoulder = p[3+i]
            arm = v[3+i]
            self.pressure(shoulder,arm,.088,.868,.003)
            # Pressure from a sculling forearm reaches the surface even
            # with the fingers 25 to 35 cm below it.
            for a,b,t,r,factor in ((3,5,.39,.084,.62),(5,5,0.,.075,.552),
                                   (5,14,.56,.074,.528),(14,7,.63,.078,.691)):
                pos = (1.-t)*p[a+i]+t*p[b+i]
                vel = (1.-t)*v[a+i]+t*v[b+i]
                self.pressure(pos,vel,r,factor)
                if b==7 and abs(pos[2])<.164:
                    touch = np.exp(-((pos[2]+.013)/.071)**2)
                    speed = .244*np.linalg.norm(vel[:2])+1.18*abs(vel[2])
                    self.air.release(f,pos,vel,direction,4.25*touch*speed,1.26)
            # Only the upper edges of the shoulders and the collar meet the
            # air on an ordinary scull. Give each side its own release times.
            edge = shoulder.copy()
            edge[:2] += direction*.052
            roll = np.exp(-((shoulder[2]+.032)/.077)**2)
            pace = np.hypot(*arm[:2])
            impact = roll*(.25+.837*pace+.955*abs(arm[2]))
            self.air.release(f,edge,arm,direction,impact*(1.88+flat),.85+.36*flat)
            seam = .29*shoulder+.71*neck
            seam[:2] += direction*.057
            foam = np.exp(-((seam[2]+.018)/.069)**2)
            sweep = .32*pace+abs(nv[2])+.22*np.linalg.norm(nv[:2])
            self.air.release(f,seam,nv,direction,1.23*foam*sweep,.749+.19*flat)
            if flat>.1:
                # A foot must actually approach the surface to break it.
                for a in (9,11):
                    kick = p[a+i]
                    speed = v[a+i]
                    if kick[2]>-.39:
                        self.pressure(kick,speed,.104,.841)
                    if a==11 and abs(kick[2])<.173:
                        wet = np.exp(-((kick[2]+.016)/.091)**2)
                        self.air.release(f,kick,speed,direction,3.2*abs(speed[2])*wet,1.1)
        target = np.fft.rfft2(self.load)
        target[0,0] = 0.
        displacement = self.h-target
        self.h = target+self.hh*displacement+self.hv*self.v
        self.v = self.vh*displacement+self.vv*self.v

    def footprint(self):
        # A short roll of a shoulder changes the pressure immediately.
        # The water farther astern retains a longer memory of the course.
        b = self.body
        tilt = ease(b[:,13,2]-b[:,0,2],.49,.284)
        def mean(v,n):
            w = np.hanning(2*n+3)[1:-1]
            return np.convolve(np.pad(v,n,mode='edge'),w/w.sum(),'valid')
        c = b[:,3,:2]-b[:,4,:2]
        heading = np.column_stack([mean(q,13) for q in c.T])
        self.heading = heading/np.linalg.norm(heading,axis=1)[:,None]
        self.trail = mean(tilt,14)
        center = .55*b[:,1,:2]+.45*b[:,13,:2]
        def reach(i,side):
            along = np.sum((b[:,i,:2]-center)*self.heading,axis=1)*side
            return mean(np.maximum(along,0.),6)
        self.left = reach(7,1.)
        self.right = reach(8,-1.)

    def screen(self,f,p):
        # The footprint grows behind an advancing torso. On a stationary
        # stroke each hand changes the width of its own side of the scull.
        side = self.heading[f-1]
        flat = self.trail[f-1]
        c = .55*p[1,:2]+.45*p[13,:2]
        dx,dy = self.x-c[0],self.y[:,None]-c[1]
        u = side[0]*dx+side[1]*dy
        v = side[1]*dx-side[0]*dy
        reach = np.where(u>0.,self.left[f-1],self.right[f-1])
        width = .767+.247*reach+.171*flat
        length = .845+.204*flat
        edge = (u/width)**2+((v-np.clip(v,-1.226*flat,.187*flat))/length)**2
        amount = ease(edge,1.,.372)
        if self.start!=1:
            amount *= ease(f,self.start,self.full)
        amount *= ease(f,self.stop,self.fade)
        # Preserve the cove entry and its original resolved water. The only
        # swimmer on its boundary is #288, treading beside the near slide.
        if self.number==288:
            amount *= 1.-ease(self.x,35.922,35.51)*ease(f,19.,39.)
        if self.number==262:
            # Leave the pre-existing wake of the passing overarm swimmer
            # intact as it approaches this particular bather.
            q = self.nearby[f-1,1]
            x,y = self.x-q[0],self.y[:,None]-q[1]
            d = (x/1.141)**2+((y-np.clip(y,-1.53,.204))/.935)**2
            amount *= ease(d,1.05,1.88)
        return amount

    def run(self):
        self.footprint()
        body = np.concatenate((prior_stroke(self.body),self.body))
        speed = FPS*np.gradient(body,axis=0)
        for f in range(self.start-28,self.stop):
            i = f+27
            p,v = body[i],speed[i]
            side = p[3,:2]-p[4,:2]
            side /= np.linalg.norm(side)
            flat = float(ease(p[13,2]-p[0,2],.49,.284))
            self.force(f,p,v,side,flat)
            if self.shear:
                self.shear.advance(f,p,v,side)
            if f<self.start or (f-1)%self.stride:
                continue
            foam = self.air.advect(f,self)
            amount = self.screen(f,p)
            use = amount>.0039
            if not use.any():
                continue
            # Preserve reflected glints in the neck hollow. Small tufts of
            # entrained air ride just above the gravity-wave surface.
            a = amount[use]
            froth = self.fizz*foam[use]
            wave = self.effort*np.fft.irfft2(self.h)[use]
            if self.shear:
                ripple,air = self.shear.sample(f,self)
                wave += self.ripple*ripple[use]
                froth += self.ripple*air[use]
            h = .058*np.tanh(wave/.058)+.015*froth
            state = np.column_stack((a*h,a*(.963-.033*flat),a*froth)).astype('f')
            yield self.rows[use],(f-1)//self.stride,state


def encode(fields):
    """Three exact unsigned integers in each vector. Keep 0.122 mm height steps."""
    assert np.isfinite(fields).all()
    h,a,w = fields.T
    level = np.rint(h*8192.).clip(-512,511).astype('i')+512
    coverage = np.rint(a*127.).clip(0,127).astype('i')
    air = np.rint(w*248.).clip(0,127).astype('i')
    return (level*128+coverage)*128+air


def build(vertices,poses):
    """Bake only the samples traversed by the surface disturbance."""
    nx = int(np.flatnonzero(vertices[:,1]!=vertices[0,1])[0])
    ny = int(np.flatnonzero(vertices[::nx,0]!=vertices[0,0])[0])
    n = nx*ny
    x,y = vertices[:nx,0].astype(float),vertices[:n:nx,1].astype(float)
    pitch = np.array([(x[-1]-x[0])/(nx-1),(y[-1]-y[0])/(ny-1)])
    assert abs(pitch-.052).max()<.0001 and not vertices[:n,2].any()
    speed = np.zeros(n,'i')
    first = np.full(n,1000,'i')
    last = np.full(n,-1,'i')
    records = []
    count = 0
    for people,window in WINDOWS:
        for number in people:
            patch = Patch(number,window,poses,x,y)
            count += 1
            for idx,tick,vals in patch.run():
                code = -1 if number in FAST else 1
                assert not (speed[idx]==-code).any(),number
                speed[idx] = code
                first[idx] = np.minimum(first[idx],tick)
                last[idx] = np.maximum(last[idx],tick)
                records.append((idx,tick,vals))

    # Pairs of bathers share one continuous solution where their wakes meet.
    # Sum the wave heights and bubbles, and blend their footprints as a union.
    use = np.flatnonzero(last>=0)
    start,end = np.maximum(0,first[use]-1),last[use]+1
    span = end-start+1
    offset = np.zeros(n,'i')
    offset[use] = span.cumsum()-span-start
    field = np.zeros((span.sum()+1,3),'f')
    for idx,tick,vals in records:
        j = offset[idx]+tick
        field[j,0] += vals[:,0]
        field[j,1] += (1.-field[j,1])*vals[:,1]
        field[j,2] += vals[:,2]
    del records
    header = 1+len(use)
    assert 3*header+len(field)<3*len(vertices),(header,len(field))
    bank = np.zeros_like(vertices)
    bank[1:header] = np.column_stack(((offset[use]+3*header)*speed[use],start,end))
    bank[header:].ravel()[:len(field)] = encode(field)
    lookup = np.zeros(len(vertices),'i')
    lookup[use] = np.arange(1,header)
    # The denser portion of the sea occupies the same horizontal coordinates.
    # Negative numbers address the lower-left corner of the matching cell.
    dense = np.flatnonzero(vertices[n:,2]==0.)+n
    ix,iy = np.floor((vertices[dense,:2]-[x[0],y[0]])/pitch).astype('i').T
    j = ix+iy*nx
    overlay = (lookup[j]|lookup[j+1]|lookup[j+nx]|lookup[j+nx+1])>0
    lookup[dense[overlay]] = -j[overlay]
    stats = dict(swimmers=count,sites=len(use),refined=int(overlay.sum()),samples=len(field)-1,
                 input_frames=(1,LAST),peak_mm=round(float(abs(field[:,0]).max()*1000.),2))
    return lookup,bank,nx,pitch,stats


class Graph:
    """Native field operations for the existing seawater modifier chain."""
    def __init__(self):
        import bpy
        self.tree = bpy.data.node_groups.new(TITLE,'GeometryNodeTree')
        self.tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        self.tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        self.tree.is_modifier = True
        self.socket = bpy.types.NodeSocket

    def node(self,kind,x,y,label='',**settings):
        node = self.tree.nodes.new(kind)
        node.location = x,y
        node.label = label
        for key,val in settings.items():
            setattr(node,key,val)
        return node

    def set(self,n,i,v):
        if isinstance(v,self.socket):
            self.tree.links.new(v,n.inputs[i])
        else:
            n.inputs[i].default_value = v

    def call(self,kind,x,y,values,label='',out=0,**settings):
        n = self.node(kind,x,y,label,**settings)
        for k,v in values.items():
            self.set(n,k,v)
        return n.outputs[out]

    def attr(self,name,x,y,kind='FLOAT'):
        return self.call('GeometryNodeInputNamedAttribute',x,y,{'Name':name},data_type=kind)

    def math(self,op,x,y,*args,label=''):
        return self.call('ShaderNodeMath',x,y,dict(enumerate(args)),label,operation=op)

    def vec(self,op,x,y,a,b):
        return self.call('ShaderNodeVectorMath',x,y,{0:a,3 if op=='SCALE' else 1:b},operation=op)

    def split(self,value,x,y,label=''):
        n = self.node('ShaderNodeSeparateXYZ',x,y,label)
        self.set(n,0,value)
        return tuple(n.outputs)

    def combine(self,x,y,u,v,w,label=''):
        return self.call('ShaderNodeCombineXYZ',x,y,{0:u,1:v,2:w},label)

    def sample(self,x,y,source,field,i,label=''):
        return self.call('GeometryNodeSampleIndex',x,y,
                         {'Geometry':source,'Value':field,'Index':i},label,
                         domain='POINT',data_type='FLOAT_VECTOR')

    def store(self,x,y,source,use,name,value,label,kind='FLOAT_VECTOR'):
        return self.call('GeometryNodeStoreNamedAttribute',x,y,
                         {'Geometry':source,'Selection':use,'Name':name,'Value':value},
                         label,domain='POINT',data_type=kind)

    def switch(self,x,y,cond,a,b,kind='FLOAT',label=''):
        return self.call('GeometryNodeSwitch',x,y,{'Switch':cond,'True':a,'False':b},label,input_type=kind)

    def mix(self,x,y,a,b,w):
        delta = self.vec('SUBTRACT',x,y,b,a)
        shift = self.vec('SCALE',x+205,y,delta,w)
        return self.vec('ADD',x+411,y,a,shift)


def four_samples(g,source,bank,left):
    """Four consecutive exposures always span just two adjacent stored triples."""
    first = g.math('SUBTRACT',-6517,749,left,1.)
    triple = g.math('DIVIDE',-6312,799,first,3.)
    group = g.math('FLOOR',-6094,798,triple)
    neighbor = g.math('ADD',-5895,192,group,1.)
    base = g.math('MULTIPLY',-5895,529,group,3.)
    lane = g.math('SUBTRACT',-5650,498,first,base)
    second = g.math('GREATER_THAN',-5410,535,lane,.5)
    third = g.math('GREATER_THAN',-5410,257,lane,1.5)
    low = g.sample(-5653,1224,source,bank,group,'Earlier triple')
    high = g.sample(-5641,-139,source,bank,neighbor,'Later triple')
    raw = (*g.split(low,-5410,1178),*g.split(high,-5410,-136))
    def pick(j):
        y = 1224-465*j
        ab = g.switch(-5203,y,second,raw[j+1],raw[j])
        return g.switch(-4968,y,third,raw[j+2],ab)
    return tuple(pick(j) for j in range(4))


def level(g,value,x,y):
    h = g.math('FLOOR',x+203,y,g.math('DIVIDE',x,y,value,16384.))
    return g.math('MULTIPLY_ADD',x+415,y,h,1./8192.,-.0625,label='Gravity wave in metres')


def decode(g,value,x,y):
    height = level(g,value,x,y+331)
    m = g.math('FLOOR',x+209,y,g.math('DIVIDE',x,y,value,128.))
    mask = g.math('MODULO',x+418,y,m,128.)
    fade = g.math('DIVIDE',x+631,y,mask,127.,label='Limb influence')
    air = g.math('MODULO',x+214,y-302,value,128.)
    wash = g.math('DIVIDE',x+420,y-302,air,248.,label='Entrained air')
    return g.combine(x+851,y,height,fade,wash),height


def local_fields(g,source,row,frame):
    active = g.math('GREATER_THAN',-8517,1552,row,.5)
    bank = g.attr(BANK,-8771,747,'FLOAT_VECTOR')
    rec = g.sample(-8505,762,source,bank,row,'First sample and time window')
    origin,start,end = g.split(rec,-8282,745)
    fast = g.math('LESS_THAN',-8055,834,origin,0.)
    base = g.math('ABSOLUTE',-7818,1124,origin)
    rate = g.switch(-7818,828,fast,1.,.5,label='Arm recovery or scull')
    elapsed = g.math('SUBTRACT',-8072,-133,frame,1.)
    time = g.math('MULTIPLY',-7574,204,elapsed,rate)
    t0 = g.math('MAXIMUM',-7375,354,time,start)
    t = g.math('MINIMUM',-7148,441,t0,end)
    floor = g.math('FLOOR',-6930,658,t)
    frac = g.math('FRACT',-6970,-132,t)
    left = g.math('ADD',-6716,803,base,floor)
    before,first,second,after = four_samples(g,source,bank,left)
    a,ha = decode(g,first,-4471,719)
    b,hb = decode(g,second,-4471,-399)
    reference = g.mix(-3372,599,a,b,frac)
    height,mask,air = g.split(reference,-2704,581)
    # The sculling patches are stored every two frames. Linear interpolation
    # alone weakens short crests on alternate exposures. Use centered slopes
    # at each stored height and restore the mid-interval amplitude for the
    # dominant 2–3 Hz capillary-gravity waves. Coverage and air stay linear.
    has_prev = g.math('GREATER_THAN',-4710,1466,floor,start)
    following = g.math('ADD',-4956,-1041,floor,1.)
    has_next = g.math('LESS_THAN',-4710,-1041,following,end)
    prev = g.switch(-4477,1466,has_prev,before,first)
    post = g.switch(-4477,-1064,has_next,after,second)
    hp = level(g,prev,-4215,1478)
    hn = level(g,post,-4215,-1064)
    left_slope = g.math('SUBTRACT',-3397,1438,ha,hp)
    right_slope = g.math('SUBTRACT',-3397,-1085,hb,hn)
    rise = g.math('SUBTRACT',-3392,211,hb,ha)
    l = g.math('SUBTRACT',-3157,1403,left_slope,rise)
    r = g.math('ADD',-3157,-1027,right_slope,rise)
    step = g.math('SUBTRACT',-2927,-383,r,l)
    bend = g.math('MULTIPLY_ADD',-2708,-438,step,frac,l,label='Crest curvature')
    remain = g.math('SUBTRACT',-3169,-333,1.,frac)
    u = g.math('MULTIPLY',-2942,-776,frac,remain)
    shape = g.math('MULTIPLY_ADD',-2708,-1001,u,1.16,.5)
    gain = g.math('MULTIPLY',-2482,-1000,shape,u)
    edge = g.math('MULTIPLY',-2464,296,mask,3.42,label='Fade at the edge')
    edge.node.use_clamp = True
    strength = g.math('MULTIPLY',-2224,-994,gain,edge)
    influence = g.switch(-1997,-942,fast,0.,strength)
    restored = g.math('MULTIPLY_ADD',-1761,391,influence,bend,height,label='Sculling crest')
    field = g.combine(-1493,490,restored,mask,air)
    return g.store(-536,1949,source,active,SURFACE,field,'Surface between exposures')


def refined(g,source,row,position,nx,pitch):
    """Bilinear prolongation onto the existing dense patches below the board."""
    fine = g.math('LESS_THAN',-227,1345,row,-.5)
    i = g.math('MULTIPLY',-254,746,row,-1.)
    base = g.sample(-8,1232,source,position,i,'Lower corner')
    delta = g.vec('SUBTRACT',202,1222,position,base)
    unit = g.vec('MULTIPLY',431,1216,delta,(1./pitch[0],1./pitch[1],0.))
    s,t,_ = g.split(unit,653,1215,'Within cell')
    field = g.attr(SURFACE,-225,-361,'FLOAT_VECTOR')
    a,b,c,d = [g.sample(408,803-j*382,source,field,
                        g.math('ADD',67,786-j*382,i,float(step)) if step else i)
               for j,step in enumerate((0,1,nx,nx+1))]
    lower = g.mix(863,658,a,b,s)
    upper = g.mix(863,-267,c,d,s)
    result = g.mix(1495,471,lower,upper,t)
    return g.store(2188,1955,source,fine,SURFACE,result,'Carry the waves over the finer mesh')


def wide_level(g,frame,position,images):
    """Recover the original local forcing and preserve the 18 long-wave keys."""
    local = g.vec('SUBTRACT',-348,-1184,position,(.042,3.063,0.))
    uv = g.vec('MULTIPLY',-109,-1198,local,(1./(.07364*640),1./(.07364*1104),0.))
    swap = g.math('GREATER_THAN',-657,-1513,frame,240.99997)
    image = g.switch(-371,-1777,swap,images[1],images[0],'IMAGE','Original wake atlases')
    start = g.switch(-393,-1495,swap,241.,1.)
    clock = g.math('SUBTRACT',-136,-1495,frame,start)
    ticks = g.math('MULTIPLY',86,-1510,clock,.5)
    floor = g.math('FLOOR',301,-1472,ticks)
    frac = g.math('FRACT',314,-2401,ticks)
    next_frame = g.math('ADD',525,-2144,floor,1.)

    def tile(i,y):
        column = g.math('MODULO',788,y,i,11.)
        row = g.math('FLOOR',784,y-253,g.math('DIVIDE',553,y-261,i,11.))
        origin = g.combine(989,y,column,row,0.)
        pixel = g.vec('ADD',1198,y,origin,uv)
        atlas = g.vec('SCALE',1399,y,pixel,1./11.)
        color = g.call('GeometryNodeImageTexture',1607,y,{'Image':image,'Vector':atlas},
                       interpolation='Linear',extension='CLIP')
        return g.split(color,1811,y)[0]
    a,b = tile(floor,-1207),tile(next_frame,-2045)
    slope = g.math('SUBTRACT',2023,-1693,b,a)
    red = g.math('MULTIPLY_ADD',2232,-1466,slope,frac,a)
    level = g.math('MULTIPLY_ADD',2457,-1462,red,.1734,-.08704,label='Local level in metres')
    exists = g.math('GREATER_THAN',2457,-1757,frame,.99999)
    return g.math('MULTIPLY',2689,-1447,level,exists)


def modifier(images,nx,pitch):
    g = Graph()
    source = g.node('NodeGroupInput',-8990,1946).outputs[0]
    frame = g.node('GeometryNodeInputSceneTime',-8781,-102).outputs['Frame']
    row = g.attr(LOOKUP,-8762,1413,'INT')
    position = g.node('GeometryNodeInputPosition',-637,1175).outputs[0]
    regular = local_fields(g,source,row,frame)
    dense = refined(g,regular,row,position,nx,pitch)
    background = wide_level(g,frame,position,images)
    field = g.attr(SURFACE,2335,956,'FLOAT_VECTOR')
    wave,influence,froth = g.split(field,2554,936,'New surface and aeration')
    change = g.math('GREATER_THAN',2800,1528,influence,0.,label='Only where the water moves')
    old = g.math('MULTIPLY',2830,610,background,influence)
    height = g.math('MULTIPLY_ADD',3040,655,old,-.692,wave)
    up = g.combine(3261,684,0.,0.,height)
    moved = g.call('GeometryNodeSetPosition',3503,1936,
                   {'Geometry':dense,'Selection':change,'Offset':up},'Sculling ripples')
    spare = g.math('SUBTRACT',2970,291,1.,influence)
    wash = g.attr('wash',3033,-68)
    air = g.math('MULTIPLY_ADD',3412,297,wash,spare,froth,label='Transient foam')
    air.node.use_clamp = True
    moved = g.store(3768,1931,moved,change,'wash',air,'Surface bubbles','FLOAT')
    chop = g.attr('chop',2837,-815)
    residual = g.math('MULTIPLY_ADD',3043,-449,influence,-.739,1.)
    turbulence = g.math('MULTIPLY',3263,-509,residual,chop)
    air_chop = g.math('MULTIPLY_ADD',3489,-548,froth,1.51,turbulence)
    amplitude = g.math('ABSOLUTE',3469,-201,wave)
    roughness = g.math('MULTIPLY_ADD',3709,-204,amplitude,6.87,air_chop)
    roughness.node.use_clamp = True
    moved = g.store(4011,1929,moved,change,'chop',roughness,'Disturbed reflections','FLOAT')
    live = g.math('LESS_THAN',3973,2254,frame,float(LAST))
    gate = g.switch(4277,1939,live,moved,source,'GEOMETRY','Through the approach only')
    clean = g.call('GeometryNodeRemoveAttribute',4521,1957,
                   {'Geometry':gate,'Name':PREFIX+'*'},'Retain source attributes',pattern_mode='WILDCARD')
    g.set(g.node('NodeGroupOutput',4751,1953),0,clean)
    assert all(link.is_valid for link in g.tree.links)
    return g.tree


def apply(sc):
    """Fit the approach wakes to RIBBON. This never creates a new water object."""
    o = sc.objects[WATER]
    me = o.data
    if o.modifiers.get(TITLE) or LOOKUP in me.attributes or BANK in me.attributes:
        raise RuntimeError('The shallow wakes are already fitted')
    assert me.users==1 and np.allclose(o.matrix_world,np.eye(4))
    assert sc.render.fps==FPS and abs(sc.render.fps_base-1.)<1.e-6
    images = []
    for k in (1,2):
        t = o.modifiers['Surface • Moving wakes '+str(k)].node_group
        im = next(n.inputs['Image'].default_value for n in t.nodes if n.bl_idname=='GeometryNodeImageTexture')
        assert tuple(im.size)==(7040,12144) and im.colorspace_settings.name=='Non-Color'
        images.append(im)
    vertices = np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',vertices.ravel())
    lookup,bank,nx,pitch,stats = build(vertices,tracks(sc))
    graph = modifier(images,nx,pitch)
    keys = me.attributes.new(LOOKUP,'INT','POINT')
    keys.data.foreach_set('value',lookup)
    table = me.attributes.new(BANK,'FLOAT_VECTOR','POINT')
    table.data.foreach_set('vector',bank.ravel())
    me.update()
    o.modifiers.new(TITLE,'NODES').node_group = graph
    o['Shallows'] = ('The opening wake follows the animated sculling hands, shoulders and advancing '
                     'strokes. The last disturbances rejoin the original surface at frame 423.')
    return stats
