#!/usr/bin/env python3
import json, pathlib, shutil, sys
root=pathlib.Path(sys.argv[1]); web=root/'web'; src=pathlib.Path(__file__).resolve().parent
shutil.copy2(src/'tirth-hybrid.js',web/'tirth-hybrid.js')
shutil.copy2(src/'local-engine.mjs',web/'local-engine.mjs')
shutil.copy2(src.parent/'deployment/tirth-v2/model-profiles.json',web/'model-profiles.json')
def replace(s,a,b):
    if a not in s: raise RuntimeError("Missing integration anchor: "+a[:100])
    return s.replace(a,b,1)
p=web/'index.html';s=p.read_text();s=replace(s,'<script src="app.js"></script>','<script src="tirth-hybrid.js"></script><script src="app.js"></script>');p.write_text(s)
p=web/'app.js';s=p.read_text()
s=replace(s,"function chat(){return", """function aiPanel(){
 const st=TirthHybrid.status(),opts=[['network','Network AI','નેટવર્ક AI'],['local','Local AI','સ્થાનિક AI'],['auto','Automatic','ઓટોમેટિક']];
 return '<section class="card"><strong>TIRTH V2.0 · '+tr('Intelligence','બુદ્ધિ')+'</strong><label>'+tr('AI mode','AI મોડ')+' <select id="ai-mode">'+opts.map(([v,en,gu])=>'<option value="'+v+'"'+(st.mode===v?' selected':'')+'>'+tr(en,gu)+'</option>').join('')+'</select></label><p class="muted">'+(st.networkReady?tr('Free network configured for this session','આ સત્ર માટે મફત નેટવર્ક તૈયાર'):tr('Free network requires setup; offline facts remain available','મફત નેટવર્ક માટે સેટઅપ જરૂરી; ઑફલાઇન જ્ઞાન ઉપલબ્ધ'))+'</p><p class="muted">'+(st.localReady?tr('Local model loaded','સ્થાનિક મોડેલ તૈયાર'):tr('Local model not loaded','સ્થાનિક મોડેલ લોડ નથી'))+'</p><details><summary>'+tr('Configure AI','AI ગોઠવો')+'</summary><p>'+tr('Create a free OpenRouter key without buying credits. Network mode sends the current question and any public reference fact to the provider. Do not enter private data in questions.','મફત OpenRouter કી બનાવો. નેટવર્ક મોડ પ્રશ્ન અને જાહેર માહિતી પ્રદાતાને મોકલે છે. ખાનગી માહિતી ન મોકલો.')+'</p><a href="https://openrouter.ai/keys" target="_blank" rel="noopener noreferrer">OpenRouter keys</a><form id="ai-key-form"><label>API key <input name="key" type="password" autocomplete="off" required maxlength="220"></label><label class="row"><input name="consent" type="checkbox" required>'+tr('Allow online questions for this session','આ સત્ર માટે ઑનલાઇન પ્રશ્નોની મંજૂરી')+'</label><button type="submit">'+tr('Connect free network','મફત નેટવર્ક જોડો')+'</button></form>'+btn(tr('Disconnect network','નેટવર્ક બંધ કરો'),'ai-disconnect','secondary')+'<hr><p>'+tr('Optional: select a downloaded verified GGUF model. Model loading may need several GB of RAM. Reselect the file after restarting.','વૈકલ્પિક: ડાઉનલોડ કરેલું GGUF મોડેલ પસંદ કરો. ફરી એપ શરૂ કરતાં ફાઇલ ફરી પસંદ કરો.')+'</p><label>Model <select id="ai-profile"><option value="lite">Qwen3 0.6B Lite</option><option value="balanced">Qwen3 1.7B Balanced</option></select></label><p><a href="https://huggingface.co/unsloth/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q4_K_M.gguf" rel="noopener noreferrer">Lite GGUF</a> · <a href="https://huggingface.co/bartowski/Qwen_Qwen3-1.7B-GGUF/resolve/main/Qwen_Qwen3-1.7B-Q4_K_M.gguf" rel="noopener noreferrer">Balanced GGUF</a></p><label>GGUF <input id="ai-model-file" type="file" accept=".gguf,application/octet-stream"></label><p id="ai-load-progress" class="muted"></p>'+btn(tr('Unload model','મોડેલ બંધ કરો'),'ai-unload','secondary')+'</details></section>';
}
function chat(){return""")
s=replace(s,"<span class=\"pill\">"+chr(36)+"{tr('Offline','ઑફલાઇન')}</span>", "<span class=\"pill\">"+chr(36)+"{E(TirthHybrid.status().mode.toUpperCase())}</span>")
s=replace(s,'<div id="messages" class="card">',chr(36)+'{aiPanel()}<div id="messages" class="card">')
s=replace(s,"General knowledge · calculator · cooking · offline retrieval","Hybrid AI · free network · local model · offline retrieval")
s=replace(s,"સામાન્ય જ્ઞાન · ગણિત · રસોઈ · ઑફલાઇન શોધ","હાઇબ્રિડ AI · મફત નેટવર્ક · સ્થાનિક મોડેલ")
s=replace(s,"<small>"+chr(36)+"{x.role==='user'?tr('You','તમે'):'TIRTH'}</small>","<small>"+chr(36)+"{x.role==='user'?tr('You','તમે'):'TIRTH'+(x.engine?' · '+E(x.engine):'')}</small>")
s=replace(s,"  }else reply=TirthGeneral.unknown(q,S.lang);","  }else reply=TirthGeneral.unknown(q,S.lang);")
# Keep deterministic cooking and calculator answers local; other general chat routes through selected mode.
s=replace(s,"  context=reply.recipeId||null;S.chat.push", """  if(!['cooking','math','conversion','live'].includes(reply.category)){
   const stored=reply;
   reply=await TirthHybrid.answer(q,{fact:stored.category==='general-knowledge'?stored.text:'',fallback:async()=>stored});
  }else reply.engine='Offline knowledge';
  context=reply.recipeId||null;S.chat.push""")
s=replace(s,"let [cmd,x,y,z]=a.split(':');","""let [cmd,x,y,z]=a.split(':');
 if(cmd==='ai-disconnect'){TirthHybrid.clearNetwork();render();return}
 if(cmd==='ai-unload'){const m=await import('./local-engine.mjs');await m.unloadLocal();render();return}
""")
s=replace(s,"if(e.target.id==='searchform'){","""if(e.target.id==='ai-key-form'){e.preventDefault();let form=e.target;let key=form.elements.key.value,allowed=form.elements.consent.checked;form.elements.key.value='';try{TirthHybrid.setNetwork(key,allowed);render()}catch(err){message(err.message)}return}else if(e.target.id==='searchform'){""")
s=replace(s,"let t=e.target;if(t.dataset.pantry)","""let t=e.target;if(t.id==='ai-mode'){TirthHybrid.setMode(t.value);S.aiMode=t.value;render();return}else if(t.id==='ai-model-file'){
  const f=t.files?.[0];if(!f)return;const profile=$('ai-profile')?.value||'lite';
  try{const m=await import('./local-engine.mjs');await m.loadLocal(f,profile,msg=>{const el=$('ai-load-progress');if(el)el.textContent=msg});render()}catch(err){message(String(err.message||'Unable to load local model'))}return
 }else if(t.dataset.pantry)""")
s=replace(s,"loaded=true;render();","TirthHybrid.setMode(['network','local','auto'].includes(S.aiMode)?S.aiMode:'network');loaded=true;render();")
s=s.replace("Chef Dency V1.1 development","Chef Dency V2.0 hybrid development").replace("34 locked meals · no API · no ads","34 locked meals · free-only AI · no ads")
p.write_text(s)
p=web/'sw.js';s=p.read_text();s=replace(s,"chef-dency-v11-general-20261210","chef-dency-v2-hybrid-20261210");s=replace(s,"'tirth-general.js'","'tirth-general.js','tirth-hybrid.js','local-engine.mjs','model-profiles.json'")
# Cache engine files separately on first use; web offline access requires a successful prior load.
s=replace(s,"u.pathname.includes('/data/tirth/')","u.pathname.includes('/data/tirth/')||u.pathname.includes('/vendor/')")
p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=replace(s,"versionCode 2; versionName '1.1-dev'","versionCode 3; versionName '2.0-dev'");p.write_text(s)
p=root/'android/app/src/main/java/com/chefdency/app/MainActivity.java';s=p.read_text()
s=replace(s,"WebView web; TextToSpeech tts;","WebView web; TextToSpeech tts; ValueCallback<Uri[]> modelPicker;")
s=replace(s,"web.setWebChromeClient(new WebChromeClient());","""web.setWebChromeClient(new WebChromeClient(){
 @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams params){
  if(modelPicker!=null)modelPicker.onReceiveValue(null);modelPicker=cb;
  Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);i.setType("application/octet-stream");
  try{startActivityForResult(i,601);return true;}catch(Exception ex){modelPicker=null;cb.onReceiveValue(null);return true;}
 }
 });""")
s=replace(s,'p.endsWith(".js")?"application/javascript"', '(p.endsWith(".js")||p.endsWith(".mjs"))?"application/javascript":p.endsWith(".wasm")?"application/wasm"')
s=replace(s," @Override protected void onDestroy()", """ @Override protected void onActivityResult(int req,int result,Intent data){super.onActivityResult(req,result,data);if(req==601&&modelPicker!=null){ValueCallback<Uri[]> cb=modelPicker;modelPicker=null;cb.onReceiveValue(result==RESULT_OK&&data!=null&&data.getData()!=null?new Uri[]{data.getData()}:null);}}
 @Override protected void onDestroy()""")
p.write_text(s)
print("V2 hybrid overlay complete; original planner and cloud code retained.")
