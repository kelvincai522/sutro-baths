from pathlib import Path
d=Path(__file__).parent
s=(d/'runnel_bead.py').read_text()
def change(o,n):
 global s
 assert o in s
 s=s.replace(o,n)
change("offer=frac*fast*support*curve(dz,.002,.113)*(.12+.88*bore)","""width=blur(bore*fast,3.37)
  moving=blur(fast,1.647)
  # Spread the source on the shoreward face as well as the back of
  # the bore. Avoid drawing a second trough parallel to the leading edge.
  offer=frac*moving*support*curve(dz,.004,.164)*(.22+.78*width)""")
change("give,take=send(dz,u,v,offer,cross,along,base,travel,dx)","""avx,avy=blur(fast*u,1.873),blur(fast*v,1.873)
  mean=np.maximum(.041,blur(fast,1.873))
  give,take=send(dz,avx/mean,avy/mean,offer,.774*cross,along,base,travel,dx)""")
change("thickness=np.maximum(.0,dz-take+give2)","""thickness=np.maximum(.0,dz-blur(take,1.117)+give2)
  seed=curve(dz,.062,.006)
  rim=blur(seed,4.127)
  # Reconstruct the slope of the face as water peels off the tongue.
  # Keep the contact shallow where a new packet runs over bare sand.
  collapse=curve(rim,.032,.472)*clip(support+.096)*curve(blur(width,2.415),.114,.428)
  throat=blur(thickness,2.187)
  lead=throat*(.124+.233*curve(dz,.049,.271))
  layer=thickness*(1.-.856*collapse)+lead*collapse
  thickness=layer""")
change("diff=curve(blur(np.abs(take)+give2,1.),.0,.013)*support","diff=curve(blur(np.abs(take)+give2,1.),.0,.013)*support")
change("h3=h1*(1.-.446*active)+h2*.446*active","h3=h1*(1.-.739*active)+h2*.739*active")
change("white=clip(white*(.47+.53*curve(h0,.034,.279)))","white=clip(white*(.52+.48*curve(h0,.037,.253)))")
(d/'runnel.py').write_text(s)
