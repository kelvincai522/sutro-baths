"""Exteriors. The film emulsion at a daylight stop."""
from wetplate import *
from pathlib import Path
import sys
FOLDER=ROOT/'previews'/'shore'
def exterior(a,f,r='P'):
 # Rec.709 scene values. Slightly cooler shadows in the same emulsion
 # as the interior. In the low sun, relax the contrast of the sea glass.
 if r=='T':return exposure(a*(2.**-1.321),f,'T')
 alt=r=='M'
 z=oblique(a,1.074)
 z=carry(z,1.101)
 matrix=np.float32([[.982,.021,.006],[.004,1.015,-.009],[.003,.008,1.017]])
 z=cv2.transform(z,matrix)
 ev=-1.074 if alt else -.771
 z=primary(z,1.281,.612 if alt else .546,.465,.107 if alt else .071,.026 if alt else -.032,ev,.102 if alt else .083)
 x=colored(z)
 y=luma(x)
 # Hold the turquoise in the shoulder. Neutralize the red reflected
 # by the setting sun in the darks of the land.
 dark=1.-adapt(y/.413)
 light=adapt((y-.714)/.29)
 x+=((x-y[:,:,None])*(.056-.132*dark)[:,:,None])
 x+=(.0153*dark-.009*light)[:,:,None]*np.float32([.677,.857,1.177])
 a=shoulder(toe(x,.0531,.0147),.938,.993)
 return grain(a,f,1.14)
def proof(folder,frame,r='P',width=0):
 x=read(folder/f'{frame:04d}.exr')
 if width:x=resize(x,width)
 z=exterior(x,frame,r)
 out=folder/(f'{frame:04d}'+r+'.jpg')
 write(out,z,99)
 print(out.name,z.shape, z.mean().round(3),np.percentile(z,[.1,1,99.9]).round(3))
if __name__=='__main__':
 for r in sys.argv[2]:
  for p in sys.argv[3:]:proof(FOLDER/sys.argv[1],int(p),r)
