"""Resolve current original Steam assets from its public store asset manifest."""
import json,io,urllib.request,time,concurrent.futures
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];seed=json.loads((ROOT/'seed.json').read_text());mapping=json.loads((ROOT/'imports/steam-app-mapping.json').read_text());items=json.loads((ROOT/'imports/raw/steam-assets.json').read_text());meta=json.loads((ROOT/'imports/artwork-metadata.json').read_text());out=ROOT/'assets/covers';out.mkdir(exist_ok=True)
def url(assets,field):return 'https://shared.fastly.steamstatic.com/store_item_assets/'+assets['asset_url_format'].replace('${FILENAME}',assets[field])
def task(g):
 key=g['id'].removeprefix('library-');m=mapping.get(g['id']);assets=items.get(str(m['appid']),{}).get('assets',{}) if m else {}
 if not assets:return key,None
 current=meta.get(key,{})
 if current.get('width',0)>=600 and current.get('height',0)>=850 and .5<current['width']/current['height']<.8:return key,None
 for field in ['library_capsule_2x','library_capsule','main_capsule_2x','main_capsule']:
  if not assets.get(field):continue
  try:
   source=url(assets,field);raw=urllib.request.urlopen(source,timeout=20).read();im=Image.open(io.BytesIO(raw)).convert('RGB');w,h=im.size
   if w<600 or h<350:continue
   p=out/(key+'-full.webp');im.save(p,'WEBP',quality=94,method=5)
   return key,{'cover':'./assets/covers/'+p.name,'source':f"Original Steam store artwork: https://store.steampowered.com/app/{m['appid']}/ (artwork only; no ownership inference)",'imageUrl':source,'replace':True,'width':w,'height':h,'steamArtAppid':m['appid']}
  except Exception:pass
  finally:time.sleep(.1)
 return key,None
for key,result in concurrent.futures.ThreadPoolExecutor(max_workers=4).map(task,seed['games']):
 if result:meta[key]=result;print(key,result['width'],result['height'],flush=True)
(ROOT/'imports/artwork-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print('Done')
