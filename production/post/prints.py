"""Frame exports for the stills gallery. Use the film view transform on short-shutter Cycles exposures."""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
from sealook import *
from PIL import Image,ImageCms
ROOT=Path(__file__).resolve().parent.parent
MUSEUM=ROOT.parent/'outputs'/'Stills'
ss={
  50:('01','The saltwater plunge'),
  166:('02','Above the deep end'),
  414:('03','The springboard'),
  456:('04','A trail of bubbles'),
  487:('05','Through the surface'),
  556:('06','The overarm stroke'),
  592:('07','Flying rings'),
  727:('08','The brass toboggan'),
  824:('09','The high dive'),
  965:('10','The clock gallery'),
  1134:('11','A warm bath'),
  1440:('12','Iron and glass')
}
def short(f):
 return ss.get(f,(str(f),'A study'))[1]
def title(f):
 num,txt=ss.get(f,(str(f),'A study'))
 return num+'-'+txt.replace(' ','-')+'.jpg'
def writephoto(p,rgb,f,quality=97):
 exif=Image.Exif()
 exif[270]='Sutro Baths, San Francisco, circa 1900. '+short(f)+'. Original 3D reconstruction.'
 exif[305]='Blender 4.5 LTS / Cycles'
 exif[40961]=1
 profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
 p=Path(p)
 p.parent.mkdir(parents=True,exist_ok=True)
 tmp=p.parent/('.'+p.name)
 frame=np.uint8((rgb*255).clip(0,255)+.5)
 Image.fromarray(frame).save(tmp,format='JPEG',quality=quality,subsampling=0,optimize=True,exif=exif,icc_profile=profile)
 tmp.replace(p)
 print(p,round(p.stat().st_size/1.e6,2),'MB',flush=True)
def printout(f,collection='prints',folder=MUSEUM,version='T',q=97):
 file=ROOT/'frames'/collection/('%04d.exr'%f)
 if not file.exists():raise FileNotFoundError(file)
 x=read(file)
 assert x.shape==(2160,3840,3)
 y=process(x,f,version)
 assert np.isfinite(y).all()
 writephoto(folder/title(f),y,f,q)
if __name__=='__main__':
 for i in sys.argv[2:]:printout(int(i),sys.argv[1])
