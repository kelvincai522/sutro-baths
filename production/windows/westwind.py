"""Five western gulls crossing the cove.

The shot uses ordinary Blender transforms and relative shapes. No drivers,
external caches, or scripts are needed at playback. Local forward is -Y,
port is +X, the dorsal surface faces +Z, and all lengths are in metres.
"""
from types import SimpleNamespace
import math
import numpy as np
from flights import xyz, flock

LIFT = '10   Flight lines'
FPS = 24.
G = 9.81
SECONDARIES = 22  # Including the innermost tertials
TAU = 2.*math.pi
# Full shutter coverage through both ends. At the centre of each exposure
# the nearest two samples either side are only 5.21 ms away.
FRAMES = np.arange(-1., 291.001, .125)

# Frame of the first raised elbow, periods of successive strokes (in frames),
# then their individual strength. A single continuous phase is fitted across
# each group. A smooth return to trim starts after the last working stroke.
# Durations and loads differ even between beats of the same bird.
STROKES = (
    ((16.6,(8.41,7.85,7.93,8.26),(.73,.89,.86,.70)),
     (68.5,(8.32,7.94,8.57),(.86,.96,.73)),
     (114.1,(7.98,8.48),(.90,.65)),
     (151.8,(8.29,7.87,7.73,8.03,8.64),(.74,.93,.94,.88,.70)),
     (217.6,(8.28,7.65,8.12),(.80,.94,.78)),
     (267.8,(7.64,7.97,8.11),(.94,.83,.76))),
    ((-7.4,(7.45,7.21,7.54,7.96),(.84,.91,.86,.69)),
     (56.9,(7.24,7.09,7.65),(.80,.94,.70)),
     (96.4,(7.10,7.76),(.92,.75)),
     (127.95,(7.71,7.39,7.62),(.62,.91,.73)),
     (158.7,(7.61,7.64),(.85,.71)),
     (185.4,(7.13,7.46,7.75),(.93,.95,.74)),
     (242.5,(7.74,7.30,7.27,7.92),(.72,.90,.88,.72)),
     (285.6,(7.89,7.39),(.86,.94))),
    ((3.3,(7.70,7.28,7.43,7.79),(.84,.95,.87,.78)),
     (57.6,(7.73,7.47,7.50),(.82,.92,.83)),
     (106.8,(7.55,7.34,7.66,7.81),(.82,.96,.90,.77)),
     (166.9,(7.87,7.52,7.93),(.75,.91,.77)),
     (234.2,(7.84,7.19,7.34,7.67,8.15),(.88,1.,.96,.87,.74))),
    ((-8.2,(8.13,8.25,8.58),(.91,.89,.76)),
     (43.8,(8.21,8.33,8.80),(.95,.90,.71)),
     (94.3,(8.43,7.93,8.15,8.11),(.85,.98,.94,.79)),
     (148.7,(8.31,8.76),(.87,.69)),
     (199.4,(8.28,7.94,8.63),(.82,.96,.80)),
     (259.8,(8.32,8.67),(.90,.74))),
    ((15.3,(7.34,7.19,7.51),(.80,.93,.76)),
     (64.1,(7.36,7.03,7.15,7.81),(.78,.93,.90,.75)),
     (119.8,(7.45,7.05,7.19,7.61),(.81,.93,.96,.80)),
     (170.7,(7.34,7.26,7.57),(.79,.95,.75)),
     (223.9,(7.17,6.98,7.36),(.85,.97,.75)),
     (275.7,(7.21,6.84,7.07,7.53),(.84,1.,.97,.86))),
)

# Modest lateral deviations of the path from the broad line of flight.
# Frame, standard deviation in frames, and displacement towards port in m.
STEER = (
    ((25,11.6,.42),(67,10.6,-.27),(99,11.8,-.58),(121,10.2,.174),
     (164,13.4,.39),(209,11.8,-.39),(271,13.2,.32)),
    ((14,10.,-.32),(54,11.,.45),(81,12.,-.28),(113.2,10.1,.584),
     (130.,10.4,-.143),(151.8,13.2,.483),(194,10.1,-.28),(248,12.5,.50)),
    ((34,10.4,-.41),(88,12.,.55),(154,12.8,-.48),(193,10.,.39),
     (224,13.,-.41),(249,10.4,.24),(272,12.5,-.54)),
    ((18,13.,.62),(73,10.8,-.42),(127,11.6,.48),(174,11.8,-.34),
     (218,12.7,-.65),(249,13.9,.46),(285,10.,.23)),
    ((24,11.4,.46),(72,12.8,-.49),(119,11.2,.28),(187,10.7,-.41),
     (232,12.1,.59),(260,11.3,-.51),(287,10.7,.29)),
)


def smooth(t):
    x = np.clip(t, 0., 1.)
    return x*x*(3.-2.*x)


def bump(t, centre, width):
    return np.exp(-.5*((t-centre)/width)**2)


def pulses(t, seq):
    return sum(a*bump(t, f, d) for f,d,a in seq)


def cycle(i, f):
    """Cubic phase through the top of each stroke, with continuous speed."""
    phase = np.zeros_like(f)
    amplitude = np.zeros_like(f)
    powered = np.zeros_like(f)
    for start, beats, levels in STROKES[i]:
        nodes = start+np.r_[0.,np.cumsum(beats)]
        rate = 1./np.array(beats)
        speeds = np.r_[rate[0], .5*(rate[1:]+rate[:-1]), rate[-1]]
        j = np.clip(np.searchsorted(nodes,f)-1,0,len(beats)-1)
        x = (f-nodes[j])*rate[j]
        u = np.clip(x,0.,1.)
        q = j+x + u*(1.-u)*((1.-u)*(speeds[j]/rate[j]-1.) - u*(speeds[j+1]/rate[j]-1.))
        # Wrist rises out of a glide, then the arm lengthens into the air.
        env = smooth((q+.32)/.286)*smooth((len(beats)-.07-q)/.35)
        peaks=nodes[:-1]+.23*np.array(beats)
        k=np.clip(np.searchsorted(peaks,f)-1,0,len(peaks)-2)
        w=smooth((f-peaks[k])/(peaks[k+1]-peaks[k]))
        load=np.asarray(levels)[k]*(1.-w)+np.asarray(levels)[k+1]*w
        # Slightly more of each cycle is spent applying force than recovering.
        duty = (.119,.084,.103,.145,.078)[i]
        phi = TAU*q - duty*(1.-np.cos(TAU*q))
        phase = np.where(env>0.,phi,phase)
        powered += env
        amplitude += load*env
    return phase, powered, amplitude


def integrate(y, dt):
    return np.r_[0.,np.cumsum(.5*dt*(y[1:]+y[:-1]))]


def track(i):
    """Keep the established crossing and give each bird its own energy budget.

    The transverse coordinate and height are blocked in first. Solve along
    the flight line using airspeed, allowing a gull to trade speed for height
    as it rides the updraught. The mild onshore wind also sets its crab angle.
    The wind and updraughts are interpreted for this animation.
    """
    f = FRAMES
    t = (f-1.)/FPS
    h = (f[1]-f[0])/FPS
    def diff(y):
        return np.gradient(y,h,axis=0,edge_order=2)
    scale, psi = flock[i][:2]
    phase, beat, amp = cycle(i,f)
    nominal = xyz(i,t)
    high = i < 2
    wind = np.column_stack((2.84+.161*np.cos(.906*t+psi*.11),
                            .819+.139*np.sin(.587*t-.28*psi)))
    centre = np.array([-6.182,-9.83] if high else [11.22,6.16])
    along = centre-np.array([2.84,.819])
    along /= np.linalg.norm(along)
    across = np.array([-along[1],along[0]])
    lateral = nominal[:,:2]@across+pulses(f,STEER[i])
    target = nominal[:,:2]@along
    vside = diff(lateral)-wind@across
    gust = .094*np.sin(3.63*t+.31*psi)+.043*np.sin(6.17*t-psi)
    if high:
        z = nominal[:,2]
        up = .291+.82*bump(t,3.13-.38*i,.841)+.183*bump(t,8.42,1.04)+gust
    else:
        q = t-8.65-(i-2)*.594
        reach = (2.39,2.54,2.33)[i-2]
        slope = (.888,.984,.912)[i-2]
        crest = (2.01,2.13,1.84)[i-2]
        z = (4.91+(i-2)*.962+.545*np.sin(1.837*q+psi)+.14*np.cos(3.12*q-psi)
             +reach*(1.+np.tanh((q-crest)*slope)))
        up = .213+1.236*bump(q,crest,1.11)+.213*bump(q,-.938,.782)+gust
    vup = diff(z)-up
    # Potential and kinetic energy expressed as equivalent height. Smooth
    # the thrust over about one stroke so individual beats don't drive yaw.
    xx = np.arange(-round(.54/h),round(.54/h)+1)*h
    kernel = bump(xx,0.,.134)
    thrust = np.convolve(amp**1.5,kernel/kernel.sum(),'same')
    surplus = up + (2.28 if high else 2.04)*thrust - (1.135 if high else .857)
    energy = integrate(surplus,h)-z
    energy -= np.mean(energy)
    # Set a single starting energy to keep the original total ground distance.
    work = 2.*G*energy - vside*vside - vup*vup
    lo,hi = 25.,420.
    for _ in range(25):
        speed2 = .5*(lo+hi)
        vf = np.sqrt(np.maximum(1.,speed2+work))
        ground = integrate(vf+wind@along,h)
        if ground[-1]<target[-1]-target[0]:
            lo = speed2
        else:
            hi = speed2
    # Register the ground track at each bird's most prominent pass.
    anchor = (108.,121.,229.,244.,254.)[i]
    weight = bump(f,anchor,24. if high else 31.)
    ground += np.average(target-ground,weights=weight)
    # Blend the established long-period ground drift back into the pass.
    # This keeps the three arrivals in time with the breaking set and calls.
    drift = (.22,.32,.35,.45,.418)[i]
    ground += drift*(target-ground)
    offsets = (-.22,-.55,0.,-1.53,1.68)
    ground += offsets[i]*bump(f,(119.,132.,185.,207.,224.)[i],21.)
    pos = np.column_stack((ground[:,None]*along+lateral[:,None]*across,z))
    vel = diff(pos)
    acc = diff(vel)
    rel = vel[:,:2]-wind
    air = np.linalg.norm(rel,axis=1)
    course = np.unwrap(np.arctan2(rel[:,0],-rel[:,1]))
    # A positive local Y rotation lowers the port wing (+X).
    lateral_acc = (rel[:,0]*acc[:,1]-rel[:,1]*acc[:,0])/air
    gload = np.hypot(G+acc[:,2],lateral_acc)/G
    bank = np.arctan2(lateral_acc,G+acc[:,2])
    bank += .014*np.sin(4.98*t+.79*psi)+.011*np.cos(7.74*t-psi)
    turn = diff(bank)
    # Pitch the breast into the relative airflow, easing the head out of
    # that movement separately. The body's heave opposes the wing masses.
    pitch = -np.arctan2(vup,air)-.059-.034*(gload-1.)-.020*(12.-air)/4.
    bob = amp*np.cos(phase-.27)
    r = bank+.016*amp*np.sin(phase-.497+.054*psi)
    p = pitch-.0241*bob+.0072*np.sin(t*4.69-psi)
    heading = course+.041*diff(course)+.0086*np.sin(3.12*t+psi)
    pos[:,2] -= .0187*bob+.0026*amp*np.sin(2.*phase-.75)
    pos[:,:2] += (.0047*amp*np.sin(phase-.67))[:,None]*rel/air[:,None]
    angles = np.column_stack((p,r,heading))
    return SimpleNamespace(i=i,f=f,t=t,scale=scale,psi=psi,phase=phase,
                  beat=beat,amp=amp,xyz=pos,angles=angles,air=air,bank=bank,
                  bank_rate=turn,pitch=pitch,gust=gust,up=up,gload=gload,
                  climb=vel[:,2],vz=vup,nominal=nominal)

# The contrasting white ends of the secondaries, the black outer hand, and
# the single terminal mirror are the most legible markings in this view.
# The smaller details continue around the underside for the banking views.
def plumage():
    from finishes import basic
    def shade(name, rgb, rough=.636, fill=.19):
        return basic('Western gull • '+name,rgb,rough,spec=.25,
                     emit=(.103,.126,.142),power=fill)
    return SimpleNamespace(
        white=shade('white plumage','#e9e8e2',fill=.375),
        pale=shade('underwing coverts','#dededb',fill=.318),
        edge=shade('white trailing edge','#f2f0e7',fill=.33),
        back=[shade('mantle %d'%(j+1),c,fill=.218)
              for j,c in enumerate(('#5b6371','#545e6c','#626976'))],
        slate=shade('flight feathers','#505968'),
        ash=shade('silver below','#a6abb2',fill=.267),
        dark=shade('black outer primaries','#20232b',fill=.073),
        soot=shade('outer vanes below','#3d424a',fill=.098),
        yellow=shade('bill','#efac2f',.42),
        horn=shade('horn','#f0c563',.47),
        patch=shade('gonys','#c33c28',.531),
        orbit=shade('orbital skin','#d28238',.448),
        eye=shade('iris','#87643c',.293,.061),
        black=shade('pupil','#1a1515',.245,.033),
        foot=shade('feet','#cb9081',.565))


def shell(b,sections,material,n=16,dorsal=None):
    """Closed loft along Y. Sections give y, centre z and the two radii."""
    start=len(b.verts)
    for j,(y,z,a,c) in enumerate(sections):
        angle=np.arange(n)*TAU/n
        if dorsal is not None:
            # Follow the scapular outline with the rings of the body loft.
            edge=math.asin(dorsal[j])
            angle=np.interp(angle,[0.,TAU/8.,3.*TAU/8.,TAU*.5,TAU],
                                  [0.,edge,TAU*.5-edge,TAU*.5,TAU])
        b.pts([(a*math.cos(w),y,z+c*math.sin(w)) for w in angle])
    b.face(tuple(range(start,start+n)),material(0,0))
    end=len(b.verts)
    b.face(tuple(range(end-1,end-n-1,-1)),material(len(sections)-2,0))
    for j in range(len(sections)-1):
        for k in range(n):
            a=start+n*j+k
            c=start+n*j+(k+1)%n
            b.face((a,a+n,c+n,c),material(j,k),True)


def body(b,colors,i):
    p=colors
    # One continuous forehead, throat, keel and undertail. The scapulars
    # wrap down the sides of the breast just behind the shoulder.
    stations=[
        (-.242,.039,.012,.013),(-.232,.043,.027,.029),
        (-.217,.046,.040,.043),(-.199,.046,.047,.048),
        (-.181,.045,.049,.049),(-.161,.041,.047,.047),
        (-.141,.031,.045,.046),(-.122,.016,.049,.052),
        (-.099,.004,.059,.062),(-.076,-.003,.070,.069),
        (-.048,-.007,.077,.074),(-.014,-.009,.078,.071),
        (.024,-.008,.074,.065),(.061,-.006,.068,.057),
        (.097,-.003,.059,.047),(.130,.001,.049,.036),
        (.153,.004,.042,.029),(.174,.006,.035,.022),
        (.196,.007,.025,.014),(.216,.008,.012,.007)]
    mantle=p.back[(0,2,0,1,2)[i]]
    dorsal=(.70,)*6+(.75,.93,.989,.79,.53,.37,.301,.298,.342,.469,.682,.914,.996,.97)
    shell(b,stations,lambda j,k:mantle if 3<=k<9 and 8<=j<18 else p.white,24,dorsal)
    # A western gull's deep yellow bill ends in a small downturned hook.
    shell(b,[(-.299,.027,.0013,.002),(-.296,.032,.0049,.006),
             (-.291,.037,.007,.009),(-.281,.040,.0091,.0106),
             (-.261,.041,.0102,.0101),(-.238,.042,.013,.0124),
             (-.221,.042,.0145,.014)],lambda j,k:p.horn if j==0 else p.yellow,12)
    shell(b,[(-.295,.025,.002,.0023),(-.286,.024,.0071,.0049),
             (-.276,.023,.0098,.0073),(-.261,.025,.010,.0065),
             (-.229,.029,.0125,.008)],lambda j,k:p.yellow,10)
    for sign in (-1,1):
        b.ball((sign*.0091,-.279,.0238),(.00185,.0069,.0055),p.patch,8,5)
        b.ball((sign*.0107,-.253,.046),(.0011,.0043,.0016),p.eye,7,4)
        b.ball((sign*.0464,-.196,.055),(.0032,.0076,.0074),p.orbit,10,6)
        b.ball((sign*.0479,-.1963,.0551),(.0031,.0061,.0061),p.eye,10,6)
        b.ball((sign*.0499,-.1969,.0551),(.00168,.0039,.0039),p.black,9,5)
    head=slice(0,len(b.verts))
    for d in (-1,1):
        # Feet tucked below the white tail. Three narrow toes and a flat web.
        b.tube([(.031*d,.078,-.024),(.033*d,.138,-.032),
                (.031*d,.181,-.021),(.030*d,.209,-.016)],.0043,p.foot,8)
        for k in (-1,0,1):
            b.tube([(.030*d,.202,-.016),((.030+.008*k)*d,.224,-.014),
                    ((.030+.013*k)*d,.248-.004*abs(k),-.011)],
                    .0028,p.foot,6,radii=[.003,.0022,.0014])
        for k in (-1,1):
            b.poly([(.030*d,.207,-.016),((.030+.013*k)*d,.242,-.0114),
                    (.030*d,.245,-.0113)],p.foot,True)
    tail_start=len(b.verts)
    # Twelve rectrices. Root overlap remains within the body as the fan opens.
    for j in range(12):
        u=(j-5.5)/5.5
        grid=[]
        for t,r in ((0.,.71),(.34,.89),(.68,1.),(.89,.964),(.98,.75),(1.,.25)):
            x=u*(.022+.042*t)
            y=.099+t*(.211-.0117*u*u)
            z=.002+.007*t-.006*u*u*t+.004*math.sin(math.pi*t)+.00039*(5.5-abs(5.32-j))
            grid.append([(x+.010*k*r,y,z+.0015*(1.-k*k)*r) for k in (-1,0,1)])
        b.grid(grid,p.white,True)
    return head,slice(tail_start,len(b.verts)),mantle


def wing_panel(b,p,sign,mantle,bi):
    """Spanwise coverts flowing into 22 secondaries and ten primaries.

    The outer six feathers separate behind the coverts. Each has its own
    pair of vanes and a small free end. The pressure and suction faces meet
    along their leading and trailing edges.
    """
    first=len(b.verts)
    cols=(.0,.012,.057,.142,.276,.436,.573,.677,.774,.853,.91,.943,.973,1.)
    n=len(cols)-1
    split=9
    count=SECONDARIES+10
    cache={}
    tags=[]
    def vtx(row,j,side,feather,local):
        unjoined=count-6<=row<count and j>split and row==int(row)
        key=(round(row,5),j,0 if j in (0,n) else side,feather if unjoined else -1)
        if key in cache:
            return cache[key]
        t=cols[j]
        u=row
        if unjoined:
            u += (.033 if local==0. else -.033)*((t-cols[split])/(1.-cols[split]))**1.25
        if u<=SECONDARIES:
            v=u/SECONDARIES
            start=.037+.288*v
            end=.055+.289*v
            le= -.102+.021*math.sin(math.pi*v)-.016*v**2
            te= .141+.009*math.sin(math.pi*v)-.033*v*v
            thick=.0205-.0081*v
        else:
            v=(u-SECONDARIES)/10.
            start=.325+.214*v
            end=.344+.354*v
            le= -.118-.017*math.sin(math.pi*v)+.049*v*v
            te= .108-.007*math.sin(TAU*v)+.0045*math.sin(math.pi*v)-.021*v**4
            thick=.0124*(1.-.97*v**1.5)
        # Round the vanes into small scallops at the trailing edge. Far
        # less separation than the long fingers of a land-soaring raptor.
        primary=feather>=SECONDARIES
        worn=1.+.112*math.sin(feather*3.831+bi*2.18+sign*.74)
        notch=(.023 if primary else .0118)*abs(2.*local-1.)**2.5*worn
        if feather>=count-6:
            notch+=.037*abs(2.*local-1.)**2.7
        if row==count:
            notch=.027
        t=t-notch*t**14
        bow=.0092*((u-SECONDARIES)/10.)**2*math.sin(math.pi*t) if u>SECONDARIES else 0.
        s=start+(end-start)*t+bow
        y=le+(te-le)*t
        camber=(.0141-.0052*(s/.7)**2)*math.sin(math.pi*t)
        z=(.022+.005*math.sin(math.pi*(s-.035)/.656)-.0105*(s/.7)**2
           +camber-.0191*t+.0013*math.sin(math.pi*local)*t**2)
        # The thickness closes exactly on both edges.
        z+=side*thick*2.50*math.sqrt(cols[j])*(1.-cols[j])**1.42
        idx=b.pts([(sign*s,y,z)])
        cache[key]=idx
        tags.append((u,cols[j],feather,local))
        return idx
    def color(k,side,j,span=.5):
        t=.5*(cols[j]+cols[j+1])
        if k<SECONDARIES:
            if t>.935: return p.edge
            if side<0: return p.pale if t<.726 else p.ash
            return mantle if t<.726 else p.slate
        num=k+1-SECONDARIES
        if num<=4:
            if t>.936: return p.edge
            if side<0: return p.ash if t>.574 else p.pale
            return p.slate if t>.61 else mantle
        # P10 carries a subterminal mirror, with a dark bar before the cap.
        if num==10 and .79<t<.922 and span<.88:
            return p.edge
        if t>.972 or (t>.945 and .23<span<.77 and num<=8):
            return p.edge
        extent=num-5.+.73*(span-.5)
        border=(.898-.164*extent) if side>0 else (.907-.136*extent)
        if t>border:
            return p.dark if side>0 else p.soot
        return (mantle if t<.642 else p.slate) if side>0 else (p.pale if t<.61 else p.ash)
    def face(ids,material,reverse=False):
        # Remove the duplicated endpoint on end-cap triangles.
        ids=tuple(dict.fromkeys(ids))
        if len(ids)>=3:
            b.face(ids[::-1] if reverse else ids,material,True)
    for k in range(count):
        slices=2 if k<SECONDARIES else (4 if k>=count-6 else 3)
        half={}
        for side in (-1,1):
            grid=[[vtx(k+r/slices,j,side,k,r/slices) for j in range(n+1)]
                  for r in range(slices+1)]
            half[side]=grid
            for r in range(slices):
                for j in range(n):
                    ids=(grid[r][j],grid[r+1][j],grid[r+1][j+1],grid[r][j+1])
                    face(ids,color(k,side,j,(r+.5)/slices),sign*side<0)
        for r,d in ((0,-1),(slices,1)):
            u=k+(r==slices)
            if u not in (0,count) and not count-6<=u<count:
                continue
            for j in range(0 if u in (0,count) else split,n):
                ids=(half[1][r][j],half[-1][r][j],half[-1][r][j+1],half[1][r][j+1])
                face(ids,color(k,1,j,r/slices),d*sign<0)
    return slice(first,len(b.verts)),np.asarray(tags,dtype='d')

# Individual responses to passing air. Pulses are in frames and affect the
# unpowered shape too. The first bird at F93–111 and fourth at F224–256
# continue changing wrist height throughout their glides.
CUP = (
    ((12,6.8,.48),(55,6.7,-.55),(94,4.7,.68),(104,4.3,-.54),
     (111,3.6,.63),(141,6.6,-.62),(201,6.3,.62),(255,7.1,-.62)),
    ((26,7.4,.45),(47,6.2,-.41),(83,4.8,-.51),(91,4.7,.51),
     (114.6,4.6,.736),(123.8,4.4,-.825),(132.4,3.9,.752),
     (171,6.,.58),(223,5.7,-.48),(279,4.1,.36)),
    ((42,6.7,-.56),(95,7.1,.68),(153,5.7,-.41),(196,6.1,-.64),
     (209,5.6,.58),(227,4.8,-.24),(273,4.5,.56),(285,5.,-.46)),
    ((35,5.3,.43),(75,7.5,-.57),(141,6.,.46),(184,7.,-.56),
     (227,6.8,.55),(240,5.2,-.71),(255,4.8,.46),(287,4.6,-.43)),
    ((54,5.8,.61),(107,7.6,-.44),(157,5.,.37),(209,7.,.58),
     (248,4.7,-.61),(256,4.9,.54),(271,5.8,-.43)),
)


def joint_motion(s, sign):
    """Instantaneous elevation, horizontal sweep and chord incidence.

    Elbow leads the stroke. On the working stroke the manus lines up with
    the forearm. Flexion at the wrist brings the outer wing down and back
    on recovery. The tips continue moving after reversal of the shoulder.
    """
    i,psi,t=s.i,s.psi,s.t
    side=sign
    # A small phase difference across the breast accompanies roll onset.
    control=np.tanh(.51*s.bank_rate+1.18*s.bank)
    theta=s.phase - side*(.054*control+.014*np.sin(5.36*t+psi))
    beat=s.beat
    amp=s.amp*(1.+.047*np.sin(t*5.26+psi)+.026*np.cos(t*9.49-psi))
    amp*=1.-.042*side*control
    light=np.clip((s.air-12.)/4.,-1.,1.)
    amp*=(1.-.084*light)*(.986,1.026,1.007,1.042,.979)[i]
    lift=smooth(.5-.5*np.sin(theta+.153))
    # In stronger wind the arms flex, raising the wrists and increasing
    # spanwise camber. A separate incidence response trims roll.
    camber=np.tanh(.62*light+.356*np.cos(2.47*t+psi)+1.87*s.gust
                    +.266*np.sin(4.39*t+1.19*psi)+.42*(s.gload-1.))
    wave=pulses(s.f,CUP[i])
    air=.238*np.sin(5.22*t+.98*psi)+.113*np.sin(8.37*t+psi)
    cup=np.tanh(wave+air+.43*(s.gload-1.)-.097*light)
    trim=side*(.78*control+.22*np.cos(3.29*t-psi))
    respond=(.939,1.113,1.036,.872,1.195)[i]
    follow=np.sin(6.231*t*respond+.944*psi+.761*sign)
    lag=(.673,.624,.681,.737,.591)[i]
    # Five spanwise tangents, from the humerus to the free primary ends.
    # Rest angles are independent of the bird's whole-body bank.
    hold=(.141+.063*camber+.056*cup+.021*trim,
          .179+.092*camber+.084*cup+.040*trim,
          -.063-.041*camber+.097*cup+.063*trim,
          -.208-.084*camber+.138*cup+.114*trim,
          -.214-.108*camber+.193*cup+.140*trim+.036*follow)
    work=(.088*beat + amp*(.501*np.cos(theta)+.037*np.cos(2.*theta-.19)),
          .104*beat + amp*(.549*np.cos(theta-.133)+.021*np.cos(2.*theta-.55)),
          .016*beat + amp*(.604*np.cos(theta-.326)-.293*lift),
          -.004*beat + amp*(.712*np.cos(theta-.515)-.462*lift),
          -.013*beat + amp*(.816*np.cos(theta-lag)-.566*lift))
    beta=[(1.-beat)*a+b+beat*(.016*trim+.023*cup) for a,b in zip(hold,work)]
    # Effective skeletal sweep around the elbow, wrist and the base of the
    # hand. The roots of the primaries swing aft together in recovery.
    idle=camber*(1.-beat)
    fold=amp*lift
    sweep=( .079*idle+.205*fold+.018*trim,
           -.096*idle-.118*fold-.014*trim,
            .059*idle+.211*fold+.031*trim-.016*amp*np.sin(theta),
            .079*idle+.273*fold+.062*trim+.023*follow,
            .092*idle+.236*fold+.081*trim+.039*follow)
    # Incidence is measured about a local quarter-chord line. The outer
    # wing unloads on the return, with extra washout towards the tip.
    swing=amp*np.sin(theta-.314)
    pitch=.022*light-.043*(s.gload-1.)+.032*cup
    twist=(.053*swing+.56*pitch+.011*trim,
           .166*swing+pitch+.039*trim,
           .341*swing+1.27*pitch+.071*trim+.026*follow)
    return beta,sweep,twist,trim,fold,theta


def soft_hinge(x,at,half):
    """Integral of a smoothstep across a joint, equal to x-at beyond it."""
    u=np.clip(.5+.5*(x-at)/half,0.,1.)
    return 2.*half*u**3*(1.-.5*u)+np.maximum(x-at-half,0.)


def vector(axis, x):
    out=np.zeros((len(x),3))
    out[:,axis]=x
    return out


def wing_shapes(v,tags,s,sign):
    """Linear shape channels for the exact integrated joint tangents.

    Each coordinate along a curved wing is a sum of arc-length contributions
    from the joints proximal to it. Factoring out the time-dependent sines
    and cosines gives a small set of native, editable relative shapes.
    """
    prefix='Port • ' if sign>0 else 'Starboard • '
    x=np.abs(v[:,0])
    beta,sweep,twist,trim,fold,theta=joint_motion(s,sign)
    # Smooth the centreline across the width of each joint.
    edges=(.045,.186,.341,.465,.590)
    radius=(.008,.049,.036,.044,.038)
    distance=[soft_hinge(x,a,w) for a,w in zip(edges,radius)]
    distance.append(np.zeros_like(x))
    bones=('upper arm','forearm','hand','primaries','tips')
    for j,alpha in enumerate((.298,-.361,.236,.419,.526)):
        w=(distance[j]-distance[j+1])/math.cos(alpha)
        ca,sa=math.cos(alpha),math.sin(alpha)
        a=alpha+sweep[j]
        label=prefix+bones[j]
        yield label+' reach',vector(0,sign*w),np.cos(a)*np.cos(beta[j])-ca
        yield label+' sweep',vector(1,w),np.sin(a)-sa
        yield label+' lift',vector(2,w),np.cos(a)*np.sin(beta[j])
    # Rotate the section at three stations. Both surface normals and the
    # feather vanes therefore follow the moving local plane.
    root=smooth((x-.041)/.053)
    arm=smooth((x-.178)/.156)
    hand=smooth((x-.389)/.138)
    hinge=np.interp(x,[.044,.186,.341,.465,.590,.70],
                      [-.044,.000,-.068,-.039,.018,.079])
    dy=v[:,1]-hinge
    dz=v[:,2]-.019
    for j,(weight,roll) in enumerate(((root-arm,.53*beta[0]+.47*beta[1]),
              (arm-hand,.35*beta[1]+.65*beta[2]),(hand,.66*beta[3]+.34*beta[4]))):
        c,r=np.cos(roll),np.sin(roll)
        a,d=np.cos(twist[j]),np.sin(twist[j])
        label=prefix+('inner','wrist','outer')[j]
        y=weight*dy
        z=weight*dz
        yield label+' torsion X',vector(0,-sign*y),r*d
        yield label+' torsion Y',vector(1,y),a-1.
        yield label+' incidence',vector(2,y),c*d
        yield label+' section X',vector(0,-sign*z),r*a
        yield label+' section Y',vector(1,-z),d
        yield label+' section Z',vector(2,z),c*a-1.
    # A pressure-dependent bend reaches the shafts slightly later than the
    # wrist. Only the free parts of the outer vanes separate. During a
    # glide each hand continues to respond to the wind independently.
    row,chord,k,local=tags.T
    distal=smooth((row-SECONDARIES-1.)/8.)*smooth((chord-.364)/.62)
    split=smooth((chord-.853)/.147)*smooth((row-SECONDARIES-3.)/4.)
    response=s.t*(.914,1.12,1.079,.873,1.193)[s.i]
    quill=(.014*s.amp*np.sin(theta-.98)+.007*trim
           +.0059*np.cos(9.27*response+sign*.77+s.psi)+.0049*s.gust)
    yield prefix+'shaft bend X',vector(0,-sign*distal),quill*np.sin(beta[4])
    yield prefix+'shaft bend Z',vector(2,distal),quill*np.cos(beta[4])
    relief=(.55+.45*np.cos(1.77*k+.685*s.psi))*split
    yield prefix+'outer feather flex',vector(2,relief),(.0052*fold+.0026*np.sin(11.14*response+s.psi+.39*sign))
    yield prefix+'vane separation',vector(1,split*(.5-local)),.0049*fold


def body_shapes(v,head,tail,s):
    """Head stabilization and steering by the rectrices."""
    # Oppose pitch and roll using the mobile neck. Small voluntary looks
    # are independent of stroke timing, including one down towards the seawall.
    a=v[head]
    fade=smooth((-.071-a[:,1])/.108)
    a=(a-[0.,-.132,.028])*fade[:,None]
    nod=-.77*s.angles[:,0]+.044+.048*np.sin(2.04*s.t+s.psi)
    look=.48*s.bank+.087*np.sin(1.947*s.t+1.24*s.psi)+.021*np.cos(6.11*s.t-s.psi)
    roll=-.806*s.angles[:,1]
    # Remove roll, then pitch, followed by the voluntary look. Composing
    # these rotations before factoring them keeps the skull and bill rigid.
    cp,sp=np.cos(nod),np.sin(nod)
    cr,sr=np.cos(roll),np.sin(roll)
    cy,sy=np.cos(look),np.sin(look)
    rotation=((cr*cy+sr*sp*sy, -cr*sy+sr*sp*cy, sr*cp),
              (cp*sy, cp*cy, -sp),
              (-sr*cy+cr*sp*sy, sr*sy+cr*sp*cy, cr*cp))
    for j,row in enumerate(rotation):
        for k,u in enumerate(row):
            label='Head stabilization • '+'XYZ'[k]+' to '+'XYZ'[j]
            yield head,label,vector(j,a[:,k]),u-float(j==k)
    # The white tail widens under load and twists slightly ahead of a turn.
    a=v[tail]
    x=a[:,0]
    aft=np.maximum(a[:,1]-.117,0.)
    u=smooth(aft/.172)
    spread=(.097+.286*(s.gload-1.)+.159*np.abs(s.bank)
           +.078*s.amp*(.5+.5*np.sin(s.phase-.636))-.049*(s.air-12.)/3.)
    rudder=.104*s.bank+.052*np.tanh(s.bank_rate)+.019*np.cos(s.t*4.182+s.psi)
    elevator=-.036-.196*s.pitch+.059*(1.-s.gload)+.051*s.amp*np.cos(s.phase-.887)
    yield tail,'tail fan',vector(0,x*u),spread
    yield tail,'tail rudder',vector(0,aft),rudder
    yield tail,'tail incidence',vector(2,aft),elevator
    yield tail,'tail twist',vector(2,x*u),-.395*s.bank-.079*np.tanh(s.bank_rate)


def reduced(values, tol):
    """Remove linear keys only if *every* intervening sample stays in tolerance."""
    grid=np.arange(len(values))
    keep=np.unique(np.r_[grid[::32],grid[-1]])
    for _ in range(5):
        err=np.abs(values-np.interp(grid,keep,values[keep]))
        failed=np.where(err>tol)[0]
        if not len(failed):
            break
        j=np.unique(np.searchsorted(keep,failed))
        keep=np.sort(np.r_[keep,(keep[j-1]+keep[j])//2])
    return keep


def build():
    from outcrop import B,animate,log
    colors=plumage()
    for i in range(5):
        s=track(i)
        b=B('Western gull • '+('the rock' if i<2 else 'the incoming wave')+' %02d'%(i+1),LIFT)
        head,tail,mantle=body(b,colors,i)
        panels=[(sign,*wing_panel(b,colors,sign,mantle,i)) for sign in (-1,1)]
        rest=np.array(b.verts,dtype='d')
        o=b.finish()
        o.scale=(s.scale,)*3
        # Roll about local Y, then set the nose angle and compass heading.
        o.rotation_mode='YXZ'
        animate(o,'location',s.f,s.xyz)
        animate(o,'rotation_euler',s.f,s.angles)
        o.shape_key_add(name='Full extension')
        keys=o.data.shape_keys
        keys.name='Wing and body • %02d'%(i+1)
        def key(section,label,deltas,values):
            peak=float(np.max(np.abs(values)))
            extent=peak*np.linalg.norm(deltas,axis=1).max()
            if extent<.000025:
                return
            data=rest.copy()
            data[section]+=peak*deltas
            sh=o.shape_key_add(name=label,from_mix=False)
            sh.slider_min=-1.
            sh.data.foreach_set('co',np.ascontiguousarray(data,'f').ravel())
            v=values/peak
            keep=reduced(v,.000027/extent)
            animate(keys,sh.path_from_id('value'),s.f[keep],v[keep])
        for args in body_shapes(rest,head,tail,s):
            key(*args)
        for sign,section,tags in panels:
            for name,deltas,values in wing_shapes(rest[section],tags,s,sign):
                key(section,name,deltas,values)
        o.cycles.use_deform_motion=True
        o.cycles.motion_steps=3
        o['Wingspan (m)']=round(float(np.ptp(rest[:,0]))*s.scale,3)
        o['Stroke cycle (Hz)']=round(FPS/np.mean([x for _,periods,_ in STROKES[i] for x in periods]),3)
        o['About the flight']='The breast rises against the wing mass. Elbows lead the stroke, wrists fold on recovery and outer feathers bend in the slipstream. Port and starboard respond independently as the bird banks.'
        log(f'Coast • gull {i+1}, {len(rest)} points, {s.air.min():.2f} to {s.air.max():.2f} m/s')
