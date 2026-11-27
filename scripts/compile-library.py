"""Compile reviewed screenshot transcriptions and user-reported physical copies.
Raw screenshots stay local and ignored. Cropped cover art is extracted from user-supplied screenshots.
This does not infer completed status, ratings, playtime, or purchased ownership from subscription badges.
"""
import json,re,hashlib,csv,unicodedata
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/library';OUT.mkdir(exist_ok=True)
SOURCE_DATE='2026-11-26'
def slug(s):
 s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
 return re.sub('[^a-z0-9]+','-',s).strip('-')
def series(title):
 t=title.lower()
 rules=[('the legend of heroes',['legend of heroes','trails in the sky']),('Final Fantasy',['final fantasy']),('Dragon Quest',['dragon quest']),('Life is Strange',['life is strange']),('Xenoblade Chronicles',['xenoblade']),('The Legend of Zelda',['the legend of zelda']),('Fire Emblem',['fire emblem']),('Kingdom Hearts',['kingdom hearts']),('Dragon Age',['dragon age']),('Resident Evil',['resident evil']),('Persona',['persona']),('Shin Megami Tensei',['shin megami']),('Yakuza / Like a Dragon',['yakuza','like a dragon']),('Mafia',['mafia']),('Assassin\'s Creed',["assassin's creed"]),('Danganronpa',['danganronpa']),('Fallout',['fallout']),('The Elder Scrolls',['elder scrolls']),('Total War',['total war']),('Warhammer',['warhammer']),('The Shell',['the shell part']),('Shadowrun',['shadowrun']),('Pillars of Eternity',['pillars of eternity']),('Divinity',['divinity']),('Elden Ring',['elden ring']),('Dark Souls',['dark souls']),('Hollow Knight',['hollow knight']),('Hades',['hades']),('God of War',['god of war']),('Monster Hunter',['monster hunter']),('Metro',['metro']),('Middle-earth',['middle-earth']),('NARUTO',['naruto']),('Silent Hill',['silent hill']),('Death Stranding',['death stranding']),('Pokémon',['pokémon']),('Fate',['fate/','melty blood']),('Tsukihime',['tsukihime']),('STEINS;GATE',['steins;gate']),('Citizen Sleeper',['citizen sleeper']),('Dying Light',['dying light']),('Solasta',['solasta']),('The Witcher',['witcher'])]
 for name,terms in rules:
  if any(term in t for term in terms):return 'The Legend of Heroes' if name=='the legend of heroes' else name
 return ''
games={};observations=[];excluded=[]
def add(title,platform,ownership,source,cover='',note='',edition='',bundle='',playing=None):
 key=slug(title)
 if key not in games:
  s=series(title)
  games[key]={'id':'library-'+key,'title':title,'status':'Unsorted','copies':[],'playingOn':playing or ('PS5' if platform=='PS4' else 'Switch 2' if platform=='Switch' else platform),'series':s,'collections':[s] if s else [],'cover':cover,'sample':False,'addedAt':'2026-11-27T00:00:00.000Z','sources':[],'importNotes':'','playthroughs':[]}
 g=games[key]
 if not g['cover'] and cover:g['cover']=cover
 c={'platform':platform,'ownership':ownership,'edition':edition,'bundle':bundle,'source':source,'accessChecked':SOURCE_DATE}
 if not any(x['platform']==platform and x['ownership']==ownership and x['edition']==edition and x['bundle']==bundle for x in g['copies']):g['copies'].append(c)
 if source not in g['sources']:g['sources'].append(source)
 if note and note not in g['importNotes']:g['importNotes']+= ('\n' if g['importNotes'] else '')+note
 if bundle and bundle not in g['collections']:g['collections'].append(bundle)
 if playing:g['playingOn']=playing
 observations.append({'title':title,'platform':platform,'ownership':ownership,'source':source})
 return g
# Steam tiles: 13 columns, three rows on each image; last screenshot ends at tile 31.
steam_files=sorted((ROOT/'steam-ss').glob('*.png'))
blocks=(ROOT/'imports/steam-transcription.txt').read_text().split('# Screenshot ')[1:]
assert len(blocks)==len(steam_files)==5
for page,(block,path) in enumerate(zip(blocks,steam_files),1):
 titles=[l for l in block.splitlines()[1:] if l and not l.startswith('#')]
 assert len(titles)==(31 if page==5 else 39),(page,len(titles))
 im=Image.open(path);w,h=im.size
 for i,title in enumerate(titles):
  src=f'Steam screenshot {page}, row {i//13+1}, column {i%13+1} ({SOURCE_DATE})'
  name=slug(title)+'.jpg';x=round(i%13*w/13)+6;y=round(i//13*h/3)+14
  crop=im.crop((x,y,x+round(w/13)-19,y+round(h/3)-26)).convert('RGB');crop.save(OUT/name,quality=87)
  note='Visible in the Steam library screenshot. Purchase versus shared-library access is not distinguishable; completion and playtime are unknown.'
  if title=='I Walk Among Zombies (volume unconfirmed)':note+=' The volume number is not legible; confirm the exact volume.'
  if title=="ZERO PARADOX: Director's Cut":note+=' Transcribed literally from the cover; exact Steam app identity needs confirmation.' 
  if title=='Path of Exile':note+=' Cover carries a seasonal subtitle; Path of Exile versus Path of Exile 2 requires confirmation.'
  if title=="NOBUNAGA'S AMBITION: Sphere of Influence":note+=' Edition subtitle is too small to confirm; Sphere of Influence is tentative.'
  if 'Free Trial' in title:note='Playable free trial, explicitly included at user request. Not ownership of the paid game or its expansions.'
  add(title,'Steam','Free trial' if 'Free Trial' in title else 'Library access',src,'./assets/library/'+name,note)
# PS list has row heights of approximately 80 px. Duplicate visible rows are deduplicated as copies.
psfiles=sorted((ROOT/'psn-ss').glob('*.png'));assert len(psfiles)==6
for line in (ROOT/'imports/playstation-transcription.tsv').read_text().splitlines():
 if not line or line.startswith('#'):continue
 page,row,title,platform,plus=line.split('|');page=int(page);row=int(row)
 src=f'PlayStation screenshot {page}, row {row} ({SOURCE_DATE})'
 if title.endswith('DEMO'):excluded.append({'title':title,'reason':'Explicit demo; not full-game ownership.','source':src});continue
 im=Image.open(psfiles[page-1]);name='ps-'+slug(title)+'.jpg'
 if not (OUT/name).exists():
  y=3+(row-1)*80;im.crop((8,y,80,min(y+72,im.height))).convert('RGB').save(OUT/name,quality=90)
 note='PS Plus badge visible. Catalog versus claimed monthly entitlement and current availability are not verified.' if plus=='yes' else 'Visible in the PlayStation library without a PS Plus badge. Purchase versus another entitlement is not independently verified.'
 if title=='Ghost of Tsushima DIRECTOR\'S CUT':note+=' Screenshot title says Ghost of Tsushima; Director’s Cut edition is not verified.'
 if title=='The Elder Scrolls V: Skyrim Special Edition':note+=' Screenshot title says Skyrim; Special Edition versus Anniversary upgrade is not verified.'
 if title=='The Witcher 3: Wild Hunt':note+=' PS4 label: Complete Edition; PS5 label: Remastered. Grouped as platform versions of the same game.'
 if title=='EA SPORTS FC 26':note+=' Two identical PS5 rows in screenshot 6 were consolidated.'
 add(title,platform,'PS Plus (unverified)' if plus=='yes' else 'Library access',src,'./assets/library/'+name,note)
# Nintendo home tiles are evidence of library presence, not native generation/edition in all cases.
im=Image.open(next((ROOT/'sw2-ss').glob('*.png')))
rects=[(18,18,135,158),(151,18,269,158),(285,18,402,158),(417,18,535,158),(550,43,666,133),(18,205,135,296),(151,205,269,296),(285,205,402,296),(417,205,535,296),(550,180,666,321),(18,342,135,482)]
for line in (ROOT/'imports/nintendo-transcription.tsv').read_text().splitlines():
 if not line or line.startswith('#'):continue
 tile,title,platform,note=line.split('|');name='switch-'+slug(title)+'.jpg';im.crop(rects[int(tile)-1]).convert('RGB').save(OUT/name,quality=90)
 add(title,platform,'Digital',f'Nintendo screenshot, tile {tile} ({SOURCE_DATE})','./assets/library/'+name,note,playing='Switch 2')
for item in json.loads((ROOT/'imports/physical.json').read_text()):
 add(item['title'],item['platform'],item['ownership'],'User physical-game list (2026-11-27)',note=item.get('note',''),edition=item.get('edition',''),bundle=item.get('bundle',''),playing=item.get('playingOn'))
# Backloggd screenshots: 37 Played, one Playing; no ratings are visible.
bgfiles=sorted(ROOT.glob('Screenshot*10.22*.png'));assert len(bgfiles)==2
for line in (ROOT/'imports/backloggd-transcription.tsv').read_text().splitlines():
 if not line or line.startswith('#'):continue
 page,row,col,title,status,kind,parent=line.split('|');page=int(page);row=int(row);col=int(col)
 im=Image.open(bgfiles[page-1]);src=f'Backloggd screenshot {page}, row {row}, column {col} ({SOURCE_DATE})'
 if page==2:box=(509,50,612,188)
 else:
  x=round((191 if row==4 else 23)+(col-1)*111.9);y=53+(row-1)*149
  box=(x,y,x+102,y+138)
 name='played-'+slug(title)+'.jpg';im.crop(box).convert('RGB').save(OUT/name,quality=90)
 key=slug(title)
 if key not in games:
  g=add(title,'Unspecified','Unknown',src,'./assets/library/'+name,'Historical play is recorded; platform and current ownership are not shown in this screenshot.')
 else:
  g=games[key];g['sources'].append(src)
 g['status']=status;g['kind']=kind;g['parent']=parent
 g['importNotes']+='\nBackloggd screenshot status: '+status+'. Ratings and completion dates are not visible; no score or finish date inferred.'
 if status=='Playing':g['playingOn']='Unspecified'
 if parent:
  g['series']=series(parent)
  if g['series'] and g['series'] not in g['collections']:g['collections'].append(g['series'])

# Only identifiers already verified in the original preview asset mapping or explicit primary lookup.
ids={'ELDEN RING':1245620,'DARK SOULS III':374320,'Hades':1145360,'Hollow Knight':367520,'Hogwarts Legacy':990080,'God of War':1593500,'Monster Hunter: World':582010,'Sekiro: Shadows Die Twice':814380,'Cyberpunk 2077':1091500,'The Witcher 3: Wild Hunt':292030,'Red Dead Redemption 2':1174180,'Magical Girl Witch Trials':3101040,'The Shell Part III: Paradiso':3296790}
for g in games.values():
 if g['title'] in ids:g['appid']=ids[g['title']]
# Manually reviewed optional artwork mappings; no score or ownership inference.
extra=ROOT/'imports/artwork-metadata.json'
if extra.exists():
 for key,data in json.loads(extra.read_text()).items():
  if key in games:
   if not games[key]['cover'] or data.get('replace'):games[key]['cover']=data['cover']
   games[key]['sources'].append(data['source'])
critic_file=ROOT/'imports/steam-metadata.json'
if critic_file.exists():
 for key,metadata in json.loads(critic_file.read_text()).items():
  for g in games.values():
   if g['id']==key:
    g.update({k:v for k,v in metadata.items() if k!='source'});g['sources'].append('PC critic score reported by Steam: '+metadata['source'])

hltb_file=ROOT/'imports/hltb-metadata.json'
if hltb_file.exists():
 metadata=json.loads(hltb_file.read_text())
 for g in games.values():
  if g['id'] in metadata:g.update(metadata[g['id']])

result={'version':1,'datasetRevision':'library-import-2026-11-27-v1','games':list(games.values())}
(ROOT/'seed.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(ROOT/'imports/library-import.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(ROOT/'imports/observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
(ROOT/'imports/excluded-demos.json').write_text(json.dumps(excluded,ensure_ascii=False,indent=2)+'\n')
with (ROOT/'imports/library-import.csv').open('w',newline='') as f:
 writer=csv.writer(f);writer.writerow(['title','platform','ownership','status','series','collections','playingOn','notes'])
 for g in games.values():
  for c in g['copies']:writer.writerow([g['title'],c['platform'],c['ownership'],g['status'],g['series'],';'.join(g['collections']),g['playingOn'],g['importNotes']])
summary={'games':len(games),'copies':sum(len(g['copies']) for g in games.values()),'observations':len(observations),'steam_tiles':sum(len([l for l in b.splitlines()[1:] if l and not l.startswith('#')]) for b in blocks),'excluded_demos':excluded,'platform_games':{p:sum(any(c['platform']==p for c in g['copies']) for g in games.values()) for p in ['Steam','PS4','PS5','Switch','Switch 2']},'physical_copies':sum(c['ownership']=='Physical' for g in games.values() for c in g['copies']),'metacritic_pc_scores':sum('metacritic' in g for g in games.values()),'completed_imported':0,'played_imported':37,'playing_imported':1,'ratings_imported':0,'backloggd_status':'Screenshots imported: 37 Played and one Playing. No ratings visible. Web profile remains blocked by bot challenge.'}
(ROOT/'imports/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False,indent=2))
