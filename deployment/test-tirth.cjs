'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const web=path.resolve(process.argv[2]||'source/web');
const T=require(path.join(web,'tirth-general.js'));
const manifestPath=path.join(web,'data/tirth/manifest.json');
const available=fs.existsSync(manifestPath);
const fixture={version:1,records:1,shards:1024};
const sample=['zebrafish','Zebrafish','Species of freshwater fish','Q169444'];
global.fetch=async p=>{let file=path.join(web,p);if(available&&fs.existsSync(file))return {ok:true,json:async()=>JSON.parse(fs.readFileSync(file,'utf8'))};if(!available&&p.endsWith('manifest.json'))return{ok:true,json:async()=>fixture};if(!available&&p.endsWith(String(T.hash(sample[0])).padStart(4,'0')+'.json'))return{ok:true,json:async()=>[sample]};return{ok:false}};
(async()=>{
 assert.ok(T.seeds.length>=40);
 const a=await T.answer('What is AI?','en');assert.match(a.text,/Artificial intelligence/);
 assert.match((await T.answer('ભારતની રાજધાની શું છે','gu')).text,/નવી દિલ્હી/);
 assert.match((await T.answer('gujarat ni rajdhani shu che','gu')).text,/ગાંધીનગર/);
 assert.equal(T.math('2+3*4'),14);
 assert.equal(T.math('(2+3)*4'),20);
 assert.equal(T.math('25% of 800'),200);
 assert.equal(T.math('1/0'),null);
 assert.equal(T.math('1+alert(1)'),null);
 assert.equal(T.convert('5 km to m'),'5 km = 5000 m');
 assert.equal(T.convert('5 kg to m'),null);
 assert.equal(T.isCooking('how to make khichdi'),true);
 assert.equal(T.isCooking('what is a database'),false);
 assert.equal(T.isCooking('what is gravity','M01',{recipeId:'M01'}),false);
 assert.equal((await T.answer('what is gravity','en',{recipeId:'M01'})).category,'science');
 assert.equal((await T.answer('latest news today','en')).category,'live');
 assert.equal((await T.answer('unavailable nonsense xyzqabc','en')),null);
 assert.match(T.unknown('unavailable nonsense xyzqabc','en').text,/not find a reliable/);
 if(available){
  const m=JSON.parse(fs.readFileSync(manifestPath,'utf8'));assert.equal(m.records,1000000);assert.equal(m.shards,1024);
  const ids=new Set(),keys=new Set();let count=0,first=null;
  for(let i=0;i<m.shards;i++){
   const rows=JSON.parse(fs.readFileSync(path.join(web,'data/tirth',String(i).padStart(4,'0')+'.json'),'utf8'));
   for(const r of rows){assert.equal(r.length,4);assert.equal(T.hash(r[0]),i);assert.ok(!ids.has(r[3]));assert.ok(!keys.has(r[0]));ids.add(r[3]);keys.add(r[0]);count++;if(!first&&r[0].length>5&&!/^(how|why|where|when|which)\b/.test(r[0])&&!/\b(born|died|capital of|population of|age of)\b/.test(r[0]))first=r}
  }
  assert.equal(count,1000000);
  assert.ok(first);
  const found=await T.answer('tell me about '+first[0],'en');assert.ok(found&&found.text.includes(first[2]));
  console.log('Full pack integrity: '+count+' unique English definition Q&A, all hashes checked.');
 }else{assert.match((await T.answer('what is zebrafish','en')).text,/Species of freshwater fish/);console.log('Starter test fixture: exact fact lookup passed (full corpus not installed).')}
 console.log('TIRTH seed, Gujarati/Roman Gujarati, calculation, conversion, cooking separation and safe fallback tests passed.');
})().catch(e=>{console.error(e);process.exit(1)});
