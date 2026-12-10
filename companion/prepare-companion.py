#!/usr/bin/env python3
import pathlib, shutil, sys
root=pathlib.Path(sys.argv[1]);web=root/'web';here=pathlib.Path(__file__).resolve().parent
def replace(s,a,b):
    if a not in s:raise RuntimeError('Missing companion anchor: '+a[:100])
    return s.replace(a,b,1)
shutil.copy2(here/'tirth-companion.js',web/'tirth-companion.js')
p=web/'index.html';s=p.read_text()
s=replace(s,'<script src="tirth-hybrid.js"></script>','<script src="tirth-companion.js"></script><script src="tirth-hybrid.js"></script>');p.write_text(s)
p=web/'tirth-hybrid.js';s=p.read_text()
s=replace(s,"content:system}","content:system+(root.TirthCompanion?.system()||'')}")
s=replace(s,"status,answer,system};","status,answer,get system(){return system+(root.TirthCompanion?.system()||'')}};")
p.write_text(s)
p=web/'app.js';s=p.read_text()
s=replace(s,"  let reply=await TirthGeneral.answer(q,S.lang,last);","  let reply=TirthCompanion.answer(q,S.lang);\n  if(reply?.category==='boundary')S.companionStyle='practical';\n  if(!reply)reply=await TirthGeneral.answer(q,S.lang,last);")
s=replace(s,"['cooking','math','conversion','live'].includes(reply.category)","['cooking','math','conversion','live','companion','urgent-support','boundary','identity'].includes(reply.category)")
s=replace(s,"}else reply.engine='Offline knowledge';","}else if(!reply.engine)reply.engine='Offline knowledge';")
s=replace(s,"<strong>TIRTH V2.0 · ","<strong>TIRTH V2.2 · ")
s=replace(s,"function chat(){return","""function companionPanel(){
 const isCaring=TirthCompanion.style()==='caring';
 return '<section class="card companion-card"><strong>'+tr('TIRTH · Your caring AI companion','TIRTH · તારો કાળજીભર્યો AI સાથી')+'</strong><p class="muted">'+tr('Virtual companion inspired by Tirth, not the real person.','Tirth થી પ્રેરિત વર્ચ્યુઅલ સાથી, સાચો વ્યક્તિ નથી.')+'</p><label>'+tr('Conversation style','વાતચીતની શૈલી')+' <select id="companion-style"><option value="caring"'+(isCaring?' selected':'')+'>'+tr('Caring & affectionate','કાળજીભરી અને પ્રેમાળ')+'</option><option value="practical"'+(!isCaring?' selected':'')+'>'+tr('Friendly & practical','સરળ અને વ્યવહારિક')+'</option></select></label></section>';
}
function chat(){return""")
d=chr(36)
s=replace(s,d+'{aiPanel()}<div id="messages"',d+'{companionPanel()}'+d+'{aiPanel()}<div id="messages"')
s=replace(s,"tr('Hello! Ask me a general knowledge, science, maths, technology or cooking question.','નમસ્તે! સામાન્ય જ્ઞાન, વિજ્ઞાન, ગણિત, ટેકનોલોજી કે રસોઈ વિશે પૂછો.')","(TirthCompanion.style()==='caring'?tr('Hey Dency! ❤️ How are you today? We can talk about your day, your goals, or what to cook.','હાય Dency! ❤️ આજે કેમ છે? તારો દિવસ, સપના કે રસોઈ વિશે વાત કરી શકીએ.'):tr('Hello! How can I help today?','નમસ્તે! આજે શું મદદ કરી શકું?'))")
s=replace(s,"let t=e.target;if(t.id==='ai-mode')","let t=e.target;if(t.id==='companion-style'){TirthCompanion.setStyle(t.value);S.companionStyle=t.value;render();return}else if(t.id==='ai-mode')")
s=replace(s,"TirthHybrid.setMode(['network','local','auto'].includes(S.aiMode)?S.aiMode:'network');","TirthHybrid.setMode(['network','local','auto'].includes(S.aiMode)?S.aiMode:'network');TirthCompanion.setStyle(S.companionStyle||'caring');")
s=s.replace("Chef Dency V2.0 hybrid development","Chef Dency V2.2 companion development")
p.write_text(s)
p=web/'style.css';s=p.read_text();s+='\n.companion-card{border:1px solid #d8c69a}.companion-card strong{font-size:16px}.companion-card p{margin:6px 0 10px}\n';p.write_text(s)
p=web/'sw.js';s=p.read_text();s=replace(s,"chef-dency-v21-food-20261210","chef-dency-v22-companion-20261210");s=replace(s,"'tirth-hybrid.js'","'tirth-companion.js','tirth-hybrid.js'");p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=replace(s,"versionCode 4; versionName '2.1-dev'","versionCode 5; versionName '2.2-dev'");p.write_text(s)
print('TIRTH companion overlay installed; original planner, images, database and sync retained.')
