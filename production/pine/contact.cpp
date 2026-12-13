#include <array>
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstring>
#include <numeric>

using namespace std;
struct V {
    double x,y,z;
    double operator [](int i) const {return i==0?x:i==1?y:z;}
    V operator-(const V &b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator+(const V &b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator*(double k)const{return {x*k,y*k,z*k};}
    double dot(const V &b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(const V &b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    double sqm()const{return dot(*this);}
};
using T=array<int,3>;
struct bounds {
    double a[3]={1e15,1e15,1e15},b[3]={-1e15,-1e15,-1e15};
    void add(V q){for(int j=0;j<3;++j){a[j]=min(a[j],q[j]);b[j]=max(b[j],q[j]);}}
    void add(const bounds& q){for(int j=0;j<3;++j){a[j]=min(a[j],q.a[j]);b[j]=max(b[j],q.b[j]);}}
    bool overlap(const bounds& q)const{
        for(int j=0;j<3;++j)if(q.a[j]>b[j] || q.b[j]<a[j])return false;
        return true;
    }
    double gap(V p)const{
        double d=0;
        for(int j=0;j<3;++j){double q=max(0.,max(a[j]-p[j],p[j]-b[j]));d+=q*q;}
        return d;
    }
};
struct node {
    bounds box;
    int lo,hi;
    int left=-1,right=-1;
};
double segment(V a,V b,V p){
    V e=b-a,r=p-a;
    return (r-e*clamp(e.dot(r)/max(1e-24,e.sqm()),0.,1.)).sqm();
}
double point(V a,V b,V c,V p,bool &inside){
    V n=(b-a).cross(c-a);
    double h=n.dot(p-a);
    inside=h<0;
    if(n.sqm()>1e-28&&(b-a).cross(p-a).dot(n)>=0&&(c-b).cross(p-b).dot(n)>=0&&(a-c).cross(p-c).dot(n)>=0)
        return h*h/n.sqm();
    return min(segment(a,b,p),min(segment(b,c,p),segment(c,a,p)));
}
bool touch(V a,V b,V c,V p,V q){
    V ab=b-a,ac=c-a,ray=q-p;
    V h=ray.cross(ac);
    double d=ab.dot(h);
    if(fabs(d)<1.e-15)return false;
    V s=p-a;V m=s.cross(ab);
    double u=s.dot(h)/d,v=ray.dot(m)/d;
    if(u<0||v<0||u+v>1)return false;
    double t=ac.dot(m)/d;
    return t>=0&&t<=1;
}
struct BVH {
    V* p;
    T* t;
    vector<int> ids;
    vector<V> centers;
    vector<bounds> boxes;
    vector<node> nodes;
    BVH(V* a,T* b,int m):p(a),t(b),ids(m),centers(m),boxes(m){
        iota(ids.begin(),ids.end(),0);
        nodes.reserve(2*m);
        for(int i=0;i<m;++i){
            centers[i]=p[b[i][0]]+p[b[i][1]]+p[b[i][2]];
            for (int k:b[i])boxes[i].add(p[k]);
        }
        build(0,m);
    }
    int build(int l,int r){
        int index=nodes.size();
        nodes.emplace_back();
        node &q=nodes.back();q.lo=l;q.hi=r;
        for(int k=l;k<r;k++)q.box.add(boxes[ids[k]]);
        if(r-l<=12)return index;
        int j=0;
        for(int i=1;i<3;++i)if(q.box.b[i]-q.box.a[i]>q.box.b[j]-q.box.a[j])j=i;
        int m=(l+r)/2;
        nth_element(ids.begin()+l,ids.begin()+m,ids.begin()+r,[&](int a,int b){return centers[a][j]<centers[b][j];});
        q.left=build(l,m);q.right=build(m,r);
        return index;
    }
    void nearest(V pt,int j,double& best,int& hit,bool& inner)const{
        auto& n=nodes[j];
        if(n.box.gap(pt)>best)return;
        if(n.left>=0){
            int l=n.left,r=n.right;
            if(nodes[l].box.gap(pt)>nodes[r].box.gap(pt))swap(l,r);
            nearest(pt,l,best,hit,inner);
            nearest(pt,r,best,hit,inner);
            return;
        }
        for(int i=n.lo;i<n.hi;++i){
            bool inside=false;
            int k=ids[i];
            if (boxes[k].gap(pt)>best)continue;
            auto& f=t[k];
            double d=point(p[f[0]],p[f[1]],p[f[2]],pt,inside);
            if (d<best){best=d;inner=inside;hit=k;}
        }
    }
    int collisions(int j, V* a, const T& u, const bounds& box,int& hit)const{
        auto& n=nodes[j];
        if(!n.box.overlap(box))return 0;
        if(n.left>=0)return collisions(n.left,a,u,box,hit)+collisions(n.right,a,u,box,hit);
        int count=0;
        V x=a[u[0]],y=a[u[1]],z=a[u[2]];
        for(int i=n.lo;i<n.hi;++i){
            int k=ids[i];
            if(!boxes[k].overlap(box))continue;
            auto& f=t[k];
            if(a==p){
                bool neighbor=false;
                for(int h:u)for(int v:f)if(h==v)neighbor=true;
                if(neighbor)continue;
            }
            V r=p[f[0]],s=p[f[1]],t0=p[f[2]];
            if(touch(r,s,t0,x,y)||touch(r,s,t0,y,z)||touch(r,s,t0,z,x)||
               touch(x,y,z,r,s)||touch(x,y,z,s,t0)||touch(x,y,z,t0,r)){
                if(hit<0)hit=k;count++;
            }
        }
        return count;
    }
};
extern "C" void check(V* a,T* u,int n,V* b,T* v,int m,int* verts,int nv,double cutoff,double *result,int *hit,int *tc,int *tf){
    BVH tree(b,v,m);
    for(int j=0;j<n;++j){
        int k=-1;bounds box;for(int h:u[j])box.add(a[h]);
        tc[j]=tree.collisions(0,a,u[j],box,k);tf[j]=k;
    }
    for(int j=0;j<nv;++j){
        int k=-1;double best=cutoff*cutoff;bool inside=false;
        tree.nearest(a[verts[j]],0,best,k,inside);
        result[j]=sqrt(best)*(inside?-1:1);
        hit[j]=k;
    }
}
extern "C" void height(V* p,T* tri,int nt,int* ids,int n,int side,int hi,double* d,int* hit) {
 for(int i=0;i<n;++i) {
  const V q=p[ids[i]];d[i]=1e4;hit[i]=-1;
  for(int j=0;j<nt;++j) {
   const V a=p[tri[j][0]],b=p[tri[j][1]],c=p[tri[j][2]];
   if((q.y<a.y&&q.y<b.y&&q.y<c.y)||(q.y>a.y&&q.y>b.y&&q.y>c.y))continue;
   if((q.z<a.z&&q.z<b.z&&q.z<c.z)||(q.z>a.z&&q.z>b.z&&q.z>c.z))continue;
   V ab=b-a,ac=c-a,m=q-a;
   double det=ab.y*ac.z-ab.z*ac.y;
   if(fabs(det)<1e-16)continue;
   double u=(m.y*ac.z-m.z*ac.y)/det;
   double v=(ab.y*m.z-ab.z*m.y)/det;
   if(u<0||v<0||u+v>1)continue;
   double t=side*hi*(m.x-u*ab.x-v*ac.x);
   if(t<d[i]){d[i]=t;hit[i]=j;}
  }
 }
}
