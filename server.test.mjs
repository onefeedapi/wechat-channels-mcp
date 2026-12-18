import test from 'node:test'
import assert from 'node:assert/strict'
import {tools,run,handle} from './server.mjs'
test('stdio discovery',async()=>{
  assert.deepEqual((await handle({id:1,method:'tools/list'})).result.tools,tools)
  assert.equal(await handle({method:'tools/call'}),undefined)
})
for(const {name,inputSchema} of tools.slice(1)) test(name,async()=>{
  const calls=[]
  const mock=async(url,o)=>{calls.push(o);return Response.json({result:{content:[]}})}
  await run({name:'inspect',arguments:{operation:name}},mock,'test')
  assert.equal(calls[0].headers.Authorization,undefined)
  const args={[inputSchema.required[1]]:'example',max_price:'0.02'}
  for(const invalid of [{...args,max_price:'0'},{...args,url_override:'no'}])
    await assert.rejects(run({name,arguments:invalid},mock,'test'))
  await assert.rejects(run({name,arguments:args},mock,''))
  await run({name,arguments:args},mock,'test')
  assert.equal(calls.length,2)
  assert.equal(JSON.parse(calls[1].body).params.arguments.max_price,'0.02')
  assert.equal(calls[1].headers.Authorization,'Bearer test')
})
