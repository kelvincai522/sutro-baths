"""Identify the exact originals visible to the second angle and preserve both versions of the first."""
from pathlib import Path
import sys,json,os,hashlib,shutil
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'post'))
import OpenEXR
from foreshore import settings,timecode,digest
root=base/'previews'/'shore'
dest=root/'StrandCut'
files=[root/'StrandDay'/f'{i:04d}.exr' for i in range(244,280)]
def verify(q):
 h=OpenEXR.File(str(q),header_only=True).header()
 assert Path(h['File']).name=='SURGE.blend' and h['Camera'].startswith('North from Cliff House')
 f=int(q.stem)
 assert h['Time']==timecode(f) and int(h['Frame'])==f
 assert int(h['cycles.ViewLayer.samples'])==92
 assert settings('StrandCut',f)[0]=='SURGE.blend'
 assert h['dataWindow'][1].tolist()==[3839,2159]
 return digest(q)
def commit():
 dest.mkdir(exist_ok=True)
 data=[]
 for f in files:
  sha=verify(f)
  p=dest/f.name
  if not p.exists():
   try:os.link(f,p)
   except OSError:shutil.copy2(f,p)
  assert digest(p)==sha
  data.append((f.name,sha))
 assert len(data)==36 and len(set(a[1] for a in data))==36
 assert sum(settings('StrandCut',f)[0]=='SHINGLE.blend' for f in range(1,289))==252
 (base/'logs'/'strand-retained.json').write_text(json.dumps(data,indent=1))
 print('Verified all 36 exposures from the seawall close approach.')
if __name__=='__main__':
 if len(sys.argv)>1:print(verify(files[0]))
 else:commit()
