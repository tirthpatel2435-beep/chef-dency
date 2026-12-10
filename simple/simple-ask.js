async function ask(q){
 q=q.trim();if(!q||tirthBusy)return;
 // Do not save or transmit pasted credentials as chat messages.
 if(Ravi.sensitive(q)){chatInput='';render();message(tr('Do not send private keys or passwords in chat.','ચેટમાં ખાનગી કી કે પાસવર્ડ ન મોકલો.'));return}
 const online=S.simpleMode==='online';tirthBusy=true;pendingQuestion=q;chatInput='';if(screen==='chat')render();
 const last=[...S.chat].reverse().find(x=>x.role==='bot');
 let reply=null;
 try{
  reply=TirthCompanion.answer(q,S.lang);
  if(reply?.category==='boundary')S.companionStyle='practical';
  if(!reply)reply=await TirthGeneral.answer(q,S.lang,last);
  if(!reply){
   const name=TirthGeneral.entity(q);
   const exact=[...C.map.values()].some(r=>[r.name.en,r.name.gu,...(r.aliases||[])].some(a=>typeof a==='string'&&TirthGeneral.normalize(a)===name));
   if(exact||TirthGeneral.isCooking(q,context,last)){
    const matched=await Knowledge.search(q,12);mergeKnowledge(matched);reply=C.answer(q,S.lang,last?.recipeId||null,S.servings,getDay(today()));reply.category='cooking';
   }else reply=TirthGeneral.unknown(q,S.lang);
  }
  reply={...reply,assistant:'TIRTH',engine:reply.engine||'Offline knowledge'};
  if(online&&!['urgent-support','boundary'].includes(reply.category)){
   if(Ravi.state().ready&&navigator.onLine){
    try{const answer=await Ravi.answer(q,['general-knowledge','cooking','math','conversion'].includes(reply.category)?reply.text:'');reply={text:answer,recipeId:reply.recipeId||null,category:'general',assistant:'RAVI',engine:'NVIDIA Online'}}catch{reply.engine='Offline fallback'}
   }else reply.engine='Offline fallback';
  }
 }catch(err){console.error('Chat unavailable');reply={...TirthGeneral.unknown(q,S.lang),assistant:'TIRTH',engine:'Offline fallback'}}
 finally{
  if(reply){context=reply.recipeId||null;S.chat.push({role:'user',text:q},{role:'bot',...reply});S.chat=S.chat.slice(-200)}
  tirthBusy=false;pendingQuestion='';render();if(screen==='chat')$('question')?.focus({preventScroll:true});
 }
}