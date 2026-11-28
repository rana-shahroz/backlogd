export const STATUSES=['Backlog','Up next','Playing','Paused','Finished','Completed 100%','Dropped','Wishlist'];
export const PLATFORMS=['Steam','PS5','PS4','Switch 2','Switch','Unspecified','Other'];
export const OWNERSHIP=['Digital','Physical','PS Plus catalog','PS Plus claimed','PS Plus (unverified)','Library access','Bundle code','Bundle code (unredeemed)','Free trial','Unknown','Borrowed','Not owned'];
export function uid(){return globalThis.crypto?.randomUUID?.() ?? `g-${Date.now()}-${Math.random().toString(36).slice(2)}`;}
export function escape(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
export function safeUrl(s){if(!s)return '';try{const u=new URL(s,'https://backlogd.invalid/');return ['https:','http:'].includes(u.protocol)?s:'';}catch{return '';}}
const text=(v,max=2000)=>String(v??'').slice(0,max);
const num=(v,max=100000)=> (typeof v==='string'&&!v.trim())||v==null?null:Number.isFinite(Number(v))&&Number(v)>=0&&Number(v)<=max?Number(v):null;
const date=v=>/^\d{4}-\d{2}-\d{2}$/.test(String(v))?String(v):'';
export function normalizeGame(raw){
 if(!raw||typeof raw!=='object'||!String(raw.title??raw.name??'').trim())throw Error('Every game needs a title.');
 const appid=raw.appid==null?null:Number(raw.appid);
 const copies=Array.isArray(raw.copies)&&raw.copies.length?raw.copies:[{platform:raw.platform||'Steam',ownership:OWNERSHIP.includes(raw.ownership)?raw.ownership:raw.status==='Wishlist'?'Not owned':'Digital'}];
 return {id:text(raw.id||uid(),100),title:text(raw.title||raw.name,200).trim(),appid:Number.isSafeInteger(appid)&&appid>0?appid:null,
  cover:safeUrl(text(raw.cover,1500)),status:raw.status==='Played'?'Finished':STATUSES.includes(raw.status)?raw.status:'Backlog',
  copies:copies.slice(0,20).map(c=>({platform:PLATFORMS.includes(c.platform)?c.platform:'Other',ownership:OWNERSHIP.includes(c.ownership)?c.ownership:'Digital',edition:text(c.edition,200),bundle:text(c.bundle,200),source:text(c.source,500),accessChecked:date(c.accessChecked)})),
  playingOn:PLATFORMS.includes(raw.playingOn??raw.playingon)?(raw.playingOn??raw.playingon):copies[0].platform,
  collections:(Array.isArray(raw.collections)?raw.collections:String(raw.collections||'').split(';')).map(x=>text(x,100).trim()).filter(Boolean).slice(0,30),
  releaseYear:(v=>Number.isInteger(v)&&v>=1970&&v<=2100?v:null)(num(raw.releaseYear??raw.releaseyear,2100)),releaseSource:safeUrl(text(raw.releaseSource,1000)),series:text(raw.series,100),kind:raw.kind==='Expansion'?'Expansion':'Game',parent:text(raw.parent,200),rating:num(raw.rating,10),metacritic:num(raw.metacritic,100),metacriticPlatform:text(raw.metacriticPlatform,60),metacriticUrl:safeUrl(text(raw.metacriticUrl,1000)),
  hltb:{main:num(raw.hltb?.main??raw.hltbmain??raw.main),extra:num(raw.hltb?.extra??raw.hltbextra??raw.extra),complete:num(raw.hltb?.complete??raw.hltbcomplete??raw.complete)},hltbUrl:safeUrl(text(raw.hltbUrl??raw.hltburl,1000)),hltbChecked:date(raw.hltbChecked??raw.hltbchecked),hltbSourceTitle:text(raw.hltbSourceTitle,200),metadataChecked:date(raw.metadataChecked),
  steamMinutes:num(raw.steamMinutes??raw.playtime_forever),purchaseYear:num(raw.purchaseYear??raw.purchaseyear,2100),exclusive:text(raw.exclusive,100),notes:text(raw.notes,20000),
  sources:(Array.isArray(raw.sources)?raw.sources:[]).map(x=>text(x,1000)).slice(0,100),importNotes:text(raw.importNotes,12000),sample:raw.sample===true,addedAt:text(raw.addedAt||new Date().toISOString(),40),
  playthroughs:(Array.isArray(raw.playthroughs)?raw.playthroughs:[]).slice(0,1000).map(p=>({id:text(p.id||uid(),100),platform:PLATFORMS.includes(p.platform)?p.platform:'Steam',start:date(p.start),end:date(p.end),hours:num(p.hours),rating:num(p.rating,10),notes:text(p.notes,20000)}))};
}
export function normalizeLibrary(raw){
 if(raw?.version!==1||!Array.isArray(raw.games))throw Error('Not a Backlogd v1 backup.');
 if(raw.games.length>10000)throw Error('Import is limited to 10,000 games.');
 const games=raw.games.map(normalizeGame);if(new Set(games.map(g=>g.id)).size!==games.length)throw Error('Duplicate game IDs in backup.');
 return {version:1,games};
}
export function filterGames(games,{q='',platform='',access='',status='',view='library',collection='',sort='title'}={}){
 const platforms=Array.isArray(platform)?platform:platform?[platform]:[];const query=q.toLowerCase().trim();let out=games.filter(g=>(!query||[g.title,g.series,...g.collections].join(' ').toLowerCase().includes(query))&&(!platforms.length||g.copies.some(c=>platforms.includes(c.platform)))&&(!access||g.copies.some(c=>access==='physical'?c.ownership==='Physical':access==='plus'?c.ownership.startsWith('PS Plus'):access==='review'?['Library access','Bundle code','Bundle code (unredeemed)','PS Plus (unverified)','Unknown'].includes(c.ownership):true))&&(!status||g.status===status)&&(!collection||g.collections.includes(collection)||g.series===collection)&&(view!=='up-next'||g.status==='Up next')&&(view!=='wishlist'||g.status==='Wishlist'));
 const title=(a,b)=>a.title.localeCompare(b.title,undefined,{numeric:true,sensitivity:'base'})||a.id.localeCompare(b.id);
 const numeric=(get,descending=false)=>(a,b)=>{const x=get(a),y=get(b);if(x==null&&y==null)return title(a,b);if(x==null)return 1;if(y==null)return -1;return (descending?y-x:x-y)||title(a,b);};
 const sorts={release:numeric(g=>g.releaseYear),'release-desc':numeric(g=>g.releaseYear,true),title,'title-desc':(a,b)=>title(b,a),recent:(a,b)=>b.addedAt.localeCompare(a.addedAt)||title(a,b),rating:numeric(g=>g.rating,true),metacritic:numeric(g=>g.metacritic,true),length:numeric(g=>g.hltb.main),'length-desc':numeric(g=>g.hltb.main,true),extra:numeric(g=>g.hltb.extra),'extra-desc':numeric(g=>g.hltb.extra,true),complete:numeric(g=>g.hltb.complete),'complete-desc':numeric(g=>g.hltb.complete,true)};
 return out.sort(sorts[sort]||title);
}
export function parseCSV(s){
 const rows=[];let row=[],cell='',quote=false;for(let i=0;i<s.length;i++){const c=s[i];if(c==='"'){if(quote&&s[i+1]==='"'){cell+='"';i++;}else quote=!quote;}else if(c===','&&!quote){row.push(cell);cell='';}else if((c==='\n'||c==='\r')&&!quote){if(c==='\r'&&s[i+1]==='\n')i++;row.push(cell);if(row.some(x=>x.trim()))rows.push(row);row=[];cell='';}else cell+=c;}
 if(quote)throw Error('Unclosed quote in CSV.');row.push(cell);if(row.some(x=>x.trim()))rows.push(row);if(rows.length<2)throw Error('CSV needs headers and at least one game.');
 const headers=rows.shift().map(h=>h.trim().toLowerCase().replace(/^\uFEFF/,''));if(!headers.includes('title')&&!headers.includes('name'))throw Error('CSV needs a title column.');
 return rows.map(r=>Object.fromEntries(headers.map((h,i)=>[h,r[i]||''])));
}
export function parseImport(content,filename){
 let records,backup=false;if(filename.toLowerCase().endsWith('.csv'))records=parseCSV(content);else{const data=JSON.parse(content);if(data.version===1&&Array.isArray(data.games)){return {games:normalizeLibrary(data).games,backup:true};}records=data.response?.games??data.games??(Array.isArray(data)?data:null);}
 if(!Array.isArray(records)||!records.length)throw Error('No games found. Use a Backlogd backup, Steam API JSON, or CSV with a title column.');
 if(records.length>10000)throw Error('Import is limited to 10,000 games.');
 return {backup,games:records.map(r=>({...normalizeGame({...r,id:r.id||(r.appid?`steam-${r.appid}`:uid()),cover:r.cover||(r.appid?`https://cdn.akamai.steamstatic.com/steam/apps/${Number(r.appid)}/library_600x900_2x.jpg`:''),sample:false}),metadataOnly:filename.toLowerCase().endsWith('.csv')&&!r.platform&&!r.copies&&!r.appid&&['main','extra','complete','hltbmain','hltbextra','hltbcomplete'].some(k=>r[k]!=null)}))};
}
export function mergeGames(existing,incoming,removeSamples=false){
 const out=existing.filter(g=>!(removeSamples&&g.sample)).map(g=>structuredClone(g));let added=0,skipped=0;
 for(const game of incoming){const match=out.find(g=>g.id===game.id||(game.appid&&g.appid===game.appid)||g.title.toLowerCase()===game.title.toLowerCase());
 if(match){for(const c of game.metadataOnly?[]:game.copies)if(!match.copies.some(x=>x.platform===c.platform&&x.ownership===c.ownership))match.copies.push(c);if(game.steamMinutes!=null)match.steamMinutes=game.steamMinutes;skipped++;}
 else if(game.metadataOnly){skipped++;}else{out.push(structuredClone(game));added++;}}
 return {games:enrichMetadata(out,incoming),added,skipped};
}

// Explicit reviewed-library upgrade: preserve personal work, discard only untouched demo entries.
export function mergeCurated(existing, incoming){
 const titleKey=s=>s.replace(/^farcry /i,'far cry ').toLowerCase().normalize('NFKD').replace(/&/g,' and ').replace(/[^a-z0-9]+/g,' ').trim();
 const personal=g=>g.status!=='Backlog'||g.rating!=null||g.notes||g.playthroughs.length||g.collections.length||g.purchaseYear!=null;
 const result=incoming.map(g=>structuredClone(g));
 for(const old of existing){
  const found=result.find(g=>g.id===old.id)||result.find(g=>g.appid&&g.appid===old.appid)||result.find(g=>titleKey(g.title)===titleKey(old.title));
  if(!found){if(!old.sample||personal(old))result.push(structuredClone(old));continue;}
  if(!old.sample){for(const c of old.copies)if(!found.copies.some(x=>x.platform===c.platform&&x.ownership===c.ownership&&x.edition===c.edition&&x.bundle===c.bundle))found.copies.push(structuredClone(c));}
  if(!old.sample||personal(old)){
   for(const key of ['status','rating','notes','playthroughs','playingOn','purchaseYear'])found[key]=structuredClone(old[key]);
   found.collections=[...new Set([...found.collections,...old.collections])];
   if(old.steamMinutes!=null)found.steamMinutes=old.steamMinutes;
   if(old.metacritic!=null)for(const key of ['metacritic','metacriticPlatform','metacriticUrl'])found[key]=old[key];
   if(Object.values(old.hltb).some(v=>v!=null)){found.hltb=old.hltb;found.hltbUrl=old.hltbUrl;found.hltbChecked=old.hltbChecked;found.hltbSourceTitle=old.hltbSourceTitle;}
  }
 }
 return result;
}

// Fill missing estimates only; never overwrite personal edits or merge different HLTB pages.
export function enrichMetadata(existing,incoming){
 return existing.map(old=>{
  const source=incoming.find(g=>g.id===old.id||(g.appid&&g.appid===old.appid)||g.title.toLowerCase()===old.title.toLowerCase());
  const game=structuredClone(old);if(source){if(game.releaseYear==null){game.releaseYear=source.releaseYear;game.releaseSource=source.releaseSource;}if(game.metacritic==null)for(const key of ['metacritic','metacriticPlatform','metacriticUrl','metadataChecked'])game[key]=source[key];}
  if(!source?.hltbUrl||(old.hltbUrl&&old.hltbUrl!==source.hltbUrl)||(!old.hltbUrl&&Object.values(old.hltb).some(v=>v!=null)))return game;
  let changed=false;
  for(const key of ['main','extra','complete'])if(game.hltb[key]==null&&source.hltb[key]!=null){game.hltb[key]=source.hltb[key];changed=true;}
  if(changed)for(const key of ['hltbUrl','hltbChecked','hltbSourceTitle'])game[key]=source[key];
  return game;
 });
}

// One-time user-requested status reset plus replace only old bundled artwork.
export function upgradePresentation(existing,incoming,resetStatuses=false){
 const key=s=>s.toLowerCase().normalize('NFKD').replace(/&/g,' and ').replace(/[^a-z0-9]+/g,' ').trim();
 return existing.map(old=>{
  const g=structuredClone(old),source=incoming.find(x=>x.id===g.id)||incoming.find(x=>x.appid&&x.appid===g.appid)||incoming.find(x=>key(x.title)===key(g.title));
  if(resetStatuses){
   if(g.status!=='Completed 100%'&&g.status!=='Wishlist')g.status=g.status==='Finished'||source?.status==='Finished'?'Finished':'Backlog';
  }
  if(source&&g.title==="ZERO PARADOX: Director's Cut")g.title=source.title;
  // Apply the user's owned-library correction without resetting personal progress.
  const screenshotCopy=c=>['PS4','PS5'].includes(c.platform)&&c.source?.startsWith('PlayStation screenshot');
  const ownedCopies=source?.copies.filter(c=>screenshotCopy(c)&&c.ownership==='Digital')||[];
  if(ownedCopies.length){
   g.copies=[...g.copies.filter(c=>!screenshotCopy(c)),...structuredClone(ownedCopies)];
   g.importNotes=source.importNotes;
   g.sources=[...new Set([...g.sources,...source.sources])];
  }
  if(source&&(!g.cover||/^\.?\/?assets\/(library|covers)\//.test(g.cover))){g.cover=source.cover;g.sources=[...new Set([...g.sources,...source.sources.filter(x=>/artwork/i.test(x))])];}
  return g;
 });
}
