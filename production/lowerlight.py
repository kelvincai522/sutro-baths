"""Thin shadow lines in the painted pine lining behind the head of the board."""
from onlookers import *
from splash import axes
def northwall(sc,early=False):
 m=bpy.data.materials['03 · Sage wall boards']
 t=m.node_tree
 b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
 pos=node(t,'ShaderNodeNewGeometry',-1700,2640).outputs['Position']
 u,v,z=axes(t,pos,-1422,2558)
 high=calc(t,'GREATER_THAN',v,83.916,x=-1096,y=2783)
 gate=add_weight(t,(722,770),-1076,3007,'Pine boards')
 if early:
  for fr,v0 in [(1,1.),(448,1.),(512,0.)]:
   gate.default_value=v0;gate.keyframe_insert(data_path='default_value',frame=fr,group='Pine boards')
 weight=calc(t,'MULTIPLY',high,gate,x=-764,y=2788)
 # A damp course along the top and bottom of the wood. Striations follow the cut.
 grain=noise(t,vec(t,'MULTIPLY',pos,(.146,.192,6.15),-1112,2435),9.537,2.13,.594,-883,2381)
 long=noise(t,vec(t,'MULTIPLY',pos,(2.49,1.,.224),-1110,1937),4.18,3.21,.577,-837,1922)
 width=calc(t,'MULTIPLY_ADD',long,.043,-.023,x=-502,y=2039)
 course=calc(t,'MULTIPLY_ADD',z,6.59,width,x=-252,y=2329)
 mark=calc(t,'FRACT',course,x=-31,y=2291)
 index=calc(t,'FLOOR',course,x=-56,y=2536)
 hue=calc(t,'FRACT',calc(t,'MULTIPLY',index,.37491,x=180,y=2555),x=428,y=2567)
 age=calc(t,'MULTIPLY_ADD',hue,.117,.948,x=655,y=2579)
 dry=calc(t,'MULTIPLY_ADD',grain,.368,.813,x=-571,y=2391)
 plank=calc(t,'MULTIPLY',dry,age,x=873,y=2437)
 bevel=ramp(t,mark,[(0.,.51),(.012,.596),(.036,.723),(.073,1.041),(.19,1.012),(.86,1.),(.966,1.07),(.994,.819),(1.,.531)],193,2187,'EASE')
 graincol=rgb(t,'MULTIPLY',plank,bevel,1.,1022,2219)
 rim=calc(t,'FRACT',calc(t,'MULTIPLY_ADD',z,1./1.46,-.14/1.46,x=54,y=1748),x=281,y=1734)
 near=ramp(t,rim,[(0.,.87),(.049,.876),(.087,.952),(.165,1.),(.743,1.),(.922,.944),(.97,.844),(1.,.83)],539,1826,'EASE')
 spill=ramp(t,long,[(.14,(.83,.792,.719)),(.34,(.931,.904,.853)),(.51,(1.01,1.018,1.)),(.78,(1.021,1.039,1.093))],-280,1827,'B_SPLINE')
 side=rgb(t,'MULTIPLY',spill,near,1.,929,1834)
 worn=rgb(t,'MULTIPLY',graincol,side,1.,1277,2051)
 color=rgb(t,'MULTIPLY',current(b.inputs['Base Color']),worn,weight,1617,1111)
 old=current(b.inputs['Normal'])
 power=calc(t,'MULTIPLY',weight,.531,x=1308,y=561)
 n=bump(t,bevel,.0035,power,1593,513,old)
 connect(t,b,'Base Color',color);connect(t,b,'Normal',n)
 b.location.x=1972
 next(o for o in t.nodes if o.type=='OUTPUT_MATERIAL').location.x=2473
 t.animation_data.action.name='Timber • course shadows'
 return 1
