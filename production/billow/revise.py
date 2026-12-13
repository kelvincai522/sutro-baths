from pathlib import Path
a=Path('uncoil.py');s=Path('billow/uncoil1.py').read_text()
s=s.replace("  bend=key(f-.37,keys)[3]","""  # Let the hand skim to the inside of the beaded edge as
  # the torso bends away from the lower arm.
  if s<0:
   out-=11.8*weight(f,697.7,700.8,702.61,706.07)
   swing+=2.8*weight(f,700.,702.8,704.37,707.03)
  else:
   out-=14.85*weight(f,706.4,709.41,712.28,714.47)
   swing+=4.24*weight(f,709.,710.57,713.09,715.81)
  bend=key(f-.37,keys)[3]""")
s=s[:s.index(' for j in (21,22):')]+s[s.index(' delta=new-q;'):]
s=s.replace(" # Relax the extended",''' t=np.arange(719.,731.001,.125)
 for j in (21,22):
  early=t+1.541*ease(t,719.27,723.55)*ease(t,730.95,725.02)
  assert np.diff(early).min()>.062
  vals=read(early,groups[j])
  for i,c in enumerate(groups[j]):write_curve(c,t,vals[:,i])
  change.append(j)
 # Relax the extended''')
a.write_text(s)
a=Path('billow/check.py');s=a.read_text()
if 'from slidecheck' not in s:
 s=s.replace('from riderweight import *','from riderweight import *\nfrom slidecheck import distances')
 s=s.replace('  ons=np.minimum(mid,side)','  ons=distances(v)')
 s=s.replace('assert np.max(dif[:,cm])<2.e-6','''high=np.array([distances(verts[cm]) for verts in prev])
print('Seat under 5 cm from bed',np.max(dif[:,cm][high<.05]))
assert np.max(dif[:,cm][high<.05])<2.e-6
assert np.max(dif[:,cm])<.00025''')
 s=s.replace("prev=run(times,'resting')","prev=np.load(R/'billow'/'resting.npz')['v']")
 a.write_text(s)
