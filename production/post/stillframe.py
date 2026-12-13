from exposures import master
"""Take an unretouched frame from the final graded sequence, with the full motion shutter."""
from pathlib import Path
from transfer import verify
from prints import writephoto
import sys,numpy as np
q=int(sys.argv[1])
assert 1<=q<=1440
record,pix=verify(q,Path('digital/G')/f'{q:04d}.gbr')
assert master(q,record['src'],record['samples'])
a=np.frombuffer(pix,dtype='<u2').reshape((3,2160,3840))
rgb=np.ascontiguousarray(a[[2,0,1]].transpose(1,2,0),dtype='f')/65535.
writephoto(Path('../outputs/Previews')/f'Frame-{q:04d}.jpg',rgb,q,quality=99)
