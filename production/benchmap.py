from frustum import projection
import numpy as np,json,sys
from pathlib import Path
P=Path('geometry/perf')
cam=np.load('geometry/sub8.npy')
player={}
for team in ('sun','deck','north','planks','lookout','longpool','southpool','saline','galleries','action'):
 x=P/(team+'_touch.npz')
 if not x.exists():continue
 a=np.load(x)
 p=a['p']
 for i,m in enumerate(json.load((P/(team+'.json')).open())['people']):
  player[m['seed']]=[team,m['key'],p[i],m['name']]
def identify(f,region=(0,0,3840,2160),all=False):
 x0,y0,x1,y1=region
 rows=[]
 for k,(team,key,p,name) in player.items():
  h=p[f-1,2]
  u,v,d=projection(h,cam[f-1])*[3840,2160,1]
  if not(0<d and x0<=u<=x1 and y0<=v<=y1):continue
  rows.append((u,v,k,key,name,d,h))
 for u,v,k,key,name,d,h in sorted(rows,key=lambda x:x[5]):
  print('%3d %4s  %4d %4d  %4.1f m '%(k,key,u,v,d),name.split('  ·')[0],h.round(1))
if __name__=='__main__':
 if len(sys.argv)>2:identify(int(sys.argv[1]),list(map(int,sys.argv[2:6])))
 else:identify(int(sys.argv[1]))
