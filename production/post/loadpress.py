"""Run the existing film encoder while the far end of the minute is still rendering.

One encoder, one continuous rate control pass. Only committed, checksum-
verified frames can reach the input. Keep a receipt for every exposure and
refuse to use the file if the selection or any image is later changed.
"""
import hashlib,json,time,os,sys
from pathlib import Path
from transfer import ROOT,EDIT,verify,Segment
from exposures import master
job=Path(__file__).resolve().parents[1]
records=job/'logs'
def production():
 val=json.loads((EDIT/'exposures.json').read_text())
 assert sum(b-a+1 for n,a,b in val['master'] if n=='Delta')==864
 assert sum(b-a+1 for n,a,b in val['master'] if n=='Alder')==427
 return hashlib.sha256((EDIT/'exposures.json').read_bytes()).digest()
class Roll(Segment):
 def precheck(self):
  self.journal=records/('encode-'+self.key+'-sources.jsonl')
  self.order=production() if self.length==1440 else b''
  self.seen={}
  self.stop=records/('encode-'+self.key+'.stop')
  assert not self.stop.exists()
 def feed(self,process,verbose=True):
  start=time.monotonic()
  with self.journal.open('w') as log:
   for i,f in enumerate(self.fs):
    name=self.frame(f)
    hold=None
    while not name.with_suffix('.json').is_file():
     now=time.monotonic()
     if hold is None:
      print('Waiting for verified print',f,flush=True)
      hold=now
     if now-hold>=14400:raise RuntimeError('Render wait exceeded four hours at frame '+str(f))
     if self.stop.exists():raise RuntimeError('Stopped during wait at '+str(f))
     time.sleep(4.)
    if self.stop.exists():raise RuntimeError('Stopped before '+str(f))
    m,data=verify(f,name,check=True)
    assert master(f,m['src'],m['samples'])
    assert m['crc'] not in self.seen
    self.seen[m['crc']]=f
    process.stdin.write(data)
    del data
    print(json.dumps([f,m['src'],m['samples'],m['crc']]),file=log,flush=True)
    if (i+1)%96==0 or i+1==self.length:
     print(time.strftime('%Y-%m-%dT%H:%M:%S%z',time.gmtime()),'frame',f,'total seconds',round(time.monotonic()-start,3),flush=True)
  process.stdin.close()
  assert process.wait()==0
  assert self.length==len(self.seen)
  if self.order:assert self.order==production()
  self.validate()
 def validate(self):
  seen=set()
  lines=self.journal.read_text().splitlines()
  assert len(lines)==self.length
  for f,line in zip(self.fs,lines):
   m,_=verify(f,self.frame(f),check=False)
   assert json.loads(line)==[f,m['src'],m['samples'],m['crc']]
   assert m['crc'] not in seen and master(f,m['src'],m['samples'])
   seen.add(m['crc'])
  super().precheck()
def main(choice):
 if choice=='trial':
  a,b,tag,w,q=433,470,'holding',3840,15.8
 elif choice=='4K':
  a,b,tag,w,q=1,1440,'minute',3840,15.8
 elif choice=='HD':
  a,b,tag,w,q=1,1440,'compact',1920,17.9
 else:raise ValueError(choice)
 segment=Roll(a,b,'G')
 segment.key=tag
 segment.encode(tag,w,'slow',q,9)
 segment.validate()
 if choice=='trial':
  import subprocess as sp
  def stream(k):
   return sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(EDIT/(k+'.mp4')),'-map','0:v:0','-c:v','copy','-f','hash','-hash','sha256','-'])
  assert stream(tag)==stream('reference')
  print('Continuous stream matched reference packet for packet',flush=True)
if __name__=='__main__':main(sys.argv[1])
