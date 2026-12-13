#include <algorithm>
#include <cmath>
using namespace std;
extern "C" void draw(int w, int h, int count, const int *triangles, const float *pts, const float *paint, unsigned char *out, float *depth) {
    for (int k=0;k<count;k++) {
        const int *idx=triangles+k*3;
        const float *a=pts+4*idx[0], *b=pts+4*idx[1], *c=pts+4*idx[2];
        float dx=b[0]-a[0], dy=b[1]-a[1], ex=c[0]-a[0], ey=c[1]-a[1], d=dx*ey-dy*ex;
        if (abs(d)<1.e-9f) continue;
        int x0=max(0,int(floor(min(a[0],min(b[0],c[0]))))),x1=min(w-1,int(ceil(max(a[0],max(b[0],c[0])))));
        int y0=max(0,int(floor(min(a[1],min(b[1],c[1]))))),y1=min(h-1,int(ceil(max(a[1],max(b[1],c[1])))));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++) {
           float t=((x-a[0])*ey-(y-a[1])*ex)/d, u=((y-a[1])*dx-(x-a[0])*dy)/d, s=1-t-u;
           if(t<0||u<0||s<0)continue;
           int i=y*w+x;
           float z=a[2]*s+b[2]*t+c[2]*u;
           if(z>=depth[i])continue;
           depth[i]=z;
           float f=a[3]*s+b[3]*t+c[3]*u;
           for(int j=0;j<3;j++)out[i*3+j]=(unsigned char)min(255.f,max(0.f,paint[k*3+j]*f));
        }
    }
}
