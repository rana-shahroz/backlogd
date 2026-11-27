// Optional sync. Keys here are browser-public; SQL RLS protects each owner's data.
let session=null,config=null;
export function configure(url,key){
 const u=new URL(url);if(u.protocol!=='https:'||!u.hostname.endsWith('.supabase.co')||u.pathname!=='/')throw Error('Use your https://PROJECT.supabase.co URL.');
 if(key.startsWith('sb_secret_'))throw Error('Use a publishable or anon key, never a secret key.');
 if(key.split('.').length===3){try{const claims=JSON.parse(atob(key.split('.')[1].replace(/-/g,'+').replace(/_/g,'/')));if(claims.role!=='anon')throw Error('Only an anon key is allowed.');}catch(e){throw Error('Invalid public anon key. Use the publishable key instead.');}}
 config={url:u.origin,key};session=null;
}
async function request(path,options={},auth=true){
 if(!config)throw Error('Connect a Supabase project first.');
 if(auth&&!session)throw Error('Sign in first.');
 if(auth&&Date.now()>session.expiresAt-60000){const r=await request('/auth/v1/token?grant_type=refresh_token',{method:'POST',body:JSON.stringify({refresh_token:session.refresh_token})},false);setSession(r);}
 const response=await fetch(config.url+path,{...options,headers:{apikey:config.key,'Content-Type':'application/json',...(auth?{Authorization:`Bearer ${session.access_token}`} : {}),...options.headers}});
 const data=await response.json().catch(()=>null);if(!response.ok)throw Error(data?.msg||data?.message||data?.error_description||`Cloud request failed (${response.status}).`);return data;
}
function setSession(r){session={...r,expiresAt:Date.now()+r.expires_in*1000};}
export async function signIn(email,password){setSession(await request('/auth/v1/token?grant_type=password',{method:'POST',body:JSON.stringify({email,password})},false));return session.user.id;}
export async function pull(){const rows=await request('/rest/v1/backlog_libraries?select=revision,payload');return rows[0]??null;}
export async function push(payload,revision){return request('/rest/v1/rpc/save_backlog',{method:'POST',body:JSON.stringify({new_payload:payload,expected_revision:revision})});}
export async function signOut(){try{if(session)await request('/auth/v1/logout',{method:'POST'});}finally{session=null;}}
