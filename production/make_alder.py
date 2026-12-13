"""Install the latest deck and clock-gallery performances in the tested underwater scene."""
from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'pond.py').read_text()
s=s.replace("'POND.blend' if check else 'DELTA.blend'","'ALDER.blend' if check else 'POND.blend'")
s=s.replace("else 'POND.blend')\nimport boweye","else 'ALDER.blend')\nimport boweye")
a=s.index("if not check:\n for label,module,params in waterpass:")
b=s.index("assert 'AT THE WATERLINE'",a)
s=s[:a]+'''import newreach,turnstroke,turnheads,gathering,arrival,springline
import gentleman,encounter,leafage,bristles,fibreline,pearlset,warmth,tresses,balancing
living=[
 ('Breath on the right',newreach,()),
 ('Spray at the left catch',turnstroke,('drift',)),
 ('Three gestures on the deck',turnheads,()),
 ('Two walkers and their skirts',gathering,()),
 ('Speaking and turning',arrival,()),
 ('In the air',springline,()),
 ('Gesture at the clock',gentleman,()),
 ('Four faces at the clock',encounter,()),
 ('Palm fronds',leafage,()),
 ('Felt and feathers',bristles,()),
 ('Whiskers',fibreline,()),
 ('Pearl drops',pearlset,()),
 ('Complexion',warmth,()),
 ('At the nape',tresses,()),
 ('At the guard chair',balancing,())]
if not check:
 # These carriers can be linked to other costumes in a full house.
 for provider,identifiers in [(gathering,gathering._CAST),(balancing.B,balancing._END)]:
  for number in identifiers:
   for obj in provider._objects(sc,number):
    if obj.data.users>1:
     old=obj.data
     obj.data=old.copy()
     print('Private costume',obj.name,old.name,flush=True)
     assert obj.data.users==1 and len(obj.data.vertices)==len(old.vertices)
     assert list(obj.data.materials)==list(old.materials)
 for label,module,params in living:update(label,module.apply,*params)
 note=next(t for t in bpy.data.texts if t.name.startswith('READ ME'))
 note.write("""
ACROSS THE DECK AND INTO THE GALLERY

Frame 155   Two women walk abreast. The hems and the piping follow
            their knees as their feet take turns carrying their weight.
Frame 167   On the open deck a bather brushes his collar.
Frame 174   A man on the far side rubs his ear as another answers
            a friend. In the long bath the right hand enters the water.
Frame 193   The woman by the slide turns and leans on the handrail.
Frame 198   The swimmer lowers his head and takes a longer stroke.

The near swimmer has a separate field of short waves and bubbles on
frames 146–213. Look in Right-hand breath • inward sweep for the jets
and projecting sheets. Their paths were calculated from the motion of
the swimmer. Reposing him leaves the water at its original timing.

Frame 406   At the top of his dive, the swimmer gathers his hands and
            reaches forward. The shoulder and wool follow the motion.

Frame 965   The man in the hat gestures and his companion turns.
Frame 976   Look at the hat brims, hair, whiskers and pearl earrings.
Frame 992   The palms stand behind the gathering, against the glass.
Frame 1012  Look down at the bathers balanced on the divider.

Gesture and facial controls are in the armatures. The costume details
are animated with modifiers, stored point attributes and keyed inputs.
The entire minute can play without running a Python script.
""")
 sc.frame_set(1);bpy.context.view_layer.update()
assert 'ACROSS THE DECK AND INTO THE GALLERY' in next(t for t in bpy.data.texts if t.name.startswith('READ ME')).as_string()
for label,module,params in living:update(label,module.verify,*params)
'''+s[b:]
s=s.replace('==3173','==3309').replace('==3297','==3433').replace('==123\n','==124\n')
assert all(t in s for t in ['==3309','==3433','==124\n',"else 'ALDER.blend')\nimport boweye","'ALDER.blend' if check else 'POND.blend'"])
(root/'alder.py').write_text(s)
