from sw_look import *
import stepaway as S
import sys
class Action:
    def __init__(self,step=.25,body='body',first=290,last=431):
        self.p=baseline(first,last,step)
        self.m=read(body)
        self.v=self.m['v']
        self.weights=self.m['w']
        self.w={j:self.weights[:,j] for j in range(25)}
        self.t=self.m['tri']
        self.mats=self.m['mat']
    def fit(self,mode='lower'):
        p=self.p
        if mode=='lower': S._lower(p,self.v,self.w)
        if mode=='all': S._play(p,self.v,self.w)
        if mode=='body':
            S._lower(p,self.v,self.w)
            S._body(p)
        self.calc()
    def calc(self):
        p=self.p
        pts,r=world(p)
        self.pos=pts
        self.rot=r
        rr=P._q(r)
        rr=rr*np.where(rr[:,:,0:1]<0.,-1.,1.)
        for j,parent in enumerate(P.TREE):
            if parent<0: continue
            rr[:,j]*=np.where(dot(rr[:,j],rr[:,parent])<0.,-1.,1.)[:,None]
        self.q=rr
        t=pts-move(r,p.sk[:,0])
        self.dq=np.concatenate((-dot(t,rr[:,:,1:])[:,:,None],rr[:,:,0:1]*t+np.cross(t,rr[:,:,1:])),axis=-1)
    def posed(self,i,ix=None,delta=0.):
        w=self.weights if ix is None else self.weights[ix]
        v0=self.v if ix is None else self.v[ix]
        q=w@self.q[i]
        u=w@self.dq[i]
        r=matrix(q)
        shift=q[:,0:1]*u[:,1:]-q[:,1:]*u[:,0:1]+np.cross(q[:,1:],u[:,1:])
        return move(r,v0+delta)+shift/np.maximum(dot(q,q)[:,None],1e-10)
def box(v,lo,hi):
    q=np.maximum(v-hi,lo-v)
    return np.minimum(q.max(-1),0)+length(np.maximum(q,0.))
def tread(v):
    x,y,z=v.T
    r=np.round((z+.193)/.293).clip(-6.,0.)
    rv=v.copy()
    rv[:,2]+= .193-.293*r
    a=box(rv,[-.3525,-.3205,-.038],[-.2315,.3205,.0])
    b=box(rv,[-.3385,-.3335,-.078],[-.2675,.3335,-.034])
    return np.minimum(a,b)
def plank(v):
    h=np.interp(v[:,1],[-.170,-.156,-.008,.118,.129,.256],[-.00026,-.00084,-.00084,-.00084,-.0003,-.0003])
    a=box(v,[.0625,-2,-.0735],np.column_stack((np.full(len(v),2.),np.full(len(v),2.),h)))
    b=box(v,[.0255,-2,-.21],[.1425,2,-.004])
    c=box(v,[.0585,-2,-.0335],[.1095,2,.0035])
    return np.minimum(a,np.minimum(b,c))
def trials(action,printall=False):
    p=action.p
    for j in (12,19):
        foot=action.w[j]>.05
        shank=(action.w[j-1]+action.w[j-2]>.16)&~foot
        ids=foot|shank
        vf=foot[ids]
        print('side',j)
        print('f heel[x,z] toe[x,z]  knee[x,z]   thigh       foot   leg gap to plank    foot plank')
        out=[]
        for i,f in enumerate(p.f):
            v=action.posed(i,ids)
            valid=v[:,2]<.45
            q=v[valid]
            heel=v[vf][v[vf,0].argmin()]
            toe=v[vf][v[vf,0].argmax()]
            d1=tread(q)
            d2=plank(q)
            v1=vf[valid]
            row=np.r_[f,heel[::2],toe[::2],action.pos[i,j-1,::2],d1[~v1].min(initial=1.),d1[v1].min(initial=1.),d2[~v1].min(initial=1.),d2[v1].min(initial=1.)]
            out.append(row)
            if printall and f%2==0:
                print('%d'%f,*('%5d'%round(a*1000) for a in row[1:7]),*('%7.2f'%(a*1000) for a in row[7:]))
        out=np.array(out)
        for idx in range(7,11):
            for start,end in [(290,299),(300,366),(366,383),(383,401),(401,431)]:
                use=out[(out[:,0]>=start)&(out[:,0]<=end)]
                n=(use[:,idx]<-.0005).sum()
                if not n:continue
                q=use[use[:,idx].argmin()]
                print('worst',idx,start,end,'at',q[0],'count',n,'delta mm',round(q[idx]*1000,2))
        np.savetxt(d/f'gauge{j}.txt',out,fmt='%.6f')
if __name__=='__main__':
    a=Action(step=float(sys.argv[2]) if len(sys.argv)>2 else .5)
    a.fit(sys.argv[1] if len(sys.argv)>1 else 'lower')
    trials(a,True)
