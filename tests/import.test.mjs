import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync,existsSync} from 'node:fs';
import {normalizeLibrary,normalizeGame,mergeCurated,filterGames} from '../model.mjs';
const raw=JSON.parse(readFileSync(new URL('../seed.json',import.meta.url)));const lib=normalizeLibrary(raw);
test('Reviewed import has complete artwork, provenance, unique ids and no invented ratings',()=>{
 assert.equal(lib.games.length,880);assert.equal(new Set(lib.games.map(g=>g.id)).size,880);
 for(const g of lib.games){assert.equal(g.sample,false);assert.ok(g.sources.length,g.title);assert.equal(g.rating,null,g.title);assert.ok(g.cover,g.title);assert.ok(existsSync(new URL('../'+g.cover,import.meta.url)),g.title);}
 assert.equal(lib.games.filter(g=>g.status==='Finished').length,37);assert.equal(lib.games.filter(g=>g.status==='Backlog').length,843);
});
test('Trial explicitly playable, FF16 demo excluded and Life is Strange codes retained',()=>{
 const trial=lib.games.find(g=>g.title==='FINAL FANTASY XIV Online Free Trial');assert.equal(trial.copies[0].ownership,'Free trial');assert.ok(!lib.games.some(g=>g.title==='FINAL FANTASY XVI DEMO'));
 assert.equal(lib.games.flatMap(g=>g.copies).filter(c=>c.ownership==='Bundle code (unredeemed)').length,3);
 assert.ok(lib.games.find(g=>g.title==='FINAL FANTASY XVI'));
});
test('PS Plus not confused with physical purchase or native platform',()=>{
 const m=lib.games.find(g=>g.title==='Metaphor: ReFantazio');assert.ok(m.copies.some(c=>c.platform==='PS5'&&c.ownership==='Physical'));assert.ok(m.copies.some(c=>c.platform==='PS5'&&c.ownership==='Digital'));
 const r=lib.games.find(g=>g.title==='Resident Evil 3 (2020)');assert.ok(r.copies.some(c=>c.platform==='PS4'));assert.ok(r.copies.some(c=>c.platform==='PS5'));
 assert.ok(filterGames(lib.games,{access:'physical'}).length>0);
});
test('Reviewed migration preserves personal work without keeping fictitious demo ownership',()=>{
 const seed=lib.games.find(g=>g.title==="Baldur's Gate 3");
 const old=normalizeGame({id:'demo-1086940',title:'Baldur’s Gate 3',appid:1086940,sample:true,rating:9,status:'Finished',notes:'mine',copies:[{platform:'Steam',ownership:'Digital'}],playthroughs:[{notes:'journal'}]});
 const merged=mergeCurated([old,normalizeGame({id:'demo-unused',title:'Unused sample',sample:true})],[seed]);
 assert.equal(merged.length,1);assert.equal(merged[0].rating,9);assert.equal(merged[0].status,'Finished');assert.equal(merged[0].playthroughs[0].notes,'journal');assert.ok(!merged[0].copies.some(c=>c.platform==='Steam'));assert.equal(merged[0].sample,false);
});
test('Current PS Plus catalog has dated primary provenance and visible ownership type',()=>{
 const plus=lib.games.filter(g=>g.copies.some(c=>c.ownership==='PS Plus catalog'));assert.equal(plus.length,619);
 for(const g of plus)for(const c of g.copies.filter(c=>c.ownership==='PS Plus catalog')){assert.equal(c.accessChecked,'2026-11-27');assert.match(c.source,/store.playstation.com/);}
 assert.ok(lib.games.filter(g=>g.metacritic!=null).length>=124);assert.ok(lib.games.filter(g=>g.releaseYear!=null).length>=800);
 assert.ok(Object.keys(raw.collectionArtwork).length>=40);
});
test('Presentation migration preserves personal records and only resets statuses once',async()=>{
 const {upgradePresentation}=await import('../model.mjs');
 const old=normalizeGame({id:'p',title:'Personal',status:'Playing',notes:'Keep',rating:9,cover:'https://example.com/custom.jpg',playthroughs:[{notes:'journal'}]});const source=normalizeGame({...old,cover:'./assets/covers/new.webp',status:'Backlog'});
 const reset=upgradePresentation([old],[source],true)[0];assert.equal(reset.status,'Backlog');assert.equal(reset.notes,'Keep');assert.equal(reset.rating,9);assert.equal(reset.playthroughs[0].notes,'journal');assert.equal(reset.cover,old.cover);
 assert.equal(upgradePresentation([{...old,status:'Completed 100%'}],[source],true)[0].status,'Completed 100%');assert.equal(upgradePresentation([old],[source],false)[0].status,'Playing');
 assert.equal(upgradePresentation([{...old,cover:'./assets/library/crop.jpg'}],[source],true)[0].cover,source.cover);
});
test('Re-read PS screenshots retain all 134 owned titles and both FC26 platforms',()=>{
 const screenshots=lib.games.filter(g=>g.copies.some(c=>c.source.startsWith('PlayStation screenshot')));assert.equal(screenshots.length,134);
 const copies=screenshots.flatMap(g=>g.copies.filter(c=>c.source.startsWith('PlayStation screenshot')));assert.equal(copies.length,182);assert.ok(copies.every(c=>c.ownership==='Digital'));
 const fc=lib.games.find(g=>g.title==='EA SPORTS FC 26');assert.deepEqual(fc.copies.filter(c=>c.source.startsWith('PlayStation screenshot')).map(c=>c.platform).sort(),['PS4','PS5']);
});
test('Ownership correction replaces old screenshot evidence but preserves progress, journal and other copies',async()=>{
 const {upgradePresentation}=await import('../model.mjs');const source=lib.games.find(g=>g.title==='EA SPORTS FC 26');
 const old=normalizeGame({...source,status:'Playing',rating:9,notes:'My notes',playthroughs:[{notes:'Journal'}],copies:[{platform:'PS5',ownership:'PS Plus (unverified)',source:'PlayStation screenshot 6, row 5 (2026-11-26)'},{platform:'PS5',ownership:'Borrowed',source:'Personal edit'}]});
 const updated=upgradePresentation([old],[source])[0];assert.equal(updated.status,'Playing');assert.equal(updated.rating,9);assert.equal(updated.notes,'My notes');assert.equal(updated.playthroughs[0].notes,'Journal');assert.ok(updated.copies.some(c=>c.ownership==='Borrowed'));assert.equal(updated.copies.filter(c=>c.ownership==='Digital').length,2);assert.ok(!updated.copies.some(c=>c.ownership==='PS Plus (unverified)'));
 assert.deepEqual(upgradePresentation([updated],[source])[0],updated);
});
test('Roman numeral titles do not merge DQ III with DQ I & II; exact IDs take priority',async()=>{
 const {upgradePresentation}=await import('../model.mjs');
 const third=normalizeGame({id:'dq3',title:'DRAGON QUEST III HD-2D Remake',notes:'third',platform:'Steam'});
 const pair=normalizeGame({id:'dq12',title:'DRAGON QUEST I & II HD-2D Remake',notes:'pair',platform:'PS5'});
 const merged=mergeCurated([third,pair],[third,pair]);assert.equal(merged[0].notes,'third');assert.equal(merged[1].notes,'pair');assert.equal(merged[0].copies.length,1);
 const updated=upgradePresentation([{...pair,cover:'./assets/covers/old.jpg'}],[{...third,cover:'./assets/covers/third.jpg'},{...pair,cover:'./assets/covers/pair.jpg'}]);assert.equal(updated[0].cover,'./assets/covers/pair.jpg');
});
