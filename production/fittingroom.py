from pathlib import Path
import bpy,sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
bpy.ops.wm.open_mainfile(filepath=str(base/'scene/SUNRISE.blend'),use_scripts=False,load_ui=False)
sc=bpy.context.scene
import fitted, islanders, sunpeople, hero
print('Start group',len(sc.objects),flush=True)
assert fitted.apply(sc,True)[0]==13
print('Last',len(sc.objects),flush=True)
for f in (1,864,865,927,1071,1129,1251,1439):
 sc.frame_set(f);print(f,len([o for o in sc.objects if o.name.startswith('Sea bathing') and not o.hide_render]),flush=True)
sc.frame_set(1)
if 'later' not in sys.argv:
 assert len(islanders.apply(sc))==71
 hero.apply(sc)
 assert fitted.apply(sc,False)[0]==40
 print('Early group',len(sc.objects),flush=True)
 for f in (1,163,310,360,479,534,592,635,663,672,673,699,864,865,927,1071,1129,1251,1439):
  sc.frame_set(f);print(f,len([o for o in sc.objects if o.name.startswith('Sea bathing') and not o.hide_render]),flush=True)
print('Checks complete',flush=True)
