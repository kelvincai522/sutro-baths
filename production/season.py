"""Nominal division of the remaining negatives. No frame is shared between lanes."""
import sys
from deltaorder import lanes,frames
from post.exposures import rolls
parts={
 'Gallery':[f for f in lanes['A'] if f<1053 and not 382<=f<=431],
 'Board':frames((782,847)),
 'West':frames((517,651),(1153,1238)),
 'Final':frames((1239,1302)),
 'Tide':frames((1303,1368)),
 'Return':frames((1369,1440))
}
alder=frames((382,431),(949,1052),(144,215),(848,948),(1053,1152))
all_delta=sorted(sum(parts.values(),[]))
assert all_delta==frames((1,95),(232,381),(517,847),(1153,1440))
assert len(all_delta)==864 and len(alder)==427
assert sorted(all_delta+alder+frames((96,143),(216,231),(432,516)))==list(range(1,1441))
def request():
 tokens=sys.argv[1:]
 if not tokens:
  print({k:(len(a),a[0],a[-1]) for k,a in parts.items()})
  return
 if tokens[0]=='Alder':
  a=alder;tag='Alder'
  if len(tokens)>1:
   z=list(map(int,tokens[1:]))
   assert len(z)==2
   a=[f for f in a if z[0]<=f<=z[1]]
 else:
  tag='Delta'
  if tokens[0] in parts:
   a=sum((parts[x] for x in tokens),[])
  else:
   assert len(tokens)%2==0
   z=list(map(int,tokens))
   a=frames(*zip(z[::2],z[1::2]))
   assert all(f in all_delta for f in a)
 assert a and len(set(a))==len(a)
 for f in a:assert rolls()[1][f]==(tag,88),(tag,f,rolls()[1][f])
 print(','.join(map(str,a)))
if __name__=='__main__':request()
