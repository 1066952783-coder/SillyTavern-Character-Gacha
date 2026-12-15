#!/usr/bin/env python3
# v8.3.62: 小窗可调大小不回弹+大小窗互斥/日志只贴对应按钮下可关/星币守护牌/标签看清/字数全算/复核人设读取快
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.61';" in src and 'guardian62' not in src
FEATURE='小窗调大小不回弹大小窗互斥/日志只贴对应按钮可关/星币牌面/标签看清/字数全算/复核读取快'
CL=("v8.3.62（加强版）：小窗仔细重修——拖右下角/右边/下边都能调大小并记住（以前高度被样式锁死拖了没用），点小窗里任何按钮不再回弹大窗，小窗和大窗互斥只出现一个（小窗开着大窗必藏，大窗开着小窗必关，不再两个一起卡）；"
"副API日志不乱弹——只贴在点了的那个副API按钮正下方，分类日志绝不跑到占卜页挤解签按钮，当前页没有那个按钮就藏起来，点关闭后这一轮分类/发送没跑完绝不自己再弹出来；"
"今日运势守护牌（星币等小牌）换成专门的小牌面，牌名关键词完整不挤不竖排不截断；"
"标签看清——复核页大类/当前标签/框架标签、心情签、小窗标签全写死高对比底色字色，深色浅色主题都看得见；"
"字数检测修——总字数把人设+性格+场景+开场白+示例对话+世界书全算上，不再明明有世界书还报0字/检测不到；"
"复核标签和人设读取提速——同一张卡只读一次并缓存、重复点不重复请求、人设和世界书并行拉、请求超时不干等、复核页世界书条目只渲染前12条每条截断显示不再卡顿；稳定版公告保留——更新后公告不再消失，关闭只关这一次，下次打开还在。")
src=src.replace("var VERSION='8.3.61';","var VERSION='8.3.62';",1)
src=src.replace("var CHANGELOG = 'v8.3.61（加强版）：","var CHANGELOG = '"+CL+"v8.3.61（加强版）：",1)
# FALLBACK: insert 62 entry, demote old VERSION entry to 8.3.61
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.61', date: '2026-12-15', ref: 'v8.3.61', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
# --- 字数全算 ---
src=src.replace("var words = (card.description || '').length + (card.personality || '').length;",
"var words = (card.description||'').length+(card.personality||'').length+(card.scenario||'').length+(card.firstMes||'').length+(card.mesExample||'').length+(card.bookText||'').length;",1)
# mini personaLen 全算
src=src.replace("var personaLen = String(card.description || '').length + String(card.personality || '').length;",
"var personaLen = String(card.description||'').length+String(card.personality||'').length+String(card.scenario||'').length+String(card.firstMes||'').length+String(card.mesExample||'').length;",1)
# --- 星币守护小牌面 ---
src=src.replace("'<div style=\"flex:none;width:74px;height:118px;\">' + tarotFrontHtml(tf.card, c) + '</div>'",
"guardianCard62(tf.card, c)",1)
# --- 复核页标签加类名 ---
src=src.replace("return '<button style=\"padding:9px 16px;border-radius:999px;font-size:15px;font-weight:700;border:1px solid rgba(140,190,165,.55);' + (on ? 'background:linear-gradient(135deg,#3fae87,#7cc7a5);color:#fff;' : 'background:#fff;color:#3d5a4c;') + '\" onclick=\"window.__gachaSetBigCat(\\'' + t + '\\')\">' + t + '</button>';",
"return '<button class=\"g62-tag '+(on?'g62-on':'g62-off')+'\" style=\"padding:9px 16px;border-radius:999px;font-size:15px;font-weight:800;\" onclick=\"window.__gachaSetBigCat(\\'' + t + '\\')\">' + t + '</button>';",1)
src=src.replace("return '<button onclick=\"window.__gachaDelTag(\\'' + esc(k).replace(/'/g, \"\\\\'\") + '\\')\" style=\"border:0;cursor:pointer;display:inline-block;padding:5px 13px;margin:0 5px 6px 0;border-radius:999px;background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;font-weight:700;font-size:14px;\">' + esc(k) + ' ×</button>';",
"return '<button class=\"g62-tag g62-cur\" onclick=\"window.__gachaDelTag(\\'' + esc(k).replace(/'/g, \"\\\\'\") + '\\')\" style=\"cursor:pointer;display:inline-block;padding:6px 14px;margin:0 5px 6px 0;border-radius:999px;font-weight:800;font-size:14px;\">' + esc(k) + ' ×</button>';",1)
src=src.replace("return '<button style=\"padding:7px 13px;border-radius:999px;font-size:14px;border:1px solid rgba(140,190,165,.55);' + (on ? 'background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;font-weight:700;' : 'background:#fff;color:#3d5a4c;') + '\" onclick=\"window.__gachaToggleTag(\\'' + esc(t).replace(/'/g, \"\\\\'\") + '\\')\">' + esc(t) + '</button>';",
"return '<button class=\"g62-tag '+(on?'g62-cur':'g62-off')+'\" style=\"padding:7px 13px;border-radius:999px;font-size:14px;font-weight:800;\" onclick=\"window.__gachaToggleTag(\\'' + esc(t).replace(/'/g, \"\\\\'\") + '\\')\">' + esc(t) + '</button>';",1)
# 复核世界书渲染减负: 前12条, 每条截1500
src=src.replace("entries.slice(0, 30).map(function (e) { return section('📖 ' + esc(e.name), e.content, false); }).join('') +\n                (entries.length > 30 ? '<div style=\"' + S.note + '\">还有 ' + (entries.length - 30) + ' 条没显示</div>' : '');",
"entries.slice(0, 12).map(function (e) { return section('📖 ' + esc(e.name), String(e.content||'').slice(0,1500), false); }).join('') +\n                (entries.length > 12 ? '<div style=\"' + S.note + '\">还有 ' + (entries.length - 12) + ' 条没显示（防卡顿）</div>' : '');",1)

BLOCK=r'''
    // ================= v8.3.62 小窗/日志/守护牌/标签/字数/复核提速 =================
    function ensureV62Style(){
    var id='gacha-v62-style',el=hostDoc.getElementById(id);
    if(!el){el=hostDoc.createElement('style');el.id=id;}
    el.textContent=
    '#gacha-mini60{height:var(--gacha-mini-h62,auto)!important;max-height:min(92dvh,900px)!important;min-width:240px;min-height:180px}'+
    '#gacha-mini60 .gacha-mini60-body{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch}'+
    '#gacha-mini60 .gacha-mini60-resize{width:48px!important;height:48px!important;z-index:9;touch-action:none!important}'+
    '#gacha-mini60 .g62-edge-r{position:absolute;right:0;top:44px;bottom:48px;width:16px;cursor:ew-resize;touch-action:none;z-index:8}'+
    '#gacha-mini60 .g62-edge-b{position:absolute;left:0;right:48px;bottom:0;height:16px;cursor:ns-resize;touch-action:none;z-index:8}'+
    '#gacha-overlay.g62-mini-on{background:transparent!important;pointer-events:none!important}'+
    '#gacha-overlay.g62-mini-on #gacha-modal{display:none!important}'+
    '#gacha-modal .g62-tag{opacity:1!important;text-shadow:none!important}'+
    '#gacha-modal .g62-off{background:#ffffff!important;color:#24483a!important;border:1.5px solid #7fb89c!important}'+
    '#gacha-modal .g62-on{background:linear-gradient(135deg,#1f8a64,#35b183)!important;color:#ffffff!important;border:1.5px solid #1f8a64!important}'+
    '#gacha-modal .g62-cur{background:linear-gradient(135deg,#e86a4e,#d94f70)!important;color:#ffffff!important;border:1.5px solid #c94a5e!important}'+
    '#gacha-modal[data-gacha-theme="night"] .g62-off,#gacha-modal[data-gacha-theme="tarotnight"] .g62-off,#gacha-modal[data-gacha-theme="pwall"] .g62-off,#gacha-modal[data-gacha-theme="twitterdark"] .g62-off{background:#1d2a44!important;color:#f2f6ff!important;border-color:#8fb4e8!important}'+
    '#gacha-modal .gacha-mood-chip60[data-mood-on="0"]{background:#fff0f4!important;color:#6b2438!important;border:1.5px solid #e8a8bc!important}'+
    '#gacha-modal .gacha-mood-chip60[data-mood-on="1"]{background:linear-gradient(135deg,#d94f70,#e86a9a)!important;color:#ffffff!important;border:1.5px solid #c94a5e!important}'+
    '#gacha-mini60 .m61-chip{background:#e7f4ec!important;color:#1f5c40!important;border:1.5px solid #8fc7a8!important}'+
    '#gacha-mini60 .m61-libchip{background:#ffffff!important;color:#24483a!important;border:1.5px solid #8fc7a8!important}'+
    '#gacha-mini60 .m61-on{background:linear-gradient(135deg,#1f8a64,#35b183)!important;color:#ffffff!important}';
    if(hostDoc.head&&el.parentNode!==hostDoc.head)hostDoc.head.appendChild(el);
    return el;}
    try{ensureV62Style();}catch(e){}
    /* 守护小牌面: 专门小尺寸, 不再把整张塔罗塞进74px */
    function guardianCard62(card,c){
    var suit={'星币':'✪','圣杯':'♡','宝剑':'⚔','权杖':'♣'};var icon='☾',elem='';
    Object.keys(suit).forEach(function(k){if(String(card.zh||'').indexOf(k)>=0)icon=suit[k];});
    if(/星币/.test(card.zh||''))elem='土 · 实在与收获';else if(/圣杯/.test(card.zh||''))elem='水 · 情感与直觉';
    else if(/宝剑/.test(card.zh||''))elem='风 · 想法与决断';else if(/权杖/.test(card.zh||''))elem='火 · 热情与行动';
    var kw=String(card.keys||'').split(/[·、,，\s]+/).filter(Boolean).slice(0,2).join(' · ');
    return '<div data-guardian62="1" style="flex:none;width:86px;height:132px;box-sizing:border-box;background:linear-gradient(170deg,#fffdf4,#fdf3dc);border:1.5px solid '+(c.gold||'#c9a24f')+';border-radius:12px;box-shadow:inset 0 0 0 3px #fffdf4,inset 0 0 0 4px '+(c.line||'#e3d3a8')+',0 4px 12px rgba(120,90,30,.16);display:flex;flex-direction:column;align-items:center;padding:9px 6px 8px;text-align:center;color:#3a3226;">'+
    '<div style="font-size:10px;letter-spacing:2px;color:#a07c2e;font-weight:800;">守护牌</div>'+
    '<div style="width:42px;height:42px;margin:6px 0 4px;border:1.5px solid #c9a24f;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:22px;color:#8a6a1f;background:radial-gradient(circle at 35% 30%,#fff8e2,#f3e2b2);">'+icon+'</div>'+
    '<div style="font-size:14.5px;font-weight:900;line-height:1.3;word-break:break-all;">'+esc(card.zh||'')+'</div>'+
    (elem?'<div style="font-size:10.5px;color:#8a7a5f;margin-top:2px;">'+elem+'</div>':'')+
    (kw?'<div style="margin-top:auto;font-size:10.5px;font-weight:800;color:#7a5c14;background:#f7ead0;border:1px solid #e3d3a8;border-radius:999px;padding:2px 8px;max-width:100%;box-sizing:border-box;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">'+esc(kw)+'</div>':'')+
    '</div>';}
    /* ---- 日志: 只贴对应按钮 + 关闭后本轮不重弹 ---- */
    var logSuppress62=false;
    findApiAnchor61=function(){
    var scope=state.miniWindow?hostDoc.getElementById('gacha-mini60'):hostDoc.getElementById('gacha-modal');
    if(!scope)return null;
    var marked=scope.querySelector('[data-api-anchor61="1"]');
    if(marked&&!marked.closest('#gacha-api-log'))return marked;
    var btns=scope.querySelectorAll('button'),i,b;
    if(apiAnchor61.onclick)for(i=0;i<btns.length;i++){b=btns[i];if(String(b.getAttribute('onclick')||'')===apiAnchor61.onclick&&!b.closest('#gacha-api-log'))return b;}
    if(apiAnchor61.text)for(i=0;i<btns.length;i++){b=btns[i];if(String(b.textContent||'').replace(/\s+/g,' ').trim()===apiAnchor61.text&&!b.closest('#gacha-api-log'))return b;}
    var lab=String((apiLog54[0]&&apiLog54[0].label)||apiAnchor61.label||'');
    var map=[[/分类|复核/,/Classify|Recheck/],[/解签|运势/,/Fortune|AiFortune/],[/想梗|梗/,/Meme/],[/开场白/,/Opening/],[/提炼|人设/,/Extract|Summarize/],[/选池/,/Pool/],[/测试|连接/,/TestApi/],[/建议/,/MiniAiSuggest/]];
    for(var m=0;m<map.length;m++)if(map[m][0].test(lab)){
    for(i=0;i<btns.length;i++){b=btns[i];if(map[m][1].test(String(b.getAttribute('onclick')||''))&&!b.closest('#gacha-api-log'))return b;}
    return null;}
    return null;};
    var origLogStart62=apiLogStart54;
    apiLogStart54=function(label,summary){
    var wasBusy62=!!hostWindow.__gachaClassifying;
    if(logSuppress62&&!wasBusy62)logSuppress62=false;
    var e={label:label,model:state.api.model||'(没填模型)',t0:Date.now(),status:'sending',detail:'',summary:summary||''};
    apiLog54.unshift(e);apiLog54=apiLog54.slice(0,30);
    if(!logSuppress62){apiLogHidden54=false;apiLogCollapsed58=false;apiLogExpanded56=true;apiLogForce57=true;}
    apiLogSig56='';
    if(apiLogAutoTimer58){clearTimeout(apiLogAutoTimer58);apiLogAutoTimer58=null;}
    renderApiLog54();
    if(!apiLogTimer54)apiLogTimer54=setInterval(function(){
    if(apiLog54.some(function(x){return x.status==='sending';})||hostWindow.__gachaClassifying)renderApiLog54();
    else{clearInterval(apiLogTimer54);apiLogTimer54=null;logSuppress62=false;}
    },500);
    return e;};
    hostWindow.__gachaApiLogClose=function(){
    logSuppress62=!!hostWindow.__gachaClassifying;apiLogHidden54=true;apiLogCollapsed58=true;apiLogForce57=false;apiLogExpanded56=false;apiLogSig56='';
    var el=hostDoc.getElementById('gacha-api-log');if(el)el.remove();};
    hostWindow.__gachaApiLogHide=hostWindow.__gachaApiLogClose;
    hostWindow.__gachaApiLogOpen57=function(){logSuppress62=false;apiLogHidden54=false;apiLogCollapsed58=false;apiLogForce57=true;apiLogExpanded56=true;apiLogSig56='';renderApiLog54();};
    /* ---- 小窗: 大小真可调 + 大小窗互斥 + 不回弹 ---- */
    function miniApplyPos62(el){
    var p=state.miniPos60||{},vw=hostWindow.innerWidth||390,vh=hostWindow.innerHeight||700;
    var w=Math.max(240,Math.min(p.w||Math.min(330,Math.round(vw*0.86)),vw-8));
    var x=p.x!=null?p.x:vw-w-8,y=p.y!=null?p.y:Math.max(8,vh-430);
    x=Math.max(4,Math.min(x,vw-w-4));y=Math.max(4,Math.min(y,vh-90));
    el.style.left=x+'px';el.style.top=y+'px';el.style.width=w+'px';
    if(p.h)el.style.setProperty('--gacha-mini-h62',Math.max(200,Math.min(p.h,vh-y-8))+'px');
    else el.style.removeProperty('--gacha-mini-h62');
    el.dataset.pos62=JSON.stringify(state.miniPos60||{});}
    function miniEdges62(el){
    if(!el.querySelector('.g62-edge-r')){var r=hostDoc.createElement('div');r.className='g62-edge-r';r.setAttribute('data-mini-resize62','r');el.appendChild(r);}
    if(!el.querySelector('.g62-edge-b')){var b=hostDoc.createElement('div');b.className='g62-edge-b';b.setAttribute('data-mini-resize62','b');el.appendChild(b);}}
    bindMiniDrag61=function(el){
    if(el.dataset.bound62)return;el.dataset.bound62='1';
    var drag=null,raf=0;
    function apply(){raf=0;if(!drag)return;
    el.style.left=drag.x+'px';el.style.top=drag.y+'px';el.style.width=drag.w+'px';
    el.style.setProperty('--gacha-mini-h62',drag.h+'px');}
    function queue(){if(!raf)raf=(hostWindow.requestAnimationFrame||function(f){return setTimeout(f,16);})(apply);}
    el.addEventListener('pointerdown',function(e){
    try{
    var corner=e.target.closest&&e.target.closest('[data-mini-resize61]');
    var edge=e.target.closest&&e.target.closest('[data-mini-resize62]');
    var head=e.target.closest&&e.target.closest('[data-mini-drag61]');
    if(!corner&&!edge&&!head)return;
    if(e.target.closest('button,input,textarea,select,a'))return;
    var rect=el.getBoundingClientRect();
    drag={mode:corner?'both':(edge?edge.getAttribute('data-mini-resize62'):'move'),
    sx:e.clientX,sy:e.clientY,x0:rect.left,y0:rect.top,w0:rect.width,h0:rect.height,
    x:rect.left,y:rect.top,w:rect.width,h:rect.height};
    miniDragging61=true;
    if(el.setPointerCapture)try{el.setPointerCapture(e.pointerId);}catch(err){}
    e.preventDefault();e.stopPropagation();
    }catch(err){}});
    el.addEventListener('pointermove',function(e){
    if(!drag)return;
    var dx=e.clientX-drag.sx,dy=e.clientY-drag.sy;
    var vw=hostWindow.innerWidth||390,vh=hostWindow.innerHeight||700;
    if(drag.mode==='move'){drag.x=Math.max(4,Math.min(drag.x0+dx,vw-drag.w-4));drag.y=Math.max(4,Math.min(drag.y0+dy,vh-90));}
    else{
    if(drag.mode==='both'||drag.mode==='r')drag.w=Math.max(240,Math.min(drag.w0+dx,vw-drag.x-4));
    if(drag.mode==='both'||drag.mode==='b')drag.h=Math.max(200,Math.min(drag.h0+dy,vh-drag.y-8));}
    queue();});
    function end(){if(!drag)return;
    state.miniPos60={x:Math.round(drag.x),y:Math.round(drag.y),w:Math.round(drag.w),
    h:drag.mode==='move'?((state.miniPos60||{}).h||0):Math.round(drag.h)};
    drag=null;miniDragging61=false;
    try{saveState();}catch(e){}
    el.dataset.pos61=JSON.stringify(state.miniPos60||{});el.dataset.pos62=el.dataset.pos61;}
    el.addEventListener('pointerup',end);el.addEventListener('pointercancel',end);};
    function enforceMini62(){
    try{ensureV62Style();
    var on=state.miniEnabled!==false&&!!state.miniWindow;
    var ov=hostDoc.getElementById('gacha-overlay');
    var el=hostDoc.getElementById('gacha-mini60');
    if(on){
    if(ov){ov.classList.add('gacha-mini60-on');ov.classList.add('g62-mini-on');ov.classList.remove('gacha-mini59');
    ov.setAttribute('data-mini60','mini');}
    if(!el&&ov)renderMini60();
    el=hostDoc.getElementById('gacha-mini60');
    if(el){miniEdges62(el);bindMiniDrag61(el);
    if(!miniDragging61&&el.dataset.pos62!==JSON.stringify(state.miniPos60||{}))miniApplyPos62(el);}
    }else{
    if(el)el.remove();
    if(ov){ov.classList.remove('gacha-mini60-on');ov.classList.remove('g62-mini-on');ov.setAttribute('data-mini60','big');}
    }}catch(e){}}
    var origRenderMini62=renderMini60;
    renderMini60=function(){var r=origRenderMini62.apply(null,arguments);enforceMini62();return r;};
    if(hostWindow.__gachaV61Internals)hostWindow.__gachaV61Internals.renderMini60=renderMini60;
    if(hostWindow.__gachaV60Internals)hostWindow.__gachaV60Internals.renderMini60=renderMini60;
    var origOpenPanel62=openPanel;
    openPanel=function(){
    var miniOn=state.miniEnabled!==false&&!!state.miniWindow;
    var ov0=hostDoc.getElementById('gacha-overlay');
    if(miniOn&&ov0)ov0.style.visibility='hidden';
    var r;
    try{r=origOpenPanel62.apply(null,arguments);}finally{
    var ov=hostDoc.getElementById('gacha-overlay');
    if(ov)ov.style.visibility='';
    enforceMini62();
    try{if((apiLog54.length||apiLogForce57)&&!apiLogHidden54&&!logSuppress62)renderApiLog54();}catch(e){}
    }
    return r;};
    hostWindow.__gachaToggleMini=function(){
    if(state.miniEnabled===false){toast('小窗功能已在设置里关掉，去设置页打开');return;}
    state.miniWindow=!state.miniWindow;saveState();miniSig61='';
    if(state.miniWindow){if(!hostDoc.getElementById('gacha-overlay'))openPanel();renderMini60();toast('已切真小窗：拖标题挪位置，拖右下角/右边/下边调大小');}
    else{enforceMini62();openPanel();}};
    hostWindow.__gachaMiniClose60=function(){state.miniWindow=false;saveState();miniSig61='';enforceMini62();openPanel();};
    setInterval(enforceMini62,900);
    /* ---- 人设/世界书读取: 缓存+去重+并行+超时, 复核不重复拉 ---- */
    var enrichInflight62={},enrichDone62={};
    function fetchTimeout62(url,opt,ms){
    return new Promise(function(resolve){
    var done=false,t=setTimeout(function(){if(!done){done=true;resolve(null);}},ms||4500);
    try{fetch(url,opt).then(function(r){return r&&r.ok?r.json():null;})
    .then(function(j){if(!done){done=true;clearTimeout(t);resolve(j);}})
    .catch(function(){if(!done){done=true;clearTimeout(t);resolve(null);}});}
    catch(e){clearTimeout(t);resolve(null);}});}
    var origEnrich62=enrichCard;
    enrichCard=function(card,done){
    done=done||function(){};
    if(!card){done();return;}
    var key=card.id||card.avatar||card.name;
    try{var s56=enrichedCache56[key];
    if(s56){['description','personality','scenario','firstMes','mesExample','worldName','bookText','bookEntries'].forEach(function(k){if(!card[k]&&s56[k])card[k]=s56[k];});}}catch(e){}
    if(enrichDone62[key]&&cardText55(card)>0){done();return;}
    if(enrichInflight62[key]){enrichInflight62[key].push(done);return;}
    enrichInflight62[key]=[done];
    var finish=function(){
    var cbs=enrichInflight62[key]||[];delete enrichInflight62[key];
    if(cardText55(card)>0)enrichDone62[key]=1;
    cbs.forEach(function(cb){try{cb();}catch(e){}});};
    /* 本地上下文先合并(快), 有字且世界书齐就不发请求 */
    try{var ctx=hostWindow.SillyTavern&&hostWindow.SillyTavern.getContext();
    if(ctx&&ctx.characters){var ch=null;
    if(card.avatar)for(var i=0;i<ctx.characters.length;i++)if(ctx.characters[i]&&ctx.characters[i].avatar===card.avatar){ch=ctx.characters[i];break;}
    if(!ch)ch=ctx.characters[card.index];
    if(ch)mergeCard56(card,ch);}}catch(e){}
    var needCard=cardText55(card)<=0;
    var needBook=!!card.worldName&&!card.bookText;
    if(!needCard&&!needBook){finish();return;}
    csrf56(function(tok){
    var jobs=[];
    if(needCard)jobs.push(fetchTimeout62(hostWindow.location.origin+'/api/characters/get',
    {method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':tok||''},
    body:JSON.stringify({avatar_url:card.avatar||card.id})},4500)
    .then(function(d){mergeCard56(card,d);}));
    if(needBook||card.worldName)jobs.push(new Promise(function(res){
    var called=false;var t=setTimeout(function(){if(!called){called=true;res();}},4500);
    fetchWorldbook(card,function(){if(!called){called=true;clearTimeout(t);res();}});}));
    Promise.all(jobs).then(function(){
    /* 卡接口带回世界书名但还没条目时再补一次 */
    if(card.worldName&&!card.bookText){
    var called=false;var t=setTimeout(function(){if(!called){called=true;finish();}},3000);
    fetchWorldbook(card,function(){if(!called){called=true;clearTimeout(t);finish();}});
    }else finish();});
    });};
    if(hostWindow.__gachaV55Internals)hostWindow.__gachaV55Internals.enrichCard=enrichCard;
    if(hostWindow.__gachaV56Internals)hostWindow.__gachaV56Internals.enrichCard=enrichCard;
    /* 复核/加载: 只 enrich 一次(enrich 已含世界书), 不再串行重复 fetchWorldbook; 内容没变不重渲染 */
    hostWindow.__gachaReview=function(){
    if(!detailCard)return;
    reviewMode=true;openPanel();
    var card=detailCard,before=cardText55(card)+(card.bookEntries?card.bookEntries.length:0);
    enrichCard(card,function(){
    var after=cardText55(card)+(card.bookEntries?card.bookEntries.length:0);
    if(detailCard===card&&reviewMode&&after!==before)openPanel();});};
    hostWindow.__gachaLoadBook=function(btn){
    if(!detailCard)return;
    if(btn){btn.disabled=true;btn.textContent='加载中…';}
    var card=detailCard;delete enrichDone62[card.id];
    enrichCard(card,function(){
    if(detailCard===card)openPanel();
    toast((card.bookEntries&&card.bookEntries.length)?'读到世界书 '+card.bookEntries.length+' 条':'没读到世界书条目，人设可能全在卡里','success');});};
    ['__gachaV54Internals','__gachaV56Internals','__gachaV58Internals','__gachaV59Internals','__gachaV60Internals','__gachaV61Internals'].forEach(function(k){if(hostWindow[k]){hostWindow[k].apiLogStart54=apiLogStart54;hostWindow[k].findApiAnchor61=findApiAnchor61;}});

    /* 公告保留: 更新后不消失; 关闭只关这一次, 下次打开/更新后还在 */
    var noticeClosed62=false;
    stableNoticeHtml=function(){
    if(noticeClosed62)return '';
    try{ensureV49Style();ensureV54Style();ensureV56Style();checkUpdatePopup54();}catch(e){}
    return '<div id="gacha-stable-notice" data-notice62="keep" data-guide="v54" data-notice="v56-theme" style="background:var(--g-panel-card);border:1.5px solid var(--g-accent);border-radius:14px;padding:12px 14px;margin:10px 0;color:inherit;max-width:100%;box-sizing:border-box;">'+
    '<div style="font-weight:900;font-size:15px;">📣 版本公告 · 先选一个版本</div>'+
    '<div style="font-size:13.5px;line-height:1.75;margin-top:4px;">稳定版·昨晚版是 <b>v8.3.41</b>，建议先用稳定版·昨晚版；现在这个 <b>v'+VERSION+'</b> 是加强版，还不稳定·尝鲜可用，新功能多但可能有小毛病。想回退点下面一键就行，不想回退继续加强版也可以，都是可选项，不强制。公告会保留，更新后也不会消失。</div>'+
    '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:9px;">'+
    '<button data-gacha-act="rollback" data-gacha-arg="8.3.41" style="'+S.btnPrimary+'padding:9px 16px;font-size:13.5px;" onclick="window.__gachaRollback(\'8.3.41\')">一键回退稳定版·昨晚版 v8.3.41</button>'+
    '<button style="'+S.btn+'padding:9px 16px;font-size:13.5px;" onclick="window.__gachaStableNoticeClose()">继续用加强版（先关这次）</button></div></div>';};
    hostWindow.__gachaStableNoticeClose=function(){noticeClosed62=true;openPanel();};
    hostWindow.__gachaStableNoticeOff=hostWindow.__gachaStableNoticeClose;
    var origGachaOpen62=hostWindow.__gachaOpen;
    hostWindow.__gachaOpen=function(){noticeClosed62=false;return origGachaOpen62.apply(null,arguments);};
    ['__gachaV46Internals','__gachaV48Internals','__gachaV54Internals','__gachaV56Internals'].forEach(function(k){if(hostWindow[k])hostWindow[k].stableNoticeHtml=stableNoticeHtml;});
    hostWindow.__gachaV62Internals={enforceMini62:enforceMini62,guardianCard62:guardianCard62,
    findApiAnchor61:findApiAnchor61,apiLogStart54:apiLogStart54,enrichCard:enrichCard,
    isLogSuppressed62:function(){return logSuppress62;},stableNoticeHtml:stableNoticeHtml,setApiAnchor62:function(oc,t){apiAnchor61={onclick:oc||'',text:t||'',label:t||''};},state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.62'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.62';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.61':h['ref']='v8.3.61'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.62']
vj['history'].insert(0,{'version':'8.3.62','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.61 更新','## v8.3.62 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.61 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.62'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.62',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.61.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.61'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.62.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))
# mock: version bumps + v62 tests
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.61","当前版本 v8.3.62"),("当前版本 <b>v8.3.61</b>","当前版本 <b>v8.3.62</b>"),
("加强版 v8.3.61","加强版 v8.3.62"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.61'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.62'"),
("vjson.beta === '8.3.61'","vjson.beta === '8.3.62'"),("var VERSION='8.3.61'","var VERSION='8.3.62'"),
("cl53[0].version === '8.3.61' && cl53[1].version === '8.3.60'","cl53[0].version === '8.3.62' && cl53[1].version === '8.3.61'"),
('data-changelog-ver="8.3.61"','data-changelog-ver="8.3.62"'),
("ord53.top[1].version === '8.3.61'","ord53.top[1].version === '8.3.62'"),
("ord53.rest[0].version === '8.3.60' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.61')",
 "ord53.rest[0].version === '8.3.61' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.62')"),
('data-version-row="8.3.61"','data-version-row="8.3.62"'),('data-gacha-arg="8.3.61"','data-gacha-arg="8.3.62"'),
("bk60.version === '8.3.61'","bk60.version === '8.3.62'")]:
    assert a in mk,a
    mk=mk.replace(a,b)
tests=r'''
 // ---- v8.3.62 ----
const V62 = host.__gachaV62Internals;
assert(!!V62, 'v62 internals');
assert(src61.includes('data-guardian62') && src61.includes('g62-edge-r') && src61.includes('logSuppress62'), 'v62源码在');
// 日志只贴对应按钮: 占卜页没有分类按钮时分类日志不出现
host.__gachaTab('fortune'); await sleep(50);
V62.state.miniWindow = false; V62.enforceMini62();
const anchorBtn62 = [...host.document.querySelectorAll('#gacha-modal button')].find(b=>/副 ?API/.test(b.textContent||''));
assert(!!anchorBtn62, 'v62占卜页有解签按钮');
// 模拟分类锚点(分类按钮onclick), 在占卜页找不到 -> 日志藏起不挤占卜页
const logEl62 = host.document.getElementById('gacha-api-log'); if (logEl62) logEl62.remove();
host.__gachaApiLogClose(); await sleep(20);
assert(V62.isLogSuppressed62() === true, 'v62关闭后抑制重弹');
V62.apiLogStart54('批量分类', 'test'); await sleep(30);
assert(!host.document.getElementById('gacha-api-log'), 'v62关闭后新请求不重弹日志');
// 大小窗互斥
host.__gachaTab('settings'); await sleep(40);
if (!V62.state.miniWindow) host.__gachaToggleMini();
await sleep(60);
let mini62 = host.document.getElementById('gacha-mini60');
let ov62 = host.document.getElementById('gacha-overlay');
assert(!!mini62 && ov62.classList.contains('g62-mini-on'), 'v62小窗开大窗藏互斥');
assert(!!mini62.querySelector('.g62-edge-r') && !!mini62.querySelector('.g62-edge-b'), 'v62小窗右边下边可调大小');
// 调大小: 直接写存档尺寸后 enforce 生效(高度变量)
V62.state.miniPos60 = {x:10,y:10,w:300,h:420}; V62.enforceMini62(); await sleep(20);
mini62 = host.document.getElementById('gacha-mini60');
assert(mini62.style.getPropertyValue('--gacha-mini-h62') === '420px' && mini62.style.width === '300px', 'v62小窗大小可调并生效');
// 小窗里 openPanel 不回弹大窗
host.__gachaTab('draw'); await sleep(40);
ov62 = host.document.getElementById('gacha-overlay');
assert(V62.state.miniWindow === true && ov62.classList.contains('g62-mini-on') && !!host.document.getElementById('gacha-mini60'), 'v62小窗内操作不回弹大窗');
host.__gachaToggleMini(); await sleep(50);
assert(!host.document.getElementById('gacha-mini60') && !host.document.getElementById('gacha-overlay').classList.contains('g62-mini-on'), 'v62展开大窗小窗关互斥');
// 守护牌小牌面
const g62 = V62.guardianCard62({zh:'星币八',keys:'勤勉 · 积累 · 耐心',sign:'x'}, {gold:'#c9a24f',line:'#e3d3a8'});
assert(g62.includes('data-guardian62') && g62.includes('星币八') && g62.includes('土 · 实在与收获'), 'v62星币守护牌面完整');
// enrich 去重: 同卡并发只跑一轮, 回调都到
let enrichCalls62 = 0;
const fakeCard62 = {id:'fake62', avatar:'fake62.png', name:'假卡62', index:9999, description:'人设文字', personality:'', scenario:'', firstMes:'', bookText:'', worldName:''};
await new Promise(res=>{ let n=0; const cb=()=>{enrichCalls62++; if(++n===2)res();};
  V62.enrichCard(fakeCard62, cb); V62.enrichCard(fakeCard62, cb); setTimeout(res, 600); });
assert(enrichCalls62 === 2, 'v62人设读取去重回调齐');
'''
anchor2=" // ---- v8.3.28 回退修复"
assert anchor2 in mk and 'v62 internals' not in mk
mk=mk.replace(anchor2,tests+anchor2,1)
write('test-env/mock-test.js',mk)
print('v62 done')
