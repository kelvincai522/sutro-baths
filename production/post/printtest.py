from wetplate import *
import shutil
slots=ROOT/'screenings'/'R17'
slots.mkdir(exist_ok=True,parents=True)
for order,f in enumerate([930,824,1254,1134,585],1):
 path=ROOT/'frames'/('UHD' if f==585 else 'HallLight')/f'{f:04d}.exr'
 x=read(path);t=time.monotonic()
 y=exposure(x,f)
 write(slots/f'{order}.jpg',y,98)
 # Additional copies share the same underlying capture. Randomize order within each group.
 k=ROOT/'previews'/'photometric'
 for i,v in enumerate(['NTF','FTN','TNF','NFT','TFN'][order-1]):
  shutil.copyfile(k/f'{f:04d}{v}.jpg',slots/f'{order}{"abc"[i]}.jpg')
 print(f,f'{order}.jpg',round(time.monotonic()-t,3),flush=True)
