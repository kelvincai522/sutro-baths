"""Wind-wave and transported foam layers on the existing ocean mesh."""
from outcrop import *
import hashlib
sub=HERE/'ground'/'reef'/'wind'
def field(name):
 k={'Wind-slope':'wind','Spume':'spume'}[name]
 return json.loads((sub/(k+'.json')).read_text())
def check():
 for name in ('Wind-slope','Spume'):
  p=field(name)
  q=next(i for i in bpy.data.images if i.name==name+' • wave samples')
  assert q.colorspace_settings.name=='Non-Color' and q.alpha_mode=='CHANNEL_PACKED'
  assert list(q.size)==p['shape'][1::-1]
  assert q.packed_file.size==p['size']
  assert hashlib.sha256(q.packed_file.data).hexdigest()==p['sha256']
  assert q.filepath.startswith('//Packed/')
def sample(t,a,b,y):
 n=node(t,'ShaderNodeCombineXYZ',-3840,y)
 connect(t,n,0,a);connect(t,n,1,b)
 return n.outputs[0]
class Wind:
 def __init__(self,t,pos,sec):
  self.t=t;self.pos=pos;self.clock=sec
  def time(op,a,b,x,y):
   return calc(t,op,a,b,x=x,y=y)
  clk=calc(t,'MULTIPLY_ADD',sec,24.,-1.,x=-11788,y=249)
  k=time('ROUND',clk,None,-11577,276)
  k=time('MAXIMUM',k,0.,-11325,238)
  self.frame=time('MINIMUM',k,287.,-11062,231)
  self.tx=time('MODULO',self.frame,18.,-10841,286)
  self.ty=time('FLOOR',time('DIVIDE',self.frame,18.,-10841,-82),None,-10646,-136)
  self.images={}
  for name in ('Wind-slope','Spume'):
   path=sub/(name+'.exr')
   a=imagefile(path,True)
   a.name=name+' • wave samples'
   a.use_half_precision=True;a.alpha_mode='CHANNEL_PACKED'
   assert list(a.size)==field(name)['shape'][1::-1]
   a['Units']='Slopes in world metres per metre' if name=='Wind-slope' else 'Foam fraction, two current offsets in metres'
   self.images[name]=a
  self.left,self.bottom=field('Spume')['mins']
  sx,sy=field('Spume')['span'];res=field('Spume')['resolution']
  domain=vec(t,'SUBTRACT',pos,(self.left,self.bottom,0.),-11922,1683)
  local=vec(t,'MULTIPLY',domain,(1./(res*sx),1./(res*sy),0),-11663,1743)
  off=vec(t,'SUBTRACT',local,(.5,.5,0.),-11439,1904)
  x,y,_=split(t,vec(t,'ABSOLUTE',off,None,-11186,2134),-10948,2305)
  dist=calc(t,'MAXIMUM',x,y,x=-10684,y=2315)
  self.mask=smooth(t,dist,.496,.43,.0,1.,-10494,2254)
  white=self.sample('Spume',local,1360)
  r,g,b=split(t,white,-8449,1374)
  self.trail=calc(t,'MULTIPLY',r,self.mask,x=-8237,y=1461)
  vel=node(t,'ShaderNodeCombineXYZ',-8228,938)
  connect(t,vel,0,g);connect(t,vel,1,b)
  self.slide=vec(t,'SCALE',vel,self.mask,-7976,958)
  # Away from a breaking crest there is a small background wind drift.
  # Under the wall and through the cove use the advected offset instead.
  jet=vec(t,'SUBTRACT',pos,self.slide,-7683,1314)
  self.lace=vec(t,'MULTIPLY',jet,(.645,1.937,.093),-7487,1386)
  self.lace=vec(t,'ADD',self.lace,vec(t,'SCALE',self.slide,-.17,-7484,943),-7229,1316)
 def sample(self,name,v,y):
  t=self.t;q=field(name)
  a,b,_=split(t,v,-10572,y)
  if name=='Spume':
   a=calc(t,'MINIMUM',.998,calc(t,'MAXIMUM',.002,a,x=-10314,y=y+323),x=-10013,y=y+355)
   b=calc(t,'MINIMUM',.998,calc(t,'MAXIMUM',.002,b,x=-10312,y=y-67),x=-10017,y=y-89)
  else:
   w=q['tile']/(q['tile']+2*q['edge'])
   def repeat(value,h):
    phase=calc(t,'FRACT',value,x=-10356,y=h)
    return calc(t,'MULTIPLY_ADD',phase,w,(1.-w)*.5,x=-10017,y=h)
   a=repeat(a,y+241);b=repeat(b,y-84)
  u=calc(t,'ADD',a,self.tx,x=-9770,y=y+300)
  v=calc(t,'ADD',b,self.ty,x=-9762,y=y-39)
  uv=node(t,'ShaderNodeCombineXYZ',-9522,y+227)
  connect(t,uv,0,u);connect(t,uv,1,v)
  uv=vec(t,'MULTIPLY',uv,(1./18.,1./16.,0.),-9244,y+204)
  img=node(t,'ShaderNodeTexImage',-8915,y+285,image=self.images[name],interpolation='Linear',extension='EXTEND')
  connect(t,img,'Vector',uv)
  img.label=name
  return img
 def slip(self,wind):
  return vec(self.t,'SUBTRACT',wind,vec(self.t,'SCALE',self.slide,.774,-7064,878),-6809,725)
 def ribbons(self,opacity,shore,live,phase):
  t=self.t
  # The transported field separates into curved ropes of air. Keep the
  # breaks between lacy crests transparent in the retreating water.
  cell=noise(t,self.lace,1.737,3.88,.637,-6841,2245,phase)
  drag=vec(t,'SUBTRACT',cell.outputs['Color'],(.47,.49,.51),-6558,2047)
  warped=vec(t,'ADD',self.lace,vec(t,'SCALE',drag,.713,-6328,2062),-6096,2050)
  web=noise(t,warped,2.432,4.424,.642,-5831,2478,phase)
  lace=noise(t,warped,7.515,2.16,.582,-5853,1882,phase)
  jar=calc(t,'MULTIPLY_ADD',cell,.407,-.936,x=-5571,y=2348)
  fine=calc(t,'MULTIPLY_ADD',lace,.442,jar,x=-5333,y=2262)
  q=calc(t,'ADD',fine,web,x=-5093,y=2240)
  addr=calc(t,'MULTIPLY_ADD',self.trail,.883,q,x=-4869,y=2363)
  select=smooth(t,self.trail,.018,.187,.056,.864,-5260,3184)
  lace0=smooth(t,addr,.025,.459,.0,.911,-4638,2377)
  texture=calc(t,'MULTIPLY',lace0,select,x=-4396,y=2788)
  # In deep water the last filaments are thin and almost translucent.
  fade=calc(t,'MULTIPLY_ADD',shore,-.435,.917,x=-4189,y=3002)
  thread=calc(t,'MULTIPLY',texture,fade,x=-3898,y=2811)
  # Do not artificially flatten a region of broken water by clipping
  # two crests that happen to be on top of one another.
  drain=calc(t,'SUBTRACT',1.,opacity,x=-3608,y=2812)
  return calc(t,'MULTIPLY_ADD',drain,thread,opacity,x=-3336,y=2805)
 def waves(self,normal,dist,opacity,cove,shore):
  t=self.t
  def chart(index,x,y):
   travel=vec(t,'SCALE',self.slide,.147 if not index else .091,x-720,y)
   carrier=vec(t,'SUBTRACT',self.pos,travel,x-451,y)
   # Different wave trains refract in the sloping water. Carry a small
   # part of the orbital distortion in the horizontal sampling position.
   z=split(t,carrier,x-1022,y-239)[2]
   offset=vec(t,'SCALE',(-.227,-.075,0.) if not index else (.098,-.115,0.),z,x-743,y-339)
   pos=vec(t,'ADD',carrier,offset,x-489,y-319)
   coord=vec(t,'SCALE',pos,1./field('Wind-slope')['period'][index],x-263,y-149)
   grid=self.sample('Wind-slope',coord,y)
   sx,sy,s=split(t,grid,-8528,y+115)
   if index:sx,sy=s,grid.outputs['Alpha']
   vv=node(t,'ShaderNodeCombineXYZ',-8228,y+192)
   connect(t,vv,0,sx);connect(t,vv,1,sy)
   return vv.outputs[0]
  big=chart(0,-10647,-1726)
  small=chart(1,-10647,-3349)
  attenuation=smooth(t,dist,17.,91.,.846,.093,-7907,-3691)
  detail=vec(t,'SCALE',small,attenuation,-7638,-3259)
  slope=vec(t,'ADD',big,detail,-7386,-2205)
  coat=calc(t,'MULTIPLY_ADD',opacity,-.764,1.,x=-7043,y=-2812)
  shade=calc(t,'MULTIPLY_ADD',cove,-.214,1.,x=-7036,y=-3184)
  wt=calc(t,'MULTIPLY',coat,shade,x=-6821,y=-2539)
  near=smooth(t,dist,62.,187.,1.049,.0,-7126,-1890)
  wt=calc(t,'MULTIPLY',wt,near,x=-6596,y=-2082)
  # World-space gradient in metres per metre. The geometric normal
  # carries the longer waves and resolved displaced crests.
  surface=vec(t,'SUBTRACT',normal,vec(t,'SCALE',slope,wt,-6344,-2101),-6113,-1747)
  return vec(t,'NORMALIZE',surface,None,-5881,-1744)
