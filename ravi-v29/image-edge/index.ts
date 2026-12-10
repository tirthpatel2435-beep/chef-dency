// Chef Dency NVIDIA prototype relay. No shared NVIDIA credential, no logging of request body.
const allowed=new Set(["https://tirthpatel2435-beep.github.io","https://appassets.androidplatform.net"]);
const MODEL="nvidia/cosmos3-nano";
const endpoint="https://ai.api.nvidia.com/v1/cosmos/nvidia/cosmos3-nano";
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
  const prompt=typeof body?.prompt==="string"?body.prompt.trim():"";
  if(!keyPattern.test(key)||!prompt||prompt.length>1000)return json(400,{error:"Valid developer key and image prompt required"});
  // Fixed prototype endpoint and text-to-image only; NVIDIA screening stays enabled.
  const r=await fetch(endpoint,{method:"POST",redirect:"error",signal:AbortSignal.timeout(115000),headers:{Authorization:"Bearer "+key,"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify({model_mode:"text2image",prompt,resolution:"480_1_1"})});
  if(r.status===202)return json(503,{error:"NVIDIA generation still pending; no automatic resubmission",code:202});
  if(!r.ok)return json([400,401,402,403,422,429].includes(r.status)?r.status:502,{error:"NVIDIA image endpoint returned HTTP "+r.status,code:r.status});
  const result=await r.json();
  const image=typeof result?.b64_image==="string"?result.b64_image.replace(/^data:image\/jpeg;base64,/,"").replace(/\s/g,""):null;
  if(typeof image!=="string"||image.length>2500000||!/^\/9j\/[A-Za-z0-9+/]+={0,2}$/.test(image))return json(502,{error:"No supported JPEG returned by image endpoint"});
  return json(200,{b64_image:image,model:MODEL});

 }catch{return json(503,{error:"NVIDIA relay temporarily unavailable"})}
});