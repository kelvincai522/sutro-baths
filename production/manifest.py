import bpy,json
from pathlib import Path
with bpy.data.libraries.load(str(Path.cwd()/'scene/SURF.blend'),link=False) as (a,b):
 rows={k:sorted(getattr(a,k)) for k in ('objects','materials','collections','meshes','images','scenes')}
Path('windows/ground/manifest.json').write_text(json.dumps(rows,indent=1))
print('counts',[(k,len(v)) for k,v in rows.items()])
