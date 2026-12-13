"""Sanity checks used when installing the local action pass."""
import sys
sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from common import _keys
from collections import Counter
sc=load('case',others=False,props=False,light=False)
for k in ACT:
 o=mesh(sc,k);r=o.parent;a=r.animation_data.action
 print(k,'curves',len(a.fcurves),'parent',r.name,'object',o.name)
 print('interp',Counter(i.interpolation for c in a.fcurves for i in c.keyframe_points),'extrapolation',Counter(c.extrapolation for c in a.fcurves))
 print('mod',[(m.name,m.type) for m in o.modifiers])
 for c in a.fcurves:
  if c.data_path=='location' or k==485 and 'Forearm.R' in c.data_path:
   t,v=_keys(c).T
   q=np.searchsorted(t,[145.,214.])
   print(c.data_path,c.array_index,'anchors',[(t[i-1],v[i-1],t[i],v[i]) for i in q])
