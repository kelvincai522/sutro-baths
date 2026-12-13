"""Re-fit swimmer 241's paired pull to the existing connected pool and cast water.

The local gravity-wave solution follows the revised arm and foot tracks.
Air released by each stroke drifts and separates from the swimmer under drag.
Only this swimmer's portion of the original lane table and cast seeds is replaced.
"""
from pathlib import Path
import numpy as np
import trail

FPS = trail.FPS
DT = trail.DT
ease = trail.smooth
ROOT = Path(__file__).resolve().parent


class Pull(trail.Waves):
    """The Fourier grid stays fixed in the pool as the swimmer advances."""
    def advance(self,p,v):
        self.load.fill(0.)
        chest,neck = p[1:3]
        forward = np.clip(v[1,1],0.,1.25)
        head = forward**2/(2.*9.81)
        wet = np.exp(-((chest[2]+.032)/.148)**2)
        # The head parts the water. The hollow behind it weakens on the glide.
        self.pressure(neck,.142,.137,.003+.341*head,0.,.394*head)
        self.pressure(chest,.221,.202,wet*(.006+.147*head),.003*v[1,0],.602*head)
        self.pressure(p[0],.237,.310,-.231*head*wet,0.,.212*head*wet)
        for i,side in enumerate((-1.,1.)):
            shoulder = p[3+i]
            turn = np.exp(-((shoulder[2]+.013)/.104)**2)
            self.pressure(shoulder+[side*.039,-.017,0.],.096,.123,
                          turn*(.0024+.208*head+.012*v[3+i,2]),
                          side*turn*(.002+.071*head),turn*.389*head)
            # Broad pressure under a moving arm persists after the fingers go
            # below the surface. The release at the end of the pull sends the
            # disturbed water rolling back through its own trough.
            for a,b,m,r in ((3,5,.46,.081),(5,5,0.,.078),
                            (5,7,.37,.069),(5,7,.73,.066),(7,7,0.,.071)):
                q = (1.-m)*p[a+i]+m*p[b+i]
                dx,dy,dz = (1.-m)*v[a+i]+m*v[b+i]
                depth = max(0.,-q[2]-.44*r)
                above = max(0.,q[2]-.38*r)
                contact = np.exp(-depth/(.097+.53*r)-(above/(.61*r+.007))**2)
                if contact<.005:
                    continue
                radius = r+.307*depth
                amp = .0024+.017*np.tanh(1.53*dz)
                self.pressure(q,radius,1.12*radius,contact*amp,
                              .018*contact*np.tanh(dx),.022*contact*np.tanh(dy))
                catch = contact*max(.0,-dy)
                if a>=5 and catch>.047:
                    # Water displaced by the palm is driven astern.
                    q2 = q+[.036*dx,-.116,0.]
                    self.pressure(q2,radius*1.37,radius*1.72,
                                  -.0043*catch,.002*dx*catch,-.011*catch)
            # The submerged frog kick makes a broad, low boil. A deep foot
            # releases no air and displaces much less of the free surface.
            for a,b,m in ((9,9,0.),(9,13,.73),(11,11,0.),(13,13,0.)):
                q = (1.-m)*p[a+i]+m*p[b+i]
                dx,dy,dz = (1.-m)*v[a+i]+m*v[b+i]
                depth = max(.0,-q[2]-.043)
                contact = np.exp(-depth/.227-(max(0.,q[2]-.038)/.08)**2)
                if contact<.029:
                    continue
                radius = .104+.21*depth
                kick = np.tanh(max(.0,-dy+.21*abs(dx)))
                self.pressure(q,radius,radius*1.21,contact*(.021*np.tanh(dz)+.011*kick),
                              .024*contact*np.tanh(.75*dx),-.047*contact*kick)
        target = np.fft.rfft2(self.load)
        target[0,0] = 0.
        diff = self.h-target
        self.h = target+self.hh*diff+self.hv*self.v
        self.v = self.vh*diff+self.vv*self.v


class Swirls:
    """Short traveling groups of gravity waves and drifting ribbons of bubbles."""
    def __init__(self):
        self.rng = np.random.default_rng(8245241)
        self.charge = self.rng.random((2,5))
        self.live = []
        self.drops = []
        m,n = np.meshgrid(np.arange(-26,27),np.arange(-26,27))
        self.u,self.v = m.ravel(),n.ravel()

    def release(self,f,i,site,side,p,v,activity,energy,air):
        # Phase follows work at this contact. The two hands can load and
        # release at different times even within one paired swim stroke.
        self.charge[i,site] += DT*activity
        if self.charge[i,site]<1.:
            return
        self.charge[i,site] -= 1.
        rng = self.rng
        speed = np.linalg.norm(v[:2])
        direction = v[:2]/max(speed,.31)+[side*rng.uniform(.18,.73),-.32]
        if site==0:
            direction = np.array([side,-.23])
        angle = np.arctan2(direction[1],direction[0])+rng.uniform(-.76,.76)
        unit = np.array([np.cos(angle),np.sin(angle)])
        depth = max(.0,-p[2]-.049)
        lag = .008+depth*rng.uniform(.31,.67)
        spread = .031 if site==0 else .019
        xy = p[:2]+rng.normal(0.,spread,2)+lag*.36*v[:2]
        if site==0:
            xy += [side*.058,-.023]
        drift = unit*rng.uniform(.15,.44)+[side*.048,-.176]
        if site:
            drift += np.clip(v[:2]*.31,-.542,.56)
        birth = f+lag*FPS-self.charge[i,site]*FPS/activity
        length = rng.uniform(.184,.291)+.29*depth
        amp = rng.uniform(.016,.029)*energy
        opacity = air*rng.uniform(.77,1.22)
        life = rng.uniform(.72,1.42)
        self.live.append([birth,*xy,*drift,*unit,length,amp,opacity,life,
                          rng.uniform(.1,6.23),rng.uniform(-8.71,8.71),
                          rng.uniform(.77,1.73),rng.uniform(-.57,1.08)])
        if opacity>.068 and site!=4:
            self.drops.append((birth,xy,unit,drift,opacity))

    def advance(self,f,p,v):
        self.live = [r for r in self.live if f-r[0]<FPS*r[10]]
        for i,side in enumerate((-1.,1.)):
            for site,(a,b,m) in enumerate(((3,3,.0),(5,5,.0),(5,7,.59),(7,7,.0))):
                q = (1.-m)*p[a+i]+m*p[b+i]
                vel = (1.-m)*v[a+i]+m*v[b+i]
                depth = max(0.,-q[2]-.051)
                above = max(0.,q[2]-.045)
                wet = np.exp(-depth/.201-(above/.058)**2)
                contact = np.exp(-((q[2]+.004)/.071)**2)
                dx,dy,dz = vel
                if site==0:
                    # The passage of a shoulder makes a largely clear bow
                    # wave. Only its actual roll can throw off a small tuft.
                    roll = abs(dz)+.34*abs(dx-v[1,0])
                    rate = wet*(2.83+4.2*roll)
                    energy = wet*(.38+.371*abs(dy)+.751*roll)
                    air = contact*(.012+.173*roll)
                else:
                    sweep = np.hypot(dx,dy-.76*v[1,1])
                    pull = max(.0,-dy)
                    load = .456*sweep+.331*pull+.817*abs(dz)
                    rate = wet*(2.06+7.62*np.tanh(.71*load))
                    energy = wet*(.283+1.04*np.tanh(.719*load))
                    wet_edge = np.exp(-((q[2]+.012)/.081)**2)
                    air = wet_edge*(.014+.372*np.tanh(.762*abs(dz)+.357*pull+.13*sweep))
                self.release(f,i,site,side,q,vel,rate,energy,air)
            heel = p[13+i]
            vel = v[13+i]
            # The kick drives a low, predominantly clear traveling boil. Only
            # a heel which actually reaches the air can entrain bubbles.
            activity = .39*abs(vel[0])+.63*max(.0,-vel[1])+.47*abs(vel[2])
            near = np.exp(-max(.0,-heel[2]-.039)/.119-(max(.0,heel[2]-.043)/.077)**2)
            rate = near*(.64+12.4*np.tanh(activity))
            energy = near*(.26+1.31*np.tanh(activity))
            air = .071*ease(heel[2],-.014,.021)*np.tanh(activity)
            self.release(f,i,4,side,heel,vel,rate,energy,air)

    def surface(self,f,sea):
        if not self.live:
            return np.zeros_like(sea.i,dtype=float),np.zeros_like(sea.i,dtype=float)
        birth,x,y,u,v,ex,ey,length,amp,gas,life,phase,spin,aspect,offset = np.asarray(self.live).T[:,:,None]
        age = np.maximum(0.,(f-birth)/FPS)
        roll = phase+spin*age
        drift = -np.expm1(-2.58*age)/2.58
        x = x+u*drift+.023*(np.cos(roll)-np.cos(phase))
        y = y+v*drift+.023*(np.sin(roll)-np.sin(phase))
        i = np.rint((x-sea.x0)/sea.dx).astype('i')+self.u
        j = np.rint((y-sea.y0)/sea.dx).astype('i')+self.v
        dx = sea.x0+i*sea.dx-x
        dy = sea.y0+j*sea.dx-y
        along = dx*ex+dy*ey
        cross = dy*ex-dx*ey
        r = np.sqrt(along**2+(cross*aspect)**2+.00082)
        k = 2.*np.pi/length
        omega = np.sqrt(9.81*k+.000072*k**3)
        group = (9.81+.000216*k*k)/(2.*omega)
        packet = np.exp(-((r-.073-group*age)/(.139+.067*age))**2)
        direction = np.exp(1.52*(along/r-1.))
        fade = ease(age,.0,.085)*ease(age/life,1.,.554)
        wave = np.cos(k*(r-.076)-omega*age+offset)
        lift = amp*fade*np.exp(-1.52*age)*direction*packet*wave
        # Air drifts with the released current after the crest has passed.
        # The winding and separation of two threads opens gaps as they spread.
        a = .072+.117*age
        b = .039+.041*age
        radius = np.exp(-((along-.067*age)/a)**2-((cross-.019*np.sin(29.*along+roll))/b)**2)
        small = np.exp(-((along+.082+.021*age)/(.69*a))**2-((cross+.027)/(.87*b))**2)
        broken = .59+.41*np.sin(52.*along+14.*cross+roll)
        foam = gas*fade*np.exp(-1.25*age)*((radius+.71*small)*broken+
              .62*direction*packet*np.maximum(wave,.0)**2)
        inside = (i>=0)&(j>=0)&(i<sea.nx)&(j<sea.ny)
        points = (i+j*sea.nx)[inside]
        def sample(field):
            a = np.bincount(points,weights=field[inside],minlength=sea.nx*sea.ny)
            return sea.read(a.reshape(sea.ny,sea.nx))
        return sample(lift),sample(foam)


def actor(path):
    with np.load(path) as source:
        p = source['p'].astype(float)
        heels = source['heels'].astype(float) if 'heels' in source else None
        sole = source['soles'].astype(float) if 'soles' in source else None
    if p.ndim==4:
        p = p[19]
    assert p.ndim==3 and p.shape[1:]==(13,3) and len(p)>670
    assert np.isfinite(p[515:671]).all()
    ankle = .29*p[:,9:11]+.71*p[:,11:13]
    if heels is not None:
        assert heels.shape==ankle.shape
        heel = heels if sole is None else .31*heels+.69*sole
        valid = np.linalg.norm(heel-p[:,11:13],axis=2)<.41
        fade = ease(np.arange(len(p))+1.,535.,543.)*ease(np.arange(len(p))+1.,662.,650.)
        w = valid[:,:,None]*fade[:,None,None]
        ankle = np.where(w>0.,ankle+(heel-ankle)*w,ankle)
    return np.concatenate((p,ankle),axis=1)


def lane_for(vertices,p):
    # Retain the existing outer footprint. The new pulls fit within it.
    lane = trail.Swimmer(trail.LANES[2])
    lane.idx = lane.region(vertices)
    lane.xy = vertices[lane.idx,:2]
    assert lane.number==241 and lane.sign==1
    lane.p = p.copy()
    lane.p[:,:,:2] -= lane.origin
    lane.cool = 1.142
    lane.width = 1.205
    lane.reach = .971
    lane.aft = 1.074
    lane.dry = 625
    return lane


def solve(lane,waterline=None):
    p = lane.p.copy()
    velocity = FPS*np.gradient(p,axis=0)
    if waterline is not None:
        # The long swell raises or lowers a contact without moving its rig.
        p[:,:,2] -= waterline
    xy = lane.local(lane.xy)
    sea = Pull(xy,lane)
    eddies = Swirls()
    result = np.zeros_like(lane.old)
    x,y = xy.T
    edge = ease(lane.edge(x,y),1.,.788)
    for tick in range((lane.start-28)*trail.RATE,lane.end*trail.RATE+1):
        f,m = divmod(tick,trail.RATE)
        s = m/trail.RATE
        point = (1.-s)*p[f-1]+s*p[f]
        speed = (1.-s)*velocity[f-1]+s*velocity[f]
        sea.advance(point,speed)
        eddies.advance(f+s,point,speed)
        if m or f<lane.start:
            continue
        wave,slope = sea.surface()
        crest,air = eddies.surface(f,sea)
        dx,dy = x-point[1,0],y-point[1,1]
        d = np.hypot(dx/lane.width,(dy-np.clip(dy,-lane.aft,.184))/lane.reach)
        mask = edge*ease(d,1.,.656)
        mask *= ease(f,lane.start,lane.wet)*ease(f,lane.end,lane.dry)
        old,wash,chop = lane.old[f-lane.start].T
        # Keep the large-scale waves. Independent releases and the new
        # crest field supply the changing aeration and local chop.
        foam = .492*np.tanh(air/.478)
        k = wave+crest
        target = .252*old+.067*np.tanh(k/.067)+.024*foam
        broken = np.clip(.254*chop+1.228*foam+1.55*slope+9.62*abs(crest),0.,1.)
        diff = result[f-lane.start]
        diff[:,0] = mask*(target-old)
        diff[:,1] = mask*(foam-.977*wash)
        diff[:,2] = mask*(broken-chop)
    assert np.isfinite(result).all() and not result[[0,-1]].any()
    lane.drops = eddies.drops
    lane.level = lane.old[:,:,0]+result[:,:,0]
    return result


def tide(lane,level):
    """Interpolate the existing long waves at submerged and exposed contacts."""
    p = lane.p[lane.start-1:lane.end].copy()
    p[:,:,:2] += lane.origin
    points = p.reshape(-1,3)
    f = np.repeat(np.arange(lane.start,lane.end+1),p.shape[1]).astype(float)
    f = np.minimum(f,lane.end-.001)
    ix,iy = np.floor((points[:,:2]-level.origin)/level.pitch).astype('i').T
    j = ix+level.row*iy
    full = np.logical_and.reduce([level.idx[j+q]>=0 for q in (0,1,level.row,1+level.row)])
    h = np.zeros(len(f))
    h[full] = level(f[full],points[full])
    h = h.reshape(-1,p.shape[1])
    ok = full.reshape(-1,p.shape[1])
    assert ok[:,1].all()
    h = np.where(ok,h,h[:,1,None])
    out = np.zeros(lane.p.shape[:2])
    out[lane.start-1:lane.end] = h
    out[:lane.start-1] = h[0]
    out[lane.end:] = h[-1]
    return out


def inside(level,points):
    i,j = np.floor((points[:,:2]-level.origin)/level.pitch).astype('i').T
    left = i+level.row*j
    return np.logical_and.reduce([level.idx[left+off]>=0 for off in (0,1,level.row,level.row+1)])


def seeds(lane,level):
    """Release drops from the hand and from short, breaking wave crests."""
    rng = np.random.default_rng(4817241)
    world = lane.p.copy()
    world[:,:,:2] += lane.origin
    speed = FPS*np.gradient(world,axis=0)
    drops = []
    for begin,xy,unit,drift,opacity in lane.drops:
        if not 521.<begin<629.:
            continue
        # Water ejected at a contact retains part of the horizontal velocity
        # imparted to the surface. The first landing ends the trajectory.
        point = xy+lane.origin
        launch = begin+rng.uniform(.36,1.24)
        count = rng.poisson(16.+opacity*133.)
        for i in range(count):
            q = point+rng.normal(.0,.024,2)
            horizontal = drift*.62+unit*rng.uniform(.05,.52)+rng.normal(0.,.184,2)
            z = rng.uniform(.196,.694)+opacity*rng.uniform(.0,.92)
            radius = rng.uniform(.00142,.00421)
            drops.append([launch+rng.normal(.0,.21),*q,0.,*horizontal,z,radius,1.])
    for i in (0,1):
        # Some recoveries skim the surface with the fingers submerged.
        # Water then sheds from the exposed elbow and trailing forearm.
        free = np.maximum(world[:,7+i,2],world[:,5+i,2])>.037
        for f in range(521,623):
            if not free[f-1]:
                continue
            age = f-1-np.flatnonzero(~free[:f])[-1]
            wet = np.exp(-age/7.62)
            for j in range(rng.poisson(.719+21.2*wet)):
                t = rng.random()
                m = rng.uniform(.081,.998)
                def segment(data):
                    pose = (1.-t)*data[f-1]+t*data[f]
                    return (1.-m)*pose[5+i]+m*pose[7+i]
                q = segment(world)+rng.normal([0.,0.,-.038+.017*m],[.014,.012,.005])
                velocity = segment(speed)*rng.uniform(.72,1.016)+rng.normal(
                    [0.,0.,-.084],[.101,.081,.102])
                radius = rng.uniform(.00128,.00393)*(.872+.219*wet)
                drops.append([f+t,*q,*velocity,radius,0.])
    samples = np.asarray(drops)
    samples = samples[inside(level,samples[:,1:4])]
    birth = samples[:,0]
    p = samples[:,1:4]
    v = samples[:,4:7]
    crest = samples[:,8]>.5
    surface = level(birth,p)
    p[crest,2] = surface[crest]+.0027
    moving = crest | (p[:,2]>surface+.008)
    life = np.zeros(len(p))
    for dt in np.arange(1.,103.)/240.:
        idx = np.flatnonzero(moving)
        if not len(idx):
            break
        place = p[idx]+v[idx]*dt
        place[:,2] -= 4.905*dt*dt
        use = inside(level,place)
        moving[idx[~use]] = False
        idx,place = idx[use],place[use]
        caught = idx[place[:,2]<level(birth[idx]+dt*FPS,place)-.0031]
        life[caught] = dt
        moving[caught] = False
    rows = np.c_[p,v,samples[:,7],(birth-1.)/FPS,life]
    rows = rows[life>.031]
    assert len(rows) and np.isfinite(rows).all()
    assert rows[:,7].min()*FPS+1.>519.
    assert (rows[:,7]+rows[:,8]).max()*FPS+1.<649.
    return rows


def store_lane(lane,diff,index,bank):
    """Rewrite the final lane in place. The earlier two tables stay byte-identical."""
    active = np.flatnonzero(index>0)
    target = active[bank[index[active],1]>=517.]
    header = index[target]
    h0,h1 = int(header.min()),int(header.max())+1
    assert h1==int(index.max())+1 and len(header)==h1-h0
    assert np.array_equal(header,np.arange(h0,h1))
    prior = bank[h0:h1]
    assert prior[:,1].min()==519. and prior[:,2].max()==663.
    lo = int(np.min(prior[:,0]+prior[:,1]))
    hi = int(np.max(prior[:,0]+prior[:,2]))+1
    assert int(np.max(bank[1:h0,0]+bank[1:h0,2]))==lo-1
    use,meta,values = trail.compact(diff,lane)
    assert len(meta)<=len(header) and lo+len(values)<len(bank)
    assert hi>=lo+len(values) or not bank[hi:lo+len(values)].any()
    ids = lane.idx[use]
    index[target] = 0
    assert not index[ids].any()
    meta[:,0] += lo-meta[:,1]
    index[ids] = np.arange(h0,h0+len(meta))
    bank[h0:h1] = 0.
    bank[h0:h0+len(meta)] = meta
    bank[lo:hi] = 0.
    bank[lo:lo+len(values)] = values
    return len(ids),len(values)


CAST_FIELDS = (('position',3),('Jet',3),('Radius at lip',1),
               ('Launch',1),('Air time',1),('Cycle',1))


def resample_cast(rows,cast):
    # The two original hand trajectories and the extra drips in RIBBON are
    # all one-shot seeds. Verify both their locations and their frame range.
    x,y = cast[:,:2].T
    born = 1.+FPS*cast[:,7]
    final = born+FPS*cast[:,8]
    mark = ((cast[:,9]==0.) & (cast[:,8]>.001) & (born>517.) & (final<670.)
            & (abs(x-12.3)<1.24) & (abs(y-65.4)<3.))
    ids = np.flatnonzero(mark)
    runs = np.flatnonzero(np.diff(np.r_[False,mark,False])).reshape(-1,2)
    assert np.array_equal(np.diff(runs,axis=1).ravel(),[197,166,728])
    assert born[ids].min()>519. and final[ids].max()<620.
    # Stratify along the launch times. Each splash survives the thinning
    # and the shared seed mesh retains its exact topology and vertex order.
    rng = np.random.default_rng(12750241)
    rows = rows[np.argsort(rows[:,7],kind='stable')]
    count = min(len(ids),len(rows))
    keep = ((np.arange(count)+rng.random(count))*len(rows)/count).astype(int)
    cast[ids[:count],:9] = rows[keep]
    if count<len(ids):
        cast[ids[count:],6:9] = [0.,-1.,0.]
    return count


def attributes(me):
    out = []
    for key,width in CAST_FIELDS:
        a = np.empty((len(me.vertices),width),'f')
        me.attributes[key].data.foreach_get('vector' if width==3 else 'value',a.ravel())
        out.append(a)
    return np.column_stack(out)


def apply(sc,track=None):
    """Install the revised paired pull after slowpull.apply(sc) on RIBBON."""
    o = sc.objects[trail.WATER]
    me = o.data
    spray = sc.objects[trail.CAST].data
    assert o.modifiers.get(trail.LAYER) and trail.INDEX in me.attributes
    assert sc.render.fps==FPS and abs(sc.render.fps_base-1.)<1.e-6
    assert spray==sc.objects['Running water • seven falls'].data
    assert 'Paired pull' not in o and me.users==1
    path = ROOT/'hazel/slowpull_touch.npz' if track is None else Path(track)
    vertices = np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',vertices.ravel())
    lane = lane_for(vertices,actor(path))
    group = o.modifiers['Surface • Moving wakes 3'].node_group
    image = next(n.inputs['Image'].default_value for n in group.nodes if n.bl_idname=='GeometryNodeImageTexture')
    assert tuple(image.size)==(7040,12144) and image.colorspace_settings.name=='Non-Color'
    pixels = np.empty((image.size[1],image.size[0],4),'f')
    image.pixels.foreach_get(pixels.ravel())
    lane.old = trail.wide_water(lane.xy,pixels,lane.start,lane.end,481)
    del pixels
    lane.level = np.zeros_like(lane.old[:,:,0])
    level = trail.Level(lane,me,vertices)
    diff = solve(lane,tide(lane,level))
    level.level += lane.level
    rows = seeds(lane,level)
    index = np.empty(len(vertices),'i')
    bank = np.empty_like(vertices)
    pointers = me.attributes[trail.INDEX].data
    data = me.attributes[trail.BANK].data
    pointers.foreach_get('value',index)
    data.foreach_get('vector',bank.ravel())
    count,total = store_lane(lane,diff,index,bank)
    cast = attributes(spray)
    drops = resample_cast(rows,cast)
    pointers.foreach_set('value',index)
    data.foreach_set('vector',bank.ravel())
    j = 0
    for key,width in CAST_FIELDS[:-1]:
        buf = cast[:,j:j+width].copy()
        spray.attributes[key].data.foreach_set('vector' if width==3 else 'value',buf.ravel())
        j += width
    spray.update()
    me.update()
    o['Paired pull'] = ('A revised two-handed pull, kick, braking scull and drifting air '
                        'for swimmer 241. Integrated into the swimming lanes from frame 519 to 663.')
    return dict(swimmer=241,sites=count,samples=total,drips=drops,
                frames=(lane.start,lane.end),peak_mm=round(float(abs(diff[:,:,0]).max()*1000.),3))
