import test from 'node:test';import assert from 'node:assert/strict';
import * as sync from '../sync.mjs';
test('Cloud client authentication, owner snapshot load, revision write, conflict propagation and sign out',async()=>{
 const orig=globalThis.fetch;const requests=[];let conflict=false;
 globalThis.fetch=async(url,opts)=>{requests.push({url,opts});let body={};let status=200;
  if(url.includes('/token?'))body={access_token:'test-access',refresh_token:'test-refresh',expires_in:3600,user:{id:'user1'}};
  else if(url.includes('/rest/v1/backlog_libraries'))body=[{revision:2,payload:{version:1,games:[]}}];
  else if(url.includes('/rpc/')){if(conflict){body={message:'Cloud library changed.'};status=400;}else body={revision:3};}
  return new Response(JSON.stringify(body),{status});
 };
 try{
  assert.throws(()=>sync.configure('http://x.supabase.co','public'));assert.throws(()=>sync.configure('https://x.supabase.co','sb_secret_wrong'));
  sync.configure('https://x.supabase.co','sb_publishable_test');assert.equal(await sync.signIn('test@example.com','password'),'user1');
  assert.equal((await sync.pull()).revision,2);assert.equal((await sync.push({version:1,games:[]},2)).revision,3);
  const save=requests.find(r=>r.url.includes('/rpc/'));assert.equal(JSON.parse(save.opts.body).expected_revision,2);assert.equal(save.opts.headers.Authorization,'Bearer test-access');
  conflict=true;await assert.rejects(()=>sync.push({version:1,games:[]},2),/Cloud library changed/);
  await sync.signOut();await assert.rejects(()=>sync.pull(),/Sign in first/);
 }finally{globalThis.fetch=orig;}
});
