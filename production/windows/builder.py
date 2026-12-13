from pathlib import Path
from stat import S_IXUSR
root=Path(__file__).resolve().parent.parent
def change(name,target,pairs):
 p=root/name
 x=p.read_text()
 for old,new in pairs:
  assert old in x,old
  x=x.replace(old,new)
 out=root/target;out.write_text(x);out.chmod(p.stat().st_mode)
change('onshore.py','coastline.py',[
 ('REACH.blend','SALT.blend'),
 ('chimney,westers,flipbook,breccia,windglass','chimney,zephyr,flipbook,breccia,windglass,wetstrand,runoff'),
 ('westers.build()','zephyr.build()'),
 (' flipbook.motion(sea[0],drift)',' flipbook.motion(sea[0],drift)\n wetstrand.apply(sc)\n runoff.apply(sc)'),
 (' windglass.check()',' windglass.check()\n wetstrand.check(sc,True)\n runoff.check(sc)'),
 ('   p,q,lens,focus=camera_pose(f)','   wetstrand.compare(sc,f)\n   p,q,lens,focus=camera_pose(f)'),
 ('6 packed simulation','9 packed simulation'),
 ('the small bubbles as\nthey recede, disperse and mix with the next wave. Leave all six\nfields on Non-Color with Channel Packed alpha.','''the small bubbles as
they recede, disperse and mix with the next wave.

Look for The last wave • pocket strand along the foreshore. Two
Shingle fields animate the rush of water over the gravel and carry
the foam back towards the sea. Each cell in this area spans about
six centimetres. Backwash • water draining off the revetment reads
the ninth field, Runback. This records when a breaker hits the wall,
where spray lifts off and where water lingers on the rocks. Leave
all nine fields on Non-Color with Channel Packed alpha.'''),
 ('217,277,287','217,247,251,261,277,287')
])
change('onshoreseal','coastseal',[
 ('onshore','coastline'),('westers,westglow,flipbook','zephyr,westglow,flipbook,wetstrand,baywater,runoff'),
 ('windows/ground/reef/book/full.json','windows/ground/reef/book/full.json windows/{strand/plates/*,surge/Runback.exr,surge/record.json}')
])
