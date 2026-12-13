#include <stdlib.h>
#include <string.h>
#include <math.h>
void raster (int n,int *tris,float *vertices,float *lit,int h,int w,float *img,float *depth) {
    for(int i=0;i<n;i++){
        int j=3*i;
        float *a=vertices+3*tris[j], *b=vertices+3*tris[j+1], *c=vertices+3*tris[j+2];
        int x0=fmaxf(0,fminf(a[0],fminf(b[0],c[0]))), x1=fminf(w,ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))));
        int y0=fmaxf(0,fminf(a[1],fminf(b[1],c[1]))), y1=fminf(h,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
        float ax=b[0]-a[0],ay=b[1]-a[1],bx=c[0]-a[0],by=c[1]-a[1],det=ax*by-ay*bx;
        if(fabsf(det)<1e-7f) continue;
        for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++){
            float px=x+.5f-a[0],py=y+.5f-a[1];
            float u=(px*by-py*bx)/det,v=(py*ax-px*ay)/det;
            if(u<0||v<0||u+v>1.000001f)continue;
            int k=y*w+x;float z=(1-u-v)*a[2]+u*b[2]+v*c[2];
            if(z>=depth[k])continue;
            depth[k]=z;
            for(int c=0;c<3;c++)img[3*k+c]=(1-u-v)*lit[3*j+c]+u*lit[3*(j+1)+c]+v*lit[3*(j+2)+c];
        }
    }
}
