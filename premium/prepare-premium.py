#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(sys.argv[1]);web=root/'web';here=pathlib.Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s:raise RuntimeError('Missing premium anchor: '+a[:100])
    return s.replace(a,b,1)
p=web/'app.js';s=p.read_text()
start=s.index('function chat(){');end=s.index('\nfunction history(){',start)
chat=(here/'chat-template.js').read_text()
s=s[:start]+chat+s[end:]
s=rep(s,"$('app').innerHTML=fn();save()","document.body.classList.toggle('tirth-screen',screen==='chat');$('app').innerHTML=fn();if(screen==='chat')requestAnimationFrame(()=>{const m=$('messages');if(m)m.scrollTop=m.scrollHeight});save()")
s=rep(s,"q=q.trim();if(!q||tirthBusy)return;tirthBusy=true;","q=q.trim();if(!q||tirthBusy)return;tirthBusy=true;pendingQuestion=q;chatInput='';if(screen==='chat')render();")
s=rep(s,"S.chat=S.chat.slice(-200);chatInput='';render();$('question')?.focus();","S.chat=S.chat.slice(-200);chatInput='';")
s=rep(s,"...TirthGeneral.unknown(q,S.lang)});render()}","...TirthGeneral.unknown(q,S.lang)});}")
s=rep(s,"finally{tirthBusy=false}","finally{tirthBusy=false;pendingQuestion='';render();if(screen==='chat')$('question')?.focus({preventScroll:true})}")
s=rep(s,"let tirthBusy=false;","let tirthBusy=false,pendingQuestion='';")
s=rep(s,"let [cmd,x,y,z]=a.split(':');","""let [cmd,x,y,z]=a.split(':');
 if(cmd==='tirth-refresh'){if(window.ChefNative){message(tr('Install the latest APK for app updates.','એપ અપડેટ માટે નવી APK ઇન્સ્ટોલ કરો.'));return}await refreshTirth();return}
 if(cmd==='tirth-options'){const panel=$('tirth-options');if(panel)panel.open=!panel.open;return}
 if(cmd==='chat-suggest'){if(tirthBusy)return;const v=tirthSuggestions()[Number(x)];if(v)ask(v[1]);return}
""")
# Keep composer draft through settings updates.
s=rep(s,"window.chefVoiceResult=t=>","document.addEventListener('input',e=>{if(e.target.id==='question')chatInput=e.target.value});window.chefVoiceResult=t=>")
s=rep(s,"navigator.serviceWorker.register('sw.js').catch(console.warn)","navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(r=>r.update()).catch(console.warn)")
s=s.replace('Chef Dency V2.2 companion development','Chef Dency V2.3 premium chat')
# Don't clear IndexedDB or encryption keys. Only trigger service worker update and reload.
s+="""
async function refreshTirth(){
 if(!navigator.onLine){message(tr('Connect to the internet to check for updates.','અપડેટ તપાસવા ઇન્ટરનેટ જોડો.'));return}
 try{if('serviceWorker'in navigator){const r=await navigator.serviceWorker.getRegistration();if(r){await r.update();if(r.installing)await new Promise(resolve=>{const w=r.installing;const done=()=>{if(['installed','activated','redundant'].includes(w.state))resolve()};w.addEventListener('statechange',done);done();setTimeout(resolve,8000)});if(r.waiting)r.waiting.postMessage('skip-waiting')}}}catch(e){console.warn(e.message)}
 const url=new URL(location.href);url.searchParams.set('v','23');location.replace(url.href);
}
"""
p.write_text(s)
p=web/'style.css';p.write_text(p.read_text()+'\n'+(here/'premium-chat.css').read_text())
p=web/'index.html';s=p.read_text();s=rep(s,'href="style.css"','href="style.css?v=23"')
# Version assets so old cache-first workers cannot return old scripts.
for f in ('tirth-general.js','tirth-companion.js','tirth-hybrid.js','app.js'):
    s=rep(s,'src="'+f+'"','src="'+f+'?v=23"')
p.write_text(s)
p=web/'sw.js';s=p.read_text();s=rep(s,'chef-dency-v22-companion-20261210','chef-dency-v23-premium-20261210')
for f in ('style.css','tirth-general.js','tirth-companion.js','tirth-hybrid.js','app.js'):
    s=rep(s,"'"+f+"'","'"+f+"?v=23'")
# Fetch fresh HTML online, use cached shell offline. Don't remove immutable knowledge caches from earlier releases.
s=rep(s,"keys.filter(k=>k.startsWith('chef-dency-')&&k!==CACHE).map(k=>caches.delete(k))","keys.filter(k=>k.startsWith('chef-dency-')&&k!==CACHE).map(async k=>{const old=await caches.open(k),fresh=await caches.open(CACHE);for(const req of await old.keys()){const path=new URL(req.url).pathname;if(path.includes('/data/tirth/')||path.includes('/data/library/')){if(!await fresh.match(req)){const r=await old.match(req);if(r)await fresh.put(req,r)}}}await caches.delete(k)})")
s=rep(s,"let old=await c.match(e.request);if(old)return old;","if(e.request.mode==='navigate'){try{const r=await fetch(e.request,{cache:'no-store'});if(r.ok){await c.put('index.html',r.clone());return r}}catch{}return await c.match('index.html')||Response.error()}let old=await c.match(e.request);if(old)return old;")
s+="\nself.addEventListener('message',e=>{if(e.data==='skip-waiting')self.skipWaiting()});\n"
p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=rep(s,"versionCode 5; versionName '2.2-dev'","versionCode 6; versionName '2.3-dev'");p.write_text(s)
print('Premium chat overlay applied; versioned web assets, network-first navigation and retained offline data.')
