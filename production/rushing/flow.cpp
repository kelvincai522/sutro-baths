// Water on a concave chute. Finite volumes in arc length and across the brass.
// SI units. The lid is the surface of the wet fabric including moving shoes.
// The pressure law changes slope where the skin reaches the free surface.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
#include <cassert>
#include <fstream>
#include <cstdlib>
using namespace std;
using A=vector<float>;
constexpr float g=9.81f;
constexpr float H0=.00006f;
inline float s01(float v){return max(0.f,min(1.f,v));}
inline float smooth(float u){float v=s01(u);return v*v*(3.f-2.f*v);}
inline float mix(float a,float b,float k){return a+(b-a)*k;}
inline float sq(float v){return v*v;}
template<class T>void get(const char*path,vector<T>& a){
 FILE*f=fopen(path,"rb");assert(f);
 size_t n=fread(a.data(),sizeof(T),a.size(),f);assert(n==a.size());fclose(f);
}
struct Arc{float c,d,curvature,sag;};
struct Pose{float s,y,u,v;};
struct Film{
 A h,u,v,pressure,wave;
 Film(int k):h(k),u(k),v(k),pressure(k),wave(k){}
};
struct Flux{
 A a,b,c;
 Flux(int k):a(k),b(k),c(k){}
};
template<int X>void flux(int n,int step,const Film& s,Flux& F){
 // The negative index of a face is the donor for supercritical positive flow.
 const auto &h=s.h,&u=s.u,&v=s.v,&p=s.pressure,&c=s.wave;
 #pragma omp simd
 for(int i=0;i<n;i++){
  int b=i+step;float vi=X?u[i]:v[i],vj=X?u[b]:v[b];
  float ca=c[i],cb=c[b];
  float ma=max(max(vi+ca,vj+cb),.0001f),mb=min(min(vi-ca,vj-cb),-.0001f);
  float inv=1.f/(ma-mb);
  float inflow=h[i]*(vi-mb)*ma*inv,outflow=h[b]*(ma-vj)*mb*inv;
  float pf=(ma*p[i]-mb*p[b])*inv;
  F.a[i]=inflow+outflow;
  F.b[i]=inflow*u[i]+outflow*u[b]+(X?pf:0.f);
  F.c[i]=inflow*v[i]+outflow*v[b]+(X?0.f:pf);
 }
}
int main(int argc,char**argv){
 int n,m,nt,l;float dx,dy;
 ifstream("case.txt")>>n>>m>>nt>>l>>dx>>dy;
 auto opt=[&](int i,float d){return i<argc?float(atof(argv[i])):d;};
 int subdiv=int(opt(1,192)),start=int(opt(2,632)),end=int(opt(3,749));
 int print=int(opt(4,664));
 float drag=opt(5,.0036),c1=opt(6,5.86),rate=opt(7,.0214),slip=opt(8,117.f);
 assert(subdiv%8==0);
 const int q=m+2,k=(n+2)*q;
 const float dt=1.f/(24.f*subdiv),rx=dt/dx,ry=dt/dy;
 printf("REACH %d x %d   Δt %.6g   %.2f litres/s\n",n,m,dt,1e3*rate);fflush(stdout);
 Film s(k);Flux a(k),b(k);
 vector<Arc> arc(n);get("arc.bin",arc);
 vector<Pose> track(nt);get("trajectory.bin",track);
 A gap(m*l*nt),base(m),slope(m+2),z(k),alpha(k),wall(k),current(m),wet(k),cgrav(k);
 get("clearance.bin",gap);get("pan.bin",base);
 auto xloc=[&](int i){return ((i-n)-.5f)*dx;};
 auto yloc=[&](int j){return (j-.5f-.5f*m)*dy;};
 float sum=0.f;
 for(int j=1;j<=m;j++){
  float z0=yloc(j);
  slope[j]=(base[min(j,m-1)]-base[max(j-2,0)])/(j<2||j==m?dy:2*dy);
  // Axial flow arrives mostly from the narrow pipe at the negative edge.
  current[j-1]=.44f+.54f*expf(-sq((z0+.126f)/.179f))+.127f*cosf(37.f*z0+.235f);
  sum+=current[j-1]*dy;
 }
 for(int i=1;i<=n;i++){
  float away=-xloc(i);
  for(int j=1;j<=m;j++){
   int t=i*q+j;
   s.u[t]=1.66f+2.39f*smooth((dx*n-away)/3.47f);
   s.h[t]=rate/(dy*m*s.u[t]);
   alpha[t]=drag*(1.f+.168f*expf(-sq((fabsf(yloc(j))-.356f)/.023f)));
   z[t]=arc[i-1].sag+base[j-1]*arc[i-1].c;
  }
 }
 A row(m),rowv(m);
 auto mass=[&](){
  double v=0.;
  for(int i=1;i<=n;i++)for(int j=1;j<=m;j++)v+=s.h[i*q+j];
  return v*dx*dy;
 };
 double initial=mass(),inflow=0.,outflow=0.,deficit=0.;
 vector<float> slice(n*m*4),lip(m*12);
 FILE*data=fopen("fields.bin","wb"),*jet=fopen("jet.bin","wb");
 assert(data&&jet);
 const auto& h=s.h; const auto& u=s.u; const auto& v=s.v;
 float maxh=0.f,maxcfl=0.f,maxu=0.f,maxv=0.f;
 for(int it=0;it<=(end-start)*subdiv;it++){
  float f=start+it*1.f/subdiv,t=(f-1.f+float(opt(9,409.)))/24.f;
  // Local stencil on the slider, with a separate interpolation of the
  // axial movement of its origin. No Eulerian blur of the moving edge.
  float phase=max(.0f,min(float(nt-1),(f-665.f)*4.f));
  int l0=min(int(phase),nt-2);
  float e=phase-l0,marker=mix(track[l0].s,track[l0+1].s,e);
  float du=mix(track[l0].u,track[l0+1].u,e),dv=mix(track[l0].v,track[l0+1].v,e);
  int left=max(1,1+int((marker-.42f)/dx+n)),right=min(n,int((marker-.42f)/dx+n+l)+1);
  if(f<665.f||f>731.f){left=0;right=-1;}
  // Thin-film contact pressure, reaction traction and textile drag.
  for(int i=1;i<=n;i++){
   float curvature=arc[i-1].curvature,gn=g*arc[i-1].c;
   int basei=q*i;
   #pragma omp simd
   for(int j=1;j<=m;j++){
    int r=basei+j;
    float effective=min(49.f,max(.82f,gn+curvature*u[r]*u[r]));
    float w=h[r];
    cgrav[r]=effective;
    s.pressure[r]=.5f*effective*w*w;
    s.wave[r]=sqrtf(effective*w);
    wet[r]=0.f;
   }
   if(i>=left&&i<=right){
    float r=(xloc(i)-marker+.42f)/dx;
    if(r<0.f||r>l-1.001f)continue;
    int ix=int(r);
    int source=(l0*l+ix)*m;
    #pragma omp simd
    for(int j=1;j<=m;j++){
     int p=source+j-1,b=p+l*m;
     float cap=mix(mix(gap[p],gap[p+m],r-ix),mix(gap[b],gap[b+m],r-ix),e);
     int r0=basei+j;
     cap=max(.00043f,cap);
     float v0=h[r0]-cap;
     float wetness=smooth((v0+.0036f)*263.1f);
     s.pressure[r0]+=c1*c1*max(v0,0.f);
     s.wave[r0]+=c1*wetness;
     wet[r0]=wetness;
    }
   }
  }
  auto side=[&](int a,int b,bool reflect){
   s.h[a]=h[b];s.u[a]=u[b];s.v[a]=reflect?-v[b]:v[b];
   s.wave[a]=s.wave[b];s.pressure[a]=s.pressure[b];
  };
  for(int i=1;i<=n;i++){side(i*q,i*q+1,true);side(i*q+m+1,i*q+m,true);}
  for(int j=1;j<=m;j++){
   side((n+1)*q+j,n*q+j,false);
   float y=yloc(j);
   float w=1.37f+.216f*sinf(12.f*y+6.33f*t)+.158f*cosf(23.f*y-12.6f*t);
   float q0=rate*current[j-1]/sum*(1.f+.096f*sinf(25.52f*t+39.64f*y)+.073f*sinf(7.127f*t+11.82f*y));
   s.h[j]=q0/w;s.u[j]=w;s.v[j]=-.11f*y+.081f*sinf(t*17.f-23.6f*y);
   s.wave[j]=sqrtf(g*h[j]);s.pressure[j]=.5f*g*h[j]*h[j];
  }
  if(it==0||it%(subdiv*4)==0){
   double error=mass()-initial-inflow+outflow-deficit;
   printf("f %.0f  film %.3f L  dh %.4g L  Δ %.5g L  hmax %.3f  u %.2f v %.2f CFL %.4f\n",
          f,mass()*1e3,deficit*1000.,error*1e3,maxh,maxu,maxv,maxcfl);
   fflush(stdout);
   assert(isfinite(error)&&maxh<.231f&&maxcfl<1.201f);
  }
  bool record=it>=(print-start)*subdiv;
  if(record && (it%(subdiv/4)==0)){
   for(int i=1;i<=n;i++)for(int j=1;j<=m;j++){
    int off=((i-1)*m+j-1)*4,id=i*q+j;
    slice[off]=h[id];slice[off+1]=u[id];slice[off+2]=v[id];slice[off+3]=wet[id];
   }
   fwrite(slice.data(),4,slice.size(),data);
  }
  if(record && it%(subdiv/8)==0){
   for(int i=0;i<4;i++)for(int j=1;j<=m;j++){
    int off=3*(m*i+j-1),id=(n-2*i)*q+j;
    lip[off]=h[id];lip[off+1]=u[id];lip[off+2]=v[id];
   }
   fwrite(lip.data(),4,lip.size(),jet);
  }
  if(it==(end-start)*subdiv)break;
  flux<1>(k-q,q,s,a);flux<0>(k-1,1,s,b);
  for(int j=1;j<=m;j++){inflow+=dt*dy*a.a[j];outflow+=dt*dy*a.a[n*q+j];}
  float repair=0.;
  for(int i=1;i<=n;i++){
   int row=i*q;
   float gx=-g*arc[i-1].d,cs=arc[i-1].c;
   #pragma omp simd reduction(+:repair) reduction(max:maxh,maxu,maxv,maxcfl)
   for(int j=1;j<=m;j++){
    int p=row+j;
    float mass=h[p]+rx*(a.a[p-q]-a.a[p])+ry*(b.a[p-1]-b.a[p]);
    float x=h[p]*u[p]+rx*(a.b[p-q]-a.b[p])+ry*(b.b[p-1]-b.b[p]);
    float y=h[p]*v[p]+rx*(a.c[p-q]-a.c[p])+ry*(b.c[p-1]-b.c[p]);
    float height=max(H0,mass);
    repair+=height-mass;
    float inv=1.f/height;
    x=x*inv+dt*gx;
    y=y*inv-dt*cs*slope[j]*cgrav[p];
    float f0=dt*alpha[p]*sqrtf(x*x+y*y)*inv;
    float f1=dt*slip*wet[p];
    float visc=1.f/(1.f+f0+f1);
    x=(x+f1*du)*visc;y=(y+f1*dv)*visc;
    x=clamp(x,-8.f,12.15f);y=clamp(y,-6.65f,6.65f);
    maxh=max(maxh,height);maxu=max(maxu,x);maxv=max(maxv,abs(y));
    maxcfl=max(maxcfl,(abs(x)+s.wave[p])*rx+(abs(y)+s.wave[p])*ry);
    s.h[p]=height;s.u[p]=x;s.v[p]=y;
   }
  }
  deficit+=repair*dx*dy;
 }
 fclose(data);fclose(jet);
 double error=mass()-initial-inflow+outflow-deficit;
 printf("Fluid mass verification %g L error, positivity floor %g mL over %g L admitted.\n",1e3*error,1e6*deficit,1e3*inflow);
}
