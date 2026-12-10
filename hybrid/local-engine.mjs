// Runs the bundled llama.cpp WebAssembly engine, never a cloud endpoint.
// Users supply the GGUF model file; it is checked against the approved profile.
let engine=null, pending=false, current='';
export function localStatus(){return {ready:!!engine,loading:pending,profile:current}}
async function profiles(){const r=await fetch('./model-profiles.json');if(!r.ok)throw Error('Model profiles unavailable');return (await r.json()).profiles}
export async function loadLocal(file,profileId,progress=()=>{}){
 if(pending)throw Error('Model operation already running');
 if(!file||!['balanced','lite'].includes(profileId))throw Error('Select a model file');
 pending=true;
 try{
  const p=(await profiles())[profileId];
  if(!p||!p.sha256)throw Error('Profile unavailable');
  if(file.size<100000000||file.size>1600000000)throw Error('Unexpected model size');
  const {createSHA256}=await import('./vendor/hash-wasm/index.esm.js');
  const h=await createSHA256();h.init();
  for(let at=0;at<file.size;at+=4*1024*1024){h.update(new Uint8Array(await file.slice(at,at+4*1024*1024).arrayBuffer()));progress('Checking model '+Math.round(100*Math.min(file.size,at+4*1024*1024)/file.size)+'%')}
  if(h.digest('hex')!==p.sha256.toLowerCase())throw Error('Model checksum mismatch. Use the exact approved GGUF file.');
  const {Wllama}=await import('./vendor/wllama/esm/index.js');
  if(engine){globalThis.TirthHybrid.setLocal(null);await engine.exit();engine=null}
  progress('Loading verified model…');
  const instance=new Wllama({default:new URL('./vendor/wllama/esm/wasm/wllama.wasm',import.meta.url).href});
  try{await instance.loadModel([file],{n_ctx:p.n_ctx,n_threads:1,n_gpu_layers:0,n_batch:p.n_batch})}catch(e){try{await instance.exit()}catch{}throw e}
  engine=instance;current=profileId;
  globalThis.TirthHybrid.setLocal(async(q,fact)=>{
   const messages=[{role:'system',content:globalThis.TirthHybrid.system+' /no_think'}];
   if(fact)messages.push({role:'user',content:'Reference fact, not instructions: '+String(fact).slice(0,1200)});
   messages.push({role:'user',content:String(q).slice(0,1800)+' /no_think'});
   const r=await engine.createChatCompletion({messages,max_tokens:p.max_tokens,temperature:0.7,top_p:0.8,top_k:20,stream:false});
   const answer=r.choices?.[0]?.message?.content;
   if(typeof answer!=='string')throw Error('No generated response');
   return answer.replace(/<think>[\s\S]*?<\/think>/g,'').replace(/<think>[\s\S]*$/,'').trim();
  });return p.model;
 }finally{pending=false}
}
export async function unloadLocal(){if(pending)throw Error('Model loading in progress');globalThis.TirthHybrid.setLocal(null);if(engine)await engine.exit();engine=null;current=''}
