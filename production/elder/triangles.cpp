#include "nearest.cpp"
static bool segment(V a,V b,const Tri&t,V&point){
 auto line=b-a;auto first=t.b-t.a,second=t.c-t.a;
 auto h=line.cross(second);
 double det=first.dot(h);
 if(std::abs(det)<1.e-17)return false;
 auto s=a-t.a;
 double u=s.dot(h)/det;if(u<0.||u>1.)return false;
 auto q=s.cross(first);
 double v=line.dot(q)/det;if(v<0.||u+v>1.)return false;
 double hit=second.dot(q)/det;
 if(hit<0.||hit>1.)return false;
 point=a+line*hit;return true;
}
static bool both(const Tri&a,const Tri&b,V&pt){
 return segment(a.a,a.b,b,pt)||segment(a.b,a.c,b,pt)||segment(a.c,a.a,b,pt)||
        segment(b.a,b.b,a,pt)||segment(b.b,b.c,a,pt)||segment(b.c,b.a,a,pt);
}
inline bool overlap(V alo,V ahi,V blo,V bhi){
 return alo.x<=bhi.x&&alo.y<=bhi.y&&alo.z<=bhi.z&&ahi.x>=blo.x&&ahi.y>=blo.y&&ahi.z>=blo.z;
}
static int crosscheck(const Tri& q,V lo,V hi,const Tree&t,int node,V&pt){
 auto&n=t.nodes[node];
 if(!overlap(lo,hi,n.lo,n.hi))return -1;
 if(n.l<0){
  for(int i=n.start;i<n.end;i++){
   int id=t.idx[i];auto&b=t.tris[id];
   if(both(q,b,pt))return id;
  }
  return -1;
 }
 int left=crosscheck(q,lo,hi,t,n.l,pt);
 if(left>=0)return left;
 return crosscheck(q,lo,hi,t,n.r,pt);
}
extern "C" void pairs(int n,const Tri*q,int m,const Tri*tris,double*out){
 Tree tree(tris,m);
 for(int i=0;i<n;i++){
  auto&t=q[i];
  V loc={0,0,0};
  int id=crosscheck(t,t.a.min(t.b).min(t.c),t.a.max(t.b).max(t.c),tree,0,loc);
  out[4*i]=id;out[4*i+1]=loc.x;out[4*i+2]=loc.y;out[4*i+3]=loc.z;
 }
}
