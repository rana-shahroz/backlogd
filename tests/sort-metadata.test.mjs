import test from 'node:test';
import assert from 'node:assert/strict';
import {normalizeGame,filterGames,enrichMetadata,parseImport,mergeGames} from '../model.mjs';
const game=(id,extra={})=>normalizeGame({id,title:id,...extra});
const names=(games,sort)=>filterGames(games,{sort}).map(g=>g.id);
test('Every numeric sort puts missing values last and breaks ties by title',()=>{
 const games=[game('Z unknown'),game('B',{rating:8,metacritic:80,hltb:{main:10,extra:20,complete:30}}),game('A',{rating:8,metacritic:90,hltb:{main:10,extra:40,complete:60}}),game('C',{rating:0,metacritic:70,hltb:{main:2,extra:5,complete:7}})];
 for(const sort of ['length','extra','complete'])assert.deepEqual(names(games,sort),sort==='length'?['C','A','B','Z unknown']:['C','B','A','Z unknown']);
 for(const sort of ['length-desc','extra-desc','complete-desc','rating','metacritic'])assert.deepEqual(names(games,sort),['A','B','C','Z unknown']);
 assert.deepEqual(games.map(g=>g.id),['Z unknown','B','A','C']);
});
test('Title sort uses natural numbers, reverses, and recent import ties are deterministic',()=>{
 const games=['Game 10','Game 2','Game 1'].map(id=>game(id,{addedAt:'2026-11-27T00:00:00Z'}));
 assert.deepEqual(names(games,'title'),['Game 1','Game 2','Game 10']);assert.deepEqual(names(games,'title-desc'),['Game 10','Game 2','Game 1']);assert.deepEqual(names(games,'recent'),['Game 1','Game 2','Game 10']);
});
test('Metadata upgrade preserves personal work and conflicting or manually entered estimates',()=>{
 const source=game('A',{hltb:{main:10,extra:20,complete:30},hltbUrl:'https://howlongtobeat.com/game/1',hltbChecked:'2026-11-27'});
 const old=game('A',{notes:'keep',rating:9,status:'Finished',playthroughs:[{id:'p',hours:12}]});
 const [updated]=enrichMetadata([old],[source]);assert.deepEqual(updated.hltb,source.hltb);assert.equal(updated.hltbChecked,source.hltbChecked);assert.equal(updated.notes,'keep');assert.equal(updated.rating,9);assert.deepEqual(updated.playthroughs,old.playthroughs);assert.equal(old.hltb.main,null);
 const manual=game('A',{hltb:{main:99}});assert.deepEqual(enrichMetadata([manual],[source])[0],manual);
 const conflict=game('A',{hltbUrl:'https://howlongtobeat.com/game/2'});assert.deepEqual(enrichMetadata([conflict],[source])[0],conflict);
 const partial=game('A',{hltb:{main:99},hltbUrl:source.hltbUrl});assert.deepEqual(enrichMetadata([partial],[source])[0].hltb,{main:99,extra:20,complete:30});
});
test('HLTB CSV imports fill existing records without replacing progress or notes',()=>{
 const {games}=parseImport('title,main,extra,complete,hltbUrl,hltbChecked\nA,10.5,20,30,https://howlongtobeat.com/game/1,2026-11-27\n','times.csv');
 assert.deepEqual(games[0].hltb,{main:10.5,extra:20,complete:30});assert.equal(games[0].hltbChecked,'2026-11-27');
 const old=game('A',{status:'Finished',notes:'mine',copies:[{platform:'PS5',ownership:'Physical'}]});const merged=mergeGames([old],games).games[0];assert.equal(merged.hltb.main,10.5);assert.equal(merged.status,'Finished');assert.equal(merged.notes,'mine');assert.deepEqual(merged.copies,old.copies);assert.equal(mergeGames([],games).games.length,0);
});

test('Imported time estimates carry primary source links and exclude multiplayer-only completion claims',async()=>{
 const {readFile}=await import('node:fs/promises');const seed=JSON.parse(await readFile(new URL('../seed.json',import.meta.url),'utf8'));
 const timed=seed.games.filter(g=>Object.values(g.hltb||{}).some(v=>v!=null));assert.ok(timed.length>150);
 for(const g of timed){assert.match(g.hltbUrl,/^https:\/\/howlongtobeat.com\/game\/\d+$/);assert.match(g.hltbChecked,/^\d{4}-\d{2}-\d{2}$/);assert.ok(g.hltbSourceTitle);}
 for(const title of ['Dota 2','Apex Legends','THE FINALS']){const g=seed.games.find(g=>g.title===title);assert.ok(!Object.values(g.hltb||{}).some(v=>v!=null));}
});
