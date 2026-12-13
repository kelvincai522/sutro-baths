from pathlib import Path
base=Path(__file__).resolve().parent
exec((base/'joinery.py').read_text())
f=base.parent/'shopfront.py'
s=f.read_text()
s=s[:s.index(' for i,((x0,y0),(x1,y1)) in enumerate(zip(pts,pts[1:])):')]+''' import sluice
 sluice.masonry(b,q,D,pts)
 sluice.stairs(D)
 sluice.stand(D)
'''+s[s.index(' b.finish(.006,1);q.finish(.016,1)'):]
f.write_text(s)
