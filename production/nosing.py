"""Exposed joints on the northern gallery, where the painted timbers cross the jambs.
Darken the rocker behind the high springboard and the patches of wet and dry wool."""
from onlookers import *
from faces import xyz,set_array,sculpture,profiles,tints
from castdetails import ROLES
def joints(b,r):
 # Notched tab and through bolts at intersections of the braces and verticals.
 m=bpy.data.materials;cream=m['01 · Oyster shell | roof enamel']
 iron=m['01 · Column flanges'];cap=m['01 · Hammered heads']
 enamel=m['03 · Sage wall boards'];old=m['04 · Ochre balusters']
 for i in range(1,12):
  x=i*1.95
  for n in range(3,9):
   z=.14+n*1.46
   b.box((x,83.822,z),(.14,.021,.237),cream)
   for sign in (-1.,1.):
    b.box((x+sign*.119,83.878,z),(.084,.022,.076),cream)
    b.barrel((x,83.814,z+.0777*sign),(x,83.802,z+.0777*sign),.0187,old,11,r2=.0165)
    b.barrel((x,83.805,z+.0777*sign),(x,83.795,z+.0777*sign),.0124,cap,6,s=False)
    b.barrel((x+sign*.126,83.871,z),(x+sign*.126,83.858,z),.0129,iron,8)
    # narrow line on the outside of each strip, to break the vertical highlight
    b.barrel((x+sign*.072,83.83,z+.101),(x+sign*.072,83.83,z+1.356),.0076,cream,7)
  for dx in [.382,.76,1.15,1.531]:
   for j in range(34,68):
    z=j/6.59+.013
    if abs((z-.14)/1.46-round((z-.14)/1.46))<.046:continue
    x0=x+dx+r.uniform(-.007,.009);z+=r.uniform(.0005,.0047)
    b.barrel((x0,83.995,z),(x0,83.992,z),r.uniform(.0034,.0057),iron if r.random()>.323 else enamel,6)
def cheeks(sc):
 profiles.update({
  581:(.56,.285,-.173,.214,-.467,.172,.514,.426,-.046),
  582:(.824,.57,.782,-.421,.25,.382,.131,.67,.745),
  583:(-.24,-.621,.54,.603,.358,.697,-.027,.582,-.883),
  584:(.143,.486,-.139,-.329,-.398,-.725,.347,.88,-.698),
  444:(.41,-.24,.341,.29,-.315,.307,-.065,.373,.053),
   83:(-.514,.056,.614,-.027,-.868,.311,.138,.47,.224)})
 tints.update({
  581:(.916,.885,.852),582:(.979,.867,.804),583:(.727,.672,.639),584:(.967,.954,.926),
  444:(.974,.958,.941),83:(.938,.942,.923),558:(.91,.889,.874),556:(.931,.918,.89),560:(.932,.915,.904)})
 batch=tuple(range(556,561))+tuple(range(579,585))+(444,83)
 for k in batch:
  if k in (444,83):
   role='Swan' if k==444 else 'Warm plunge'
   name,key=ROLES[role][:2]
   owner=sc.objects[name];extra=sc.objects[role+' • hair and beads']
  else:
   owner=actor(sc,k);key=company()[k]['key'];extra=sc.objects['Sea bathing • '+str(k)]
  q=np.load(ROOT/'geometry'/'people'/(key+'.npz'))
  for ix,o in enumerate([owner,extra]):
   delta,pigment=sculpture(q,k,xyz(o.data))
   delta*=.874 if k in (444,83) else 1.016
   set_array(o,'Person '+str(k),delta)
   if not ix:set_array(o,'Mantle '+str(k),pigment,True)
  if k in (444,83):continue
  tags=list(q['materials'])
  for tag in ('cloth','logo'):
   if tag not in tags:continue
   old=owner.material_slots[tags.index(tag)]
   assert old.link=='OBJECT'
   m=old.material
   if m.users!=1:
    m=m.copy();m.name='Bathing cloth • '+str(k)+' '+tag;old.material=m
   t=m.node_tree
   # Less uniform polish on the sun side. Soft highlights from the wool stay visible.
   for b in [q for q in t.nodes if q.type=='BSDF_PRINCIPLED']:
    x,y=b.location
    w=add_weight(t,(731,768),x-1123,y-1436,'Wet cotton')
    k0=calc(t,'MULTIPLY_ADD',w,-.71,1.,x=x-889,y=y-1453)
    old=current(b.inputs['Coat Weight'])
    connect(t,b,'Coat Weight',calc(t,'MULTIPLY',k0,old,x=x-461,y=y-1400))
    old=current(b.inputs['Specular IOR Level'])
    k1=calc(t,'MULTIPLY_ADD',w,-.201,1.,x=x-690,y=y-1784)
    connect(t,b,'Specular IOR Level',calc(t,'MULTIPLY',k1,old,x=x-418,y=y-1747))
 sc.frame_set(1);bpy.context.view_layer.update()
 return len(batch)
