#include <math.h>
#include <stdlib.h>
#define N 316
#define NN (N*N)
#define RES 1.
static float layers[2][NN];
static void render(float V[][3],int n,int T[][3],int side) {
  float *layer=layers[side];int sign=side?1:-1;
  for(int i=0;i<NN;i++)layer[i] = -1.e5;
  for(int i=0;i<n;i++){
    float *a=V[T[i][0]],*b=V[T[i][1]],*c=V[T[i][2]];
    float x0=(a[1]+231.f)*RES,y0=(a[2]+76.f)*RES;
    float ux=(b[1]-a[1])*RES,uy=(b[2]-a[2])*RES,uh=(b[0]-a[0]);
    float vx=(c[1]-a[1])*RES,vy=(c[2]-a[2])*RES,vh=(c[0]-a[0]);
    float det=ux*vy-uy*vx;
    if(fabsf(det)<1.e-5)continue;
    float inv=1/det;
    int x1=ceilf(fmaxf(x0+fminf(fminf(ux,vx),0.f),0.f)),x2=fminf(x0+fmaxf(fmaxf(ux,vx),0.f),N-1);
    int y1=ceilf(fmaxf(y0+fminf(fminf(uy,vy),0.f),0.f)),y2=fminf(y0+fmaxf(fmaxf(uy,vy),0.f),N-1);
    for(int y=y1;y<=y2;y++)for(int x=x1;x<=x2;x++){
      float s=((x-x0)*vy-(y-y0)*vx)*inv,t=((y-y0)*ux-(x-x0)*uy)*inv;
      if(s>=0.f&&t>=0.f&&s+t<=1.f){
        int j=y*N+x;
        float h=sign*(a[0]+uh*s+vh*t);
        if(layer[j]<h)layer[j]=h;
      }
    }
  }
}
void contact(float V[][3],int n,int T[][3],float W[][3],int m,int U[][3],float *output){
  render(V,n,T,0);render(W,m,U,1);
  float max=-10000.f;
  for(int j=0;j<NN;j++){
    float p=layers[0][j]+layers[1][j];
    if(max<p)max=p;
  }
  float score=0.f,xc=0.f,yc=0.f,yy=0.f,xx=0.f;
  for(int j=0;j<NN;j++){
    float d=max-layers[0][j]-layers[1][j];
    if(d>18.)continue;
    float x=(j%N)/RES-231.f,y=(j/N)/RES-76.f;
    float w=expf(-.26*d);
    score+=w; xc+=x*w;yc+=y*w;xx+=x*x*w;yy+=y*y*w;
  }
  output[0]=max;
  output[1]=score;
  output[2]=xc/score;output[3]=yc/score;
  output[4]=sqrtf(fabsf((xx+yy)/score-(output[2]*output[2]+output[3]*output[3])));
}
