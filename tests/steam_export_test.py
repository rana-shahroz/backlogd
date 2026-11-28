"""Run with vdf, Pillow and psutil installed. Never touches real Steam profiles."""
import csv,importlib.util,tempfile,subprocess,sys,zlib,json
from pathlib import Path
import vdf
root=Path(__file__).resolve().parents[1];script=root/'exports/playstation-steam/import_into_steam.py'
spec=importlib.util.spec_from_file_location('importer',script);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
rows=read(script.parent/'playstation-games-details.csv');legacy=read(root/'tests/fixtures/previous-playstation-export.csv');assert len(rows)==106 and len(legacy)==63
assert 'Eternights' in [r['game_name'] for r in rows] and 'Tales of Arise' in [r['game_name'] for r in rows]
assert 'Tainted Grail: The Fall of Avalon' not in [r['game_name'] for r in rows]
for target in ['macos','windows']:
 with tempfile.TemporaryDirectory() as d:
  steam=Path(d);config=steam/'userdata/201236121/config';config.mkdir(parents=True);path=config/'shortcuts.vdf';exe=m.launcher(target)
  unrelated=[{'appid':12345,'AppName':'Existing personal game','Exe':'custom','tags':{'0':'Favorites'},'LaunchOptions':'do not change'}, {'appid':12346,'AppName':'Unrelated [PlayStation5]','Exe':'unrelated','tags':{},'LaunchOptions':''}]
  entries={str(i):x for i,x in enumerate(unrelated)}
  for i,row in enumerate(legacy):
   title=row['game_name']+' [PlayStation]';aid=zlib.crc32((exe+title).encode())|0x80000000
   entries[str(i+2)]={'appid':aid-0x100000000,'AppName':title,'Exe':exe,'tags':{'0':'PlayStation','1':'Backlogd'},'LaunchOptions':'"https://rana-shahroz.github.io/backlogd/?game='+row['game_id']+'"'}
  entries['2']['AppName']=legacy[0]['game_name']+' [playstation5]';entries['2']['tags']={}
  original={'shortcuts':entries};before=vdf.binary_dumps(original);path.write_bytes(before)
  cli=[sys.executable,str(script),'--steam-root',str(steam),'--target-os',target,'--account','201236121']
  result=subprocess.run(cli,capture_output=True,text=True);assert result.returncode==0,result.stderr;assert 'Replace 63' in result.stdout;assert path.read_bytes()==before;assert list(config.iterdir())==[path]
  planned=m.plan(config,rows,target);assert len(planned[3])==106 and len(planned[4])==63
  appid=planned[3][0][0];(config/'grid').mkdir();art=config/'grid'/f'{appid}p.jpg';art.write_bytes(b'custom artwork preserved')
  backup=m.apply(config,planned);assert (backup/'shortcuts.vdf').read_bytes()==before
  after=vdf.binary_loads(path.read_bytes());assert len(after['shortcuts'])==108;assert list(after['shortcuts'].values())[:2]==unrelated;assert art.read_bytes()==b'custom artwork preserved'
  ids={m.managed_id(x) for x in after['shortcuts'].values() if m.managed_id(x)};assert ids=={r['game_id'] for r in rows};assert 'library-elden-ring' not in ids
  again=m.plan(config,rows,target);assert len(again[4])==106;assert len(vdf.binary_loads(again[2])['shortcuts'])==108
  old_ids={m.managed_id(x):x['appid'] for x in after['shortcuts'].values() if m.managed_id(x)};new_ids={m.managed_id(x):x['appid'] for x in vdf.binary_loads(again[2])['shortcuts'].values() if m.managed_id(x)};assert old_ids==new_ids
  added=list(after['shortcuts'].values())[2];assert '?game=library-' in added['LaunchOptions']
  if target=='windows':assert 'rundll32.exe' in added['Exe'] and 'FileProtocolHandler' in added['LaunchOptions']
  else:assert added['Exe']=='"/usr/bin/open"'
  path.write_bytes(b'corrupt')
  try:m.apply(config,again);raise AssertionError('Race accepted')
  except RuntimeError:pass
  try:m.plan(config,rows,target);raise AssertionError('Corruption accepted')
  except (SyntaxError,ValueError,IndexError,TypeError):pass
  path.write_bytes(again[1]);saved=m.running_steam;m.running_steam=lambda:True
  try:m.apply(config,again);raise AssertionError('Running Steam accepted')
  except RuntimeError:pass
  finally:m.running_steam=saved
print('PASS: both OS targets; replace 63 old cards with 106; Steam overlaps absent; unrelated similarly named shortcut/art preserved; preview/backup/repeat/race/active-client checks.')
