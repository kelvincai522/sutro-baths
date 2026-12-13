import sys
from pathlib import Path
sys.path[:0]=['post','atelier/Sutro-Finishing']
import cv2,os
import sealook as sl, arclight as ar
import develop as de
import numpy as np
cv2.setNumThreads(1)
f=75
config=de.find_config('bin/blender')
def read(p,idx):
 return cv2.merge(list(np.fromfile(f'digital/{p}/{idx:04d}.gbr',dtype='<u2').reshape(3,2160,3840)[[2,0,1]]))
def report(a,b):
 diff=cv2.absdiff(a,b)
 print(a.dtype,'max',diff.max(),'avg',float(diff.mean()),'channels differing',np.count_nonzero(diff),flush=True)
x=sl.read(Path('frames/UHD')/f'{f:04}.exr')
t=read('F',f)
q=sl.process(x,75,'F')
print('Original')
report(de.to_codes(q),t)
v=ar.lens(x,f)
b=de.light.lens(x,f)
print('Lens');report(v,b);del v
w=sl.colored(b,exp=0.)
v=b.copy()
de.light.standard(config).applyRGB(v)
print('Color');report(w,v)
p=sl.printfilm(w,film=1.187,sat=.043,depth=0.)
y=de.light.printfilm(v,film=1.187,sat=.043)
print('Final');report(q,p);report(q,y);report(de.to_codes(y),t)
