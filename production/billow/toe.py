from pathlib import Path
R=Path.cwd()
import sys
sys.path[:0]=[str(R/'hydraulics'),str(R)]
from crest import *
ch=Channel(R/'hydraulics'/'cache'/'skim')
b=Bow(ch)
for f in np.arange(717,722.5,.5):
 a=b.pads(f)
 print(f, ' '.join(map(str,np.round(a[:,[0,1,9,10]],3).ravel())))
