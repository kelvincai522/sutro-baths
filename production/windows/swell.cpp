/*
 * The shore under the western windows. Cell centred finite volume solver
 * with hydrostatic reconstruction and locally bounded Rusanov fluxes.
 * Depth in metres, primitive horizontal velocities in metres per second.
 * Terrain is relative to the survey water datum.
 */
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <immintrin.h>
#include <chrono>
#include <cstdlib>
#include <cstring>
#include <omp.h>
#include <cassert>
#include <vector>
using namespace std;
constexpr int nx=1024, ny=1792, size0=nx*ny, driver=96;
#ifdef RESEARCH
constexpr int nwave=36;
#else
constexpr int nwave=22;
#endif
constexpr float cell=.15625f, gx=-150.f, gy=-90.f, g=9.80665f;
constexpr int sub=8;
constexpr float dt=1.f/(24*sub), p=dt/cell;
template<class T> T *block(int n) {
 auto *b=(T*)aligned_alloc(64,(sizeof(T)*n+63)/64*64);
 assert(b);memset(b,0,n*sizeof(T));return b;
}
struct Fields{
 float *h,*u,*v,*s;
 Fields():h(block<float>(size0)),u(block<float>(size0)),v(block<float>(size0)),s(block<float>(size0)){}
};
static float *z,*abyss;
template<int dim,int side> __attribute__((always_inline))
inline void exchange(Fields const& t, int i, float& fh,float& fu,float& fv){
 constexpr int diff=dim==0 ? side : side*nx;
 const int j=i+diff;
 float a=t.u[i],b=t.v[i],c=t.u[j],d=t.v[j];
 float gap=z[i]-z[j];
 float depth=max(0.f,t.h[i]+min(0.f,gap));
 float deep=max(0.f,t.h[j]-max(0.f,gap));
 float local=max(t.s[i],t.s[j]);
 float transport=depth*(float(side)*(dim==0 ? a:b)+local);
 float incoming=deep*(float(side)*(dim==0 ? c:d)-local);
 float hydro=.25f*g*side*(deep-depth)*(deep+depth);
 fh+=.5f*(transport+incoming);
 fu+=.5f*(a*transport+c*incoming)+(dim==0 ? hydro:0.f);
 fv+=.5f*(b*transport+d*incoming)+(dim==1 ? hydro:0.f);
}
static float forces[nwave][5];
static float cx[nwave][driver],sx[nwave][driver],cy[nwave][ny],sy[nwave][ny],cosang[nwave],sinang[nwave],force_strength[driver];
inline float limited(float a,float maxval=1.f){return min(maxval,max(0.f,a));}
inline float box_smooth(float a){float b=limited(a);return b*b*(3.f-2.f*b);}
void prepare(){
 FILE *f=fopen("datum.f32","rb");assert(f);
 z=block<float>(size0);abyss=block<float>(size0);
 auto count=fread(z,sizeof(float),size0,f);assert(count==size0);fclose(f);
 f=fopen("wave.f32","rb");assert(f);assert(fread(forces,sizeof(forces),1,f)==1);fclose(f);
 for (int k=0;k<nwave;k++){
  float a=forces[k][0],b=forces[k][1],r=sqrt(a*a+b*b);
  cosang[k]=a/r;sinang[k]=b/r;
  for(int i=0;i<driver;i++) {
   float theta=(gx+(i+.5f)*cell)*a+forces[k][4];
   cx[k][i]=cos(theta);sx[k][i]=sin(theta);
  }
  for (int j=0;j<ny;j++){
   float theta=(gy+(j+.5f)*cell)*b;
   cy[k][j]=cos(theta);sy[k][j]=sin(theta);
  }
 }
 for (int x=0;x<driver;x++){
  float q=(driver-x-.5f)/driver;
  force_strength[x]=1.f-exp(-dt*7.654f*powf(q,3.084f));
 }
 for(int y=0;y<ny;y++){
  float margin=min(y,ny-1-y)*cell;
  for (int x=0;x<nx;x++){
   float absorb=1.151f*box_smooth((11.6f-margin)/11.6f)+1.847f*box_smooth((x-(nx-34))/34.f);
   abyss[y*nx+x]=exp(-dt*absorb);
  }
 }
}
inline void solve(Fields const& a, Fields& b,int y){
 int row=y*nx;
 float * __restrict bh=b.h,* __restrict bu=b.u,* __restrict bv=b.v,* __restrict bs=b.s;
 #pragma omp simd
 for (int i=row+1;i<row+nx-1;i++){
  float acc=0.,ud=0.,vd=0.;
  exchange<0,1>(a,i,acc,ud,vd);
  exchange<0,-1>(a,i,acc,ud,vd);
  exchange<1,1>(a,i,acc,ud,vd);
  exchange<1,-1>(a,i,acc,ud,vd);
  float h=max(0.f,a.h[i]-p*acc);
  float inv=(h>.002915f ? 1.f/max(.00761f,h):0.f);
  float u=(a.h[i]*a.u[i]-p*ud)*inv;
  float v=(a.h[i]*a.v[i]-p*vd)*inv;
  float speed=sqrt(u*u+v*v+1.e-9f);
  float drag=1.f/(1.+dt*(.00322f+.0091f*speed/(.047f+h)));
  float atten=min(drag,8.191f/max(speed,.1f))*abyss[i];
  u*=atten;v*=atten;
  float bdl=abyss[i];
  h=h*bdl+(1.f-bdl)*max(-z[i],0.f);
  bh[i]=h;bu[i]=u;bv[i]=v;bs[i]=sqrt(g*h)+max(abs(u),abs(v));
 }
}
inline void force(Fields& a,int j,const float* tx,const float* ty,float gain){
 alignas(64) float hh[driver]={},uu[driver]={},vv[driver]={};
 for (int k=0;k<nwave;k++) {
  float sine=(sy[k][j]*tx[k]-cy[k][j]*ty[k]);
  float cosine=(cy[k][j]*tx[k]+sy[k][j]*ty[k]);
  #pragma omp simd
  for(int x=0;x<driver;x++){
   float e=cosine*cx[k][x]-sine*sx[k][x];
   hh[x]+=e;uu[x]+=e*cosang[k];vv[x]+=e*sinang[k];
  }
 }
 #pragma omp simd
 for(int x=0;x<driver;x++){
  int i=j*nx+x;
  float w=force_strength[x];
  float kd=hh[x]+.0218f*(hh[x]*hh[x]-.565f*gain*gain);
  float v=sqrt(g/max(2.84f,-z[i]));
  float h=a.h[i]+w*(max(0.f,kd-z[i])-a.h[i]);
  float u=a.u[i]+w*(uu[x]*v-a.u[i]);
  float r=a.v[i]+w*(vv[x]*v-a.v[i]);
  a.h[i]=h;a.u[i]=u;a.v[i]=r;a.s[i]=sqrt(g*h)+max(abs(u),abs(r));
 }
}
inline void copycell(Fields& f,int to,int fr){
 float h=f.h[fr]>1.e-5f ? max(0.f,f.h[fr]+z[fr]-z[to]):0.f;
 f.h[to]=h;f.u[to]=f.u[fr];f.v[to]=f.v[fr];
 f.s[to]=f.s[fr];
}
unsigned short* ex;
float stats(Fields& a, const int index,const int save,int write_file){
 float maxh=0.f, top=0.f, vmax=0.f, uv=0.f;
 double avg=0.,sumof=0.;int howmany=0;
 #pragma omp parallel for reduction(max:maxh,top,vmax,uv) reduction(+:avg,sumof,howmany)
 for(int y=0;y<ny;y++){
  for(int x=0;x<nx;x++){
   int i=y*nx+x;
   float h=a.h[i],u=a.u[i],v=a.v[i],eta=h+z[i];
   float speed=sqrt(u*u+v*v);
   maxh=max(maxh,h);
   float q=0.f;
   if (h>.017f) {
    top=max(top,eta);vmax=max(vmax,speed);
    if (eta<20.f && x>driver+20&&x<nx-3&&y>2&&y<ny-3){
     float dx=a.u[i-2]-a.u[i+2],dy=a.v[i-2*nx]-a.v[i+2*nx];
     q=max(0.f,(dx+dy)*.25f/cell);
    }
    if (x>350&&x<726&&y>536&&y<1091&&z[i]<-1.6f){avg+=eta;sumof+=eta*eta;howmany++;}
   }
   if(write_file){
    ex[i*4]=_cvtss_sh(h,0);ex[i*4+1]=_cvtss_sh(u,0);ex[i*4+2]=_cvtss_sh(v,0);ex[i*4+3]=_cvtss_sh(q,0);
   }
  }
 }
 if(write_file){
  char path[100];snprintf(path,sizeof(path),"buf/%04d.fp16",index-save);
  FILE *out=fopen(path,"wb");assert(out);size_t items=fwrite(ex,8,size0,out);assert(items==size0);fclose(out);
 }
 assert(howmany>0 && maxh<16.f && top<10.f);
 if(index%24==0)printf("At %02d s: highest wave %.3f, speed %.3f, depth %.3f. Central channel mean %.3f, RMS %.3f",index/24,top,vmax,maxh,avg/howmany,sqrt(sumof/howmany));
 return top;
}
int main(int argc,char**argv){
 setbuf(stdout,nullptr);
 int steps=argc>1 ? int(24*atof(argv[1])):24*48,save=argc>2 ? int(24*atof(argv[2])):24*21;
 float scale=argc>3?atof(argv[3]):1.f;
 prepare();
 Fields A,B;
 ex=block<unsigned short>(size0*4);
 for(int i=0;i<size0;i++){A.h[i]=max(0.f,-z[i]);A.s[i]=sqrt(g*A.h[i]);}
 printf("Point Lobos. %d x %d at %.4f m. %d threads, %.5f s timestep.\n",nx,ny,cell,omp_get_max_threads(),dt);
 auto start=chrono::steady_clock::now();
 for (int cycle=0;cycle<=steps;cycle++){
  if(cycle%24==0 || cycle>=save){
   stats(A,cycle,save,cycle>=save);
   if(cycle%24==0) {
    double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();
    printf(". Elapsed %.2f s, %.3f s per simulated sec.\n",elapsed,elapsed*24/max(1,cycle));
   }
  }
  if(cycle==steps)break;
  for (int step=0;step<sub;step++){
   float tx[nwave],ty[nwave],time=(cycle*sub+step)*dt;
   float gain=box_smooth(time*.313f)*scale;
   for (int k=0;k<nwave;k++){
    float w=forces[k][2]*time;tx[k]=cosf(w)*gain*forces[k][3];ty[k]=sinf(w)*gain*forces[k][3];
   }
   #pragma omp parallel for schedule(static)
   for (int j=1;j<ny-1;j++) {
    solve(A,B,j);
    copycell(B,j*nx,j*nx+1);
    force(B,j,tx,ty,gain);
    copycell(B,j*nx+nx-1,j*nx+nx-2);
   }
   for(int x=0;x<nx;x++){
    copycell(B,x,x+nx);
    copycell(B,(ny-1)*nx+x,(ny-2)*nx+x);
   }
   std::swap(A,B);
  }
 }
}
