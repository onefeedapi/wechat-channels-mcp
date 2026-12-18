import {createInterface} from 'node:readline'
import {pathToFileURL} from 'node:url'

const name = 'wechat-channels-mcp'
const operations = {
  "search": [
    "wechat_channels.videos.search",
    "Search public videos",
    [
      "query",
      "cursor"
    ]
  ],
  "transcript": [
    "wechat_channels.videos.transcript.get",
    "Transcribe one share link",
    [
      "url"
    ]
  ],
  "poll": [
    "wechat_channels.videos.transcript.get",
    "Check a transcription job once",
    [
      "job"
    ]
  ]
}
const price = {type:'string', pattern:'^(0|[1-9][0-9]*)([.][0-9]{1,6})?$',description:'Approved maximum USD for this call'}
export const tools = [
  {name:'inspect',description:'Read pricing and parameters without a key or live query',
   inputSchema:{type:'object',properties:{operation:{type:'string',enum:Object.keys(operations)}},required:['operation'],additionalProperties:false}},
  ...Object.entries(operations).map(([name,[,description,fields]])=>({
    name,description:description+' · Paid request. Confirm cost before running.',
    inputSchema:{type:'object',properties:{max_price:price,...Object.fromEntries(fields.map(f=>[f,{type:'string',minLength:1}]))},
      required:['max_price',fields[0]],additionalProperties:false}
  }))
]

export async function run({name:tool,arguments:a},request=fetch,key=process.env.ONEFEED_API_KEY) {
  const schema=tools.find(t=>t.name===tool)?.inputSchema
  if(!schema || !a || typeof a!=='object' || schema.required.some(k=>!Object.hasOwn(a,k)) ||
     Object.keys(a).some(k=>!Object.hasOwn(schema.properties,k)||typeof a[k]!=='string'||!a[k].trim()))
    throw Error('Invalid arguments')
  const read=tool==='inspect'
  if(read && !Object.hasOwn(operations,a.operation)) throw Error('Unknown operation')
  if(!read && (!key || !new RegExp(price.pattern).test(a.max_price) || !(Number(a.max_price)>0)))
    throw Error('Set ONEFEED_API_KEY and a positive max_price')
  const headers={'Content-Type':'application/json','Accept':'application/json','X-Source':name}
  let args
  if(read) args={capability:operations[a.operation][0]}
  else {
    headers.Authorization='Bearer '+key
    const {max_price,...params}=a
    if(operations[tool][0].endsWith('.transcript.get')) params.view='full'
    args={capability:operations[tool][0],params,max_price,idempotency_key:crypto.randomUUID()}
  }
  const response=await request('https://onefeedapi.com/mcp',{method:'POST',headers,redirect:'error',
    signal:AbortSignal.timeout(150000),body:JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',
      params:{name:read?'describe':'call',arguments:args}})})
  if(!response.ok) throw Error('Request failed')
  const body=await response.json()
  if(!body.result?.content) throw Error('Missing response')
  return body.result
}

export async function handle(msg) {
  const {method,id}=msg
  if(id===undefined) return
  const base={id,jsonrpc:'2.0'}
  if(method==='initialize') return {...base,result:{protocolVersion:'2025-03-26',capabilities:{tools:{}},serverInfo:{name,version:'1.0.0'}}}
  if(method==='tools/list') return {...base,result:{tools}}
  if(method==='ping') return {...base,result:{}}
  if(method!=='tools/call') return {...base,error:{code:-32601,message:'Unknown method'}}
  try {return {...base,result:await run(msg.params)}}
  catch {return {...base,result:{isError:true,content:[{type:'text',text:'Check source, credentials, price cap and billing history before retrying.'}]}}}
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  for await(const line of createInterface({input:process.stdin})) {
    try {
      const reply=await handle(JSON.parse(line))
      if(reply) console.log(JSON.stringify(reply))
    } catch {console.log(JSON.stringify({jsonrpc:'2.0',id:null,error:{code:-32700,message:'Invalid message'}}))}
  }
}
