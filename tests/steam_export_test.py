"""Use /tmp/backlogd-steam-import-venv/bin/python for vdf dependency."""
import csv,importlib.util,tempfile,subprocess,sys
from pathlib import Path
import vdf
root=Path(__file__).resolve().parents[1];script=root/'exports/playstation-steam/import_into_steam.py'
spec=importlib.util.spec_from_file_location('importer',script);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rows=list(csv.DictReader((script.parent/'playstation-games-details.csv').open(encoding='utf-8-sig')))
for target in ['macos','windows']:
 with tempfile.TemporaryDirectory() as d:
  steam=Path(d);config=steam/'userdata/123/config';config.mkdir(parents=True);path=config/'shortcuts.vdf'
  original={'shortcuts':{'0':{'appid':12345,'AppName':'Existing personal game','Exe':'custom','tags':{'0':'Favorites'},'LaunchOptions':'do not change'}}};before=vdf.binary_dumps(original);path.write_bytes(before)
  cli=[sys.executable,str(script),'--steam-root',str(steam),'--target-os',target]
  result=subprocess.run(cli,capture_output=True,text=True);assert result.returncode==0,result.stderr;assert path.read_bytes()==before;assert list(config.iterdir())==[path]
  planned=m.plan(config,rows,target);assert len(planned[3])==63
  appid=planned[3][0][0];(config/'grid').mkdir();art=config/'grid'/f'{appid}p.jpg';art.write_bytes(b'custom artwork preserved')
  backup=m.apply(config,planned);assert (backup/'shortcuts.vdf').read_bytes()==before
  after=vdf.binary_loads(path.read_bytes());assert len(after['shortcuts'])==64;assert after['shortcuts']['0']==original['shortcuts']['0'];assert art.read_bytes()==b'custom artwork preserved'
  assert len(m.plan(config,rows,target)[3])==0;assert m.plan(config,rows,target)[4]==63
  added=list(after['shortcuts'].values())[1];assert '?game=library-' in added['LaunchOptions'];assert 'PlayStation' in added['tags'].values()
  if target=='windows':assert 'rundll32.exe' in added['Exe'] and 'FileProtocolHandler' in added['LaunchOptions']
  else:assert added['Exe']=='"/usr/bin/open"'
  # Race protection, unreadable file refusal, active-client refusal.
  path.write_bytes(before);planned=m.plan(config,rows,target);path.write_bytes(b'corrupt')
  try:m.apply(config,planned);raise AssertionError('Race accepted')
  except RuntimeError:pass
  try:m.plan(config,rows,target);raise AssertionError('Corruption accepted')
  except (SyntaxError,ValueError,IndexError,TypeError):pass
  path.write_bytes(before);planned=m.plan(config,rows,target);saved=m.running_steam;m.running_steam=lambda:True
  try:m.apply(config,planned);raise AssertionError('Running Steam accepted')
  except RuntimeError:pass
  finally:m.running_steam=saved
print('PASS: both OS targets, 63 records, preview no writes, existing shortcuts/art preserved, backup, repeat-safe, corruption/race/active-client refusal.')
