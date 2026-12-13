// Narrow, free-surface FLIP tank for locally resolved water entries.
// Units of length in the grid are cells. Velocities in m/s. Collider coordinates in metres.
#include <cuda_runtime.h>
#include <cstdio>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
constexpr int block=256;
constexpr int NF=32;
struct float6 {float3 p;float3 v;};
struct caps {float4 a,b; float4 va,vb;};
struct spec {int X,Y,Z,U,Z0,N,P,npc; float dx,id,dt,k,flip; int bodies; float4 orig;};
__constant__ spec g;
__constant__ caps bars[NF];
struct Cell {float u,v,w;};
struct Idx {int3 a;int i;};
struct sys {
  float4 *pos,*vel,*sum,*w,*grid,*init,*cvel,*surf;
  float2 *eq;
  float *press;
  int *flags;
};
static sys d;
static spec host;
static std::vector<void*> memory;
static int debug=0;
#define cudaCheck(x) do{cudaError_t ret=(x);if(ret!=cudaSuccess){fprintf(stderr,"CUDA failure, %s:%d   %s\n",__FILE__,__LINE__,cudaGetErrorString(ret));return int(ret);}}while(false)
#define B(n) (((n)+block-1)/block)
#define D __forceinline__ __device__
D float3 v3(float a,float b,float c){return make_float3(a,b,c);}
D float3 xy(float4 a){return v3(a.x,a.y,a.z);}
D float4 v4(float3 a,float d=0.f){return make_float4(a.x,a.y,a.z,d);}
D float3 operator+(float3 a,float3 b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}
D float3 operator-(float3 a,float3 b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
D float3 operator*(float3 a,float b){return v3(a.x*b,a.y*b,a.z*b);}
D float3 operator/(float3 a,float b){return a*(1.f/b);}
D float dot(float3 a,float3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
D float len2(float3 a){return dot(a,a);}
D float len(float3 a){return sqrtf(len2(a));}
D float sat(float a){return fminf(fmaxf(a,0.f),1.f);}
D float cl(float a,float lo,float hi){return fminf(fmaxf(a,lo),hi);}
D int gid(){return blockDim.x*blockIdx.x+threadIdx.x;}
D int toidx(int x,int y,int z){return x+g.X*y+g.U*z;}
D int3 from(int i){int x=i%g.X;int y=i/g.X;return make_int3(x,y%g.Y,y/g.Y);}
D int3 fix(float3 p){return make_int3((int)p.x,(int)p.y,(int)p.z);}
D float3 xyz(int3 a){return v3(a.x,a.y,a.z);}
D int flat(int3 a){return toidx(a.x,a.y,a.z);}
D float3 minus(float3 p,float u){return v3(p.x-u,p.y-u,p.z-u);}
D float noise(unsigned int &i){
  i^=i>>16U;i*=0x7feb352du;i^=i>>15U;i*=0x846ca68bu;i^=i>>16U;
  return (float(i & 16777215U)*(1.f/16777216.f));
}
D float3 loc(float3 p){return p*g.dx+xy(g.orig);}
__global__ void setup(sys s){
 int id=gid();
 if(id<g.P){
   int t=id/g.npc;
   int x=t%(g.X-4)+2; int q=t/(g.X-4); int y=q%(g.Y-4)+2; int z=q/(g.Y-4)+2;
   int i=id%g.npc; unsigned r=id+45374;
   float3 jitter=v3(noise(r)-.5f,noise(r)-.5f,noise(r)-.5f)*.16f;
   float3 p=v3(x+.25f+.5f*(i&1),y+.25f+.5f*(i>>1&1),z+.25f+.5f*((i>>2)^(g.npc==4?(i^(i>>1))&1:0)));
   // Four tetrahedrally placed samples or eight full octants.
   if(g.npc==4&&((x+y+z)&1))p.z=z+1.f-(p.z-z);
   s.pos[id]=v4(p+jitter);s.vel[id]=make_float4(0,0,0,0);
 }
 if(id<g.N){
   s.press[id]=9.81f*g.dt*fmaxf(0.f,g.Z0-id/g.U);
 }
}
__global__ void reset(sys s){
 int i=gid();if(i>=g.N)return;
 s.sum[i]=make_float4(0,0,0,0);s.w[i]=make_float4(0,0,0,0);
 int3 j=from(i);
 int wall=j.x<2||j.y<2||j.z<2||j.x>=g.X-2||j.y>=g.Y-2||j.z>=g.Z-2;
 s.flags[i]=wall?3:0;
 ((unsigned long long*)s.surf)[i]=~0ull;
 s.cvel[i]=make_float4(0.f,0.f,0.f,3.7f);
}
template<int axis> D void splat(sys s,float3 p,float val){
 p=minus(p,.5f);
 if constexpr(axis==0)p.x+=.5f;
 if constexpr(axis==1)p.y+=.5f;
 if constexpr(axis==2)p.z+=.5f;
 int3 cell=fix(p); int idx=flat(cell); float3 f=p-xyz(cell);
 for(int t=0;t<8;t++){
   float w=(t&1?f.x:1-f.x)*(t&2?f.y:1-f.y)*(t&4?f.z:1-f.z);
   int k=idx+(t&1)+(t&2?g.X:0)+(t&4?g.U:0);
   atomicAdd((float*)&s.w[k]+axis,w);atomicAdd((float*)&s.sum[k]+axis,w*val);
 }
}
__global__ void p2g(sys s){
 int id=gid();if(id>=g.P)return;
 float3 p=xy(s.pos[id]),v=xy(s.vel[id]);if(p.x<0.f)return;
 s.flags[flat(fix(p))]=1;
 splat<0>(s,p,v.x);splat<1>(s,p,v.y);splat<2>(s,p,v.z);
}
D float distance(float3 p,float3 &vel,float3 &normal){
 float dist=1e3f;
 for(int c=0;c<g.bodies;c++){
  caps b=bars[c];
  float3 a=xy(b.a),t=xy(b.b)-a;
  float proj=sat(dot(p-a,t)/fmaxf(dot(t,t),1.e-8f));
  float3 d=p-(a+t*proj);
  float r=b.a.w+(b.b.w-b.a.w)*proj;
  float ell=sqrtf(dot(d,d)+1.e-10f);
  if(ell-r<dist){
    dist=ell-r;
    vel=xy(b.va)+(xy(b.vb)-xy(b.va))*proj;
    normal=d/ell;
  }
 }
 return dist;
}
#include "../clothes.cu"
#include "channels.cu"
__global__ void exclude(sys s){
 int i=gid(); if(i>=g.P)return;
 float3 p=xy(s.pos[i]),bv=v3(0,0,0),normal=bv;
 if(distance(loc(p),bv,normal)<0.f)s.pos[i].x=-100.f;
}
__global__ void mark(sys s,int3 a,int3 r){
 int id=gid();int x=a.x+id%r.x,y=a.y+(id/r.x)%r.y,z=a.z+id/(r.x*r.y);
 if(z>=a.z+r.z)return;
 int i=toidx(x,y,z);
 float3 p=loc(v3(x+.5f,y+.5f,z+.5f));
 float3 vel=v3(0,0,0),normal=vel;
 float dist=distance(p,vel,normal);
 if(dist<0.f)s.flags[i]=2;
 s.cvel[i]=v4(vel,dist*g.id);
}
D float face(sys s,int i,int j,int a,int m,int n,float val,float wt){
 // Closed faces inherit the velocity of the impermeable, moving boundary.
 if(m==3||n==3)return 0;
 if(m==2)return *((float*)&s.cvel[i]+a);
 if(n==2)return *((float*)&s.cvel[j]+a);
 return wt>.00001f?val/wt:0.f;
}
__global__ void normalize(sys s){
 int i=gid();
 if(i>=g.N||i<g.U)return;
 int m=s.flags[i],mx=s.flags[i-1],my=s.flags[i-g.X],mz=s.flags[i-g.U];
 float4 val=s.sum[i],w=s.w[i];
 float3 v=v3(face(s,i,i-1,0,m,mx,val.x,w.x),face(s,i,i-g.X,1,m,my,val.y,w.y),face(s,i,i-g.U,2,m,mz,val.z,w.z));
 s.init[i]=v4(v);
 if(m<2&&mz<2&&(m==1||mz==1||w.z>.0001f))v.z-=9.81f*g.dt;
 s.grid[i]=v4(v);
}
D float field(sys s,int i,int d){return (s.flags[i+d]<2?1.f:0.f);}
__global__ void rhs(sys s){
 int i=gid();if(i>=g.N)return;
 if(s.flags[i]!=1){s.eq[i]=make_float2(0,0);s.press[i]=0;return;}
 float4 v=s.grid[i];int X=g.X,Y=g.U;
 float d=s.grid[i+1].x-v.x+s.grid[i+X].y-v.y+s.grid[i+Y].z-v.z;
 float diag=field(s,i,1)+field(s,i,-1)+field(s,i,X)+field(s,i,-X)+field(s,i,Y)+field(s,i,-Y);
 float4 w=s.w[i];
 float rho=(w.x+w.y+w.z+s.w[i+1].x+s.w[i+X].y+s.w[i+Y].z)/(6.f*g.npc);
 float loss=fmaxf(rho-1.077f,0.f);
 s.eq[i]=make_float2(-d+fminf(.43f,loss*.078f/g.k),1.f/fmaxf(diag,1.f));
 s.press[i]*=.988f;
}
__global__ void relax(sys s,int pass,float omega){
 int id=gid()*2;if(id>=g.N)return;
 int X=g.X,Y=g.U;
 int i=id+((pass^(id/X)^(id/Y))&1);
 float2 f=s.eq[i];if(f.y<=0)return;
 float q=s.press[i+1]+s.press[i-1]+s.press[i+X]+s.press[i-X]+s.press[i+Y]+s.press[i-Y];
 float p=s.press[i];
 s.press[i]=p+omega*((q+f.x)*f.y-p);
}
__global__ void project(sys s){
 int i=gid();if(i>=g.N||i<g.U)return;
 float p=s.press[i];
 int m=s.flags[i];
 float4 v=s.grid[i];
 if(m<2){
   if(s.flags[i-1]<2)v.x+=s.press[i-1]-p;
   if(s.flags[i-g.X]<2)v.y+=s.press[i-g.X]-p;
   if(s.flags[i-g.U]<2)v.z+=s.press[i-g.U]-p;
 }
 s.grid[i]=v;
 s.sum[i]=v4(xy(v)-xy(s.init[i]));
}
template<int axis> D float2 fetch(sys s,float3 p){
 p=minus(p,.5f);
 if constexpr(axis==0)p.x+=.5f;
 if constexpr(axis==1)p.y+=.5f;
 if constexpr(axis==2)p.z+=.5f;
 int3 cell=fix(p);int idx=flat(cell);float3 f=p-xyz(cell);
 float a=0,b=0;
 for(int t=0;t<8;t++){
   float w=(t&1?f.x:1-f.x)*(t&2?f.y:1-f.y)*(t&4?f.z:1-f.z);
   int k=idx+(t&1)+(t&2?g.X:0)+(t&4?g.U:0);
   a+=w*(((float*)&s.grid[k])[axis]);b+=w*(((float*)&s.sum[k])[axis]);
 }
 return make_float2(a,b);
}
D float sponge(float3 p){
 float x=fminf(p.x-2.f,g.X-2.f-p.x);float y=fminf(p.y-2.f,g.Y-2.f-p.y);
 float w=sat(1.f-fminf(fminf(x,y),p.z-2.f)*g.dx*1.808f);
 return 1.f-g.dt*11.f*w*w;
}
__global__ void transfer(sys s,int3 a,int3 n,float vmax){
 int id=gid();if(id>=g.P)return;
 float4 prev=s.vel[id];float3 p=xy(s.pos[id]);if(p.x<0.f)return;
 float2 u=fetch<0>(s,p),v=fetch<1>(s,p),w=fetch<2>(s,p);
 float3 pic=v3(u.x,v.x,w.x);
 float3 fl=xy(prev)+v3(u.y,v.y,w.y);
 float3 vel=pic+(fl-pic)*g.flip;
 float foam=prev.w*(1.f-.742f*g.dt);
 int i=flat(fix(p));
 float4 wt=s.w[i];
 float turbulence=len2(fl-pic);
 float strength=len2(vel);
 float nearfree=sat((1.08f-(wt.x+wt.y+wt.z)/(3.f*g.npc))*2.3f);
 float birth=sat(.074f*(strength-.44f)+.248f*turbulence)*nearfree;
 foam=fmaxf(foam,birth);
 vel=vel*sponge(p);
 float3 adv=pic+(vel-pic)*.096f;
 float3 next=p+adv*g.k;
 if(next.x>a.x&&next.x<a.x+n.x&&next.y>a.y&&next.y<a.y+n.y&&next.z>a.z&&next.z<a.z+n.z){
   float4 hit=s.cvel[flat(fix(next))];
   if(hit.w<1.65f){
    float3 bv=v3(0,0,0),normal=bv;
    float phi=clothPhi(s,next,bv,normal);
    if(phi<.077f*g.dx){
      next=next+normal*(.077f-phi*g.id);
      float3 rel=vel-bv;
      vel=vel-normal*fminf(0.f,dot(rel,normal))*.952f;
      if(len2(bv)>1.4)foam=fmaxf(foam,.37f);
    }
   }
 }
 float speed=len(vel);
 if(speed>vmax)vel=vel*(vmax/speed);
 next=v3(cl(next.x,2.001f,g.X-2.001f),cl(next.y,2.001f,g.Y-2.001f),cl(next.z,2.001f,g.Z-2.001f));
 if(next.x<2.01f||next.x>g.X-2.01f)vel.x=0;
 if(next.y<2.01f||next.y>g.Y-2.01f)vel.y=0;
 if(next.z<2.01f||next.z>g.Z-2.01f)vel.z=0;
 s.pos[id]=v4(next);
 s.vel[id]=v4(vel,foam);
}
__global__ void volume(sys s,int lo,int hi){
 int id=gid();if(id>=g.P)return;
 float3 p=minus(xy(s.pos[id]),.5f);
 if(p.x<0.f||p.z<lo-1.f||p.z>hi+1.f)return;
 float4 q=s.vel[id];
 int3 cell=fix(p);int idx=flat(cell);
 float3 f=p-xyz(cell);
 for(int j=0;j<8;j++){
  float wt=(j&1?f.x:1-f.x)*(j&2?f.y:1-f.y)*(j&4?f.z:1-f.z)/float(g.npc);
  int k=idx+(j&1)+(j&2?g.X:0)+(j&4?g.U:0);
  atomicAdd(&s.surf[k].x,wt);
  atomicAdd(&s.surf[k].y,wt*q.x);
  atomicAdd(&s.surf[k].z,wt*q.y);
  atomicAdd(&s.surf[k].w,wt*q.z);
  atomicAdd(&s.init[k].x,wt*q.w);
 }
}
__global__ void pack(sys s,int lo,int hi){
 int id=gid();
 if(id>=g.U*(hi-lo))return;
 int i=id+lo*g.U;
 ((float*)s.w)[id]=s.init[i].x;
}
#define alloc(k,n) {cudaCheck(cudaMalloc((void**)&d.k,sizeof(*d.k)*(n)));memory.push_back((void*)d.k);cudaCheck(cudaMemset(d.k,0,sizeof(*d.k)*(n)));}
extern "C" int create(int nx,int ny,int nz,int water,float dx,float dt,int npc,float alpha,float ox,float oy){
 int n=nx*ny*nz;int num=(nx-4)*(ny-4)*(water-2)*npc;
 host=spec{nx,ny,nz,nx*ny,water,n,num,npc,dx,1.f/dx,dt,dt/dx,alpha,0,make_float4(ox,oy,-dx*water,0)};
 cudaCheck(cudaMemcpyToSymbol(g,&host,sizeof(host)));
 alloc(pos,num);alloc(vel,num);alloc(sum,n);alloc(w,n);alloc(grid,n);alloc(init,n);alloc(press,n);alloc(flags,n);alloc(eq,n);alloc(cvel,n);alloc(surf,n);
 setup<<<B(std::max(n,num)),block>>>(d);
 cudaCheck(cudaDeviceSynchronize());
 return 0;
}
extern "C" int trim(const caps* bars0,int count){
 host.bodies=count;
 cudaCheck(cudaMemcpyToSymbol(g,&host,sizeof(host)));
 cudaCheck(cudaMemcpyToSymbol(bars,bars0,count*sizeof(caps)));
 exclude<<<B(host.P),block>>>(d);
 cudaCheck(cudaDeviceSynchronize());
 return 0;
}
extern "C" int step(const caps* bars0,int count,int iters,float omega,float vmax){
 host.bodies=count;
 int n=host.N;int particles=host.P;
 cudaCheck(cudaMemcpyToSymbol(g,&host,sizeof(host)));
 cudaCheck(cudaMemcpyToSymbol(bars,bars0,count*sizeof(caps)));
 reset<<<B(n),block>>>(d);
 p2g<<<B(particles),block>>>(d);
 float mn[3]={1e4,1e4,1e4},mx[3]={-1e4,-1e4,-1e4};int aa[3],rr[3];
 int bound[3]={host.X,host.Y,host.Z};
 for(int c=0;c<count;c++){
  for(float4 v:{bars0[c].a,bars0[c].b}){
   for(int i=0;i<3;i++){
    float x=((float*)&v)[i]-((float*)&host.orig)[i];
    mn[i]=fminf(mn[i],x-v.w-4*host.dx);
    mx[i]=fmaxf(mx[i],x+v.w+4*host.dx);
   }
  }
 }
 for(int a=0;a<3;a++){
  mn[a]=fminf(mn[a],bottom[a]-((float*)&host.orig)[a]-5*host.dx);
  mx[a]=fmaxf(mx[a],top[a]-((float*)&host.orig)[a]+5*host.dx);
  aa[a]=std::max(2,(int)floor(mn[a]/host.dx));int v=std::min(bound[a]-2,(int)ceil(mx[a]/host.dx));rr[a]=std::max(0,v-aa[a]);
 }
 int3 offset=make_int3(aa[0],aa[1],aa[2]),width=make_int3(rr[0],rr[1],rr[2]);
 int nb=rr[0]*rr[1]*rr[2];
 if(nb){
   if(swimmer.nf){
     projectTriangles<<<B(swimmer.nf),block>>>(d,swimmer);
     clothed<<<B(nb),block>>>(d,offset,width,swimmer);
     seamCheck<<<B(nb),block>>>(d,offset,width);
     joinSeams<<<B(nb),block>>>(d,offset,width);
   }else mark<<<B(nb),block>>>(d,offset,width);
 }
 if(iters<0)return 0;
 normalize<<<B(n),block>>>(d);
 rhs<<<B(n),block>>>(d);
 for(int k=0;k<iters;k++){
  relax<<<B(n/2),block>>>(d,0,omega);
  relax<<<B(n/2),block>>>(d,1,omega);
 }
 project<<<B(n),block>>>(d);
 transfer<<<B(particles),block>>>(d,offset,width,vmax);
 static unsigned int index=0;
 if(nb){
  index++;
  cudaCheck(cudaMemset(d.surf,0,sizeof(int)));
  survey<<<B(particles),block>>>(d,offset,width);
  distribute<<<B(listLimit),block>>>(d,offset,width,index);
 }
 cudaCheck(cudaGetLastError());
 if(debug)cudaCheck(cudaDeviceSynchronize());
 return 0;
}
extern "C" int extract(int lo,int hi,float4 *out,float *foam){
 int n=host.N,u=host.U;
 cudaCheck(cudaMemset(d.surf,0,sizeof(float4)*n));
 cudaCheck(cudaMemset(d.init,0,sizeof(float4)*n));
 volume<<<B(host.P),block>>>(d,lo,hi);
 pack<<<B((hi-lo)*u),block>>>(d,lo,hi);
 cudaCheck(cudaMemcpy(out,d.surf+lo*u,(hi-lo)*u*sizeof(float4),cudaMemcpyDeviceToHost));
 cudaCheck(cudaMemcpy(foam,d.w,(hi-lo)*u*sizeof(float),cudaMemcpyDeviceToHost));
 return 0;
}
extern "C" int closeTank(){
 for(auto ptr:memory){cudaCheck(cudaFree(ptr));}
 memory.clear();return 0;
}

extern "C" int readContact(float4* dest,int z,int count){
 if(z<0||z+count>host.Z)return 1;
 cudaCheck(cudaMemcpy(dest,d.cvel+z*host.U,host.U*count*sizeof(float4),cudaMemcpyDeviceToHost));
 return 0;
}
