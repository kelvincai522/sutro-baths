from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'pilot'/'skin.py').read_text()
s=s.replace(" fine"," fine")
s=s.replace(' rags=rand(.795)',""" rags=rand(.795)
 # The characteristic speed at the toe of a broken wave is greater
 # than the speed of the particles in it. Follow this travelling front
 # with the peak of a narrow dispersive band.
 tx,ty=.814,.58087
 ax=(X+39.0)*tx+(Y+42.4)*ty
 bx=-(X+39.0)*ty+(Y+42.4)*tx
 cross=bx+.137*np.sin(2.76*ax+1.076*bx)+.081*np.cos(2.074*ax-4.08*bx)
 fold=0.
 bank=rand(1.195);cells0=rand(2.872)
 def shift(a,u,v):return cv2.remap(np.float32(a),I+np.float32(u),J+np.float32(v),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)""")
s=s.replace('  rise=(h-depth)',"""  prior=depth
  rise=(h-depth)""")
s=s.replace('  lift=live*(.0376*fade+.0119*wet)*(.813+.228*spins+.121*rope)',"""  lift=live*(.0481*fade+.019*wet)*(.864+.414*spins+.257*rope)""")
s=s.replace('  a=np.stack((zsea,pigment,live,sheen),axis=2)',"""  # The wet-dry contact travels fastest in the slots between stones.
  # Resolve the short waves against a steep front without bending the
  # reflected long swell or the perimeter. Perturb the flow sampling
  # and the air field with the same wave phase.
  age=np.float32((f-94.)/24.)
  st=ax-age*2.636
  along=(.125*np.sin(2.46*cross-.91*age+.815*st)+.123*np.cos(3.916*cross+1.437*st-2.333)+
     .081*np.sin(6.424*cross-1.16*st+.346*age)+.057*np.sin(11.94*cross+1.847*st))
  ed=np.float32(.112*shift(cells0,-age*1.105/dx,-age*.707/dx)+.048*spins+.039*phi1)
  disp=along+ed
  transverse=.312*along-.784*ed+.057*phi2
  fu=(tx*disp-ty*transverse)/dx
  fv=(ty*disp+tx*transverse)/dx
  bore=blur(np.maximum(.186*live,.68*crash+.47*run),1.77)
  around=curve(blur(cv2.dilate(bore,np.ones((13,13),'uint8')),1.77),.034,.332)
  # Continue the broken edge out over the last film of draining water.
  # Near a rock the barrier is fixed, so reduce the shift locally.
  energy=around*curve(blur(bump,1.1),.089,.012)
  contact=curve(h,.018,.0021)
  cloud=np.dstack((zsea,pigment,live,wash))
  alt=shift(cloud,fu,fv)
  swirled=np.maximum(0.,alt[:,:,0]-soil)
  toe=energy*curve(swirled,.038,.179)
  mscale=energy
  alt[:,:,0]-=np.minimum(.164,swirled)*(.28+.1*spins)*contact
  zsea+=(alt[:,:,0]-zsea)*mscale
  live+=(alt[:,:,2]-live)*mscale
  wash+=(alt[:,:,3]-wash)*mscale
  pigment+=(alt[:,:,1]-pigment)*mscale
  high=curve(wash,.415,.94)
  haze0=.866+.212*rope+.169*spins+.085*phi1+.095*phi4
  rel=.88+.117*phi1+.126*cells0+.165*rope+.108*rags
  # Air is unevenly distributed inside a plunging breaker. Thin,
  # translucent areas coexist with opaque groups of bubbles.
  dry=clip(.68*pigment+.163*wash*rel+.063*haze0)
  white=clip(.278+wash*(.31+.21*rel)+.147*live+.132*spins+.117*rope+.089*phi1)
  pigment=clip(dry*(1.-high)+white*high)
  pigment+=.127*toe*(.51+.271*phi2)
  ripple=(.024*phi2+.0098*phi1+.013*rags+.032*rope+.022*spins)
  zsea+=ripple*curve(zsea-soil,.0,.094)*clip(1.02*live+.57*high+.416*energy)
  # Fresh surf spreads laterally as air rises. Keep a short-lived
  # transparent fringe on the wet side of the leading edge.
  zsea=blur(zsea,.317)
  pigment=clip(pigment)
  a=np.stack((zsea,pigment,live,sheen),axis=2)""")
(p/'skin.py').write_text(s)
s=(p/'pilot/bight.py').read_text()
s=s.replace(' bubble'+'s=smooth(t,white0,.156,.882,.0,.997',' bubbles=smooth(t,white0,.153,1.036,.0,.949')
s=s.replace("compile(s,'baywater.py'",'''s=s.replace(" vanish=calc(t,'MULTIPLY',line,key,x=1143,y=3682)",""" vanish=calc(t,'MULTIPLY',line,key,x=1143,y=3682)
 transmission=smooth(t,column,.027,.179,.931,.027,2426,3206)
 thin=calc(t,'MULTIPLY',local,transmission,x=2813,y=3229)
 glimpse=calc(t,'MULTIPLY',thin,clear,x=3089,y=3422)
 vanish=calc(t,'MAXIMUM',vanish,glimpse,x=3362,y=3117)""")
s=s.replace(" white=rgb(t,'MIX',(.31,.42,.445),(.881,.946,.964)"," white=rgb(t,'MIX',(.304,.411,.421),(.741,.856,.889)")
compile(s,'baywater.py\''''.replace("py'","py'"))
s=s.replace("compile(s,'baywater.py,,","compile(s,'baywater.py',")
(p/'bight.py').write_text(s)
