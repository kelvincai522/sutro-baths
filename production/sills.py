"""The upper floors at the north end seen close up. Real eased edges on the milled stock.
The yellow pine has dulled a little, and the polish is rubbed off the mahogany in places."""
from onlookers import *
from humidity import FRONT, GALLERY, _points, _faces, _attribute
from tideworks import switch
booth='Diving gallery • handrail fittings'
stone='End grain'
excepts={'03 · Dark window glass','03 · Lamplight in the rooms','03 · Recesses'}
selected={'04 · Oiled mahogany','03 · Pool rail green','04 · Sawn cedar','04 · Dark timbers | brine'}
def build(ob):
 me=ob.data
 mi,n,mat=_faces(me)
 v=_points(me)
 beg=np.cumsum(n)-n
 fst=np.flatnonzero(((beg<len(mi)-23)&(n==4)))
 first=mi[beg[fst]]
 fs=fst[(mi[beg[fst]+1]==first+3)&(mi[beg[fst]+2]==first+2)&(mi[beg[fst]+3]==first+1)&(mi[beg[fst]+4]==first+4)&(mi[beg[fst]+6]==first+6)]
 origins=mi[beg[fs]]
 corners=origins[:,None]+np.arange(8)
 assert np.all(mi[beg[fs]+23]==origins+7)
 d=v[corners]
 dims=np.linalg.norm(d[:,[1,3,4],:]-d[:,0:1,:],axis=2)
 mild=np.isin(mat[fs],[k for k,m in enumerate(me.materials) if m.name.startswith(('03 · ','04 · ','01 · ')) and m.name not in excepts])
 mask=mild & (dims.min(1)>.010) & (dims.max(1)>.038)
 hits=np.zeros(len(v),np.float32)
 weight=np.minimum(1.,.193*dims.min(1)/.0069)
 weight*=np.where(dims.max(1)<.168,.47,.952)
 weight*=np.where(dims.min(1)>.11,1.094,1.)
 hits[corners[mask]]=np.minimum(.99,weight[mask])[:,None]
 # Vary paint value between timbers, expose the edges touched most often.
 r=np.random.default_rng(70924+len(v))
 human=np.isin(mat[fs],[k for k,m in enumerate(me.materials) if m.name in selected])
 grade=np.zeros((len(v),3),np.float32)
 grade[corners,0]=human[:,None]*np.clip(r.normal(.774,.157,len(fs)),.39,.99)[:,None]
 grade[corners,1]=human[:,None]*r.uniform(-.103,.069,len(fs))[:,None]
 grade[corners,2]=human[:,None]*(np.array([0,0,0,0,1,1,1,1]))
 _attribute(me,stone,grade)
 ids=np.empty((len(me.edges),2),np.int32)
 me.edges.foreach_get('vertices',ids.ravel())
 values=np.min(hits[ids],axis=1)
 a=me.attributes.new(name='bevel_weight_edge',domain='EDGE',type='FLOAT')
 a.data.foreach_set('value',values);me.update()
 mod=ob.modifiers.new('Rounded by hand','BEVEL');mod.limit_method='WEIGHT';mod.width=.0069;mod.segments=3;mod.harden_normals=True;mod.use_clamp_overlap=False
 normal=ob.modifiers.new('Stock','WEIGHTED_NORMAL');normal.keep_sharp=True
 for m in (mod,normal):
  for frame,weight in [(1,False),(724,False),(725,True),(1440,True)]:
   for n0 in ('show_viewport','show_render'):
    setattr(m,n0,weight);m.keyframe_insert(data_path=n0,frame=frame,group='North wall')
 print(ob.name,'softened',np.sum(values>0),'of',len(me.edges),flush=True)
 return int(mask.sum())
def patina(m):
 t=m.node_tree;b=next(o for o in t.nodes if o.type=='BSDF_PRINCIPLED')
 a=node(t,'ShaderNodeAttribute',-1382,2498,attribute_name=stone)
 data=node(t,'ShaderNodeSeparateXYZ',-1145,2494);connect(t,data,0,a.outputs['Vector'])
 fr=add_weight(t,(721,761),-1354,2696,'Worn shellac')
 w=calc(t,'MULTIPLY',data.outputs[0],fr,x=-883,y=2564)
 pos=node(t,'ShaderNodeNewGeometry',-1456,2046).outputs['Position']
 dry=noise(t,vec(t,'MULTIPLY',pos,(.241,.978,2.63),-1192,2076),17.3,4.13,.633,-938,2114)
 edge=noise(t,vec(t,'MULTIPLY',pos,(.332,.618,2.17),-1131,1696),5.41,3.68,.614,-889,1677)
 tiny=noise(t,pos,136.7,2.26,.559,-876,1273)
 pat=calc(t,'MULTIPLY_ADD',dry,.724,calc(t,'MULTIPLY',edge,.276,x=-643,y=1781),x=-392,y=1997)
 grain=ramp(t,pat,[(.18,(.274,.241,.224)),(.341,(.636,.613,.59)),(.435,(.901,.886,.893)),(.548,(1.,1.,1.)),(.626,(1.373,1.473,1.599)),(.719,(1.658,1.833,1.938))],-134,2149,'B_SPLINE')
 upper=ramp(t,data.outputs['Z'],[(.0,.496),(.099,.783),(.25,.837),(.77,.91),(.96,1.036),(.999,1.172)],-633,2378,'EASE')
 roll=calc(t,'ADD',upper,data.outputs['Y'],x=-239,y=2492)
 tonal=rgb(t,'MULTIPLY',roll,grain,1.,184,2200)
 mark=ramp(t,pat,[(.251,.93),(.327,.742),(.382,.41),(.43,.111),(.5,.021),(.65,.04),(.719,.313)],-103,1609,'EASE')
 old=current(b.inputs['Base Color'])
 faded=(.388,.263,.148) if 'Pool' not in m.name else (.189,.115,.052)
 chip=rgb(t,'MIX',rgb(t,'MULTIPLY',old,tonal,1.,534,1705),faded,calc(t,'MULTIPLY',mark,.47,x=444,y=1393),832,1426)
 new=rgb(t,'MIX',old,chip,w,1237,1397)
 connect(t,b,'Base Color',new)
 damp=calc(t,'MULTIPLY_ADD',pat,-.428,.235,x=194,y=1061)
 rough=calc(t,'MULTIPLY_ADD',mark,.289,damp,x=624,y=1050)
 connect(t,b,'Roughness',calc(t,'MULTIPLY_ADD',rough,w,current(b.inputs['Roughness']),x=1245,y=863))
 coat=calc(t,'MULTIPLY_ADD',mark,-.919,-.034,x=504,y=561)
 r=calc(t,'MULTIPLY_ADD',w,coat,1.,x=819,y=554)
 connect(t,b,'Coat Weight',calc(t,'MULTIPLY',current(b.inputs['Coat Weight']),r,x=1213,y=576))
 gleam=calc(t,'MULTIPLY_ADD',tiny,.461,pat,x=284,y=38)
 n=bump(t,gleam,.00297,calc(t,'MULTIPLY',w,.59,x=553,y=-13),1177,-307,current(b.inputs['Normal']))
 connect(t,b,'Normal',n)
 b.location.x=1645
 next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL').location.x=2123
def hardware(sc):
 b=B(booth,sc.objects[GALLERY[1]].users_collection[0],True)
 materials=bpy.data.materials
 polish=materials['05 · Lacquered brass']
 plate=materials['05 · Aged copper']
 green=materials['03 · Bottle green shutters']
 iron=materials['01 · Wrought straps'];stud=materials['01 · Hammered heads']
 wood=materials['04 · Oiled mahogany']
 dark=materials['04 · Dark timbers | brine']
 rng=random.Random(843726)
 z=4.89
 def pin(x,y,h,r,bright=stud):
  b.barrel((x,y+.003,h),(x,y-.0028,h),r*1.64,iron,11)
  b.barrel((x,y-.0023,h),(x,y-.0063,h),r*1.38,bright,12)
  b.barrel((x,y-.006,h),(x,y-.014,h),r*.89,bright,6,r2=r*.688,s=False)
 for x1,x2,y,h,step,sp in [(.21,10.881,81.29,.85,2.45,.165),(12.52,19.58,81.29,.85,2.45,.165),(20.91,23.17,81.29,.85,2.45,.165),(23.48,46.8,79.632,.985,2.33,.114)]:
  n=round((x2-x1)/step);w=(x2-x1)/n
  # Milled bead just under the old handrail, before the shoulders of the pickets.
  for dy,dz,r,m in [(.063,.044,.0088,wood),(.054,.098,.0092,dark),(.045,.179,.0084,green),(.042,.057,.0097,dark)]:
   height=z+h-dz if dz<.12 and dz!=.057 else z+dz
   b.barrel((x1,y-dy,height),(x2,y-dy,height),r,m,10)
  for i in range(n+1):
   x=x1+i*w;s=.14 if i==0 or i==n or not i%4 else .102
   cap=y-(s+.025)*.5
   # Rubbing strip below the joint and two socket pins.
   b.box((x,cap-.001,z+.132),(s-.017,.007,.132),iron)
   for a in [.092,.17]:pin(x,cap-.004,z+a,.0087,stud)
   b.box((x,y,z+h-.136),(s+.012,s+.012,.014),green)
   pin(x,y-s*.5,z+h-.176,.0084,plate)
   for sign in [-1.,1.]:
    if i==0 and sign<0 or i==n and sign>0:continue
    pin(x+sign*(s*.5+.062),y-.0465,z+.122,.0086,stud)
   if i<n:
    parts=round(w/sp)
    for j in range(1,parts):
     xt=x+j*w/parts
     if y<81:
      b.box((xt,y,z+.223),(.061,.066,.023),green)
     b.barrel((xt,y-.047,z+.138),(xt,y-.05,z+.138),rng.uniform(.0045,.0066),stud,8)
     b.barrel((xt,y-.061,z+h-.069),(xt,y-.064,z+h-.069),.0049,dark,8)
  if y>81:
   for i in range(n+1):
    x=x1+i*w
    if x<.1:continue
    # Iron angles fix the face board to the outriggers.
    b.box((x,81.1426,4.594),(.079,.009,.324),iron)
    for a in [4.504,4.679]:pin(x,81.136,a,.0144,stud)
    for sign in [-1.,1.]:
     if i==0 and sign<0 or i==n and sign>0:continue
     pin(x+sign*.119,81.144,4.668,.0115,stud)
     pin(x+sign*.119,81.144,4.502,.0115,stud)
  else:
   for i in range(n*2+1):
    x=x1+.5*i*w
    b.box((x,79.463,4.736),(.021,.011,.201),green)
    for a in [4.644,4.801]:pin(x,79.455,a,.0076,stud)
 b.barrel((.025,81.146,4.721),(23.397,81.146,4.721),.017,wood,10)
 b.barrel((.025,81.145,4.429),(23.397,81.145,4.429),.013,dark,10)
 for x in [4.46,4.88,18.44,18.881]:
  b.col(x,81.232,5.283,5.344,.0388,plate,16)
  b.ball((x,81.232,5.347),(.037,.037,.029),polish,14,6)
  for hh in [4.3,3.16,2.02,.884]:
   # The ladder side tubes touch the projecting sill, with collars to either side.
   b.col(x,81.232,hh-.029,hh+.029,.0413,plate,14)
   b.col(x,81.232,hh+.018,hh+.03,.04279,polish,14)
 import nosing
 nosing.joints(b,rng)
 o=b.finish();switch(o,725,1443);o.visible_volume_scatter=False
 return o
def apply(sc):
 val=[build(sc.objects[k]) for k in GALLERY[:2]]
 for name in sorted(selected):patina(bpy.data.materials[name])
 o=hardware(sc)
 sc.frame_set(1);bpy.context.view_layer.update()
 assert all(o.name in q.objects for q in bpy.data.scenes)
 print(booth,len(o.data.polygons),'panels',val,flush=True)
 return val
