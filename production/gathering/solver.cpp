#include "../birch/tri.cpp"

// Damped particle sheet. Circumferential rows are cyclic. Cloth edges
// and the two tied hems use separate rest lengths and bend strengths.
namespace deck {
static inline double sqr(double x){return x*x;}
static inline double clip(double x,double a,double b){return min(b,max(a,x));}
static inline double mag(V p){return sqrt(p.dot(p));}
static inline V blend(V a,V b,double u){return a+(b-a)*u;}
struct Material {double w,anchor,bias;};
struct Edge {int a,b;double p,q,L;};
struct Curvature {int a,b,c;double p,q,r;V bend;};
struct Pattern {
 int n,m,N;
 vector<Edge> edges;
 vector<Curvature> bends;
 const Material* mat;
 const V *initial,*memory;
 int node(int x,int y){return y*n+(x<0?x+n:(x>=n?x-n:x));}
 void stitch(int a,int b,double k,double scale){
  double p=mat[a].w,q=mat[b].w;if(p+q<1.e-12)return;
  double t=k/(p+q);
  edges.push_back({a,b,t*p,t*q,mag(initial[b]-initial[a])*scale});
 }
 void curve(int a,int b,int c,double k){
  double p=mat[a].w,q=mat[b].w,r=mat[c].w;
  double weight=p+4*q+r;if(weight<1.e-12)return;
  double t=k/weight;
  bends.push_back({a,b,c,t*p,t*2*q,t*r,(memory[a]+memory[c]-memory[b]*2.)});
 }
 Pattern(int n,int m,const V* rest,const V* memory,const Material *mat,const double* cfg):n(n),m(m),N(n*(m+1)),mat(mat),initial(rest),memory(memory) {
  double vert=cfg[2],belt=cfg[3],shear=cfg[4],bendT=cfg[5],bendV=cfg[6];
  for(int y=0;y<=m;y++)for(int x0=0;x0<n;x0++){
   int x=(x0+7*y)%n;
   int c=node(x,y),l=node(x-1,y),r=node(x+1,y);
   double hem=(double)y/m,extra=clip((hem-.82)/.15,0.,1.);
   stitch(c,r,belt,1.+cfg[16]*hem);
   curve(l,c,r,bendT*(1.+extra*cfg[18]));
   if(y<m){
    int d=node(x,y+1);
    stitch(c,d,vert,1.+cfg[17]);
    stitch(c,node(x+1,y+1),shear,1.+.45*cfg[16]*hem+.55*cfg[17]);
    stitch(r,d,shear,1.+.45*cfg[16]*hem+.55*cfg[17]);
    if(y>0)curve(node(x,y-1),c,d,bendV*(1.+extra*.6*cfg[18]));
   }
  }
 }
 inline void edge(V* x,const Edge& e){
  V d=x[e.b]-x[e.a];
  double r=sqrt(max(d.dot(d),1.e-20));
  d=d*(1.-e.L/r);
  x[e.a]=x[e.a]+d*e.p;x[e.b]=x[e.b]-d*e.q;
 }
 inline void bend(V* x,const Curvature& e){
  V d=x[e.a]+x[e.c]-x[e.b]*2.-e.bend;
  x[e.a]=x[e.a]-d*e.p;x[e.b]=x[e.b]+d*e.q;x[e.c]=x[e.c]-d*e.r;
 }
 void constrain(V* x,int parity){
  if(parity&1){
   for(auto i=bends.rbegin();i!=bends.rend();i++)bend(x,*i);
   for(auto i=edges.rbegin();i!=edges.rend();i++)edge(x,*i);
  }else{
   for(auto& b:bends)bend(x,b);
   for(auto& e:edges)edge(x,e);
  }
 }
};
struct Plane {float x,y;};
struct Sample {float d,x,y,z;};
struct Pivot {float x,y,z,dx,dy,dz;};
struct External {
 int nz,na,ny,nh;
 double z0,inv,ymin,zmin,ih;
 double body_margin,hand_margin,fr_body,fr_hand;
 const Sample* hull;
 const Plane* angles;
 const float* palm;
 const Pivot* pivot;
 vector<Sample> body;
 vector<float> hand;
 V wrist[2],wvel[2];
 External(const double* spec,const double* cfg,const Sample* hull,const Plane* angles,const float* palm,const Pivot* pivot):
 nz(spec[0]),na(spec[1]),ny(spec[4]),nh(spec[5]),z0(spec[2]),inv(1./spec[3]),ymin(spec[6]),zmin(spec[7]),ih(1./spec[8]),
 body_margin(cfg[11]),hand_margin(cfg[12]),fr_body(cfg[13]),fr_hand(cfg[14]),hull(hull),angles(angles),palm(palm),pivot(pivot),
 body(nz*na),hand(2*ny*nh){}
 void set(int time,float t){
  int stride=nz*na;
  const Sample* a=hull+time*stride;
  for(int j=0;j<stride;j++){
   auto p=a[j],q=a[j+stride];
   body[j]={p.d+t*(q.d-p.d),p.x+t*(q.x-p.x),p.y+t*(q.y-p.y),p.z+t*(q.z-p.z)};
  }
  stride=2*ny*nh;
  const float* b=palm+time*stride;
  for(int j=0;j<stride;j++)hand[j]=b[j]+t*(b[j+stride]-b[j]);
  for(int j=0;j<2;j++){
   auto p=pivot[2*time+j],q=pivot[2*time+j+2];
   wrist[j]={p.x+t*(q.x-p.x),p.y+t*(q.y-p.y),p.z+t*(q.z-p.z)};
   wvel[j]={p.dx+t*(q.dx-p.dx),p.dy+t*(q.dy-p.dy),p.dz+t*(q.dz-p.dz)};
  }
 }
 inline double project(V& x,V old,V n,V velocity,double depth,double mu,double dt){
  if(depth<=0)return 0.;
  double d=min(depth,.013);
  V tang=x-old-velocity*dt;tang=tang-n*tang.dot(n);
  double damping=min(.55,mu*d/sqrt(tang.dot(tang)+1.e-12));
  x=x+n*d-tang*damping;
  return d;
 }
 inline double inner(V& x,V old,double dt,double margin){
  double u=clip((x.z-z0)*inv,0.,nz-1.0001);
  int j=u;float s=u-j;
  const Sample* lo=&body[j*na];const Sample* hi=lo+na;
  double best=-2.;int index=0;
  float px=x.x,py=x.y;
  for(int b=0;b<na;b++){
   float d=(angles[b].x*px+angles[b].y*py)-(lo[b].d+s*(hi[b].d-lo[b].d));
   if(d>best){if(d>margin*2.12)return 0.;best=d;index=b;}
  }
  const auto p=lo[index],q=hi[index];
  double slope=clip(inv*(q.d-p.d),-1.8,1.8);
  double g=1./sqrt(1.+slope*slope);
  if(best*g>=margin)return 0.;
  V normal=V{angles[index].x,angles[index].y,-slope}*g;
  V vel={p.x+s*(q.x-p.x),p.y+s*(q.y-p.y),p.z+s*(q.z-p.z)};
  return project(x,old,normal,vel,margin-best*g,fr_body,dt);
 }
 inline double outer(V& x,V old,double dt){
  if(abs(x.x)<.165)return 0.;
  int j=x.x>0?0:1;double sign=j?-1.:1.;
  double u=(x.y-wrist[j].y-ymin)*ih,v=(x.z-wrist[j].z-zmin)*ih;
  if(u<0||v<0||u>=ny-1||v>=nh-1)return 0.;
  int a=u,b=v;u-=a;v-=b;
  auto q=&hand[(j*nh+b)*ny+a];
  double d0=q[0]+u*(q[1]-q[0]),d1=q[ny]+u*(q[ny+1]-q[ny]);
  double val=(d0+v*(d1-d0))-sign*x.x;
  if(val>hand_margin*2.9)return 0.;
  double dy=clip(ih*((1.-v)*(q[1]-q[0])+v*(q[ny+1]-q[ny])),-1.9,1.9);
  double dz=clip(ih*(d1-d0),-1.9,1.9);
  V n=V{-sign,dy,dz}.unit();
  return project(x,old,n,wvel[j],hand_margin-val*abs(n.x),fr_hand,dt);
 }
};
struct Stat {double body,hand,body_sum,hand_sum,speed,invalid;};
extern "C" int weave(int n,int m,int nt,const double* cfg,const double* spec,const V* rest,const V* memory,const V* guide,const V* wind,const V* accel,const Material* mat,const Sample* hull,const Plane* angles,const float* palm,const Pivot* pivot,V* out,Stat* stat){
 Pattern loom(n,m,rest,memory,mat,cfg);
 External collision(spec,cfg,hull,angles,palm,pivot);
 int steps=cfg[0],iters=cfg[1],N=loom.N;
 double dt=1./(96.*steps),damp=exp(-cfg[7]*dt),drag=cfg[8],tang=cfg[9],visc=cfg[10];
 vector<V> x(guide,guide+N),v(N,V{}),y(N),s(N),direction(N);
 vector<int> left(N),right(N),top(N),down(N);
 for(int j=0;j<N;j++){
  int a=j%n,b=j/n;
  left[j]=loom.node(a-1,b);right[j]=loom.node(a+1,b);
  top[j]=b?j-n:j;down[j]=b<m?j+n:j;
 }
 copy(x.begin(),x.end(),out);
 for(int t=0;t<nt-1;t++){
  const V* g=guide+t*N;
  Stat info{};
  for(int sub=0;sub<steps;sub++){
   double f=(sub+1.)/steps;
   V air=blend(wind[t],wind[t+1],f);
   V gravity=blend(accel[t],accel[t+1],f);
   collision.set(t,f);
   for(int j=0;j<N;j++) {
    V target=blend(g[j],g[j+N],f);
    if(mat[j].w<=1.e-10){y[j]=target;continue;}
    V normal=(x[right[j]]-x[left[j]]).cross(x[down[j]]-x[top[j]]).unit();
    V flow=air-v[j];
    double speed=flow.dot(normal);
    V force=gravity+(normal*(drag*abs(speed)*speed)+flow*tang)*mat[j].bias;
    if(mat[j].anchor>0.){
      V vg=(g[j+N]-g[j])*96.;
      double k=mat[j].anchor;
      force=force+(target-x[j])*k+(vg-v[j])*(1.02*sqrt(k));
    }
    y[j]=x[j]+v[j]*(dt*damp)+force*(dt*dt);
   }
   for(int it=0;it<iters;it++){
    loom.constrain(y.data(),sub+t*steps+it);
    if((it&1)==1&&it+1<iters)continue;
    for(int j=0;j<N;j++)if(mat[j].w>1.e-10) {
      double u=(double)(j/n)/m;
      double margin=collision.body_margin*(.65+.35*clip((u-.19)/.36,0.,1.));
      double db=collision.inner(y[j],x[j],dt,margin);
      double dh=collision.outer(y[j],x[j],dt);
      info.body_sum+=db;info.hand_sum+=dh;
      if(it==iters-1){info.body=max(info.body,db);info.hand=max(info.hand,dh);}
    }
   }
   for(int j=0;j<N;j++){
    V u=(y[j]-x[j])*(1./dt);double r=mag(u);
    if(!isfinite(r))return t+1;
    if(r>3.3){u=u*(3.3/r);info.invalid+=1.;}
    info.speed=max(info.speed,r);s[j]=u;
   }
   for(int j=0;j<N;j++){
    V av=(s[left[j]]+s[right[j]]+s[top[j]]+s[down[j]])*.25;
    v[j]=blend(s[j],av,visc);
   }
   swap(x,y);
  }
  stat[t+1]=info;
  copy(x.begin(),x.end(),out+(t+1)*N);
 }
 return 0;
}
}
