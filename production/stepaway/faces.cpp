#include <cmath>
#include <vector>
#include <algorithm>
struct Vec {
 double x,y,z;
 Vec operator-(Vec b)const{return{x-b.x,y-b.y,z-b.z};}
 Vec operator+(Vec b)const{return{x+b.x,y+b.y,z+b.z};}
 Vec operator*(double x1)const{return{x*x1,y*x1,z*x1};}
 Vec cross(Vec b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double dot(Vec b)const{return x*b.x+y*b.y+z*b.z;}
};
struct Tri{
 Vec p[3],lo,hi;
 int ix[3];
 int idx;
 bool group;
 Tri(int i,bool side,const Vec* v,const int* tri) : idx(i),group(side){
    for(int k=0;k<3;k++){ix[k]=tri[3*i+k];p[k]=v[ix[k]];}
    lo={std::min({p[0].x,p[1].x,p[2].x}),std::min({p[0].y,p[1].y,p[2].y}),std::min({p[0].z,p[1].z,p[2].z})};
    hi={std::max({p[0].x,p[1].x,p[2].x}),std::max({p[0].y,p[1].y,p[2].y}),std::max({p[0].z,p[1].z,p[2].z})};
 }
 bool overlap(const Tri& t)const{
    return (!(hi.y<t.lo.y || hi.z<t.lo.z || lo.y>t.hi.y || lo.z>t.hi.z));
 }
 bool shared(const Tri& t)const{
   for(int i=0;i<3;i++)for(int j=0;j<3;j++)if(ix[i]==t.ix[j])return true;
   return false;
 }
 bool pierced(const Tri& t)const{
   Vec u=p[1]-p[0],v=p[2]-p[0];
   Vec n=u.cross(v);
   double h[3];
   for(int i=0;i<3;i++)h[i]=n.dot(t.p[i]-p[0]);
   if((h[0]<0&&h[1]<0&&h[2]<0)||(h[0]>0&&h[1]>0&&h[2]>0))return false;
   for(int i=0;i<3;i++){
     int j=(i+1)%3;
     if(h[i]*h[j]>0 || std::abs(h[i]-h[j])<1e-16)continue;
     double z=h[i]/(h[i]-h[j]);
     if(z<1e-8 || z>1.-1e-8)continue;
     Vec x=(t.p[i]-p[0])+(t.p[j]-t.p[i])*z;
     double a=x.cross(v).dot(n),b=u.cross(x).dot(n);
     if(a>0&&b>0&&a+b<n.dot(n))return true;
   }
   return false;
 }
};
extern "C" int hits(const Vec*v,const int *a,const int*b,int n,int m,bool same,int*out,int cap){
 std::vector<Tri> list;
 list.reserve(n+m);
 for(int i=0;i<n;i++)list.emplace_back(i,false,v,a);
 for(int i=0;i<m;i++)list.emplace_back(i,true,v,b);
 std::sort(list.begin(),list.end(),[](const Tri&a,const Tri&b){return a.lo.x<b.lo.x;});
 int total=0;
 for(int i=0;i<n+m;i++){
  const auto&A=list[i];
  for(int j=i+1;j<n+m;j++){
   const auto&B=list[j];
   if(A.hi.x<B.lo.x)break;
   if(!same&&A.group==B.group)continue;
   if(!A.overlap(B)||A.shared(B))continue;
   if(A.pierced(B)||B.pierced(A)){
      if(total<cap){out[total*2+A.group]=A.idx;out[total*2+!A.group]=B.idx;}
      total++;
   }
  }
 }
 return total;
}
