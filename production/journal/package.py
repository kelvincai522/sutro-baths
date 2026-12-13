from dailies import *
from zipfile import ZipFile
import re
rec=json.loads((d/'dailies.json').read_text())
orig=d/'dailies.jpg'
with ZipFile(d/'First-screening.zip','w') as z:
 z.write(orig,'Sutro-Baths/contact-sheet.jpg')
 for x in rec:
  n=int(x['id']);p=desk/(x['id']+'.jpg')
  assert Image.open(p).size==(3840,2160) and sha256(p.read_bytes()).hexdigest()==x['sha']
  title=x['id']+'-'+x['name'].replace(' ','-')+'.jpg'
  z.write(p,'Sutro-Baths/'+title)
  if n>=11:shutil.copyfile(p,out/title[3:])
with ZipFile(d/'First-screening.zip') as z:assert not z.testzip() and len(z.infolist())==13
shutil.copyfile(orig,out/'First-screening.jpg')
shutil.copyfile(d/'First-screening.zip',out/'First-screening.zip')
