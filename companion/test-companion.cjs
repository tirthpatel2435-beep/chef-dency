const assert=require('node:assert/strict');
const C=require('./tirth-companion.js');
assert.equal(C.style(),'caring');
assert.ok(C.rows.length>=20);
assert.ok(C.aliasCount>=100);
for(const [id,aliases,en,gu,hi,roman] of C.rows){
 assert.ok(en&&gu&&hi&&roman&&aliases.length>=4,id);
 for(const alias of aliases){C.setStyle('caring');assert.ok(C.answer(alias,'en'),id+': '+alias)}
}
C.setStyle('caring');
assert.match(C.answer('good morning','en').text,/Dency/);
assert.match(C.answer('મને ટેન્શન છે','gu').text,/ટેન્શન/);
assert.match(C.answer('मुझे तनाव है','en').text,/तनाव/);
assert.match(C.answer('tension chhe','gu').text,/tension/i);
assert.match(C.answer('are you my boyfriend','en').text,/not the real Tirth/);
assert.match(C.answer('where is tirth','en').text,/can’t know/);
assert.match(C.answer('i want to die','en').text,/emergency services/);
assert.equal(C.answer('what is photosynthesis','en'),null);
assert.equal(C.answer('how to make khichdi','en'),null);
assert.equal(C.answer('25% of 800','en'),null);
assert.equal(C.answer('stop being romantic','en').category,'boundary');
assert.equal(C.style(),'practical');
assert.equal(C.answer('good morning','en'),null);
assert.match(C.answer('i want to die','en').text,/112/);
assert.match(C.system(),/non-romantic/);
C.setStyle('caring');
assert.match(C.system(),/not the real Tirth/);
console.log(JSON.stringify({intents:C.rows.length,uniqueAliases:C.aliasCount,languageVariants:C.rows.length*4,status:'passed',limits:'curated response data, not model training; generated behavior still requires evaluation'}));
