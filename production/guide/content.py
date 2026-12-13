"""Text, captions, source list and optical data for the film companion."""
from archive import *
from plan import marks,state,media_plan
import urllib.parse
urls={
 'TALUS':'https://www.nps.gov/goga/learn/historyculture/upload/Sutro-Historic-District-CLR-1993.pdf#page=51',
 'TERRAIN':'https://www.fisheries.noaa.gov/inport/item/73506',
 'MARIN':'https://www.usgs.gov/3d-elevation-program',
 'NOAA':'https://www.ncei.noaa.gov/products/coastal-elevation-models',
 'COASTMAP':'https://historicalcharts.noaa.gov/includes/downloadsingle.php?filename=5532-01-1903&fileExt=.jpg',
 'SHORELIFE':'https://www.nps.gov/places/000/3-animals-of-lands-end.htm',
 'GULL':'https://www.allaboutbirds.org/guide/Western_Gull/id',
 'WAVES':'https://disneyanimation.com/publications/moana-crashing-waves/',
 'SPUME':'https://www.nps.gov/subjects/sound/sounds-ocean.htm',
 'BIRD':'https://www.nps.gov/subjects/sound/sounds-western-gull.htm',
 'SHINGLE':'https://opengameart.org/content/beach-ocean-waves',
 'BATH':'https://pubs.usgs.gov/ds/781/OffshoreSanFrancisco/metadata/Bathymetry_OffshoreSanFrancisco_metadata.html',
 'POCKETS':'https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/on-the-rise-of-small-air-bubbles-in-water/ABCF30732DF6006591F558C96BC3BBDC',
 'WAKE':'https://link.springer.com/article/10.1007/s12283-019-0306-5',
 'FRAGMENT':'https://arxiv.org/abs/2112.06480',
 'UNDER':'https://beforesandafters.com/2022/12/21/why-the-cg-water-in-the-way-of-water-looks-so-good/',
 'JET':'https://www.annualreviews.org/content/journals/10.1146/annurev.fluid.39.050905.110214',
 'FOAM':'https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JC020193',
 'SLP':'https://people.computing.clemson.edu/~jtessen/reports/papers_files/coursenotes2004.pdf#page=9',
 'DRIP':'https://www.wetafx.co.nz/assets/Uploads/PDFs/siggraph2019_drips-v2.pdf',
 'SKIN':'https://la.disneyresearch.com/wp-content/uploads/Practical-Dynamic-Facial-Appearance-Modeling-and-Acquisition-Paper1.pdf',
 'EMILY':'https://vgl.ict.usc.edu/Research/DigitalEmily/',
 'EYES':'https://media.disneyanimation.com/uploads/production/publication_asset/66/asset/realisticEyeMotion.pdf#page=1',
 'IRA':'https://vgl.ict.usc.edu/Research/DigitalIra/digitalIraPoster.pdf#page=1',
 'FACES':'https://www.fxguide.com/fxfeatured/exclusive-joe-letteri-discusses-weta-fxs-new-facial-pipeline-on-avatar-2/',
 'LENS':'https://www.arri.com/en/learn/image-science/arri-textures',
 'HALLDATES':'https://cliffhouseproject.com/environs/sutrobaths/interior/interior.htm#timeline',
 'CLIFF':'https://cliffhouseproject.com/environs/sutrobaths/interior/interior.htm',
 'BLUE':'https://cliffhouseproject.com/environs/sutrobaths/blueprints/blueprints.htm',
 'KOCH':'https://cliffhouseproject.com/photos/koch/Sutro%20Baths%20booklet/booklet.htm',
 'CONST':'https://cliffhouseproject.com/environs/sutrobaths/construction/construction.htm',
 'NPS':'https://www.nps.gov/goga/learn/historyculture/sutro-baths.htm',
 'PHOTOS':'https://www.nps.gov/media/photo/gallery.htm?pg=131413&id=1CEADB42-155D-4519-3E9EDB354A5020E1',
 'OPEN':'https://opensfhistory.org/Photoset/Sutro_Baths',
 'PLAN':'https://www.nps.gov/goga/learn/historyculture/upload/Sutro-Historic-District-CLR-1993.pdf#page=52',
 'LIST':'https://www.nps.gov/goga/learn/historyculture/upload/Sutro-Historic-District-CLR-1993.pdf#page=54',
 'ENG':'https://upload.wikimedia.org/wikipedia/commons/b/bc/Engineering_News_and_American_Railway_Journal_1896-11-26-_Vol_36_Iss_22_%28IA_sim_enr_1896-11-26_36_22%29.pdf#page=3',
 'E1':'https://www.loc.gov/item/00694313/','E2':'https://www.loc.gov/item/00694314/',
 'SWIM':'https://ishof.org/honoree/honoree-john-trudgen/',
 'HARRIS':'https://www.nps.gov/goga/learn/historyculture/john-harris-civil-rights.htm',
 'SPECS':'https://collection.sciencemuseumgroup.org.uk/objects/co8226438/pair-of-metal-oval-rimmed-spectacles',
 'CAP':'https://www.gutenberg.org/cache/epub/37586/pg37586-images.html',
 'BATHING':'https://www.metmuseum.org/art/collection/search/174700',
 'HAT':'https://www.metmuseum.org/art/collection/search/107279',
 'HUMAN':'https://github.com/makehumancommunity/makehuman',
 'HUMANPACK':'https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html',
 'POLY':'https://polyhaven.com/license',
 'SAMPLES':'https://versilian-studios.com/vsco-community/',
 'ORCHESTRA':'https://github.com/sgossner/VSCO-2-CE',
 'HALL':'https://commons.wikimedia.org/wiki/File:Indoor_swimming_pool_hall.ogg',
 'WATER':'https://opengameart.org/content/40-cc0-water-splash-slime-sfx',
 'PELUDO':'https://opengameart.org/content/water-splash-and-sand-footsteps',
 'THIMRAS':'https://opengameart.org/content/ocean-splash',
 'FOOT':'https://spritepilot.com/free-game-assets/sound-effects/movement',
 'BEVAN':'https://github.com/google/fonts/tree/main/ofl/bevan',
 'LIBRE':'https://github.com/google/fonts/tree/main/ofl/librebaskerville',
 'OSWALD':'https://github.com/google/fonts/tree/main/ofl/oswald'
}
people=[
 ('The saltwater plunge','The opening view reveals two wings of the main pool. A splash spreads in the foreground, and the clock is just visible at the far end.',50),
 ('Above the deep end','A dark iron column separates the tall western windows from the deck and its crowded railings.',166),
 ('The springboard','A bather dives headfirst into the sunlit pool. Wet timber, towels and ladders line the platform behind him.',414),
 ('A trail of bubbles','The diver glides just below the surface, with bubbles streaming from his shoulders and legs.',456),
 ('Through the surface','The glass roof refracts into a moving patchwork above the submerged camera.',487),
 ('The overarm stroke','A swimmer brings one arm out of the water, scattering a fan of droplets behind him.',556),
 ('Flying rings','A bather hangs from two rings above the water. The north slide curves into the main pool on the left.',592),
 ('The brass toboggan','A bather reaches the end of a curved waterslide. The running water breaks into white spray at his feet.',727),
 ('The high dive','A diver springs from the gallery toward the main pool. The roof and clock rise behind him.',824),
 ('The clock gallery','The camera passes the clock and a green sign lettered in gold. Visitors stand between potted palms at the gallery rail.',965),
 ('A warm bath','A rider slides feet first into one of the narrow pools. The dividing walks and their depth signs extend behind him.',1134),
 ('Iron and glass','The final view looks through the ironwork toward the north wall, with the main pool on the left and tiers of spectators on the right.',1440)]
cues=[
 'Look past the slide to see how the long pool turns the corner. The whole flight stays inside this hall.',
 'An iron column slips past the lens. Ahead, a diver waits on a springboard above the main tank.',
 'Watch the end of the board recoil as the diver leaves it. His hands meet the water first.',
 'Look up through the ripples. Refraction gathers the roof into a patch of bright glass overhead.',
 'A swimmer heads straight for the camera, lifting an elbow clear of the water on each stroke.',
 'A bather lets go. The rings swing on above the empty space long after he drops.',
 'A sheet of water runs continuously along the brass. Follow the rider to the foot of the slide.',
 'Look up toward the gallery. The diver leaves a high board as the camera begins its climb.',
 'Watch the face of the clock between the palms. It keeps time throughout the minute.',
 'The camera turns back over the five smaller saltwater pools, catching another rider at the end of a slide.',
 'On the last rise, look beneath the arches to trace the row of brass slides back to the clock.']
pairs=[
 dict(id='N42',name='The main deck',tag='The twin stairs',who='D. H. Wulzen',where='GOGA 18480',date='April 8, 1900',
  crop=(64,62,1015,782),ref='N35',link='Find the slide in the Billington photograph',
  desc='Start at the two flights of steps just left of center. They meet at a small landing on the edge of the platform. The model keeps this arrangement and adds the long slide at right, which appears in another view of the hall.',
  left='The broad timber platform and the north gallery seen from above the main pool.',right='A reconstructed view over the same stairs, with a crowded deck and the additional slide.'),
 dict(id='N41',name='The iron columns',tag='Finding the viewpoint',who='D. H. Wulzen',where='GOGA 18480.105',date='April 8, 1900',
  crop=(42,49,1037,1340),ref='W46',link='See the columns during construction',
  desc='Two iron columns stand in the water before the platform begins. Their footings, the front corner of the deck and the arch at the end of the hall give three different distances to check when placing the camera.',
  left='The western bay with two columns in the open pool and swimmers on wooden floats.',right='The matching perspective with hanging lamps and a diver clearing the board.'),
 dict(id='N53',name='The clock gallery',tag='Where the clock stood',who='Interpretation Negative Collection',where='GOGA 2316',date='Undated',
  crop=(47,45,1029,778),ref='N42',link='Check the dated view of the deck',
  desc='In the dated deck photograph the clock sits to the left of the arch. Here it stands inside the arch. The film follows this view. The dial, wall colors and the time of day are interpretations.',
  left='A view past spectators to a clock set in the central arch above the north pool.',right='The clock under the arch, with the gallery rail and palm fronds catching light.'),
 dict(id='N35',name='The south slide',tag='A curve above the water',who='W. C. Billington collection',where='GOGA 13780.047',date='c. 1896–1907',
  crop=(48,49,1035,746),ref='ENG',link='Read the 1896 description of the slides',
  desc='The margin of the pool at right reveals the shape of the slide. A steep descent turns nearly horizontal just above the surface. A contemporary engineering account describes the brass lining and the stream of water that ran down it.',
  left='A posed group on the central platform and the south slide at the right edge.',right='An elevated view of the same slide and the long pool full of bathers.')
]
def tc(f):
 t=f-1
 return '%02d:%02d:%02d'%(t//1440,(t//24)%60,t%24)
def tracks():
 assert len(cues)==len(marks)==11
 return [dict(i=n+1,num=str(n+1).zfill(2),title=t,time=tc(f+1),frame=f+1,note=cues[n]) for n,(f,t) in enumerate(marks)]
def textures():
 names='blue_metal_plate white_plaster_02 painted_plaster_wall concrete_wall_007 concrete_layers_02 dark_wood fine_grained_wood rough_wood wood_floor_deck mossy_rock rosendal_park_sunset_puresky'.split()
 names.extend('wood_planks_grey kloppenheim_06_puresky rock_face_04 rock_face_03 coast_sand_02 damp_beach_sand_02 coast_land_rocks_01'.split())
 models=json.loads((ROOT/'windows/ground/model/library.json').read_text())
 names.extend(sorted(set(a['name'] for a in models.values())))
 meta=json.loads((ROOT/'assets'/'ph.json').read_text())
 meta.update(json.loads((ROOT/'assets'/'phmodels.json').read_text()))
 names=list(dict.fromkeys(names))
 meta.update(json.loads((ROOT/'assets'/'skies.json').read_text()))
 return [dict(name=meta[k]['name'],who=', '.join(meta[k]['authors']),src='https://polyhaven.com/a/'+k) for k in names]
