from pathlib import Path
base=Path('sunrise.py').read_text()
t=base.replace('SUNRISE.blend','GLINT.blend').replace('PEARL.blend','SUNRISE.blend')
t=t[:t.index('if not check:\n import hero')]+"""if not check:
 import damask
 assert damask.apply(sc)==10
 sc.frame_set(1);bpy.context.view_layer.update()
for k in (556,557,558,559,560,444,581,582,583,584):
 g=bpy.data.node_groups['Jersey • gathering '+str(k)]
 c=g.animation_data.action.fcurves[0]
 assert c.evaluate(721)==0. and c.evaluate(767)==1.
 print('Swan dive',k,'tension',flush=True)
"""+t[t.index('import releasewater,sills'):]
Path('glint.py').write_text(t)
p=Path('photoplay7.py').read_text()
p=p.replace('and-sunrise','and-glint').replace('render-stage5','render-stage6').replace("==1 and 'scene/PEARL","==2 and 'scene/SUNRISE").replace("logs/sunrise-proof","logs/glint-proof")
p=p.replace("sha256sum --check logs/sunrise.sha256 || exit 1","sha256sum --check logs/glint.sha256 || exit 1").replace("set -- file scene/SUNRISE.blend","set -- file scene/GLINT.blend")
p=p.replace("Three slide exits, dives, platform and clock exchanges, cloth, joint and casing details.","Individual reactions to the dive and directional folds on damp jerseys.")
p=p.replace("'pearl','sunrise'","'pearl','sunrise','glint'").replace("expected='SUNRISE'","expected='GLINT'").replace("('SEAFOAM','SUNRISE')","('SEAFOAM','GLINT')").replace("'logs/sunrise.sha256']","'logs/glint.sha256']")
Path('routeglint.py').write_text(p)
