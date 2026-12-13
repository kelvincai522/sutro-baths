from pathlib import Path
import json,base64,sys,urllib.parse
from PIL import Image
root=Path(__file__).resolve().parent.parent
p=root/'guide'
out=root.parent/'outputs'
images=root/'previews'/'shore'
coast='Sutro-Baths-Western-Shore-4K.mp4'
project='Sutro-Baths-Western-Shore.blend'
plate=out/'Stills'/'Western-shore.jpg'
VTT="""WEBVTT

00:00:00.050 --> 00:00:02.430
[Wind over the surf. Water runs back over the stones.]

00:00:02.590 --> 00:00:04.470
[A gull calls as waves break below.]

00:00:05.210 --> 00:00:07.120
[Another gull cries above the rushing water.]

00:00:07.470 --> 00:00:08.965
[Surf crashes against the wall.]

00:00:09.100 --> 00:00:11.880
[A gull calls over the swell. Wind and surf fade.]
"""
def coastdata(uri):
 # The poster, captions and archive references remain useful when this
 # HTML file travels without either movie.
 live=(out/coast).is_file()
 preview=out/'Previews'/'Off-Point-Lobos.jpg'
 img=plate if plate.is_file() else preview
 name=(p/'proofs'/'West.webp')
 if not name.exists() or name.stat().st_mtime<img.stat().st_mtime:
  a=Image.open(img)
  a.thumbnail((2048,1152),Image.Resampling.LANCZOS)
  a.save(name,quality=93,method=5)
 sub='data:text/vtt;charset=utf-8;base64,'+base64.b64encode(VTT.encode()).decode('ascii')
 return dict(live=live,coast=coast,source=project,editor=(out/project).is_file(),poster=uri(name),cc=sub)
