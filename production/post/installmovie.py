from exposures import master
"""Install only verified films with a valid timeline, mix and full individual decoded frames."""
from transfer import *
import shutil
def install(k):
 name={'review':'Sutro-Baths-Screening','4K':'Sutro-Baths-4K','HD':'Sutro-Baths-1080p'}[k]
 src=EDIT/(name+'.mp4')
 dst=ROOT.parent/'outputs'
 if k=='review':dst/='Previews'
 target=dst/src.name
 stats=json.loads((ROOT/'logs'/(name+'-decode.json')).read_text())
 mux=json.loads((ROOT/'logs'/(name+'-mux.json')).read_text())
 assert stats['count']==1440 and len(stats['frames'])==1440
 assert len(set(r['sha256'] for r in stats['frames']))==1440
 assert not stats['failures'] and stats['frames'][0]['frame']==1
 assert mux['video']['count']==1440 and len(mux['chapters'])==11
 assert mux['audio']['min_correlation']>.96
 if k=='review':assert stats['folder']=='R' and stats['dimensions']==[1280,720]
 if k=='4K':assert stats['folder']=='G' and stats['dimensions']==[3840,2160]
 if k=='HD':assert stats['folder']=='G' and stats['dimensions']==[1920,1080]
 if k=='review':
  for f in range(1,1441):
   record=json.loads((ROOT/'digital'/'R'/('%04d.json'%f)).read_text())
   label=('UHD' if f<289 else ('Focus' if 503<=f<=607 else 'Reverie'))
   assert record['src']==label and record['frame']==f and bool(record['wet'])==bool(522<=f<=551),(f,label)
   assert record['samples']==(144 if f<=288 else 32)
 if k!='review':
  for f in range(1,1441):
   q=json.loads((ROOT/'digital'/'G'/('%04d.json'%f)).read_text())
   center=q['based_on'][len(q['based_on'])//2]
   assert q['frame']==f and q['grade']=='T' and master(f,q['src'],q['samples'])
   assert center==('water' if 522<=f<=551 else 'F')
   assert q['before_hash']==json.loads((ROOT/'digital'/center/('%04d.json'%f)).read_text())['crc']
 tmp=src.with_name('.checked-'+src.name)
 shutil.copyfile(src,tmp)
 dig=hashlib.sha256()
 with tmp.open('rb') as f:
  for b in iter(lambda:f.read(1<<22),b''):dig.update(b)
 assert dig.hexdigest()==mux['sha256']
 tmp.replace(target)
 print('Installed and verified',target.name,target.stat().st_size,mux['sha256'])
if __name__=='__main__':
 for arg in sys.argv[1:]:install(arg)
