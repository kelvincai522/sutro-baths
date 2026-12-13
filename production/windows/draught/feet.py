from pathlib import Path
q=Path(__file__).parent
s=(q/'first-station.py').read_text()
def change(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
change("wet=smooth(t,zone,3.316,4.787,.937,.0","wet=smooth(t,zone,4.242,5.734,.996,.0")
change("kelp=smooth(t,zone,3.417,4.098,.694,.0","kelp=smooth(t,zone,4.015,5.215,.746,.0")
change("flakes=smooth(t,zone,3.617,4.466,.0,.927","flakes=smooth(t,zone,4.465,5.353,.0,.886")
change("thin=smooth(t,zone,4.512,5.196,.919,.0","thin=smooth(t,zone,5.459,6.445,.687,.0")
change("scale0=(.935,1.05,.793,.669,1.135)","scale0=(.622,.678,.491,.418,.789)")
change("stain=smooth(t,run,.826,1.387,.0,.82","stain=smooth(t,run,.645,1.287,.0,.938")
change("(.261,.239,.191) if band!=0 else (.204,.181,.149),.177","(.208,.217,.209) if band!=0 else (.119,.127,.128),.263")
change("(.46,.446,.385),frost","(.38,.393,.363),frost")
change("(.45,.479,.511),wet","(.28,.329,.392),wet")
change("tint=rgb(t,'MULTIPLY',base", """# Fissured rough rock appears through the eroded outer facing.
 grit,_,_=maps(t,'rock_boulder_cracked',v,3.66,-2677,-891,False,False)
 soil=rgb(t,'MULTIPLY',base,grit,.527,-1689,-825)
 grit0=rgb(t,'MULTIPLY',soil,(1.693,1.709,1.727),.68,-1252,-941)
 tint=rgb(t,'MULTIPLY',grit0""")
change("uniform(.334,.669)","uniform(.235,.559)")
change("uniform(.464,1.423)","uniform(.315,1.372)")
change("uniform(.102,.189)","uniform(.158,.267)")
change("uniform(-.025,.025)","uniform(-.198,.198)")
change("uniform(-.029,.026)","uniform(-.033,.025)")
change("Z*(z+h*.5-5.821+uniform","Z*(z+h*.5-5.821-.32*tilt+uniform")
change("1.479+Z*","1.47+Z*")
change("h-.012,R.choices","h-.028,R.choices")
change("r.finish(.0171,2)","r.finish(.0365,2)")
change(" def timber_post(point,ground,foot=.126):", """ # Seat each independent post in the surveyed surface, with a
 # stone plinth above its exposed edge and a timber shoe.
 from mathutils.bvhtree import BVHTree
 model=np.load(GROUND/'point_lobos.npz')
 pts=model['v'];x,y,_=pts.T
 use=(x>-54.)&(x<-28.)&(y>91.)&(y<127.)
 tri=model['f'];tri=tri[use[tri].all(1)]
 remap=np.cumsum(use,dtype=np.int32)-1
 tree=BVHTree.FromPolygons(pts[use].tolist(),remap[tri].tolist(),all_triangles=True)
 def surface(x,y,h):
  hit=tree.ray_cast((x,y,24.),(0.,0.,-1.),47.)[0]
  return hit.z if hit else h
 def timber_post(point,ground,foot=.126):""")
change("  h=end.z-ground\n  base=V((point.x-.017,point.y+.035,ground))","""  ground=surface(point.x,point.y,ground)
  h=end.z-ground
  base=V((point.x,point.y,ground-.16))""")
change("   b.box(base+Z*.188,(foot+.165,foot+.167,.471),D.low)","""   b.box(base+Z*.044,(foot+.272,foot+.286,1.041),D.low)
   b.box(base+Z*.504,(foot+.397,foot+.347,.112),D.raw)
   b.box(base+Z*.614,(foot+.081,foot+.086,.113),iron)""")
change("  if h<.19:return", """  if h<.19:return
  log(f'Support at {point.x:.2f} {point.y:.2f}, rock {ground:.2f}, pillar {h:.2f}')""")
change("  for t0,h in posts:","""  for pair in zip(posts,posts[1:]):
   one=start.lerp(end,pair[0][0])
   two=start.lerp(end,pair[1][0])
   for side in (-.628,.628):
    pt=one+m*side
    ns=two+m*side
    z=max(surface(ns.x,ns.y,ns.z-1.7)+.413,ns.z-3.074)
    if ns.z-z>1.24:
     b.beam(pt-.54*Z,V((ns.x,ns.y,z)),.111,.174,D.wet)
     b.beam(ns-.528*Z,pt-Z*max(1.26,min(3.011,pt.z-surface(pt.x,pt.y,pt.z-3.)-.291)),.107,.154,D.sill)
  for t0,h in posts:""")
change("  if rise>0:assert .05","  if rise>0:assert .043")
change(" last=V((-39.511,121.056,16.57))"," last=V((-39.511,121.056,16.734))")
change(" rail(crest+.896*X-.762*Y,crest+.896*X+.877*Y)", """ rail(crest+.896*X-.762*Y,crest+.896*X+.877*Y)
 deck(last,(2.336,1.686))
 rail(last+1.124*X-.774*Y,last+1.124*X+.769*Y)
 rail(last+1.124*X+.769*Y,last-1.036*X+.769*Y)
 rail(last-.996*X+.769*Y,V((-44.669,119.87,16.458)))""")
(q.parent/'sluice.py').write_text(s)
