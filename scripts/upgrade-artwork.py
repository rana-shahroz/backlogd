"""Fetch full-size official Steam library art. Never enlarge screenshot crops.
Search exact titles only; unresolved editions remain in artwork-review.json.
"""
import json,re,unicodedata,urllib.request,urllib.parse,time,io,concurrent.futures
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
seed=json.loads((ROOT/'seed.json').read_text());meta=json.loads((ROOT/'imports/artwork-metadata.json').read_text())
OUT=ROOT/'assets/covers';OUT.mkdir(exist_ok=True)
def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s.replace('™','').replace('®','')).encode('ascii','ignore').decode().lower())
def fetch(url):return urllib.request.urlopen(url,timeout=12).read()
def upgrade(g):
 key=g['id'].removeprefix('library-');old=meta.get(key,{})
 try:
  path=ROOT/g.get('cover','')
  if path.is_file():
   with Image.open(path) as im:
    w,h=im.size
    if w>=600 and h>=850 and .5<w/h<.8:
     return key,{**old,'cover':g['cover'],'source':old.get('source','Official Steam library artwork'),'replace':True,'width':w,'height':h},None
  q=g['title'];variants=[q]
  if q.endswith(' (Pixel Remaster)'):variants=[q.replace(' (Pixel Remaster)','').replace('FANTASY I','FANTASY',1) if q=='FINAL FANTASY I (Pixel Remaster)' else q.replace(' (Pixel Remaster)','')]
  if q=='FINAL FANTASY XIV Online Free Trial':variants=['FINAL FANTASY XIV Online']
  if re.search(r' \(20\d\d\)$',q):variants=[re.sub(r' \(20\d\d\)$','',q)]
  if g.get('hltbSourceTitle') and norm(g['hltbSourceTitle'])!=norm(q):variants.append(g['hltbSourceTitle'])
  ids=[]
  if g.get('appid'):ids.append(g['appid'])
  for source in g.get('sources',[])+[old.get('source','')]:
   ids.extend(int(x) for x in re.findall(r'store.steampowered.com/app/(\d+)',source))
  if not ids:
   for query in variants:
    url='https://store.steampowered.com/api/storesearch/?'+urllib.parse.urlencode({'term':query,'l':'english','cc':'US'})
    data=json.loads(fetch(url));items=[x for x in data.get('items',[]) if x.get('type')=='app' and norm(x['name'])==norm(query)]
    if len(items)==1:ids=[items[0]['id']];break
  for appid in dict.fromkeys(ids):
   for size in ['library_600x900_2x.jpg','library_600x900.jpg']:
    url=f'https://cdn.akamai.steamstatic.com/steam/apps/{appid}/{size}'
    try:
     raw=fetch(url);im=Image.open(io.BytesIO(raw));w,h=im.size
     if w<600 or h<850:continue
     filename=key+'.jpg';(OUT/filename).write_bytes(raw)
     return key,{'cover':'./assets/covers/'+filename,'source':f'Full-resolution official artwork: https://store.steampowered.com/app/{appid}/ (artwork only; does not imply ownership)','imageUrl':url,'replace':True,'width':w,'height':h,'steamArtAppid':appid},None
    except Exception:pass
  return key,None,'No exact title match with full-resolution portrait artwork'
 except Exception as e:return key,None,str(e)
 finally:time.sleep(.25)
review={}
for key,data,error in concurrent.futures.ThreadPoolExecutor(max_workers=3).map(upgrade,seed['games']):
 if data:meta[key]=data;print('HD',key,data['width'],data['height'],flush=True)
 else:review[key]=error;print('REVIEW',key,error,flush=True)
(ROOT/'imports/artwork-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(ROOT/'imports/artwork-review.json').write_text(json.dumps(review,indent=2)+'\n')
print('DONE',len(seed['games'])-len(review),'HQ covers;',len(review),'need review')
