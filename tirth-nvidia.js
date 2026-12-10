(function(root){
'use strict';
const model='nvidia/nemotron-3.5-lightning-30b-a3b';
let provider='nvidia', key='', consent=false, attempts=0, deriveAuth=null;
const MAX=30;
function select(v){if(!['nvidia','openrouter'].includes(v))throw Error('Invalid provider');provider=v}
function setAuth(fn){deriveAuth=typeof fn==='function'?fn:null}
function connect(v,allowed){const k=String(v||'').trim();if(!allowed||!k){disconnect();return}if(!/^nvapi-[A-Za-z0-9_-]{16,200}$/.test(k))throw Error('Enter a valid NVIDIA developer API key');key=k;consent=true;attempts=0}
function disconnect(){key='';consent=false;attempts=0}
function status(){return {provider,ready:!!key&&consent&&!!deriveAuth&&attempts<MAX,remaining:Math.max(0,MAX-attempts)}}
async function answer(messages,fetcher=fetch){
 if(!status().ready)throw Error('NVIDIA not configured or session limit reached');
 const auth=await deriveAuth();
 if(!auth||!/^https:\/\/hztpkqiqndssxhvepuvj\.supabase\.co$/.test(auth.url)||!/^sb_publishable_/.test(auth.publishable)||!/^[0-9a-f]{64}$/.test(auth.token))throw Error('Connect the private app first');
 attempts++;
 const r=await fetcher(auth.url+'/functions/v1/tirth-nvidia',{method:'POST',redirect:'error',signal:AbortSignal.timeout(35000),headers:{'Content-Type':'application/json',apikey:auth.publishable,'x-chef-key':auth.token},body:JSON.stringify({key,messages})});
 if(!r.ok){if([401,402,403,429].includes(r.status)){key='';consent=false}throw Error('NVIDIA free prototype unavailable ('+r.status+')')}
 const d=await r.json();let content=d?.choices?.[0]?.message?.content;
 if(typeof content!=='string'||!content.trim())throw Error('No NVIDIA answer');
 return content;
}
root.TirthNvidia={model,select,setAuth,connect,disconnect,status,answer};
if(typeof module!=='undefined')module.exports=root.TirthNvidia;
})(globalThis);