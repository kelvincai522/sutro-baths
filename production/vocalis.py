"""The last moments of the conversation by the clock. Author the fields on the
rest mesh. The same hand-built signals animate both the body and its trim."""
from pathlib import Path
import json,numpy as np
from countenance import mask,sat,values,P,MODELS
selection=[134,135,136,137,138]
def control(k):
 # Separate curves for compression of the lips, projection, stretching,
 # the cheek and temple, and the arc of the brow. All decay outside this pass.
 rules={
 134:[
  [(894,0),(896,.78),(898,.25),(900,0),(903.4,.69),(905.3,.03),(908.1,.64),(911,0),(920.2,.18),(923,0),(927,.91),(930,0),(937,.13),(945,0)],
  [(894,0),(898,.65),(901,.81),(904,0),(908,.12),(913,.01),(916.3,.84),(919,.54),(922,0),(927,.04),(930,.79),(935,0)],
  [(895,0),(903,.14),(910.5,.76),(914,.33),(917,.07),(923,.54),(926,0),(934,.24),(941,0)],
  [(879,0),(890,.23),(898,.24),(903,.14),(912,.43),(919,.33),(927,.84),(934,.78),(945,.92),(962,.18),(983,0)],
  [(873,0),(889,.16),(900,.057),(907,.82),(914,.54),(919,.11),(923,.25),(932,-.24),(941,.29),(958,.06),(983,0)]],
 135:[
  [(898,0),(902,.44),(907,.77),(910,.12),(914,.81),(917,.42),(920,.08),(926,.53),(931,.14),(940,.04),(948,0)],
  [(900,0),(907,.1),(911,.69),(914,.02),(918,.17),(929,0)],
  [(914,0),(918,.11),(927,.13),(943,.37),(947,.12),(956,0)],
  [(875,0),(889,.23),(902,.37),(909,.18),(919,.19),(929,.51),(935,.48),(944,.92),(951,.87),(955,.95),(971,.28),(987,0)],
  [(876,0),(891,.28),(904,.31),(909,.15),(913,-.34),(918,-.13),(924,.08),(934,.68),(941,.62),(947,.11),(951,-.21),(957,-.24),(969,.13),(987,0)]],
 136:[
  [(903,0),(911,.13),(916,.85),(919,0),(923,.34),(927,0),(931,.08),(933,0),(936.1,.86),(938.9,.02),(942.4,.44),(944,.04),(949,.11),(959,0)],
  [(900,0),(913,.06),(918.3,.87),(920,.83),(924,.24),(926,0),(931,.27),(934,.06),(936,.17),(939.8,.67),(941,.25),(944,.06),(948,0)],
  [(910,0),(923,.14),(927.9,.89),(931,.22),(934,.48),(936,.01),(940,.092),(945,.83),(952,.34),(967,0)],
  [(887,0),(900,.071),(909,.2),(919,.036),(929,.44),(935,.16),(943,.42),(950,.82),(955,.76),(968,.37),(983,.18),(998,0)],
  [(884,0),(897,-.17),(911,.21),(920,.74),(925,.83),(930,.16),(935,-.043),(941,.23),(948,.53),(951,.37),(961,-.44),(978,-.27),(994,0)]],
 137:[
  [(937,0),(951,.36),(964,.11),(969,.67),(973,0),(980,.33),(984,0),(994,.46),(1003,0)],
  [(947,0),(953,.13),(963,.64),(967,0),(975,.14),(979,.4),(985,0)],
  [(950,0),(959,.23),(964,.08),(972,.44),(982,.15),(988,.22),(997,0)],
  [(929,0),(947,.2),(958,.52),(974,.73),(979,.91),(986,.46),(998,.23),(1016,0)],
  [(932,0),(949,.06),(958,.33),(969,.1),(980,.52),(998,.11),(1020,0)]],
 138:[
  [(946,0),(955,.43),(965,.04),(979,.51),(982,.03),(992,0)],
  [(956,0),(974,.07),(977,.27),(982,.09),(993,0)],
  [(955,0),(966,.23),(979,.31),(987,.17),(996,0)],
  [(941,0),(956,.19),(964,.5),(968,.36),(978,.71),(986,.88),(1004,.53),(1019,0)],
  [(941,0),(958,.05),(964,-.16),(973,.22),(985,.36),(991,.21),(1008,0)]]
 }
 return rules[k]
def expression(q,k,pts,w,keep):
 ex,ey,ez,_,_,mz=values(q,k)[:6]
 # Work in measured millimetres from the eye line and lip closure.
 u=(ez-mz)/72.
 X,Y,Z=np.array((pts[:,0],pts[:,1]-ey,pts[:,2]-ez),dtype='d')/u
 X0=np.abs(X);S=np.tanh(X*.37)
 gates=sat((Z+121)/18.)*sat((77.-Z)/26.)*sat((104.-X0)/22.)*sat((38.-Y)/28.)*keep
 def patch(x,d,z,h):
  return np.exp(-(((X0-x)/d)**2+((Z-z)/h)**2))
 def field(dx,dy,dz):
  return np.float32((gates*u)[:,None]*np.column_stack(np.broadcast_arrays(dx,dy,dz)))
 m=patch(3,25,-72,8.1)*sat((1.-Y)/10.)
 rim=patch(12,17,-72,6.1)*sat((3.-Y)/11.)
 corner=patch(23,10,-71,9.)
 upper=patch(5,24,-67,7.1)
 lower=patch(10,21,-77,8.9)
 Cupid=patch(6.,11.,-63.,9.)*sat((-Y+6.)/13.)
 # The lower jaw already follows the hinge. Compress the inner seam with a soft
 # transition through the lip corner rather than pinning the mandible to it.
 low=sat(w[:,20]/185.)
 contact=field(-.56*S*corner,.87*upper+.49*lower-1.81*rim,
                (1.61*low-.51)*(m+.17*rim)-.79*corner+.32*lower)
 side=.812+S*{134:.123,135:-.165,136:-.113,137:.087,138:.126}[k]
 roll=field(-S*(2.68*corner+1.51*rim)*side,-2.35*m-1.67*Cupid-1.3*corner,1.32*upper+.19*lower+.26*corner)
 chin=patch(17.,24.,-88.,14.)
 groove=patch(26.-.48*(Z+57.),4.7,-59,16.)
 spread=field((3.53*corner+.88*rim+.57*chin)*S*side,
              2.311*corner-.726*Cupid+1.24*groove-.47*m,1.89*corner+1.47*Cupid+.64*upper-.43*lower)
 brow=patch(33.,23.,17.+.123*(X0-26),12.3)
 mid=patch(11,12,11.5,14)
 lid=patch(32.,19.,-11.+.074*(X0-32.),6.3)
 cheek=patch(41,21,-31,22)
 crease=patch(41,17,-16.2+.17*(X0-41),3.7)
 cheekbone=patch(44,24,-53,21)
 angle=patch(52,6.5,-.9,8.)
 dark=patch(35.,19.,-7.,5.4)
 temple=patch(54,14,-6.,16.)
 nasal=patch(14,9,-42,10)
 # Move the outer cheek a frame before the corner. The fold deepens as the
 # cheek presses against the small pad below the eye.
 grin=field((-.88*crease+1.84*corner-.54*groove+1.43*nasal+1.36*cheekbone)*S*side,
            side*(1.71*groove-3.54*cheek+1.01*crease-.54*lower+1.44*corner+.85*angle),
            side*(3.42*corner+.78*upper+4.07*cheek+1.26*lid+2.31*cheekbone+.63*nasal-.59*angle))
 rise=field(S*(.33*brow-.17*mid),-.66*brow-.25*mid, (4.19*brow+1.87*mid)*side)
 # The albedo maps differ in the moving crease and where blood returns to the
 # surface of the cheek. They pass into the skin shader as vector primvars.
 hollow=patch(48,15,-55,23)
 perioral=patch(17,18,-72,9)
 liprim=patch(4,22,-72.,5.4)
 sub=patch(4,9,-52.6,5.6)
 templefold=patch(55.,10.,-3.2+.341*(X0-54.),2.8)
 forehead=patch(22,31.,31.-.109*X0,3.41)
 a=sat((34.-Y)/25.)*gates
 soft=(.21*groove+.158*crease+.097*brow+.122*templefold+.031*forehead+.065*dark-.021*cheek)
 pale= .082*crease+.075*temple+.176*sub+.07*hollow+.117*groove+.109*dark+.176*liprim+.033*perioral
 d=1.-pale
 pigment=np.float32(np.column_stack((d+.098*liprim+.026*cheek,d-.078*liprim-.059*cheek,d-.012*cheek-.027*nasal))*a[:,None]+1.-a[:,None])
 fold=np.float32(1.-a[:,None]*np.column_stack((soft-.011*corner,soft+.059*cheek+.021*nasal,soft+.04*cheek+.024*nasal)))
 return dict(closure=contact,projection=roll,stretch=spread,cheeks=grin,brow=rise,tint=pigment,contrast=fold)
def prepare(k):
 info=json.loads((P/'silver.json').read_text())[str(k)]
 q=dict(np.load(MODELS/(info['key']+'.npz')))
 trim=dict(np.load(P/('silver%d.npz'%k)))
 arr={}
 for code,d,materials in [('b',q,['skin','brow','hair','hairbase']),('a',trim,['browhair','umberhair','sunhair'])]:
  flags=d.get('mats',d.get('materials'))
  use=np.zeros(len(d['v']),'f')
  for n,m in enumerate(flags):
   if m in materials:use[d['f'][d['mi']==n].ravel()]=1.
  use*=1.-sat((d['w'][:,23]+d['w'][:,24]).astype(float)/255.)
  patch=expression(q,k,d['v'],d['w'],use)
  for name,d0 in patch.items():
   if code=='a' and name in ('tint','contrast'):continue
   arr[code+name]=d0
  print(k,code,'active',int((np.linalg.norm(patch['cheeks'],axis=1)>.00025).sum()),'mean/peak mm',np.round([np.linalg.norm(patch[v],axis=1).max()*1000 for v in list(patch)[:5]],2))
 np.savez_compressed(P/('reply%d.npz'%k),**arr)
if __name__=='__main__':
 for k in selection:prepare(k)
def hand():
 from contactbalcony import info,transform
 _,b,q=info(136)
 v=q['v'].copy();data=np.load(P/'liveliness136.npz')
 v+=data['bodybase']+data['body']*.738+np.load(P/'rail136.npy')
 sel=q['w'][:,16]>5
 loc,rot,f,junk=transform(b,16)
 p=(v[sel]-b.sk[16,0])@rot[f].T+loc[f]
 p[:,0]-=loc[f,0]
 # Reference axes for the resting grip. The thumb adducts across the palm.
 x,y,z=p.T
 thumb=sat((x-.048)/.016)*sat((y+.124)/.022)
 spread=sat((.049-x)/.081)
 fingers=(1.-thumb)*sat((-.059-y)/.041)
 # Bend at two joints along the principal crease. The little finger is
 # several centimetres shorter and begins flexing before the index does.
 def plane(y,z,a,b,w):
  return a+(y-a)*np.cos(w)-(z-b)*np.sin(w),b+(y-a)*np.sin(w)+(z-b)*np.cos(w)
 def flex(scale,roll):
  u=x.copy();v=y.copy();w=z.copy()
  for a,b,amt in [(.144,-.013,.354),(.094,.019,.284)]:
   h=-a+.018*spread
   dr=(h-y)*.837+(b-z)*.469
   r=scale*amt*(.431+.831*spread)*sat((dr+.014)/.028)*(1.-thumb)
   v,w=plane(v,w,h,b,r)
  u-=.127*(x-.009)*sat((-.078-y)/.066)*fingers*scale
  u,w=plane(u,w,.025,.019,-.226*roll*thumb)
  u,v=plane(u,v,.023,-.031,-.201*roll*thumb)
  out=np.zeros_like(q['v'])
  out[sel]=((np.column_stack([u,v,w])-p)@rot[f])*sat(q['w'][sel,16]/255.)[:,None]
  return out
 vals=[flex(.921,0.),flex(-.568,0.),flex(0.,.971)]
 from knucklemotion import relax
 gain=sat(q['w'][:,16].astype('d')/240.)
 original=v.astype('d')
 vals=[np.float32(relax(original,original+h,gain,q['f'],None,steps=92)) for h in vals]
 print('In the air',np.round([np.linalg.norm(v,axis=1).max()*1e3 for v in vals],3))
 np.savez_compressed(P/'hand136.npz',fold=vals[0],unroll=vals[1],oppose=vals[2])
if __name__=='__main__':hand()
