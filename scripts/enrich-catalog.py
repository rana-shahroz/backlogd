"""Enrich verified title/app matches using public Steam metadata and original artwork.
Steam critic scores are PC scores even when the user's copy is on a console.
"""
import urllib.error
import json,gzip,re,unicodedata,urllib.request,io,time,concurrent.futures
from pathlib import Path
from datetime import date
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/covers';OUT.mkdir(exist_ok=True)
seed=json.loads((ROOT/'seed.json').read_text());art=json.loads((ROOT/'imports/artwork-metadata.json').read_text());scores=json.loads((ROOT/'imports/steam-metadata.json').read_text())
def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s.replace('™','').replace('®','')).lower())
idx={}
for x in json.load(gzip.open('/tmp/backlogd-catalog.json.gz','rt')):
 if x.get('steam_appid'):idx.setdefault(norm(x['name']),[]).append(x['steam_appid'])
manual={"library-death-stranding":1190460,"library-divinity-original-sin-enhanced-edition":373420,"library-divinity-original-sin-2-definitive-edition":435150,"library-dragon-age-ii":1238040,"library-dragon-age-inquisition-game-of-the-year-edition":1222690,"library-dragon-age-origins-ultimate-edition":47810,"library-dragon-quest-xi-s-echoes-of-an-elusive-age-definitive-edition":1295510,"library-higurashi-when-they-cry-hou-ch-1-onikakushi":310360,"library-konosuba-god-s-blessing-on-this-wonderful-world-love-for-these-clothes-of-desire":2349140,"library-mandate-of-heaven":3831120,"library-naruto-shippuden-ultimate-ninja-storm-3-full-burst":234670,"library-nier-automata-game-of-the-yorha-edition":524220,"library-pathfinder-wrath-of-the-righteous":1184370,"library-sea-of-thieves":1172620,"library-shadowrun-dragonfall-director-s-cut":300550,"library-shadowrun-hong-kong-extended-edition":346940,"library-warhammer-end-times-vermintide":235540,"library-zero-paradox-director-s-cut":2863680,"library-ai-the-somnium-files-nirvana-initiative":1449200,"library-disco-elysium-the-final-cut":632470,"library-final-fantasy-tactics-the-ivalice-chronicles":1004640,"library-grand-theft-auto-v":271590,"library-dying-light-2-stay-human":534380,"library-the-witcher-3-wild-hunt-blood-and-wine":378648,"library-the-witcher-3-wild-hunt-hearts-of-stone":378649,"library-resident-evil-resistance":952070,"library-persona-3-reload-episode-aigis-the-answer":2689210,"library-kingdom-hearts-iii-re-mind-cloud-version":2552450,"library-kingdom-hearts-hd-1-5-2-5-remix-cloud-version":2552430}
search=json.loads((ROOT/'imports/raw/art-search.json').read_text());mapping={}
for g in seed['games']:
 key=g['id'].removeprefix('library-');ids=[]
 if g.get('appid'):ids=[g['appid']]
 if g['id'] in manual:ids=[manual[g['id']]]
 if not ids:
  for source in g.get('sources',[])+[art.get(key,{}).get('source','')]:ids += [int(x) for x in re.findall(r'store.steampowered.com/app/(\d+)',source)]
 if not ids:
  ids=list(set(idx.get(norm(g['title']),[])))
  if len(ids)>1:ids=[]
 if not ids:
  ids=[x[0] for x in search.get(g['id'],{}).get('items',[]) if norm(x[1])==norm(g['title'])]
 if len(set(ids))==1:mapping[g['id']]={'appid':ids[0],'title':g['title'],'reviewedAlias':g['id'] in manual}
(ROOT/'imports/steam-app-mapping.json').write_text(json.dumps(mapping,indent=2)+'\n')
def fetch(url):return urllib.request.urlopen(url,timeout=18).read()
def task(g):
 m=mapping.get(g['id']);key=g['id'].removeprefix('library-')
 if not m:return key,None,None
 appid=m['appid'];url=f'https://store.steampowered.com/api/appdetails?appids={appid}&l=english&cc=us';score=None;cover=None
 try:
  cache=ROOT/'imports/raw'/f'steam-{appid}.json'
  raw=json.loads(cache.read_text()) if cache.exists() else json.loads(fetch(url))
  if not cache.exists():cache.write_text(json.dumps(raw))
  d=raw.get(str(appid),{}).get('data',{});mc=d.get('metacritic',{})
  if mc.get('score') and mc.get('url'):score={'metacritic':mc['score'],'metacriticPlatform':'PC (Steam source)','metacriticUrl':mc['url'],'metadataChecked':date.today().isoformat(),'source':url}
  current=ROOT/g.get('cover','')
  if current.is_file():
   with Image.open(current) as im:
    if im.width>=600 and im.height>=350:return key,score,None
  urls=[f'https://cdn.akamai.steamstatic.com/steam/apps/{appid}/library_600x900_2x.jpg',f'https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/{appid}/capsule_616x353.jpg']
  for imageurl in urls:
   try:
    im=Image.open(io.BytesIO(fetch(imageurl))).convert('RGB');w,h=im.size
    if w<600 or h<350:continue
    target=OUT/(key+'.webp');im.save(target,'WEBP',quality=94,method=5)
    cover={'cover':'./assets/covers/'+target.name,'source':f'Official Steam artwork: https://store.steampowered.com/app/{appid}/ (artwork only; no ownership inference)','imageUrl':imageurl,'replace':True,'width':w,'height':h,'steamArtAppid':appid};break
   except Exception:pass
 except urllib.error.HTTPError as e:
  if e.code in (403,429):raise SystemExit('Steam access restricted/rate limited; stop and retry later.')
  print('FETCH ISSUE',g['title'],str(e),flush=True)
 except Exception as e:print('FETCH ISSUE',g['title'],str(e),flush=True)
 finally:time.sleep(1.6)
 return key,score,cover
for key,score,cover in map(task,seed['games']):
 if score:scores['library-'+key]=score
 if cover:art[key]=cover
 if score or cover:print('OK',key,'MC',score and score['metacritic'],'art',bool(cover),flush=True)
(ROOT/'imports/steam-metadata.json').write_text(json.dumps(scores,indent=2)+'\n');(ROOT/'imports/artwork-metadata.json').write_text(json.dumps(art,ensure_ascii=False,indent=2)+'\n');print('SCORES',len(scores))
