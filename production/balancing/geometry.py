from bench import *
lib=ct.CDLL(str(sw/'checks.so'))
lib.selfhits.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p]
lib.contacts.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p]
def selfhit(v,tri):
 v=pv.cast(v[tri]);tri=pv.casti(tri);hits=np.empty(len(tri),'i')
 n=lib.selfhits(len(tri),pv.addr(tri),pv.addr(v),pv.addr(hits));return n,hits
def contacts(a,b):
 a=pv.cast(a);b=pv.cast(b)
 return lib.contacts(len(a),pv.addr(a),len(b),pv.addr(b))
def stress(q,p,tri,edges,full=False):
 a,b,c=np.moveaxis(q[tri],1,0);u,v,w=np.moveaxis(p[tri],1,0)
 raw=np.cross(b-a,c-a);now=np.cross(v-u,w-u)
 ratio=length(now)/length(raw);agreement=dot(unit(raw),unit(now))
 a,b=edges.T;stretch=length(p[a]-p[b])/length(q[a]-q[b])
 if full:return ratio,agreement,stretch
 return np.array([ratio.min(),ratio.max(),agreement.min(),np.sum(agreement<0.),stretch.min(),stretch.max()])
def cluster(items,dt=.25):
 results=[]
 for f,x in items:
  if results and results[-1][1]+dt+.0001>=f:
   results[-1][1]=float(f);results[-1][2]=max(results[-1][2],int(x))
  else:results.append([float(f),float(f),int(x)])
 return results
