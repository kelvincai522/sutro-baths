"""The southern platform, bathers heading to the springs and swimmers by the warm pool."""
import json
from pathlib import Path
G=Path(__file__).resolve().parent/'geometry'
P=G/'close'
# Each interval includes lead-in, height of detail and the last frame of headroom.
last={
 628:(874,931,1042,1105),629:(872,936,1077,1127),605:(1122,1231,1440,1485),
 540:(976,1168,1403,1461),541:(976,1165,1407,1489),542:(976,1158,1392,1458),
 342:(1004,1139,1294,1365),346:(982,1080,1215,1299),337:(1101,1172,1352,1411),
 335:(1102,1176,1355,1413),359:(919,1003,1154,1220),353:(949,1029,1117,1186),
 451:(944,1011,1219,1269)}
early={
 **{k:(1.,35.,221.,285.) for k in range(479,486)},
 **{k:(1.,24.,211.,281.) for k in (486,487,488,489,496,497,506,507,508)},
 **{k:(1.,67.,321.,368.) for k in (511,514,515,516,517,518,519)},
 529:(2.,106.,374.,424.),532:(2.,132.,415.,458.),533:(2.,127.,418.,459.),
 225:(91.,217.,473.,528.),246:(92.,254.,519.,565.),247:(95.,198.,504.,554.),
 245:(115.,247.,518.,565.),249:(35.,155.,407.,460.),250:(35.,161.,411.,481.),
 252:(31.,142.,325.,380.),253:(41.,137.,356.,393.),255:(7.,113.,348.,390.),
 256:(7.,133.,348.,390.),257:(7.,133.,350.,399.),259:(3.,61.,240.,292.),
 442:(2.,54.,253.,328.),441:(2.,21.,139.,192.)}
iswater={225,246,247,245,249,250,252,253,255,256,257,259,342,346,337,335,359,353,441,442}
secondary={530,531,534,535,536,537,538,539,543,544,545,546,547,548,549,550,551,552,445,443,241,238,540,541,542,605}
firstface={479,480,481,482,483,484,485,486,487,496,497,514,515,516,517,518,519,529,532,533,225,252,250,442,245,249,246,241,445,443,545,546,547,548,549,550,530,531,534,535,537,539,543}
roster={r['seed']:r for g in ('deck','action','sun','planks','longpool','saline','southpool') for r in json.loads((G/'perf'/(g+'.json')).read_text())['people']}
actual={k:roster[k] for k in set(early)|set(last)}
orig={**json.loads((P/'extras.json').read_text()),**json.loads((P/'sundry.json').read_text())}
assert not set(map(int,orig))&set(actual)
assert not set(early)&set(last)
def advance():
 import numpy as np
 import skinpatterns,anatomy,countenance
 import coast.detail as c
 c.crew.update(actual)
 c.standing.update({k:v for k,v in actual.items() if k not in iswater})
 c.swimming.update({k:True for k in iswater})
 c.riding[451]=True
 for key in sorted(set(q['key'] for q in actual.values())):
  if not (P/(key+'-map.npz')).exists():skinpatterns.build(key)
 fresh={}
 for k in list(last)+list(early):
  fname='detail%d'%k
  prev=P/(fname+'.json')
  if prev.exists():rec=json.loads(prev.read_text())
  else:
   rec=c.dress(k)
   prev.write_text(json.dumps(rec))
  fresh[str(k)]=rec
  stem=P/('person%d.npz'%k)
  q=np.load(G/'people'/(rec['key']+'.npz'));a=np.load(P/(rec['file']+'.npz'))
  shape=anatomy.alter(k,q,q['v'])+a['fit'];trim=anatomy.alter(k,q,a['v'])
  assert np.max(abs(shape))<.074 and np.max(abs(trim))<.05
  np.savez(stem,shape=shape,trim=trim)
  if (k in firstface or k in last) and not (P/('profile%d.npz'%k)).exists():countenance.produce(k,rec,False)
  if k==list(last)[-1]:(P/'castwest.json').write_text(json.dumps(fresh,indent=1))
 for k in sorted(firstface-set(actual)):
  if not (P/('profile%d.npz'%k)).exists():countenance.produce(k,orig[str(k)],False)
 (P/'morning.json').write_text(json.dumps(fresh,indent=1))
 print('Ready',len(last),len(early),len(firstface))
if __name__=='__main__':advance()
