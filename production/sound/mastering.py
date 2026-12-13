"""Film mix and 4x inter-sample peak check."""
from submerged import *
from levels import spectra
from scipy.ndimage import uniform_filter1d
import sys
def reduce_spikes(st,threshold=-13.9,ratio=.62,decay=.063,attack=.007,detail=False,gain_only=False):
 # A linked look-ahead gain reduction stage used for the very shortest peaks.
 # Short peak envelope has a maximum hold, asymmetric attack and release.
 x=np.max(abs(st),1)
 step=samples(.001)
 n=int(np.ceil(len(x)/step))
 ind=np.arange(0,step*n,step,dtype='i')
 pk=level(np.maximum.reduceat(x,ind))
 gain=np.maximum(0.,pk-threshold)*ratio
 extends=np.copy(gain)
 for j in range(1,round(attack*1000)+1):
  extends[:-j]=np.maximum(extends[:-j],gain[j:]*np.cos(np.pi/2*max(0.,(j-1)/(attack*1.e3)))**2)
 last=1.0
 for j in range(1,len(extends)):
  if extends[j]<extends[j-1]:extends[j]=max(extends[j],extends[j-1]*np.exp(-3.767/(decay*1000)))
 if detail:print('Peak reduction',round(float(extends.max()),4),'dB, #ms reduced >0.05',np.sum(extends>.05))
 g=db(-np.float32(np.interp(np.arange(len(x)),ind+.5*step,extends))[:,None])
 return g if gain_only else st*g
def peak_levels(y):
 # Fourfold bandlimited interpolation.
 high=soxr.resample(np.ascontiguousarray(y),S,4*S,quality='VHQ')
 return np.max(np.abs(high.reshape(-1,4,2)),1)
def check(y):
 info('final mix',y)
 print('Peak dBTP',level(peak_levels(y).max(0)).round(3))
 print('Relative octave power',np.round(spectra(y)-level(rms(y)),1))
 n=samples(1.)
 for i in range(0,len(y),n):
  a=y[i:i+n];print('%5.1fs rms %6.2f dB   peak %5.2f dB  L-R %5.2f  dB'%(i/S,level(rms(a)),level(np.max(abs(a))),level(rms(a[:,0])/rms(a[:,1]))))
def restrict_band(y,amount=.8):
 # Dynamic high end control for the occasional close water transient.
 split=hp(y,4130.,2)
 e=running(split,.018)
 a=db(-.46*np.clip(level(e)+38.,0.,11.))
 return y+(a-1.)[:,None]*split*amount
def airbus():
 def get(name):return readtrack('field/'+name)
 base=stereo();walls=stereo();send=stereo()
 for name,vol,wet,limit in [('entries',1.87,1.21,-10.3),('hardware',2.026,1.15,-13.6),('swimmers',2.15,-.39,-15.18),('people',1.552,.21,-15.47),('runoff',3.32,.53,-18.64)]:
  dry=get(name+'-dry')
  dry=reduce_spikes(dry,limit,.593,decay=.073)
  base+=dry*db(vol)
  walls+=get(name+'-walls')*db(vol+wet)
  send+=get(name+'-send')*db(vol+wet)
 near=reverb(send,'baths',seed=776)
 far=reverb(send,'dome',seed=84)
 room=near+far*.41
 room=bell(room,426.,-1.16,.817)
 room=scale(room,level(rms(base))-5.81)
 q=reduce_spikes(get('quay'),-17.38,.781)
 small=get('hall')*db(-.06)+q*db(.923)
 source=base+.915*walls+room+small
 for desc,s in [('air direct',base),('walls',walls),('vault',room),('background',small)]:info(desc,s)
 source=hp(source,43.2,2)
 source=bell(source,454.,-.7,.91)
 source=bell(source,3740.,-1.517,.831)
 source=lp(source,14965.,2)
 source=restrict_band(source,.8)
 final=restriction(source)+get('sub')*db(.247)+get('cross')*db(2.74)
 final=envelope(final,.371,1.816)
 info('All location sound',final,True)
 save('baths',final)
 return final
def compose(track='orchestra',split=False):
 song=readtrack(track)
 # Clear at the top, leave space for splashing and the oboe.
 song=bell(song,203.,-.492,1.04)
 song=bell(song,789.,-.861,.925)
 song=bell(song,2424.,.924,.741)
 song=bell(song,5754.,2.223,.734)
 fx=readtrack('baths')
 t=ramp(len(song))
 gain=contour(t,[(0.,.417),(1.84,.942),(4.78,.316),(7.78,.931),(11.,.319),(14.,-.016),(16.56,.27),(17.44,1.075),(18.551,1.42),(18.89,-.28),(20.83,-.147),(21.953,.741),(23.61,.348),(26.2,.876),(28.3,.342),(30.48,1.73),(31.74,.641),(33.1,.589),(35.08,1.436),(36.54,1.127),(40.76,-.341),(45.24,-.04),(47.61,1.09),(49.1,.19),(54.08,.537),(60.,.0)])
 fx*=db(gain)[:,None]
 # Ease back the score a little when the diver, the lens and the two slide riders enter.
 dip=np.zeros_like(t)
 for t0,tau,mag in [(1.886,.348,.422),(7.49,.382,.513),(17.592,.527,1.511),(22.03,.611,.512),(23.62,.468,.706),(25.41,.613,.677),(30.443,.681,1.83),(35.134,.66,1.228),(47.581,.57,1.37)]:
  dip+=mag*np.exp(-.5*((t-t0)/tau)**2)
 song*=db(-dip)[:,None]
 info('location premix',fx)
 info('music premix',song)
 if split:return fx,song
 mix=fx+song
 # Consolidate the deep bass to the centre below 75 Hz for speaker playback.
 low=lp(mix[:,0]-mix[:,1],74.,2)*.243
 mix[:,0]-=low;mix[:,1]+=low
 return hp(mix,26,2)
def master(y,name='mix',target=-16.713,limit=-1.812):
 n=pyln.Meter(S)
 y*=db(target-n.integrated_loudness(y))
 info('before trim',y)
 # Low ratio levelling followed by a true peak pass over interpolated samples.
 y=reduce_spikes(y,-4.923,.449,.096,.017,True)
 y*=db(target-n.integrated_loudness(y))
 for step in range(2):
  peak=peak_levels(y)
  n0=max(peak.max(),1.e-12)
  print('pass',step,level(n0),'dBTP')
  if level(n0)<=limit:break
  # apply a smooth stereo trim to the samples surrounding a peak
  step=48;ind=np.arange(0,len(y),step,dtype='i')
  g=np.maximum(0.,level(np.maximum.reduceat(peak.max(1),ind))-limit+.084)
  g=gaussian_filter1d(maximum_filter1d(g,21,origin=3),2.22)
  y*=db(-np.float32(np.interp(np.arange(len(y)),ind+step*.5,g)))[:,None]
  print('Max true peak trim',g.max(),'ms',np.sum(g>.02))
 assert len(y)==S*60
 assert np.max(abs(y))<.91 and np.isfinite(y).all()
 check(y)
 save(name,y)
 return y
if __name__=='__main__':
 if 'room' in sys.argv:airbus()
 x=compose(sys.argv[sys.argv.index('score')+1] if 'score' in sys.argv else 'orchestra')
 master(x,sys.argv[1] if len(sys.argv)>1 else 'mix')
