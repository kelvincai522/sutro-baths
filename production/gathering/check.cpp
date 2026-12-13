#include "../birch/tri.cpp"
struct Ix{int a,b,c;};
static inline bool shared(Ix i,Ix j){
 return i.a==j.a||i.a==j.b||i.a==j.c||i.b==j.a||i.b==j.b||i.b==j.c||i.c==j.a||i.c==j.b||i.c==j.c;
}
static void report(const BVH& h,int n,const Tri& a,const Ix *idx,int i,const Box& bounds,int& count,int maxn,int* out){
 const Node& node=h.nodes[n];
 if(!bounds.overlap(node.b))return;
 if(node.left>=0){
  report(h,node.left,a,idx,i,bounds,count,maxn,out);
  report(h,node.right,a,idx,i,bounds,count,maxn,out);
 }else for(int k=node.first;k<node.last;k++){
  int j=h.order[k];if(idx&&(j<=i||shared(idx[i],idx[j])))continue;
  if(hit(a,h.t[j])){if(count<maxn){out[2*count]=i;out[2*count+1]=j;} count++;}
 }
}
extern "C" int crossings(int na,const Tri *a,int nb,const Tri *b,const Ix* idx,int maxn,int* out){
 if(!na||!nb)return 0;
 BVH h(b,nb);int count=0;
 for(int i=0;i<na;i++){Box q;q.extend(a[i]);report(h,0,a[i],idx,i,q,count,maxn,out);}
 return count;
}
