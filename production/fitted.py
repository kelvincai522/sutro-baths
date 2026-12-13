"""Costume, relief and portrait detail timed for the forward end of the pool and the return."""
from wetwool import *
from neardeck import NEAR
import faces,letterpress,hero,salon,onlookers
import sunpeople as s
from contextlib import contextmanager
from reactionpass import arc
import numpy as np,json
pigments.update({
 'bf01':('#332420','#402d22','#5d3b2a','#774e35'),
 'bf02':('#1c1619','#1e1718','#301d1c','#462d26'),
 'bf05':('#18171c','#291f21','#46302c','#543b30'),
 'bf07':('#2c1e19','#38201c','#5b3624','#bc6d3c'),
 'bf09':('#291812','#341c14','#613721','#955d3c'),
 'bf10':('#211613','#361f1a','#643c1d','#8a5628')})
@lru_cache(3)
def reads():
 infos=json.loads((NEAR/'morning.json').read_text())
 return {int(k):v for k,v in {**s.orig,**infos}.items()}
def edit(fc,pts,mode='BEZIER'):
 assert fc.id_data.users<3
 fc.keyframe_points.clear()
 for f,v in sorted(dict(pts).items()):
  q=fc.keyframe_points.insert(float(f),float(v),options={'FAST'})
  q.interpolation=mode
  q.handle_left_type=q.handle_right_type='AUTO_CLAMPED'
 fc.update();fc.id_data.update_tag()
def curve(t,name):
 if t.animation_data.action.users>1:t.animation_data.action=t.animation_data.action.copy()
 return next(fc for fc in t.animation_data.action.fcurves if name in fc.data_path)
def limits(k,late):
 a,b,c,d=(s.last if late else s.early)[k]
 return [(1.,0.),(a,0.),(b,1.),(c,1.),(d,0.)] if late else [(1.,1.),(c,1.),(d,0.),(1440.,0.)]
def garment(o,k,marks):
 for label in ('Body and cloth • ','Detail fit • '):
  t=bpy.data.node_groups[label+str(k)]
  edit(curve(t,'nodes['),marks)
def cloth(o,k,slots,marks):
 for label in ('cloth','logo'):
  if label not in slots:continue
  m=o.material_slots[slots.index(label)].material
  t=m.node_tree
  if not t.animation_data:continue
  n=next((n for n in t.nodes if n.type=='VALUE' and n.label=='In focus beyond the waterline'),None)
  if n is None:continue
  edit(curve(t,n.outputs[0].path_from_id('default_value')),marks)
def show(ob,dates):
 for fc in ob.animation_data.action.fcurves:edit(fc,dates,'CONSTANT')
def formula(o,slots,marks):
 t=o.material_slots[slots.index('skin')].material.node_tree
 live=next(n for n in t.nodes if n.type=='MIX_SHADER')
 edit(curve(t,live.inputs[0].path_from_id('default_value')),marks)
def tailor(sc,k,late):
 rec=reads()[k];key=rec['key'];o=sc.objects[rec['name']]
 win=(s.last if late else s.early)[k]
 a,b,c,d=win
 slots=list(np.load(s.G/'people'/(key+'.npz'))['materials'])
 label='Sea bathing • '+str(k)
 print('Dress',k,o.name,slots.index('skin'),key,flush=True)
 prepare(o,rec,k)
 air=k not in s.iswater and k!=451
 complexion(o,label,slots.index('skin'),(max(a,2.),b,c,d),.205 if air else .301,air)
 wool(o,label,slots,key[:2]=='bm',k)
 if 'logo' in slots:
  logos=o.material_slots[slots.index('logo')]
  back=o.material_slots[slots.index('cloth')].material
  typ=next(x for x in logos.material.node_tree.nodes if x.type=='TEX_IMAGE' and x.extension=='CLIP').image
  logos.material=letterpress.letter(back,typ)
 mats=[dressing(key,m) for m in rec['mats']]
 x=linkup(o,label,rec['file'],mats,range(len(mats)))
 assert len(x.data.vertices)==rec['verts'] and len(x.data.polygons)==rec['tris']
 pattern(x,k,True)
 marks=limits(k,late)
 formula(o,slots,marks);garment(o,k,marks);cloth(o,k,slots,marks)
 x['Detail']='Facial hair, brow contour and drops of water matched to the performer’s movement.'
 if k in (479,480,481,484,515,516,532,533,540,541,542,346,605,628,629):x.visible_shadow=True
 switch(x,int(a) if late else 2,int(d))
 if not late:show(x,[(1,0.),(d,0.),(d+1,1.),(1440.,1.)])
 return x
def portrait(sc,k,late=False):
 if 'Portrait modeling • '+str(k) in bpy.data.node_groups:return False
 rec=reads()[k];q=np.load(s.G/'people'/(rec['key']+'.npz'))
 o=sc.objects[rec['name']];x=sc.objects['Sea bathing • '+str(k)]
 slots=list(q['materials'])
 if late:
  a,b,c,d=s.last[k];d=min(d,1439);c=min(c,d-1)
 elif k in s.early:
  a,b,c,d=s.early[k];a=2;b=4
 elif k in [443,445,545,546,547,548,549,550]:
  a,b,c,d=240,311,618,655
 elif k in [241]:
  a,b,c,d=425,520,637,668
 else:a,b,c,d=2,17,435,531
 window=(a,b,c,d)
 fr,w=salon.values(o.parent,k,(int(a),int(b),int(d)))
 w*=salon.ease((d-fr)/(d-c))[:,None]
 salon.bind(k,o,x,fr,w)
 hero.bypass(o,k,slots,window)
 # Age-specific variations at the mouth and eye sockets follow the matching eyelids and brow hairs.
 for j,h in enumerate([o,x]):
  delta,mel=faces.sculpture(q,k,faces.xyz(h.data))
  faces.set_array(h,'Person '+str(k),delta*.84)
  if not j:faces.set_array(h,'Mantle '+str(k),mel,True)
 return True
def extend(sc,k):
 # Keep the same trim on bathers seen on both passes. Early close detail finishes while they are out of view.
 rec=reads()[k];o=sc.objects[rec['name']];x=sc.objects['Sea bathing • '+str(k)]
 slots=list(np.load(s.G/'people'/(rec['key']+'.npz'))['materials'])
 if k in s.last:win=s.last[k]
 elif k in passes:win=passes[k]
 else:win=lineup[k]
 a,b,c,d=win
 if a>=880:
  fade=583 if k in range(539,545) else 497
  marks=[(1.,1.),(fade-56,1.),(fade,0.),(a,0.),(b,1.),(c,1.),(d,0.)]
  appear=[(1,0.),(fade,0.),(fade+1,1.),(a-1,1.),(a,0.)]
  if d<1440:appear.extend([(d,0.),(d+1,1.)])
  garment(o,k,marks);cloth(o,k,slots,marks)
 else:
  marks=[(1.,1.),(c,1.),(d,0.)]
  appear=[(1,0.),(d,0.),(d+1,1.)]
  # The fit and cloth in the later images are already in use.
  garment(o,k,[(1.,1.),(1440.,1.)]);cloth(o,k,slots,[(1.,1.),(1440.,1.)])
 formula(o,slots,marks)
 show(x,appear)
 return True
@contextmanager
def limit_cue(begin,end):
 base=onlookers.add_weight
 def func(t,fr,x,y,tag='Passing through the light'):
  ptr=base(t,fr,x,y,tag)
  st=curve(t,ptr.path_from_id('default_value'))
  marks=[(1.,1.)] if begin<=1 else [(1,0.),(begin,0.),(fr[1],1.)]
  if end<=1440:marks.extend([(end-46,1.),(end,0.),(1440,0.)])
  else:marks.extend([(1440,1.)])
  edit(st,marks)
  return ptr
 onlookers.add_weight=func
 try:yield
 finally:onlookers.add_weight=base
def shade(sc,late):
 onlookers.company().update(s.roster)
 tone={479:(1.011,.933,.76),480:(.917,.86,.819),481:(1.025,1.044,.974),484:(.753,.69,.599),486:(.937,.969,1.019),514:(1.033,1.066,1.011),515:(.846,.796,.682),516:(1.091,1.041,.992),517:(.885,.913,.956),529:(1.013,.934,.826),531:(.833,.767,.746),532:(.939,.924,.888),533:(1.041,1.064,1.015),536:(.808,.753,.686),545:(.921,.96,.971),546:(.831,.765,.731),547:(1.14,1.16,1.147),548:(.851,.777,.684),549:(1.09,1.123,1.138),445:(.756,.737,.688),443:(.933,.944,.943),225:(1.02,1.019,1.016),241:(.815,.777,.723)}
 west={540:(.919,.856,.812),541:(.992,.991,.988),542:(.839,.768,.696),543:(1.058,1.017,.924),344:(.95,.876,.826),345:(.753,.746,.691),346:(1.1,1.09,1.07),628:(1.1,1.043,.94),629:(.887,.847,.801),605:(.787,.677,.613),609:(.882,.847,.756),614:(.92,.819,.765)}
 dye={479:(.799,.94,.922),480:(1.21,1.48,1.51),481:(1.38,.857,.772),484:(.848,.946,1.235),514:(1.53,1.167,1.054),515:(.675,.811,.891),516:(.916,1.24,.94),531:(1.24,.89,.832),532:(.818,.839,.952),533:(.83,.91,.943),536:(1.041,.866,.683),546:(1.23,1.31,1.344),547:(1.389,.952,.882),548:(.645,.856,.947),445:(.862,1.089,1.116),443:(1.067,.997,.848),540:(1.233,.963,.864),541:(.89,1.14,1.281),542:(1.369,1.016,.997),543:(.853,.885,.902),346:(1.367,1.339,1.372),345:(1.144,1.017,.908),628:(.705,.81,.847)}
 for k,tint in (west if late else tone).items():
  begin=(874 if k in [628,629] else 980) if late else 1
  before=1443 if late else (666 if k in [241,443,445,545,546,547,548,549] else 513)
  with limit_cue(begin,before):
   o=sc.objects[s.roster[k]['name']]
   onlookers.skin(o,k,(begin+1,begin+44),tint,.94)
   if k in dye:onlookers.dyes(o,k,(begin+1,begin+44),dye[k],.69+.151*(k%3))
def apply(sc,late=True):
 members=s.last if late else s.early
 new=[tailor(sc,k,late) for k in members]
 if not late:
  for k in sorted(s.secondary):extend(sc,k)
 portrait_count=sum(portrait(sc,k,late) for k in sorted(s.last if late else s.firstface))
 shade(sc,late)
 sc.frame_set(1);bpy.context.view_layer.update()
 print('New performers in close detail',len(new),'portraits',portrait_count,flush=True)
 return len(new),portrait_count
