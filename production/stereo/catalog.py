"""Content of the stereoscope, keyed to frame numbers and original stereo card IDs."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
root=HERE.parent
out=root.parent/'outputs'
# Frame number, short title, brief description, related photograph.
renders=[
 (50,'The saltwater plunge','Follow the posts through the room. Their bases split the reflections in the long pool, and each carries a pair of curved roof trusses.',44),
 (319,'Above the steps','See how the ropes pass in front of the roof as you move. The timber steps beside the bathers lead straight down into the main pool.',36),
 (414,'The springboard','The diver has just cleared the board. Beyond the tips of his fingers, a line of swimmers crosses the sunlit water.',33),
 (456,'The trail of bubbles','Move along the bubbles in the diver’s wake. From below, his reflection breaks up into bright patches on the underside of the waves.',41),
 (727,'The brass slide','Look through the spray. Water pouring off the end of the brass chute makes its own line of foam behind the rider.',38),
 (824,'The high board','A diver passes between the lamp and the palms. Watch the near column move across the gallery windows as you shift your view.',35),
 (930,'The clock gallery','There’s a quiet conversation just to the left of the clock. Along the rail, warm light catches the wire rims of a visitor’s spectacles.',39),
 (1440,'From the rafters','Find the slide on the near deck, then trace the row of smaller baths toward the far end. The high glass wall runs alongside the great plunge.',43)
]
# Card number, short title, prompt, short credit from card/catalog, related film view.
archive=[
 (38,'The shoot','A group has gathered on the narrow landing. Look closely at the ladder, the feet of the riders and the rail along the wet walk.','Strohmeyer & Wyman',727),
 (33,'In midair','Two divers hang in midair just to the left of the stairs. Follow the line of the deck to see who is waiting for a turn.','Ingersoll View Company',414),
 (36,'On the platform','Rows of bathers face the camera. The festoons above them and the post in the foreground give this pair a particularly clear sense of distance.','Keystone View Company',319),
 (44,'Across the plunge','Begin at the figure standing above the water beside the steps and follow the narrow walks into the hall. The floor appears suspended between the pools.','Universal Photo Art Co.',50),
 (41,'On the raft','A small group floats under the full height of the roof. Trace the panels of glass up from the wall on the left to the ridge overhead.','Strohmeyer & Wyman',456),
 (45,'Beside the rings','Find the pale life rings on the posts. Between the two nearest rings, a bather raises both hands on a small board above the water.','C. H. Graves',319),
 (43,'A forest of iron','The empty platform makes the pattern of posts easy to read. Each column divides into braces, holding up the network of narrow roof bars.','International Stereograph Co.',1440),
 (40,'Walks over water','Follow the diagonal edge of the slide at lower right. Behind it, stairs, walkways and rails cross one another at several different heights.','United Photographic Company',727),
 (35,'Under the gallery','The stair at left runs beneath a terrace of potted plants. Look above the balustrade to see how close the foliage grows to the ironwork.','United Photographic Company',824),
 (39,'The upper promenade','A broad lamp hangs in front of the iron roof. Along the railing, potted palms turn the upper floor into an indoor garden.','United Photographic Company',930),
 (34,'At the turnstile','Read the small signs at the entrance. Below the display, a notice asks visitors to save their peanuts and fruit for outside.','United Photographic Company',930),
 (42,'By the exhibits','Look for the dogs at the base of the potted plant. Look through the foliage to the far railing, then up to the bolts where the iron braces meet.','Strohmeyer & Wyman',930),
 (37,'Sutro’s Garden','Outside the glass hall, figures stand along the cliff. A second line of statuary descends the rocks toward the lower left.','Kinsey’s View Publishing House',1440)
]
def catalogue():
 docs={}
 for p in (HERE/'library').glob('*.json'):
  d=json.loads(p.read_text())
  card=d['resources'][0]['item']
  docs[int(card[-2:])]=d['item']
 frames={int(f):(conv,span) for f,conv,span in json.loads((HERE/'plates.json').read_text())}
 a=[]
 for f,title,desc,related in renders:
  conv,span=frames[f]
  a.append(dict(k='F'+str(f),frame=f,title=title,description=desc,target='P'+str(related),
      convergence=conv,span=span,stamp=f'00:{(f-1)//24:02}:{(f-1)%24:02}',url='Sutro-Baths-companion.html#frame-'+str(f)))
 for n,title,desc,credit,related in archive:
  card=docs[n]
  assert card['rights_information']=='No known restrictions on publication.'
  year=card['created_published_date'].strip('c. ')
  assert year.isdecimal() and len(year)==4
  a.append(dict(k='P'+str(n),frame=0,title=title,description=desc,target='F'+str(related),
    credit=credit,year=year,code='1s107'+str(n),record=card['title'],url=card['link']))
 assert len(set(x['k'] for x in a))==len(a)==21
 assert all(x['target'] in {i['k'] for i in a} for x in a)
 return a
if __name__=='__main__':
 for item in catalogue():print(item['k'],item['title'],item.get('year',item.get('stamp')))
