from wetplate import *
import json,sys
base=ROOT/'frames'/'screen-tests'
target=ROOT/'previews'/'daytests'
target.mkdir(exist_ok=True)
for key in sys.argv[1:]:
 path=base/(key+'.json');conf=json.loads(path.read_text())
 q=read(path.with_suffix('.exr'))
 h,w=q.shape[:2];x,y=conf['x1'],conf['y2']-h
 shift=np.array([x,y]);assert (shift> -2).all()
 x=min(3840-w,max(0,x));y=min(2160-h,max(0,y))
 t=cv2.copyMakeBorder(q,y,2160-y-h,x,3840-x-w,cv2.BORDER_REFLECT_101)
 result=exposure(t,conf['frame'],'T')
 dest=target/(path.stem+path.parent.name+'.jpg')
 write(dest,result[y:y+h,x:x+w],99)
 print('Printed',dest.name,flush=True)
