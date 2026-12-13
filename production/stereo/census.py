"""Catalog data and available public download links. No private APIs, accounts or keys."""
import requests,sys,json,os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'stereo'/'library'
cards=[x for x in json.loads((ROOT/'research/loc.json').read_text())['results'] if x['image'].get('full') and 'stereo/1s10000/' in x['image']['full']]
def fetch(q):
 pk=q['pk']
 target=folder/(str(pk)+'.json')
 if not target.exists():
  try:
   url=q['links']['item']+'?fo=json'
   r=requests.get(url,timeout=14)
   if r.status_code!=200 or not r.content.lstrip().startswith(b'{'):
    return (pk,r.status_code,len(r.content))
   s=r.json();target.write_text(json.dumps(s,indent=1))
  except Exception as e:return pk,str(e)[:100]
 else:s=json.loads(target.read_text())
 item=s.get('item',{})
 return pk,item.get('rights_information',item.get('rights',item.get('rights_advisory','n/a'))),len(s.get('resources',[]))
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:
  for x in pool.map(fetch,cards):print(x,flush=True)
