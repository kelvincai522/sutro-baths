"""Promote a checked performance and retire affected grade frames including temporal support."""
import json,shutil,wave,hashlib
from pathlib import Path
EDIT=Path('edit/exposures.json')
BASE=[['Amber',1,516],['Swash',517,651],['Weir',652,778],['Arc',779,948],['UHD',949,1440]]
CURL=[['Amber',1,389],['Curl',390,505],['Amber',506,516],['Curl',517,651]]+BASE[2:]
DAWN=[['Dawn',1,231],['Amber',232,389]]+CURL[1:]
def index(src):
 m={}
 for n,a,b in src:
  for i in range(a,b+1):assert i not in m;m[i]=n
 assert sorted(m)==list(range(1,1441))
 return m
def promote(before,after,roll,archive,sound,trial=False):
 data=json.loads(EDIT.read_text())
 assert data['master']==before
 old=index(before);new=index(after);replace={f for f in old if old[f]!=new[f]}
 assert {new[f] for f in replace}=={roll}
 m=replace.union({f+1 for f in replace},{f-1 for f in replace})
 previous=Path('edit')/('exposures-'+archive+'.json')
 assert not previous.exists()
 if not trial:
  proof=(Path('logs')/(roll.lower()+'-proof.txt')).read_text()
  assert ('Checked 3309 objects' if roll=='Alder' else 'Checked 3173 objects' if roll in ('Delta','Pond') else 'Checked 266') in proof and 'Blender quit' in proof and 'Error: script failed' not in proof
  assert Path('logs/'+roll.lower()+'-scene.sha256').is_file()
  assert Path('scene/'+roll.upper()+'.blend').stat().st_size>1000000000
 names=['An-afternoon-at-Sutro-Baths.wav','Sutro-Baths-stereo.wav','Water-and-gallery.wav']
 sound=Path(sound)
 if not trial:
  assert (sound/'blender-full.wav').is_file()
  for n in names:
   with wave.open(str(sound/n)) as wav:
    assert wav.getnchannels()==2 and wav.getframerate()==48000 and wav.getnframes()==2880000
 data['master']=after
 data['camera']+=[[n,a,b,88 if roll in ('Delta','Pond','Alder') else 116] for n,a,b in after if n==roll]
 drops=[]
 for layer in ('F','G','H','water'):
  active=replace if layer in ('F','water') else m
  for p in (Path('digital')/layer,Path('previews')/('view'+layer)):
   b=p.with_name(p.name+'-prior-'+roll.lower())
   for a in p.iterdir():
    if not a.stem.isdigit() or int(a.stem) not in active:continue
    assert a.suffix in ('.gbr','.json','.jpg','.png')
    assert not (b/a.name).exists()
    drops.append((a,b/a.name))
 print('New frames',len(replace),'including handles',len(m),'Retiring',len(drops),'previous files.',flush=True)
 if trial:return
 shutil.copy2(EDIT,previous)
 for a,b in drops:b.parent.mkdir(exist_ok=True);a.rename(b)
 temp=EDIT.with_suffix('.replacement')
 temp.write_text(json.dumps(data,separators=(',',':'))+'\n');temp.replace(EDIT)
 for n in names:
  a=sound/n;b=Path('sound/tracks/edit')/n
  assert b.exists()
  tmp=b.with_suffix('.next')
  shutil.copyfile(a,tmp)
  assert tmp.read_bytes()==a.read_bytes()
  tmp.replace(b)
 print('Installed',roll,'and stereo contact mix')
