import { mkdir, copyFile, readFile, rm } from 'node:fs/promises';
await rm('dist', {recursive:true, force:true});
await mkdir('dist');
for (const f of ['index.html','style.css','app.mjs','model.mjs','sync.mjs','seed.json']) await copyFile(f,`dist/${f}`);
const seed=JSON.parse(await readFile('seed.json','utf8'));
const assets=new Set(['./assets/hero.jpg','./assets/icon.svg',...seed.games.map(g=>g.cover),...Object.values(seed.collectionArtwork||{}).map(a=>a.cover)]);
for(const asset of assets){if(!asset?.startsWith('./assets/'))continue;const target=`dist/${asset}`;await mkdir(target.slice(0,target.lastIndexOf('/')),{recursive:true});await copyFile(asset,target);}
await copyFile('.nojekyll','dist/.nojekyll');
console.log('Built static site in dist/');

await mkdir('dist/exports',{recursive:true});
for(const f of ['playstation-steam.zip','playstation-steam/playstation-games.csv'])await copyFile(`exports/${f}`,`dist/exports/${f.split('/').pop()}`);
