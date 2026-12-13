#include <algorithm>
#include <array>
#include <cmath>
#include <vector>
struct V{
  double x,y,z;
  double operator[](int i)const{return i==0?x:i==1?y:z;}
  V operator+(V b) const{return {x+b.x,y+b.y,z+b.z};}
  V operator-(V b) const{return {x-b.x,y-b.y,z-b.z};}
  V operator*(double b)const{return {x*b,y*b,z*b};}
  double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
  double len()const{return dot(*this);}
  V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
  V min(V b)const{return {std::min(x,b.x),std::min(y,b.y),std::min(z,b.z)};}
  V max(V b)const{return {std::max(x,b.x),std::max(y,b.y),std::max(z,b.z)};}
};
struct Tri{
 V a,b,c;
 V nearest(V p)const{
  auto ab=b-a,ac=c-a,ap=p-a;
  double da=ab.dot(ap),db=ac.dot(ap);
  if(da<=0&&db<=0)return a;
  auto bp=p-b;
  double dc=ab.dot(bp),dd=ac.dot(bp);
  if(dc>=0&&dd<=dc)return b;
  double vc=da*dd-dc*db;
  if(vc<=0&&da>=0&&dc<=0)return a+ab*(da/(da-dc));
  auto cp=p-c;
  double de=ab.dot(cp),df=ac.dot(cp);
  if(df>=0&&de<=df)return c;
  double vb=de*db-da*df;
  if(vb<=0&&db>=0&&df<=0)return a+ac*(db/(db-df));
  double va=dc*df-de*dd;
  if(va<=0&&dd-dc>=0&&de-df>=0)return b+(c-b)*((dd-dc)/(dd-dc+(de-df)));
  return a+(ab*vb+ac*vc)*(1./(va+vb+vc));
 }
 V center()const{return (a+b+c)*(1./3.);}
 V normal()const{return (b-a).cross(c-a);}
};
struct Node{
 int l,r,start,end;
 V lo,hi;
 double dist(V p)const{return (lo.max(hi.min(p))-p).len();}
};
struct Sample{double sign,id;V pt;};
struct Tree{
 const Tri*tris;
 std::vector<Node>nodes;
 std::vector<int>idx;
 std::vector<V>center;
 Tree(const Tri*t,int n):tris(t),idx(n),center(n){
  for(int i=0;i<n;i++){idx[i]=i;center[i]=t[i].center();}
  nodes.reserve(n/2+10);
  make(0,n);
 }
 int make(int lo,int hi){
  Node q={-1,-1,lo,hi,tris[idx[lo]].a,tris[idx[lo]].a};
  for(int i=lo;i<hi;i++){
   auto t=tris[idx[i]];
   q.lo=q.lo.min(t.a).min(t.b).min(t.c);
   q.hi=q.hi.max(t.a).max(t.b).max(t.c);
  }
  int j=nodes.size();nodes.push_back(q);
  if(hi-lo>8){
   auto d=q.hi-q.lo;
   int k=d.x>d.y?0:1;if(d.z>d[k])k=2;
   int mid=(lo+hi)/2;
   std::nth_element(idx.begin()+lo,idx.begin()+mid,idx.begin()+hi,[k,this](int a,int b){return center[a][k]<center[b][k];});
   const int x=make(lo,mid),y=make(mid,hi);
   nodes[j].l=x;nodes[j].r=y;
  }
  return j;
 }
 void query(V p,int node,double&best,Sample&result)const{
  auto&q=nodes[node];
  if(q.l==-1){
   for(int i=q.start;i<q.end;i++){
    int j=idx[i];auto&t=tris[j];V a=t.nearest(p);
    double d=(a-p).len();
    if(d<best){
      best=d;result={(p-a).dot(t.normal())<0?-1.:1.,double(j),a};
    }
   }
   return;
  }
  int b=q.l,c=q.r;
  double v=nodes[b].dist(p),w=nodes[c].dist(p);
  if(w<v){std::swap(v,w);std::swap(b,c);}
  if(v<best)query(p,b,best,result);
  if(w<best)query(p,c,best,result);
 }
};
extern "C" void nearest(int n,const V*points,int m,const Tri*tris,double radius,Sample*out){
 Tree tree(tris,m);
 for(int j=0;j<n;j++){
  double best=radius*radius;out[j]={1,-1,{0,0,0}};
  tree.query(points[j],0,best,out[j]);
  out[j].sign*=std::sqrt(best);
 }
}
