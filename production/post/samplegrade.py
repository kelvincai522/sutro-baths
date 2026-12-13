from sealook import *
import sys
for word in sys.argv[1:]:
 for p in (ROOT/'frames'/word).glob('[0-9][0-9][0-9][0-9].exr'):
  out=ROOT/'previews'/word/(p.stem+'.jpg')
  out.parent.mkdir(parents=True,exist_ok=True)
  if not out.exists() or p.stat().st_mtime>out.stat().st_mtime:
   write(out,process(read(p),int(p.stem),'F'),96)
   print(word,p.stem,flush=True)
