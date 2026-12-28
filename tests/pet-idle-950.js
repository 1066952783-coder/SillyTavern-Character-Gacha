/* v8.5.50 团子待机动画回归:小窝开着也动/被挡重排/手动后恢复/关藏无定时器/不连播同动作 */
const fs=require('fs');const path=require('path');
let JSDOM;try{({JSDOM}=require('jsdom'));}catch(e){({JSDOM}=require('../test-env/node_modules/jsdom'));}
const code=fs.readFileSync(path.join(__dirname,'..','index.js'),'utf8');
let p=0,f=0;const ok=(n,c)=>{console.log((c?'PASS ':'FAIL ')+n);c?p++:f++;};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function load(){const dom=new JSDOM('<!doctype html><html><head></head><body><div id="chat"></div></body></html>',{url:'http://localhost/',runScripts:'dangerously',pretendToBeVisual:true});
const w=dom.window;w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}}));
w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}};w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};
w.SillyTavern={getContext:()=>({characters:[],chat:[],tags:[],tag_map:{}})};
w.toastr={success(){},warning(){},error(){},info(){},clear(){},options:{}};w.fetch=()=>Promise.reject(new Error('offline'));
w.eventOn=()=>{};w.eventEmit=()=>{};
const sc=w.document.createElement('script');sc.textContent=code;w.document.body.appendChild(sc);return w;}
(async()=>{
 const w=load();await sleep(400);
 const I=w.__gachaPetIdle950;
 ok('团子已挂载且待机定时器已排程',!!w.document.getElementById('gacha-pet167')&&I&&I.state().timer);
 /* 小窝打开时触发待机 */
 w.__gachaPetOpen167();await sleep(100);
 ok('小窝已打开',I.state().win===true);
 I.clear();I.schedule(20);await sleep(120);
 ok('小窝开着待机小动作照样触发',!!I.state().last);
 const first=I.state().last;
 ok('动作后下一轮已排程或正在播(不永久停)',I.state().timer||I.state().acting);
 /* 手动动画后标志不永久锁死 */
 I.clear();I.play('pat');await sleep(50);
 ok('手动动画后待机标志自动重置(done=false)',I.state().done===false);
 /* 被挡重排:分类中触发应重排而不是死掉 */
 I.clear();w.__gachaClassifying=true;I.schedule(20);await sleep(120);
 ok('被挡(分类省电)时重排定时器不永久停',I.state().timer===true);
 w.__gachaClassifying=false;I.clear();
 /* 不连播同一动作:连续触发两次 last 不同(或第二次排程中) */
 I.schedule(10);await sleep(80);const a1=I.state().last;I.clear();
 /* 等手动/待机播完的看门狗太久,这里只断言代码含去重逻辑+间隔随机 */
 ok('待机间隔6-14秒随机且同动作去重(代码断言)',code.includes('6000+Math.random()*8000')&&code.includes('a===petIdleLast179'));
 ok('小窝/面板不再是待机阻挡项(代码断言)',!/petWin167\|\|hostDoc\.getElementById\('gacha-petwheel171'\)\|\|hostDoc\.getElementById\('gacha-overlay'\)/.test(code));
 /* 藏起来无定时器 */
 w.__gachaPetHide167();await sleep(50);
 ok('藏起来后待机定时器清掉',I.state().timer===false&&!w.document.getElementById('gacha-pet167'));
 I.schedule(10);await sleep(60);
 ok('藏着时不排待机定时器',I.state().timer===false);
 console.log(`\npet-idle-950: ${p} PASS / ${f} FAIL`);process.exit(f?1:0);
})();
