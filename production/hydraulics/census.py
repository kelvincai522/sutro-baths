import bpy,json
from pathlib import Path
here=Path(__file__).resolve().parent
with bpy.data.libraries.load(str(here.parent/'scene'/'ARCH.blend')) as (a,b):
 data={k:getattr(a,k) for k in ['objects','worlds','lights','cameras','collections']}
 (here/'cache'/'census.json').write_text(json.dumps(data,indent=1))
 print('Names read',[(k,len(v)) for k,v in data.items()])
