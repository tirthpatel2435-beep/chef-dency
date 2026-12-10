#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(sys.argv[1]);web=root/'web'
def rep(s,a,b):
    if a not in s:raise RuntimeError('Missing voice anchor: '+a[:100])
    return s.replace(a,b,1)
p=web/'app.js';s=p.read_text()
s=rep(s,'function speak(text){',"""function stopVoice(){
 let stopped=false;
 if(typeof window.ChefNative?.stopSpeech==='function'){try{window.ChefNative.stopSpeech();stopped=true}catch{}}
 if('speechSynthesis' in window){try{window.speechSynthesis.cancel();stopped=true}catch{}}
 return stopped;
}
window.addEventListener('pagehide',stopVoice);
function speak(text){stopVoice();""")
s=rep(s,"if(window.ChefNative?.speak){window.ChefNative.speak(text,S.lang);return}","if(window.ChefNative?.speak){window.ChefNative.speak(text,S.lang);return}")
s=rep(s,"let [cmd,x,y,z]=a.split(':');","""let [cmd,x,y,z]=a.split(':');
 if(cmd==='stop-voice'){stopVoice();return}
 if(screen==='detail'&&(['home','planner','recipes','grocery','chat','settings','pantry','history','recipe'].includes(cmd)))stopVoice();
""")
s=rep(s,"'speak:'+r.id,'secondary')} <a target=","'speak:'+r.id,'secondary')} "+chr(36)+"{btn(tr('Stop voice','અવાજ બંધ કરો'),'stop-voice','secondary')} <a target=")
s=s.replace('V2.9 ·','V2.9.1 ·').replace('Chef Dency V2.9','Chef Dency V2.9.1').replace("url.searchParams.set('v','29')","url.searchParams.set('v','291')")
p.write_text(s)
p=root/'android/app/src/main/java/com/chefdency/app/MainActivity.java';s=p.read_text()
s=rep(s,' @JavascriptInterface public void speak(String text,String lang)',""" @JavascriptInterface public void stopSpeech(){runOnUiThread(()->{if(tts!=null)tts.stop();});}
 @JavascriptInterface public void speak(String text,String lang)""")
s=rep(s,' @Override protected void onDestroy()',""" @Override protected void onPause(){if(tts!=null)tts.stop();super.onPause();}
 @Override protected void onDestroy()""")
p.write_text(s)
p=web/'index.html';s=p.read_text().replace('?v=29','?v=291').replace('content="2.9"','content="2.9.1"');p.write_text(s)
p=web/'sw.js';s=p.read_text().replace('?v=29','?v=291').replace('chef-dency-v29-tools-20261210','chef-dency-v291-voice-20261210');p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=rep(s,"versionCode 12; versionName '2.9-dev'","versionCode 13; versionName '2.9.1-dev'");p.write_text(s)
print('Recipe voice controls: stop button, browser cancellation, Android native stop, navigation and lifecycle cleanup.')
