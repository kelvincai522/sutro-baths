from pathlib import Path
p=Path('foam/flip.cu');s=p.read_text()
a=s.index('__global__ void p2g');b=s.index('D float distance',a)
h=s[a:b].replace('float3 p=xy(s.pos[id]),v=xy(s.vel[id]);','float3 p=xy(s.pos[id]),v=xy(s.vel[id]);if(p.x<0.f)return;')
s=s[:a]+h+s[b:]
s=s.replace('float4 prev=s.vel[id];float3 p=xy(s.pos[id]);','float4 prev=s.vel[id];float3 p=xy(s.pos[id]);if(p.x<0.f)return;').replace(' if(p.z<lo-1.f',' if(p.x<0.f||p.z<lo-1.f')
s=s.replace('__global__ void mark(sys s','''__global__ void exclude(sys s){
 int i=gid(); if(i>=g.P)return;
 float3 p=xy(s.pos[i]),bv=v3(0,0,0),normal=bv;
 if(distance(loc(p),bv,normal)<0.f)s.pos[i].x=-100.f;
}
__global__ void mark(sys s''')
s=s.replace('extern "C" int step(','""'.strip('"')+'''extern "C" int trim(const caps* bars0,int count){
 host.bodies=count;
 cudaCheck(cudaMemcpyToSymbol(g,&host,sizeof(host)));
 cudaCheck(cudaMemcpyToSymbol(bars,bars0,count*sizeof(caps)));
 exclude<<<B(host.P),block>>>(d);
 cudaCheck(cudaDeviceSynchronize());
 return 0;
}
extern "C" int step(''')
p.write_text(s)
p=Path('hydro.py');s=p.read_text().replace("sim.step.argtypes=","sim.trim.argtypes=[V,I]\nsim.step.argtypes=")
s=s.replace("def enact(name,t):","""def reload_pose(series,i):
 d=np.load('geometry/perf/'+series+'.npz')
 m=json.load(open('geometry/perf/'+series+'.json'))['people'][i]
 k=str(i)+'_'
 b=Body(m['key'],(d[k+'fr'].astype(float)-1.)/24)
 def qmatrix(q):return Rotation.from_quat(q.reshape(-1,4)[:,[1,2,3,0]]).as_matrix().reshape(q.shape[:-1]+(3,3))
 b.world=qmatrix(d[k+'root'])
 q=qmatrix(d[k+'local'])
 for i0,prev in enumerate(b.parents):b.Q[:,i0]=(b.Q[:,prev]@q[:,i0] if prev>=0 else q[:,i0])
 b.p[:]=d[k+'loc']
 return b
def enact(name,t):""")
s=s.replace(" if name.startswith('dive'):b=", " if name.startswith('dive'):b=")
s=s.replace(" return b\ndef tank_spec", " elif name=='stroke':b=reload_pose('longpool',20)\n return b\ndef tank_spec")
s=s.replace(" # clip origin", " if name=='stroke':return (14.243,54.819),pi,(-3.915,4.711,3.712,1.171,1.151),18.108,6.21\n # clip origin")
s=s.replace(" caps=body_proxy(b,origin,angle)\n collider=CubicSpline(ts,caps)", " caps=body_proxy(b,origin,angle)\n collider=CubicSpline(b.t,caps)")
s=s.replace(" idx=0\n frames=range", """ if name=='stroke':
  t=meta['start']/24.
  arr=np.ascontiguousarray(np.concatenate([collider(t),collider(t,1)],axis=1),np.float32)
  ensure(sim.trim(arr.ctypes.data,len(arr)))
 idx=0
 frames=range""")
p.write_text(s)
p=Path('crest.py');s=p.read_text().replace("'dive':17.345,","'dive':17.345,'stroke':100.,")
s=s.replace(" z=", " z=")
s=s.replace("13710 if c.name", "13710 if c.name").replace("15670 if c.name=='dive' else 2130","15670 if c.name=='dive' else (12120 if c.name=='stroke' else 2130)")
s=s.replace("if c.name=='dive' else .641","if c.name=='dive' else (.487 if c.name=='stroke' else .641)")
s=s.replace("   water*=np.float32(scale)","""   if c.name=='stroke':
    water[...,1]*=.79
    scale*=ease(k,0.,13.)
   water*=np.float32(scale)""")
p.write_text(s)
