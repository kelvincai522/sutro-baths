from pathlib import Path
from textwrap import dedent
p=Path
t=p('glint.py').read_text().replace('GLINT.blend','BAY.blend').replace('SUNRISE.blend','GLINT.blend')
setup="""import unfurl,sunpeople as sun
from fitted import reads
early=False
if not check:
 import fitted,lastwalk,copper,topcoat,slidecoat
 assert unfurl.apply(sc)==21
 print('The rails',copper.apply(sc),flush=True)
 print('Topcoats',topcoat.apply(sc),flush=True)
 print('Laced discharge',slidecoat.apply(sc),flush=True)
 assert fitted.apply(sc,True)==(13,13)
 assert lastwalk.apply(sc)==36
 note=next(q for q in bpy.data.texts if q.name.startswith('READ ME'))
 note.write('''

ALONG THE RAILS

Two pairs of bathers follow the next riders on the slides. Look for
a glance across the wet rail, then a hand indicating the landing.
Some of the rental towels have been taken away. On the others,
the wet cotton hangs low over the pipe, pinched across its crown.

The gallery conversation and the suits worn by the men are
designed to work together at this distance. The jackets move with
the shoulder and the sleeve.
''')
 sc.frame_set(1);bpy.context.view_layer.update()
assert unfurl.VIS in sc.objects[unfurl.TOWELS].modifiers
assert unfurl.DAMP in sc.objects[unfurl.TOWELS].data.attributes
assert unfurl.BUNCH in sc.objects[unfurl.TOWELS].data.shape_keys.key_blocks
for v in (610,611,620,621,345,346,540,541,542,543):
 assert 'Jersey • gathering '+str(v) in bpy.data.node_groups
"""
t=t[:t.index('if not check:\n import damask')]+setup+t[t.index('for k in (556,557,558,559'):]
t=t.replace('len(sc.objects)==2607','len(sc.objects)==2620').replace('len(bpy.data.objects)==2731','len(bpy.data.objects)==2744')
a=t.index("rec={**json.loads((NEAR/'extras.json')")
b=t.index('grasp=bpy.data.node_groups')
v="""rec=reads()
assert len(rec)==105
many={**passes,**lineup,**sun.last}
if early:many.update(sun.early)
assert len(many)==(105 if early else 65)
def second(k,a,b,c,d):
 if k in sun.early:return ((1,int(d)),)
 hot=() if not early or k not in sun.secondary else ((1,583 if k in range(539,545) else 497),) if a>=880 else ((1,int(d)),)
 m=(int(a),int(d) if d<1420 else 1443)
 return (*hot,m)
for k,(a,b,c,d4) in many.items():
 d=rec[k]
 actor=bpy.data.objects[d['name']]
 ob=bpy.data.objects['Sea bathing • '+str(k)]
 assert ob.parent==actor.parent==next(m for m in ob.modifiers if m.type=='ARMATURE').object
 assert len(ob.vertex_groups)==len(actor.vertex_groups)==25
 assert len(ob.data.vertices)==d['verts'] and len(ob.data.polygons)==d['tris']
 assert all(ob.name in s.objects for s in bpy.data.scenes)
 slot=list(np.load(root/'geometry'/'people'/(d['key']+'.npz'))['materials']).index('skin')
 m=actor.material_slots[slot].material.node_tree
 mix=next(n for n in m.nodes if n.type=='MIX_SHADER')
 fc=m.animation_data.action.fcurves.find(mix.inputs[0].path_from_id('default_value'))
 w=np.array([fc.evaluate(f) for f in range(1,1441)])
 win=second(k,a,b,c,d4)
 if early and k in sun.secondary and a>=880:
  fade=win[0][1]
  assert w[:fade-56].min()>.99999 and w[fade-1:a].max()<.0001,('fade',k,a,fade)
 elif early and (k in sun.secondary or k in sun.early):
  assert w[0]>.99999,('first',k,a)
 else:assert w[:int(a)].max()<.0001,('late',k,a,w[:int(a)].max())
 assert w[int(b)-1:int(c)].min()>.99999,(k,b,c)
 if d4<=1440:assert w[int(d4)-1:].max()<.0001,(k,d4)
 assert str(k) not in ward
 for fc in ob.animation_data.action.fcurves:
  if fc.data_path in ('hide_render','hide_viewport'):
   assert all((fc.evaluate(f)>.5)==(not any(x<=f<=y for x,y in win)) for f in range(1,1441)),(k,fc.data_path,win)
 ward[str(k)]=ob,win
for k in sun.last:assert 'Portrait modeling • '+str(k) in bpy.data.node_groups
"""
t=t[:a]+v+t[b:]
t=t.replace("print('Checked 52 rig pairs,", "print('Checked',len(many),'rig pairs,")
t=t.replace(" for ob,(start,finish) in ward.values():\n  assert ob.hide_viewport==ob.hide_render==(not start<=f<=finish)",''' for name,(ob,span) in ward.items():
  slots=span if isinstance(span[0],tuple) else (span,)
  assert ob.hide_viewport==ob.hide_render==(not any(start<=f<=finish for start,finish in slots)),(name,f,slots,ob.hide_render)''')
p('bay.py').write_text(t)
u=p('routeglint.py').read_text().replace('render-and-glint','render-and-bay').replace('stage6','stage7')
u=u.replace("==2 and 'scene/SUNRISE","==3 and 'scene/GLINT").replace("Checked 2607 objects","Checked 2620 objects").replace('logs/glint-proof','logs/bay-proof')
u=u.replace("sha256sum --check logs/glint.sha256 || exit 1","sha256sum --check logs/bay.sha256 || exit 1").replace("set -- file scene/GLINT.blend","set -- file scene/BAY.blend")
u=u.replace("Individual reactions to the dive and directional folds on damp jerseys.","Later conversations, drapery, fabric and surface detail.").replace('-ge 721','-ge 865')
u=u.replace("'sunrise','glint'","'sunrise','glint','bay'").replace("expected='GLINT'","expected='BAY' if name=='UHD' and start>=865 else 'GLINT'").replace("('SEAFOAM','GLINT')","('SEAFOAM','GLINT','BAY')").replace("'logs/glint.sha256']","'logs/bay.sha256']").replace("'start 721 '","'start 865 '").replace('starting at 721','starting at 865')
p('routebay.py').write_text(u)
