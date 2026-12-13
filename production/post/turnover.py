"""A contact sheet from four full-scale crops of the timed EXR prints."""
from grade import ROOT,read16,write
import numpy as np
def grid(f,x,y):
 img=read16(f,'G')
 return img[y:y+612,x:x+1088]
shots=[(813,1060,510),(817,1128,430),(821,1173,295),(824,1203,257)]
p=ROOT.parent/'outputs'/'Previews'/'Leaving-the-board.jpg'
s=np.stack([grid(*i) for i in shots]).reshape((2,2,612,1088,3)).transpose(0,2,1,3,4).reshape(1224,2176,3)
write(p,s,99)
print(p,s.shape)
