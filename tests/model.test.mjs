import test from 'node:test';import assert from 'node:assert/strict';
import {normalizeGame,normalizeLibrary,parseImport,mergeGames,filterGames,safeUrl,escape} from '../model.mjs';
const game=overrides=>normalizeGame({id:'1',title:'Example',...overrides});
test('CSV handles quoted commas, newlines and multiple collections',()=>{const {games}=parseImport('title,platform,collections\r\n"Example, Deluxe",PS5,"RPG;Favorites"\r\n','list.csv');assert.equal(games[0].title,'Example, Deluxe');assert.deepEqual(games[0].collections,['RPG','Favorites']);assert.equal(games[0].copies[0].platform,'PS5');});
test('Steam import preserves lifetime minutes without inventing status',()=>{const {games}=parseImport(JSON.stringify({response:{games:[{appid:570,name:'Dota 2',playtime_forever:123}]}}),'steam.json');assert.equal(games[0].steamMinutes,123);assert.equal(games[0].status,'Backlog');assert.equal(games[0].sample,false);});
test('Repeated imports protect journal/status and merge platform copies',()=>{const a=game({status:'Finished',rating:9,notes:'Mine',playthroughs:[{id:'p',notes:'kept'}]});const b=game({copies:[{platform:'PS5',ownership:'Physical'}],status:'Backlog',notes:'overwrite'});const result=mergeGames([a],[b]);assert.equal(result.games.length,1);assert.equal(result.games[0].status,'Finished');assert.equal(result.games[0].notes,'Mine');assert.equal(result.games[0].playthroughs[0].notes,'kept');assert.equal(result.games[0].copies.length,2);});
test('Removing demo games never removes a real entry',()=>{const r=mergeGames([game({id:'a',sample:true}),game({id:'b',title:'Real'})],[],true);assert.equal(r.games.length,1);assert.equal(r.games[0].title,'Real');});
test('Backup round trip retains playthroughs and missing metadata',()=>{const b={version:1,games:[game({playthroughs:[{start:'2026-11-27',hours:2.5,rating:8,notes:'hello'}]})]};assert.deepEqual(normalizeLibrary(JSON.parse(JSON.stringify(b))),b);assert.equal(b.games[0].hltb.main,null);});
test('Reject duplicate ids and invalid backup formats',()=>{assert.throws(()=>normalizeLibrary({version:1,games:[game({}),game({})]}));assert.throws(()=>normalizeLibrary({version:2,games:[]}));assert.throws(()=>parseImport('title\n"bad','x.csv'));});
test('Unsafe URL and HTML imports cannot become markup',()=>{assert.equal(safeUrl('javascript:alert(1)'), '');assert.equal(safeUrl('data:text/html,test'),'');assert.equal(escape('<img onerror="a">'),'&lt;img onerror=&quot;a&quot;&gt;');});
test('Search includes collections, platform filters include secondary copy',()=>{const a=game({collections:['Favorites'],copies:[{platform:'Steam',ownership:'Digital'},{platform:'PS5',ownership:'Physical'}]});assert.equal(filterGames([a],{q:'favorites',platform:'PS5'}).length,1);assert.equal(filterGames([a],{platform:'Switch 2'}).length,0);});
test('Invalid ratings/hours normalize to unknown',()=>{const g=game({rating:11,hltb:{main:-1},steamMinutes:'bad'});assert.equal(g.rating,null);assert.equal(g.hltb.main,null);assert.equal(g.steamMinutes,null);});

test('CSV purchase year survives case-insensitive headers',()=>{const {games}=parseImport('title,platform,status,purchaseYear\nNext adventure,PS5,Wishlist,2027\n','wishlist.csv');assert.equal(games[0].purchaseYear,2027);assert.equal(games[0].copies[0].ownership,'Not owned');});

test('CSV retains physical and subscription ownership and playing platform',()=>{const {games}=parseImport('title,platform,ownership,playingOn\nPhysical game,Switch 2,Physical,Switch 2\nClaimed game,PS5,PS Plus claimed,PS5\n','library.csv');assert.equal(games[0].copies[0].ownership,'Physical');assert.equal(games[0].playingOn,'Switch 2');assert.equal(games[1].copies[0].ownership,'PS Plus claimed');});

test('Import provenance, native PS4 version, unredeemed code and expansion identity survive round trip',()=>{
 const g=game({copies:[{platform:'PS4',ownership:'Bundle code (unredeemed)',bundle:'Life is Strange Collection',source:'User',edition:'Code',accessChecked:'2026-11-26'}],kind:'Expansion',parent:'Base game',sources:['Screenshot 1'],importNotes:'Not redeemed',status:'Played'});
 assert.equal(g.copies[0].platform,'PS4');assert.equal(g.copies[0].ownership,'Bundle code (unredeemed)');assert.equal(g.kind,'Expansion');assert.deepEqual(normalizeLibrary({version:1,games:[g]}).games[0],g);
});
test('Platform combinations use OR within platforms and AND with access and progress',()=>{
 const games=[game({id:'p',title:'PS',platform:'PS4',ownership:'PS Plus catalog'}),game({id:'s',title:'Switch',platform:'Switch',ownership:'Physical'}),game({id:'m',title:'Multi',copies:[{platform:'PS4',ownership:'Digital'},{platform:'Switch',ownership:'Physical'}]}),game({id:'pc',title:'PC',platform:'Steam'})];
 assert.deepEqual(filterGames(games,{platform:['PS4','Switch']}).map(g=>g.id),['m','p','s']);
 assert.deepEqual(filterGames(games,{platform:['PS4','Switch'],access:'plus',status:'Backlog'}).map(g=>g.id),['p']);
 assert.equal(filterGames(games,{platform:[]}).length,4);
});
test('Release year sorts both ways with unknowns last and validates input',()=>{
 const games=[game({id:'a',title:'A unknown'}),game({id:'b',title:'B',releaseYear:2001}),game({id:'c',title:'C',releaseYear:2025})];
 assert.deepEqual(filterGames(games,{sort:'release'}).map(g=>g.id),['b','c','a']);assert.deepEqual(filterGames(games,{sort:'release-desc'}).map(g=>g.id),['c','b','a']);assert.equal(game({releaseYear:0}).releaseYear,null);assert.equal(game({releaseYear:2001.5}).releaseYear,null);
});
