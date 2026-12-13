from pathlib import Path
import bpy
with bpy.data.libraries.load(str(Path.cwd()/'scene'/'DAWN.blend'),link=False) as (s,d):
 for section in ['Drops and bubbles • high','Sheet • high','Flow • high','Spindrift • ','Swan •','Jets •','Water on the hands']:
  a=[n for n in s.objects+s.node_groups+s.images+s.materials if n.startswith(section)]
  print(section,len(a),sorted(a)[:2],sorted(a)[-2:])
 print([n for n in s.objects if '444' in n and 'Ser' not in n][:12])
