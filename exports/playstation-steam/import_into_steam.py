#!/usr/bin/env python3
"""Merge display-only PlayStation shortcuts into Steam. Preview by default."""
import argparse,csv,io,os,platform,shutil,sys,tempfile,zlib
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
try:
 import vdf,psutil
 from PIL import Image
except ImportError:
 sys.exit('Install dependencies first: python -m pip install -r requirements.txt')
BASE=Path(__file__).resolve().parent

def running_steam():
 for p in psutil.process_iter(['name']):
  try:
   if (p.info['name'] or '').lower() in {'steam','steam.exe','steam_osx'}:return True
  except (psutil.NoSuchProcess,psutil.AccessDenied):pass
 return False

def steam_root(target):
 if target=='macos':return Path.home()/'Library/Application Support/Steam'
 if os.name=='nt':
  try:
   import winreg
   with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as k:return Path(winreg.QueryValueEx(k,'SteamPath')[0])
  except OSError:pass
 return Path(os.environ.get('PROGRAMFILES(X86)',r'C:\Program Files (x86)'))/'Steam'

def launcher(target):
 if target=='macos':return '"/usr/bin/open"'
 return '"'+str(Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'/'rundll32.exe').replace('/','\\')+'"'

def plan(config,rows,target):
 path=config/'shortcuts.vdf';raw=path.read_bytes() if path.exists() else None
 data=vdf.binary_loads(raw) if raw is not None else {'shortcuts':{}}
 entries=data.get('shortcuts')
 if not isinstance(entries,dict):raise ValueError('Unexpected shortcuts.vdf structure; nothing changed.')
 used={int(x.get('appid',0))&0xffffffff for x in entries.values()};keys=[int(k) for k in entries];n=max(keys,default=-1)+1
 pending=[];skipped=0;exe=launcher(target)
 for row in rows:
  title=row['game_name']+' [PlayStation]'
  if any(x.get('AppName',x.get('appname'))==title and 'Backlogd' in x.get('tags',{}).values() for x in entries.values()):skipped+=1;continue
  art=(BASE/row['art_file']).resolve()
  if not art.is_relative_to(BASE.resolve()) or not art.is_file():raise ValueError('Missing or unsafe artwork path: '+str(art))
  appid=zlib.crc32((exe+title).encode('utf-8'))|0x80000000
  if appid in used:raise ValueError('Shortcut ID collision for '+title+'; nothing changed.')
  used.add(appid)
  url='https://rana-shahroz.github.io/backlogd/?'+urlencode({'game':row['game_id']})
  args=('url.dll,FileProtocolHandler ' if target=='windows' else '')+'"'+url+'"'
  entries[str(n)]={'appid':appid-0x100000000,'AppName':title,'Exe':exe,'StartDir':'','icon':'','ShortcutPath':'','LaunchOptions':args,'IsHidden':0,'AllowDesktopConfig':1,'AllowOverlay':0,'OpenVR':0,'Devkit':0,'DevkitGameID':'','DevkitOverrideAppID':0,'LastPlayTime':0,'FlatpakAppID':'','tags':{'0':'PlayStation','1':'Backlogd'}};n+=1
  # Steam custom art accepts JPEG. Convert format only; do not crop or rescale.
  image=io.BytesIO()
  with Image.open(art) as im:im.convert('RGB').save(image,'JPEG',quality=95)
  pending.append((appid,image.getvalue(),title))
 encoded=vdf.binary_dumps(data)
 assert vdf.binary_loads(encoded)==data
 return path,raw,encoded,pending,skipped

def apply(config,plan_data):
 path,old,new,pending,skipped=plan_data
 if not pending:return None
 if running_steam():raise RuntimeError('Quit Steam completely using Steam > Exit/Quit, then retry.')
 if (path.read_bytes() if path.exists() else None)!=old:raise RuntimeError('Steam shortcuts changed after preview; rerun.')
 stamp=datetime.now().strftime('%Y%m%d-%H%M%S-%f');backup=config/('backlogd-backup-'+stamp);backup.mkdir()
 if old is not None:(backup/'shortcuts.vdf').write_bytes(old)
 (backup/'README.txt').write_text('Quit Steam before restoring. Copy shortcuts.vdf back to the parent config folder. If no shortcuts.vdf exists in this backup, none existed before import. Artwork is in the grid folder; the manifest lists only files created by this import. Restoring an old backup also removes any shortcuts added after it.\n')
 grid=config/'grid';grid.mkdir(exist_ok=True);created=[]
 try:
  for appid,jpg,title in pending:
   for suffix in ['p.jpg','.jpg','_hero.jpg']:
    dest=grid/(str(appid)+suffix)
    # Preserve any pre-existing artwork, including orphaned custom art.
    if dest.exists():continue
    with dest.open('xb') as f:f.write(jpg)
    created.append(dest)
  (backup/'created-artwork.txt').write_text('\n'.join(str(x) for x in created)+'\n')
  if running_steam():raise RuntimeError('Steam started during import; quit it and retry.')
  if (path.read_bytes() if path.exists() else None)!=old:raise RuntimeError('Shortcut file changed during import; aborting.')
  fd,tmp=tempfile.mkstemp(prefix='backlogd-',suffix='.tmp',dir=config)
  try:
   with os.fdopen(fd,'wb') as f:f.write(new);f.flush();os.fsync(f.fileno())
   os.replace(tmp,path)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
 except Exception:
  for p in created:p.unlink(missing_ok=True)
  raise
 return backup

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true',help='Write changes; otherwise preview only');parser.add_argument('--steam-root',type=Path);parser.add_argument('--account',help='Numeric folder name inside Steam/userdata');parser.add_argument('--csv',type=Path,default=BASE/'playstation-games-details.csv');parser.add_argument('--target-os',choices=['windows','macos'],default='macos' if sys.platform=='darwin' else 'windows' if os.name=='nt' else None)
 a=parser.parse_args()
 if not a.target_os:parser.error('Run on macOS or Windows (or specify --target-os for a fixture test).')
 root=a.steam_root or steam_root(a.target_os);userdata=root/'userdata'
 accounts=sorted(p for p in userdata.glob('*') if p.is_dir() and p.name.isdigit() and (p/'config').is_dir())
 if a.account:accounts=[p for p in accounts if p.name==a.account]
 if not accounts:raise ValueError('No Steam profile found. Sign in to Steam once, quit it, and use --steam-root if needed.')
 if len(accounts)>1:
  print('Steam profiles:',', '.join(p.name for p in accounts));raise ValueError('More than one profile. Rerun with --account NUMBER; no account was guessed.')
 with a.csv.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
 config=accounts[0]/'config';prepared=plan(config,rows,a.target_os)
 print('Steam profile:',accounts[0]);print(f'{len(prepared[3])} new shortcuts; {prepared[4]} already imported.')
 for _,_,title in prepared[3]:print('  +',title)
 if not a.apply:print('\nPREVIEW ONLY. No Steam files changed. Quit Steam, then rerun with --apply.');return
 backup=apply(config,prepared);print('Import complete. Restart Steam. Collection/tag: PlayStation.');print('Backup:',backup or 'No changes needed')
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit('Import stopped: '+str(e))
