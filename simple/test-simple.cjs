const assert=require('node:assert/strict');
const fs=require('node:fs');
const R=require('./ravi.js');
let saved=null,requests=0;
global.CHEF_CLOUD_CONFIG={url:'https://hztpkqiqndssxhvepuvj.supabase.co',publishable:'sb_publishable_fake'};
global.Cloud={makeSecret:()=> 'b'.repeat(64),exchange:async(cfg,secret,state)=>{assert.deepEqual(state,{})},derive:async()=>({token:'a'.repeat(64)})};
global.Vault={loadAiCredential:async()=>saved,saveAiCredential:async(v)=>{saved=v}};
global.fetch=async(url,opts)=>{requests++;assert.equal(url,CHEF_CLOUD_CONFIG.url+'/functions/v1/tirth-nvidia');assert.equal(opts.headers['x-chef-key'],'a'.repeat(64));const b=JSON.parse(opts.body);assert.ok(b.key.startsWith('nvapi-'));return{ok:true,json:async()=>({choices:[{message:{content:'OK'}}]})}};
(async()=>{
 await R.init();assert.equal(R.state().configured,false);
 await assert.rejects(R.connect('nvapi-'+ 'x'.repeat(32),false));
 assert.equal(requests,0);
 await R.connect('nvapi-'+ 'x'.repeat(32),true);
 assert.ok(saved.key);assert.equal(R.state().ready,true);
 assert.equal(await R.answer('Hello'),'OK');
 assert.ok(R.prompt().includes('You are RAVI'));
 await assert.rejects(R.answer('nvapi-'+ 'x'.repeat(32)));assert.equal(requests,2);
 await R.init();assert.equal(R.state().ready,true);
 await R.clear();assert.equal(saved,null);assert.equal(R.state().configured,false);
 await assert.rejects(R.answer('Hello'));
 const ask=fs.readFileSync(__dirname+'/simple-ask.js','utf8');
 assert.ok(ask.includes("if(online&&!"));assert.ok(ask.includes("assistant:'RAVI'"));assert.ok(ask.includes("assistant:'TIRTH'"));
 console.log('PASS: RAVI one-time connection, encrypted storage adapter, relay enrollment, secret filtering, explicit mode routing and clear (mocked).')
})().catch(e=>{console.error(e);process.exit(1)});
