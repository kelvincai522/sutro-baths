from projected import *
def look(name):
 sw=np.load(P/(name+'.npz'))
 xyz=sw['v']
 pix=camera(camvec(277,1760),xyz)
 sel=(xyz[:,1]>60)&(xyz[:,1]<171.)&(pix[:,1]<287)&(pix[:,0]>240)&(pix[:,0]<406)
 ix=np.where(sel)[0][np.argsort(pix[sel,1])]
 print(name,len(ix))
 for j in ix[:5]:
  print(j,sw['names'][sw['index'][j]],xyz[j].round(1),pix[j].round(1))
if __name__=='__main__':
 for s in ('set_rocks','flakes','grains','low'):look(s)
