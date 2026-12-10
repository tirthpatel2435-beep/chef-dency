// Chef Dency NVIDIA prototype relay. No shared NVIDIA credential, no logging of request body.
const allowed=new Set(["https://tirthpatel2435-beep.github.io","https://appassets.androidplatform.net"]);
const MODEL="nvidia/nemotron-3.5-lightning-30b-a3b";
const OMNI="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning";
const endpoint="https://integrate.api.nvidia.com/v1/chat/completions";
const keyPattern=/^nvapi-[A-Za-z0-9_-]{16,200}$/;
const tokenPattern=/^[0-9a-f]{64}$/;
const enc=new TextEncoder();
async function hexDigest(t:string){return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",enc.encode(t))),b=>b.toString(16).padStart(2,"0")).join("")}
Deno.serve(async(req)=>{
 const origin=req.headers.get("origin")||"";
 const headers:Record<string,string>={"Content-Type":"application/json","Cache-Control":"no-store","Vary":"Origin"};
 if(allowed.has(origin)){headers["Access-Control-Allow-Origin"]=origin;headers["Access-Control-Allow-Methods"]="POST, OPTIONS";headers["Access-Control-Allow-Headers"]="content-type, apikey, x-chef-key";}
 const json=(status:number,body:unknown)=>new Response(JSON.stringify(body),{status,headers});
 if(!allowed.has(origin))return json(403,{error:"Origin not permitted"});
 if(req.method==="OPTIONS")return new Response(null,{status:204,headers});
 if(req.method!=="POST")return json(405,{error:"POST required"});
 const token=req.headers.get("x-chef-key")||"";
 if(!tokenPattern.test(token))return json(401,{error:"Private connection required"});
 // Check the existing vault's RLS-protected row using only the public client key and derived auth token.
 const pub=req.headers.get("apikey")||"";
 if(!/^sb_publishable_[A-Za-z0-9_-]{15,200}$/.test(pub))return json(401,{error:"Invalid client configuration"});
 try{
  const id=await hexDigest(token);
  const base=Deno.env.get("SUPABASE_URL");
  if(!base)return json(503,{error:"Backend not configured"});
  const vault=await fetch(base+"/rest/v1/chef_vault?id=eq."+id+"&select=id&limit=1",{headers:{apikey:pub,"x-chef-key":token},signal:AbortSignal.timeout(5000),redirect:"error"});
  if(!vault.ok)return json(401,{error:"Private connection not verified"});
  const rows=await vault.json();
  if(!Array.isArray(rows)||rows.length!==1||rows[0].id!==id)return json(401,{error:"Private connection not verified"});
  const len=Number(req.headers.get("content-length")||0);if(len>850000)return json(413,{error:"Request too large"});
  const reader=req.body?.getReader();if(!reader)return json(400,{error:"Request required"});
  let size=0;const chunks:Uint8Array[]=[];
  while(true){const {value,done}=await reader.read();if(done)break;if(value){size+=value.length;if(size>850000){await reader.cancel();return json(413,{error:"Request too large"})}chunks.push(value)}}
  const data=new Uint8Array(size);let pos=0;for(const c of chunks){data.set(c,pos);pos+=c.length}
  let body;try{body=JSON.parse(new TextDecoder().decode(data))}catch{return json(400,{error:"Invalid JSON"})}
  const key=typeof body?.key==="string"?body.key:"";
  if(!keyPattern.test(key))return json(400,{error:"Valid NVIDIA developer key required"});
  const kind=body.kind||"chat",signal=AbortSignal.timeout(70000);
  const call=(url:string,payload:unknown,accept="application/json")=>fetch(url,{method:"POST",redirect:"error",signal,headers:{Authorization:"Bearer "+key,"Content-Type":"application/json",Accept:accept},body:JSON.stringify(payload)});
  const err=(r:Response)=>json([400,401,402,403,422,429].includes(r.status)?r.status:502,{error:"NVIDIA endpoint returned HTTP "+r.status,code:r.status});
  if(kind==="embedding"){
   const input=body.input;
   if(!Array.isArray(input)||input.length<1||input.length>12||input.some((v:any)=>typeof v!=="string"||!v.trim()||v.length>2500)||!["passage","query"].includes(body.input_type))return json(400,{error:"Invalid embedding request"});
   const r=await call("https://integrate.api.nvidia.com/v1/embeddings",{model:"nvidia/nemotron-3.5-embed-1b",input,input_type:body.input_type,encoding_format:"float",truncate:"END"});
   if(!r.ok||r.status!==200)return err(r);
   const v=await r.json();const rows=v?.data;
   if(!Array.isArray(rows)||rows.length!==input.length||rows.some((z:any)=>!Number.isInteger(z.index)||!Array.isArray(z.embedding)||z.embedding.length>4096||z.embedding.some((n:any)=>!Number.isFinite(n))))return json(502,{error:"Invalid embedding response"});
   return json(200,{data:rows.map((z:any)=>({index:z.index,embedding:z.embedding}))});
  }
  if(kind!=="chat"&&kind!=="vision")return json(400,{error:"Invalid AI mode"});
  const system=typeof body.system==="string"?body.system:"";
  const prompt=typeof body.prompt==="string"?body.prompt.trim():"";
  if(!prompt||prompt.length>18000||system.length>5000)return json(400,{error:"Invalid prompt"});
  const messages:any[]=[{role:"system",content:system+"\nReturn only the final answer. Default to 1-4 short sentences, no thinking tags or private reasoning. Expand only when requested or necessary for the task."}];
  if(kind==="vision"){
   const image=body.image;
   if(typeof image!=="string"||image.length>700000||!/^data:image\/jpeg;base64,\/9j\/[A-Za-z0-9+/]+={0,2}$/.test(image))return json(400,{error:"JPEG image required; maximum compressed size about 500KB"});
   messages.push({role:"user",content:[{type:"text",text:prompt},{type:"image_url",image_url:{url:image}}]});
  }else messages.push({role:"user",content:prompt});
  const stream=body.stream===true;
  const detail=body.detail===true;
  const r=await call(endpoint,{model:kind==="vision"?OMNI:MODEL,messages,temperature:0.5,max_tokens:detail?1500:384,stream,chat_template_kwargs:{enable_thinking:false}},stream?"text/event-stream":"application/json");
  if(!r.ok||r.status!==200)return err(r);
  const strip=(s:string)=>s.replace(/<think>[\s\S]*?<\/think>/gi,"").replace(/<think>[\s\S]*$/i,"").trim();
  if(!stream){const v=await r.json(),answer=strip(String(v?.choices?.[0]?.message?.content||""));return answer?json(200,{text:answer}):json(502,{error:"No final answer returned"});}
  if(!r.body||!r.headers.get("content-type")?.includes("text/event-stream"))return json(502,{error:"Streaming not available"});
  // Convert provider SSE to a restricted text-only SSE protocol. Reasoning fields are never forwarded.
  const streamReader=r.body.getReader(),decoder=new TextDecoder();let buffer="",carry="",thinking=false;
  function clean(chunk:string,final=false){
   carry+=chunk;let result="";
   while(carry){
    const tag=thinking?"</think>":"<think>";const i=carry.toLowerCase().indexOf(tag);
    if(i>=0){if(!thinking)result+=carry.slice(0,i);carry=carry.slice(i+tag.length);thinking=!thinking;continue}
    let keep=0;if(!final)for(let n=1;n<Math.min(tag.length,carry.length+1);n++){if(tag.startsWith(carry.slice(-n).toLowerCase()))keep=n}
    if(!thinking)result+=carry.slice(0,carry.length-keep);carry=keep?carry.slice(-keep):"";break;
   }return result;
  }
  const out=new ReadableStream({async start(c){
   const send=(obj:unknown)=>c.enqueue(enc.encode("data: "+JSON.stringify(obj)+"\n\n"));
   const line=(l:string)=>{if(!l.startsWith("data:"))return;const s=l.slice(5).trim();if(!s||s==="[DONE]")return;try{const d=JSON.parse(s)?.choices?.[0]?.delta?.content;if(typeof d==="string"){const t=clean(d);if(t)send({text:t})}}catch{}};
   try{while(true){const {value,done}=await streamReader.read();if(done)break;buffer+=decoder.decode(value,{stream:true});if(buffer.length>2000000)throw Error("Stream too large");let lines=buffer.split("\n");buffer=lines.pop()||"";for(const l of lines)line(l.trimEnd())}buffer+=decoder.decode();if(buffer)line(buffer.trimEnd());const tail=clean("",true);if(tail)send({text:tail});send({done:true})}catch{send({error:"Stream interrupted"})}finally{c.close();try{await streamReader.cancel()}catch{}}
  },cancel(){streamReader.cancel().catch(()=>{})}});
  return new Response(out,{status:200,headers:{...headers,"Content-Type":"text/event-stream; charset=utf-8","Cache-Control":"no-cache"}});
 }catch{return json(503,{error:"NVIDIA relay temporarily unavailable"})}
});