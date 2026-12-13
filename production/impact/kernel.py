from pathlib import Path
root=Path(__file__).resolve().parent
s=(root.parent/'foam'/'flip.cu').read_text()
# Reuse the existing pressure solver, surface reconstruction and tracer scheme.
s=s.replace(' s.flags[i]=wall?3:0;',' s.flags[i]=wall?3:0;\n ((unsigned long long*)s.surf)[i]=~0ull;\n s.cvel[i]=make_float4(0.f,0.f,0.f,3.7f);')
s=s.replace('__global__ void exclude', '#include "clothes.cu"\n__global__ void exclude')
s=s.replace('  aa[a]=std::max(2,','''  mn[a]=fminf(mn[a],bottom[a]-((float*)&host.orig)[a]-5*host.dx);
  mx[a]=fmaxf(mx[a],top[a]-((float*)&host.orig)[a]+5*host.dx);
  aa[a]=std::max(2,''')
s=s.replace(' if(nb)mark<<<B(nb),block>>>(d,offset,width);',''' if(nb){
   if(swimmer.nf){
     projectTriangles<<<B(swimmer.nf),block>>>(d,swimmer);
     clothed<<<B(nb),block>>>(d,offset,width,swimmer);
     seamCheck<<<B(nb),block>>>(d,offset,width);
     joinSeams<<<B(nb),block>>>(d,offset,width);
   }else mark<<<B(nb),block>>>(d,offset,width);
 }
 if(iters<0)return 0;''')
s=s.replace('float phi=distance(loc(next),bv,normal);','float phi=clothPhi(s,next,bv,normal);')
s+="""
extern "C" int readContact(float4* dest,int z,int count){
 if(z<0||z+count>host.Z)return 1;
 cudaCheck(cudaMemcpy(dest,d.cvel+z*host.U,host.U*count*sizeof(float4),cudaMemcpyDeviceToHost));
 return 0;
}
"""
(root/'moving.cu').write_text(s)
