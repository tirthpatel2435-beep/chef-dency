#!/usr/bin/env python3
import pathlib,shutil,sys
root=pathlib.Path(sys.argv[1]);web=root/'web';here=pathlib.Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s:raise RuntimeError('Missing NVIDIA anchor: '+a[:100])
    return s.replace(a,b,1)
shutil.copy2(here/'tirth-nvidia.js',web/'tirth-nvidia.js')
p=web/'index.html';s=p.read_text().replace('?v=23','?v=24')
s=rep(s,'<script src="tirth-hybrid.js?v=24"></script>','<script src="tirth-nvidia.js?v=24"></script><script src="tirth-hybrid.js?v=24"></script>')
s=rep(s,'<title>Chef Dency</title>','<meta name="chef-release" content="2.4"><title>Chef Dency</title>')
p.write_text(s)
p=web/'tirth-hybrid.js';s=p.read_text()
s=rep(s,'networkReady:!!key&&consent','networkReady:root.TirthNvidia.status().provider===\'nvidia\'?root.TirthNvidia.status().ready:!!key&&consent')
s=rep(s,'sk-or-v1-|password','nvapi-|sk-or-v1-|password')
s=rep(s,"if(!key||!consent||privateQuestion(q))throw Error('Network unavailable');","if(privateQuestion(q))throw Error('Network unavailable');\n const nvidia=root.TirthNvidia.status().provider==='nvidia';\n if(nvidia?!root.TirthNvidia.status().ready:(!key||!consent))throw Error('Network unavailable');")
s=rep(s,"  const r=await fetcher(endpoint,","  if(nvidia)return safeReply(await root.TirthNvidia.answer(messages,fetcher),'NVIDIA AI');\n  const r=await fetcher(endpoint,")
s=rep(s,"&&online&&key&&consent&&!privateQuestion(q)","&&online&&status().networkReady&&!privateQuestion(q)")
p.write_text(s)
p=web/'app.js';s=p.read_text()
s=rep(s,'function aiPanel(){',"""function nvidiaPanel(){
 const n=TirthNvidia.status(),paired=!!S.connectionKey;
 return '<section class="card"><strong>NVIDIA · Nemotron 30B</strong><label>'+tr('Online provider','ઑનલાઇન પ્રદાતા')+' <select id="ai-provider"><option value="nvidia"'+(n.provider==='nvidia'?' selected':'')+'>NVIDIA prototype</option><option value="openrouter"'+(n.provider==='openrouter'?' selected':'')+'>OpenRouter free</option></select></label><p class="muted">'+tr('Use only a free NVIDIA developer key. Free prototype access is limited, not a production subscription. Your key stays in this session and travels through the private relay only for requests.','માત્ર મફત NVIDIA developer કી વાપરો. મફત ટેસ્ટિંગ મર્યાદિત છે. કી આ સત્રમાં જ રહે છે.')+'</p><p class="muted">'+(paired?tr('Private connection configured','ખાનગી જોડાણ તૈયાર'):tr('Connect the private app in Settings first.','પહેલા સેટિંગ્સમાં ખાનગી જોડાણ કરો.'))+'</p><p class="muted">'+(n.ready?tr('NVIDIA key connected · session requests remaining: ','NVIDIA કી જોડાઈ · બાકી વિનંતીઓ: ')+n.remaining:tr('NVIDIA not connected','NVIDIA જોડાયેલ નથી'))+'</p><a href="https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b" target="_blank" rel="noopener noreferrer">Get free NVIDIA key</a><form id="nvidia-key-form"><label>NVIDIA API key <input type="password" name="nkey" required autocomplete="off" maxlength="220"></label><label class="row"><input type="checkbox" name="nconsent" required>'+tr('I use a free developer key and allow my questions to be sent to NVIDIA.','હું મફત developer કી વાપરું છું અને પ્રશ્ન NVIDIA ને મોકલવાની મંજૂરી આપું છું.')+'</label><button type="submit"'+(!paired?' disabled':'')+'>'+tr('Connect & test NVIDIA','NVIDIA જોડો અને તપાસો')+'</button></form>'+btn(tr('Disconnect NVIDIA','NVIDIA બંધ કરો'),'nvidia-disconnect','secondary')+'</section>';
}
function aiPanel(){""")
# Put provider control before the prior OpenRouter and model config.
s=rep(s,"+companionPanel()+aiPanel()+","+companionPanel()+nvidiaPanel()+aiPanel()+")
s=rep(s,"V2.3 · <span class=","V2.4 · <span class=")
s=s.replace('TIRTH V2.2 ·','TIRTH V2.4 ·').replace('Chef Dency V2.3 premium chat','Chef Dency V2.4 NVIDIA')
s=rep(s,"if(cmd==='ai-disconnect')","if(cmd==='nvidia-disconnect'){TirthNvidia.disconnect();render();return}\n if(cmd==='ai-disconnect')")
s=rep(s,"if(e.target.id==='ai-key-form'){","""if(e.target.id==='nvidia-key-form'){
 e.preventDefault();const form=e.target,k=form.elements.nkey.value,allowed=form.elements.nconsent.checked;form.elements.nkey.value='';
 try{if(!S.connectionKey)throw Error('Connect the private app in Settings first');TirthNvidia.setAuth(async()=>{const d=await Cloud.derive(S.connectionKey);return {...CHEF_CLOUD_CONFIG,token:d.token}});TirthNvidia.connect(k,allowed);TirthNvidia.select('nvidia');S.onlineProvider='nvidia';TirthHybrid.setMode('network');S.aiMode='network';await TirthNvidia.answer([{role:'system',content:'You are a connection test. Reply only OK.'},{role:'user',content:'Connection test'}]);render();message(tr('NVIDIA connection test passed.','NVIDIA જોડાણ સફળ.'))}catch(err){TirthNvidia.disconnect();render();message(tr('NVIDIA test failed: check your free key, private sync and quota.','NVIDIA તપાસ નિષ્ફળ: કી, ખાનગી જોડાણ અને મર્યાદા તપાસો.'))}return
 }else if(e.target.id==='ai-key-form'){""")
# Keep OpenRouter working if explicitly connecting it.
s=rep(s,"TirthHybrid.setNetwork(key,allowed);render()","TirthHybrid.setNetwork(key,allowed);TirthNvidia.select('openrouter');S.onlineProvider='openrouter';render()")
s=rep(s,"let t=e.target;if(t.id==='companion-style')","let t=e.target;if(t.id==='ai-provider'){TirthNvidia.select(t.value);S.onlineProvider=t.value;render();return}else if(t.id==='companion-style')")
s=rep(s,"TirthHybrid.setMode(['network','local','auto'].includes(S.aiMode)?S.aiMode:'network');","TirthNvidia.select(S.onlineProvider==='openrouter'?'openrouter':'nvidia');TirthNvidia.setAuth(S.connectionKey?async()=>{const d=await Cloud.derive(S.connectionKey);return {...CHEF_CLOUD_CONFIG,token:d.token}}:null);TirthHybrid.setMode(['network','local','auto'].includes(S.aiMode)?S.aiMode:'network');")
s=s.replace("url.searchParams.set('v','23')","url.searchParams.set('v','24')")
p.write_text(s)
p=web/'sw.js';s=p.read_text().replace('?v=23','?v=24')
s=rep(s,'chef-dency-v23-premium-20261210','chef-dency-v24-nvidia-20261210')
s=rep(s,"'tirth-hybrid.js?v=24'","'tirth-nvidia.js?v=24','tirth-hybrid.js?v=24'")
p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=rep(s,"versionCode 6; versionName '2.3-dev'","versionCode 7; versionName '2.4-dev'");p.write_text(s)
print('NVIDIA V2.4 overlay installed; all existing features retained.')
