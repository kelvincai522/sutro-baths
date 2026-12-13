// Remap very close liquid tracers within the moving contact band.
// Keep an explicit occupancy, separate from the pressure grid. Redistribute
// local surpluses through the liquid, without introducing or deleting mass.
constexpr int listLimit=524288;
__global__ void survey(sys s,int3 a,int3 r) {
 int i=gid();if(i>=g.P)return;
 float3 p=xy(s.pos[i]);int3 b=fix(p);
 if(b.x<a.x||b.x>=a.x+r.x||b.y<a.y||b.y>=a.y+r.y||b.z<a.z||b.z>=a.z+r.z)return;
 int k=flat(b);
 int* occupancy=(int*)&s.w[k].w;
 int old=atomicAdd(occupancy,1);
 int maxN=g.npc+2;
 if(s.cvel[k].w<.532f)maxN=g.npc;
 if(s.cvel[k].w<-.381f)maxN=0;
 if(old>=maxN){
  int* list=(int*)s.surf; int j=atomicAdd(list,1);
  if(j<listLimit)list[1+j]=i;
 }
}
__global__ void distribute(sys s,int3 a,int3 r,unsigned int toss) {
 int* list=(int*)s.surf;
 int j=gid();if(j>=min(list[0],listLimit))return;
 int i=list[j+1];
 float3 x=xy(s.pos[i]);int3 b=fix(x);
 int k=flat(b);
 float4 initial=s.cvel[k];
 int* occupied=(int*)&s.w[k].w;
 int m=(int)*occupied;
 int allowed=(initial.w<-.381f?0:(initial.w<.532f?g.npc:g.npc+2));
 if(m<=allowed)return;
 unsigned int rng=toss*196613u+unsigned(i)*3191u+1379u;
 float3 flow=xy(s.vel[i]);
 // Search inside the liquid side of the same boundary and among cells
 // contiguous with this water. Retain subcell structure in the result.
 int rmax=(m>2*g.npc||initial.w<0.f)?5:2;
 for(int radius=1;radius<=rmax;radius++) {
  float minCost=1.e6f;int found=-1;float3 dest;
  for(int iz=-radius;iz<=radius;iz++)for(int iy=-radius;iy<=radius;iy++)for(int ix=-radius;ix<=radius;ix++){
   if(max(abs(ix),max(abs(iy),abs(iz)))!=radius)continue;
   int3 z=make_int3(b.x+ix,b.y+iy,b.z+iz);
   if(z.x<a.x||z.y<a.y||z.z<a.z||z.x>=a.x+r.x||z.y>=a.y+r.y||z.z>=a.z+r.z)continue;
   int t=flat(z);
   if(s.cvel[t].w<.93f||s.flags[t]!=1)continue;
   int here=*((int*)&s.w[t].w);
   if(here>=g.npc+1)continue;
   float3 y=xyz(z)+v3(.18f+.64f*noise(rng),.18f+.64f*noise(rng),.18f+.64f*noise(rng));
   // Prefer nearby cells with similarly directed velocities. At the
   // corners of a fold a short normal projection is a better solution
   // than crossing to the other side.
   float3 u=xy(s.grid[t]);
   float cost=len2(y-x)+.157f*here+.028f*len2(u-flow)+.023f*noise(rng);
   if(cost<minCost){minCost=cost;found=t;dest=y;}
  }
  if(found<0)continue;
  int* target=(int*)&s.w[found].w;
  int reserved=atomicAdd(target,1);
  if(reserved>=g.npc+1){atomicSub(target,1);continue;}
  int before=atomicSub(occupied,1);
  if(before<=allowed){atomicAdd(occupied,1);atomicSub(target,1);return;}
  float3 q=xy(s.grid[found]);
  float kappa=initial.w<-.381f?.48f:.213f;
  float3 v=flow+(q-flow)*kappa;
  s.pos[i]=v4(dest);
  s.vel[i]=v4(v,s.vel[i].w);
  return;
 }
}
