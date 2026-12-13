"""Thin sheets from the salt-water pipes and droplets cast off by the swimmers."""
from surface import *
from splash import new_mesh,point_attr,beads,mod,start_nodes,named,xyz,output
def ballistic():
 c=np.load(ROOT/'geometry'/'ballistic.npy')
 ob=new_mesh('Spray • cast water from hands, kicks and slide lips',c[:,:3],[],beads(),SEA)
 a=ob.data.attributes.new('Jet','FLOAT_VECTOR','POINT')
 a.data.foreach_set('vector',c[:,3:6].copy().ravel())
 for i,n in enumerate(['Radius at lip','Launch','Air time','Cycle']):point_attr(ob,n,c[:,i+6])
 t,g=start_nodes('Drops • regulated flow and strokes')
 tm=node(t,'GeometryNodeInputSceneTime',-1847,358)
 f=tm.outputs['Frame']
 frame=calc(t,'ROUND',f,x=-1657,y=460)
 time=calc(t,'MULTIPLY_ADD',frame,1/24.,-1/24.,x=-1453,y=414)
 lag=calc(t,'SUBTRACT',f,frame,x=-1453,y=721)
 launch=named(t,'Launch',-1428,143);freq=named(t,'Cycle',-1197,36)
 dt=calc(t,'SUBTRACT',time,launch,x=-1198,y=382)
 step=calc(t,'FLOORED_MODULO',dt,freq,x=-965,y=218)
 tg=node(t,'GeometryNodeSwitch',-705,285,input_type='FLOAT')
 connect(t,tg,'Switch',freq);connect(t,tg,'False',dt);connect(t,tg,'True',step)
 start=calc(t,'GREATER_THAN',tg,-.006,x=-491,y=642)
 end=calc(t,'LESS_THAN',tg,named(t,'Air time',-686,-23),x=-483,y=406)
 active=calc(t,'MULTIPLY',start,end,x=-271,y=572)
 p=node(t,'GeometryNodeMeshToPoints',-18,741)
 connect(t,p,'Mesh',g);connect(t,p,'Selection',active);connect(t,p,'Radius',named(t,'Radius at lip',-264,254))
 # Fixed point selection within the shutter, analytic velocity for supersampling.
 t1=calc(t,'MULTIPLY_ADD',lag,1/24.,tg,x=-233,y=-13)
 jet=node(t,'GeometryNodeInputNamedAttribute',-234,-253,data_type='FLOAT_VECTOR')
 connect(t,jet,'Name','Jet')
 drift=vec(t,'SCALE',jet,t1,6,-34)
 age=calc(t,'MULTIPLY',t1,t1,x=6,y=-307)
 fall=vec(t,'SCALE',(0,0,-4.905),age,213,-210)
 offset=vec(t,'ADD',drift,fall,437,111)
 move=node(t,'GeometryNodeSetPosition',690,690)
 connect(t,move,0,p);connect(t,move,'Offset',offset)
 sm=node(t,'GeometryNodeSetMaterial',925,667);connect(t,sm,0,move);connect(t,sm,'Material',beads())
 output(t,sm,1144,641);mod(ob,t)
 log('Animated fine spray • %d trajectory seeds'%len(c))
def current(w):
 m,t=mat('Live water • '+['sheet on the bronze','broken streamers'][w],'#98e4e7')
 uv=node(t,'ShaderNodeTexCoord',-1788,138).outputs['UV']
 v=vec(t,'MULTIPLY',uv,(.542,3.9,1),-1576,89)
 motion=node(t,'ShaderNodeVectorMath',-1359,138,operation='ADD')
 connect(t,motion,0,v);prop_time(motion.inputs[1],(.01,0.,0.),(-130.45,.52,0.))
 a=noise(t,motion,6.35,2.811,.562,-1102,240)
 detail=noise(t,motion,27.8,2.14,.59,-1102,-251)
 n=bump(t,detail,.00273,.476,-737,-249)
 bump1=bump(t,a,.01417,.651,-523,-46,normal=n)
 gl=color_shader(t,'Glass',(.959,.992,.995),-263,355)
 connect(t,gl,'Normal',bump1);connect(t,gl,'IOR',1.333);connect(t,gl,'Roughness',.071 if w else .039)
 tr=color_shader(t,'Transparent',(.988,.998,.997),-214,113)
 # A narrow, noisy line of small bubbles catches light along each finger of the flow.
 level=calc(t,'MULTIPLY_ADD',detail,.32,a,x=-753,y=-682)
 st=[(.518,.007),(.683,.037),(.767,.134),(.901,.562)] if w else [(.519,.0),(.692,.009),(.791,.052),(.961,.279)]
 foam=ramp(t,level,st,-541,-638)
 fb=bsdf(t,(.699,.839,.855),.247,.025,bump1,.342,emit=(.663,.89,.961),power=.245,x=-179,y=-342)
 fb.inputs['IOR'].default_value=1.334
 base=mix(t,.768 if w else .601,tr,gl,34,291)
 front=mix(t,foam,base,fb,287,205)
 lp=node(t,'ShaderNodeLightPath',87,828)
 finish(t,mix(t,lp.outputs['Is Shadow Ray'],front,tr,537,288),x=758)
 m.cycles.emission_sampling='NONE'
 return m
def pour():
 materials=current(0),current(1)
 b=B('Fed sheets on the toboggans',SEA,True)
 r=random.Random(9989);un=r.uniform
 for k,(x,y,h,ang,L) in enumerate(SLIDES):
  with b.at((x,y,0),ang):
   w=.423 if k<2 else .367
   pts=[];uv=[]
   for g in steps(0,1,87):
    xx,z=bed(h,L,g)
    # Tendrils spread over the width of the inclined plate.
    width=w*(.487+.513*min(g*3.34,1.))
    cen=-(w-width)*.919
    def p(s):
     return (xx,cen+width*s,z+.0122+.00315*sin(13.225*xx+12*s)+.00215*sin(25*xx-18*s)+.008*cos(42*s+2*xx)*s**16)
    pts.append([p(s) for s in steps(-1,1,31)])
    uv.append([(xx,s*.417) for s in steps(-1,1,31)])
   b.grid(pts,materials[0],uv=uv,flip=True)
   # Flow from the spout
   b.tube([(d*.331,-w*.924+.105*d,.071+h-.243*d*d) for d in steps(0,.834,13)],.048,materials[1],9)
   for j in range(23):
    u0=-w+2*w*j/23;u1=-w+2*w*(j+1)/23
    vm=un(3.213,4.741);vz=un(-.114,.086);side=un(-.123,.138)
    phase=un(-pi,pi)
    rows=[];uv=[]
    for t in steps(-.001,.255,23):
     d=t*vm;half=.5*(u1-u0)*(1.-t*un(.463,2.39))
     y0=.5*(u0+u1)*(1.+.288*t)+t*side+.0028*sin(21*d+phase)
     z=.161+vz*t-4.905*t*t+.0036*sin(14*d+phase)+.0027*cos(39*d+phase)
     rows.append([(L+d,y0+half*k,z+.0068*(1-k*k)+.004*k*sin(d*18+j)) for k in [-1,-.431,.231,1]])
     uv.append([(L+d,y0+half*k) for k in [-1,-.431,.231,1]])
    b.grid(rows,materials[1],uv=uv,flip=True)
   for s in [-1,1]:
    for j in range(4):
     v=un(3.261,4.472)
     q=un(.0,pi)
     b.tube([(L+d,s*(w*.84+.026*j)+.006*sin(25*d+q),.156+.006*cos(25*d+q)-4.905*(d/v)**2) for d in steps(-.039,1.,26)],un(.0032,.0091),materials[1],7)
 ob=b.finish()
 # Travelling flutters over the unsupported portions of the streams
 xyz0=np.asarray(bpy_mesh(ob))
 ob.shape_key_add(name='Mean flow')
 keys=ob.data.shape_keys
 phases=np.zeros(len(xyz0),'f');fall=phases.copy()
 for x,y,h,a,L in SLIDES:
  x1=xyz0[:,0]-x;y1=xyz0[:,1]-y
  u=x1*cos(a)+y1*sin(a)-L;v=-x1*sin(a)+y1*cos(a)
  ids=(u>0)&(u<=1.34)&(abs(v)<.694)
  phases[ids]=u[ids]*6.247+v[ids]*23.11
  fall[ids]=np.clip(u[ids],0,1.)
 fr=np.arange(1,1445,2)
 for j in range(2):
  k=ob.shape_key_add(name='Rippling edges '+str(j+1),from_mix=False);k.slider_min=-1.
  pts=xyz0.copy();pts[:,2]+=.0163*fall*np.cos(phases-j*pi*.5)
  k.data.foreach_set('co',pts.ravel())
  animate(keys,'key_blocks["'+k.name+'"].value',fr,np.cos((fr-1)*.747-j*pi*.5))
 ballistic()
def bpy_mesh(o):
 a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a)
 return a.reshape(-1,3)
