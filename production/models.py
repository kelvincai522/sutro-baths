from finishes import *
import json
wardrobe=ROOT/'geometry'/'people'
mh=ASSETS/'mh'/'sys'
CAST='10   Patrons • period dress'
SWIM='11   Bathers • swimming costumes'
RIGCOL='12   Animation • movement rigs'
def garment(name,c,wet=False):
 m,t=mat(name,c);p=node(t,'ShaderNodeTexCoord',-1030,10).outputs['Generated']
 n=noise(t,p,154,2,.625,-764,40);r=calc(t,'MULTIPLY_ADD',n,.216,.341 if wet else .532,x=-446,y=-170)
 col=ramp(t,n,[(.14,scale(c,.762)),(.5,c),(.826,scale(c,1.268))],-422,391)
 b=bsdf(t,col,r,0,bump(t,n,.00053,.208,-240,-274),.042 if wet else .005,.397)
 if wet:
  from underlight import marine
  marine(t,col,b)
 b.inputs['Sheen Weight'].default_value=.075 if wet else .142
 finish(t,b);return m
@lru_cache(None)
def woven(c,wet=False):return garment('Wool • '+(c if isinstance(c,str) else 'satin lapel')+('   wet' if wet else ''),c,wet)
@lru_cache(None)
def logo_mat(c,guard=False):
 m,t=mat('Rental jersey • '+c+(' lifesaver' if guard else ''),c)
 n=tex(t,ART/('guard.png' if guard else 'sutro.png'),data=True)
 n.extension='CLIP'
 col=rgb(t,'MIX',c,'#ece7d1',n)
 b=bsdf(t,col,.417,0,spec=.411,coat=.069)
 b.inputs['Sheen Weight'].default_value=.063;finish(t,b);return m
@lru_cache(None)
def skin_mat(sex,skin,age,wet,tone):
 typ=('middleage' if age else 'young')+'_'+skin+'_'+sex
 path=next((mh/'skins'/typ).glob('*.png'))
 m,t=mat('Patrons • '+typ+str(tone)+(' wet' if wet else ''),'#bb8769')
 im=tex(t,path,x=-1002,y=383)
 coord=node(t,'ShaderNodeTexCoord',-1070,0).outputs['Generated']
 tint=[(.75,.661,.61),(.95,.875,.87),(1.018,.99,.97),(.871,.726,.598)][tone%4]
 if skin=='african':tint=scale(tint,1.46)
 col=rgb(t,'MULTIPLY',im,tint,x=-531,y=382)
 n=noise(t,coord,215,2,.51,-840,-65)
 r=calc(t,'MULTIPLY_ADD',n,.214,.236 if wet else .358,x=-478,y=65)
 b=bsdf(t,col,r,0,bump(t,n,.00072,.23,-215,-174),.067 if wet else .022,.395)
 if wet:
  from underlight import marine
  marine(t,col,b)
 b.inputs['Subsurface Weight'].default_value=.083 if wet else .116
 b.inputs['Subsurface Scale'].default_value=.0038
 finish(t,b);return m
@lru_cache(None)
def fixed(key):
 if key=='shoes':return basic('Button boots • calfskin','#291e18',.36,.11,coat=.213)
 if key=='button':return basic('Mother of pearl','#e0bc7b',.28,.57,coat=.27)
 if key=='mouth':return basic('Palate','#451e18',.42)
 if key=='teeth':return basic('Ivory','#ebe3cd',.31)
 if key=='eye':
  return image_mat('Eyes • hazel',mh/'eyes'/'materials'/'brown_eye.png',.19)
 if key=='brow':return image_mat('Brows • umber',mh/'eyebrows'/'eyebrow001'/'eyebrow001.png',.521,alpha=True)
@lru_cache(None)
def hairtex(key,tone):
 path=next((mh/'hair'/key).glob('*diffuse.png'))
 tint=[(.363,.277,.213),(.176,.143,.118),(1.087,.889,.643),(1.45,1.26,.93)][tone]
 if key in ['short01','short04','afro01']:tint=scale(tint,3.1)
 return image_mat('Groom • '+key+' / '+str(tone),path,.418,alpha=True,tint=tint)
def wardrobe_mats(info,seed,guard=False,official=False):
 r=random.Random(6941+seed)
 b=info['kind']=='bather';woman=info['sex']=='female'
 colors=['#142039','#151d2c','#1d2532','#101824','#242627','#1b2d45','#192d34','#121a29','#2c2841','#2a3549','#1d2a45','#242b34','#202630']
 ladies=['#293446','#183347','#29323e','#293841','#47202a','#25433f','#352733','#863731','#213a54','#29304a']
 day=['#314245','#742f2b','#3e2526','#30474f','#cdaf83','#482436','#1f303a','#633534','#0d433e','#6b6842','#b6aba1','#a37a57','#2a374d','#ccad98']
 men=['#604b3a','#313131','#232432','#222637','#363f49','#4e4941','#253437','#1d2524','#605545','#53645f']
 ivory=r.choice(['#ebe0c5','#d9cfba','#e5ddcf','#eacfab'])
 if b:
  cloth=r.choice(ladies if woman else colors)
  if guard:cloth='#4d121d'
  trim=r.choice([ivory,ivory,ivory,'#ab5139','#bb8b5c','#b6afa0']) if info['piping'] else cloth
  pants=r.choice([cloth,cloth,'#141b22']) if woman else cloth
  sash=r.choice([trim,cloth,'#29262a'])
  hat=r.choice([ivory,'#efe5df','#ab453a','#e9b173','#bdd1c3',cloth])
  ribbon=r.choice([ivory,'#ca6252',cloth])
 else:
  cloth=r.choice(day if woman else men)
  if not info['coat'] and not woman:cloth=r.choice([ivory,'#e4d8bd','#e2d4ba'])
  if official:cloth='#f6f1d8'
  trim=r.choice([ivory,ivory,'#b27839','#253543','#4f2624'])
  pants=r.choice([cloth,cloth,'#433933','#2c292b','#3e403c']) if info['coat'] or woman else r.choice(men)
  sash=r.choice(['#962d24','#17141d','#4f2c21','#dbc282','#535434'])
  hat=r.choice(['#bd8c56','#d6b680','#e9d2aa','#c79a6c']) if info['hat'] in ['straw','broad'] else '#262024'
  ribbon=r.choice(['#572b22','#232832','#672328',cloth if woman else '#202421'])
  if woman:
   # Distinguish nearby silhouettes on the club balcony.
   j=int(info['name'][-2:])
   if j in [0,1,5,7,9]:hat=cloth
   if j==6:hat='#784335';ribbon='#d5ba8a'
   if j==3:hat='#604645';ribbon='#d7ab72'
   if j==4:ribbon='#2d5a57'
 tone=r.choice([0,1,2,2,2,3]) if info['skin']=='caucasian' else 1
 return dict(cloth=woven(cloth,b),pants=woven(pants,b),piping=woven(trim,b),logo=logo_mat(cloth,guard),hat=woven(hat),ribbon=woven(ribbon),sash=woven(sash),shirt=woven(ivory),lapel=woven(scale(cloth,.693)),skin=skin_mat(info['sex'],info['skin'],info['age']>.4,b,r.randrange(4)),hair=hairtex(info['hair'],tone),hairbase=woven(['#372318','#201816','#4e3528','#624128'][tone]),eye=fixed('eye'),teeth=fixed('teeth'),mouth=fixed('mouth'),brow=fixed('brow'),button=fixed('button'),shoes=fixed('shoes'))
cache={}
def loadfig(key):
 if key in cache:return cache[key]
 d=np.load(wardrobe/(key+'.npz'),allow_pickle=False)
 info=json.loads(str(d['meta']));mnames=list(map(str,d['materials']));bones=list(map(str,d['bones']))
 mm=wardrobe_mats(info,100)
 ob=fastmesh('Study · '+key,d['v'],d['f'],d['mi'],True,d['uv'],[mm[m] for m in mnames],CAST)
 w=d['w']
 for j,k in enumerate(bones):
  vg=ob.vertex_groups.new(name=k)
  groups=w[:,j];idx=np.nonzero(groups)[0];order=idx[np.argsort(groups[idx])]
  vals,ixs=np.unique(groups[order],return_index=True)
  for val,q in zip(vals,np.split(order,ixs[1:])):
   if val:vg.add(q.tolist(),float(val)/255,'REPLACE')
 data=bpy.data.armatures.new('Performers • '+key)
 rig=obj('Study · rig '+key,data,RIGCOL)
 rig.data.display_type='STICK';rig.display_type='WIRE';rig.hide_render=True
 bpy.context.view_layer.objects.active=rig
 bpy.ops.object.mode_set(mode='EDIT')
 sk=d['sk'];par=d['parents']
 eb=[]
 for i,k in enumerate(bones):
  e=data.edit_bones.new(k);e.head=sk[i,0];e.tail=sk[i,1]
  if par[i]>=0:e.parent=eb[par[i]]
  eb.append(e)
 bpy.ops.object.mode_set(mode='OBJECT')
 mod=ob.modifiers.new('Articulated costume','ARMATURE');mod.use_deform_preserve_volume=True;mod.object=rig
 ob.parent=rig
 mu=[np.array(data.bones[k].matrix_local.to_3x3()) for k in bones]
 ob.hide_render=True;ob.hide_set(True);rig.hide_set(True)
 cache[key]=ob,rig,info,sk,bones,mu,mnames
 return cache[key]
def actor(key,seed,name='',guard=False,official=False):
 ob,src,info,sk,bones,mu,mnames=loadfig(key)
 b=key[0]=='b'
 name=name or ('Bather   ' if b else 'Spectator   ')+str(seed)
 rig=src.copy();rig.name=name+' | performance';link(rig,RIGCOL)
 body=ob.copy();body.name=name;link(body,SWIM if b else CAST)
 body.hide_render=False;body.hide_set(False);rig.hide_set(False)
 body.parent=rig;body.modifiers[0].object=rig
 sm=wardrobe_mats(info,seed,guard,official)
 for j,k in enumerate(mnames):
  slot=body.material_slots[j];slot.link='OBJECT';slot.material=sm[k]
 return SimpleNamespace(body=body,rig=rig,key=key,info=info,sk=sk,bones=bones,mu=mu)
def drop_sources():
 for ob,src,*_ in cache.values():
  bpy.data.objects.remove(ob,do_unlink=True);bpy.data.objects.remove(src,do_unlink=True)
 cache.clear()
def neutral(fig,c=(0,0,0),rot=0):
 rig=fig.rig;sk=fig.sk
 rig.location=V(c)+Z*fig.info['hip'][2]
 rig.rotation_euler=(0,0,rot)
 for side in range(2):
  sign=1 if not side else -1
  for k,j in [(7,.167),(8,.335),(9,.142),(10,.023),(11,.025),(12,.01)]:
   i=side*7+k
   R=Matrix(fig.mu[i])
   ang={7:37,8:39,9:41,10:4,11:4,12:0}[k]*sign
   prev={7:0,8:37,9:39,10:0,11:4,12:4}[k]*sign
   flex={7:0,8:32,9:6,10:0,11:0,12:0}[k]
   q=(R.transposed()@ry(rad(-prev))@rx(rad(flex))@ry(rad(ang))@R).to_quaternion()
   rig.pose.bones[fig.bones[i]].rotation_quaternion=q
