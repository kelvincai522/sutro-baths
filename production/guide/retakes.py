"""Small synchronized sections of the two actual camera passes, sampled from the 16-bit prints."""
from pathlib import Path
import base64,hashlib,json,os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,cv2
from functools import lru_cache
cv2.setNumThreads(1)
D=Path(__file__).resolve().parent
RAW=D.parent/'digital'
CACHE=D/'retakes'
CACHE.mkdir(exist_ok=True)
cases=[
 ('rail','By the rail','Dawn','Delta',28,51,47,768,[(28,2304,1088),(51,2426,1156)],
   'Watch the red cap and the hem of the blue bathing dress. A shift in weight travels up from the legs before the shoulders turn. The cloth settles a little later.'),
 ('collar','At the collar','Dawn','Alder',156,179,166,768,[(156,1538,1425),(164,1615,1472),(175,1685,1510),(179,1715,1525)],
   'The man turns to see the long pool. Follow the direction of his eyes and the way he brushes the white piping on his suit.'),
 ('overarm','A long reach','Dawn','Alder',179,202,193,768,[(179,176,1440),(187,209,1455),(194,226,1484),(202,196,1502)],
   'The swimmer has just taken a breath on the right. Watch for the scissor kick, the dip of his head and the spray as his left hand enters.'),
 ('ladder','The ladder','Curl','Alder',391,406,396,1184,[(391,2020,633),(397,2180,604),(402,2312,550),(406,2480,484)],
   'The bather in green keeps both palms on the rails until he can set one foot on the boards. The back foot pushes off through the toes.'),
 ('dive','The dive','Curl','Alder',416,431,424,1600,[(416,1136,542),(431,1038,627)],
   'Watch the boundary between the dark suit and the water. The diver follows the same path in both takes. In the second, a film of trapped air follows his body down and separates into bubbles.'),
 ('stroke','Under water','Curl','Pond',449,472,461,2112,[(449,884,503),(456,520,472),(461,536,550),(465,946,592),(469,1350,625),(472,1518,782)],
   'Follow the fingertips. Small pockets of air peel away and rise behind the stroke. As the hand moves past, two swimmers in the distance kick and scull to stay afloat.'),
 ('brass','The slide','Weir','Delta',710,733,726,1344,[(710,1112,512),(716,1190,614),(721,1265,684),(727,1382,745),(733,1518,777)],
   'Look beneath the rider’s heels. The water comes off the lip in uneven sheets. The motion of the heels and the back of the suit determines where the spray rises.'),
 ('planks','On the deck','Arc','Delta',808,831,818,1056,[(808,1782,1318),(817,1699,1247),(824,1618,1149),(828,1573,1013),(831,1530,858)],
   'The crowd is following the high diver. Look at the man in blue. His heels, shoulders and gaze move at different moments as he follows the jump.'),
 ('clock','The gallery','UHD','Alder',958,981,965,832,[(958,2742,787),(965,2832,762),(973,2913,756),(981,3006,742)],
   'Watch the man in the dark hat. He looks toward his companion and lifts a hand as he speaks. The woman in the striped hat turns in response.')]
def folder(case,s):
 tag,_,old,new,lo,*_=case
 prior='G-prior-'+('tower' if tag=='clock' and old=='UHD' else 'delta' if tag in ('ladder','dive') and old=='Curl' else new.lower())
 def roll(dirname):
    p=RAW/dirname/f'{lo:04d}.json'
    return json.loads(p.read_text()).get('src','') if p.exists() else ''
 if s==1:return 'G' if roll('G')==new else None
 if roll(prior)==old:return prior
 if roll('G')==old:return 'G'
 return None

@lru_cache(None)
def tracks(rows,lo,hi):
 from scipy.interpolate import PchipInterpolator
 a=np.array(rows);t=np.arange(lo,hi+1)
 return np.rint(PchipInterpolator(a[:,0],a[:,1:],axis=0)(t)).astype(int)

def assemble(case,side,commit=False):
 tag,name,old,new,lo,hi,home,width,marks,note=case
 if commit:print('Study',tag,side,flush=True)
 path=folder(case,side)
 if path is None:return []
 offsets=tracks(tuple(marks),lo,hi)
 height=width*5//8
 source=(old,new)[side]
 dest=CACHE/tag/source;dest.mkdir(exist_ok=True,parents=True)
 paths=[]
 for f,(x,y) in enumerate(offsets,start=lo):
    name=f'{f:04d}'
    root=RAW/path
    meta=root/(name+'.json')
    if not meta.exists():return []
    m=json.loads(meta.read_text())
    assert m['src']==source and m['frame']==f,(m['src'],source,f)
    img=root/(name+'.gbr')
    if not img.exists():return []
    assert img.stat().st_size==3840*2160*6
    assert x>=0 and y>=0 and x+width<=3840 and y+height<=2160
    key=hashlib.sha256(meta.read_bytes()+str((int(x),int(y),width,90)).encode()).hexdigest()[:12]
    dst=dest/(name+'-'+key+'.webp')
    if not dst.exists():
        if not commit:return []
        # The same rectangle of sensor pixels in each version. No between-frame interpolation.
        raw=np.memmap(img,mode='r',dtype='<u2',shape=(3,2160,3840))
        data=np.uint8(np.float32(raw[[1,0,2],y:y+height,x:x+width]).transpose(1,2,0)/257.+.5)
        if width>768:data=cv2.resize(data,(768,480),interpolation=cv2.INTER_AREA)
        assert data.shape==(480,768,3)
        ok,coded=cv2.imencode('.webp',data,[cv2.IMWRITE_WEBP_QUALITY,90])
        assert ok
        back=cv2.imdecode(coded,cv2.IMREAD_COLOR)
        assert np.std(np.float32(data)-np.float32(back))<7.
        dst.write_bytes(coded.tobytes())
    paths.append(dst)
 return paths

def material(commit=False,final=False):
 result=[]
 for case in cases:
    tag,name,old,new,lo,hi,home,width,marks,note=case
    prev=assemble(case,0,commit);now=assemble(case,1,commit)
    if not prev or not now:
        if final:raise FileNotFoundError(f'Missing synchronized comparisons for {tag} at {lo} to {hi}. Run guide/retakes.py.')
        continue
    assert len(prev)==len(now)==hi-lo+1
    def uri(p):return 'data:image/webp;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
    pairs=[[uri(a),uri(b)] for a,b in zip(prev,now)]
    assert all(a!=b for a,b in pairs)
    result.append(dict(tag=tag,name=name,first=lo,home=home,note=note,pairs=pairs))
    if commit:print('Pair',name,len(pairs),'frames,',sum(len(a)+len(b) for a,b in pairs),'base64 bytes',flush=True)
 import seawatch
 result.extend(seawatch.material(commit,final))
 notes=D/'assessment.json'
 verdicts=json.loads(notes.read_text()) if notes.is_file() else {}
 seen=[]
 for row in result:
    if row['tag'] in verdicts:
        rec=verdicts[row['tag']]
        assert rec['first']<=row['first']<=row['home']<=rec['last']
        assert row['first']+len(row['pairs'])-1<=rec['last']
        assert 28<len(rec['text'])<=540
        if final:assert (D.parent/'screenings'/rec['path']).is_file()
        row['review']=rec['text']
        seen.append(row['tag'])
 if commit:print('Reviewed excerpts',seen,flush=True)
 return result
if __name__=='__main__':
 print('Ready',len(material(True,'final' in sys.argv)),flush=True)
