"""Complete the revised western elevation using the tested wall layout and the measured cliff patch."""
from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'shelfplate.py').read_text()
s=s.replace("arg('file','SHINGLE.blend')","arg('file','FARALLON.blend')").replace("/'SURGE.blend'","/'SHINGLE.blend'").replace("import shingle\n","import shingle,foreland,spume\n")
a=s.index(" confirmed=shingle.apply(sc)")
b=s.index(" sc.frame_set(1)",a)
s=s[:a]+''' print('Set upper bank',foreland.apply(sc),flush=True)
 print('Set spray',spume.apply(sc),flush=True)
 doc=next(a for a in bpy.data.texts if 'Off Point Lobos' in a.name)
 doc.cursor_set(len(doc.lines)-1,character=len(doc.lines[-1].body))
 doc.write("""
THE UPPER BANK AND THE SURF

The rock face carries shorter bands of sandstone and shale. The survey
sets the outline, while the individual ledges and talus are inferred.
The 2018 field guide by Medley and Waeber describes the headland at
Stop 6. Look beyond the tramway at frame 279. The finer spray at the
seawall follows the timing of the original breaking waves.
""")
'''+s[b:]
s=s.replace(" print('Check shingle',shingle.verify(sc),flush=True)",""" print('Check shingle',shingle.verify(sc),flush=True)
 print('Verify headland',foreland.verify(sc),flush=True)
 print('Verify fine surf',spume.verify(sc),flush=True)""")
assert s.count('spume.')==2 and s.count('foreland.')==2
(root/'farallon.py').write_text(s)
