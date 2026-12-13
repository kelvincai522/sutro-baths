"""Build the photometric and geomorphic changes onto the prior audited scene."""
from pathlib import Path
p=Path(__file__).resolve().parent
r=p.parent
s=(r/'westwall.py').read_text()
s=s.replace('import drydock,waterside,boil,frothcloud,airlight,chimney,westers,flipbook', 'import drydock,waterside,harbour as boil,frothcloud,airlight,chimney,westers,flipbook,breccia,windglass')
s=s.replace(' rocks();armouring();flag();stacks()', ''' rocks();armouring();flag();stacks()
 breccia.apply(sc)''')
s=s.replace(' cam=configure()',''' cam=configure()
 cam.data.dof.aperture_fstop=6.73
 sc.cycles.filter_width=1.293
 sc.render.motion_blur_shutter=.247''')
s=s.replace('at shutter subframes through Geometry Nodes. Leave all four images\nset to Non-Color with Channel Packed alpha.', '''at shutter subframes through Geometry Nodes.

Two more fields supply detail at the surface. The shorter waves on
the water move at speeds set by gravity and surface tension. Wind-slope
holds their gradients, across two different spans of ocean. Spume
follows the current under each crest to track the small bubbles as
they recede, disperse and mix with the next wave. Leave all six
fields on Non-Color with Channel Packed alpha.''')
s=s.replace(" assert len(book)==len(files)==4"," assert len(book)==len(files)==4\n windglass.check()")
s=s.replace('4 packed simulation files','6 packed simulation files')
s=s.replace('SOUNDING.blend','REACH.blend')
(r/'onshore.py').write_text(s)
s=(r/'shoreseal').read_text().replace('westwall','onshore').replace('windows/strath.py','windows/strath.py windows/{windglass,harbour,glintfields,carries,breccia,make_harbour,onto}.py windows/ground/reef/wind/*.exr')
(r/'onshoreseal').write_text(s)
(r/'onshoreseal').chmod(0o700)
