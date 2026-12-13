p='patrons.py'
s=open('patrons_v3.py').read().replace("if pose=='rail':lean+=9.+(1.031-barheight)*48.","if pose=='rail':lean+=10.48+(1.031-barheight)*52.")
i=s.index("   # Rail is 0.39 m");j=s.index(" return alive",i)
s=s[:i]+'''   # Contact the cap rail or pipe with the fingers curling beyond the edge.
   distance=.39;zrail=barheight
   if loc[2]==P:
    if loc[1]>79.6 and loc[0]<23.4:distance=loc[1]-81.29
    elif loc[1]>79.64 and loc[0]<=46.8:distance=loc[1]-79.632;zrail=.985
    elif a==-90:distance=loc[0]-46.843-.109
    elif a==180:distance=3.221-loc[1]-.109
   elif barheight==.85:distance=loc[0]-46.843-.061
   elif loc[1]<23.:distance=loc[1]-22.127
   else:
    y0=DIVIDERS[abs(DIVIDERS-loc[1]).argmin()]
    distance=loc[1]-y0+.188
   if barheight==.862:
    pose_hand=Ry(s*7.)@Rx(-71.)@Rz(-s*67.)
    wrist_forward=distance-.037
    wrist_high=zrail+(.074 if not b.f else .070)
   else:
    pose_hand=Ry(s*5.12)@Rx(-86.56)@Rz(-s*63.69)
    wrist_forward=distance+.012
    wrist_high=zrail+(.0672 if not b.f else .0645)
   b.reach(s,v3(.214*s-shift,-wrist_forward,wrist_high-hip),v3(.75*s,.29,-1.),lift=-3.2,shrug=10,spin=-58,hand=pose_hand)
''' +s[j:]
open(p,'w').write(s)
