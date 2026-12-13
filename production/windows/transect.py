from boulders import *
def section():
 for y0 in range(64,182,3):
  y=y0
  p=np.column_stack((np.arange(-76.,55.,.161),np.zeros(814)[:len(np.arange(-76.,55.,.161))]+y))
  h=top(p)
  row=[]
  for z0 in [2.,4.,6.,8.,10.,12.,14.,16.,18.,20.,24.,30.,39.]:
   r=np.where(h>z0)[0]
   row.append('%3d'%round(p[r[0],0]) if len(r) else '   ')
  print('y%3d  '%y,' '.join(row))
 print('more')
 for x0 in range(-65,42,4):
  y=np.arange(78.,181.,.181);p=np.column_stack((np.full_like(y,x0),y))
  h=top(p)
  row=[]
  for z0 in [2.,4.,6.,8.,10.,12.,14.,16.,18.,20.,24.,30.,39.]:
   r=np.where(h>z0)[0];row.append('%3d'%round(p[r[0],1]) if len(r) else '   ')
  print('x%3d  '%x0,' '.join(row))
if __name__=='__main__':section()
