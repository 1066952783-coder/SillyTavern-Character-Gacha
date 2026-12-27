import worker from './worker.js';
const store = new Map();
const env = { ADMIN_TOKEN: 'test-token-123456', FB_KV: {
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
r=await worker.fetch(new Request('https://x/admin/api/list',{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.ok&&d.items.length===1&&d.items[0].content.includes('没反应')&&!('queryHash' in d.items[0]),'admin list sees feedback, no hash leak');
r=await post('/admin/api/reply',{receipt:rc,reply:'下版修'}, {Authorization:'Bearer test-token-123456'}); ok((await r.json()).ok,'admin reply');
r=await worker.fetch(new Request('https://x/feedback/'+rc+'?key=qk1'),env); d=await r.json(); ok(d.ok&&d.reply==='下版修'&&d.status==='replied','player sees reply');
r=await worker.fetch(new Request('https://x/admin'),env); const html=await r.text(); ok(html.includes('反馈论坛')&&html.includes('esc(msg.content)'),'admin page escapes');

// multi-round: author second reply appends, player follows up, author replies again
r=await post('/admin/api/reply',{receipt:rc,reply:'再补一句'}, {Authorization:'Bearer test-token-123456'}); ok((await r.json()).ok,'admin second reply');
r=await post('/feedback/'+rc+'/reply',{key:'wrong',content:'接着说'}); ok(r.status===403,'player followup key guard');
r=await post('/feedback/'+rc+'/reply',{key:'qk1',content:'还是不行，点了没反应',idem:'f1'}); d=await r.json(); ok(d.ok&&d.messages.length===4&&d.messages[3].role==='player','player followup appended');
r=await post('/feedback/'+rc+'/reply',{key:'qk1',content:'还是不行，点了没反应',idem:'f1'}); d=await r.json(); ok(d.ok&&d.duplicate&&d.messages.length===4,'followup idempotent');
r=await post('/admin/api/reply',{receipt:rc,reply:'这次修好了'}, {Authorization:'Bearer test-token-123456'}); ok((await r.json()).ok,'admin third reply');
r=await worker.fetch(new Request('https://x/feedback/'+rc+'?key=qk1'),env); d=await r.json();
ok(d.messages.length===5&&d.messages.filter(m=>m.role==='author').length===3&&d.reply==='这次修好了','thread 5 msgs, latest reply compat');
r=await worker.fetch(new Request('https://x/admin/api/list',{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.items[0].msgCount===5&&d.total===1&&!('idems' in d.items[0])&&!('queryHash' in d.items[0]),'admin list summary via index, no leak');
r=await worker.fetch(new Request('https://x/admin'),env); const html2=await r.text(); ok(html2.includes('postsHtml')&&html2.includes('新的一楼'),'admin renders thread');
// v909: item detail + pagination + list subrequest budget with 60 threads
r=await worker.fetch(new Request('https://x/admin/api/item?receipt='+rc,{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.ok&&d.item.messages.length===5&&!('queryHash' in d.item),'admin item detail thread');
r=await worker.fetch(new Request('https://x/admin/api/item?receipt=FB-XXXXXX',{headers:{Authorization:'Bearer test-token-123456'}}),env); ok(r.status===404,'admin item 404');
let gets=0; const origGet=env.FB_KV.get.bind(env.FB_KV); env.FB_KV.get=async k=>{gets++;return origGet(k);};
for(let i=0;i<59;i++){ await post('/feedback',{type:'other',content:'批量反馈 '+i,idem:'bulk-'+i,client:'cb'+i,queryKey:'qk'+i}); }
gets=0;
r=await worker.fetch(new Request('https://x/admin/api/list?limit=20&offset=0',{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.ok&&d.total===60&&d.items.length===20&&d.nextOffset===20,'list pagination 60 total');
ok(gets<=2,'list reads index once, KV gets='+gets+' (no N+1)');
r=await worker.fetch(new Request('https://x/admin/api/list?limit=20&offset=40',{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.items.length===20&&d.nextOffset===null,'list last page');
console.log(`worker multi-round: ${pass} PASS / ${fail} FAIL`); process.exit(fail?1:0);
