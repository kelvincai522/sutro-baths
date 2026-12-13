"""More frequent pose samples for the closest westbound gulls."""
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'westers.py').read_text()
s=s.replace('from flights import flight,flock','''from flights import flight,flock

def glide(v,active,d,bank):
 # One side cups the relative wind while the other holds its span.
 basis=wing.reshape(v,active,glide=d)
 out=basis.copy()
 u=np.clip((abs(basis[active,0])-.16)/.53,0.,1.)
 sign=np.sign(basis[active,0])
 out[active,2]+=np.float32(.073*bank*sign*u*u)
 out[active,1]+=np.float32(.024*bank*sign*u)
 out[active,0]-=np.float32(.021*bank*u*u)
 return out''')
s=s.replace(' pal=wing.plumage()',""" # The nearer bird rests its wings on the updraft from the sea wall.
 # A second bird passes farther back, still gaining height.
 a,b,c,_=flock[0]
 flock[0]=(a,b,c,[(1.29,2.29),(3.448,4.214),(4.913,5.724),(6.59,7.82),(10.56,11.492)])
 a,b,c,_=flock[1]
 flock[1]=(a,b,c,[(.367,1.872),(3.158,4.451),(6.734,8.11),(11.682,13.)])
 pal=wing.plumage()""")
s=s.replace('291.01,.5','291.01,.25')
s=s.replace('  steps=20',"""  roll=np.clip(-1.31*angles[:,1]+.164*np.cos(t*3.21+phi),-1.,1.)
  for j,d in enumerate([-1,1]):
   shotkey(('Starboard primaries','Port primaries')[j],glide(v,active,0.,d),(1.-flap)*np.clip(roll*d,0.,1.))
  steps=36""")
s=s.replace("  o['Wingspan", """  o.cycles.use_deform_motion=True
  o.cycles.motion_steps=3
  o['Wingspan""")
compile(s,'zephyr.py','exec');(p/'zephyr.py').write_text(s)
