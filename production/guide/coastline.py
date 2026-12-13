"""Additional open catalog records. Limit the SF Memory selection to early views,
visitors to the site and photographs of the baths and their facilities before the fire.
Photographs are served by the holding archives through the original record pages.
"""
import json,re
postcard=[
 ('H','A swimmer rounds the column below the green roof'),
 ('H','Red-painted trusses and two lamps over the platform'),
 ('H','The glass hall in a vignette with white margins'),
 ('H','A high view through the central arch, with the gallery on the right'),
 ('H','The crosswalks seen from the south, in green and rose tints'),
 ('H','Visitors gathered around the small pools below the entrance building'),
 ('D','The slides framed by spectators in the foreground'),
 ('D','A view toward the slides above a row of dark hats'),
 ('D','A green-tinted card with red railings and the slide at right'),
 ('E','The main entrance, with a carriage beneath the sign'),
 ('E','Photograph shop, carriage and Ferris wheel at the entrance'),
 ('E','The bathhouse entrance with a wheel above the pale roof'),
 ('E','A chimney and the glazed roofs, with the turreted Cliff House beyond'),
 ('E','The glazed roofs with a different Cliff House on the horizon'),
 ('E','The photograph shop at left and Ferris wheel in the distance')]
places=[
 ('003-10033','E','A streetcar at the covered Sutro Baths terminal'),
 ('003-10357','E','Streetcar tracks beside the grounds at Point Lobos Avenue'),
 ('012-00085','L','Rows of chairs in front of the Last Supper exhibit'),
 ('012-00086','L','The miniature coach in the Tom Thumb display'),
 ('012-00087','L','Photographs and costumes in the General Tom Thumb case'),
 ('012-00088','L','The nightcap and garments in the museum display'),
 ('012-00089','L','A visitor examining the bed in the Tom Thumb exhibit'),
 ('012-00105','L','Parked cars below the later Sutro’s entrance'),
 ('012-00371','E','The beach, the Sky Tram and the edge of the glass hall'),
 ('005-00680','E','Twin roof lanterns above the entrance and Seal Rocks offshore'),
 ('005-00681','E','Wires crossing in front of the seaward wall'),
 ('005-01482','E','The north end of the tram line in fog, beside the bathhouse'),
 ('002-00203','E','A view of the baths from a ship entering the bay'),
 ('003-00430','E','Visitors by the tram and the south flank of the baths'),
 ('003-00431','L','Three visitors on the road in front of Sutro’s'),
 ('015-00034','E','An aerial photograph of the shore and the western end of Golden Gate Park'),
 ('015-00035','E','The baths from the air, between Lands End and the Richmond District')]
new=[
 ('M01','P','W. C. Billington’s view south during the May Day crowds','May 1, 1897','National Park Service','San Francisco Maritime National Historical Park','A12.17750.02','https://npgallery.nps.gov/SAFR/AssetDetail/25f145e6-7b0b-4558-832b-b19cbb6fb1fc'),
 ('M02','E','The baths and a smokestack at the water’s edge','1890–1900','Denver Public Library','Charles Graham','Z-4003','https://digital.denverlibrary.org/nodes/view/1131884'),
 ('M03','A','Stereo Photo Co. view of the baths, card 42','c. 1910','New York Public Library','Robert N. Dennis collection','G89F405_042F','https://old-digitalcollections.nypl.org/items/510d47e0-423d-a3d9-e040-e00a18064a99'),
 ('M04','A','Stereo Photo Co. view of the baths, card 43','c. 1910','New York Public Library','Robert N. Dennis collection','G89F405_043F','https://old-digitalcollections.nypl.org/items/510d47e0-423f-a3d9-e040-e00a18064a99')]
def records(G,R,topics):
 from crow import captions
 out={};src=json.loads((R/'memory-source.json').read_text())
 assert len(src)==100
 ref={i['id'][3:]:i for i in src}
 assert len(ref)==100
 def add(key,t,title,date,org,credit,code,url,more=''):
  assert key not in out and t in topics
  yr=int((re.findall(r'(?:18|19)\d\d',date)+[0])[0])
  era='Undated' if not yr else 'Before 1896' if yr<1896 else '1896–1910' if yr<1911 else '1911–36' if yr<1937 else '1937–65' if yr<1966 else '1966 and after'
  tags=' '.join([key,t,title,date,org,credit,code,topics[t],more])
  out[key]=dict(key=key,cat=t,label=title,subject=topics[t],org=org,date=date,holder=credit,code=code,href=url,year=yr,era=era,search=tags,focus=False)
 def sf(number,uid,t,label):
  q=ref[uid]
  d=q['date'].replace('n.d.','Undated').replace('circa ','c. ')
  assert '1985' not in d and '1976' not in d
  credit=q['credit'].replace('Photographer Unknown / ','').replace('Publisher Unknown ','')
  who=credit.replace(' / ( ',' · ').replace(' / ',' · ').replace('( ','').replace(')','').strip()
  who=who.replace('National Archives and Records Administration (NARA','National Archives')
  who=who.replace('Sam Crow Negatives · Gift of David Okimoto','Gift of David Okimoto')
  who=who.replace('Greg Gaar Postcard Collection · Courtesy of Greg Gaar','Greg Gaar Postcard Collection')
  if uid=='001-02173':who='Edward H. Mitchell · Greg Gaar Postcard Collection'
  if 'Institute' in label:label=label.replace('Institute','Young Ladies Institute')
  key='S%02d'%number
  assert (R/'html'/'memory'/'study'/(q['id']+'.jpg')).is_file()
  add(key,t,label,d,'SF Memory',who,q['id'],q['src'],'SFMemory.org '+q['label'])
 for i,(topic,label) in enumerate(postcard,1):sf(i,'001-%05d'%(2160+i),topic,label)
 for i,(uid,t,h) in enumerate(places,len(postcard)+1):sf(i,uid,t,h)
 for i,(uid,h) in enumerate(captions,len(postcard)+len(places)+1):sf(i,'019-%05d'%uid,'P',h)
 for row in new:add(*row)
 assert len(out)==len(set(d['href'] for d in out.values()))
 return out
