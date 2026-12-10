const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=process.argv[2];const C=require(path.resolve(root,'recipe-catalog.js'));
const a=JSON.parse(fs.readFileSync(path.join(root,'data/knowledge-index.json'),'utf8'));
assert.equal(C.init(a),5802);assert.equal(C.search('',true).total,34);assert.equal(C.search('').total,5802);
const ids=new Set();
for(let p=0;p<146;p++){const r=C.page('',false,p,40);for(const v of r.items){assert.ok(!ids.has(v.id));ids.add(v.id)}}
assert.equal(ids.size,5802);assert.equal(C.page('',false,145,40).items.length,2);
for(const q of ['p','pa','potato','potto','aloo','bataka','bhindi','paneer','shahi pa','મગ','બટાકા','ભીંડા','dudhi','khichadi']){const r=C.search(q);assert.ok(r.total>0,q)}
assert.equal(C.search('Shahi paneer').items[0].id,'M29');
assert.equal(C.search('પાણીપૂરી').items[0].id,'M27');
assert.equal(C.search('potto').correction,'potato');
assert.equal(C.search('pot').correction,'');
assert.equal(C.search('a completely nonexistent qzqz dish').total,0);
assert.ok(C.search('potato',true).items.every(x=>x.approved_menu));
const byFile=new Map();for(const r of a){if(!byFile.has(r.file))byFile.set(r.file,[]);byFile.get(r.file).push(r.id)}
for(const [file,expected] of byFile){const actual=new Set(JSON.parse(fs.readFileSync(path.join(root,'data/library',file),'utf8')).recipes.map(x=>x.id));for(const id of expected)assert.ok(actual.has(id),id)}
console.log('PASS: all 5,802 index records browseable and present in '+byFile.size+' shards; prefix, multiword, typo correction, Gujarati/Roman Gujarati, approved-only filter and pagination verified.');
