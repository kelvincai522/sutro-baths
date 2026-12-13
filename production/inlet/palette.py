from pummel.light import *
CLEAR=[288,293,294,441,442,*range(479,497),*range(502,514)]
NAME='The first plunge'
OPEN=[(1.,.976),(34.,1.),(96.,.926),(164.,.795),(200.,.713),(231.,0.),(1441.,0.)]
def apply(sc):
 table=dict(company())
 table.update({q['seed']:q for q in json.load(open(BASE/'geometry/perf/sun.json'))['people']})
 return palette(sc,table,CLEAR,OPEN,NAME,{441:(.978,.946,.898),442:(.95,.92,.891),
      288:(.964,.879,.769),293:(.873,.878,.893),294:(.921,.882,.859),
      486:(1.036,.961,.921),487:(.898,.876,.921)})
