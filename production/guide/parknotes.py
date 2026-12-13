"""Names and catalogue numbers as printed on the NPS scans, including credits found only in the margin."""
plates={
 1:('Sutro District Collection','3369'),
 2:('Sutro Baths Photographs','3386.011'),
 3:('Interpretation Negative Collection','2316'),
 4:('Mooser Family Photographs','13902'),
 5:('San Francisco History Center, SFPL',''),
 7:('W. C. Billington, San Francisco History Center, SFPL',''),
 10:('Sutro District Collection','3369'),
 11:('Sutro Baths Photographs','3386.003'),
 12:('Sutro Baths Photographs','3386.005'),
 19:('Sutro Baths Fire Photos and Negatives','6467 / 2303'),
 20:('Sutro Baths Fire Photos and Negatives','6467 / 2303'),
 21:('Martin Behrman Negative Collection','35346 SU-021'),
 22:('Martin Behrman Negative Collection','35346 CH-008'),
 23:('Sutro Baths Photographs','3386.011'),
 26:('Sutro Baths Fire Collection','35235-05'),
 37:('W. C. Billington Glass Negatives','13780.059'),
 38:('SF Defense Sites Photographic Collection','17985.12'),
 39:('Special Collections','18329'),
 44:('Cliff House and Sutro Heights Postcards','18492.001'),
 45:('Sutro Baths Fire Collection','35235'),
 46:('Roy D. Graves Collection','35248'),
 47:('Martin Behrman Negative Collection','35346 SU-51'),
 70:('Interpretation Negative Collection','2316')}
for k,v in [(13,2),(14,4),(15,6),(16,8),(17,9),(18,16),(24,10),(69,12)]:
 plates[k]=('Robert W. Price San Francisco Photographs','3391.%03d'%v)
def details(k,holder,code):
 if k in plates:
  holder,c=plates[k]
  code='GOGA '+c if c else ''
 return holder,code
revised={2:'1951 (disputed)',6:'c. 1900, later retouch',11:'1951 (disputed)',12:'1951 (disputed)',23:'c. 1966 (uncertain)',24:'1943 (see N25)',25:'c. 1950s (see N24)',46:'Dec 6, 1903 (printed)',61:'Date uncertain',64:'Undated',65:'Date uncertain',67:'Undated'}
