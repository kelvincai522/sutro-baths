"""Cue positions at the exact editorial frame boundaries in the Blender file."""
cues=[
('South promenade',0),
('Raised deck',7.85),
('The plunge',15.65),
('Under the glass',18.67),
('The overarm',22.15),
('Flying rings',24.33),
('North toboggan',28.1),
('High dive',33.67),
('The clock',39.85),
('Warm pools',44.83),
('The iron and glass hall',53.21)]
frames=[int(t*24) for n,t in cues]
marks=[(int(t*24),str(n)) for n,t in cues]
def pieces(first=0,last=1440):
 for i,(a,n) in enumerate(marks):
  b=marks[i+1][0] if i+1<len(marks) else 1440
  if b<=first or a>=last:continue
  yield max(0,a-first),min(b,last)-first,n
