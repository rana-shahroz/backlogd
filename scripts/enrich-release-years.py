"""Record store-edition release years from cached primary Steam and Sony data.
These dates describe the listed store edition, not necessarily the original game's debut.
"""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
seed=json.loads((ROOT/'seed.json').read_text());mapping=json.loads((ROOT/'imports/steam-app-mapping.json').read_text());plus=json.loads((ROOT/'imports/psplus-catalog.json').read_text());result={}
for g in seed['games']:
 m=mapping.get(g['id'],{});p=ROOT/'imports/raw'/f"steam-{m.get('appid')}.json"
 if p.exists():
  d=json.loads(p.read_text()).get(str(m['appid']),{}).get('data',{});year=re.search(r'\b(19\d{2}|20\d{2})\b',d.get('release_date',{}).get('date',''))
  if year:result[g['id']]={'releaseYear':int(year[0]),'releaseSource':f"https://store.steampowered.com/app/{m['appid']}/"}
 if g['id'] not in result:
  entries=[x for x in plus if x['storeUrl'] in g['sources'] and re.match(r'^\d{4}-',x.get('releaseDate',''))]
  if entries:
   x=min(entries,key=lambda x:x['releaseDate']);result[g['id']]={'releaseYear':int(x['releaseDate'][:4]),'releaseSource':x['storeUrl']}
(ROOT/'imports/release-years.json').write_text(json.dumps(result,indent=2)+'\n');print('Release years',len(result))
