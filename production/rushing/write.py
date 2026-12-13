"""Reproject the north chute solver into the smaller, shorter bodies of water on the final passes."""
from pathlib import Path
p=Path(__file__).resolve().parent
src=p.parent/'hydraulics'
def emit(s,changes,target=None):
 text=(src/s).read_text()
 for was,now in changes:
  assert was in text,was
  text=text.replace(was,now)
 out=p/(target or s)
 out.write_text(text)
 out.chmod((src/s).stat().st_mode)
 return text
emit('flow.cpp',[
('8.2f-away','dx*n-away'),
('-.431f)/.026f','-.356f)/.023f'),
('t=(f-1.f)/24.f','t=(f-1.f+float(opt(9,409.)))/24.f'),
('(z0+.135f)/.211f','(z0+.126f)/.179f'),
])
emit('build',[])
emit('fields.py',[
 ('plate=Incline(1)',"""RUN=int(os.environ['SUTRO_RUN'])
OFFSET,PERSON,TITLE={5:(409,83,'Warm plunge'),3:(608,449,'Western plunge')}[RUN]
plate=Incline(RUN)
assert abs(plate.exit-OFFSET-722.)<1.2"""),
 ('x0=-8.187','x0=.115-EDGE'),
 ('w=.4495','w=plate.edge-.0020'),
 ('ease(abs(y),.419,.450)','ease(abs(y),.344,.374)'),
 ('np.interp(LOC,plate.f','np.interp(LOC+OFFSET,plate.f'),
])
emit('lid.py',[
 ("'contact79.npz'","'contact.npz'"),
 ("data['frames'],LOC","data['frames'],LOC+OFFSET"),
 ("shell['frames'],LOC","shell['frames'],LOC+OFFSET"),
 ('np.linspace(-8.185','np.linspace(-EDGE+.112'),
 ("ROOT/'hazel'/'rider'","ROOT/'hazel2'")
])
emit('outfall.py',[
 ('WALL=.4487','WALL=plate.edge-.00265'),
 ('748127)','748127+417*RUN)'),
 ('(f-688.)/RATE','(f-688.+OFFSET)/RATE'),
 ('(release-717.)/24.','(release-717.+OFFSET)/24.'),
])
emit('crest.py',[
 ('124811)','124811+159*RUN)'),
 ('abs(z),.445,.426','abs(z),.371,.351'),
 ('p[:,1]),.446,.417','p[:,1]),.372,.343'),
 ('y=.431*(2.*b-1.)','y=.36*(2.*b-1.)'),
 ('t=(f-713.)/24.','t=(f-713.+OFFSET)/24.'),
])
emit('nappe.py',[
 ("'start':F0,'count'","'start':F0+OFFSET,'count'"),
 ("'framesFrom':F0","'framesFrom':F0+OFFSET"),
 ("'North slide •","TITLE+' •"),
 ("'exposure%04d.npz'%f","'exposure%04d.npz'%(f+OFFSET)"),
 ("print(f,'visibility","print(f+OFFSET,'visibility"),
])
for run,k,delta,tit,caption in [(5,83,409,'Warm plunge','The next ride by the clock'),(3,449,608,'Western plunge','Crossing the western walk')]:
 emit('native.py',[
 ("NAME='North slide",f'RUN={run}\nOFFSET={delta}\nNAME=\'{tit}'),
 ("'Contact, pressure and discharge'","'"+caption+"'"),
 ("'Brass run • north section'","'Brass run • section "+str(run)+"'"),
 ("North slide • visibility",tit+" • visibility"),
 ("'Surface on the brass'","'"+tit+" • brass'"),
 ("'Free sheet over the pool'","'"+tit+" • edge'"),
 ("'Churn at the feet'","'"+tit+" • heels'"),
 ("indices=idx[starts]-k","indices=idx[starts]-k*RUN"),
 ("self.on(f,666.49,756.52","self.on(f,OFFSET+666.49,OFFSET+756.52"),
 ("self.on(time,655.5,777.5","self.on(time,OFFSET+655.5,OFFSET+777.5"),
 ("'The northern toboggan comes into view'","'"+caption+"'"),
 ("fr,weight)","fr+OFFSET,weight)"),
 ("Inspect from frame 656 to 777",f"Inspect from frame {656+delta} to {777+delta}"),
 ("two packed North slide EXRs",f"two packed {tit} EXRs"),
 ("fr=716","fr=716+OFFSET"),
 (" if f<=655.5 or f>=777.5:"," if f<=OFFSET+655.5 or f>=OFFSET+777.5:"),
 ("if 666.5<f<756.5:","if 666.5+OFFSET<f<756.5+OFFSET:"),
 (" obj['Sample rate']", " obj.cycles.use_motion_blur=True\n obj.cycles.use_deform_motion=True\n obj['Sample rate']"),
 ],'pool%d.py'%k)
