#!/usr/bin/env python3
# v8.3.63c: 日志固定位置不乱蹦可关 + 团子旧定时器不闪回小窗
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.63';" in src and 'renderApiLogFixed63' not in src
CL_ADD="日志固定位置不乱蹦可关——以前日志贴着按钮走，切页/重渲染/锚点被劫持就到处蹦、还挤按钮行，现在日志永远固定在屏幕左下角同一个位置（小窗在右下角不打架），切页分类占卜都不动，点关闭这一轮绝不自己再弹出来，只留一个小小的重开按钮，下一轮新请求才再显示。"
src=src.replace("v8.3.62（加强版）：",CL_ADD+"v8.3.62（加强版）：",1)
BLOCK=r'''
    // ================= v8.3.63c 日志固定位置不乱蹦可关 =================
    /* 根因: 日志贴按钮下 => 锚点随切页/重渲染/误认按钮到处变, 日志跟着蹦+挤行+顶滚动。
       修: 日志永远固定左下角同一位置(body 顶层, 防收纳), 不随页面/按钮/小窗移动;
       关闭后本轮(分类没跑完)绝不重弹, 只留固定小重开钮; 下一轮新请求才再显示。 */
    function renderApiLogFixed63(){
    try{
    var pill=hostDoc.getElementById('gacha-api-log-reopen63');
    var el=hostDoc.getElementById('gacha-api-log');
    if(apiLogHidden54||(!apiLog54.length&&!apiLogForce57)){
    if(el)el.remove();apiLogSig56='';
    var showPill=apiLogHidden54&&(hostWindow.__gachaClassifying||apiLog54.some(function(x){return x.status==='sending';}));
    if(showPill){
    if(!pill){pill=hostDoc.createElement('button');pill.id='gacha-api-log-reopen63';
    pill.setAttribute('data-no-capture','1');pill.textContent='副API日志';
    pill.onclick=function(){hostWindow.__gachaApiLogOpen57();};
    pill.style.cssText='position:fixed;left:12px;bottom:12px;z-index:2147483645;border:1.5px solid rgba(227,192,127,.9);background:rgba(24,20,38,.94);color:#f6ecd2;border-radius:999px;padding:8px 14px;font-size:12.5px;font-weight:900;box-shadow:0 10px 26px rgba(20,12,40,.4);cursor:pointer;touch-action:manipulation;';
    hostDoc.body.appendChild(pill);}
    else if(pill.parentNode!==hostDoc.body)hostDoc.body.appendChild(pill);
    }else if(pill)pill.remove();
    return;}
    if(pill)pill.remove();
    if(!el){el=hostDoc.createElement('div');el.id='gacha-api-log';}
    el.setAttribute('data-no-capture','1');
    el.setAttribute('data-api-log','v61-anchor');
    el.setAttribute('data-fixed63','left-bottom');
    if(el.parentNode!==hostDoc.body)hostDoc.body.appendChild(el);
    el.style.cssText='position:fixed;left:12px;bottom:12px;z-index:2147483645;width:min(430px,calc(100vw - 24px));max-height:42dvh;overflow:hidden;box-sizing:border-box;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 12px;font-size:12.5px;text-align:left;box-shadow:0 14px 36px rgba(20,12,40,.45);contain:layout style;';
    var prog=apiLogProgress58();
    var sig=apiLogExpanded56+'|'+prog.text+'|'+apiLog54.slice(0,12).map(function(e){return e.t0+e.label+e.status+(e.detail||'');}).join('|');
    if(sig===apiLogSig56&&el.innerHTML){
    var secs=el.querySelectorAll('[data-api-sec]');
    apiLog54.slice(0,12).forEach(function(e,i){if(secs[i])secs[i].textContent=apiLogSec56(e);});
    return;}
    apiLogSig56=sig;
    var okN=apiLog54.filter(function(x){return x.status==='ok';}).length;
    var failN=apiLog54.filter(function(x){return x.status==='fail';}).length;
    var sendN=apiLog54.filter(function(x){return x.status==='sending';}).length;
    var head='<div style="display:flex;align-items:center;gap:7px;">'+
    '<span style="font-weight:900;flex:none;color:#f6ecd2;">副 API 日志</span>'+
    '<span style="flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;opacity:.92;">⏳ '+sendN+' · ✓ 成功 '+okN+' · ✕ 失败 '+failN+'</span>'+
    '<button onclick="window.__gachaApiLogToggle()" style="flex:none;min-height:36px;background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:999px;padding:3px 11px;font-size:12px;font-weight:900;cursor:pointer;touch-action:manipulation;">'+(apiLogExpanded56?'收起日志':'看日志')+'</button>'+
    '<button onclick="window.__gachaApiLogClose()" style="flex:none;min-height:36px;background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:999px;padding:3px 11px;font-size:12px;font-weight:900;cursor:pointer;touch-action:manipulation;">关闭</button></div>'+
    '<div data-api-progress="v61" style="margin-top:8px;font-size:12.5px;font-weight:800;color:'+prog.color+';">'+esc(prog.text)+'</div>'+
    '<div style="height:8px;border-radius:99px;background:rgba(255,255,255,.16);margin-top:5px;overflow:hidden;position:relative;">'+
    (prog.indeterminate
    ?'<div class="gacha-api-bar58" style="position:absolute;left:0;top:0;height:100%;width:32%;border-radius:99px;background:'+prog.color+';"></div>'
    :'<div style="height:100%;width:'+prog.pct+'%;border-radius:99px;background:'+prog.color+';transition:width .4s;"></div>')+
    '</div>';
    var body='';
    if(!apiLog54.length)body='<div style="margin-top:7px;opacity:.9;line-height:1.7;">还没有请求。点分类/想梗/写开场白/解签/AI选池后，这里逐条显示时间、累计秒数、成功失败和原因。日志固定在左下角，不会乱蹦，点关闭就关。</div>';
    else if(apiLogExpanded56)body='<div data-api-log-rows="v61" style="margin-top:7px;max-height:26dvh;overflow-y:auto;-webkit-overflow-scrolling:touch;font-family:ui-monospace,Menlo,Consolas,monospace;">'+apiLogRows60()+'</div>';
    el.innerHTML=head+body;
    }catch(e){}}
    renderApiLog54=renderApiLogFixed63;
    ['__gachaV54Internals','__gachaV56Internals','__gachaV58Internals','__gachaV59Internals','__gachaV60Internals','__gachaV61Internals','__gachaV62Internals','__gachaV63Internals'].forEach(function(k){if(hostWindow[k])hostWindow[k].renderApiLog54=renderApiLogFixed63;});
    /* 团子旧定时器闪回: 点团子后 320ms 的打开定时器若在刚切小窗后才触发, 不许把小窗闪回大窗 */
    var miniOpenedAt63=0;
    var origToggleMini63c=hostWindow.__gachaToggleMini;
    hostWindow.__gachaToggleMini=function(){var r=origToggleMini63c.apply(null,arguments);
    if(miniOn63())miniOpenedAt63=Date.now();return r;};
    var origGachaOpen63c=hostWindow.__gachaOpen;
    hostWindow.__gachaOpen=function(){
    if(miniOn63()&&Date.now()-miniOpenedAt63<700)return;
    return origGachaOpen63c.apply(null,arguments);};
    if(hostWindow.__gachaV63Internals)hostWindow.__gachaV63Internals.renderApiLogFixed63=renderApiLogFixed63;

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
for a,b in [
("assert(!!log60 && log60.getAttribute('data-api-log') === 'v61-anchor' && log60.previousElementSibling && /副 ?API/.test(log60.previousElementSibling.textContent || ''), '日志紧贴副API按钮正下方');",
 "assert(!!log60 && log60.getAttribute('data-fixed63') === 'left-bottom' && log60.parentNode === host.document.body && log60.style.position === 'fixed', '日志固定左下不乱蹦');"),
("assert(!!log61 && log61.getAttribute('data-api-log') === 'v61-anchor' && log61.previousElementSibling && /副 ?API/.test(log61.previousElementSibling.textContent || ''), 'v61重渲染后日志贴回按钮下');",
 "assert(!!log61 && log61.getAttribute('data-fixed63') === 'left-bottom' && log61.parentNode === host.document.body, 'v61重渲染后日志固定位置不动');"),
("assert(!!log61 && log61.previousElementSibling && /副 ?API/.test(log61.previousElementSibling.textContent || ''), 'v61切页回来日志还在按钮下不消失');",
 "assert(!!log61 && log61.getAttribute('data-fixed63') === 'left-bottom' && log61.style.left === '12px' && log61.style.bottom === '12px', 'v61切页回来日志固定左下不蹦');"),
]:
    assert a in mk,a
    mk=mk.replace(a,b)
tests=r'''
 // ---- v8.3.63c 日志固定可关 ----
host.__gachaApiLogOpen57(); V62.apiLogStart54('分类', 'fixed63'); await sleep(40);
let log63c = host.document.getElementById('gacha-api-log');
assert(!!log63c && log63c.parentNode === host.document.body && log63c.style.position === 'fixed' &&
  log63c.style.left === '12px' && log63c.style.bottom === '12px', 'v63c日志固定左下角');
host.__gachaTab('fortune'); await sleep(50); host.__gachaTab('classify'); await sleep(50);
log63c = host.document.getElementById('gacha-api-log');
assert(!!log63c && log63c.style.left === '12px' && log63c.style.bottom === '12px', 'v63c切页日志不乱蹦');
host.__gachaClassifying = true;
host.__gachaApiLogClose(); await sleep(30);
assert(!host.document.getElementById('gacha-api-log') && !!host.document.getElementById('gacha-api-log-reopen63'), 'v63c日志可关只留重开钮');
V62.apiLogStart54('分类', 'fixed63b'); await sleep(40);
assert(!host.document.getElementById('gacha-api-log'), 'v63c关闭后本轮不重弹');
host.__gachaClassifying = false;
host.document.getElementById('gacha-api-log-reopen63').click(); await sleep(40);
assert(!!host.document.getElementById('gacha-api-log'), 'v63c重开钮点开日志');
host.__gachaApiLogClose(); await sleep(20);
'''
anchor2=" // ---- v8.3.28 回退修复"
assert anchor2 in mk and 'v63c日志固定' not in mk
mk=mk.replace(anchor2,tests+anchor2,1)
write('test-env/mock-test.js',mk)
print('v63c done')
