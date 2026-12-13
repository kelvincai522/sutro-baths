from wetplate import *
import sys
from pathlib import Path
key=sys.argv[1]
source=ROOT/'frames'/key
out=ROOT/'previews'/key
out.mkdir(exist_ok=True,parents=True)
for f in map(int,' '.join(sys.argv[2:]).split()):
 z=read(source/f'{f:04d}.exr')
 dev=exposure(z,f,'T')
 print(f,z.shape,round(float(luma(dev).mean()),4),flush=True)
 write(out/f'{f:04d}.jpg',dev,99)
