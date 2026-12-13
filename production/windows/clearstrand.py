"""Nested wave patch at the southern toe of the stone wall, with a physical wet margin."""
from outcrop import *
import capillary,flipbook,harbour
from hashlib import sha256
ST=HERE/'draught'
BOOK=ST/'plates'
SURF='The last wave • pocket strand'
MASK='Original facet inside the patch'
DEEP='Pacific • from sea cave to horizon'
LABEL='Uprush and drainage'
def getbook():return json.loads((BOOK/'swash.json').read_text())
def coarse_edge(o,holes):
 # Only the coarse faces are cut away. Vertices keep their original
 # indices for the existing two full-width time sheets.
 me=o.data
 count=len(me.polygons)
 assert count==751*1111
 use=np.zeros(count,bool);use[holes]=True
 attr0=me.attributes.new(name=MASK,type='BOOLEAN',domain='FACE')
 attr0.data.foreach_set('value',use)
 t=bpy.data.node_groups.new('Coarse grid • insert for the swash','GeometryNodeTree')
 t.interface.new_socket(name='Pacific',in_out='INPUT',socket_type='NodeSocketGeometry')
 t.interface.new_socket(name='Open edge',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 a=node(t,'NodeGroupInput',-488,241)
 b=node(t,'GeometryNodeInputNamedAttribute',-522,-63,data_type='BOOLEAN')
 connect(t,b,'Name',MASK)
 cut=node(t,'GeometryNodeDeleteGeometry',-145,219,domain='FACE',mode='ONLY_FACE')
 connect(t,cut,'Geometry',a)
 connect(t,cut,'Selection',b)
 connect(t,node(t,'NodeGroupOutput',201,293),0,cut)
 assert all(l.is_valid for l in t.links)
 o.modifiers.new('Open the pocket beach','NODES').node_group=t
def liquid(o,shell):
 org=flipbook.A
 try:
  flipbook.A=BOOK
  flipbook.animated(o,'surge',getbook())
 finally:flipbook.A=org
 t=o.modifiers[-1].node_group
 o.modifiers[-1].name=LABEL
 t.name='Scattering of foam • 24 fps'
 for info in getbook():
  img=imagefile(BOOK/info['file'],True)
  img.name=info['name']+' • wet sand'
  img['Format']='Red is elevation in metres. Green, blue and alpha carry foam, turbulence and moisture.'
  assert img.alpha_mode=='CHANNEL_PACKED' and img.use_half_precision
def sample(t,v,seq,books,line):
 # Frame zero is the third entry. Each texture in the pair holds
 # exactly 147 samples. A duplicate guard exposure sits at the end.
 def ma(k,p,q,x,y):return calc(t,k,p,q,x=x,y=y)
 def mix(a,b,u,x,y):
  d=ma('SUBTRACT',b,a,x-198,y+76)
  return calc(t,'MULTIPLY_ADD',d,u,a,x=x,y=y)
 second=ma('GREATER_THAN',seq,146.5,-6300,line+245)
 time=calc(t,'MULTIPLY_ADD',second,-147.,seq,x=-6060,y=line+132)
 col=ma('MODULO',time,21.,-5636,line+147)
 row=ma('FLOOR',ma('DIVIDE',time,21.,-5864,line-173),None,-5649,line-134)
 site=node(t,'ShaderNodeCombineXYZ',-5421,line+124)
 connect(t,site,'X',col);connect(t,site,'Y',row)
 where=vec(t,'ADD',v,site,-5237,line+208)
 uv=vec(t,'MULTIPLY',where,(1./21.,1./7.,0.),-5028,line+223)
 cards=[]
 for j,img in enumerate(books):
  tx=node(t,'ShaderNodeTexImage',-4706,line+430-j*372,image=img,interpolation='Linear',extension='EXTEND')
  tx.label='Southern strand • '+str(j+1)
  connect(t,tx,0,uv);cards.append(tx)
 color=rgb(t,'MIX',cards[0].outputs[0],cards[1].outputs[0],second,-4246,line+433)
 alpha=mix(cards[0].outputs[1],cards[1].outputs[1],second,-4103,line-76)
 return color,alpha
def shore(sc,shell):
 # Four nearby texture samples give the instantaneous shoreline at the
 # *same* fractional shutter time as the animated water.
 m=bpy.data.materials['Coastal strata • sand beach and returning faces']
 t=m.node_tree
 p=next(o for o in t.nodes if o.type=='BSDF_PRINCIPLED')
 def a(label):return p.inputs[label].links[0].from_socket if p.inputs[label].links else p.inputs[label].default_value
 def ma(op,u,v,x,y):return calc(t,op,u,v,x=x,y=y)
 def fade(a,b,s,x,y):
  d=ma('SUBTRACT',b,a,x-238,y-244)
  return calc(t,'MULTIPLY_ADD',d,s,a,x=x,y=y)
 w,h=int(shell['w']),int(shell['h'])
 x,y=shell['x'],shell['y']
 im=[bpy.data.images[i['name']+' • wet sand'] for i in getbook()]
 sec=capillary.seconds(t,-7871,-3740)
 elapsed=calc(t,'MULTIPLY_ADD',sec,24.,2.,x=-7596,y=-3679)
 ix=ma('FLOOR',elapsed,None,-7234,-3516)
 dt=ma('FRACT',elapsed,None,-6968,-3206)
 after=ma('ADD',ix,1.,-6729,-4469)
 pos=node(t,'ShaderNodeNewGeometry',-8432,-2891).outputs['Position']
 delta=vec(t,'SUBTRACT',pos,(float(x[0])-.06325*.5,float(y[0])-.06325*.5,0.),-8131,-2820)
 local=vec(t,'MULTIPLY',delta,(1./(.06325*w),1./(.06325*h),0.),-7940,-2858)
 distance=vec(t,'SUBTRACT',local,(.5,.5,0.),-7691,-2427)
 dx,dy,_=split(t,vec(t,'ABSOLUTE',distance,None,-7466,-2329),-7232,-2220)
 radius=ma('MAXIMUM',dx,dy,-6907,-2206)
 fence=smooth(t,radius,.489,.417,0.,1.,-6408,-2101)
 c0,a0=sample(t,local,ix,im,-3289);c1,a1=sample(t,local,after,im,-4611)
 m0=rgb(t,'MIX',c0,c1,dt,-3634,-3751)
 elev,air,curl=split(t,m0,-3384,-3765)
 damp=fade(a0,a1,dt,-3453,-4534)
 x0,y0,z0=split(t,pos,-3025,-3482)
 shore=ma('SUBTRACT',z0,elev,-2771,-3641)
 # Gate by elevation, distance from strand and the measured sand mask.
 # The same shader is also used on the distant hillside.
 below=smooth(t,z0,1.76,2.26,1.,0.,-2843,-4074)
 above=smooth(t,z0,.633,1.18,0.,1.,-2632,-4152)
 zone=ma('MULTIPLY',below,above,-2378,-4347)
 area=ma('MULTIPLY',zone,fence,-2095,-4168)
 rough=ramp(t,noise(t,pos,4.281,4.306,.611,-3196,-5131),[(.18,.553),(.34,.893),(.71,1.),(.88,.626)],-2901,-5122)
 exposure=ma('MULTIPLY',rough,damp,-2622,-4847)
 foamy=smooth(t,air,.147,.672,0.,1.,-2608,-3497)
 # Fragments of very fine froth remain on level wet sand briefly after drainage.
 shed=smooth(t,shore,-.006,.009,0.,1.,-2332,-3732)
 pulp=noise(t,pos,14.281,2.798,.587,-2392,-5472)
 beads=smooth(t,pulp,.531,.781,0.,.528,-2056,-5478)
 back=ma('MULTIPLY',ma('MULTIPLY',foamy,shed,-1810,-3832),beads,-1557,-3776)
 amount=ma('MULTIPLY',exposure,area,-1687,-4466)
 foam=ma('MULTIPLY',amount,back,-1217,-3921)
 dark=rgb(t,'MULTIPLY',a('Base Color'),(.658,.733,.792),amount,-921,-3972)
 color=rgb(t,'MIX',dark,(.481,.584,.621),foam,-533,-3847)
 connect(t,p,'Base Color',color)
 r=fade(a('Roughness'),.171,amount,-529,-4666)
 connect(t,p,'Roughness',r)
 film=fade(a('Coat Weight'),.862,amount,-441,-5221)
 connect(t,p,'Coat Weight',film)
 gloss=fade(a('Coat Roughness'),.067,amount,-396,-5775)
 connect(t,p,'Coat Roughness',gloss)
 normal=rgb(t,'MIX',a('Normal'),node(t,'ShaderNodeNewGeometry',-556,-6429).outputs['Normal'],ma('MULTIPLY',amount,.799,-291,-6448),-84,-6226)
 connect(t,p,'Coat Normal',normal)
 assert all(l.is_valid for l in t.links)
def apply(sc):
 if SURF in sc.objects:return check(sc)
 patch=np.load(BOOK/'shell.npz')
 ocean=sc.objects[DEEP]
 coarse_edge(ocean,patch['cut'])
 sea=fastmesh(SURF,patch['p'],patch['faces'],sms=True,mat=[capillary.ocean()],co=SEA)
 attr(sea.data,'Shore datum','FLOAT',patch['bed'])
 attr(sea.data,'At the strand','FLOAT',patch['area'])
 src=harbour.load(1)
 # Interpolate across every existing coarse patch at the rim.
 colour=np.empty(src.shape[:2],'f')
 ocean.data.attributes['Water colour'].data.foreach_get('value',colour.ravel())
 ix,iy=int(patch['ix']),int(patch['iy'])
 w,h=int(patch['w']),int(patch['h'])
 u=np.arange(w)/3.+ix;v=np.arange(h)/3.+iy
 i,j=np.meshgrid(np.int32(u),np.int32(v))
 s,r=np.meshgrid(u-np.floor(u),v-np.floor(v))
 c=(colour[j,i]*(1-s)+colour[j,i+1]*s)*(1.-r)+(colour[j+1,i]*(1-s)+colour[j+1,i+1]*s)*r
 attr(sea.data,'Water colour','FLOAT',c.ravel())
 init=np.load(ST/'field'/'water+001.npy').astype('f')
 attr(sea.data,harbour.KEY,'FLOAT_VECTOR',init[:,:,1:4].reshape(-1,3))
 liquid(sea,patch);shore(sc,patch)
 sea['Wave grid']='6.325 cm spacing. Eighteen integration steps per frame, on stones and survey elevations.'
 sea['Bubbles']='Air released at the bore rides on the returning wash. Moisture on the sand decays independently.'
 return check(sc)
def check(sc,pack=False):
 sea=sc.objects[SURF]
 assert len(sea.data.vertices)==303505
 assert len(sea.data.polygons)==302400
 assert sea.modifiers[LABEL].node_group
 assert MASK in sc.objects[DEEP].data.attributes
 for stat in getbook():
  im=bpy.data.images[stat['name']+' • wet sand']
  assert im.colorspace_settings.name=='Non-Color' and im.alpha_mode=='CHANNEL_PACKED'
  if pack:
   assert im.packed_file and im.packed_file.size==stat['size'] and sha256(im.packed_file.data).hexdigest()==stat['sha256']
 return (len(sea.data.vertices),len(sea.data.polygons))
def compare(sc,f):
 a=sc.objects[SURF].evaluated_get(bpy.context.evaluated_depsgraph_get())
 pix=np.load(ST/'field'/('water%+04d.npy'%f)).astype('f').reshape(-1,4)
 pos=np.empty((len(pix),3),'f')
 a.data.vertices.foreach_get('co',pos.ravel())
 dz=float(np.max(abs(pos[:,2]-pix[:,0])))
 a.data.attributes[harbour.KEY].data.foreach_get('vector',pos.ravel())
 error=float(np.max(abs(pos-pix[:,1:])))
 assert max(dz,error)<.0035,(f,dz,error)
 return dz,error
