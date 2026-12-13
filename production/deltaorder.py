"""Disjoint strips of the camera roll. Each clip includes temporal handles."""
import sys
def frames(*pairs):
 return [f for a,b in pairs for f in range(a,b+1)]
lanes={
 'A':frames((390,431),(1,95),(673,746),(232,389),(652,672),(747,781),(1053,1152)),
 'B':frames((782,867),(517,651),(868,948),(1153,1248)),
 'C':frames((1249,1312)),
 'D':frames((1313,1376)),
 'E':frames((1377,1440))}
target=frames((1,95),(232,431),(517,948),(1053,1440))
assert sorted(sum(lanes.values(),[]))==target
assert len(set(target))==1115
def plan(keys):
 a=sum([lanes[k] for k in keys],[])
 assert len(a)==len(set(a))
 return ','.join(str(i) for i in a)
if __name__=='__main__':
 if len(sys.argv)==1:print({x:len(y) for x,y in lanes.items()})
 else:print(plan(sys.argv[1]))
