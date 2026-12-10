#!/usr/bin/env python3
import pathlib, shutil, sys
root=pathlib.Path(sys.argv[1]); deployment=pathlib.Path(__file__).resolve().parent; web=root/'web'
shutil.copyfile(deployment/'tirth-general.js',web/'tirth-general.js')
def patch(file, replacements):
    p=web/file;s=p.read_text()
    for a,b in replacements:
        if a not in s: raise RuntimeError(f"Missing patch anchor {file}: {a[:80]}")
        s=s.replace(a,b)
    p.write_text(s)
patch('index.html',[('<script src="app.js"></script>','<script src="tirth-general.js"></script><script src="app.js"></script>')])
p=web/'app.js';s=p.read_text()
old_start=s.index('async function ask(q){')
old_end=s.index('\n',old_start)
replacement="""let tirthBusy=false;
async function ask(q){
 q=q.trim();if(!q||tirthBusy)return;tirthBusy=true;
 const last=[...S.chat].reverse().find(x=>x.role==='bot');
 try{
  let reply=await TirthGeneral.answer(q,S.lang,last);
  if(!reply){
   const name=TirthGeneral.entity(q);
   const exact=[...C.map.values()].some(r=>[r.name.en,r.name.gu,...(r.aliases||[])].some(a=>typeof a==='string'&&TirthGeneral.normalize(a)===name));
   if(exact||TirthGeneral.isCooking(q,context,last)){
    const matched=await Knowledge.search(q,12);mergeKnowledge(matched);
    reply=C.answer(q,S.lang,last?.recipeId||null,S.servings,getDay(today()));
    reply.category='cooking';
   }else reply=TirthGeneral.unknown(q,S.lang);
  }
  context=reply.recipeId||null;S.chat.push({role:'user',text:q},{role:'bot',...reply});
  S.chat=S.chat.slice(-200);chatInput='';render();$('question')?.focus();
 }catch(err){console.error(err);S.chat.push({role:'user',text:q},{role:'bot',...TirthGeneral.unknown(q,S.lang)});render()}
 finally{tirthBusy=false}
}"""
s=s[:old_start]+replacement+s[old_end:]
dollar=chr(36)+'{'
pairs=[
("Ask a cooking question — works offline.","Ask about cooking, maths, science or general knowledge — offline."),
("રસોઈ વિશે પૂછો — ઇન્ટરનેટ વગર.","રસોઈ, ગણિત, વિજ્ઞાન અને સામાન્ય જ્ઞાન વિશે પૂછો."),
("Search-based assistant · no API · not a generative model","General knowledge · calculator · cooking · offline retrieval"),
("શોધ આધારિત સહાયક · API વગર","સામાન્ય જ્ઞાન · ગણિત · રસોઈ · ઑફલાઇન શોધ"),
("Hello! Ask me about your menu, ingredients or recipes.","Hello! Ask me a general knowledge, science, maths, technology or cooking question."),
("નમસ્તે! મેનુ, સામગ્રી અથવા વાનગી વિશે પૂછો.","નમસ્તે! સામાન્ય જ્ઞાન, વિજ્ઞાન, ગણિત, ટેકનોલોજી કે રસોઈ વિશે પૂછો."),
("Type your cooking question…","Ask TIRTH anything specific…"),
("રસોઈનો પ્રશ્ન લખો…","TIRTH ને પ્રશ્ન પૂછો…"),
("tr('Potato curry ingredients','બટાકાનું શાક સામગ્રી'),tr('How to make khichdi?','મગની ખીચડી કેવી રીતે બનાવવી?')","tr('What is AI?','એઆઈ શું છે?'),tr('25% of 800','25% of 800')"),
("Chef Dency V1.0 development","Chef Dency V1.1 development"),
(" <p class=\"muted\" style=\"margin-top:10px\">Chef Dency V1.1 development"," <p class=\"muted\" style=\"margin-top:10px\">Chef Dency V1.1 development")
]
# The settings card has no space before its paragraph; append the new button by its exact anchor.
pairs=pairs[:-1]
anchor='<p class="muted" style="margin-top:10px">Chef Dency V1.1 development'
pairs.append((anchor,dollar+"btn(tr('Save general knowledge offline','સામાન્ય જ્ઞાન ઑફલાઇન રાખો'),'cache-general','secondary')}"+anchor))
for a,b in pairs:
    if a not in s:raise RuntimeError("Missing app patch: "+a)
    s=s.replace(a,b)
s=s.replace("else if(cmd==='cache-library')","""else if(cmd==='cache-general'){
 const m=await TirthGeneral.manifest();if(!m){message(tr('The full general knowledge pack is not available in this build.','આ બિલ્ડમાં સંપૂર્ણ જ્ઞાન પેક નથી.'));return}
 if(window.ChefNative){message(tr('General knowledge is included in this APK.','APK માં સામાન્ય જ્ઞાન સામેલ છે.'));return}
 if(!confirm(tr('Download the full English knowledge pack? This may require substantial storage and internet data.','સંપૂર્ણ અંગ્રેજી જ્ઞાન પેક ડાઉનલોડ કરવો? વધુ સ્ટોરેજ અને ઇન્ટરનેટ ડેટા જરૂરી હોઈ શકે છે.')))return;
 const reg=await navigator.serviceWorker?.ready;if(!reg?.active){message('Offline caching unavailable');return}reg.active.postMessage('cache-general');message(tr('Keep this page open during the offline download.','ઑફલાઇન ડાઉનલોડ દરમિયાન પેજ ખુલ્લું રાખો.'));return
 }else if(cmd==='cache-library')""")
s+="\nif('serviceWorker' in navigator)navigator.serviceWorker.addEventListener('message',e=>{if(e.data?.type==='general-progress'&&e.data.done===e.data.total)message(tr('General knowledge saved for offline use.','સામાન્ય જ્ઞાન ઑફલાઇન તૈયાર છે.'));if(e.data?.type==='general-error')message(tr('General knowledge download incomplete; retry when storage and internet are available.','જ્ઞાન પેક અધૂરો છે. ફરી પ્રયાસ કરો.'))});\n"
p.write_text(s)
patch('sw.js',[
("chef-dency-advanced-v1-20261210","chef-dency-v11-general-20261210"),
("'knowledge.js','vault.js'","'knowledge.js','tirth-general.js','vault.js'"),
("u.pathname.includes('/data/library/')","(u.pathname.includes('/data/library/')||u.pathname.includes('/data/tirth/'))")
])
with (web/'sw.js').open('a') as f:f.write("""
self.addEventListener('message',e=>{if(e.data!=='cache-general')return;e.waitUntil((async()=>{try{const c=await caches.open(CACHE),mr=await fetch('data/tirth/manifest.json');if(!mr.ok)throw Error('Pack not available');const m=await mr.clone().json();await c.put('data/tirth/manifest.json',mr);if(m.shards!==1024)throw Error('Invalid manifest');for(let i=0;i<m.shards;i++){const u='data/tirth/'+String(i).padStart(4,'0')+'.json';if(!await c.match(u)){const r=await fetch(u);if(!r.ok)throw Error(u);await c.put(u,r)}if(i%32===0||i===m.shards-1)e.source?.postMessage({type:'general-progress',done:i+1,total:m.shards})}}catch{e.source?.postMessage({type:'general-error'})}})())});
""")
gradle=root/'android/app/build.gradle';s=gradle.read_text().replace("versionCode 1; versionName '1.0-dev'","versionCode 2; versionName '1.1-dev'");gradle.write_text(s)
print("TIRTH V1.1 integration complete; original logo, theme, approved dishes and cloud settings untouched.")
