import worker from './worker.js';
const store = new Map();
const metaStore = new Map();
const env = { ADMIN_TOKEN: 'test-token-123456', FB_KV: {
  async get(k){ return store.has(k)?store.get(k):null; },
  async put(k,v,opts){ store.set(k,String(v)); if(opts&&opts.metadata) metaStore.set(k,opts.metadata); },
  async delete(k){ store.delete(k); metaStore.delete(k); },
  async list({prefix,limit=1000,cursor}){ const all=[...store.keys()].filter(k=>k.startsWith(prefix)); const off=cursor?parseInt(cursor,10):0;
    const page=all.slice(off,off+limit); const done=off+page.length>=all.length;
    return { keys:page.map(name=>({name,metadata:metaStore.get(name)})), list_complete:done, cursor:done?undefined:String(off+page.length) }; }
}};
let pass=0, fail=0; const ok=(c,n)=>{ c?pass++:fail++; console.log((c?'PASS ':'FAIL ')+n); };
const post=(path,body,headers={})=>worker.fetch(new Request('https://x'+path,{method:'POST',headers:{'Content-Type':'application/json',...headers},body:JSON.stringify(body)}),env);
let r=await worker.fetch(new Request('https://x/health'),env); ok((await r.json()).ok,'health');
r=await post('/feedback',{type:'bug',content:'点抽卡没反应 <script>alert(1)</script>',idem:'abc-1',client:'c1',queryKey:'qk123456',version:'8.3.137',theme:'fresh',screen:'390x844'});
let d=await r.json(); ok(d.ok && /^FB-/.test(d.receipt),'submit receipt '+d.receipt);
const rc=d.receipt;
r=await post('/feedback',{type:'bug',content:'重复',idem:'abc-1',client:'c1',queryKey:'qk123456'}); d=await r.json(); ok(d.ok&&d.duplicate&&d.receipt===rc,'idempotent no duplicate');
r=await post('/feedback',{type:'wish',content:'',idem:'x2'}); ok(r.status===400,'empty rejected');
r=await worker.fetch(new Request('https://x/feedback/'+rc+'?key=wrong'),env); ok(r.status===403,'query key guard');
r=await worker.fetch(new Request('https://x/admin/api/list'),env); ok(r.status===403,'admin guard');
r=await worker.fetch(new Request('https://x/admin/api/list',{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.ok&&d.items.length===1&&d.items[0].content.includes('没反应')&&!('queryHash' in d.items[0]),'admin list sees feedback, no hash leak');
r=await post('/admin/api/reply',{receipt:rc,reply:'下版修'}, {Authorization:'Bearer test-token-123456'}); ok((await r.json()).ok,'admin reply');
r=await worker.fetch(new Request('https://x/feedback/'+rc+'?key=qk123456'),env); d=await r.json(); ok(d.ok&&d.reply==='下版修'&&d.status==='replied','player sees reply');
r=await worker.fetch(new Request('https://x/admin'),env); const html=await r.text(); ok(html.includes('反馈论坛')&&html.includes('esc(msg.content)'),'admin page escapes');

// multi-round: author second reply appends, player follows up, author replies again
r=await post('/admin/api/reply',{receipt:rc,reply:'再补一句'}, {Authorization:'Bearer test-token-123456'}); ok((await r.json()).ok,'admin second reply');
r=await post('/feedback/'+rc+'/reply',{key:'wrong',content:'接着说'}); ok(r.status===403,'player followup key guard');
r=await post('/feedback/'+rc+'/reply',{key:'qk123456',content:'还是不行，点了没反应',idem:'f1'}); d=await r.json(); ok(d.ok&&d.messages.length===4&&d.messages[3].role==='player','player followup appended');
r=await post('/feedback/'+rc+'/reply',{key:'qk123456',content:'还是不行，点了没反应',idem:'f1'}); d=await r.json(); ok(d.ok&&d.duplicate&&d.messages.length===4,'followup idempotent');
r=await post('/admin/api/reply',{receipt:rc,reply:'这次修好了'}, {Authorization:'Bearer test-token-123456'}); ok((await r.json()).ok,'admin third reply');
r=await worker.fetch(new Request('https://x/feedback/'+rc+'?key=qk123456'),env); d=await r.json();
ok(d.messages.length===5&&d.messages.filter(m=>m.role==='author').length===3&&d.reply==='这次修好了','thread 5 msgs, latest reply compat');
r=await worker.fetch(new Request('https://x/admin/api/list',{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.items[0].msgCount===5&&d.total===1&&!('idems' in d.items[0])&&!('queryHash' in d.items[0]),'admin list summary via index, no leak');
r=await worker.fetch(new Request('https://x/admin'),env); const html2=await r.text(); ok(html2.includes('postsHtml')&&html2.includes('新的一楼'),'admin renders thread');
// v909: item detail + pagination + list subrequest budget with 60 threads
r=await worker.fetch(new Request('https://x/admin/api/item?receipt='+rc,{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.ok&&d.item.messages.length===5&&!('queryHash' in d.item),'admin item detail thread');
r=await worker.fetch(new Request('https://x/admin/api/item?receipt=FB-XXXXXX',{headers:{Authorization:'Bearer test-token-123456'}}),env); ok(r.status===404,'admin item 404');
let gets=0; const origGet=env.FB_KV.get.bind(env.FB_KV); env.FB_KV.get=async k=>{gets++;return origGet(k);};
for(let i=0;i<59;i++){ await post('/feedback',{type:'other',content:'批量反馈 '+i,idem:'bulk-'+i,client:'cb'+i,queryKey:'qk12345'+i},{'CF-Connecting-IP':'10.1.0.'+i}); }
gets=0;
r=await worker.fetch(new Request('https://x/admin/api/list?limit=20&offset=0',{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.ok&&d.total===60&&d.items.length===20&&d.nextOffset===20,'list pagination 60 total');
ok(gets<=2,'list reads index once (+auth fail counter), KV gets='+gets+' (no N+1)');
r=await worker.fetch(new Request('https://x/admin/api/list?limit=20&offset=40',{headers:{Authorization:'Bearer test-token-123456'}}),env); d=await r.json();
ok(d.items.length===20&&d.nextOffset===null,'list last page');

// ---- 7项修复扩测 ----
const AUTH={Authorization:'Bearer test-token-123456'};
const get=(path,headers={})=>worker.fetch(new Request('https://x'+path,{headers}),env);
// 4) queryKey>=8: 空/7位拒绝, 8位通过
r=await post('/feedback',{type:'bug',content:'没密钥',idem:'qk-empty',client:'cq1'}); ok(r.status===400,'queryKey empty rejected');
r=await post('/feedback',{type:'bug',content:'短密钥',idem:'qk-short',client:'cq2',queryKey:'1234567'}); ok(r.status===400,'queryKey 7 chars rejected');
r=await post('/feedback',{type:'bug',content:'刚好八位密钥',idem:'qk-ok8',client:'cq3',queryKey:'12345678'}); ok(r.status===200,'queryKey 8 chars accepted');
// 4) admin reply receipt 正则
for(const bad of ['bad','FB-abc123','FB-ABC12','FB-ABC1234','../fb:index']){ r=await post('/admin/api/reply',{receipt:bad,reply:'x'},{...AUTH,'CF-Connecting-IP':'10.0.0.1'}); ok(r.status===400,'admin reply receipt regex rejects '+bad); }
r=await post('/admin/api/reply',{reply:'x'},{...AUTH,'CF-Connecting-IP':'10.0.0.1'}); ok(r.status===400,'admin reply receipt missing 400');
r=await post('/admin/api/reply',{receipt:'FB-XXXXXX',reply:'x'},{...AUTH,'CF-Connecting-IP':'10.0.0.1'}); ok(r.status===404,'admin reply valid-format unknown 404');
// 4) 回执碰撞: 先生成已存在的 FB-AAAAAA, 应重试成 FB-BBBBBB 且不盖旧帖
store.set('fb:item:FB-AAAAAA',JSON.stringify({receipt:'FB-AAAAAA',created:1,type:'bug',content:'旧帖别盖我',status:'unread',messages:[{role:'player',content:'旧帖别盖我',at:1}]}));
const cryptoDesc=Object.getOwnPropertyDescriptor(globalThis,'crypto'); let rndCall=0;
Object.defineProperty(globalThis,'crypto',{value:{subtle:crypto.subtle,getRandomValues:a=>{a.fill(rndCall++===0?0:1);return a;}},configurable:true});
try{ r=await post('/feedback',{type:'bug',content:'碰撞测试新帖',idem:'collide-1',client:'cc1',queryKey:'qk123456'}); d=await r.json(); }
finally{ Object.defineProperty(globalThis,'crypto',cryptoDesc); }
ok(d.ok&&d.receipt==='FB-BBBBBB','receipt collision retries to FB-BBBBBB, got '+d.receipt);
ok(JSON.parse(store.get('fb:item:FB-AAAAAA')).content==='旧帖别盖我','collision did not overwrite old post');
// 3) 追评限流 20/小时 IP+回执; idem 重复不算; 换 IP 放行
r=await post('/feedback',{type:'other',content:'限流测试帖',idem:'rl-seed',client:'crl',queryKey:'qk123456'}); const rcRl=(await r.json()).receipt;
let rlOk=0; for(let i=0;i<20;i++){ r=await post('/feedback/'+rcRl+'/reply',{key:'qk123456',content:'追评'+i,idem:'rl-'+i},{'CF-Connecting-IP':'9.9.9.9'}); if(r.status===200)rlOk++; }
ok(rlOk===20,'reply rate: first 20 allowed ('+rlOk+')');
r=await post('/feedback/'+rcRl+'/reply',{key:'qk123456',content:'第21条',idem:'rl-21'},{'CF-Connecting-IP':'9.9.9.9'}); ok(r.status===429,'reply rate: 21st same IP+receipt 429');
r=await post('/feedback/'+rcRl+'/reply',{key:'qk123456',content:'追评0',idem:'rl-0'},{'CF-Connecting-IP':'9.9.9.9'}); d=await r.json(); ok(r.status===200&&d.duplicate,'reply rate: idem duplicate not blocked');
r=await post('/feedback/'+rcRl+'/reply',{key:'qk123456',content:'换个IP',idem:'rl-other'},{'CF-Connecting-IP':'8.8.8.8'}); ok(r.status===200,'reply rate: other IP allowed');
// 5) admin CORS 去 *: admin 成功/失败/预检无 ACAO, 公开接口保留 *
r=await get('/admin/api/list?limit=1',{...AUTH,'CF-Connecting-IP':'10.0.0.2'}); ok(r.status===200&&!r.headers.get('access-control-allow-origin'),'admin list no CORS *');
r=await get('/admin/api/list',{'CF-Connecting-IP':'10.0.0.3'}); ok(r.status===403&&!r.headers.get('access-control-allow-origin'),'admin 403 no CORS *');
r=await worker.fetch(new Request('https://x/admin/api/list',{method:'OPTIONS'}),env); ok(!r.headers.get('access-control-allow-origin'),'admin OPTIONS no CORS *');
r=await worker.fetch(new Request('https://x/feedback',{method:'OPTIONS'}),env); ok(r.headers.get('access-control-allow-origin')==='*','public OPTIONS keeps CORS *');
r=await get('/health'); ok(r.headers.get('access-control-allow-origin')==='*','health keeps CORS *');
// 5) 常量时间比较路径: 同长错令牌/异长错令牌都 403, 对的放行 (时序本身靠代码审查)
r=await get('/admin/api/list?limit=1',{Authorization:'Bearer test-token-123457','CF-Connecting-IP':'10.0.0.4'}); ok(r.status===403,'same-length wrong token 403');
r=await get('/admin/api/list?limit=1',{Authorization:'Bearer x','CF-Connecting-IP':'10.0.0.5'}); ok(r.status===403,'short wrong token 403');
// 5) admin 失败限流: 同 IP 10 次失败后 429 (对的也等窗口), 成功清零
let codes=[]; for(let i=0;i<10;i++){ r=await get('/admin/api/list',{Authorization:'Bearer wrong','CF-Connecting-IP':'1.2.3.4'}); codes.push(r.status); }
ok(codes.every(c=>c===403),'admin fail limit: first 10 failures 403');
r=await get('/admin/api/list',{Authorization:'Bearer wrong','CF-Connecting-IP':'1.2.3.4'}); ok(r.status===429&&!r.headers.get('access-control-allow-origin'),'admin fail limit: 11th 429 no CORS');
r=await get('/admin/api/list?limit=1',{...AUTH,'CF-Connecting-IP':'1.2.3.4'}); ok(r.status===429,'admin fail limit: correct token also waits window');
for(let i=0;i<9;i++) await get('/admin/api/list',{Authorization:'Bearer wrong','CF-Connecting-IP':'5.6.7.8'});
r=await get('/admin/api/list?limit=1',{...AUTH,'CF-Connecting-IP':'5.6.7.8'}); ok(r.status===200,'admin fail limit: 9 fails then correct ok');
for(let i=0;i<9;i++) await get('/admin/api/list',{Authorization:'Bearer wrong','CF-Connecting-IP':'5.6.7.8'});
r=await get('/admin/api/list?limit=1',{...AUTH,'CF-Connecting-IP':'5.6.7.8'}); ok(r.status===200,'admin fail limit: success cleared counter');
// 2) buildIndex cursor 循环 + 不截断: 独立 env, 每页只回 2 条模拟 KV 分页
function seedEnv(n,pageCap){ const st=new Map(); let listCalls=0;
  for(let i=0;i<n;i++){ const rc='FB-S'+String(i).padStart(5,'0');
    st.set('fb:item:'+rc,JSON.stringify({receipt:rc,created:i+1,updated:i+1,type:'other',content:'帖'+i,status:'unread',messages:[{role:'player',content:'帖'+i,at:i+1}]})); }
  const e={ADMIN_TOKEN:'test-token-123456',FB_KV:{async get(k){return st.has(k)?st.get(k):null;},async put(k,v){st.set(k,String(v));},async delete(k){st.delete(k);},
    async list({prefix,limit=1000,cursor}){ listCalls++; const all=[...st.keys()].filter(k=>k.startsWith(prefix)); const off=cursor?parseInt(cursor,10):0;
      const cap=Math.min(limit,pageCap); const page=all.slice(off,off+cap); const done=off+page.length>=all.length;
      return {keys:page.map(name=>({name})),list_complete:done,cursor:done?undefined:String(off+page.length)}; }}};
  return {e,st,calls:()=>listCalls}; }
let s1=seedEnv(5,2);
r=await worker.fetch(new Request('https://x/admin/api/list?limit=100&offset=0',{headers:AUTH}),s1.e); d=await r.json();
ok(d.ok&&d.total===5&&d.items.length===5,'buildIndex cursor loop finds all 5 (page=2)');
ok(s1.calls()>=3,'buildIndex looped list cursor, calls='+s1.calls());
let s2=seedEnv(1005,1000);
r=await worker.fetch(new Request('https://x/admin/api/list?limit=200&offset=1000',{headers:AUTH}),s2.e); d=await r.json();
ok(d.ok&&d.total===1005&&d.items.length===5&&d.nextOffset===null,'buildIndex no 1000 truncation, total='+d.total);
// 2) 重建索引接口
r=await post('/admin/api/rebuild-index',{},{...AUTH,'CF-Connecting-IP':'10.0.0.6'}); d=await r.json();
ok(r.status===200&&d.ok&&d.total>=60&&!r.headers.get('access-control-allow-origin'),'rebuild-index ok total='+d.total);
r=await post('/admin/api/rebuild-index',{},{'CF-Connecting-IP':'10.0.0.7'}); ok(r.status===403,'rebuild-index needs token');
// 7) admin reply idem: 同草稿重试不重复落楼
r=await get('/feedback/'+rc+'?key=qk123456'); const before=(await r.json()).messages.length;
r=await post('/admin/api/reply',{receipt:rc,reply:'idem 测试回复',status:'replied',idem:'adm-1'},{...AUTH,'CF-Connecting-IP':'10.0.0.8'}); ok((await r.json()).ok,'admin reply with idem ok');
r=await post('/admin/api/reply',{receipt:rc,reply:'idem 测试回复',status:'replied',idem:'adm-1'},{...AUTH,'CF-Connecting-IP':'10.0.0.8'}); d=await r.json(); ok(d.ok&&d.duplicate,'admin reply same idem duplicate');
r=await get('/feedback/'+rc+'?key=qk123456'); d=await r.json(); ok(d.messages.length===before+1,'admin idem retry did not append twice');
r=await get('/admin/api/item?receipt='+rc,{...AUTH,'CF-Connecting-IP':'10.0.0.8'}); d=await r.json(); ok(!('adminIdems' in d.item),'admin item no adminIdems leak');
// 1+6+7) admin 前端: 加载更多/nextOffset/total 统计/重建按钮/防重复提交
r=await get('/admin'); const html3=await r.text();
ok(html3.includes('loadMore')&&html3.includes('nextOffset')&&html3.includes('加载更多'),'admin frontend load-more via nextOffset');
ok(html3.includes('totalCount')&&html3.includes("getElementById('s-all').textContent=Math.max(totalCount"),'admin stats use API total');
ok(html3.includes('只看已加载'),'admin notes search/filter loaded-only');
ok(html3.includes('rebuildIndex')&&html3.includes('重建索引'),'admin rebuild-index button');
ok(html3.includes('if(saving)return')&&html3.includes('发送中…')&&html3.includes('finally'),'admin save global lock + sending + finally');
ok(html3.includes('saveReply(this)')&&html3.includes("mark(\\'seen\\',this)"),'admin save/mark pass button');
ok(html3.includes('saveIdemKey')&&html3.includes('body.idem=saveIdem'),'admin same-draft idem reuse');

// ---- v8.5.55 安全与免费层加固测试 ----
// 1) IP-only 主限流: 同一 IP 伪造 16 个不同 client，第 16 次必被 429 拦截
let ipOk=0;
for(let i=0;i<15;i++){ r=await post('/feedback',{type:'other',content:'防刷测试 '+i,idem:'iprl-'+i,client:'spoof-'+i,queryKey:'qk123456'},{'CF-Connecting-IP':'20.20.20.20'}); if(r.status===200)ipOk++; }
ok(ipOk===15,'IP-only rate limit: first 15 allowed ('+ipOk+')');
r=await post('/feedback',{type:'other',content:'第16次换client绕过',idem:'iprl-16',client:'spoof-16',queryKey:'qk123456'},{'CF-Connecting-IP':'20.20.20.20'});
ok(r.status===429,'IP-only rate limit blocks client spoofing on 16th');
// 2) Body 大小上限 16KB -> 413
r=await post('/feedback',{type:'bug',content:'A'.repeat(18000),idem:'big-1',client:'cbig',queryKey:'qk123456'},{'CF-Connecting-IP':'20.20.20.21'});
ok(r.status===413,'oversized body >16KB rejected with 413');
// 3) GET /feedback/:id 支持 X-Query-Key header 且 60次/小时限流
r=await get('/feedback/'+rc,{'X-Query-Key':'qk123456','CF-Connecting-IP':'20.20.20.22'}); d=await r.json();
ok(r.status===200&&d.ok,'GET /feedback/:id accepts X-Query-Key header');
let qHits=0; for(let i=0;i<59;i++){ r=await get('/feedback/'+rc,{'X-Query-Key':'qk123456','CF-Connecting-IP':'20.20.20.22'}); if(r.status===200)qHits++; }
ok(qHits===59,'GET /feedback/:id allows up to 60/hr');
r=await get('/feedback/'+rc,{'X-Query-Key':'qk123456','CF-Connecting-IP':'20.20.20.22'});
ok(r.status===429,'GET /feedback/:id blocks 61st query with 429');
// 4) buildIndex 使用 KV metadata，0 次额外 item get()
gets=0;
r=await post('/admin/api/rebuild-index',{},{...AUTH,'CF-Connecting-IP':'10.0.0.9'}); d=await r.json();
ok(r.status===200&&d.ok&&gets<=3,'rebuild-index uses KV metadata with minimal gets='+gets);
// 5) /admin 安全响应头 (CSP + X-Frame-Options)
r=await get('/admin');
ok(r.headers.get('x-frame-options')==='DENY'&&String(r.headers.get('content-security-policy')||'').includes("frame-ancestors 'none'"),'/admin sets CSP and X-Frame-Options DENY');

console.log(`worker multi-round: ${pass} PASS / ${fail} FAIL`); process.exit(fail?1:0);
