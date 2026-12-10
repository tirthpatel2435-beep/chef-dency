#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(sys.argv[1]);web=root/'web';here=pathlib.Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s:raise RuntimeError('Missing RAVI V2.9 anchor: '+a[:110])
    return s.replace(a,b,1)
p=web/'ravi.js';s=p.read_text()
s=rep(s,'root.Ravi={init,connect,clear,state,answer,prompt,sensitive,generateImage,imageData,clearImages};',(here/'client-tools.js').read_text()+'\nroot.Ravi={init,connect,clear,state,answer,prompt,sensitive,generateImage,imageData,clearImages,chatStream,stop,chunksOf,similarity,cleanFinal};')
s=rep(s,'AbortSignal.timeout(95000)','AbortSignal.timeout(125000)')
s=rep(s,"if(!r.ok)throw Error(({401:'Image key not authorized',402:'Free image access unavailable',403:'Image request not permitted',429:'Free image quota reached'})[r.status]||'Image prototype unavailable');","if(!r.ok){const d=await r.json().catch(()=>({}));throw Error(({401:'Image key not authorized',402:'Free image access unavailable',403:'Image request not permitted',422:'Image prompt rejected by NVIDIA',429:'Free image quota reached'})[r.status]||(typeof d.error==='string'?d.error.slice(0,160):'Image service error '+r.status))}")
p.write_text(s)
p=web/'app.js';s=p.read_text()
s=rep(s,'function chat(){',(here/'ui-tools.js').read_text()+'\n'+"""function raviFormat(text){
 const parts=String(text||'').split('\\`\\`\\`');
 return parts.map((part,i)=>{if(i%2){const lines=part.split('\\n');let lang='';if(/^[a-z0-9_+.-]{1,20}$/i.test(lines[0]||''))lang=lines.shift();return '<div class="ravi-code"><small>'+E(lang||'Code')+'</small><pre><code>'+E(lines.join('\\n'))+'</code></pre></div>'}return '<span class="ravi-text">'+E(part).replace(/\\*\\*([^*\\n]+)\\*\\*/g,'<strong>$1</strong>')+'</span>'}).join('');
}
function chat(){""".replace('\\`','`'))
s=rep(s,"+escape(x.text)+'</div>'","+ (x.role==='user'?escape(x.text):raviFormat(x.text))+'</div>'")
s=rep(s,"<span class=\"tirth-thinking\"><i></i><i></i><i></i></span><span class=\"muted\">'+tr('Thinking…','વિચારી રહ્યો છે…')+'</span>","<span id=\"ravi-waiting\" '+(streamDraft?'hidden':'')+' class=\"muted\">'+tr('Thinking…','વિચારી રહ્યો છે…')+'</span><div id=\"ravi-stream-text\" class=\"tirth-message-text\" '+(!streamDraft?'hidden':'')+'>'+escape(streamDraft)+'</div>")
s=rep(s,"<form id=\"chatform\" class=\"tirth-composer\">","<form id=\"chatform\" class=\"tirth-composer ravi-composer\">")
s=rep(s,"maxlength=\"500\" placeholder=","maxlength=\"4000\" placeholder=")
s=rep(s,"</button></form>'+(online?'<div class=\"ravi-image-tools\"><button type=\"button\" class=\"secondary\" data-act=\"ravi-image\" '+(tirthBusy?'disabled':'')+'>'+tr('Create image','છબી બનાવો')+'</button><small>'+tr('Experimental · free prototype · up to 3 per session','પ્રાયોગિક · સત્રમાં 3 છબી')+'</small></div>':'')+","</button></form>'+raviComposerTools(online)+")
# Explicit tools, no full page refresh on incoming stream.
s=rep(s,"let [cmd,x,y,z]=a.split(':');","""let [cmd,x,y,z]=a.split(':');
 if(cmd==='ravi-plus'){if(tirthBusy)return;raviPlus=!raviPlus;render();return}
 if(cmd==='ravi-remove-attachment'){if(tirthBusy)return;raviAttachment=null;render();return}
 if(cmd==='ravi-stop'){Ravi.stop();return}
 if(cmd==='ravi-read'){const last=[...S.chat].reverse().find(v=>v.role==='bot');if(last)speak(last.text);return}
 if(cmd==='ravi-detail'){if(tirthBusy)return;raviPlus=false;chatInput=tr('Explain step by step: ','પગલું પ્રમાણે સમજાવો: ')+chatInput;render();$('question')?.focus();return}
""")
s=rep(s,"if(cmd==='simple-mode'){if(tirthBusy)return;S.simpleMode=x==='online'?'online':'offline';render();return}","if(cmd==='simple-mode'){if(tirthBusy)return;S.simpleMode=x==='online'?'online':'offline';raviAttachment=null;raviPlus=false;render();return}")
s=rep(s,"chatInput='/image ';render()","raviPlus=false;raviAttachment=null;chatInput='/image ';render()")
s=rep(s,"if(/^\\/image(?:\\s|$)/i.test(q)){","if(/^\\/image(?:\\s|$)|^(?:create|generate|draw|make)\\s+(?:an?\\s+)?(?:image|picture|photo)\\b/i.test(q)){")
s=rep(s,"const description=q.replace(/^\\/image\\s*/i,'').trim();","const description=q.replace(/^\\/image\\s*/i,'').replace(/^(?:create|generate|draw|make)\\s+(?:an?\\s+)?(?:image|picture|photo)\\s*(?:of\\s+)?/i,'').trim();")
s=rep(s,"tirthBusy=true;pendingQuestion=q;chatInput='';if(screen==='chat')render();","const attachment=online?raviAttachment:null;raviAttachment=null;raviPlus=false;streamDraft='';tirthBusy=true;pendingQuestion=q+(attachment?' · '+attachment.name:'');chatInput='';if(screen==='chat')render();")
s=rep(s,"try{const answer=await Ravi.answer(q,['general-knowledge','cooking','math','conversion'].includes(reply.category)?reply.text:'');reply={text:answer,recipeId:reply.recipeId||null,category:'general',assistant:'RAVI',engine:'NVIDIA Online'}}catch{reply.engine='Offline fallback'}","""try{const detail=/\\b(detail|detailed|explain|step.by.step|write code|debug|fix code|translate|program|essay|reasoning)\\b/i.test(q);
 const answer=await Ravi.chatStream(q,{fact:attachment?'':['general-knowledge','cooking','math','conversion'].includes(reply.category)?reply.text:'',attachment,detail,onDelta:liveRaviText});
 reply={text:answer,recipeId:attachment?null:reply.recipeId||null,category:'general',assistant:'RAVI',engine:'NVIDIA Online'}
 }catch(e){if(attachment||streamDraft)reply={text:streamDraft?streamDraft+'\\n\\n'+tr('Reply stopped or interrupted.','જવાબ અટક્યો.') :tr('Online request unavailable: ','ઑનલાઇન વિનંતી ઉપલબ્ધ નથી: ')+String(e.message||'Try again').slice(0,160),assistant:'RAVI',engine:'Online request interrupted',category:'general'};else reply.engine='Offline fallback'}""")
s=rep(s,"}else reply.engine='Offline fallback';","}else if(attachment)reply={text:tr('Connect RAVI before sending a photo or document.','ફોટો અથવા દસ્તાવેજ મોકલતા પહેલાં RAVI જોડો.'),assistant:'RAVI',engine:'Online unavailable',category:'general'};else reply.engine='Offline fallback';")
s=rep(s,"tirthBusy=false;pendingQuestion='';render();if(screen==='chat')","tirthBusy=false;pendingQuestion='';streamDraft='';render();if(screen==='chat')")
s=rep(s,"document.addEventListener('change',async e=>{let t=e.target;","document.addEventListener('change',async e=>{let t=e.target;if(t.id==='ravi-file'){try{await loadRaviAttachment(t.files?.[0])}catch(err){message(String(err.message||'Attachment failed'))}return}")
s=rep(s,"window.chefVoiceResult=t=>{if($('question'))$('question').value=t}","window.chefVoiceResult=t=>{if($('question')){$('question').value=t;chatInput=t}}")
s=s.replace("if(v)u.voice=v;","if(v)u.voice=v;").replace("v.onresult=e=>{$('question').value=e.results[0][0].transcript}","v.onresult=e=>{const t=e.results[0][0].transcript;if($('question')){$('question').value=t;chatInput=t}}")
s=s.replace('V2.8 ·','V2.9 ·').replace('Chef Dency V2.8','Chef Dency V2.9').replace("url.searchParams.set('v','28')","url.searchParams.set('v','29')")
p.write_text(s)
p=web/'style.css';p.write_text(p.read_text()+'\n'+(here/'chat.css').read_text())
p=web/'index.html';s=p.read_text().replace('?v=28','?v=29').replace('content="2.8"','content="2.9"');p.write_text(s)
p=web/'sw.js';s=p.read_text().replace('?v=28','?v=29').replace('chef-dency-v28-catalog-20261210','chef-dency-v29-tools-20261210');p.write_text(s)
p=root/'android/app/build.gradle';s=p.read_text();s=rep(s,"versionCode 11; versionName '2.8-dev'","versionCode 12; versionName '2.9-dev'");p.write_text(s)
print('V2.9: streaming, vision, semantic document search, speech controls, image repair and minimal chat UI.')
