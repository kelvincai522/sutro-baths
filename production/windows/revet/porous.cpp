// Local gravity currents on the surveyed beach. Water can run dry or return.
// Reconstruct the hydrostatic jump before computing a conservative local flux.
// Sponge velocities are measured in the surrounding 24 Hz wave calculation.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <cstdio>
#include <omp.h>
using namespace std;
constexpr int W=628,H=307,N=W*H;
constexpr float ds=.06325f,G=9.80665f;
constexpr int sub=22;
constexpr float dt=1.f/(24*sub),P=dt/ds;
static float bottom[N],stones[N],absorb[N],retained[N],storage[N],recall[N];
struct Layer{float h[N],u[N],v[N],s[N];};
static Layer A,B,coast;
static float incoming[3*N];
inline float limit(float q,float cap=1.f){return min(cap,max(0.f,q));}
template<int i1,int pos>
inline __attribute__((always_inline)) void flux(const Layer&t,int i,float &mass,float&momx,float&momy){
 constexpr int side=i1?pos*W:pos;
 int j=i+side;
 float m=t.h[i],n=t.h[j];
 float dz=bottom[i]-bottom[j];
 float hl=max(0.f,m+min(0.f,dz)),hr=max(0.f,n-max(0.f,dz));
 float a=t.u[i],b=t.v[i],c=t.u[j],d=t.v[j];
 float fast=max(t.s[i],t.s[j]);
 float lhs=hl*(pos*(i1?b:a)+fast);
 float rhs=hr*(pos*(i1?d:c)-fast);
 float slope=pos*(.25f*G)*(hr-hl)*(hr+hl);
 mass+=.5f*(lhs+rhs);
 momx+=.5f*(lhs*a+rhs*c)+(i1?0.f:slope);
 momy+=.5f*(lhs*b+rhs*d)+(i1?slope:0.f);
}
inline void row(const Layer &a,Layer &b,int row,float tau) {
 #pragma omp simd
 for(int i=row+1;i<row+W-1;i++) {
  float d=0.f,qx=0.f,qy=0.f;
  flux<0,-1>(a,i,d,qx,qy);flux<0,1>(a,i,d,qx,qy);
  flux<1,-1>(a,i,d,qx,qy);flux<1,1>(a,i,d,qx,qy);
  float depth=max(0.f,a.h[i]-P*d);
  float scale=depth>.00062f?1.f/max(depth,.00162f):0.f;
  float u=(a.h[i]*a.u[i]-P*qx)*scale;
  float v=(a.h[i]*a.v[i]-P*qy)*scale;
  float speed=sqrt(u*u+v*v+1.e-9f);
  // Extra friction at very low depth and over exposed gravel.
  float loss=(.00542f+.051f*stones[i])/(depth+.0049f);
  float drag=min(1.f/(1.f+dt*(.0073f+speed*loss)),7.3f/max(speed,.01f));
  u*=drag;v*=drag;
  float fix=absorb[i];
  float source=coast.h[i]+tau*incoming[i];
  float east=coast.u[i]+tau*incoming[i+N];
  float north=coast.v[i]+tau*incoming[i+N*2];
  float add=fix*source;
  float bed=depth*(1.f-fix);
  float h=bed+add;
  // At subcell scale an interstice first fills then drains. The
  // volume is debited once, and credited back on its return. A
  // short but finite time constant allows a trailing trickle.
  float volume=retained[i],cap=storage[i];
  float target=cap*h/(h+.094f);
  float flux=dt*(target-volume)*(target>volume?6.84f:2.14f);
  flux=max(-volume,min(.336f*h,flux));
  retained[i]=volume+flux;
  recall[i]=.857f*recall[i]-.143f*flux/dt;
  h-=flux;
  float part=add/max(.00025f,h);
  float ux=u+part*(east-u),vy=v+part*(north-v);
  float film=.000389f*dt*limit((.14f-h)*12.f);
  h=max(0.f,h-film);
  b.h[i]=h;b.u[i]=ux;b.v[i]=vy;
  b.s[i]=sqrt(G*h)+max(abs(ux),abs(vy));
 }
}
inline void edge(Layer &b,int i,float tau) {
 float h=coast.h[i]+tau*incoming[i],u=coast.u[i]+tau*incoming[i+N],v=coast.v[i]+tau*incoming[i+N*2];
 b.h[i]=h;b.u[i]=u;b.v[i]=v;b.s[i]=sqrt(G*h)+max(abs(u),abs(v));
}
extern "C" void begin(float *bed,float *cover,float *k,float *start,float *capacity){
 memcpy(storage,capacity,N*4);
 for(int i=0;i<N;i++){retained[i]=storage[i]*start[i]/(start[i]+.094f);recall[i]=0.f;}
 memcpy(bottom,bed,N*4);memcpy(stones,cover,N*4);
 for(int i=0;i<N;i++)absorb[i]=1.f-exp(-dt*k[i]);
 memcpy(A.h,start,3*N*4);memcpy(coast.h,start,3*N*4);
 for(int i=0;i<N;i++)A.s[i]=sqrt(G*A.h[i])+max(abs(A.u[i]),abs(A.v[i]));
}
extern "C" void step(float *target,float *data) {
 #pragma omp parallel for simd
 for(int i=0;i<N;i++) {
  incoming[i]=target[i]-coast.h[i];
  incoming[i+N]=target[i+N]-coast.u[i];
  incoming[i+N*2]=target[i+N*2]-coast.v[i];
 }
 #pragma omp parallel
 {
  for(int t=0;t<sub;t++) {
   const Layer &a=(t&1)?B:A;
   Layer &b=(t&1)?A:B;
   float alpha=(t+1.f)/sub;
   #pragma omp for schedule(static)
   for(int y=0;y<H;y++){
    if(y==0||y==H-1){for(int x=0;x<W;x++)edge(b,y*W+x,alpha);}
    else{
     edge(b,y*W,alpha);edge(b,y*W+W-1,alpha);
     row(a,b,y*W,alpha);
    }
   }
  }
 }
 memcpy(data,A.h,3*N*4);memcpy(coast.h,target,3*N*4);
}

extern "C" void drainage(float *p){memcpy(p,retained,N*4);memcpy(p+N,recall,N*4);}
