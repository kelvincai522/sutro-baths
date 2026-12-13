from neardeck import *
first={443:(468,498,614,650),445:(457,498,616,654),
 **{i:(455,507,1235,1280) for i in range(545,550)},
 550:(465,511,1192,1255),551:(471,512,1192,1255),552:(475,519,1183,1238),
 613:(471,510,1321,1390)}
later={**{i:(591,663,847,880) for i in range(579,585)},
 **{i:(1076,1167,1375,1410) for i in (530,531,534,535,536,537,538,539,543,544)},
 554:(585,632,1144,1205),555:(586,651,1145,1206),625:(727,786,887,936),612:(1125,1184,1367,1440)}
lineup={**first,**later}
q0={x['seed']:x for g in ('deck','action','lookout','planks') for x in json.loads((G/'perf'/(g+'.json')).read_text())['people']}
members={k:q0[k] for k in lineup}
assert not (set(lineup)&set(passes))
if __name__=='__main__':
 import coast.detail as c
 import skinpatterns
 c.crew.update(members);c.standing.update(lineup)
 for k in first:
  if k==443:del c.standing[k]
 for key in set(r['key'] for r in members.values()):skinpatterns.build(key)
 print(sorted(set(r['key'] for r in members.values())))
 out={k:c.dress(k) for k in lineup}
 (NEAR/'sundry.json').write_text(json.dumps(out,indent=1))
 print(len(out),'additional bathers')
