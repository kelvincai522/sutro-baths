from lift import *
def turn(path):
 t=np.arange(len(path))/24.
 # Follow the strong overarm to the flying rings, then turn back toward the north chute.
 a,b=496,704
 keys=np.array([
   # seconds, yaw, pitch, lens, focal distance
   (21.644,21.838,6.794,22.27,5.29),
   (22.172,23.267,1.08,23.65,4.917),
   (22.774,26.96,-2.99,24.42,4.068),
   (23.29,31.55,-3.42,24.06,3.761),
   (23.737,35.86,-2.32,23.79,4.968),
   (24.418,41.732,.971,23.11,10.727),
   (24.93,43.762,1.483,22.933,12.933),
   (25.257,43.237,.652,22.894,13.218),
   (25.938,37.473,.613,23.896,13.75),
   (26.833,25.15,2.953,25.979,14.519),
   (27.49,18.727,4.33,27.077,14.824),
   (28.12,16.682,4.49,27.973,13.881),
   (28.7913,17.729,2.982,28.643,12.114)
 ])
 u=[3,4,6,7]
 x=np.r_[t[a],keys[:,0],t[b]]
 merged=np.vstack([path[a,u],keys[:,1:],path[b,u]])
 dv=np.gradient(path[:,u].astype('d'),axis=0)*24.
 path[a:b,u]=CubicSpline(x,merged,bc_type=((1,dv[a]),(1,dv[b])))(t[a:b])
 path[:,5]+=.491*sstep(t,21.84,23.77)-1.024*sstep(t,23.77,26.88)+.533*sstep(t,26.88,29.866)
 return path
if __name__=='__main__':
 p=turn(np.load('geometry/sub5.npy'))
 np.save('geometry/sub6.npy',np.float32(p))
 a=np.load('geometry/perf/action_touch.npz')['p']
 aim=projection(a[2,:,1],p)
 sw=projection(np.load('geometry/perf/longpool_touch.npz')['p'][20,:,2],p)
 for i in range(517,678,10):print('%.2f'%(i/24.),np.round(p[i,3:8],1),np.round(aim[i,:2],2),np.round(sw[i,:2],2))
 d=np.gradient(p,axis=0)*24.;dd=np.gradient(d,axis=0)*24.;print('Max speed',abs(d[496:707]).max(0).round(2),'max acceleration',abs(dd[496:707]).max(0).round(2))
