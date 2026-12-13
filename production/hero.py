"""Near-camera dynamic light and performances under the southern and northern springboards."""
from salon import *
from handles import morph
from reactionpass import arc,pulse,xq
from castdetails import ROLES
# Profiling and time bounds include the exposure on either side.
def held(t,win,x,y):
 a,b,c,d=win
 val=node(t,'ShaderNodeValue',x,y)
 return setvalue(t,val,'Passing close to the camera',np.asarray([1.,a,b,c,d,1440.]),np.asarray([0.,0.,1.,1.,0.,0.]))
def bypass(o,k,slots,window):
 # Use the same falloff for all the small specular, flushing and expression changes.
 import salon
 old=salon.active
 try:
  salon.active=held
  salon.cornea(o,k,slots,window)
  salon.sheen(o,k,slots,window,False)
 finally:salon.active=old
def exertion(k,p):
 f=p.frame
 if k==242:
  # A vertebral turn starts under water. The breath follows when the swimmer clears the crest.
  a=arc(f,550.3,558.6,562.4,569.6)
  rise=arc(f,555.1,559.9,563.1,567.3)
  air=arc(f,557.,560.2,562.73,565.8)
  p.glance(8.73*a,2.16*rise,2.27*a)
  p.eyes(2.96,1.61,.639*a)
  p.jaw(4.7*air+1.21*rise)
  p.blink((549.6-1)/24.,(568.9-1)/24.,squint=.294*pulse(f,554.7,3.72))
 if k==54:
  window=arc(f,276,311,414,440)
  # A final glance down the board, concentration, then a short breath at the takeoff.
  p.eyes(1.81,6.47,.689*window)
  p.glance(1.79*window-3.36*pulse(f,356,7.),-1.77*pulse(f,356,7.)+1.59*pulse(f,390.,9.),.43*window)
  p.jaw(3.34*arc(f,334.1,340.9,344.73,354.8)+2.66*arc(f,377.3,384.8,388.1,394.1))
  p.blink((328.4-1)/24.,(373.-1)/24.,squint=.16*window+.971*arc(f,409.2,415.87,445.3,460.1))
def muscles(k,o,trim):
 a={
   242:dict(t=[(508,0.),(524,.36),(533,.96),(543,.44),(549,.55),(554,.92),(560,.09),(563,.06),(567,.513),(570,.926),(575,0.)],
    i=[(547,0.),(557,.09),(560,.86),(562,.71),(565,.11),(569,0.)],
    L=[(508,0.),(524,.63),(529,.172),(532,.064),(543,.179),(550,.281),(555,.442),(560,.683),(563,.463),(567,.137),(570,.078),(575,0.)],
    R=[(508,0.),(523,.188),(532,.39),(537,.68),(542,.53),(547,.117),(550,.063),(555,.117),(561,.257),(565,.191),(570,.397),(575,0.)]),
   54:dict(t=[(265,0.),(319,.353),(344,.11),(355,.423),(384,.126),(397,.685),(418,.872),(425,.975),(450,.298),(482,.147),(500,0.)],
    i=[(314,0.),(335,.167),(343,.643),(356,.0),(377,0.),(385,.774),(399,0.)],
    L=[(254,0.),(287,.55),(310,.276),(322,.53),(353,.237),(369,.491),(382,.426),(397,.11),(412,.041),(423,.02),(451,.106),(469,.21),(485,.213),(506,0.)],
    R=[(254,0.),(283,.322),(309,.58),(325,.21),(353,.434),(365,.35),(372,.551),(385,.238),(399,.054),(417,.031),(447,.122),(465,.27),(479,.164),(506,0.)])}[k]
 with np.load(P/f'breath{k}.npz') as d:
  for n,key in [('t','Muscle tension'),('i','Intake'),('L','Flexion L'),('R','Flexion R')]:
   for tag,ob in [('p',o),('x',trim)]:
    data=d[tag+n]
    if abs(data).max()<1.e-7:continue
    label=f'{key} • {k} '+('body' if tag=='p' else 'details')
    poses=[(1,0.)]+a[n]+[(1440,0.)]
    morph(ob,data,label,key+' '+str(k),poses)
def apply(sc,selected=(242,54)):
 stats=[]
 for k in selected:
  role,window={54:('Approach',(265,319,474,510)),242:('Overarm',(508,521,568,575)),444:('Swan',(730,759,877,908)),83:('Warm plunge',(940,1027,1219,1250))}[k]
  name,key=ROLES[role][:2] if role!='Overarm' else ('overarm  ·  242','bm05')
  o=sc.objects[name];x=sc.objects[role+' • hair and beads']
  rig=o.parent
  f0,f1,f2,f3=window
  if k in (242,54):
   who=Actor(rig)
   changed=who.perform(k,(f0,f3),exertion)
   who.action.update_tag();rig.update_tag()
   print(role,'acting',changed,flush=True)
   muscles(k,o,x)
  with np.load(ROOT/'geometry'/'people'/(key+'.npz')) as read:slots=list(read['materials'])
  fr,w=values(rig,k,(f0,f1,f3))
  w*=ease((f3-fr)/(f3-f2))[:,None]
  # Hold the lip shapes through the last inhalation.
  if k==242:
   for i,f in enumerate(fr):
    w[i,1]+=w[i,0]*.484*arc(f,557.,559.8,563.,566.)
    w[i,3]+=w[i,0]*.71*arc(f,557.,559.5,563.1,566.)
  bind(k,o,x,fr,w)
  bypass(o,k,slots,window)
  stats.append(k)
  print(role,'portrait',w.min(0).round(3),w.max(0).round(3),flush=True)
 sc.frame_set(1);bpy.context.view_layer.update()
 return stats
