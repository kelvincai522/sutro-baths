from pathlib import Path
base=Path('bay.py').read_text()
t=base.replace('BAY.blend','LANTERN.blend').replace('GLINT.blend','BAY.blend')
init="""early=True
import morningstage,trail,windline,entry443b,spindrift
if not check:
 morningstage.apply(sc)
 note=next(q for q in bpy.data.texts if q.name.startswith('READ ME'))
 note.write('''

ON THE WAY IN

The opening and closing views through the west glass are continuous
views of the same sea, with low swell and the irregular shadows of
the rocks. Two gulls pass the western windows early in the shot.

For the first dive, look at Approach • water cast off at takeoff
and the layers of spray that surround the swimmer. On the way back
up, a swimmer briefly turns to draw breath through the broken film
of water. The passing shoulders, hands and kicks travel with their
own bow waves. More detailed surface data is stored on Seawater •
capillary ripples and gravity waves.

Under the flying rings, water rises independently around each foot,
breaks outward, then closes over the head. The short waves on this
patch have been matched to the measured descent of the swimmer.
At 24 frames per second, step through frames 604 to 638.

These views are a reconstruction. The time, crowd, sea and social
exchanges are an interpretation of the evidence. See the companion
guide for the sources, visual decisions and limits of the work.
''')
 sc.frame_set(1);bpy.context.view_layer.update()
pool=sc.objects[trail.WATER]
assert trail.LAYER in pool.modifiers
assert entry443b.MOTION in pool.modifiers
assert spindrift.WET in bpy.data.materials
assert trail.INDEX in pool.data.attributes
for nm in [entry443b.MOTION,trail.LAYER]:
 assert all(l.is_valid for l in pool.modifiers[nm].node_group.links)
assert all(('Portrait modeling • '+str(k)) in bpy.data.node_groups for k in sun.firstface)
for k in (54,242,479,481,445,531,543):
 assert 'Jersey • gathering '+str(k) in bpy.data.node_groups
first_dive=sc.objects['Approach • water cast off at takeoff']
assert len(first_dive.data.shape_keys.key_blocks)==49
assert len(first_dive.data.vertices)==6500
print('Confirmed early strokes, portraits, towels and impact',flush=True)
"""
t=t[:t.index('early=False')]+init+t[t.index('assert unfurl.VIS'):]
t=t.replace('len(sc.objects)==2620','len(sc.objects)==2661').replace('len(bpy.data.objects)==2744','len(bpy.data.objects)==2785')
t=t.replace("ward['bead']=sc.objects[sills.booth],(725,1443)","ward['bead']=sc.objects[sills.booth],((1,449),(725,1443))\nward['first dive']=first_dive,(386,434)")
t=t.replace("ward['gull'+str(i)]=o,(a,b)","ward['gull'+str(i)]=o,((a,b),windline.interval(i)) if i<2 else (a,b)")
t=t.replace("for f in [1,232","for f in [1,46,67,180,232")
t=t.replace("336,414","336,350,351,386,404,414")
t=t.replace("432,433,450","432,433,434,435,449,450")
t=t.replace("604,605,663,664,720","604,605,610,614,615,620,629,640,647,663,664,672,673,720")
t=t.replace(" sc.frame_set(f)\n v=ref[f-1]",""" sc.frame_set(f)
 assert sc.objects['Pacific • ocean swell breaking toward shore'].hide_render==(474<f<1041)
 v=ref[f-1]""")
t=t.replace("assert len(sc.timeline_markers)==11", "assert len(sc.timeline_markers)==11")
Path('lantern.py').write_text(t)
