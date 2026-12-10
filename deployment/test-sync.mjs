import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {webcrypto} from 'node:crypto';
const root=process.argv[2]||'source/web';
const context=vm.createContext({window:{},crypto:webcrypto,TextEncoder,TextDecoder,Uint8Array,btoa,atob,fetch,structuredClone});
for(const f of ['cloud-config.js','cloud.js'])vm.runInContext(fs.readFileSync(root+'/'+f,'utf8'),context);
const cfg=context.window.CHEF_CLOUD_CONFIG, cloud=context.window.Cloud;
const secret=cloud.makeSecret(), other=cloud.makeSecret();
const d=await cloud.derive(secret), endpoint=cfg.url+'/rest/v1/chef_vault';
console.log('Synthetic test row id:',d.id);
for(const origin of ['https://tirthpatel2435-beep.github.io','https://appassets.androidplatform.net']){
 const res=await fetch(endpoint,{method:'OPTIONS',headers:{Origin:origin,'Access-Control-Request-Method':'PATCH','Access-Control-Request-Headers':'apikey,x-chef-key,content-type,prefer'}});
 const allow=(res.headers.get('access-control-allow-headers')||'').toLowerCase().split(',').map(x=>x.trim());
 assert.ok(res.ok,'CORS preflight status '+res.status);
 assert.ok(['*',origin].includes(res.headers.get('access-control-allow-origin')),'CORS origin not allowed');
 for(const h of ['apikey','x-chef-key','content-type','prefer'])assert.ok(allow.includes('*')||allow.includes(h),'CORS header not allowed: '+h);
 console.log('CORS passed for',origin);
}
const a={theme:{at:1,value:'light'},chat:{at:1,value:[{text:'synthetic connectivity test'}]}};
await cloud.exchange(cfg,secret,a);
const b=await cloud.exchange(cfg,secret,{theme:{at:2,value:'dark'},pantry:{at:2,value:['synthetic']}});
assert.equal(b.theme.value,'dark');
assert.equal(b.chat.value[0].text,a.chat.value[0].text);
const c=await cloud.exchange(cfg,secret,{});
assert.equal(c.pantry.value[0],'synthetic');
assert.equal(c.theme.value,'dark');
console.log('Two simulated clients: encrypted create/read/update and merge passed');
for(const token of [undefined,(await cloud.derive(other)).token]){
 const headers={apikey:cfg.publishable,...(token?{'x-chef-key':token}:{})};
 const res=await fetch(endpoint+'?id=eq.'+d.id+'&select=id,revision,payload',{headers});
 assert.ok(res.ok,'Isolation check HTTP '+res.status);
 assert.deepEqual(await res.json(),[]);
 const update=await fetch(endpoint+'?id=eq.'+d.id,{method:'PATCH',headers:{...headers,'Content-Type':'application/json',Prefer:'return=representation'},body:JSON.stringify({revision:99})});
 assert.ok(update.ok,'Isolation PATCH HTTP '+update.status);
 assert.deepEqual(await update.json(),[]);
}
console.log('Missing/wrong-token HTTP read and update isolation passed');
const raw=await fetch(endpoint+'?id=eq.'+d.id+'&select=payload',{headers:{apikey:cfg.publishable,'x-chef-key':d.token}});
assert.ok(raw.ok);
const rows=await raw.json();
assert.equal(rows.length,1);
assert.ok(rows[0].payload.iv&&rows[0].payload.data);
assert.ok(!JSON.stringify(rows).includes('synthetic connectivity test'));
console.log('Ciphertext-only payload verified');
