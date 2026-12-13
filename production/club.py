from finishes import *
@lru_cache(None)
def window():
 m,t=mat('Wavy crown glass • club room windows','#45615f')
 g=node(t,'ShaderNodeTexCoord',-1331,76).outputs['Object']
 a=noise(t,g,2.35,3.47,.442,-1108,43)
 grime=noise(t,g,13.64,3.44,.72,-1040,-418)
 b=bump(t,a,.024,.361,-723,-159)
 lint=calc(t,'MULTIPLY_ADD',grime,.281,.014,x=-545,y=-326)
 base=bsdf(t,(.131,.163,.128),lint,.826,b,.093,x=-348,y=6)
 clear=color_shader(t,'Transparent',(.969,.988,.997),-301,381)
 rate=calc(t,'MULTIPLY_ADD',grime,.212,.13,x=-317,y=602)
 finish(t,mix(t,rate,clear,base))
 m.cycles.emission_sampling='NONE'
 return m
@lru_cache(None)
def fabrics():
 mat1=grained('Drawing room • damask','#837258',.774,.0,.76,14.,.02,.0035,.351)
 mat2=grained('Drawing room • lace','#948467',.745,.0,.437,22.5,.0,.0037,.313)
 mat3=grained('Drawing room • lamp behind the curtain','#b8895e',.724,.03,.371,11.)
 s=next(n for n in mat3.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 s.inputs['Emission Color'].default_value=(.513,.324,.097,1.)
 s.inputs['Emission Strength'].default_value=.241;mat3.cycles.emission_sampling='NONE'
 return (mat1,mat2,mat3)
def drape(b,x,w,h,top=False):
 rs=random.Random(int(189610*x)+(174 if top else 0))
 # The room beyond is kept in deep shade.
 b.box((0,.082,0),(w+.24,.043,h+.23),M.dark)
 b.box((0,.037,0),(w+.18,.037,h+.11),M.win)
 width=rs.uniform(.18,.412)
 m=fabrics()[0 if x<31 else 1]
 if (x>41 and top) or (x<28 and not top):m=fabrics()[2]
 for side in [-1,1]:
  fold=rs.uniform(.71,1.25)
  rows=[]
  for j in range(23):
   t=j/22
   z=h*(.495-t*.98)
   width_t=(1-.44*sin(t*pi*.864)**2)*width+.012
   row=[]
   for k in range(40):
    u=k/39
    xx=(.5-u*width_t)*side*w
    yy=.0181*sin(24*u*fold+t*t*1.94)+.00354*sin(55*u*fold+t*1.74+rs.uniform(-.08,.08))
    row.append((xx,yy-.029,z+.016*t**6*cos(u*21)))
   rows.append(row)
  b.grid(rows,m)
  a=.525
  q=side*(.5-width*.58)*w
  b.box((side*w*(.5-.29*width),-.055,-.097*h),(width*.567*w,.018,.032),M.joist)
  b.ball((q,-.058,-.112*h),(.021,.023,.031),M.gold)
  b.lathe((q,-.056,-.177*h),[(0,.031),(.064,.019),(.101,.007)],M.copper,10)
  b.box((side*(w*.5+.042),-.061,0),(.115,.128,h+.195),M.trim)
 for s in [-1,1]:b.box((0,-.062,s*(h*.5+.04)),(w+.216,.123,.104),M.trim)
 # Roller shade edge and pull.
 stop=rs.uniform(.028,.123)*h if top else rs.uniform(.056,.184)
 b.box((0,-.068,h*.5-stop*.5),(w-.016,.017,stop),fabrics()[1])
 b.barrel((-w*.49,-.072,h*.5-stop),(w*.49,-.072,h*.5-stop),.013,M.walnut,10)
 for s in [-1,1]:
  b.ball((s*.021,-.171,.013),.012,M.gold,8,5)
 b.box((0,-.154,.013),(.097,.031,.039),M.walnut)
def lamp_mount(b,x,y,z,s):
 b.barrel((x,y+.038,z-.107*s),(x,y-.057*s,z-.107*s),.112*s,M.gold,24)
 b.barrel((x,y+.017,z-.111*s),(x,y-.064*s,z-.111*s),.083*s,M.copper,24)
 b.ring((x,y-.061*s,z-.107*s),.079*s,.008*s,M.bright,Y,20,6)
 for j in (1,-1):
  b.ball((x+s*.081*j,y-.065*s,z-.107*s),.011*s,M.bright,8,5)
  b.barrel((x,y+.014,z+.069*s*j),(x,y-.041*s,z+.069*s*j),.042*s,M.copper,16)
 b.barrel((x,y-.044*s,z+.051*s),(x,y-.044*s,z-.313*s),.022*s,M.copper,10)
 b.ball((x,y-.046*s,z-.318*s),.031*s,M.bright,10,7)
 # A scroll in the bracket below the globe.
 b.tube([(x,y-s*(.168+.087*cos(a)*a/6.),z+s*(-.061+.087*sin(a)*a/6.)) for a in steps(-.04,6.7,35)],.009*s,M.gold,6)
 for dy,rad in [(-.042,.134),(.02,.145),(.075,.133),(.108,.099),(.421,.078)]:b.ring((x,y-.32*s,z+dy*s),rad*s,.0065*s,M.bright,Z,28,7)
 for j in range(17):
  v=TAU*j/17
  b.ball((x+.147*s*cos(v),y-.32*s+.147*s*sin(v),z+.033*s),(.0095*s,.0095*s,.0114*s),M.bright,7,4)
 b.ball((x,y-.32*s,z+.491*s),.018*s,M.bright,10,7)
@lru_cache(None)
def clear_face():
 m,t=mat('Clock • thin face glass','#eae8de')
 a=color_shader(t,'Transparent',(.998,.997,.993),-96,407)
 p=bsdf(t,(.318,.347,.337),.139,.876,spec=.486,coat=.187,x=-221,y=60)
 fr=node(t,'ShaderNodeFresnel',-501,756)
 rate=calc(t,'MULTIPLY_ADD',fr,.346,.053,x=-160,y=736)
 finish(t,mix(t,rate,a,p))
 return m
def bezel(b):
 b.poly([(1.024*u,-.431,1.024*v) for u,v in circle(136)],clear_face())
 b.ring((0,-.431,0),1.031,.018,M.gold,Y,128,10)
 b.ring((0,-.419,0),1.061,.012,M.copper,Y,128,10)
 for i in range(96):
  a=TAU*i/96.
  b.ball((1.061*cos(a),-.418,1.061*sin(a)),.0121,M.bright,9,5)
 for i in range(12):
  a=TAU*i/12.
  b.barrel((cos(a)*1.036,-.428,sin(a)*1.036),(cos(a)*1.036,-.458,sin(a)*1.036),.017,M.walnut,14)
  b.barrel((cos(a)*1.036,-.458,sin(a)*1.036),(cos(a)*1.036,-.465,sin(a)*1.036),.009,M.bright,9)
 for side in (-1,1):
  for z in (1,-1):
   bx=side*.954;bz=z*.964
   for j in range(8):
    ang=j*pi/4.
    b.ball((bx+.098*cos(ang),-.211,bz+.098*sin(ang)),(.052,.032,.059),M.copper,9,6)
   b.ball((bx,-.252,bz),(.071,.043,.071),M.bright,12,7)
