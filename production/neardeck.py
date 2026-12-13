"""Measurements for the cast seen between the submerged passage and the clock gallery."""
from cabinet import *
swimming={
229:(605,647,750,796),230:(615,643,744,786),234:(614,656,777,814),
235:(622,656,777,811),238:(599,612,661,707),241:(596,610,682,725),
344:(1068,1128,1218,1264),345:(1037,1083,1168,1218),343:(1148,1187,1254,1290)}
standing={k:(614,675,855,902) for k in (556,557,558,559,560)}
standing.update({609:(1135,1189,1284,1333),614:(1067,1117,1220,1267),615:(1067,1115,1220,1265),
 626:(901,954,1098,1150),627:(692,777,1094,1160)})
riding={449:(1172,1229,1353,1394),450:(1058,1113,1388,1439)}
passes={**swimming,**standing,**riding}
named={r['seed']:r for g in ('deck','longpool','saline','planks','action') for r in json.loads((G/'perf'/(g+'.json')).read_text())['people'] if r['seed'] in passes}
assert len(named)==len(passes)
