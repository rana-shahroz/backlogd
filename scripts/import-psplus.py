"""Import current US catalog from the same public feeds used by Sony's game finder.
Catalog and Ubisoft+ Classics only: never infer claimed monthly games or full
ownership from Premium game trials. Run compile-library.py afterwards.
"""
import json,urllib.request,io,re,unicodedata,time,concurrent.futures
from pathlib import Path
from datetime import date
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/psplus';OUT.mkdir(exist_ok=True)
records={}
for category,label in [('plus-games-list','Game Catalog'),('plus-classics-list','Classics Catalog'),('ubisoft-classics-list','Ubisoft+ Classics')]:
 url='https://www.playstation.com/bin/imagic/gameslist?locale=en-us&categoryList='+category
 data=json.load(urllib.request.urlopen(url,timeout=30));(ROOT/'imports/raw'/f'{category}.json').write_text(json.dumps(data))
 for group in data:
  for g in group['games']:
   key=str(g['conceptId'])
   if key not in records:
    title=g['nameEn'].replace('™','').replace('®','').strip();title=re.sub(r'\s+(?:PS4\s*(?:&|and)\s*PS5|PS5\s*(?:&|and)\s*PS4|PS4|PS5)$','',title).strip()
    records[key]={'conceptId':key,'title':title,'storeTitle':g['nameEn'],'platforms':g['device'],'storeUrl':g['conceptUrl'],'imageUrl':g['imageUrl'],'catalogs':[],'sources':[],'checked':date.today().isoformat(),'releaseDate':g.get('releaseDate'),'streamingSupported':g.get('streamingSupported',False)}
   records[key]['catalogs'].append(label);records[key]['sources'].append(url)
   records[key]['platforms']=sorted(set(records[key]['platforms']+g['device']))
def art(item):
 key,g=item;p=OUT/(key+'.webp')
 try:
  if not p.exists():
   raw=urllib.request.urlopen(g['imageUrl'],timeout=25).read();im=Image.open(io.BytesIO(raw)).convert('RGB');im.thumbnail((1200,1800));im.save(p,'WEBP',quality=92,method=5)
  with Image.open(p) as im:w,h=im.size
  return key,{'cover':'./assets/psplus/'+p.name,'width':w,'height':h}
 except Exception as e:return key,{'artworkError':str(e)}
 finally:time.sleep(.15)
for key,data in concurrent.futures.ThreadPoolExecutor(max_workers=4).map(art,records.items()):
 records[key].update(data);print(key,records[key]['title'],data,flush=True)
(ROOT/'imports/psplus-catalog.json').write_text(json.dumps(list(records.values()),ensure_ascii=False,indent=2)+'\n');print('Catalog concepts:',len(records))
