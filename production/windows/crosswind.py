"""Rebuild the modern-shelf test from the original tide model."""
from pathlib import Path
import sys
p=Path(__file__).resolve().parent
a=(p/'whorl.py').read_text()
def edit(before,after):
 global a
 if before not in a:raise KeyError(before)
 a=a.replace(before,after,1)
edit('from pulses import *','from surge import *')
edit('START=338', 'START='+sys.argv[1])
edit('jac=stochastic(11.28);pore=stochastic(.84)','''jac=stochastic(11.28);pore=stochastic(.84)
 patch=stochastic(21.732);reef=stochastic(7.25)
 clump=stochastic(2.164);dye=stochastic(1.71)
 shelter=stochastic(16.32)
 shelf=ease(silt,-4.44,-.376)
 carrier=np.zeros_like(X)
 # A spatial warp varying slowly with the swell. Motion of the crest jets
 # is divergent near the rocks and aligned at the leading edge.
 fall=ease(X,-130.,-100.)*ease(Y,135.,98.)
 spraywidth=.068+.142*ease(silt,.112,-.73)
 drift=(jac*.41+n1*.197+.4*reef+.257*clump+.115*pore)
 surge=(shelter*.395+n2*.25+.186*dye+.316*reef)
 mask=ease(silt,-5.412,-2.115)
 refroth=np.zeros_like(X)''')
edit('em=(front+.83*push+.697*roll+1.318*back)','''# Through the throat of the cove each bore flowers into fingers.
  # Fractional aeration is a function of local Froude, the depth, and
  # velocity variance. This discourages solid white bands out to sea.
  rn=np.cos(np.float32(.84*t));sn=np.sin(np.float32(.84*t))
  fr=ease(speed/np.sqrt(G*(.12+h)),.153,.731)
  res=ease(rise,.027,.821)*ease(h,.037,.136)
  breaker=sat(.535+.277*rn*jac+.339*sn*shelter+.459*reef+.291*n1+.29*clump+.18*dye)
  plume=.273+.85*breaker+.17*fr
  em=(.962*front+.743*push+.566*roll+1.231*back)*plume*(.115+.863*mask+.223*fr)
  em+=.248*fr*res*breaker+.136*ease(speed,.667,2.495)*ease(h,.065,.432)*shelf*breaker
  em+=.392*ease(-silt,.661,.02)*ease(h,.025,.198)*ease(c,.241,2.257)*(.443+fr)
  em=em.astype('f')''')
edit('(.093+.593*density+.519*hot)','(.113+.83*density+.864*hot)')
edit('decay=.9933-.015*ease(density,.339,0.)-.009*ease(-c,.026,.37)','''erosion=ease(jac*sn+n1*.647+patch*.811-rn*reef+.43*clump,-.49,1.415)
  decay=.99387+.0023*shelf-.0092*erosion-.011*ease(density,.41,0.)-.012*ease(-c,.024,.41)''')
edit('impulse=.396*em+.107*bubble+.052*ease(slope,.254,.718)*flow','''impulse=.318*em+.112*bubble+.062*ease(slope,.224,.542)*flow
  impulse+=.034*ease(h,.765,.058)*ease(h,.01,.068)*(.154+.786*fr+.225*breaker)''')
edit('density*=.689+.311*ease(h,.0,.036)','''density*=.936+.064*ease(h,.0,.036)
  refroth=np.maximum(refroth*.934,ease(h,.005,.096)*ease(h,.729,.247)*(.08+.676*fr+.074*clump+.12*n1))
  edge=blur(refroth,1.126)
  density=np.maximum(density*flow+(1.-flow)*blur(density,1.34),.918*edge)''')
edit('if step>=first-67:', '''if step>=first-67:
   # Move breakers with the dispersive chop without moving the bed.
   # Entrainment, surface, and positions for emission take the same map.
   b0,b1,b2=[fn(t) for fn in bands]
   r=blur(hot,5.51)*.656+blur(density,2.312)*.374
   dx2=fall*spraywidth*(.611+r)*(.844*drift+.372*surge*sn+.629*b0[N]+.551*b1[N]+.345*b2[N])
   dy2=fall*spraywidth*(.712+r)*(.797*surge-.426*drift*rn+.446*b1[N]-.091*b2[N]-.182*b0[N])
   active=(em>.325)&(near>.729)&(h>.095)&(az>-.027)''')
edit('good=(em>.417)&(near>.729)&(h>.095)&(az>-.027)','good=active')
edit('samples=(I,J,X,Y,az,h,u,v,rise,speed,c,em,gx/wx,gy/wy)','samples=(I,J,X-dx2,Y-dy2,az+.093*b0[N]+.037*b1[N]+.017*b2[N],h,u,v,rise,speed,c,em,gx/wx,gy/wy)')
edit('skin[N]=blur(hot,.85)*near','''remap=cv2.convertMaps(I+dx2/wx,J+dy2/wy,cv2.CV_16SC2)
   skin[N]=map2(blur(hot,.55),remap)*near''')
edit('film[N]=density*near','''var=(.163*b0[N]+.114*b1[N]+.102*b2[N]+.071*clump+.124*rn*reef+.165*sn*dye)
   whiten=sat(density+(density*(1.-density)*2.45)*var+.132*edge)
   film[N]=map2(whiten,remap)*near''')
edit('   b0,b1,b2=[fn(t) for fn in bands]\n   outer[N]+=near*(az-outer[N])','''   flat=map2(az,remap)
   outer[N]+=near*(flat-outer[N])
   shallows=np.zeros_like(xx)
   shallows[N]=ease(map2(h,remap),1.137,.06)*near''')
edit('(.083*(b0+skew)*long+.0349*b1*gain+.0148*b2*short)','(.113*(b0+skew)*long+.0447*b1*gain+.0213*b2*short)')
edit('(.011*b1+.036*b2+.0075*(b2**2-1.))*skin','(.037*b1+.059*b2+.014*(b2**2-1.))*skin')
edit('outer+=(.476+.524*shade)*cap+dist+.084*skin','''outer+=(.184+.823*shade)*cap+dist+.107*skin
   # Taper the far waves, yet preserve texture near the horizon by means
   # of the shader bump normal and calibrated distance roughness.
   film*=1.-.085*ease(shade,.2,.95)''')
edit('cube=np.stack((outer,film,skin),-1)','cube=np.stack((outer,film,skin,shallows),-1)')
(p/'whitecap.py').write_text(a)
