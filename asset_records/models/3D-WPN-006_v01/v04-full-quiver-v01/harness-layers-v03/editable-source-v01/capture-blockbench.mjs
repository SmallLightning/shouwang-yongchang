import { readFile, writeFile } from 'node:fs/promises';
const [port, script, output, model] = process.argv.slice(2);
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const page = targets.find(item => item.type === 'page');
if (!page) throw new Error('No Blockbench window');
const ws = new WebSocket(page.webSocketDebuggerUrl);
const queue = new Map();
let next = 1;
await new Promise((resolve,reject) => {
  ws.addEventListener('open',resolve,{once:true});
  ws.addEventListener('error',reject,{once:true});
});
ws.addEventListener('message', event => {
  const entry = JSON.parse(event.data);
  if (!entry.id || !queue.has(entry.id)) return;
  const [done, fail] = queue.get(entry.id);
  queue.delete(entry.id);
  if (entry.error) fail(Error(JSON.stringify(entry.error)));
  else done(entry.result);
});
const send = (method, params={}) => new Promise((resolve,reject) => {
  const id=next++;
  queue.set(id,[resolve,reject]);
  ws.send(JSON.stringify({id,method,params}));
});
try {
  const routine=await readFile(script,'utf8');
  const file=model ? {path:model,content:await readFile(model,'utf8')} : null;
  const expression=`(async (modelFile)=>{ return await (${routine}); })(${JSON.stringify(file)})`;
  const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
  if (output?.endsWith('.json')) {
    await writeFile(output,JSON.stringify(r.result.value,null,2)+'\n','utf8');
  } else console.log(JSON.stringify(r.result.value));
  if (output && !output.endsWith('.json')) {
    const snap=await send('Page.captureScreenshot',{format:'png',fromSurface:true});
    await writeFile(output, Buffer.from(snap.data,'base64'));
  }
} finally {
  ws.close();
}
