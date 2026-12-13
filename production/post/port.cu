/*
  Surface of water left on a flat camera port, seen with a finite entrance pupil.
  All lengths are millimetres. Sensor coordinates point right and down. The z axis
  points out into the room. A dry, optically parallel port returns exactly the input.
*/
#include <cuda_runtime.h>
#include <stdint.h>
#include <cstdio>
#include <cmath>
__device__ __forceinline__ float mixf(float a,float b,float t){return fmaf(b-a,t,a);}
__device__ __forceinline__ float2 mix2(float2 a,float2 b,float t){
 return make_float2(mixf(a.x,b.x,t),mixf(a.y,b.y,t));
}
__device__ __forceinline__ float3 mix3(float3 a,float3 b,float t){
 return make_float3(mixf(a.x,b.x,t),mixf(a.y,b.y,t),mixf(a.z,b.z,t));
}
__device__ __forceinline__ float2 lookup(const float2 *a,int w,int h,float x,float y){
 x=fminf(fmaxf(0,x),w-1.002f); y=fminf(fmaxf(0,y),h-1.002f);
 int j=int(x),k=int(y); float tx=x-j,ty=y-k;
 const float2 *c=a+j+k*w;
 return mix2(mix2(c[0],c[1],tx),mix2(c[w],c[w+1],tx),ty);
}
__device__ __forceinline__ float3 bilinear(const float3 *a,int w,int h,float x,float y){
 // Fold a small overscan strip smoothly where the angular offset would leave the sensor.
 x=fabsf(x);y=fabsf(y);
 x=(w-1)-fabsf(w-1-x); y=(h-1)-fabsf(h-1-y);
 x=fminf(fmaxf(.001f,x),w-1.002f);y=fminf(fmaxf(.001f,y),h-1.002f);
 int j=int(x),k=int(y);float tx=x-j,ty=y-k;
 const float3 *c=a+j+k*w;
 return mix3(mix3(c[0],c[1],tx),mix3(c[w],c[w+1],tx),ty);
}
struct Camera{
 int height,width,ys,xs,mb,n;
 float fl,dist,focus,dp,dr,weight,eta;
};
__global__ void trace(const float3 *__restrict__ in,float3 *__restrict__ out,
                      const float2 *__restrict__ grad,const unsigned char *__restrict__ active,
                      const float2 *__restrict__ points,Camera c){
 int j=blockIdx.x*blockDim.x+threadIdx.x;
 int k=blockIdx.y*blockDim.y+threadIdx.y;
 if(j>=c.width||k>=c.height)return;
 int index=k*c.width+j;
 float3 orig=in[index];
 float flpx=c.width/36.0f*c.fl;
 float u=(j+.5f-.5f*c.width)/flpx,v=(k+.5f-.5f*c.height)/flpx;
 float x=u*c.dist/c.dp+.5f*(c.xs-1),y=v*c.dist/c.dp+.5f*(c.ys-1);
 if(x<1.f||y<1.f||x>c.xs-2||y>c.ys-2||active[__float2int_rn(y)*c.xs+__float2int_rn(x)]==0){
   out[index]=orig;return;
 }
 const float f=(1.f-c.dist/c.focus);
 const float p=c.dr*f/c.dp;
 const float s=1.f;
 float iz=rsqrtf(s+u*u+v*v),nx=u*iz,ny=v*iz;
 float excess=c.eta*c.eta-1.f;
 float nz=sqrtf(excess+iz*iz);
 float lim=.133f*flpx;
 float3 value=make_float3(0,0,0);
 int lens=c.n*c.mb,lin=0;
 // Stratify the integral in time, then across the physical nine-blade aperture.
 for(int q=0;q<c.mb;++q){
   const float2 *m=grad+q*c.xs*c.ys;
   for(int i=0;i<c.n;++i){
     const float2 o=points[lin++];
     float2 h=lookup(m,c.xs,c.ys,x+p*o.x,y+p*o.y);
     if(h.x*h.x+h.y*h.y<5.e-11f)continue;
     // h = dh/dx,dh/dy of the water-air boundary. Refraction at the flat
     // inside surface was included in (nx,ny,nz). Apply vector Snell's law.
     float normal=rsqrtf(1.f+h.x*h.x+h.y*h.y);
     float angle=(nz-nx*h.x-ny*h.y)*normal;
     float d=angle*angle-excess;
     float e=(sqrtf(fmaxf(.025f,d))-angle)*normal;
     float depth=nz+e;
     float2 delta=make_float2(((nx-e*h.x)/depth-u)*flpx*f,((ny-e*h.y)/depth-v)*flpx*f);
     float length=delta.x*delta.x+delta.y*delta.y;
     if(length>lim*lim){
        float scale=lim*rsqrtf(length);
        delta.x*=scale;delta.y*=scale;
     }
     float3 got=bilinear(in,c.width,c.height,j+delta.x,k+delta.y);
     // Suppress stray light at near-grazing incidence.
     float transmission=1.f-.103f*__saturatef((.24f-d)*5.f);
     value.x+=got.x*transmission-orig.x;
     value.y+=got.y*transmission-orig.y;
     value.z+=got.z*transmission-orig.z;
   }
 }
 float m=c.weight/lens;
 out[index]=make_float3(fmaxf(0,orig.x+m*value.x),fmaxf(0,orig.y+m*value.y),fmaxf(0,orig.z+m*value.z));
}
#define CHECK(e) {err=(e);if(err!=cudaSuccess){fprintf(stderr,"Wet glass at line %d: %s\n",__LINE__,cudaGetErrorString(err));goto close;}}
extern "C" int wetglass(const float *neg,float *dst,const float *slope,const unsigned char *mask,const float *pupil,Camera c){
 cudaError_t err=cudaSuccess;
 float3 *a=nullptr,*b=nullptr;
 float2 *d=nullptr,*p=nullptr;
 unsigned char *k=nullptr;
 const size_t size=sizeof(float3)*c.width*c.height,sc=sizeof(float2)*c.xs*c.ys*c.mb,sp=sizeof(float2)*c.n*c.mb,sa=c.xs*c.ys;
 dim3 threads={32,8,1},blocks={(unsigned int)(c.width+31)/32,(unsigned int)(c.height+7)/8,1};
 CHECK(cudaMalloc(&a,size));CHECK(cudaMalloc(&b,size));CHECK(cudaMalloc(&d,sc));CHECK(cudaMalloc(&p,sp));CHECK(cudaMalloc(&k,sa));
 CHECK(cudaMemcpy(a,neg,size,cudaMemcpyHostToDevice));CHECK(cudaMemcpy(d,slope,sc,cudaMemcpyHostToDevice));
 CHECK(cudaMemcpy(k,mask,sa,cudaMemcpyHostToDevice));CHECK(cudaMemcpy(p,pupil,sp,cudaMemcpyHostToDevice));
 trace<<<blocks,threads>>>(a,b,d,k,p,c);
 CHECK(cudaGetLastError());CHECK(cudaDeviceSynchronize());
 CHECK(cudaMemcpy(dst,b,size,cudaMemcpyDeviceToHost));
 close:
 if(a)cudaFree(a);
 if(b)cudaFree(b);
 if(d)cudaFree(d);
 if(p)cudaFree(p);
 if(k)cudaFree(k);
 return (int)err;
}
