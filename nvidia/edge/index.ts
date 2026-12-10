// Chef Dency NVIDIA prototype relay. No shared NVIDIA credential, no logging of request body.
const allowed=new Set(["https://tirthpatel2435-beep.github.io","https://appassets.androidplatform.net"]);
const MODEL="nvidia/nemotron-3.5-lightning-30b-a3b";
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
  const len=Number(req.headers.get("content-length")||0);if(len>12000)return json(413,{error:"Request too large"});
  const reader=req.body?.getReader();if(!reader)return json(400,{error:"Request required"});
  let size=0;const chunks:Uint8Array[]=[];
  while(true){const {value,done}=await reader.read();if(done)break;if(value){size+=value.length;if(size>12000){await reader.cancel();return json(413,{error:"Request too large"})}chunks.push(value)}}
  const data=new Uint8Array(size);let pos=0;for(const c of chunks){data.set(c,pos);pos+=c.length}
  let body;try{body=JSON.parse(new TextDecoder().decode(data))}catch{return json(400,{error:"Invalid JSON"})}
  const key=typeof body?.key==="string"?body.key:"";
  const messages=body?.messages;
  if(!keyPattern.test(key))return json(400,{error:"Valid NVIDIA developer key required"});
  if(!Array.isArray(messages)||messages.length<2||messages.length>3||messages[0]?.role!=="system"||messages.slice(1).some((m:any)=>m?.role!=="user")||messages.some((m:any)=>typeof m?.content!=="string"||m.content.length>4500))return json(400,{error:"Invalid messages"});
  const r=await fetch(endpoint,{method:"POST",redirect:"error",signal:AbortSignal.timeout(26000),headers:{Authorization:"Bearer "+key,"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify({model:MODEL,messages:messages.map((m:any)=>({role:m.role,content:m.content})),temperature:0.5,top_p:0.9,max_tokens:768,stream:false,chat_template_kwargs:{enable_thinking:false}})});
  if(!r.ok){const status=[401,403,402,429].includes(r.status)?r.status:502;return json(status,{error:"NVIDIA prototype endpoint unavailable",code:r.status})}
  const result=await r.json();const text=result?.choices?.[0]?.message?.content;
  if(typeof text!=="string"||!text.trim())return json(502,{error:"Empty NVIDIA response"});
  return json(200,{choices:[{message:{content:text.slice(0,16000)}}],model:MODEL});
 }catch{return json(503,{error:"NVIDIA relay temporarily unavailable"})}
});