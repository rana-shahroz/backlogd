"""Export personal PlayStation entries, excluding catalog-only discoveries."""
import csv,json,shutil,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'exports/playstation-steam';out.mkdir(parents=True,exist_ok=True);(out/'artwork').mkdir(exist_ok=True)
seed=json.loads((ROOT/'seed.json').read_text())
def personal(c):return c['platform'] in ['PS4','PS5'] and (c.get('source','').startswith('PlayStation screenshot') or c['ownership'] in ['Physical','Bundle code (unredeemed)'])
games=sorted([g for g in seed['games'] if any(personal(c) for c in g['copies'])],key=lambda g:g['title'].casefold())
rows=[]
for g in games:
 copies=[c for c in g['copies'] if personal(c)];cover=Path(g['cover']);target=out/'artwork'/(g['id']+cover.suffix);shutil.copyfile(ROOT/cover,target)
 rows.append({'game_name':g['title'],'game_art':'https://rana-shahroz.github.io/backlogd/'+g['cover'].removeprefix('./'),'art_file':str(target.relative_to(out)),'platforms':'; '.join(sorted(set(c['platform'] for c in copies))),'access_evidence':'; '.join(sorted(set(c['ownership'] for c in copies))),'screenshot_entry':any(c.get('source','').startswith('PlayStation screenshot') for c in copies),'purchase_confirmed':any(c['ownership'] in ['Physical','Bundle code (unredeemed)'] for c in copies),'game_id':g['id']})
def write(name,rs,fields):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(rs)
write('playstation-games.csv',rows,['game_name','game_art'])
write('playstation-games-details.csv',rows,list(rows[0]))
screens=[r for r in rows if r['screenshot_entry']];write('screenshot-games.csv',screens,['game_name','game_art'])
no_plus=[r for r in rows if any(x in r['access_evidence'].split('; ') for x in ['Library access','Physical','Bundle code (unredeemed)'])];write('without-plus-only-entries.csv',no_plus,list(rows[0]))
(out/'README.txt').write_text(f'''PLAYSTATION LIBRARY EXPORT

{len(rows)} distinct personal-library titles: {len(screens)} screenshot titles plus physical/code additions not already present. PS4 and PS5 copies are combined into one title. The newly browsed PS Plus catalog is excluded unless the game independently appears in your personal records.

playstation-games.csv: requested two-column export (game_name, game_art HTTPS URL).
playstation-games-details.csv: local artwork filenames, platform and access evidence.
screenshot-games.csv: only the {len(screens)} screenshot titles.
without-plus-only-entries.csv: {len(no_plus)} titles with a no-badge screenshot entry or user-reported physical/code ownership. No badge is NOT proof of purchase; see purchase_confirmed and access_evidence.
artwork/: actual original-quality cover files, not screenshots. Some covers illustrate the game rather than the precise console edition.

STEAM IMPORT
Steam has no built-in CSV library import. These CSVs are an export/interchange format, not a Steam-native import file. The included import_into_steam.py creates non-Steam shortcuts and installs artwork on macOS and Windows. Read START-HERE.txt for commands. Your existing Steam shortcuts must be merged and backed up, not replaced. A suitable launcher or display-only target must be chosen; this export does not launch console games or grant PC licenses. Artwork retains its original format; some import tools may need PNG/JPEG conversion.

Valve's supported manual route: Games > Add a Non-Steam Game to My Library.
https://help.steampowered.com/en/faqs/view/4B8B-9697-2338-40EC

No Steam account or installation has been changed by this export.
''')
for p in (ROOT/'scripts/steam-import').iterdir():
 if p.is_file():shutil.copyfile(p,out/p.name)
archive=ROOT/'exports/playstation-steam.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(out.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(out.parent))
assert len({r['game_id'] for r in rows})==len(rows)
assert all((out/r['art_file']).is_file() for r in rows)
print(json.dumps({'personal_games':len(rows),'screenshot_games':len(screens),'without_plus_only':len(no_plus),'zip_MB':round(archive.stat().st_size/1e6,1)}))
