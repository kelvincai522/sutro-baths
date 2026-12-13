from sealook import *
from pathlib import Path
import sys
def window(f,x1,y1,x2,y2,dst,src='UHD'):
 path=ROOT/'frames'/src/f'{f:04d}.exr'
 y=process(read(path),f,'T')
 write(ROOT/dst,y[y1:y2,x1:x2],100)
 print('Saved',dst,flush=True)
if __name__=='__main__':window(*map(int,sys.argv[1:6]),*sys.argv[6:])
