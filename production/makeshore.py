"""Preserve the separate surf scene as a packed file with its native camera."""
from pathlib import Path
import sys,os
root=Path(__file__).resolve().parent
key='SURGE'
western='cart' in sys.argv
south='yard' in sys.argv
if western and not south:raise ValueError('Cart version requires yard')
source=(root/'coastair.py').read_text()
extra=['mouthglass','pipework','crosswash','stonewall','sidecut']
if south:extra+=['stackyard']
if western:extra+=['railhand']
source=source.replace('GALE.blend',key+'.blend')
source=source.replace('sc=bpy.context.scene','import '+','.join(extra)+'\nsc=bpy.context.scene')
mods=[]
tests=[]
for m in extra:
 fn='install' if m=='crosswash' else 'apply'
 mods.append(" print('Adding "+m+"',"+m+"."+fn+"(sc),flush=True)")
 tests.append(" print('Check "+m+"',"+m+".verify(sc),flush=True)")
source=source.replace(" runoff.apply(sc)"," runoff.apply(sc)\n"+'\n'.join(mods))
source=source.replace(' runoff.check(sc)',' runoff.check(sc)\n'+'\n'.join(tests))
source=source.replace('   clearstrand.compare(sc,f)','   clearstrand.compare(sc,f)\n   crosswash.compare(sc,f)')
source=source.replace('9 packed simulation files','15 packed simulation files')
source=source.replace('all nine fields on Non-Color with Channel Packed alpha.',"""the numerical maps on Non-Color with Channel Packed alpha.

By Flag Rock the water divides around the stones at the base of the
wall. The local grid has 22 steps per frame. Six packed fields carry
the water level and foam, wetting and separate, wind-driven droplets.
The first nine maps and these six local maps are stored in the file.

LOOK ALONG THE WEST WALL

The sash is divided into 1,650 individual lights. The sheet glass
takes both its faces into account as the camera moves past it. At the
foot of the wall, 931 additional stones stand in the swash near the
yard, and another 902 line the edge below the tracks. Water drains
back through the fractures, darkening the stone until it dries.

On the crest of the breakwater, look for a dark line on posts.
This detail follows a view from the Cliff House around 1901.
The timber, supports and joints are interpretations. The photo
does not specify its purpose. The source is OpenSFHistory,
photograph wnp70.0410 from the Marilyn Blaisdell Collection.""")
if south:
 source=source.replace('The OpenSFHistory negatives','The light and dark piles near the works are visible in the view\nnumbered wnp4.0031b. The contents of the heaps and arrangement\nof the stock are estimates. The OpenSFHistory negatives')
 if western:
  source=source.replace('The light and dark piles','The worker at the tramway is an imagined figure.\nThe light and dark piles')
(root/'shoreplate.py').write_text(source)
cmd=(root/'shipseal').read_text().replace('coastair','shoreplate')
cmd=cmd.replace('key="${1:?name of exposure}"','key="${1:-SURGE}"')
cmd=cmd.replace('sha256sum shoreplate.py','sha256sum shoreplate.py windows/{'+','.join(extra)+'}.py windows/revet/{placement.npz,lace/maps/*} windows/causeway/layout.json ')
(root/'shipagain').write_text(cmd)
(root/'shipagain').chmod(0o700)
print('To confirm',extra)
