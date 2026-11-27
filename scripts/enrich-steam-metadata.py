"""Fetch public Steam store metadata only for already-verified app IDs.
Steam-provided critic scores are explicitly PC scores, not inferred console scores.
"""
import json,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
seed=json.loads((ROOT/'seed.json').read_text());data={}
for game in seed['games']:
 appid=game.get('appid')
 if not appid or not any(c['platform']=='Steam' for c in game['copies']):continue
 url=f'https://store.steampowered.com/api/appdetails?appids={appid}&l=english&cc=us'
 try:
  r=json.load(urllib.request.urlopen(url,timeout=20));(ROOT/'imports/raw'/f'steam-{appid}.json').write_text(json.dumps(r));d=r[str(appid)]['data'];mc=d.get('metacritic',{})
  if mc.get('score') and mc.get('url'):
   data[game['id']]={'metacritic':mc['score'],'metacriticPlatform':'PC (Steam source)','metacriticUrl':mc['url'],'metadataChecked':'2026-11-27','source':url}
  print(game['title'],d.get('name'),mc.get('score','not supplied'))
 except Exception as e:print(appid,type(e).__name__)
 time.sleep(.3)
(ROOT/'imports/steam-metadata.json').write_text(json.dumps(data,indent=2)+'\n')
