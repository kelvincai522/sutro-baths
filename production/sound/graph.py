from rack import *
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import stft
import sys
def printaudio(path,start=0.,end=60.,w=1490,h=411,min_db=-93,max_db=-40):
 y=load(path)
 y=y[samples(start):samples(end)]
 r=np.mean(y,axis=1)
 cs=2048;ib=max(64,min(int(len(r)/w),cs//4))
 f,t,v=stft(r,S,nperseg=cs,noverlap=cs-ib)
 power=abs(v)**2
 target=2.**np.linspace(np.log2(19000.),np.log2(31.5),h+1)
 m=np.empty((h,w),'f')
 for j in range(h):
  filt=(f>=target[j+1])&(f<target[j])
  line=power[filt].max(axis=0) if filt.any() else power[np.argmin(abs(f-target[j]))]
  m[j]=np.interp(np.linspace(0,len(r)/S,w),t,line)
 pal=np.array([[5,9,20],[16,44,71],[19,92,116],[46,173,160],[254,187,84],[255,94,46],[255,244,217]],'f')
 val=(level(np.sqrt(m+1.e-16))-min_db)/(max_db-min_db)
 mat=np.stack([np.interp(val,np.linspace(0,1,len(pal)),a) for a in pal.T],2)
 im=Image.fromarray(np.uint8(mat))
 can=Image.new('RGB',(w+54,h+131),'#050819');can.paste(im,(50,104))
 d=ImageDraw.Draw(can)
 def text(pos,v):d.text(pos,v,font=font,fill='#d0d8db',anchor='lm')
 font=ImageFont.truetype(str(ROOT.parent/'assets/osw.ttf'),14)
 for hz in [32,50,100,200,500,1000,2000,4000,8000,16000]:
  j=104+int(np.argmin(abs(target-hz)))
  text((3,j),str(hz))
 for j in np.arange(start,end,(2. if end-start>=45 else .5 if end-start>10 else .25)):
  x=50+round((j-start)*w/(end-start))
  text((x,h+118),'%g'%j)
  d.line((x,h+104,x,h+111),fill='#f1a26b')
 text((3,44),'Pk')
 text((3,85),'Rms')
 for i,(a,n) in enumerate(zip(np.array_split(y,w),range(w))):
  alevel=lambda v:int(np.clip(101+level(v)*1.6,0,96))
  ix=50+i
  d.line((ix,100,ix,100-alevel(np.abs(a).max())),fill='#184566')
  d.line((ix,100,ix,100-alevel(rms(a))),fill='#e7874f')
 text((50,13),str(Path(path).stem))
 can.save(ROOT.parent/'previews'/('wave-'+Path(path).stem+'.jpg'),quality=94)
if __name__=='__main__':
 for name in sys.argv[1:]:printaudio(TRACKS/(name+'.wav'))
