#!/usr/bin/env python3
import pathlib,sys,shutil
root=pathlib.Path(sys.argv[1]);web=root/'web';here=pathlib.Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s:raise RuntimeError('Missing simple-mode anchor: '+a[:110])
    return s.replace(a,b,1)
p=web/'style.css';p.write_text(p.read_text()+"\n.ravi-modes{display:flex;gap:8px;padding:8px 0;flex:none}.ravi-modes button{flex:1;color:var(--text);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:8px 10px;display:flex;align-items:center;justify-content:center;gap:8px;font-size:14px}.ravi-modes button small{font-size:11px}.ravi-modes button[aria-pressed=true]{background:#145b46;color:#fff;border-color:#b89a60}.ravi-modes button[aria-pressed=true] small{color:#e4d3a5}\n")
p=web/'vault.js';s=p.read_text()
s=rep(s,'return {load,save,setPIN,hasPIN,checkPIN,removePIN}',"""async function saveAiCredential(value){await open();await put('ravi-credential',value?await seal(value):null)}
async function loadAiCredential(){await open();const o=await get('ravi-credential');return o?unseal(o):null}
return {load,save,setPIN,hasPIN,checkPIN,removePIN,saveAiCredential,loadAiCredential}""")
p.write_text(s)
shutil.copy2(here/'ravi.js',web/'ravi.js')
p=web/'index.html';s=p.read_text().replace('?v=24','?v=25').replace('content="2.4"','content="2.5"')
s=rep(s,'<script src="app.js?v=25"></script>','<script src="ravi.js?v=25"></script><script src="app.js?v=25"></script>')
p.write_text(s)
p=web/'app.js';s=p.read_text()
start=s.index('function chat(){');end=s.index('\nfunction history(){',start)
s=s[:start]+(here/'simple-chat.js').read_text()+s[end:]
start=s.index('async function ask(q){');end=s.index('\nfunction validPlan',start)
s=s[:start]+(here/'simple-ask.js').read_text()+s[end:]
s=rep(s,"let [cmd,x,y,z]=a.split(':');","""let [cmd,x,y,z]=a.split(':');
 if(cmd==='simple-mode'){if(tirthBusy)return;S.simpleMode=x==='online'?'online':'offline';render();return}
 if(cmd==='ravi-clear'){await Ravi.clear();S.simpleMode='offline';render();return}
 if(cmd==='ravi-config'){const d=$('ravi-config');if(d)d.open=!d.open;return}
""")
s=rep(s,"if(e.target.id==='nvidia-key-form'){","""if(e.target.id==='ravi-form'){
 e.preventDefault();if(tirthBusy)return;
 const form=e.target,key=form.elements.raviKey.value,allowed=form.elements.raviConsent.checked;
 form.elements.raviKey.value='';const b=form.querySelector('button[type=submit]');if(b)b.disabled=true;
 try{await Ravi.connect(key,allowed);S.simpleMode='online';render();message(tr('RAVI online connected.','RAVI ઑનલાઇન જોડાયું.'))}
 catch(err){if(b)b.disabled=false;message(String(err.message||'RAVI connection failed'))}return
 }else if(e.target.id==='nvidia-key-form'){""")
s=rep(s,"TirthNvidia.select(S.onlineProvider==='openrouter'?'openrouter':'nvidia');","await Ravi.init();S.simpleMode=S.simpleMode==='online'?'online':'offline';TirthNvidia.select('nvidia');")
s=s.replace("Chef Dency V2.4 NVIDIA","Chef Dency V2.5 TIRTH & RAVI").replace("url.searchParams.set('v','24')","url.searchParams.set('v','25')")
p.write_text(s)
p=web/'sw.js';s=p.read_text().replace('?v=24','?v=25').replace('chef-dency-v24-nvidia-20261210','chef-dency-v25-simple-20261210')
s=rep(s,"'app.js?v=25'","'ravi.js?v=25','app.js?v=25'")
# Version changed vault script too, to prevent a stale Vault from loading with new UI.
s=rep(s,"'vault.js'","'vault.js?v=25'")
p.write_text(s)
p=web/'index.html';s=p.read_text();s=rep(s,'src="vault.js"','src="vault.js?v=25"');p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=rep(s,"versionCode 7; versionName '2.4-dev'","versionCode 8; versionName '2.5-dev'");p.write_text(s)
print('V2.5: two explicit modes; device-local encrypted credential; no manual pairing required; offline planner preserved.')
