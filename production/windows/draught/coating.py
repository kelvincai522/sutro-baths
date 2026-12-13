from pathlib import Path
from shutil import copyfile
import numpy as np
d=Path(__file__).resolve().parent
p=d.parent
def change(src,dst,items):
 q=src.read_text()
 for orig,repl in items:
  assert orig in q,orig
  q=q.replace(orig,repl)
 dst.write_text(q)
 dst.chmod(src.stat().st_mode)
change(p/'strand'/'parcel.py',d/'parcel.py',[("book=[cards.pack","book=[cards.pack")])
(d/'plates').mkdir(exist_ok=True)
shell=dict(np.load(p/'strand'/'plates'/'shell.npz'))
shell['p'][:,2]=np.load(d/'field'/'water+001.npy')[:,:,0].ravel()
np.savez(d/'plates'/'shell.npz',**shell)
change(p/'baywater.py',p/'capillary.py',[
 ("At the strand • returning bore","Over the pebbles • running water"),
 ("depth0=smooth(t,skin,.005,.064,.43,1.,792,4701)","""# Mottling in the leading wash. The surf that has rushed ahead
 # of the collapsing bore conveys fewer surviving bubbles.
 d0=calc(t,'MULTIPLY_ADD',bias,.418,column,x=316,y=4437)
 depth0=smooth(t,d0,.007,.235,.163,.987,792,4701)"""),
 ("white0,.153,1.036,.0,.949","white0,.203,1.164,.0,.929"),
 ("skin,.012,.189,1.,0.","skin,.023,.223,1.,0."),
 ("column,.027,.179,.931,.027","column,.004,.145,.852,.051"),
 ("air=calc(t,'ADD',fleck,filo,x=-171,y=5552)","air=calc(t,'ADD',fleck,filo,x=-171,y=5552)"),
 ("fac,.194,-.226","fac,.334,-.414"),
 ("tiny,.435,-.212","tiny,.772,-.374"),
 ("var,.512,air","var,.789,air")
])
change(p/'wetstrand.py',p/'clearstrand.py',[('baywater','capillary'),("ST=HERE/'strand'","ST=HERE/'draught'"),
 ("air,.112,.57,0.,1.","air,.147,.672,0.,1."),
 ("pulp,.456,.73,0.,.687","pulp,.531,.781,0.,.528"),
 ("a('Roughness'),.166,amount","a('Roughness'),.171,amount"),
 ("'Coat Weight'),.915,amount","'Coat Weight'),.862,amount"),
 ("ma('MULTIPLY',amount,.895","ma('MULTIPLY',amount,.799")])
change(p/'strand'/'shadow.py',d/'shadow.py',[("import wetstrand,harbour","import clearstrand as wetstrand,harbour")])
change(p/'strand'/'beachproof',d/'beachproof',[('windows/strand/shadow','windows/draught/shadow')])
