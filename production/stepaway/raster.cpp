#include <cmath>
#include <algorithm>
#include <vector>
extern "C" void draw(const double *v, const int *tri, const float *colors, const int count, int width,int height, unsigned char *rgb){
    std::vector<float> zbuf(width*height,1.e10f);
    for(int i=0;i<count;i++){
        const double *A=v+3*tri[3*i],*B=v+3*tri[3*i+1],*C=v+3*tri[3*i+2];
        const int x0=std::max(0,(int)std::floor(std::min(std::min(A[0],B[0]),C[0]))),
                  x1=std::min(width-1,(int)std::ceil(std::max(std::max(A[0],B[0]),C[0]))),
                  y0=std::max(0,(int)std::floor(std::min(std::min(A[1],B[1]),C[1]))),
                  y1=std::min(height-1,(int)std::ceil(std::max(std::max(A[1],B[1]),C[1])));
        if(x1<x0||y1<y0)continue;
        double ax=B[0]-A[0],ay=B[1]-A[1],az=B[2]-A[2],bx=C[0]-A[0],by=C[1]-A[1],bz=C[2]-A[2];
        double nx=ay*bz-az*by, ny=az*bx-ax*bz, nz=ax*by-ay*bx;
        if(std::abs(nz)<1e-11)continue;
        double inverseNormal=(nz<0?1.:-1.)/std::sqrt(nx*nx+ny*ny+nz*nz);
        double fac=.49+.55*std::max(0.,inverseNormal*(-.28*nx-.74*ny-.61*nz))-.12*nz*inverseNormal;
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++) {
            double t=x+.5-A[0],s=y+.5-A[1];
            double q=(t*by-s*bx)/nz, r=(ax*s-ay*t)/nz;
            if(q<0||r<0||q+r>1)continue;
            double z=A[2]+q*az+r*bz;
            int k=y*width+x;
            if(z<zbuf[k]){
                zbuf[k]=z;
                for(int c=0;c<3;c++)rgb[k*3+c]=std::min(255.,colors[3*i+c]*fac);
            }
        }
    }
}
