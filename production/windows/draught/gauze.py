from pathlib import Path
base=Path(__file__).parent
s=(base/'runnel_twill.py').read_text()
def tune(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
tune('seed=curve(dz,.062,.006)','seed=curve(dz,.102,.011)')
tune('rim=blur(seed,4.127)','rim=blur(seed,5.33)')
tune('curve(rim,.032,.472)','curve(rim,.013,.364)')
tune('curve(blur(width,2.415),.114,.428)','curve(blur(width,3.165),.014,.295)')
tune('h0=thickness+.0131*thin*margin*curve(head,.007,.051)','''# The thin wash can run out onto dry sand before bubbles arrive.
  # Hold this volume for a few shutters, where a cluster of stones
  # deflects the returning stream.
  film=blur(head,2.348)*thin*(1.-.873*curve(bump,.021,.119))
  h0=thickness+.0232*thin*margin*curve(head,.0012,.026)
  rim2=curve(film,.001,.032)*curve(soil,.502,.86)*support
  h0+=rim2*(.0071+.018*margin)*curve(h0,.105,.0087)
  diff=np.maximum(diff,rim2)''')
tune('white=clip(white*(.52+.48*curve(h0,.037,.253)))','''white=clip(white*(.38+.62*curve(h0,.026,.278))*(1.-.136*collapse))
  white+=.037*clip(margin-.372)*rim2*clip(dz*20.)''')
tune('live0+diff*(.154*curtain-.526*live0)','live0+diff*(.104*curtain-.619*live0)')
(base/'runnel.py').write_text(s)
s=(base/'coating_twill.py').read_text().replace('d0,.005,.219,.149,.961','d0,.007,.235,.163,.987').replace('white0,.182,1.123,.0,.948','white0,.203,1.164,.0,.929').replace("column,.012,.166,.974,.039","column,.004,.145,.852,.051").replace("('baywater','capillary')","('baywater','capillary')")
tune('fac,.302,-.355','fac,.334,-.414')
(base/'coating.py').write_text(s)
