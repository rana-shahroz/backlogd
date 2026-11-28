"""Export owned PlayStation titles absent from the reviewed Steam library."""
import csv,json,shutil,zipfile,re,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'exports/playstation-steam'
seed=json.loads((ROOT/'seed.json').read_text());aliases=json.loads((ROOT/'imports/steam-overlap-aliases.json').read_text())
def personal(c):return c['platform'] in ['PS4','PS5'] and (c.get('source','').startswith('PlayStation screenshot') or c['ownership'] in ['Physical','Bundle code (unredeemed)'])
def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s).lower())
steam={norm(g['title']):g for g in seed['games'] if any(c['platform']=='Steam' and c['ownership']!='Not owned' for c in g['copies'])}
games=sorted([g for g in seed['games'] if any(personal(c) for c in g['copies'])],key=lambda g:g['title'].casefold())
# This directory is generated; recreating it prevents excluded old art from entering the new ZIP.
if out.exists():shutil.rmtree(out)
(out/'artwork').mkdir(parents=True)
rows=[];overlaps=[];all_owned=[]
for g in games:
 copies=[c for c in g['copies'] if personal(c)];match=steam.get(norm(aliases.get(g['title'],g['title'])))
 all_owned.append({'game_name':g['title'],'platforms':'; '.join(sorted(set(c['platform'] for c in copies))),'excluded_from_steam_import':bool(match),'steam_match':match['title'] if match else ''})
 if match:overlaps.append({'game_name':g['title'],'steam_match':match['title'],'reason':'Reviewed same-game edition alias' if g['title'] in aliases else 'Same game in Steam screenshot library'});continue
 assert g.get('cover'),g['title']
 cover=Path(g['cover']);target=out/'artwork'/(g['id']+cover.suffix);shutil.copyfile(ROOT/cover,target)
 rows.append({'game_name':g['title'],'game_art':'https://rana-shahroz.github.io/backlogd/'+g['cover'].removeprefix('./'),'art_file':str(target.relative_to(out)),'platforms':'; '.join(sorted(set(c['platform'] for c in copies))),'access_evidence':'; '.join(sorted(set(c['ownership'] for c in copies))),'screenshot_entry':any(c.get('source','').startswith('PlayStation screenshot') for c in copies),'purchase_confirmed':True,'game_id':g['id']})
def write(name,rs,fields):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(rs)
write('playstation-games.csv',rows,['game_name','game_art']);write('playstation-games-details.csv',rows,list(rows[0]));write('all-owned-playstation.csv',all_owned,list(all_owned[0]));write('steam-overlaps.csv',overlaps,['game_name','steam_match','reason'])
audit=json.loads((ROOT/'imports/playstation-recheck.json').read_text());summary={**audit,'all_owned_playstation_titles':len(games),'excluded_steam_overlaps':len(overlaps),'steam_shortcuts_to_import':len(rows),'steam_match_basis':'187 reviewed Steam screenshot entries; exact normalized title plus four documented same-game edition aliases. PC availability alone is not ownership.'}
(out/'import-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(out/'README.txt').write_text(f'''PLAYSTATION LIBRARY EXPORT — REBUILT 28 NOV 2026

16 screenshots, {audit['visible_rows']} visible rows, {audit['unique_full_game_titles']} distinct full games after merging PS4/PS5 copies and excluding demo/bonus apps. Including physical/code additions: {len(games)} owned PlayStation titles.

{len(overlaps)} titles already in your reviewed Steam library are excluded. The default importer adds {len(rows)} PlayStation cards. All screenshot titles count as owned per your instructions, even when they display a PS Plus badge. Catalog-only discoveries are excluded.

playstation-games.csv: names and original artwork URLs for the filtered import.
playstation-games-details.csv: importer input, including bundled artwork paths.
all-owned-playstation.csv: full owned list before Steam overlap exclusions.
steam-overlaps.csv: every excluded title and its matching Steam game.
screenshot-audit.csv: every source row, including demos, bonus apps and repeated rows.
import-summary.json: exact reconciliation counts.
artwork/: only covers used by the new filtered import; original-quality art, not crops.

Read START-HERE.txt. Preview first, quit Steam fully, then run with --apply.
The importer replaces previous Backlogd PlayStation shortcuts with this filtered list. It recognizes our launch URLs plus Backlogd tags or [PlayStation]/[PlayStation5]/[PS5] suffixes. It does not delete arbitrary unrelated shortcuts that happen to use those suffixes. A backup is written before any changes. Your normal Steam games are untouched. Custom art and stable app IDs for retained cards are preserved; unused old artwork is left in place.

Cards open their Backlogd detail pages. They do not grant PC licenses or launch the console game. Run separately on each computer.
''')
for p in (ROOT/'scripts/steam-import').iterdir():
 if p.is_file():shutil.copyfile(p,out/p.name)
shutil.copyfile(ROOT/'imports/playstation-screenshot-audit.csv',out/'screenshot-audit.csv')
archive=ROOT/'exports/playstation-steam.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(out.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(out.parent))
assert len({r['game_id'] for r in rows})==len(rows)
assert not {norm(aliases.get(r['game_name'],r['game_name'])) for r in rows}&set(steam)
print(json.dumps(summary,indent=2))
