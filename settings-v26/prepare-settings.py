#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(sys.argv[1]);web=root/'web';here=pathlib.Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s:raise RuntimeError('Missing settings anchor: '+a[:100])
    return s.replace(a,b,1)
p=web/'app.js';s=p.read_text()
start=s.index('function settings(){');end=s.index('\nfunction render(){',start)
s=s[:start]+(here/'settings.js').read_text()+s[end:]
s=rep(s,"let [cmd,x,y,z]=a.split(':');","""let [cmd,x,y,z]=a.split(':');
 if(cmd==='settings-ai'){if(tirthBusy)return;S.simpleMode='online';screen='chat';render();const d=$('ravi-config');if(d)d.open=true;return}
 if(cmd==='sync-check'){if(!S.connectionKey){message(tr('Connect devices first.','પહેલા ડિવાઇસ જોડો.'));return}if(navigator.onLine===false){message(tr('Internet is unavailable.','ઇન્ટરનેટ ઉપલબ્ધ નથી.'));return}await syncNow();render();return}
""")
s=rep(s,"function btn(t,act,cls=''){return `<button class=","function btn(t,act,cls=''){return `<button type=\"button\" class=")
# Restore explicit status after startup instead of incorrectly reporting "Not connected" on a paired device.
s=rep(s,"await Ravi.init();S.simpleMode=","await Ravi.init();syncStatus=S.connectionKey?'Waiting to sync':'Not connected';S.simpleMode=")
s=rep(s,"loaded=true;render();if('serviceWorker'","loaded=true;render();if(S.connectionKey)syncNow();if('serviceWorker'")
s=rep(s,"syncing=true;try{markChanges();","syncing=true;syncStatus='Syncing';if(screen==='settings')updateSettingsSyncStatus();try{markChanges();")
s=rep(s,"if(screen==='home'||screen==='planner'||screen==='grocery'||screen==='settings')render()","if(screen==='home'||screen==='planner'||screen==='grocery')render();else if(screen==='settings')updateSettingsSyncStatus()")
s=rep(s,"finally{syncing=false}","finally{syncing=false;if(screen==='settings')updateSettingsSyncStatus()}")
s=rep(s,"S.connectionKey=key;await syncNow()","S.connectionKey=key;syncStatus='Waiting to sync';await Vault.save(S);await syncNow()")
s=s.replace("url.searchParams.set('v','25')","url.searchParams.set('v','26')").replace("V2.5 ·","V2.6 ·")
p.write_text(s)
p=web/'style.css';p.write_text(p.read_text()+'\n'+(here/'settings.css').read_text())
p=web/'index.html';s=p.read_text().replace('?v=25','?v=26').replace('content="2.5"','content="2.6"');p.write_text(s)
p=web/'sw.js';s=p.read_text().replace('?v=25','?v=26').replace('chef-dency-v25-simple-20261210','chef-dency-v26-settings-20261210');p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=rep(s,"versionCode 8; versionName '2.5-dev'","versionCode 9; versionName '2.6-dev'");p.write_text(s)
print('V2.6 settings overlay: separate AI and sync status, responsive controls and startup sync status.')
