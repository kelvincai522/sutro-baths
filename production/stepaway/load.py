import sys,bpy,os, numpy as np
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(d.parent/'scene/TOWER.blend'), link=False) as (s,t):
    names=[n for n in s.objects if '539' in n or 'Handrails and access steps' in n or 'Raised walkways' in n or 'Walkway • diagonal iron' in n]
    print('Found',names,flush=True)
    t.objects=[n for n in names if n.startswith(('Coming out','Sea bathing','Handrails and access steps','Raised walkways','Walkway • diagonal iron'))]
for o in bpy.data.objects:
    if len(o.users_collection)==0: sc.collection.objects.link(o)
    print('Object',o.type, o.name, o.data.name if o.data else '--', len(o.data.vertices) if o.type=='MESH' else '', o.parent.name if o.parent else '--')
    print('    Modifiers',[(m.name,m.type) for m in o.modifiers])
    if o.type!='MESH':continue
    print('    Attributes',list(o.data.attributes.keys())[:70])
    if o.data.shape_keys: print('    Keys',list(o.data.shape_keys.key_blocks.keys()))
print('Images',len(bpy.data.images))
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(d/'extract.blend'),compress=False)
