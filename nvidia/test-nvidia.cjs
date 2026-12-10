const assert=require('node:assert/strict');
const N=require('./tirth-nvidia.js');
(async()=>{
 assert.equal(N.status().provider,'nvidia');assert.equal(N.status().ready,false);
 assert.throws(()=>N.connect('bad',true));N.connect('nvapi-'+ 'x'.repeat(32),false);assert.equal(N.status().ready,false);
 N.setAuth(async()=>({url:'https://hztpkqiqndssxhvepuvj.supabase.co',publishable:'sb_publishable_test',token:'a'.repeat(64)}));
 N.connect('nvapi-'+ 'x'.repeat(32),true);assert.equal(N.status().ready,true);
 const messages=[{role:'system',content:'TIRTH'},{role:'user',content:'Hello'}];
 let calls=0;const fetcher=async(url,opts)=>{calls++;assert.equal(url,'https://hztpkqiqndssxhvepuvj.supabase.co/functions/v1/tirth-nvidia');assert.equal(opts.headers['x-chef-key'],'a'.repeat(64));let data=JSON.parse(opts.body);assert.equal(data.key,'nvapi-'+ 'x'.repeat(32));assert.deepEqual(data.messages,messages);assert.equal(data.model,undefined);return{ok:true,json:async()=>({choices:[{message:{content:'Hello'}}]})}};
 assert.equal(await N.answer(messages,fetcher),'Hello');
 for(let i=1;i<30;i++)await N.answer(messages,fetcher);
 assert.equal(calls,30);assert.equal(N.status().remaining,0);assert.equal(N.status().ready,false);await assert.rejects(N.answer(messages,fetcher));assert.equal(calls,30);
 N.connect('nvapi-'+ 'x'.repeat(32),true);
 await assert.rejects(N.answer(messages,async()=>({ok:false,status:429})));assert.equal(N.status().ready,false);
 N.connect('nvapi-'+ 'x'.repeat(32),true);await assert.rejects(N.answer(messages,async()=>({ok:false,status:402})));assert.equal(N.status().ready,false);
 N.select('openrouter');assert.equal(N.status().provider,'openrouter');N.disconnect();assert.equal(N.status().ready,false);
 console.log('PASS: NVIDIA session consent, fixed endpoint, private token forwarding, 30-request cap, quota stop and provider switch (mocked inference).');
})().catch(e=>{console.error(e);process.exit(1)});
