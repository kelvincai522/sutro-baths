#include "../birch/tri.cpp"
struct Face {int a,b,c;};
static inline bool shares(Face a,Face b){
 return a.a==b.a||a.a==b.b||a.a==b.c||a.b==b.a||a.b==b.b||a.b==b.c||
        a.c==b.a||a.c==b.b||a.c==b.c;
}
static int local_overlap(const BVH& h,int node,const Face* faces,int ix,const Box& bounds,int* out){
 const Node& u=h.nodes[node];
 if(!bounds.overlap(u.b))return 0;
 if(u.left>=0)return local_overlap(h,u.left,faces,ix,bounds,out)+local_overlap(h,u.right,faces,ix,bounds,out);
 int n=0;
 for(int j=u.first;j<u.last;j++){
  int k=h.order[j];if(k<=ix||shares(faces[ix],faces[k]))continue;
  if(hit(h.t[ix],h.t[k])){out[ix]=k;n++;}
 }
 return n;
}
extern "C" int selfhits(int n,const Face *faces,const Tri *tris,int *out){
 if(n<2)return 0;
 BVH h(tris,n);int bad=0;
 for(int i=0;i<n;i++){Box b;b.extend(tris[i]);out[i]=-1;bad+=local_overlap(h,0,faces,i,b,out);}
 return bad;
}
static Box mesh_bounds(int n,const Tri *tris){
 Box b;for(int i=0;i<n;i++)b.extend(tris[i]);return b;
}
extern "C" int contacts(int n,const Tri *a,int m,const Tri *b){
 if(!n||!m)return 0;
 Box ax=mesh_bounds(n,a),bx=mesh_bounds(m,b);if(!ax.overlap(bx))return 0;
 vector<Tri> near;
 for(int j=0;j<m;j++){Box q;q.extend(b[j]);if(q.overlap(ax))near.push_back(b[j]);}
 if(!near.size())return 0;
 BVH h(near.data(),near.size());int hits=0,ix;
 for(int i=0;i<n;i++){Box q;q.extend(a[i]);if(q.overlap(bx))hits+=count_hit(h,0,a[i],q,ix);}
 return hits;
}
