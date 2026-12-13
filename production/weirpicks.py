"""Switch to the final 652..778 action. Keep all reference passes locally."""
from pathlib import Path
import json,shutil
edit=Path('edit/exposures.json')
old=json.loads(edit.read_text())
assert old['master']==[['Amber',1,516],['Swash',517,747],['Arc',748,948],['UHD',949,1440]]
assert not Path('edit/exposures-arch.json').exists()
assert Path('logs/weir-proof.txt').is_file()
assert Path('scene/WEIR.blend').is_file()
assert Path('hydraulics/cache/skim/sound/blender-full.wav').is_file()
old['master']=[['Amber',1,516],['Swash',517,651],['Weir',652,778],['Arc',779,948],['UHD',949,1440]]
old['camera'].append(['Weir',652,778,116])
jobs=[]
for layer in ('F','G','H'):
 start,end=(652,778) if layer=='F' else (651,779)
 for p in (Path('digital')/layer,Path('previews')/('view'+layer)):
  b=p.with_name(p.name+'-swash')
  b.mkdir(exist_ok=True)
  for f in range(start,end+1):
   for a in p.glob('%04d.*'%f):
    assert a.suffix in ('.gbr','.json','.jpg','.png')
    assert not (b/a.name).exists()
    jobs.append((a,b/a.name))
print('Preserve',len(jobs),'files')
shutil.copy2(edit,'edit/exposures-arch.json')
for a,b in jobs:a.rename(b)
p=edit.with_suffix('.cut')
p.write_text(json.dumps(old,separators=(',',':'))+'\n')
p.replace(edit)
for a in Path('hydraulics/cache/skim/sound').glob('*.wav'):
 b=Path('sound/tracks/edit')/a.name
 assert b.exists()
 tmp=b.with_suffix('.next')
 shutil.copyfile(a,tmp)
 assert tmp.read_bytes()==a.read_bytes()
 tmp.replace(b)
print('Installed new edit and contact mix')
