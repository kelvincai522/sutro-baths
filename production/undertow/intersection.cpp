// Temporary study, evaluate shifted triangles on the same vertex buffer.
#include <vector>
#include <algorithm>
#include <array>
#include <cmath>
struct V {
 double x,y,z;
 V operator-(const V& b) const { return {x-b.x,y-b.y,z-b.z}; }
 double dot(const V& b) const { return x*b.x+y*b.y+z*b.z; }
 V cross(const V& b) const {return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double at(int i)const{return i==0?x:i==1?y:z;}
};
struct Tri {
 int id, group;
 std::array<int,3> ix;
 V a,b,c,e[3],n;
 V lo,hi;
 Tri(int i,int g,const V *v,const int* p):id(i),group(g) {
    std::copy(p,p+3,ix.begin()); a=v[p[0]];b=v[p[1]];c=v[p[2]];
    e[0]=b-a;e[1]=c-b;e[2]=a-c;n=e[0].cross(e[1]);
    lo={std::min({a.x,b.x,c.x}),std::min({a.y,b.y,c.y}),std::min({a.z,b.z,c.z})};
    hi={std::max({a.x,b.x,c.x}),std::max({a.y,b.y,c.y}),std::max({a.z,b.z,c.z})};
 }
 bool share(const Tri& t)const{
    for(int i:ix)for(int j:t.ix)if(i==j)return true;
    return false;
 }
 bool overlaps(const Tri& t)const {
    return !(lo.x>t.hi.x||t.lo.x>hi.x||lo.y>t.hi.y||t.lo.y>hi.y||lo.z>t.hi.z||t.lo.z>hi.z);
 }
 bool separated(const Tri& t,V u)const {
    double s=u.dot(u); if(s<1.e-28)return false;
    double x=u.dot(b-a),y=u.dot(c-a);
    double A=u.dot(t.a-a),B=u.dot(t.b-a),C=u.dot(t.c-a);
    double max1=std::max({0.,x,y}),min1=std::min({0.,x,y});
    double max2=std::max({A,B,C}),min2=std::min({A,B,C});
    double eps=std::sqrt(s)*1.e-10;
    return max1+eps<min2||max2+eps<min1;
 }
 bool contact(const Tri& t)const {
    if(separated(t,n)||separated(t,t.n))return false;
    for(V u:e)for(V w:t.e)if(separated(t,u.cross(w)))return false;
    for(V u:e)if(separated(t,u.cross(n)))return false;
    for(V u:t.e)if(separated(t,u.cross(t.n)))return false;
    return true;
 }
};
extern "C" int pairs(const V* v,int m,const int* f,int n,const int* g,int cap,int* hits) {
    std::vector<Tri> polys;polys.reserve(m+n);
    V lo={1e6,1e6,1e6},hi={-1e6,-1e6,-1e6};
    for(int i=0;i<m+n;i++){
        if(i<m)polys.emplace_back(i,0,v,f+3*i);
        else polys.emplace_back(i-m,1,v,g+3*(i-m));
        const Tri& x=polys.back();
        lo={std::min(lo.x,x.lo.x),std::min(lo.y,x.lo.y),std::min(lo.z,x.lo.z)};
        hi={std::max(hi.x,x.hi.x),std::max(hi.y,x.hi.y),std::max(hi.z,x.hi.z)};
    }
    V dim=hi-lo;
    int axis=dim.x>dim.y?0:1; if(dim.z>dim.at(axis))axis=2;
    std::vector<const Tri*> order;order.reserve(m+n);
    for(auto& q:polys)order.push_back(&q);
    std::sort(order.begin(),order.end(),[axis](const Tri* a,const Tri* b){return a->lo.at(axis)<b->lo.at(axis);});
    int count=0;
    for(int i=0;i<m+n;i++){
        const auto& a=*order[i];
        for(int j=i+1;j<m+n;j++){
            const auto& b=*order[j];
            if(b.lo.at(axis)>a.hi.at(axis))break;
            if(n&&a.group==b.group)continue;
            if(!a.overlaps(b)||a.share(b)||!a.contact(b))continue;
            if(count<cap){hits[2*count]=a.group?b.id:a.id;hits[2*count+1]=a.group?a.id:b.id;}
            count++;
        }
    }
    return count;
}
