"""Read linked public HLTB game pages; never use protected search or guess times.
Mappings are discovery hints only. Every page identity is independently checked.
Re-running uses cached successful pages; --refresh re-fetches those pages.
"""
import json, re, sys, time, unicodedata, urllib.request
from pathlib import Path
from datetime import date
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'imports/raw/hltb'; CACHE.mkdir(parents=True,exist_ok=True)
def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s.replace('™','').replace('®','')).lower())
mapping=json.loads((ROOT/'imports/hltb-mapping.json').read_text())
results={};review={}
for key,m in mapping.items():
 url=m['url']
 if not re.fullmatch(r'https://howlongtobeat.com/game/\d+',url):review[key]='Unsupported URL';continue
 cache=CACHE/(url.rsplit('/',1)[1]+'.json')
 try:
  if cache.exists() and '--refresh' not in sys.argv:data=json.loads(cache.read_text())
  else:
   time.sleep(.5)
   html=urllib.request.urlopen(url,timeout=20).read().decode()
   doc=BeautifulSoup(html,'html.parser');data=json.loads(doc.find('script',id='__NEXT_DATA__').string)['props']['pageProps']['game']['data']['game'][0]
   cache.write_text(json.dumps(data))
  if m.get('releaseYear') and not str(data.get('release_world','')).startswith(m['releaseYear']):
   review[key]='Release year mismatch';continue
  names=[data['game_name']]+str(data.get('game_alias','')).split(', ')
  if norm(m.get('acceptedTitle',m['title'])) not in {norm(x) for x in names} and not (m.get('verifiedSteamAppid') and m['verifiedSteamAppid']==data.get('profile_steam')):
   review[key]='Edition/title needs review: '+data['game_name'];continue
  if data.get('comp_lvl_sp')!=1 or data['game_name'] in ['Apex Legends','Black Desert']:
   review[key]='No finite single-player story estimate; multiplayer investment times are not completion times';continue
  fields={'main':'comp_main','extra':'comp_plus','complete':'comp_100'}
  hours={k:round(float(data.get(v,0))/3600,1) if float(data.get(v,0) or 0)>0 and int(data.get(v+'_count',0) or 0)>0 else None for k,v in fields.items()}
  results[key]={'hltb':hours,'hltbUrl':url,'hltbChecked':date.today().isoformat(),'hltbSourceTitle':data['game_name']}
  print(m['title'],hours,flush=True)
 except Exception as e:
  review[key]=str(e);print('Unavailable',m['title'],str(e),flush=True)
(ROOT/'imports/hltb-metadata.json').write_text(json.dumps(results,indent=2)+'\n')
(ROOT/'imports/hltb-review.json').write_text(json.dumps(review,indent=2)+'\n')
print('Verified',len(results),'with hours',sum(any(v is not None for v in x['hltb'].values()) for x in results.values()),'review',len(review))
