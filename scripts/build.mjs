import { mkdir, copyFile, cp, rm } from 'node:fs/promises';
await rm('dist', {recursive:true, force:true});
await mkdir('dist');
for (const f of ['index.html','style.css','app.mjs','model.mjs','sync.mjs','seed.json']) await copyFile(f,`dist/${f}`);
await cp('assets','dist/assets',{recursive:true});
await copyFile('.nojekyll','dist/.nojekyll');
console.log('Built static site in dist/');
