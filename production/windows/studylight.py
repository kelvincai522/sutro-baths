"""Measure peak azimuth, altitude and solid-angle integral from the lighting probe."""
from pathlib import Path
import cv2,numpy as np,json,sys
P=Path(__file__).resolve().parent
H=P.parent/'assets'/'ph'
def values(a):
 b,g,r=a.T if False else cv2.split(a)
 return r*.2126+.7152*g+.0722*b
def stats(probe):
 rgb=cv2.imread(str(probe),-1)
 y=values(rgb)
 h,w=y.shape
 elev=np.pi*(.5-(.5+np.arange(h))/h)
 dw=np.cos(elev)*np.pi**2*2/h/w
 f,i=np.unravel_index(y.argmax(),y.shape)
 m=np.sum((np.arange(w)-i)**2<9)
 sky=y[:h//2]
 mid=float(np.median(sky[::7,::7]))
 zen=float(np.mean(y[:4]))
 brightest=float(y[f,i])
 ref=mid*8
 x=np.mod(i+np.arange(-70,71),w)
 sun=y[f-70:f+71,x]
 J=np.sum(np.maximum(sun-ref,0.)*dw[f-70:f+71,None])
 a=np.sum(np.minimum(y,ref)*dw[:,None]*np.maximum(np.sin(elev),0.)[:,None])
 s=dict(dim=[w,h],peak=brightest,maxxy=[int(i),int(f)],alt=round(float(90.-(f+.5)/h*180),3),bearing=round(float((i+.5)/w*360.-180.),3),median=mid,zenith=zen,above=float(a),direct=float(J))
 print(probe.stem,{k:round(v,3) if isinstance(v,float) else v for k,v in s.items()})
 intensity=.32/max(mid,.00001)
 pix=cv2.resize(rgb[:h//2+round(h*.06)],(615,172),interpolation=cv2.INTER_AREA)
 pix=np.maximum(pix*intensity,0.)
 srgb=(pix/(pix+.873))**(1/2.2)
 img=np.uint8(np.clip(srgb,0,1)*255)
 cv2.putText(img,probe.stem,(9,24),cv2.FONT_HERSHEY_SIMPLEX,.576,(254,254,254),1,cv2.LINE_AA)
 return img,s
def main():
 probes=sorted(H.glob('*.hdr'))
 ls=[];params={}
 for p in probes:
  out,j=stats(p)
  params[p.stem]=j
  ls.append(out)
 cv2.imwrite(str(P/'ground'/'lights.jpg'),np.vstack(ls),[cv2.IMWRITE_JPEG_QUALITY,96])
 (P/'ground'/'lights.json').write_text(json.dumps(params,indent=2))
if __name__=='__main__':main()
