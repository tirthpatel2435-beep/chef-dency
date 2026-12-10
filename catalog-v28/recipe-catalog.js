(function(root){
'use strict';
const norm=s=>String(s??'').normalize('NFKC').toLowerCase().replace(/[\p{P}\p{S}]+/gu,' ').replace(/\s+/g,' ').trim();
const alias={bataka:'potato',batata:'potato',bateta:'potato',aloo:'potato',aalu:'potato',bhinda:'okra',bhindi:'okra',dudhi:'bottle gourd',lauki:'bottle gourd',mag:'moong',mug:'moong',rotli:'roti',bhat:'rice',shak:'curry',shaak:'curry',khichadi:'khichdi',khichri:'khichdi',chole:'chickpea',chana:'chickpea',dungli:'onion',kobi:'cabbage',vatana:'peas',vatana:'peas',paneer:'paneer',dhokli:'dhokli',sabji:'sabzi'};
const tokens=s=>norm(s).split(' ').filter(Boolean);
const uniq=a=>[...new Set(a)];
function dist(a,b,max=2){
 const x=Array.from(a),y=Array.from(b);if(Math.abs(x.length-y.length)>max)return max+1;
 let prev2=null,prev=Array.from({length:y.length+1},(_,i)=>i);
 for(let i=1;i<=x.length;i++){let cur=[i];for(let j=1;j<=y.length;j++){
  cur[j]=Math.min(prev[j]+1,cur[j-1]+1,prev[j-1]+(x[i-1]!==y[j-1]?1:0));
  if(i>1&&j>1&&x[i-1]===y[j-2]&&x[i-2]===y[j-1])cur[j]=Math.min(cur[j],prev2[j-2]+1);
 }prev2=prev;prev=cur}return prev[y.length]
}
let rows=[],dict=[],lastKey='',lastResult=null;
function init(items){
 const seen=new Set();rows=items.map(r=>{if(!r?.id||seen.has(r.id))throw Error('Duplicate or invalid recipe index');seen.add(r.id);
 const phrases=[r.name.en,r.name.gu,...(r.aliases||[])].filter(x=>typeof x==='string').map(norm).filter(Boolean);
 return {...r,phrases,words:uniq(phrases.flatMap(tokens))};
 });
 dict=uniq(rows.flatMap(r=>r.words));lastKey='';lastResult=null;
 return rows.length;
}
function options(word){
 const terms=[word,...tokens(alias[word]||'')],out=new Map();
 for(const t of terms){out.set(t,10);if(t!==word)out.set(t,9);}
 for(const d of dict){if(terms.some(t=>d.startsWith(t))){out.set(d,Math.max(out.get(d)||0,7));continue}
  if(word.length>=3){const max=word.length>=6?2:1;const n=dist(word,d,max);if(n<=max)out.set(d,Math.max(out.get(d)||0,4-n));}
 }
 return out;
}
function search(q,approved=false){
 const raw=norm(q),key=(approved?'M:':'A:')+raw;if(lastKey===key&&lastResult)return lastResult;
 const pool=approved?rows.filter(x=>x.approved_menu):rows;
 if(!raw){lastKey=key;return lastResult={items:pool,correction:'',total:pool.length};}
 const ts=tokens(raw).slice(0,12),opts=ts.map(options);
 let scored=[];
 for(const r of pool){
  let score=0,matched=0;
  for(const opt of opts){let best=0;for(const w of r.words)best=Math.max(best,opt.get(w)||0);if(best){score+=best;matched++;}}
  if(matched!==ts.length)continue;
  if(r.phrases.some(p=>p===raw))score+=100;
  else if(r.phrases.some(p=>p.startsWith(raw)))score+=36;
  else if(r.phrases.some(p=>p.includes(raw)))score+=18;
  if(r.approved_menu)score+=2;
  scored.push({r,score});
 }
 scored.sort((a,b)=>b.score-a.score||a.r.name.en.length-b.r.name.en.length||a.r.id.localeCompare(b.r.id));
 // Offer typo corrections, never overwrite typed input. Do not treat valid prefixes as typos.
 const corrected=ts.map(t=>{if(alias[t]||dict.includes(t)||dict.some(w=>w.startsWith(t))||t.length<3)return t;let best=t,bd=3;for(const w of dict){let d=dist(t,w,t.length>=6?2:1);if(d<bd&&d<=(t.length>=6?2:1)){best=w;bd=d}}return best}).join(' ');
 lastKey=key;return lastResult={items:scored.map(x=>x.r),total:scored.length,correction:corrected!==raw&&scored.length?corrected:''};
}
function page(q,approved=false,n=0,size=40){const result=search(q,approved);size=Math.max(1,Math.min(100,Number(size)||40));const pages=Math.max(1,Math.ceil(result.total/size));n=Math.max(0,Math.min(pages-1,Number(n)||0));return {...result,items:result.items.slice(n*size,(n+1)*size),page:n,pages,size};}
root.RecipeCatalog={init,search,page,norm,dist};if(typeof module!=='undefined')module.exports=root.RecipeCatalog;
})(globalThis);