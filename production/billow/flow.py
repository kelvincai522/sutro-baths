from pathlib import Path
R=Path.cwd()
import sys
sys.path[:0]=[str(R/'hydraulics'),str(R)]
from outfall import *
ch=Channel(R/'hydraulics'/'cache'/'skim')
for f in [676,710,716,717,718,719,719.5,720,720.5,721,721.5,722,722.5,723,723.5,724,725,726,729,732,741]:
 h,u,v=ch.discharge(f,ch.centre)
 print(f,'pose',ch.motion(f)[:2].round(3),np.round(np.quantile(1000.*h,[.1,.5,.9]),2),np.round(np.quantile(u,[.05,.5,.95]),2),np.round(np.quantile(v,[.05,.95]),2))
