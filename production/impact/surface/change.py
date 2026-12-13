from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'moving.cu').read_text()
s=s.replace('#include "clothes.cu"','#include "../clothes.cu"\n#include "channels.cu"')
s=s.replace(' transfer<<<B(particles),block>>>(d,offset,width,vmax);',''' transfer<<<B(particles),block>>>(d,offset,width,vmax);
 static unsigned int index=0;
 if(nb){
  index++;
  cudaCheck(cudaMemset(d.surf,0,sizeof(int)));
  survey<<<B(particles),block>>>(d,offset,width);
  distribute<<<B(listLimit),block>>>(d,offset,width,index);
 }''')
(p/'guarded.cu').write_text(s)
s=(p.parent/'reshoot.py').read_text().replace("HERE=Path(__file__).resolve().parent","HERE=Path(__file__).resolve().parents[1]").replace("HERE/'moving.so'","HERE/'surface'/'guarded.so'")
(p/'balanced.py').write_text(s)
s=(p.parent/'run').read_text().replace('impact/reshoot.py','impact/surface/balanced.py').replace('impact/{moving.so,clothes.cu,kernel.py,reshoot.py}', 'impact/{moving.cu,clothes.cu,kernel.py,reshoot.py} impact/surface/{change.py,channels.cu,guarded.cu,guarded.so,balanced.py}')
(p/'start').write_text(s);(p/'start').chmod(0o700)
