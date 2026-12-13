// CPU z buffer for projected meshes and the clearance plane in diagnostics.
#include <cmath>
#include <algorithm>
#include <cstdint>
extern "C" void shade(int w,int h,int n,const float* projected,const int32_t* idx,const float* rgb,const float* elev,unsigned char* image,float* depth,int mode) {
 for(int i=0;i<n;i++){
  const int32_t* t=idx+3*i;
  const float *a=projected+3*t[0],*b=projected+3*t[1],*c=projected+3*t[2];
  if(a[2]<.02f||b[2]<.02f||c[2]<.02f) continue;
  float x1=b[0]-a[0],y1=b[1]-a[1],x2=c[0]-a[0],y2=c[1]-a[1],det=(x1*y2-x2*y1);
  if(std::abs(det)<.0005f)continue;
  int loX=std::max(0,(int)std::floor(std::min({a[0],b[0],c[0]}))),hiX=std::min(w-1,(int)std::ceil(std::max({a[0],b[0],c[0]})));
  int loY=std::max(0,(int)std::floor(std::min({a[1],b[1],c[1]}))),hiY=std::min(h-1,(int)std::ceil(std::max({a[1],b[1],c[1]})));
  for(int yy=loY; yy<=hiY; yy++)for(int xx=loX;xx<=hiX;xx++) {
    float dx=(xx+.5f)-a[0],dy=(yy+.5f)-a[1];
    float u=(dx*y2-dy*x2)/det, v=(dy*x1-dx*y1)/det, r=1.-u-v;
    if(u<0||v<0||r<0)continue;
    float height=r*elev[t[0]]+u*elev[t[1]]+v*elev[t[2]];
    if((mode==1&&height>0)||(mode==2&&height<0))continue;
    int k=yy*w+xx;
    float d=r*a[2]+u*b[2]+v*c[2];
    if(depth[k]<=d)continue;
    depth[k]=d;
    for(int ch=0;ch<3;ch++){
      float val=(rgb[3*t[0]+ch]*r+rgb[3*t[1]+ch]*u+rgb[3*t[2]+ch]*v);
      if(mode==4&&height<0){float k=std::exp(height*1.8f);val=val*(.7f*k)+(ch==2?28.f:129.f)*(1.f-.72f*k);}
      if(mode==3&&height>0)val=val*.55f+(ch==2?139:41);
      if(mode==3&&std::abs(height)<.004f)val=ch==2?38:252;
      image[3*k+ch]=std::min(255,std::max(0,(int)val));
    }
  }
 }
}
