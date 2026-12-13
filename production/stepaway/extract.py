import sys,os
sys.path.insert(0,os.path.join(os.getcwd(),'stepaway'))
from lite import *
sc,body,detail=get()
f=np.arange(287.,434.01,.25)
p=B._sample(body,539,f)
rig=body.parent
print('Skeleton', np.round(p.sk,4), 'Length',p.lengths,'Root',p.root[0], 'Scale',np.min(p.scale,0),np.max(p.scale,0))
np.savez(d/'motion.npz',fr=f,sk=p.sk,raw=p.raw,orig=p.orig,loc=p.loc,rest=p.rest,scale=p.scale,root=p.root)
for n,cols in p.channels.items():
    c=cols[0]
    pts=np.array(P._keys(c))[:,0]
    around=pts[(pts>286)&(pts<436)]
    if len(around):
        print(n,len(cols),len(around),around[:5],around[-5:],np.unique(pts%1)[:4],set(pt.interpolation for pt in c.keyframe_points))
for o in (body,detail):
    for m in o.modifiers:
        if m.type=='ARMATURE':
            m.show_viewport=False
            print('DQ',m.use_deform_preserve_volume)
            continue
        g=m.node_group
        print('modifier',g.name)
        for n in g.nodes:
            if n.type!='VALUE':continue
            c=g.animation_data.action.fcurves.find(n.outputs[0].path_from_id('default_value')) if g.animation_data and g.animation_data.action else None
            print('    ',n.label,n.outputs[0].default_value,[round(c.evaluate(float(t)),2) for t in (301,358,390,411,431)] if c else '-')
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
for o in (body,detail):
    w=weights(o)
    tag='body' if o is body else 'trim'
    tri,mat=surf(o)
    raw=P._coords(o)
    def readeval(t):
        sc.frame_set(t)
        return P._coords(o.evaluated_get(dg))
    v=readeval(390)
    sel=w[:,[9,16,12,19]].sum(1)>.5
    print('shape change',tag,raw.shape,v.shape,'change',np.max(abs(v[sel]-raw[sel]),0))
    for t in (290,365,403,431):
        test=readeval(t)
        print('    at',t,'diff',np.max(abs(test[sel]-v[sel]),0))
    np.savez(d/(tag+'.npz'),v=v,w=w,tri=tri,mat=mat,raw=raw)
for o in sc.objects:
    if o in (body,detail) or o.type!='MESH': continue
    o=o.evaluated_get(dg)
    v=point(o)
    tri,mat=surf(o)
    sel=((v[tri].min(1)<[1,.6,.94])&(v[tri].max(1)>[-1.,-.6,-2.3])).all(1)
    print(o.name,len(sel),sel.sum(),v[tri[sel]].min((0,1)),v[tri[sel]].max((0,1)))
    np.savez(d/(o.name.split()[0]+'.npz'),v=v,tri=tri[sel],mat=mat[sel])
