"""Audit all screenshot rows, including overlaps and excluded bonus/demo apps."""
from pathlib import Path
import csv,json,re,collections
ROOT=Path(__file__).resolve().parents[1];files=sorted((ROOT/'psn-ss').glob('*.png'));rows=[];seen=set()
for line in (ROOT/'imports/playstation-transcription.tsv').read_text().splitlines():
 if not line or line.startswith('#'):continue
 page,row,title,platform,badge=line.split('|');key=(title,platform);excluded=bool(re.search(r'\bdemo\b|DIGITAL CONTENT VIEWER|DIGITAL ART BOOK|DIGITAL ORIGINAL SOUNDTRACK',title,re.I));duplicate=key in seen
 rows.append({'screenshot':int(page),'filename':files[int(page)-1].name,'row':int(row),'game_name':title,'platform':platform,'visible_ps_plus_badge':badge,'result':'Excluded demo/bonus app' if excluded else 'Repeated screenshot row' if duplicate else 'Owned (user-confirmed)','correction':'PS4, previously incorrectly PS5' if (page,row)==('16','5') else ''});seen.add(key)
with (ROOT/'imports/playstation-screenshot-audit.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
summary={'review_date':'2026-11-28','screenshots':len(files),'rows_per_screenshot':dict(collections.Counter(r['screenshot'] for r in rows)),'visible_rows':len(rows),'excluded_demo_bonus_rows':sum(r['result']=='Excluded demo/bonus app' for r in rows),'repeated_rows':sum(r['result']=='Repeated screenshot row' for r in rows),'unique_full_game_platform_copies':sum(r['result']=='Owned (user-confirmed)' for r in rows),'unique_full_game_titles':len(set(r['game_name'] for r in rows if r['result']!='Excluded demo/bonus app')),'ownership':'All screenshot games are Digital (owned) per explicit user confirmation, independent of visible PS Plus badge.'}
(ROOT/'imports/playstation-recheck.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
