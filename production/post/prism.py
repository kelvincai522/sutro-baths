from exposures import master
"""A 1000 nit display master for Sutro Baths. Independent color rendering from the camera EXRs."""
from arclight import *
from transfer import verify
import time,os,json,hashlib,sys,argparse
from datetime import datetime,timezone
def elapsed(t):return round(time.perf_counter()-t,3)
def arc(z,f):
 # Shape the exposure in linear light for the 1,000 nit output transform.
 y=luma(z)
 d=adapt((f-437.)/18.)*adapt((538.-f)/17.)
 gain=1.393+.457*y*y/(.01456+y*y)
 # A slight lift and a cooler bias below the surface, keyed to the crossing.
 if d>0.:
  gain*=1.+d*.043
  z=z*np.float32([1.-.009*d,1.,1.+d*.031])
  y=luma(z)
 water=adapt((z[...,1]-z[...,0])/(y+.0024)*1.3)
 dark=1.-adapt((y-.21)/.43)
 boost=(.067+.031*water)*(.427+.573*dark)
 # Compress the saturation increase into the available gamut as a pixel approaches its boundary.
 headroom=np.min(z,axis=2)/(y+1e-5)
 lim=np.maximum(0.,headroom)*.83
 boost*=np.minimum(1.,lim/np.maximum(boost,.001))
 v=(z+(z-y[...,None])*boost[...,None])*gain[...,None]
 assert v.min()>=-1e-6
 v=np.ascontiguousarray(v,dtype=np.float32)
 projector().applyRGB(v)
 # A faint, consistent texture at PQ code values in the middle of the range.
 from wetplate import grain
 p=grain(v,f,.439)
 fv=adapt((.729-v)/.181)*adapt((v-.014)/.115)
 return v+fv*(p-v)
def project(z,delta,guidance,weight=.89):
 # Limit the small diffuse-noise residual in relative scene exposure.
 # No geometry or chroma from another exposure is copied here.
 lift=np.clip(1.714*delta/(guidance+.034),-.068,.068)
 # Keep the upper knee and speculars in the original linear light.
 omit=adapt((.815-luma(guidance))/.321)
 return z*(1.+weight*lift*omit[...,None])
def grade_path(f,tag):
 return ROOT/'digital'/tag/('%04d.gbr'%f)
def graded(f,tag):
 p=grade_path(f,tag)
 info,raw=verify(f,p)
 t=np.frombuffer(raw,dtype='<u2').reshape(3,2160,3840)
 a=cv2.merge([t[2],t[0],t[1]]).astype('f')*(1./65535.)
 return info,a
def build(f,weight=.89):
 start=time.perf_counter()
 mf,g=graded(f,'G')
 iswet=522<=f<=551
 src='water' if iswet else 'F'
 assert master(f,mf['src'],mf['samples']) and mf['grade']=='T' and (mf['based_on']==[src] or mf['based_on'][1:2]==[src])
 q=ROOT/'frames'/mf['src']/('%04d.exr'%f)
 assert q.stat().st_size==mf['src_bytes']
 with OpenEXR.File(str(q)) as io:
  h=io.header()
  assert int(h['Frame'])==f and h['Time']==mf['time'] and int(h['cycles.ViewLayer.samples'])==mf['samples']
  x=np.float32(io.channels()['RGB'].pixels)
 assert x.shape==(2160,3840,3) and np.isfinite(x).all()
 rec=dict(frame=f,src=mf['src'],grade='Prism',before_hash=mf['crc'],optical=src,temporal=mf['temporal'],time=mf['time'],samples=mf['samples'],render=mf['render'],src_bytes=q.stat().st_size,read_s=elapsed(start))
 if iswet:
  from filmwater import glass
  x=glass(x,f)
 z=lens(x,f)
 del x
 if mf['temporal']!=0.:
  meta,guide=graded(f,src)
  assert mf['before_hash']==meta['crc']
  z=project(z,g-guide,guide,weight)
  del guide
 del g
 rec['linear_s']=elapsed(start)
 pqimg=arc(z,f)
 del z
 assert np.isfinite(pqimg).all()
 rec['graded_s']=elapsed(start)
 return pqimg,rec

def test_ref(f=76):
 from hold import grad,blur
 refdir=ROOT/'frames'/'reference'
 conf=sorted(refdir.glob('%04d*.json'%f))[-1]
 e=json.loads(conf.read_text())
 x1,x2,y1,y2=e['x1'],e['x2'],e['y1'],e['y2']
 rgb=read(conf.with_suffix('.exr'))
 data=OpenEXR.File(str(conf.with_suffix('.exr')),header_only=True).header()
 print('Reference',rgb.shape,int(data['cycles.ViewLayer.samples']))
 src=read(ROOT/'frames'/'UHD'/('%04d.exr'%f))
 h,w=rgb.shape[:2]
 best=min((float(abs(rgb-src[y1+j:y1+j+h,x1+i:x1+i+w]).mean()),i,j) for i in range(-3,4) for j in range(-3,4))
 _,dx,dy=best
 x1+=dx;y1+=dy
 crop=(slice(y1+32,y1+h-32),slice(x1+32,x1+w-32))
 z=lens(src,f)[crop]
 src[y1:y1+h,x1:x1+w]=rgb
 v=lens(src,f)[crop];del src
 truth=arc(v,f)
 A=arc(z,f)
 iy,ix=graded(f,'G')
 t,g=graded(f,'F')
 guide=g[crop]
 delta=ix[crop]-guide
 ed=grad(blur(luma(guide)*255.,.8))
 err=np.max(abs(delta),axis=2)
 dark=(luma(guide)<.22)&(ed<22.)
 masks=[('All',np.ones_like(ed,dtype=bool)),('Dark',dark),('Diffuse',ed<10.),('Near edge',ed>190.),('Active',err>.45/255.),('Cyan',(guide[...,1]-guide[...,0]>.103))]
 for name,mask in masks:print(name,int(mask.sum()))
 for weight in [0.,.62,.89,.98,1.06,1.16]:
  p=arc(project(z,delta,guide,weight),f)
  rms=lambda a:float(np.sqrt(np.mean(a*a))*876.)
  dif=p-truth
  print('gain',weight,'rms',np.round([rms(dif[m]) for _,m in masks],4),'Max',float(abs(p-A).max()*876.),flush=True)
if __name__=='__main__':test_ref()
