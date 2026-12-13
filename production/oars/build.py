from pathlib import Path
b=Path('whitecap')
o=Path('oars')
def copy(name,a):
 s=(b/name).read_text()
 for before,after in a:
  assert before in s,before
  s=s.replace(before,after)
 (o/name).write_text(s)
copy('measure.py',[('DAWN.blend','TOWER.blend'),("base=ROOT/'whitecap'","base=ROOT/'oars'"),
("from people import labels,actor","from ebb import ACTORS\nlabels=ACTORS.values()"),
("settings={252:","settings={288:(-12,99),293:(-12,99),294:(-12,99),252:")])
copy('levels.py',[('DAWN.blend','TOWER.blend'),('regions={','regions={288:(32.1,39.,12.6,19.5),293:(34.,41.8,14.3,21.),294:(35.3,42.9,13.7,20.5)}\nxtra={'),('np.arange(224,394)','np.arange(1,100)'),("'whitecap/level","'oars/level")])
copy('survey',[('whitecap','oars'),('hands-only.lock ./bin','hands-only.lock venv/bin/python smallstudy 4.45 ./bin')])
copy('swim',[('whitecap','oars')])
copy('pack.py',[('252:(232,306),225:(232,389),242:(311,389)','288:(1,95),293:(1,95),294:(1,95)'),('range(232,390)','range(1,96)'),('At the hand ','Opening scull '),('9.,52.','35.,15.'),('9.001,52.','35.001,15.'),
('band*.43+(base-band)*.58','band*.475+(base-band)*.659'),('*.408','*.503'),('*.337','*.437'),('*.877','*.92')])
copy('reach',[('whitecap','oars'),('252,225,242','288,293,294'),('inlet/{jets,threads,oarss}.py','inlet/{jets,threads,whitecaps}.py')])
copy('native.py',[('long-plunge','first-bay'),('Long plunge • recovery','Under the gallery • sculls'),('Back of the hand • ','Under the forearm • '),('Off the fingertips • ','Tip of the elbow • '),('At the hand ','Opening scull '),('252,225,242','288,293,294'),('long pool','shallow water'),('Three strokes','Three opening sculls'),('232–389','1–95'),('range(232,390)','range(1,96)'),('==316','==190'),('232,240,252,273,298,326,350,389','1,11,25,37,44,68,79,95'),('Long plunge','First bay')])
copy('verify.py',[('whitecap','oars'),('DAWN.blend','TOWER.blend'),('231,232,238,251,285,310,312,335,367,389,390','1,3,16,25,47,59,62,79,89,95,96,97,107,165,364'),('f>=232 and f<=389','f>=1 and f<=95')])
copy('verify',[('whitecap','oars'),('crest-only.lock ./bin','oars.lock venv/bin/python smallstudy 6.7 ./bin')])
