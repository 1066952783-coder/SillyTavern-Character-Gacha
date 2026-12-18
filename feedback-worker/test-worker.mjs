import worker from './worker.js';
const store = new Map();
const env = { ADMIN_TOKEN: 'test-token-123', FB_KV: {
  async get(k){ return store.has(k)?store.get(k):null; },
  async put(k,v){ store.set(k,String(v)); },
  async list({prefix}){ return { keys:[...store.keys()].filter(k=>k.startsWith(prefix)).map(name=>({name})) }; }
}};
let pass=0, fail=0; const ok=(c,n)=>{ c?pass++:fail++; console.log((c?'PASS ':'FAIL ')+n); };
const post=(path,body,headers={})=>worker.fetch(new Request('https://x'+path,{method:'POST',headers:{'Content-Type':'application/json',...headers},body:JSON.stringify(body)}),env);
let r=await worker.fetch(new Request('https://x/health'),env); ok((await r.json()).ok,'health');
r=await post('/feedback',{type:'bug',content:'点抽卡没反应 <script>alert(1)</script>',idem:'abc-1',client:'c1',queryKey:'qk1',version:'8.3.137',theme:'fresh',screen:'390x844'});
let d=await r.json(); ok(d.ok && /^FB-/.test(d.receipt),'submit receipt '+d.receipt);
const rc=d.receipt;
r=await post('/feedback',{type:'bug',content:'重复',idem:'abc-1',client:'c1',queryKey:'qk1'}); d=await r.json(); ok(d.ok&&d.duplicate&&d.receipt===rc,'idempotent no duplicate');
r=await post('/feedback',{type:'wish',content:'',idem:'x2'}); ok(r.status===400,'empty rejected');
r=await worker.fetch(new Request('https://x/feedback/'+rc+'?key=wrong'),env); ok(r.status===403,'query key guard');
r=await worker.fetch(new Request('https://x/admin/api/list'),env); ok(r.status===403,'admin guard');
r=await worker.fetch(new Request('https://x/admin/api/list',{headers:{Authorization:'Bearer test-token-123'}}),env); d=await r.json();
ok(d.ok&&d.items.length===1&&d.items[0].content.includes('没反应')&&!('queryHash' in d.items[0]),'admin list sees feedback, no hash leak');
r=await post('/admin/api/reply',{receipt:rc,reply:'下版修'}, {Authorization:'Bearer test-token-123'}); ok((await r.json()).ok,'admin reply');
r=await worker.fetch(new Request('https://x/feedback/'+rc+'?key=qk1'),env); d=await r.json(); ok(d.ok&&d.reply==='下版修'&&d.status==='replied','player sees reply');
r=await worker.fetch(new Request('https://x/admin'),env); const html=await r.text(); ok(html.includes('玩家反馈')&&html.includes('esc(it.content)'),'admin page escapes');
console.log(`worker test: ${pass} PASS / ${fail} FAIL`); process.exit(fail?1:0);
