"""Original captions for the 70 items in the Golden Gate NRA online Sutro Baths gallery.
Identifiers match the web companion and are stable across editions.
"""
from collections import Counter
from pathlib import Path
import os,sys
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root/'guide'))
from content import pairs,urls
from archive import archive
catalog=archive()
chapters=[]
def chapter(name,first,words):
 chapters.append([name,[]])
 page('chapter',first,name,words)
def page(typ,ims,title,note='',ref=None):
 if isinstance(ims,int):ims=[ims]
 chapters[-1][1].append(dict(kind=typ,num=ims,title=title,text=note,ref=ref))
def single(k,t,n,ref=None):page('single',k,t,n,ref)
def double(j,k,t,n,ref=None):page('double',[j,k],t,n,ref)
def study(i,headline,note,ref=None):
 p=pairs[i-1]
 k=int(p['id'][1:])
 page('study',k,headline,note,ref)
 chapters[-1][1][-1].update(pair=p,ix=i)
def still(i,headline,note,ref=None):
 page('film',[],headline,note,ref)
 chapters[-1][1][-1].update(ix=i)
chapter('On the Pacific',4,'In October 1890, a photographer looked north from the Cliff House. Follow the small bay between the rocks and the bluff. Within a few years, glass roofs would cover almost the whole inlet.')
double(22,70,'Arriving at the cliffs','A locomotive faces the camera on the Cliff House line. In the group at right are President Benjamin Harrison and Adolph Sutro. Both pictures date from before the baths opened.',('NPS','Park Service history'))
single(48,'The roof takes shape','Exposed roof members stand out against the hillside. At left the more solid boiler house rises beside them. At this stage the ribs are still open to the sky.',('CONST','Other construction views'))
double(5,28,'The building steps downhill','Seen from the city, the low entrance and glass dome barely hint at the height of the pool hall. In the second view, the roof falls toward the sea in long ridges, with its full height visible at the end of each bay.')
double(1,6,'Two different Cliff Houses','The baths, chimney and pool below them barely change between these two views. Look at the building on the rocks. The Park Service identifies the squarer Cliff House in N06 as a later retouch of the earlier view.',('N06','Read the note on retouching'))
double(3,56,'Reading the roof from above','Look for the long parallel bands of glass. They give the orientation of the tanks and the structural bays in the film. The curving road at the top of the bluff is a useful landmark in both photographs.')
double(66,38,'Where the water came from','A figure on the rocks helps give the sea wall scale. An 1896 account describes the path of the water from a basin cut into the reef through settling tanks and on to the pools.',('ENG','Engineering News, 1896'))

chapter('Beyond the entrance',50,'The wheel on the ridge marks the pleasure grounds. Below it a stream of visitors follows the road to the long, low entrance. The swimming pools lay several levels below the street.')
double(37,30,'A wheel and a doorway','The wheel towered over the grounds. The entrance presented a much quieter face to the street. The price displayed at the door in N30 is ten cents. Visitors could pay to enter the building or buy a ticket that included bathing.',('N46','Compare the 1903 price list'))
single(29,'The first flight of steps','Four figures stand across the steps, with a pair of palms framing the group. A great globe hangs above them. At the top of the stairs, light streams in around the doorway.')
double(27,39,'Organizing a visit','One leaflet invites groups to arrange an outing. The other explains where to leave valuables and how to use the safekeeping service. These records helped set the tone of the instructions painted around the model.')
double(59,57,'At the top of the building','Glazed cases, a richly decorated kiosk and palms occupied the same broad space as the open view of the tanks. The roof grid overhead ties the exhibition rooms to the hall below.')
double(63,7,'A museum above the plunge','The seal display belongs to the museum. In the promenade photograph, visitors could rest by the planters or walk to the railing and look down. The film borrows the rhythm of those planters for the clock gallery.',('N07','Promenade description'))
single(49,'Light behind the glass','As daylight fades, the panels of the dome take on the role of lamps. The movie takes place in the afternoon. This view helped distinguish the areas of glazing from the solid walls and ledges.')

chapter('Inside the pool hall',54,'Find the strip of floor that runs away from the camera beside the smaller tanks. It meets the broad platform at a right angle. The film travels north along the main pool, then turns back over the smaller baths.')
single(21,'Across the smaller tanks','With few people in the hall, it is easier to follow the narrow walks and the line of columns. At right, a line of slides projects over the water. The number of uncovered tanks changed over the life of the baths.',('HALLDATES','John Martini on the changing layout'))
double(34,36,'The open water','The columns seem to stand directly in the pool. Their footings are easier to read in N34. In N36 the pale curve of a slide and the diagonal roof bracing show how much structure could fit into a single bay.')
page('plan',[],'Four positions in the hall','The four stationary cameras in the Blender project use the roof, columns and edges of the pool as reference points. The next four pages pair the scans with their corresponding renders. Each pairing is a study of the view, made with the cast, light and water of the film.',('PLAN','Historic plan and dimensions'))
study(1,'Where the steps meet','Two narrow flights meet at the edge of a broad platform. The study follows this landing and adds a slide at the right, visible in the Billington view. Wulzen’s clock is to the left of the arch. The film places it inside the arch, following N53.',('N35','Compare the south slide'))
study(2,'Columns standing in the pool','Three landmarks establish depth in this steep view. First come the column feet in the water, then the near corner of the platform and finally the arch above the far gallery. The springboard in the film clears the first line of columns.',('N42','Return to the main deck'))
study(3,'The clock moves','This photograph places the clock within the arch. Compare the position in N42, dated April 8, 1900. Historian John Martini dates the move back to the balcony to early 1900. The model follows N53.',('HALLDATES','Read the clock chronology'))
study(4,'A curve in the foreground','The outline at the right of the photograph gives the slide its steep back and nearly level exit. A contemporary engineering account describes water running over a brass lining. The model uses both clues.',('ENG','Engineering News, 1896'))
double(40,43,'Two days in May','A horizontal bar crosses both of these photographs. Look below it for the diagonal slides and the ring at the center. Wulzen returned to nearly the same position on two days in May 1900. The swimmers have changed places.')
single(58,'From the far end','Here the high windows are on the right. The row of tanks leads back toward the end where the film begins. The photograph helped check the repeating intervals between the narrow walks.')
still(12,'Three bays of light','At the end of the minute the camera looks across the entire hall. The columns divide the long span into smaller views. The cool color of the water, green paint on the iron and warm light coming through the roof are interpretations.')

chapter('A day at the baths',33,'On May 1, 1897, spectators packed the tiers. They lean out over the railings and fill even the corners of the upper rows. A ribbon of bathers in dark suits lines the deck.')
double(32,51,'Room for a crowd','A white panel stands by the edge of the water. In both photographs the crowd extends well above it and disappears behind the columns. The film distributes visitors through the galleries and leaves room to move on the deck.')
single(31,'Waiting at the rail','In the front row, swimmers sit with their legs over the edge. A second line stands directly behind them. Look for this change in height along the rail in the film.')
double(47,62,'Looking back at the camera','A bather balances on another swimmer’s shoulders. Beyond them, people watch from the upper level. In the second photograph the photographer has pulled much farther back, placing the gallery and a slide in one frame.')
single(46,'What a ticket bought','Admission cost ten cents. A quarter included a swim. In 1897 the baths twice refused pool access to John Harris, a Black visitor. He sued and won. The program reads December 6, 1903. The catalog lists 1908.',('HARRIS','John Harris and unequal access'))
double(9,69,'Changing costumes','These color photographs show a later generation at the baths. The towels, rails and wet timber are useful references for the model. For the early swimming costumes, the better guides are the dark suits in N31 and the films of 1897.',('E1','Watch an 1897 Edison film'))
double(24,25,'One view, two dates','The floating platform, swimmers and even the tracks they make in the water line up in these two records. N24 includes more of the hall and carries a Robert W. Price credit. N25 is a tighter view. The catalog dates disagree, so treat them as variants of one photograph.')
still(8,'At the end of the slide','The camera approaches the north wall at water level. It catches the moment the rider’s feet hit the pool. The rapid exit and spreading splash take their cue from the surviving films of the slides.',('E2','A second 1897 Edison film'))

chapter('Later attractions',14,'The glazed dome still marks the entrance in this 1943 view. From inside, the building would have felt quite different by then. Part of the great plunge had become a skating rink.')
double(10,15,'A changing entrance','Compare the triangular pediment at the center of the first view with the towers in the second. Cars gather in front of the later building. A queue stretches along the wall toward the entrance.')
double(13,17,'Through colored glass','The warm yellow and cool blue panels are among the strongest colors in these later pictures. They show how translucent glazing softened the view outside. Their exact colors in 1900 are uncertain.')
double(16,18,'A new division','The crossed braces are easy to follow above the changing rooms. On the left side of N18, a dark partition rises to the roof. In the movie that space is open to the light from the western windows.')
double(8,52,'Ice inside the hall','From above, the rows of seats curve around the ice. At rink level, a painted mountain landscape gives the room a new horizon. The roof trusses remain visible high above the skaters.',('N08','How the rink was installed'))
double(2,23,'The same tram twice','Both scans carry GOGA 3386.011. Even the marks in the sky match. One entry says 1951 and the other says about 1966. The Park Service places the opening of the Sky Tram in 1955, which makes the earlier date doubtful.',('TRAM','Park Service tram history'))
double(11,12,'Out over the surf','These photographs move from a distant view to a close look at the passengers. The service crossed the basin from the Cliff House toward Point Lobos. The same date problem applies here as on the preceding page.',('SKY','Sky Tram photographs'))
single(44,'Above the road','The entrance and the little domes are still easy to pick out beside the road. Beyond the roofs lie the exposed rocks and lines of breaking surf. Follow the road back toward the neighboring Cliff House.')

chapter('The last photographs',55,'Fire swept through the remaining structure on June 26, 1966. In this extraordinary view from inside, the flames are already visible behind the line of columns. The stair rails, hanging lamps and roof are still in place.')
double(19,20,'Two views of the fire','From above, a jet of water reaches into the smoke at the entrance. On the seaward side the smoke outlines the arched roofs. Their curved profiles recall the ends of the roofs on the early postcards.',('N01','See the early roofline'))
double(26,45,'A plume above the point','The two scans show the same plume and the same breaking waves. One retains a wider border and a different color cast. They are two records of a single aerial view of the fire.')
double(61,65,'A question of timing','The catalog places these pictures after the fire. Look closely at how much of the roof and gallery survives in each. The date is uncertain. Compare the photographs taken on June 18 and June 29, 1966, on either side of the fire.',('END','Dated before and after views'))
double(64,67,'The seats stand empty','The narrow ledges on the left once carried row after row of spectators. With the crowd gone, the railings and the tall column base are easier to see. Neither scan gives a reliable date.')
double(60,68,'November 1, 1966','The building that once filled the inlet has gone. At the old entrance, the concrete foundations now stand in the open air. Return to the October 1890 view to see the shoreline before construction began.',('N04','Return to the first photograph'))
urls['END']='https://cliffhouseproject.com/environs/sutrobaths/destruction/destruction.htm'
urls['TRAM']='https://www.nps.gov/goga/learn/historyculture/vestiges-cliff-house.htm'
urls['SKY']='https://www.cliffhouseproject.com/history/skytram/skytram.htm'
points={n for _,ps in chapters for z in ps for n in z['num']}
assert points==set(range(1,71)),(set(range(1,71))-points,points-set(range(1,71)))
assert sum(len(z['num']) for _,ps in chapters for z in ps)==70
if __name__=='__main__':
 print([(s,len(ps)) for s,ps in chapters]);print(2+sum(len(ps) for s,ps in chapters)+1)
