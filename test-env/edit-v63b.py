#!/usr/bin/env python3
# v8.3.63b 追加: 分类继续/重新/停止按钮不灵敏 + 占卜页上面不动
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.63';" in src and 'pendingClassify63' not in src
CL_ADD="追加修：继续/重新/停止分类按钮不灵敏——以前停止后当前批没停完时点继续/重新分类会被直接吞掉没反应、按钮还被禁用点不动，现在点继续会排队、停稳了自动接着跑，停止点下去立刻有反馈，按钮热区加大；占卜页上面老是不动——以前点命运签/塔罗/古代算卦切换会被误认成副API按钮，整块分类日志被塞进切换那一行把上面撑住不动，现在切换按钮不再劫持日志、日志只贴真副API按钮正下方，占卜页滚动也修顺。"
src=src.replace("v8.3.62（加强版）：",CL_ADD+"v8.3.62（加强版）：",1)
BLOCK=r'''
    // ================= v8.3.63b 分类按钮不灵敏 + 占卜页上面不动 =================
    /* 根因:
       1) 停止后 classifying 要等当前批 abort 回调才变 false, 这期间点继续/重新分类
          被守卫直接吞掉(或按钮 disabled 点不动), 看着像没反应;
          小窗停止按钮还被日志挤成竖条, 热区太小点不中(已在 v63 修日志不进小窗)。
       2) 占卜模式切换按钮 onclick 含 Fortune, 被点击捕获误认成副API按钮劫持日志锚点,
          整块分类日志塞进模式切换 flex 行, 上面被撑住/按钮拉成竖条, 滚动还被日志高度变化顶来顶去。 */
    function ensureV63bStyle(){
    var id='gacha-v63b-style',el=hostDoc.getElementById(id);
    if(!el){el=hostDoc.createElement('style');el.id=id;}
    el.textContent=
    'html body #gacha-modal{overflow-y:auto!important;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;touch-action:pan-y}'+
    'html body #gacha-modal button,html body #gacha-mini60 button{touch-action:manipulation;min-height:40px}'+
    'html body #gacha-api-log{contain:layout style;max-width:100%!important;box-sizing:border-box!important}'+
    'html body #gacha-modal [data-fortune60] button{min-height:44px}';
    if(hostDoc.head&&el.parentNode!==hostDoc.head)hostDoc.head.appendChild(el);
    return el;}
    try{ensureV63bStyle();}catch(e){}
    /* 日志锚点收紧: 只认真副API动作按钮, 模式切换/停止/翻牌绝不劫持 */
    findApiAnchor61=function(){
    if(miniOn63()&&hostWindow.__gachaClassifying)return null;
    var scope=miniOn63()?hostDoc.getElementById('gacha-mini60'):hostDoc.getElementById('gacha-modal');
    if(!scope)return null;
    var btns=scope.querySelectorAll('button'),i,b,oc;
    function bad(x){return /FortuneMode|StopClassify|ToggleMini|MiniClose|FateFlip|TarotFlip|ShakeStick|__gachaTab|MiniMode|MiniBig|MiniSave|MiniSkip/.test(x);}
    if(apiAnchor61.onclick&&!bad(apiAnchor61.onclick))
    for(i=0;i<btns.length;i++){b=btns[i];oc=String(b.getAttribute('onclick')||'');
    if(oc===apiAnchor61.onclick&&!b.closest('#gacha-api-log'))return rowAnchor63(b);}
    if(apiAnchor61.text)
    for(i=0;i<btns.length;i++){b=btns[i];
    if(String(b.textContent||'').replace(/\s+/g,' ').trim()===apiAnchor61.text&&!bad(String(b.getAttribute('onclick')||''))&&!b.closest('#gacha-api-log'))return rowAnchor63(b);}
    var lab=String((apiLog54[0]&&apiLog54[0].label)||apiAnchor61.label||'');
    var map=[[/分类|复核/,/ClassifyAll|RecheckSuspicious|ReclassifyAll|MiniAi61/],[/解签|运势/,/AiFortune|FortuneAi/],[/想梗|梗/,/MemeAi|AiMeme|__gachaMeme/],[/开场白/,/OpeningAi|AiOpening/],[/提炼|人设/,/Extract|Summarize/],[/选池/,/AiPool|PoolAi/],[/测试|连接/,/TestApi/],[/建议/,/MiniAiSuggest/]];
    for(var m=0;m<map.length;m++)if(map[m][0].test(lab)){
    for(i=0;i<btns.length;i++){b=btns[i];oc=String(b.getAttribute('onclick')||'');
    if(map[m][1].test(oc)&&!bad(oc)&&!b.closest('#gacha-api-log'))return rowAnchor63(b);}
    return null;}
    return null;};
    function rowAnchor63(b){
    try{var p=b.parentNode;
    if(p&&p!==hostDoc.body&&p.id!=='gacha-modal'&&p.children&&p.children.length<=4){
    var disp='';try{disp=hostWindow.getComputedStyle?hostWindow.getComputedStyle(p).display:'';}catch(e){}
    if(disp==='flex'||disp==='grid'||/display\s*:\s*(flex|grid)/.test(p.getAttribute&&p.getAttribute('style')||''))return p;
    }}catch(e){}
    return b;}
    /* 点击捕获纠正: 旧监听会把模式切换/停止误记为锚点, 本监听后注册后执行, 立刻纠回 */
    try{hostDoc.addEventListener('click',function(e){
    try{var b=e.target&&e.target.closest?e.target.closest('button'):null;if(!b)return;
    var oc=String(b.getAttribute('onclick')||'');
    if(/FortuneMode|StopClassify|ToggleMini|MiniClose|FateFlip|TarotFlip|ShakeStick/.test(oc)){
    apiAnchor61={onclick:'',text:'',label:String((apiLog54[0]&&apiLog54[0].label)||'')};
    try{renderApiLog54();}catch(err){}
    }}catch(err){}});}catch(e){}
    /* 分类按钮: 停止立刻反馈; 停止中点继续/重新 = 排队, 停稳自动跑, 不再吞点击 */
    var pendingClassify63=null,lastStop63=0;
    var origClassifyAll63=hostWindow.__gachaClassifyAll;
    hostWindow.__gachaClassifyAll=function(btn){
    if(hostWindow.__gachaClassifying){
    pendingClassify63={kind:'continue',btn:btn};
    toast(hostWindow.__gachaClassifyStop?'已排队：当前批停稳后自动继续分类，不用再点':'分类正在跑，已排队：跑完这轮自动继续没分过的','success');
    if(btn)btn.textContent='已排队继续分类…';
    return;}
    return origClassifyAll63(btn);};
    var origReclassify63=hostWindow.__gachaReclassifyAll;
    hostWindow.__gachaReclassifyAll=function(btn){
    if(hostWindow.__gachaClassifying){
    pendingClassify63={kind:'reclassify',btn:btn};
    hostWindow.__gachaStopClassify(btn);
    toast('已排队：先停当前分类，停稳后弹出全部重新分类确认','success');
    return;}
    return origReclassify63(btn);};
    var origStop63=hostWindow.__gachaStopClassify;
    hostWindow.__gachaStopClassify=function(btn){
    lastStop63=Date.now();
    if(!hostWindow.__gachaClassifying){
    toast('分类已经停了，点「批量 AI 分类」就能继续没分过的','success');
    try{openPanel();}catch(e){}
    return;}
    var r=origStop63(btn);
    try{hostDoc.querySelectorAll('button').forEach(function(b){
    var oc=String(b.getAttribute('onclick')||'');
    if(/StopClassify/.test(oc)){b.disabled=true;b.textContent='正在停止…';}
    if(/ClassifyAll/.test(oc)&&!/Reclassify/.test(oc)){b.disabled=false;b.textContent='停稳后继续分类（点我排队）';}
    });}catch(e){}
    return r;};
    setInterval(function(){
    try{ensureV63bStyle();
    /* 分类按钮永不禁用点不动: 跑着时点了排队, 文字明说状态 */
    var modal=hostDoc.getElementById('gacha-modal');
    if(modal&&!miniOn63())modal.querySelectorAll('button').forEach(function(b){
    var oc=String(b.getAttribute('onclick')||'');
    if(/__gachaClassifyAll\(/.test(oc)&&b.disabled){b.disabled=false;b.style.opacity='1';
    if(hostWindow.__gachaClassifying)b.textContent=hostWindow.__gachaClassifyStop?'停稳后继续分类（点我排队）':'分类正在跑（点我排队继续）';}
    });
    if(pendingClassify63&&!hostWindow.__gachaClassifying){
    var p=pendingClassify63;pendingClassify63=null;
    toast(p.kind==='reclassify'?'已停稳，继续全部重新分类':'已停稳，自动继续分类','success');
    if(p.kind==='reclassify')origReclassify63(p.btn);else origClassifyAll63(p.btn);
    }}catch(e){}},400);
    if(hostWindow.__gachaV63Internals){
    hostWindow.__gachaV63Internals.findApiAnchor61=findApiAnchor61;
    hostWindow.__gachaV63Internals.pendingClassify63=function(){return pendingClassify63;};
    hostWindow.__gachaV63Internals.lastStop63=function(){return lastStop63;};
    }

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.63',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.63.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.63'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.63.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))
mk=read('test-env/mock-test.js')
mk=mk.replace("cl53[0].feature.includes('小窗调大小')","cl53[0].feature.includes('小窗闪回')")
tests=r'''
 // ---- v8.3.63b 分类按钮+占卜锚点 ----
host.__gachaTab('fortune'); await sleep(50);
const modeBtn63 = [...host.document.querySelectorAll('#gacha-modal button')].find(b=>/FortuneMode/.test(b.getAttribute('onclick')||''));
assert(!!modeBtn63, 'v63b占卜模式切换按钮在');
modeBtn63.click(); await sleep(50);
host.__gachaApiLogOpen57(); V62.apiLogStart54('分类', 'test63b'); await sleep(40);
const log63b = host.document.getElementById('gacha-api-log');
assert(!log63b || !(log63b.previousElementSibling && /FortuneMode/.test(log63b.previousElementSibling.getAttribute('onclick')||'')),
  'v63b模式切换不劫持日志占卜上面不动');
host.__gachaApiLogClose(); await sleep(20);
// 停止中点继续 = 排队不吞点击
host.__gachaClassifying = true; host.__gachaClassifyStop = true;
host.__gachaClassifyAll(null); await sleep(20);
assert(!!V63.pendingClassify63(), 'v63b停止中点继续已排队');
host.__gachaClassifying = false; host.__gachaClassifyStop = false;
await sleep(700);
assert(!V63.pendingClassify63(), 'v63b停稳后排队自动执行');
// 没在跑点停止有反馈不装死
host.__gachaStopClassify(null); await sleep(30);
assert(V63.lastStop63() > 0, 'v63b停止按钮立刻反馈');
'''
anchor2=" // ---- v8.3.28 回退修复"
assert anchor2 in mk and 'v63b占卜模式' not in mk
mk=mk.replace(anchor2,tests+anchor2,1)
write('test-env/mock-test.js',mk)
print('v63b done')
