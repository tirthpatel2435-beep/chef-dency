let raviAttachment=null,raviPlus=false,streamDraft='';
async function loadRaviAttachment(file){
 if(!file)return;if(tirthBusy)throw Error('Finish the current reply first');
 if(S.simpleMode!=='online')throw Error('Switch to RAVI Online');
 if(/^image\/(jpeg|png|webp)$/.test(file.type)){
  if(file.size>10000000)throw Error('Choose an image under 10 MB');
  const url=URL.createObjectURL(file);try{
   const im=new Image();im.src=url;await im.decode();
   const scale=Math.min(1,768/Math.max(im.width,im.height)),canvas=document.createElement('canvas');
   canvas.width=Math.max(1,Math.round(im.width*scale));canvas.height=Math.max(1,Math.round(im.height*scale));const ctx=canvas.getContext('2d');ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(im,0,0,canvas.width,canvas.height);
   const data=canvas.toDataURL('image/jpeg',0.75);if(data.length>700000)throw Error('Image too large after compression');
   raviAttachment={kind:'image',name:file.name,data};
  }finally{URL.revokeObjectURL(url)}
 }else{
  if(!/\.(txt|md|csv|json|js|py|html|css|java|c|cpp|log)$/i.test(file.name))throw Error('Choose a text, CSV, code or image file (PDF/DOCX not supported yet)');
  if(file.size>60000)throw Error('Choose a short document under 60 KB');const text=await file.text();if(text.length>18000)throw Error('Choose a document under 18,000 characters');
  if(Ravi.sensitive(text))throw Error('Remove private keys or passwords from document first');raviAttachment={kind:'document',name:file.name,text};
 }
 raviPlus=false;render();$('question')?.focus();
}
function liveRaviText(value){
 streamDraft=value;const target=$('ravi-stream-text');
 if(target){target.textContent=value;target.hidden=false;const thinking=$('ravi-waiting');if(thinking)thinking.hidden=true;const m=$('messages');if(m&&m.scrollHeight-m.scrollTop-m.clientHeight<220)m.scrollTop=m.scrollHeight;}
}
function raviComposerTools(online){
 const attach=raviAttachment?'<div class="ravi-attachment">'+(raviAttachment.kind==='image'?'<img src="'+E(raviAttachment.data)+'" alt="Selected photo">':'<span>▤</span>')+'<div><strong>'+E(raviAttachment.name)+'</strong><small>'+tr('Sent to NVIDIA only when you send','મોકલશો ત્યારે NVIDIA ને જશે')+'</small></div><button type="button" data-act="ravi-remove-attachment" aria-label="Remove attachment">×</button></div>':'';
 return attach+'<div class="ravi-composer-actions"><button type="button" class="ravi-icon-btn" data-act="ravi-plus" aria-label="Add tools" '+(tirthBusy?'disabled':'')+'>＋</button><button type="button" class="ravi-icon-btn" data-act="voice" aria-label="Voice input" '+(tirthBusy?'disabled':'')+'>♩</button><span class="ravi-composer-label">'+(online?'RAVI · NVIDIA':'TIRTH · Offline')+'</span>'+(tirthBusy&&online?'<button type="button" data-act="ravi-stop" class="ravi-icon-btn" aria-label="Stop response">■</button>':'')+'</div>'+
 (raviPlus?'<div class="ravi-toolmenu">'+(online?'<label class="ravi-tooloption" for="ravi-file">▧ '+tr('Attach photo or text file','ફોટો અથવા ટેક્સ્ટ ફાઇલ')+'</label><input type="file" id="ravi-file" accept="image/jpeg,image/png,image/webp,.txt,.md,.csv,.json,.js,.py,.html,.css,.java,.c,.cpp,.log" hidden><button type="button" data-act="ravi-image">✧ '+tr('Create image','છબી બનાવો')+'</button><button type="button" data-act="ravi-detail">⌁ '+tr('Detailed answer / code','વિગતવાર જવાબ / કોડ')+'</button>':'<button type="button" data-act="simple-mode:online">'+tr('Online tools: switch to RAVI','ઑનલાઇન સાધનો: RAVI પસંદ કરો')+'</button>')+'<button type="button" data-act="ravi-read">◉ '+tr('Read last answer aloud','છેલ્લો જવાબ બોલો')+'</button></div>':'');
}
