"""Compile reviewed screenshot transcriptions and user-reported physical copies.
Raw screenshots stay local and ignored. Artwork comes only from reviewed full-resolution sources.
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
  games[key]={'id':'library-'+key,'title':title,'status':'Backlog','copies':[],'playingOn':playing or ('PS5' if platform=='PS4' else 'Switch 2' if platform=='Switch' else platform),'series':s,'collections':[s] if s else [],'cover':cover,'sample':False,'addedAt':'2026-11-27T00:00:00.000Z','sources':[],'importNotes':'','playthroughs':[]}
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
  note='Visible in the Steam library screenshot. Purchase versus shared-library access is not distinguishable; completion and playtime are unknown.'
  if title=='I Walk Among Zombies (volume unconfirmed)':note+=' The volume number is not legible; confirm the exact volume.'
  if title=="ZERO PARADOX: Director's Cut":note+=' Transcribed literally from the cover; exact Steam app identity needs confirmation.' 
  if title=='Path of Exile':note+=' Cover carries a seasonal subtitle; Path of Exile versus Path of Exile 2 requires confirmation.'
  if title=="NOBUNAGA'S AMBITION: Sphere of Influence":note+=' Edition subtitle is too small to confirm; Sphere of Influence is tentative.'
  if 'Free Trial' in title:note='Playable free trial, explicitly included at user request. Not ownership of the paid game or its expansions.'
  add(title,'Steam','Free trial' if 'Free Trial' in title else 'Library access',src,'',note)
# PS list has row heights of approximately 80 px. Duplicate visible rows are deduplicated as copies.
psfiles=sorted((ROOT/'psn-ss').glob('*.png'));assert len(psfiles)==16
for line in (ROOT/'imports/playstation-transcription.tsv').read_text().splitlines():
 if not line or line.startswith('#'):continue
 page,row,title,platform,plus=line.split('|');page=int(page);row=int(row)
 src=f'PlayStation screenshot {page}, row {row} ({SOURCE_DATE}); file: {psfiles[page-1].name}'
 if re.search(r'\bdemo\b|DIGITAL CONTENT VIEWER|DIGITAL ART BOOK|DIGITAL ORIGINAL SOUNDTRACK',title,re.I):excluded.append({'title':title,'reason':'Demo or non-game bonus content; not a full game.','source':src});continue
 note='User confirms on 2026-11-28: treat all PlayStation screenshot games as purchased/owned, including PS Plus-badged entries. Screenshot PS Plus badge: '+plus+'. Badge is retained as source evidence, not used to downgrade ownership.'
 if title=='Ghost of Tsushima DIRECTOR\'S CUT':note+=' Screenshot title says Ghost of Tsushima; Director’s Cut edition is not verified.'
 if title=='The Elder Scrolls V: Skyrim Special Edition':note+=' Screenshot title says Skyrim; Special Edition versus Anniversary upgrade is not verified.'
 if title=='The Witcher 3: Wild Hunt':note+=' PS4 label: Complete Edition; PS5 label: Remastered. Grouped as platform versions of the same game.'
 if title=='EA SPORTS FC 26':note+=' Re-read 2026-11-28: screenshot 16 row 5 is PS4; row 6 is PS5. Previous transcription incorrectly labelled row 5 PS5.'
 g=add(title,platform,'Digital',src,'',note)
 g['sources']=list(dict.fromkeys(g['sources']+['User confirms PlayStation screenshot games are owned, including PS Plus badges (2026-11-28)']))
# Nintendo home tiles are evidence of library presence, not native generation/edition in all cases.
rects=[(18,18,135,158),(151,18,269,158),(285,18,402,158),(417,18,535,158),(550,43,666,133),(18,205,135,296),(151,205,269,296),(285,205,402,296),(417,205,535,296),(550,180,666,321),(18,342,135,482)]
for line in (ROOT/'imports/nintendo-transcription.tsv').read_text().splitlines():
 if not line or line.startswith('#'):continue
 tile,title,platform,note=line.split('|')
 add(title,platform,'Digital',f'Nintendo screenshot, tile {tile} ({SOURCE_DATE})','',note,playing='Switch 2')
for item in json.loads((ROOT/'imports/physical.json').read_text()):
 add(item['title'],item['platform'],item['ownership'],'User physical-game list (2026-11-27)',note=item.get('note',''),edition=item.get('edition',''),bundle=item.get('bundle',''),playing=item.get('playingOn'))
# Backloggd screenshots: 37 Played, one Playing; no ratings are visible.
bgfiles=sorted(ROOT.glob('Screenshot*10.22*.png'));assert len(bgfiles)==2
for line in (ROOT/'imports/backloggd-transcription.tsv').read_text().splitlines():
 if not line or line.startswith('#'):continue
 page,row,col,title,status,kind,parent=line.split('|');page=int(page);row=int(row);col=int(col)
 src=f'Backloggd screenshot {page}, row {row}, column {col} ({SOURCE_DATE})'
 key=slug(title)
 if key not in games:
  g=add(title,'Unspecified','Unknown',src,'','Historical play is recorded; platform and current ownership are not shown in this screenshot.')
 else:
  g=games[key];g['sources'].append(src)
 g['status']='Finished' if status=='Played' else 'Backlog';g['kind']=kind;g['parent']=parent
 g['importNotes']+='\nBackloggd screenshot status: '+status+'. User confirms Played means Finished and requests all unfinished entries in Backlog. No rating or finish date inferred.'
 if status=='Playing':g['playingOn']='Unspecified'
 if parent:
  g['series']=series(parent)
  if g['series'] and g['series'] not in g['collections']:g['collections'].append(g['series'])

# US PS Plus current public catalog. Existing Finished/100% records are retained.
plus_file=ROOT/'imports/psplus-catalog.json'
if plus_file.exists():
 aliases=json.loads((ROOT/'imports/psplus-aliases.json').read_text())
 for item in json.loads(plus_file.read_text()):
  title=aliases.get(item['title'],item['title'])
  # Remove platform-only suffixes; never strip remaster or edition names.
  title=re.sub(r'\s*\((?:PS4|PS5|PS4 & PS5)\)$','',title).strip()
  existing=next((g for g in games.values() if slug(g['title'])==slug(title)),None)
  if existing:title=existing['title']
  for platform in item['platforms']:
   g=add(title,platform,'PS Plus catalog',item['storeUrl'],item.get('cover',''),f"PS Plus US: {', '.join(item['catalogs'])}. Listed on {item['checked']}; access requires an active subscription and can change. Monthly claims and limited game trials are not inferred.",edition=' / '.join(item['catalogs']),playing='PS5')
   g['copies'][-1]['accessChecked']=item['checked']
  if 'PS Plus' not in g['collections']:g['collections'].append('PS Plus')
  g['sources']=list(dict.fromkeys(g['sources']+item['sources']))
  # Full-resolution official store tile replaces any absent cover, not an existing portrait.
  if not g['cover']:g['cover']=item.get('cover','')

# Only identifiers already verified in the original preview asset mapping or explicit primary lookup.
ids={'ELDEN RING':1245620,'DARK SOULS III':374320,'Hades':1145360,'Hollow Knight':367520,'Hogwarts Legacy':990080,'God of War':1593500,'Monster Hunter: World':582010,'Sekiro: Shadows Die Twice':814380,'Cyberpunk 2077':1091500,'The Witcher 3: Wild Hunt':292030,'Red Dead Redemption 2':1174180,'Magical Girl Witch Trials':3101040,'The Shell Part III: Paradiso':3296790}
for g in games.values():
 if g['title']=="ZERO PARADOX: Director's Cut":g['title']="ZERO PARADES: Director's Cut";g['importNotes']+='\nCover title corrected to ZERO PARADES after visual review.'
 if g['title'] in ids:g['appid']=ids[g['title']]
# Manually reviewed optional artwork mappings; no score or ownership inference.
extra=ROOT/'imports/artwork-metadata.json'
if extra.exists():
 for key,data in json.loads(extra.read_text()).items():
  if key in games:
   if not games[key]['cover'] or data.get('replace'):games[key]['cover']=data['cover']
   games[key]['sources'].append(data['source'])
publisher=ROOT/'imports/publisher-artwork.json'
if publisher.exists():
 for key,data in json.loads(publisher.read_text()).items():
  if key in games:games[key]['cover']=data['cover'];games[key]['sources'].append(data['source'])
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

release_file=ROOT/'imports/release-years.json'
if release_file.exists():
 for g in games.values():g.update(json.loads(release_file.read_text()).get(g['id'],{}))

result={'version':1,'datasetRevision':'library-import-2026-11-28-v4','games':list(games.values()),'collectionArtwork':json.loads((ROOT/'imports/collection-artwork.json').read_text()) if (ROOT/'imports/collection-artwork.json').exists() else {}}
(ROOT/'seed.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(ROOT/'imports/library-import.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(ROOT/'imports/observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
(ROOT/'imports/excluded-demos.json').write_text(json.dumps(excluded,ensure_ascii=False,indent=2)+'\n')
with (ROOT/'imports/library-import.csv').open('w',newline='') as f:
 writer=csv.writer(f,lineterminator="\n");writer.writerow(['title','platform','ownership','status','series','collections','playingOn','notes'])
 for g in games.values():
  for c in g['copies']:writer.writerow([g['title'],c['platform'],c['ownership'],g['status'],g['series'],';'.join(g['collections']),g['playingOn'],g['importNotes']])
summary={'games':len(games),'copies':sum(len(g['copies']) for g in games.values()),'observations':len(observations),'steam_tiles':sum(len([l for l in b.splitlines()[1:] if l and not l.startswith('#')]) for b in blocks),'excluded_demos':excluded,'platform_games':{p:sum(any(c['platform']==p for c in g['copies']) for g in games.values()) for p in ['Steam','PS4','PS5','Switch','Switch 2']},'physical_copies':sum(c['ownership']=='Physical' for g in games.values() for c in g['copies']),'metacritic_pc_scores':sum('metacritic' in g for g in games.values()),'completed_imported':37,'played_imported':0,'playing_imported':0,'backlog_imported':sum(g['status']=='Backlog' for g in games.values()),'psplus_catalog_games':sum(any(c['ownership']=='PS Plus catalog' for c in g['copies']) for g in games.values()),'ratings_imported':0,'backloggd_status':'User-confirmed 37 Finished; remaining entries in Backlog. No ratings visible. Web profile remains blocked by bot challenge.'}
(ROOT/'imports/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False,indent=2))
