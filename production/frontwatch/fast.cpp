#include "../birch/tri.cpp"
struct Face{int a,b,c;};
inline bool touch(Face x,Face y){
 return x.a==y.a||x.a==y.b||x.a==y.c||x.b==y.a||x.b==y.b||x.b==y.c||x.c==y.a||x.c==y.b||x.c==y.c;
}
static int test(const BVH &tree,int node,const Face *ff,int ix,const Box& bb,int* out){
 const auto &u=tree.nodes[node];
 if(!u.b.overlap(bb))return 0;
 if(u.left>=0)return test(tree,u.left,ff,ix,bb,out)+test(tree,u.right,ff,ix,bb,out);
 int n=0;
 for(int i=u.first;i<u.last;i++){
  int k=tree.order[i];
  if(k>ix && !touch(ff[ix],ff[k]) && hit(tree.t[ix],tree.t[k])){n++;out[ix]=k;}
 }
 return n;
}
extern "C" int selfhits(int n,const Face *f,const Tri *t,int* out){
 BVH h(t,n);int nbad=0;
 for(int i=0;i<n;i++){
  Box b;b.extend(t[i]);out[i]=-1;nbad+=test(h,0,f,i,b,out);
 }
 return nbad;
}
static Box bounds(int n,const V *v,int stride){Box b;for(int i=0;i<n;i++)b.extend(v[i*stride]);return b;}
static bool collides(const Box &b,const Tri &p){
 Box q;q.extend(p);
 return q.overlap(b);
}
extern "C" int fastcount(int n,const Tri *v,int m,const Tri *t){
 Box a=bounds(3*n,&v[0].a,1),b=bounds(3*m,&t[0].a,1);
 if(!a.overlap(b))return 0;
 vector<Tri> cropped;
 for(int j=0;j<m;j++)if(collides(a,t[j]))cropped.push_back(t[j]);
 if(cropped.empty())return 0;
 BVH tree(cropped.data(),cropped.size());int result=0,ignored;
 for(int j=0;j<n;j++){
  Box q;q.extend(v[j]);
  if(q.overlap(b))result+=count_hit(tree,0,v[j],q,ignored);
 }
 return result;
}
