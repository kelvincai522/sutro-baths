from pathlib import Path
from subprocess import run,check_output
import sys
original=Path('render')
target=Path('render-and-bay')
backup=Path('render-stage7')
if not backup.exists():backup.write_text(original.read_text())
old=backup.read_text()
assert old.count(' 721 ]')==3 and 'scene/GLINT.blend "$@" s 116 ad .032 lo 14' in old
assert 'Checked 2620 objects' in Path('logs/bay-proof.txt').read_text()
data=old.replace('key=$1\nshift\n','''key=$1
shift
# Later conversations, drapery, fabric and surface detail.
if [ "$key" = UHD ] && [ "${1:-}" = file ] && [ "${2:-}" = scene/Sutro-Baths.blend ] && [ "${3:-}" = start ] && [ "${4:-0}" -ge 865 ]; then
 sha256sum --check logs/bay.sha256 || exit 1
 shift 2
 set -- file scene/BAY.blend "$@" s 116 ad .032 lo 14
fi
''')
target.write_text(data);target.chmod(original.stat().st_mode)
run(['bash','-n',str(target)],check=True)
test=data.split('logfile=')[0]+'printf "%s " "$key" "$@"'
for label in ['tide','brine','seafoam','pearl','sunrise','glint','bay']:test=test.replace('sha256sum --check logs/'+label+'.sha256','true')
for name,start in [('UHD',1),('UHD',145),('UHD',289),('UHD',432),('UHD',433),('UHD',576),('UHD',577),('UHD',720),('UHD',721),('UHD',865),('UHD',1009),('UHD',1153),('UHD',1297),('UHD',1440),('Reverie',577),('Focus',541),('Amber',1043)]:
 p=['bash','-c',test,'dry-run',name,'file','scene/Sutro-Baths.blend','start',str(start),'end',str(start+143)]
 expected='BAY' if name=='UHD' and start>=865 else 'GLINT' if name=='UHD' and start>=721 else 'SEAFOAM' if name=='UHD' and start>=577 else 'BRINE' if name=='UHD' and start>=433 else 'TIDE' if name=='UHD' and start>=289 else 'Sutro-Baths'
 suffix='s 116 ad .032 lo 14 ' if expected in ('SEAFOAM','GLINT','BAY') else ''
 assert check_output(p,text=True)==f'{name} file scene/{expected}.blend start {start} end {start+143} '+suffix
 print(name,start,expected,suffix)
for args in [['UHD','fr','414'],['Aux','file','scene/Sutro-Baths.blend','start','930','end','1073'],['UHD','file','scene/DEEP.blend','start','1001','end','1002']]:
 assert check_output(['bash','-c',test,'dry-run']+args,text=True)==' '.join(args)+' '
if 'install' in sys.argv:
 assert 'PROCESS' not in ''.join(l for l in Path('logs/run-UHD.log').read_text().splitlines() if 'start 865 ' in l)
 run(['sha256sum','--check','logs/bay.sha256'],check=True)
 assert original.read_text()==old
 target.replace(original)
 print('Verified native changes starting at 865')
