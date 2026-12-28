/* v8.5.51 团子动画根因+开关回归:素材钉旧提交/指针文本换线/变小圆待机重排/开关关停开恢复持久化/喂食不丢/彻底关不复活 */
const fs=require('fs');const path=require('path');
let JSDOM;try{({JSDOM}=require('jsdom'));}catch(e){({JSDOM}=require('../test-env/node_modules/jsdom'));}
const code=fs.readFileSync(path.join(__dirname,'..','index.js'),'utf8');
let p=0,f=0;const ok=(n,c)=>{console.log((c?'PASS ':'FAIL ')+n);c?p++:f++;};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function load(seed){
 const dom=new JSDOM('<!doctype html><html><head></head><body><div id="chat"></div></body></html>',{url:'http://localhost/',runScripts:'dangerously',pretendToBeVisual:true});
 const w=dom.window;w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}}));
 w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}};w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};
 w.SillyTavern={getContext:()=>({characters:[],chat:[],tags:[],tag_map:{}})};
 w.toastr={success(){},warning(){},error(){},info(){},clear(){},options:{}};w.eventOn=()=>{};w.eventEmit=()=>{};
 w.__fetchUrls=[];
 w.fetch=(url)=>{const u=String(url);w.__fetchUrls.push(u);
   if(u.includes('pet-')&&u.includes('.b64')){
     if(u.includes('cdn.jsdelivr.net'))return Promise.resolve({ok:true,text:()=>Promise.resolve('moved: pinned CDN commit 325fea0')});
     return Promise.resolve({ok:true,text:()=>Promise.resolve('UklGR'+'A'.repeat(3000))});
   }
   return Promise.reject(new Error('offline'));};
 if(seed)for(const k in seed)w.localStorage.setItem(k,seed[k]);
 const sc=w.document.createElement('script');sc.textContent=code;w.document.body.appendChild(sc);return w;
}
(async()=>{
 ok('素材双线路钉旧提交,不拉@main指针',code.includes('@325fea0c33128e2b86bdac40fcf434e2a00a61d1/assets/')&&code.includes('raw.githubusercontent.com/1066952783-coder/SillyTavern-Character-Gacha/325fea0c33128e2b86bdac40fcf434e2a00a61d1/assets/')&&!code.includes("Character-Gacha@main/assets/")&&!code.includes("Character-Gacha/main/assets/"));
 ok('指针文本不当动画图(代码断言)',code.includes("indexOf('UklGR')!==0"));
 const w=load();await sleep(400);
 const I=w.__gachaPetIdle950;
 ok('默认动画开且待机定时器排程',I.state().anim951===true&&I.state().timer===true);
 /* 素材加载:jsdelivr回指针文本应自动换raw钉住线路 */
 w.__fetchUrls.length=0;I.play('pat');await sleep(250);
 const spr=w.__fetchUrls.filter(u=>u.includes('pet-pat'));
 ok('指针文本后换第二条钉住线路拉真图',spr.length>=2&&spr.every(u=>u.includes('325fea0c33128e2b86bdac40fcf434e2a00a61d1')));
 /* 变小圆后待机重排(原根因) */
 w.__gachaPetIdleStyle175('capsule');await sleep(80);
 ok('变小圆贴边后待机定时器重排不永久停',I.state().capsule===true&&I.state().timer===true);
 /* 开关关 */
 w.__gachaPetOpen167();await sleep(80);
 ok('小窝设置有团子动画开关',w.document.getElementById('gacha-petwin167').innerHTML.includes('团子动画:开着'));
 w.__gachaPetAnimOn951();await sleep(50);
 ok('关后状态关+定时器清+标记落盘',I.state().anim951===false&&I.state().timer===false&&w.localStorage.getItem('gacha_pet_anim951')==='0'&&JSON.parse(w.localStorage.getItem('gacha_pet172')).animOn951===false);
 I.schedule(10);await sleep(80);
 ok('关着排程不空转',I.state().timer===false);
 const beforeFetch=w.__fetchUrls.filter(u=>u.includes('.b64')).length;
 I.play('pat');await sleep(80);
 ok('关着摸头不拉动画图',w.__fetchUrls.filter(u=>u.includes('.b64')).length===beforeFetch);
 const pet=w.__gachaPetInternals167.pet167();const inv0=pet.inv.biscuit,full0=pet.full;
 w.__gachaPetFeed167('biscuit');await sleep(80);
 ok('关着喂食照常扣食物涨饱腹',pet.inv.biscuit===inv0-1&&pet.full>full0);
 ok('小窝开关文案变关着',w.document.getElementById('gacha-petwin167').innerHTML.includes('团子动画:关着'));
 /* 开恢复 */
 w.__gachaPetAnimOn951();await sleep(50);
 ok('打开后恢复排程+标记落盘',I.state().anim951===true&&I.state().timer===true&&w.localStorage.getItem('gacha_pet_anim951')==='1');
 /* 刷新保持:新环境带旧标记启动 */
 const w2=load({gacha_pet_anim951:'0'});await sleep(400);
 ok('刷新后动画关保持且无待机定时器',w2.__gachaPetIdle950.state().anim951===false&&w2.__gachaPetIdle950.state().timer===false&&!!w2.document.getElementById('gacha-pet167'));
 /* 彻底关不复活 */
 w.__gachaPetOff167();await sleep(80);
 I.schedule(10);await sleep(80);
 ok('彻底关后不复活无定时器',!w.document.getElementById('gacha-pet167')&&I.state().timer===false);
 console.log(`\npet-anim-951: ${p} PASS / ${f} FAIL`);process.exit(f?1:0);
})();
