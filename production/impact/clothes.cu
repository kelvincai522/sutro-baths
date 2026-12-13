// Contact with the moving, clothed swimmer. Metric positions and velocities.
// A second pass computes the signed distance of each affected cell centre to
// the actual posed surface. The innermost armature capsules close seams.
using winner_t=unsigned long long;
struct BodyGpu {int3* f;float3 *p,*u;int nf,nv;};
static BodyGpu swimmer{};
static float bottom[3],top[3];
D float3 ortho(float3 a,float3 b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
D float3 min3(float3 a,float3 b){return v3(fminf(a.x,b.x),fminf(a.y,b.y),fminf(a.z,b.z));}
D float3 max3(float3 a,float3 b){return v3(fmaxf(a.x,b.x),fmaxf(a.y,b.y),fmaxf(a.z,b.z));}
// Closest point on a triangle, in barycentric coordinates.
D float2 nearest(float3 p,float3 a,float3 ab,float3 ac){
 float3 ap=p-a;
 float d1=dot(ab,ap),d2=dot(ac,ap);
 if(d1<=0.f&&d2<=0.f)return make_float2(0,0);
 float3 bp=ap-ab;float d3=dot(ab,bp),d4=dot(ac,bp);
 if(d3>=0.f&&d4<=d3)return make_float2(1,0);
 float vc=d1*d4-d3*d2;
 if(vc<=0.f&&d1>=0.f&&d3<=0.f)return make_float2(d1/fmaxf(1.e-24f,d1-d3),0.f);
 float3 cp=ap-ac;float d5=dot(ab,cp),d6=dot(ac,cp);
 if(d6>=0.f&&d5<=d6)return make_float2(0,1);
 float vb=d5*d2-d1*d6;
 if(vb<=0.f&&d2>=0.f&&d6<=0.f)return make_float2(0.f,d2/fmaxf(1.e-24f,d2-d6));
 float va=d3*d6-d5*d4;
 if(va<=0.f&&(d4-d3)>=0.f&&(d5-d6)>=0.f){
  float w=(d4-d3)/fmaxf(1.e-24f,((d4-d3)+(d5-d6)));
  return make_float2(1.f-w,w);
 }
 float inv=1.f/fmaxf(1.e-24f,va+vb+vc);
 return make_float2(vb*inv,vc*inv);
}
D float3 blend3(float3 a,float3 b,float3 c,float2 q){return a+(b-a)*q.x+(c-a)*q.y;}
D float3 voxel(float3 p){return minus((p-xy(g.orig))*g.id,.5f);}
constexpr float band=3.23f;
// Scatter closest triangle identifiers directly into a scratch array. The
// unsigned bit representation of a nonnegative float preserves ordering.
__global__ void projectTriangles(sys s,BodyGpu body){
 int i=gid();if(i>=body.nf)return;
 int3 k=body.f[i];
 float3 a=voxel(body.p[k.x]),b=voxel(body.p[k.y]),c=voxel(body.p[k.z]);
 float3 low=minus(min3(a,min3(b,c)),band),hi=minus(max3(a,max3(b,c)),-band);
 float3 ab=b-a,ac=c-a;
 float3 normal=ortho(ab,ac);
 if(len2(normal)<1.e-11f)return;
 float scale=rsqrtf(len2(normal));
 normal=normal*scale;
 int ex=min(__float2int_rd(hi.x),g.X-3),ey=min(__float2int_rd(hi.y),g.Y-3),ez=min(__float2int_rd(hi.z),g.Z-3);
 int bx=max(__float2int_ru(low.x),2),by=max(__float2int_ru(low.y),2),bz=max(__float2int_ru(low.z),2);
 if(bx>ex||by>ey||bz>ez)return;
 winner_t* win=(winner_t*)s.surf;
 for(int z=bz;z<=ez;z++)for(int y=by;y<=ey;y++)for(int x=bx;x<=ex;x++){
  float3 p=v3(x,y,z);
  if(fabsf(dot(p-a,normal))>band)continue;
  float2 uv=nearest(p,a,ab,ac);
  float3 d=p-(a+ab*uv.x+ac*uv.y);float r=len2(d);
  if(r>band*band)continue;
  int idx=toidx(x,y,z);
  winner_t claim=(winner_t(__float_as_uint(r))<<32)|unsigned(i);
  atomicMin(win+idx,claim);
 }
}
__global__ void clothed(sys s,int3 a,int3 r,BodyGpu body){
 int id=gid();if(id>=r.x*r.y*r.z)return;
 int x=a.x+id%r.x,y=a.y+(id/r.x)%r.y,z=a.z+id/(r.x*r.y);
 int i=toidx(x,y,z);float3 p=loc(v3(x+.5f,y+.5f,z+.5f));
 float3 u=v3(0,0,0),n=u;
 float deep=distance(p,u,n)*g.id;
 // Only the deep interior and the small openings of the suit need a
 // fallback. Do not extend a spherical approximation over a flat hand.
 float dist=cl(deep+.23f,-3.33f,3.33f);
 winner_t win=((winner_t*)s.surf)[i];
 int k=(int)win;
 if(k>=0&&k<body.nf){
  int3 tri=body.f[k];float3 b=body.p[tri.x],c=body.p[tri.y],e=body.p[tri.z];
  float3 n=ortho(c-b,e-b);float2 uv=nearest(p,b,c-b,e-b);
  float3 q=blend3(b,c,e,uv);
  float3 delta=p-q;
  float radius=sqrtf(fmaxf(len2(delta),1.e-19f));
  float cosine=dot(delta,n)*rsqrtf(fmaxf(len2(n),1.e-19f))/radius;
  float gap=radius*g.id;
  // Very oblique nearest features include open seam edges. Near their
  // outside circumferences suppress negative signs beyond a thin collar.
  float sd=(cosine<-.163f||deep<-.88f&&cosine<.186f)?-gap:gap;
  if(deep>1.82f&&cosine>-.53f&&gap>.81f)sd=gap;
  if(deep<-3.06f&&gap>2.52f)sd=-gap;
  // Interpolate the surface velocity on the winning triangle.
  u=blend3(body.u[tri.x],body.u[tri.y],body.u[tri.z],uv);
  dist=sd;
 }
 if(dist<0.f)s.flags[i]=2;
 s.cvel[i]=v4(u,dist);
}
// A continuous extension of the cell distance and moving boundary velocity
// to the liquid tracer. Return the normal from the trilinear gradient.
D float clothPhi(sys s,float3 p,float3 &u,float3 &normal){
 float3 pos=minus(p,.5f);int3 base=fix(pos);
 int idx=flat(base);float3 f=pos-xyz(base);
 float val=0.f;float3 grad=v3(0,0,0),speed=grad;
 #pragma unroll
 for(int a=0;a<8;a++){
  float X=a&1?f.x:1.f-f.x,Y=a&2?f.y:1.f-f.y,Z=a&4?f.z:1.f-f.z;
  int k=idx+(a&1)+(a&2?g.X:0)+(a&4?g.U:0);
  float4 r=s.cvel[k];float w=X*Y*Z;
  val+=w*r.w;speed=speed+xy(r)*w;
  grad=grad+v3((a&1?1.f:-1.f)*Y*Z,(a&2?1.f:-1.f)*X*Z,(a&4?1.f:-1.f)*X*Y)*r.w;
 }
 u=speed;normal=grad*rsqrtf(fmaxf(.012f,len2(grad)));
 return val*g.dx;
}
extern "C" int faces(int nv,int nf,const int3 *index){
 swimmer.nv=nv;swimmer.nf=nf;
 if(nf<=0||nv<=0)return 1;
 cudaCheck(cudaMalloc(&swimmer.f,sizeof(int3)*nf));
 cudaCheck(cudaMalloc(&swimmer.p,sizeof(float3)*nv));
 cudaCheck(cudaMalloc(&swimmer.u,sizeof(float3)*nv));
 memory.push_back(swimmer.f);memory.push_back(swimmer.p);memory.push_back(swimmer.u);
 cudaCheck(cudaMemcpy(swimmer.f,index,sizeof(int3)*nf,cudaMemcpyHostToDevice));
 return 0;
}
extern "C" int pose(const float3* p,const float3* u,const float *box){
 cudaCheck(cudaMemcpy(swimmer.p,p,sizeof(float3)*swimmer.nv,cudaMemcpyHostToDevice));
 cudaCheck(cudaMemcpy(swimmer.u,u,sizeof(float3)*swimmer.nv,cudaMemcpyHostToDevice));
 for(int i=0;i<3;i++){bottom[i]=box[i];top[i]=box[3+i];}
 return 0;
}
// In the deep core the garment and skin may enclose small disconnected
// holes. Close only a cell surrounded along all three axes. Keep narrow
// channels between the fingers or the elbow and rib cage open to water.
__global__ void seamCheck(sys s,int3 a,int3 r){
 int id=gid();if(id>=r.x*r.y*r.z)return;
 int x=a.x+id%r.x,y=a.y+(id/r.x)%r.y,z=a.z+id/(r.x*r.y);
 int i=toidx(x,y,z);float4 value=s.cvel[i];
 int d[6]={-1,1,-g.X,g.X,-g.U,g.U};
 int neighbors=0;float mean=0.f;
 #pragma unroll
 for(int t=0;t<6;t++){
  float sdf=s.cvel[i+d[t]].w;neighbors+=sdf<0.f;
  mean+=cl(sdf,-1.44f,1.44f);
 }
 if(value.w<0.f){
  if(neighbors==0)value.w=fmaxf(.15f,.12f*mean);
  if(neighbors==1&&mean>3.35f)value.w=.16f;
 }else if(neighbors>=6)value.w=-.31f;
 if(value.w>1.25f&&neighbors>=1){
  // Interior seam. A cell in this class never directly touches a
  // physical surface. The same skin surrounds it in six directions.
  int steps[6]={x-2,g.X-x-3,y-2,g.Y-y-3,z-2,g.Z-z-3};
  bool close=true;
  for(int k=0;k<6&&close;k++){
   int ptr=i;
   bool seen=false;
   for(int j=0;j<min(steps[k],10);j++){
    ptr+=d[k];
    if(s.cvel[ptr].w<0.f){seen=true;break;}
   }
   close=seen;
  }
  if(close)value.w=-1.f;
 }
 s.surf[i]=value;
}
__global__ void joinSeams(sys s,int3 a,int3 r){
 int id=gid();if(id>=r.x*r.y*r.z)return;
 int x=a.x+id%r.x,y=a.y+(id/r.x)%r.y,z=a.z+id/(r.x*r.y);int i=toidx(x,y,z);
 float4 q=s.surf[i];s.cvel[i]=q;
 s.flags[i]=(q.w<0.f)?2:((s.flags[i]==2)?0:s.flags[i]);
}
