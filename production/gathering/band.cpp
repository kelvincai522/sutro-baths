#include "../birch/tri.cpp"
struct T {int a,b,c;};
struct P {float x,y,z;};
static inline V point(P p){return {p.x,p.y,p.z};}
// A height-indexed set of triangular cross sections of the knitted torso.
// Query a side of the garment along a horizontal radial direction.
extern "C" void sweep(int frames,int nv,const P* mesh,int nt,const T* index,int count,const V* sample,const V* origin,V* result) {
 constexpr int layers=104;
 auto layer=[](double z){return clamp((int)floor((z+.12)*300.),0,layers-1);};
 for(int t=0;t<frames;t++){
  vector<vector<int>> bands(layers);
  auto v=mesh+t*nv;
  for(int k=0;k<nt;k++){
   auto [a,b,c]=index[k];
   double zmin=min({v[a].z,v[b].z,v[c].z}),zmax=max({v[a].z,v[b].z,v[c].z});
   if(zmax<-.12||zmin>.225)continue;
   for(int l=layer(zmin);l<=layer(zmax);l++)bands[l].push_back(k);
  }
  for(int i=0;i<count;i++){
   V q=sample[t*count+i];V o={origin->x,origin->y,q.z};
   V u=(q-o).unit();
   double r=0.,slope=0.;
   for(int k:bands[layer(q.z)]){
    auto [a,b,c]=index[k];
    V p=point(v[a]),e=point(v[b])-p,h=point(v[c])-p;
    V z=u.cross(h),d=o-p;
    double det=z.dot(e);if(abs(det)<1.e-14)continue;
    double alpha=d.dot(z)/det;if(alpha<-.0000001||alpha>1.0000001)continue;
    V y=d.cross(e);
    double beta=u.dot(y)/det;if(beta<-.0000001||alpha+beta>1.0000001)continue;
    double radius=h.dot(y)/det;
    if(radius>r){r=radius;slope=abs(u.dot(e.cross(h).unit()));}
   }
   result[t*count+i]={r,slope,(q-o).dot(u)};
  }
 }
}
