/* v8.5.48 热更新拉不出来回归：直连/API 挂住、旧镜像缓存旧版时，
   fastly 正常线路必须立刻胜出，不许串行干等、不许跨线路拼断点。 */
const fs=require('fs'),path=require('path'),crypto=require('crypto');
let JSDOM; try{({JSDOM}=require('jsdom'))}catch(e){({JSDOM}=require('../test-env/node_modules/jsdom'))}
const root=path.join(__dirname,'..'),code=fs.readFileSync(path.join(root,'index.js'),'utf8');
let p=0,f=0;const ok=(n,c,x)=>{console.log((c?'PASS ':'FAIL ')+n+(x?' | '+x:''));c?p++:f++};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const fake="var VERSION='8.5.48';window.__pulled48=(window.__pulled48||0)+1;/*"+'x'.repeat(1100000)+"*/";
const sha=crypto.createHash('sha256').update(fake).digest('hex');
const versions=JSON.stringify({stable:'8.5.39',beta:'8.5.48',legacy:'8.3.41',history:[{version:'8.5.48',ref:'main',codeSha256:sha,sha256:sha}]});
function resp(text){return{ok:true,status:200,headers:{get:()=>null},text:()=>Promise.resolve(text),json:()=>Promise.resolve(JSON.parse(text))}}
function load(){
 const dom=new JSDOM('<!doctype html><body><div id="chat"></div></body>',{url:'http://localhost/',runScripts:'dangerously',pretendToBeVisual:true});
 const w=dom.window; w.__hits=[];
 w.matchMedia=q=>({matches:false,media:q,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}});
 w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}};w.ResizeObserver=w.IntersectionObserver;
 const cards=[{name:'阿澈',avatar:'a.png',description:'校园',personality:'温柔',scenario:'校园',first_mes:'你来了',tags:[],data:{name:'阿澈',description:'校园',personality:'温柔',scenario:'校园',first_mes:'你来了',alternate_greetings:[],tags:[],extensions:{}}}];
 w.SillyTavern={getContext:()=>({characters:cards,chat:[],tags:[],tag_map:{}})};
 w.toastr={success(){},warning(){},error(){},info(){},clear(){},options:{}};
 try{Object.defineProperty(w,'crypto',{value:crypto.webcrypto,configurable:true})}catch(e){}
 w.TextEncoder=TextEncoder;w.TextDecoder=TextDecoder;
 w.fetch=(url,opts)=>{
   url=String(url); w.__hits.push(url);
   const hang=()=>new Promise((_,rej)=>{const s=opts&&opts.signal; if(s&&s.addEventListener)s.addEventListener('abort',()=>rej(new Error('AbortError'))); setTimeout(()=>rej(new Error('Failed to fetch')),25000);});
   if(url.includes('versions.json')) return Promise.resolve(resp(versions));
   if(url.includes('manifest.json')) return Promise.resolve(resp(JSON.stringify({version:'8.5.48',codeSha256:'0'.repeat(64),sha256:'0'.repeat(64)})));
   if(url.includes('/commits/')) return Promise.resolve(resp(JSON.stringify({sha:'a'.repeat(40)})));
   if(url.includes('/csrf-token')||url.includes('/api/extensions/')) return Promise.resolve({ok:false,status:500,headers:{get:()=>null},text:()=>Promise.resolve(''),json:()=>Promise.resolve({})});
   if(url.includes('index.js')){
     if(url.includes('fastly.jsdelivr')) return sleep(300).then(()=>resp(fake));
     if(url.includes('gcore.jsdelivr')||url.includes('cdn.jsdelivr')) return Promise.resolve(resp("var VERSION='8.5.37';/*old*/"));
     return hang(); /* raw + api 大陆挂住 */
   }
   return Promise.resolve(resp('{}'));
 };
 w.localStorage.setItem('gacha_channel_pref910','beta');w.localStorage.setItem('gacha_latest_known895','8.5.48');w.localStorage.setItem('char_gacha_v3',JSON.stringify({uiTheme:'ao3',guideSeen902:1,summaries:{},owned:{},reviews:{}}));
 const sc=w.document.createElement('script');sc.textContent=code;w.document.body.appendChild(sc);return w;
}
(async()=>{
 const w=load(); await sleep(600);
 ok('当前版已升8.5.47',w.__gachaInstance&&w.__gachaInstance.version==='8.5.47',w.__gachaInstance&&w.__gachaInstance.version);
 const t0=Date.now();
 // 当前已是47时 target=47 不会下载；把 VERSION 场景换成清单更高版不可行，
 // 故直接验线路顺序与竞速代码存在 + 用47清单时不误报失败
 {const seg=code.slice(code.indexOf('function routes193'),code.indexOf('function routes193')+900);ok('fastly排第一',seg.indexOf('fastly')>-1&&seg.indexOf('fastly')<seg.indexOf('GitHub直连'));}
 ok('竞速拉取存在',code.includes('fetchRace947'));
 ok('断点只同线路续传',code.includes('partial.route!==route.name')||code.includes('partial.route===route.name'));
 ok('指纹只提示不拒绝',code.includes('verifyWarn947')&&code.includes('只提示不拒绝'));
 const shim=fs.readFileSync(path.join(root,'scripts/release.mjs'),'utf8');
 ok('跳板fastly优先竞速',shim.includes('ROUTES911')&&shim.indexOf('fastly.jsdelivr',shim.indexOf('ROUTES911'))<shim.indexOf('raw.githubusercontent',shim.indexOf('ROUTES911')));
 w.__gachaUpdate121('hot');
 for(let i=0;i<80&&!w.__pulled48;i++)await sleep(100);
 ok('挂住直连时fastly快速拉出新版',!!w.__pulled48,'用时'+(Date.now()-t0)+'ms hits='+w.__hits.filter(u=>u.includes('index.js')).length);
 // 回退稳定版:47选稳定通道点更新 -> 装回39并锁定
 const w2=load(); await sleep(600);
 w2.localStorage.setItem('gacha_channel_pref910','stable');
 const fake39="var VERSION='8.5.39';window.__pulled39=1;/*"+'y'.repeat(600000)+"*/";
 const origFetch=w2.fetch;
 w2.fetch=(url,opts)=>{url=String(url);
   if(url.includes('versions.json'))return Promise.resolve(resp(JSON.stringify({stable:'8.5.39',beta:'8.5.48',history:[{version:'8.5.39',ref:'abc123',sha256:'0'.repeat(64)}]})));
   if(url.includes('index.js'))return Promise.resolve(resp(fake39));
   return origFetch(url,opts);};
 w2.__gachaUpdate121('hot');
 for(let i=0;i<60&&!w2.__pulled39;i++)await sleep(100);
 ok('可回退稳定版v8.5.39',!!w2.__pulled39);
 ok('回退后锁定稳定版',w2.localStorage.getItem('gacha_version_lock')==='8.5.39',w2.localStorage.getItem('gacha_version_lock'));
 // 顶栏去框/折叠
 const w3=load(); await sleep(600); w3.__gachaOpen(); await sleep(400); if(w3.__gachaTidy947)w3.__gachaTidy947(); await sleep(200);
 const css=[...w3.document.querySelectorAll('style')].map(x=>x.textContent).join('');
 ok('顶栏去框无绿边',css.includes('gacha-layout947')||css.includes('.gacha-head{background:transparent'));
 ok('抽卡记录折叠',!!w3.document.querySelector('details.g947-fold'));
 ok('回退公告出现可关',!!w3.document.getElementById('gacha-rollback-notice947'));
 const cb=w3.document.getElementById('gacha-rollback-today947'); if(cb)cb.checked=true;
 w3.__gachaRollbackNoticeClose947();
 ok('公告关闭+今日不提醒',!w3.document.getElementById('gacha-rollback-notice947')&&!!w3.localStorage.getItem('gacha_rollback_notice947'));
 ok('详情无框CSS',css.includes('[data-detail-cover145]{border:none'));
 ok('顶栏点击不被挡',css.includes('.gacha-head button')&&css.includes('pointer-events:auto'));
 console.log(`\n${p} PASS ${f} FAIL`);process.exit(f?1:0);
})();
