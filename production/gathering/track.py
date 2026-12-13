from garment import *
def arm_data(m,s):
 j=7 if s>0 else 14
 keep=(m.g==0)&np.isin(m.lb,[j+1,j+2])
 tri=m.tri[keep]
 ids=np.unique(tri)
 palm=np.flatnonzero(m.w[:,j+2]>.8)
 tip=palm[length(m.base[palm]-m.sk[j+2,0])>.115]
 return NS(j=j,s=s,ids=ids,tri=tri,palm=palm,tip=tip)
def signed(v,tri,points):
 d,c,ix=near(points,v[tri])
 n=facegeom(v,tri)[1]
 return d*np.sign(dot(points-c,n[ix])),c,ix
def track(k):
 m=mesh(k);h=dress(k)
 pose,rot=P._pose(m.sk,m.q);print('pose err',length(pose-m.joints).max()*1.e3)
 print(k,'camera',np.round(local(m,scene.camera[I(170),:3,3],170),2))
 print('base arm',(np.round(m.sk[[7,8,9,14,15,16],0]*1000.).astype(int)).tolist())
 normals=facegeom(h.q,h.tri)[1];center=h.q[h.tri].mean(1)
 print('orientation',np.mean(dot(normals[:,:2],center[:,:2])>0.))
 arms=[arm_data(m,s) for s in (1,-1)]
 pant=colliders(k)['pants']
 for f in range(146,185,2):
  i=I(f)
  v=m.v[i].astype(float);g=h.v[i]
  fields=[]
  for a in arms:
   u,w,ix=signed(g,h.tri,v[a.palm])
   d,c,jx=near(v[a.palm],v[pant])
   wrist=m.joints[i,a.j+2];head=m.joints[i,a.j]
   slack=sum(length(m.sk[j,1]-m.sk[j,0]) for j in [a.j,a.j+1])-length(wrist-head)
   hit=collision(g[h.tri],v[a.tri])
   fields.append(np.rint(np.r_[wrist[:2]*1.e3,v[a.tip].mean(0)[:2]*1.e3,u.min()*1.e3,d.min()*1.e3,slack*1.e3,len(hit)]).astype(int))
  legs=m.joints[i,[11,18],1]*1.e3
  hem=h.v[i,h.contour[0]]
  print('F%d'%f,'k',np.rint(legs).astype(int),'hem Z',np.rint(np.array([hem[:,2].min(),hem[:,2].max()])*1e3).astype(int),'L',fields[0].tolist(),'R',fields[1].tolist())
if __name__=='__main__':
 for k in pair:track(k)
