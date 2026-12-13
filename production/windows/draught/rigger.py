from pathlib import Path
p=Path(__file__).resolve().parents[2]
def update(a,b,ops):
 src=p/a;s=src.read_text()
 for old,val in ops:
  assert old in s,old
  s=s.replace(old,val)
 dst=p/b;dst.write_text(s);dst.chmod(src.stat().st_mode)
update('coastline.py','coastair.py',[
 ('SALT.blend','GALE.blend'),('from strath import','from airtrack import'),
 ('drydock','shopfront'),('waterside','timberend'),('wetstrand','clearstrand'),('zephyr','westwind'),
 ('individually. They are kept clear of the camera render.','''individually. They are kept clear of the camera render.

The camera has a small inertial response to gusts coming in
off the ocean. All its transforms and optical changes are baked.
The five western gulls move independently. Select one in the Outliner
to find the wing and body shapes, including recovery at the wrists,
folding at the elbows and local changes of feather angle.'''),
 ('six centimetres. Backwash','''six centimetres. At the toe of an advancing breaker the faster
surface layer spreads ahead, wetting sand between individual stones.

Backwash'''),
 (' assert len(sc.timeline_markers)==len(marks)',''' assert len(sc.timeline_markers)==len(marks)
 gulls=[o for o in sc.objects if o.name.startswith('Western gull • ')]
 assert len(gulls)==5
 for o in gulls:
  assert o.rotation_mode=='YXZ' and o.cycles.use_deform_motion
  assert len(o.data.shape_keys.key_blocks)>20
  assert o.data.shape_keys.animation_data.action and o.animation_data.action
  assert abs(o.scale.x-o.scale.y)<1.e-6 and abs(o.scale.z-o.scale.y)<1.e-6
  assert not o.animation_data.drivers
 for t in bpy.data.materials:
  if t.use_nodes:assert all(l.is_valid for l in t.node_tree.links),t.name'''),
 ('   surf=sea.evaluated_get(dg).data','''   for gull in gulls:
    ob=gull.evaluated_get(dg)
    assert all(np.isfinite(np.array(ob.location)))
    v=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',v.ravel())
    assert np.isfinite(v).all() and .36<np.max(np.ptp(v,axis=0))*gull.scale.x<1.972
   surf=sea.evaluated_get(dg).data'''),
 ('65,104,140','65,86,98,104,110,119,121,140')])
update('coastseal','shipseal',[
 ('coastline','coastair'),('windows/strath.py','windows/{airtrack,plumb}.py'),
 ('drydock,waterside','shopfront,timberend'),('zephyr','flights,westwind'),('wetstrand,baywater','clearstrand,capillary'),
 ('strand/plates/*,surge/Runback.exr','draught/plates/*,draught/runnel.py,surge/Runback.exr')])
update('coastair.py','coastair.py',[
 ('import shopfront,timberend,','import shopfront,timberend,pierfoot,sluice,'),
 (' timberend.build()',' timberend.build()\n pierfoot.apply(sc)'),
 (' runoff.check(sc)',' runoff.check(sc)\n pierfoot.check(sc)\n sluice.check(sc)'),
 ('There is no claim to a particular tide or date.','''The OpenSFHistory negatives wnp71.0441 and wnp71.0902 from around
1910 and 1912 show the shelter above the intake and a timber stair
doubling back across the bluff above the tracks. The treads, railing,
pier supports and masonry are my interpretation. Those views postdate
the years suggested by the clothing and architecture of the baths.
There is no claim to a particular tide or date.''')])
update('shipseal','shipseal',[('{shopfront,timberend,','{shopfront,timberend,pierfoot,sluice,')])
