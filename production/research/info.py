from enrich import *
for n in json.load(open(here/'nps.json'))['Results']:
 i=n['ItemNumber']
 a=n['Asset']
 print(i,a.get('ConstraintsInformation',{}).get('Constraint'),str(a.get('PhotoCredit',''))[:63],str(a.get('SubType'))[:11])
