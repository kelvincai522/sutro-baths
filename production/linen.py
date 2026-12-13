"""Redwood benches and wicker hampers, with rental linens hanging over the rails."""
from joinery import *
from spec import D,DIVIDERS
from random import Random
def linens():
 r=Random(450);u=r.uniform
 wood=B('Deck • redwood benches & wicker hampers',T)
 b=B('Rental towels • selvage, woven bands and fringe',T)
 ivory=grained('11 · Cotton towelling','#e4d5b3',.73,0,.34,130,0,.001,.51)
 milky=grained('11 · Bleached linen','#f5e6d1',.69,0,.21,170,0,.001,.72)
 red=grained('11 · Woven bands | Turkey red','#904036',.57,0,.21,157)
 blue=grained('11 · Woven bands | Prussian blue','#2c445e',.57,0,.21,157)
 def weave(fn,y,z,ct,mt,j,w):
  cs=list(steps(-w*.5,w*.5,29))
  uv=[fn(i,y) for i in cs];vv=[fn(i,z) for i in cs]
  b.grid([uv,vv],ct if j in [1,3,4,6] else mt)
  if j==0:
   for i,k in enumerate(uv):
    p=V(k)
    b.barrel(p,p+(p-V(vv[i])).normalized()*u(.019,.036)+V((u(-.004,.004),0,0)),.0019,mt,3)
  for k in [0,-1]:b.barrel(uv[k],vv[k],.0024,mt,4)
 def drape(x,y,z=D+.862,a=0):
  col=r.choice([red,blue]);mt=r.choice([ivory,milky])
  with b.at((x,y,z),a):
   ph=u(-4,4);w=u(.316,.48)
   for s in [-1,1]:
    h=u(.319,.581)
    def fn(i,j):
     fold=cos(i*36+ph+j*1.7)+.43*sin(i*52+4*j+ph)+.4*cos(i*65+ph)
     dr=.039+.012*(fold+1)
     q=(j-.79)/.21
     yy=(dr+.015*(j-.791)**2+.017*fold*(j-.79)**2) if j<.79 else dr*cos(q*pi*.5)
     zz=(j/.79-1.)*(h+.061*i-.0044*fold) if j<.79 else dr*sin(q*pi*.5)
     return (i+.038*i*(j-.791)**2+.003*sin(14*j+30*i+ph),s*yy,zz)
    keys=list(steps(0,.16,8))+list(steps(.21,.79,7))+list(steps(.836,1,5))
    for j,(k,l) in enumerate(zip(keys,keys[1:])):weave(fn,k,l,col,mt,j,w)
 def basket(x,y,z=D,s=1):
  with wood.at((x,y,z)):
   for h0 in [.044,.457,.491]:
    wood.ring((0,0,s*h0),s*(.20+h0*.148),.013,M.cedar,Z,26,6)
   for j in range(29):
    h0=.061+.0146*j
    wood.ring((0,0,s*h0),s*(.201+h0*.149),.008,M.hemp if j%5 else M.picket,Z,26,5)
   for i,j in circle(20):
    wood.barrel((s*i*.212,s*j*.212,0),(s*i*.284,s*j*.284,s*.487),.007,M.walnut,5)
   wood.col(0,0,.03,s*.395,.19,M.joist,23,.243*s)
   for n in range(5):
    a0,b0,c0=[u(-.08,.08) for j in range(3)]
    wood.ball((a0,b0,s*(.498+c0)),(.187,.128,.099),r.choice([ivory,milky]),12,7)
 def roll(x,y,z=D+.472):
  with wood.at((x,y,z+.072),u(-.41,.47)):
   col=r.choice([red,blue])
   wood.barrel((-.187,0,0),(.187,0,0),.074,milky,18)
   for v in [-1,1]:
    for q in [.134,.144,.156]:
     wood.barrel((v*(q-.002),0,0),(v*(q+.002),0,0),.075,col,18)
    for q in [.024,.048,.069]:
     wood.ring((v*.187,0,0),q,.0036,ivory,X,14,4)
 for x in [27.617,35.981,43.947]:
  with wood.at((x,30.08,D)):
   for y in steps(-.224,.224,4):
    wood.box((0,y,.446),(2.456,.103,.053),M.cedar)
   for j in [-1,1]:
    for i in [-1,1]:
     wood.beam((j*.852,i*.219,.005),(j*.843,i*.178,.421),.086,.08,M.bottle)
     wood.col(j*.841,i*.207,.455,.477,.012,M.gold,8)
    wood.box((j*.836,0,.382),(.096,.561,.076),M.joist)
    wood.beam((j*.843,-.177,.071),(j*.843,.179,.068),.064,.066,M.bottle)
   wood.box((0,0,.174),(1.784,.081,.132),M.joist)
 for x in [26.659,28.561,36.401,36.61,42.9,44.774]:roll(x,30.03)
 for x,y in [(29.187,30.153),(37.56,30.23),(45.511,30.111),(45.814,26.6),(23.935,28.085),(23.436,41.246),(23.952,49.073),(23.809,70.096),(23.644,76.317)]:basket(x,y,D,u(.88,1.09))
 for x in [22.846,26.745,35.49,37.091,38.781,41.238,43.812]:drape(x,22.127)
 for k,xlist in enumerate([[25.369,28.21,34.778,42.619],[29.747,32.56,36.077,40.91],[26.227,30.896,37.993],[27.16,30.09,34.083,38.64,41.718],[29.012,33.929,38.03,41.365],[32.418,33.983,39.47,43.177]]):
  for x in xlist:drape(x,DIVIDERS[k]-.188)
 wood.finish();b.finish()
