#include <algorithm>
#include <cmath>
#include <vector>
#include <array>
using namespace std;
struct P {float x,y,z;P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}P operator+(P b)const{return {x+b.x,y+b.y,z+b.z};}P operator*(float v)const{return {x*v,y*v,z*v};}};
struct E {int a,b;};
struct Profile {float d,x,y,z;};
extern "C" void shell(int nt,int nv,const P* verts,int ne,const E* edges,int nz,float z0,float step,int na,const float* angles,Profile* out) {
    vector<float> n(na),m(na);
    for(int j=0;j<na;j++){n[j]=angles[2*j];m[j]=angles[2*j+1];}
    for(int i=0;i<nt;i++) {
        const P* curr=verts+i*nv;
        const P* prev=curr-(i?nv:0);
        const P* next=curr+(i+1<nt?nv:0);
        Profile* frame=out+i*nz*na;
        for(int j=0;j<nz*na;j++)frame[j]={-2,0,0,0};
        for(int j=0;j<ne;j++) {
            auto [a,b]=edges[j];
            if(curr[a].z>curr[b].z)swap(a,b);
            P p=curr[a],q=curr[b];
            if(p.z>=q.z||q.z<z0)continue;
            int begin=max(0,(int)ceilf((p.z-z0)/step));
            int end=min(nz-1,(int)floorf((q.z-z0)/step));
            if(begin>end)continue;
            P va=(next[a]-prev[a])*48,vb=(next[b]-prev[b])*48;
            for(int r=begin;r<=end;r++){
                float u=(z0+r*step-p.z)/(q.z-p.z);
                P x=p+(q-p)*u,y=va+(vb-va)*u;
                auto row=frame+r*na;
                for(int a=0;a<na;a++){
                    float d=x.x*n[a]+x.y*m[a];
                    if(d>row[a].d)row[a]={d,y.x,y.y,y.z};
                }
            }
        }
    }
}
extern "C" void palm(int nt,int nv,const P* verts,int ny,int nz,float y0,float z0,float step,float curvature,float* out) {
    float inv=.5f/curvature;
    for(int i=0;i<nt;i++){
        const P* curr=verts+i*nv;float* dst=out+i*ny*nz;
        fill(dst,dst+ny*nz,.420f);
        for(int j=0;j<nv;j++){
            P x=curr[j];
            if(x.x>=.42f)continue;
            float r=sqrtf((.420f-x.x)/inv);
            int a=max(0,(int)ceilf((x.y-r-y0)/step));
            int b=min(ny-1,(int)floorf((x.y+r-y0)/step));
            int c=max(0,(int)ceilf((x.z-r-z0)/step));
            int d=min(nz-1,(int)floorf((x.z+r-z0)/step));
            if(a>b||c>d)continue;
            for(int iz=c;iz<=d;iz++) {
                float dz=z0+iz*step-x.z;
                float xx=x.x+dz*dz*inv;
                float* row=dst+iz*ny;
                for(int iy=a;iy<=b;iy++) {
                    float dy=y0+iy*step-x.y;
                    row[iy]=min(row[iy],xx+dy*dy*inv);
                }
            }
        }
    }
}
