#!/usr/bin/env python3
import pathlib,sys,shutil
root=pathlib.Path(sys.argv[1]);web=root/'web';here=pathlib.Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s:raise RuntimeError('Missing catalog anchor: '+a[:100])
    return s.replace(a,b,1)
shutil.copy2(here/'recipe-catalog.js',web/'recipe-catalog.js')
p=web/'knowledge.js';s=p.read_text()
s=rep(s,'return general}', 'RecipeCatalog.init(index);return general}')
p.write_text(s)
p=web/'app.js';s=p.read_text()
start=s.index('function recipes(){');end=s.index('\nfunction detail(){',start)
s=s[:start]+(here/'catalog-ui.js').read_text()+s[end:]
s=rep(s,"else if(cmd==='filter'){filter=x;query='';if(x==='all')mergeKnowledge(await Knowledge.records(Knowledge.rank('potato').slice(0,30).map(r=>r.id)))}","else if(cmd==='filter'){filter=x==='all'?'all':'approved';query='';recipePage=0;clearTimeout(recipeSearchTimer)}")
s=rep(s,"let [cmd,x,y,z]=a.split(':');","""let [cmd,x,y,z]=a.split(':');
 if(cmd==='catalog-page'){recipePage+=Number(x)||0;updateCatalog();$('catalog-results')?.scrollIntoView({block:'start'});return}
 if(cmd==='catalog-clear'){query='';recipePage=0;clearTimeout(recipeSearchTimer);if($('recipe-search'))$('recipe-search').value='';updateCatalog();$('recipe-search')?.focus();return}
 if(cmd==='catalog-correct'){const r=RecipeCatalog.search(query,filter==='approved');if(r.correction){query=r.correction;recipePage=0;if($('recipe-search'))$('recipe-search').value=query;updateCatalog();$('recipe-search')?.focus()}return}
""")
s=rep(s,"if(e.target.id==='question')chatInput=e.target.value","if(e.target.id==='question')chatInput=e.target.value;else if(e.target.id==='recipe-search'){query=e.target.value.slice(0,100);recipePage=0;clearTimeout(recipeSearchTimer);if(!e.isComposing)recipeSearchTimer=setTimeout(updateCatalog,130)}")
s=rep(s,"document.addEventListener('input',","document.addEventListener('compositionend',e=>{if(e.target.id==='recipe-search'){query=e.target.value.slice(0,100);recipePage=0;clearTimeout(recipeSearchTimer);updateCatalog()}});document.addEventListener('input',")
s=rep(s,"query=String(new FormData(e.target).get('q'));mergeKnowledge(await Knowledge.search(query,60));render()","query=String(new FormData(e.target).get('q')).slice(0,100);recipePage=0;clearTimeout(recipeSearchTimer);updateCatalog()")
# Ensure a record loaded from any index page remains in the detail view.
s=rep(s,"if(!C.map.has(x))mergeKnowledge(await Knowledge.records([x]));recipeId=x;screen='detail'","if(!C.map.has(x))mergeKnowledge(await Knowledge.records([x]));if(!C.map.has(x))throw Error('Recipe record unavailable offline; cache the full library or connect to internet.');recipeId=x;screen='detail'")
s=s.replace('V2.7 ·','V2.8 ·').replace('Chef Dency V2.7','Chef Dency V2.8').replace("url.searchParams.set('v','27')","url.searchParams.set('v','28')")
p.write_text(s)
p=web/'style.css';p.write_text(p.read_text()+'\n'+(here/'catalog.css').read_text())
p=web/'index.html';s=p.read_text().replace('?v=27','?v=28').replace('content="2.7"','content="2.8"')
s=rep(s,'<script src="knowledge.js"></script>','<script src="recipe-catalog.js?v=28"></script><script src="knowledge.js?v=28"></script>');p.write_text(s)
p=web/'sw.js';s=p.read_text().replace('?v=27','?v=28').replace('chef-dency-v27-ravi-20261210','chef-dency-v28-catalog-20261210')
s=rep(s,"'knowledge.js'","'recipe-catalog.js?v=28','knowledge.js?v=28'");p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=rep(s,"versionCode 10; versionName '2.7-dev'","versionCode 11; versionName '2.8-dev'");p.write_text(s)
print('V2.8 catalog: full indexed library, lazy detail records, instant suggestions and explicit typo correction.')
