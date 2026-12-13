from pathlib import Path
w=Path('whitecap');o=Path('salute')
def copy(name,*changes,src=w):
 s=(src/name).read_text()
 for a,b in changes:
  assert a in s,a
  s=s.replace(a,b)
 d=o/name;d.write_text(s)
 if not name.endswith('.py'):d.chmod(0o700)
copy('measure.py',("source=ROOT/'scene'/'DAWN.blend'","source=ROOT/'salute'/'next.blend'"),
   ("base=ROOT/'whitecap'","base=ROOT/'salute'"),('252:(205,309)','252:(124,223)'))
copy('survey',('whitecap','salute'),('hands-only.lock ./bin','oars.lock venv/bin/python smallstudy 3.84 ./bin'))
copy('swim',('whitecap','salute'))
copy('tank.py',("'proof':(","'custom':(.0138,22,25,5,1.842,.978),'proof':("))
copy('spray.py',('max_workers=5','max_workers=2'),src=Path('oars'))
copy('wetarm.py',('245.*load','284.*load'),('self.first+7.','self.first+6.'),('self.last-9.','self.last-7.'))
copy('pack.py',('252:(232,306),225:(232,389),242:(311,389)','252:(146,213)'),
 ('range(232,390)','range(146,214)'),('At the hand ','Across the current '),('9.,52.','13.,26.'),('9.001,52.','13.001,26.'),
 ('band*.43+(base-band)*.58','band*.489+(base-band)*.697'),('*.408','*.519'),('*.337','*.442'),('*.877','*.96'))
copy('reach',('whitecap','salute'),('252,225,242','252'),('inlet/{jets,threads,salutes}.py','inlet/{jets,threads,whitecaps}.py'),('salute/{level,measure}{252}.npz','salute/{level,measure}252.npz'))
copy('native.py',('long-plunge','change to the overarm'),('Long plunge • recovery','Right-hand breath • inward sweep'),
   ('Back of the hand • ','Outside elbow • '),('Off the fingertips • ','Across the wrist • '),('At the hand ','Across the current '),
   ('252,225,242','252,'),('long pool','first breath'),('Three strokes','Second reach'),('232–389','146–213'),
   ('range(232,390)','range(146,214)'),('==316','==136'),('232,240,252,273,298,326,350,389','146,151,159,171,182,194,205,213'),('Long plunge','Next breath'))
copy('verify.py',('whitecap','salute'),('DAWN.blend','DELTA.blend'),('231,232,238,251,285,310,312,335,367,389,390','123,144,145,146,148,158,167,176,194,208,212,213,214,215,221,242'),('f>=232 and f<=389','f>=146 and f<=213'),
 ('list(pool.modifiers)[-3:]','list(pool.modifiers)[-1:]'))
copy('verify',('whitecap','salute'),('crest-only.lock ./bin','oars.lock venv/bin/python smallstudy 6.7 ./bin'))
