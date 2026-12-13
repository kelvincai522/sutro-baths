from pathlib import Path
def update(name,changes):
 path=Path(__file__).parent/(name+'.py')
 old=path.with_name(name+'-Plage.py')
 if not old.exists():old.write_text(path.read_text())
 src=old.read_text()
 for a,b in changes:
  assert a in src,(name,a)
  src=src.replace(a,b)
 path.write_text(src)
update('talus',[('(9,(-.26,1.,.53)', '(7,(.268,.74,-1.624),(.94,1.04,.85)),(9,(-.26,1.,.53)')])
update('outcrop',[("if key=='breaks':","if key in ('breaks','laid'):"),(" instance_field('worn',",""" instance_field('skerries','North of the point • the offshore blocks',COAST)
 instance_field('worn',""")])
update('boil',[
 (' v,n=geom(t)\n d=', ''' v,n=geom(t)
 # A few metres of white water over the offshore shelf. Beyond the
 # survey grid the gravity-wave field has progressively fewer samples.
 # Short occluded crests in this narrow patch carry the contact line.
 pos=vec(t,'SUBTRACT',v,(-98.645,328.8,1.1),-3628,4377)
 shoal=vec(t,'MULTIPLY',pos,(.0587,.051,.116),-3295,4163)
 offset=vec(t,'LENGTH',shoal,(0.,0.,0.),-3018,4342)
 d='''),
 (' # Residual aeration on the ebb', ''' # Whiten the band around both outcrops as the crests go by.
 shelf=calc(t,'MULTIPLY_ADD',wide,.531,offset,x=-2562,y=4543)
 line0=smooth(t,shelf,1.006,1.645,1.,.0,-2273,4621)
 touch=smooth(t,shelf,.664,1.283,1.,.0,-2252,4303)
 rip0=calc(t,'MULTIPLY_ADD',swirl,.42,.084,x=-1690,y=4003)
 white0=calc(t,'MULTIPLY_ADD',line0,rip0,touch,x=-1401,y=4549)
 film=calc(t,'MAXIMUM',white0,film,x=-1002,y=4557)
 f0=calc(t,'ADD',f0,white0,x=-699,y=4516)
 # Residual aeration on the ebb'''),
 ('finger,-.012,.073','finger,.009,.108'),
 ('filmedge=smooth(t,finger,.035,.248,.623','filmedge=smooth(t,finger,.081,.279,.761'),
 ('sandrip,.284,-.145','sandrip,.427,-.247'),
 ('tiny,.134,-.063','tiny,.229,-.084'),
 ('bias,.616,column','bias,.796,column'),
 ('through,.819','through,.874')
 ])
update('drydock',[(' p=bsdf(t,mix0,reflect,met,normal=height,coat=.04)',''' if name.startswith(('White lead','Distemper','Lead and zinc','Pipe and bracket','Fluted tile','Weathered iron')):
  # Run marks concentrate below the eaves and on the bottom of the
  # stiles. A lower strip just above the walk collects the spray.
  st0=vec(t,'MULTIPLY',v,(3.648,6.133,.229),-2637,1995)
  runs=noise(t,st0,1.23,3.667,.714,-2211,2091)
  seep=noise(t,v,.298,4.15,.718,-2240,1537)
  pos=split(t,v,-2825,3042)[2]
  d=calc(t,'SUBTRACT',pos,6.119,x=-2478,y=3069)
  head=calc(t,'FLOORED_MODULO',d,2.64,x=-2214,y=3032)
  stain=smooth(t,head,.046,.694,.643,.036,-1832,3215)
  bottom=smooth(t,pos,6.043,7.911,.82,.015,-1857,2848)
  hip=smooth(t,pos,15.182,17.322,.084,.429,-1551,3044)
  end=calc(t,'MAXIMUM',hip,bottom,x=-1276,y=3014)
  drip=calc(t,'MAXIMUM',stain,end,x=-997,y=2718)
  drip0=calc(t,'MULTIPLY_ADD',seep,.429,runs,x=-1713,y=2123)
  rust=smooth(t,drip0,.413,.945,.067,.924,-1247,2004)
  flow=calc(t,'MULTIPLY_ADD',rust,drip,.146,x=-718,y=2494)
  shade=calc(t,'MULTIPLY_ADD',seep,2.613,-.996,x=-636,y=1934)
  modulation=calc(t,'MULTIPLY_ADD',shade,.216,flow,x=-341,y=2467)
  mix0=rgb(t,'MULTIPLY',mix0,(.511,.433,.369),modulation,-188,1518)
 p=bsdf(t,mix0,reflect,met,normal=height,coat=.04)'''),
 (' dust=smooth(t,cover,.276,.691,.013,.173 if not roof else .33,-1362,734)',''' # Deposition along the lower putty line and the two shadow corners.
 pane=split(t,co.outputs['UV'],-2947,2017)
 edge=calc(t,'SUBTRACT',pane[0],.5,x=-2626,y=1786)
 edge=calc(t,'ABSOLUTE',edge,x=-2407,y=1888)
 side=smooth(t,edge,.314,.499,0.,.194,-2143,1847)
 sill=smooth(t,pane[1],.046,.238,.294,0.,-2224,2152)
 grime=calc(t,'MAXIMUM',side,sill,x=-1864,y=2221)
 glaze=smooth(t,cover,.216,.697,.004,.157 if not roof else .30,-1697,1725)
 wash0=noise(t,v,.372,4.561,.712,-2134,1251)
 wind=smooth(t,wash0,.23,.712,.506,1.221,-1646,1304)
 scale0=calc(t,'MULTIPLY_ADD',grime,wind,glaze,x=-1433,y=2104)
 dust=calc(t,'MULTIPLY',scale0,w*1.074,x=-1181,y=1747)'''),
 (' film=blend(t,.057,.217,wash,-1129,105)',' film=blend(t,.022,.217,wash0,-1129,105)'),
 ('p.quad((x-.111+a-lift,j0,z)', '''if lift:
     top=(x-.133,(j0+j1)*.5,z+.88)
     low=(x-.133-lift,(j0+j1)*.5,z)
     g.box(low,(.051,.618,.048),D.soffit)
     for u in [j0,j1]:
      g.beam((low[0],u,z),(top[0],u,z+.88),.044,.037,D.soffit)
      g.barrel((low[0],u,z+.011),(top[0],u,z+.113),.009,D.rust,7)
    p.quad((x-.111+a-lift,j0,z)''')
 ])
