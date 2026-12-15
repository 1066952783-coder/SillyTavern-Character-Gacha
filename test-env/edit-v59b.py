#!/usr/bin/env python3
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.59';" in src and 'gacha-mini-btn' not in src
MINI_CL="新增小窗模式：面板头部点「小窗」缩到右下角，边分类边看边玩酒馆正文（小窗外点按穿透到酒馆），点「大窗」恢复；设置页「小窗功能」开关可整个关掉防bug，关掉自动恢复大窗。"
src=src.replace("塔罗牌点已翻开的牌能翻回去再翻，重新洗牌按钮一直都在。",
                "塔罗牌点已翻开的牌能翻回去再翻，重新洗牌按钮一直都在。"+MINI_CL,1)
src=src.replace("feature: '全部重分全量/停止不卡/深色逐条日志/标签看清/分类读取修/摇签塔罗可再来'",
                "feature: '全部重分全量/停止不卡/深色逐条日志/标签看清/分类读取修/摇签塔罗可再来/小窗边分类边玩'",1)
# 头部小窗按钮（关闭键左边）
old_close="""'<button id="gacha-close-btn" style="width:42px;height:42px;flex:none;position:relative;z-index:5;border-radius:50%;border:1px solid rgba(140,190,165,.5);background:#fff;color:#c0392b!important;font-size:20px;font-weight:700;line-height:1;" onclick="window.__gachaClose()">×</button>' +"""
assert old_close in src
src=src.replace(old_close,
"""(state.miniEnabled !== false ? '<button id="gacha-mini-btn" data-mini59="1" style="flex:none;position:relative;z-index:5;border-radius:999px;border:1.5px solid var(--g-chip-border,rgba(140,190,165,.6));background:var(--g-chip-bg,#fff);color:var(--g-chip-color,#3d5a4c);font-size:13px;font-weight:900;padding:9px 13px;cursor:pointer;" onclick="window.__gachaToggleMini()">' + (state.miniWindow ? '⛶ 大窗' : '⧉ 小窗') + '</button>' : '') +
                        """+old_close,1)
# 设置页小窗功能开关（mascotSection 后）
old_ret="return reviewSection + mascotSection +"
assert old_ret in src
mini_section="""var miniOn = state.miniEnabled !== false;
            var miniSection = '<div id="gacha-settings-mini" class="gacha-section" style="width:100%;box-sizing:border-box;background:linear-gradient(150deg,rgba(232,244,255,.97),rgba(240,255,248,.97));border:2px solid rgba(90,150,200,.55);border-radius:18px;padding:15px 16px;margin-bottom:14px;color:#243044;">' +
                '<div style="font-size:18px;font-weight:900;margin-bottom:10px;">⧉ 小窗模式</div>' +
                '<div style="display:flex;align-items:center;gap:12px;">' +
                '<div style="flex:1;min-width:0;"><div style="font-weight:800;font-size:15px;line-height:1.5;">小窗功能（边分类边玩酒馆）</div>' +
                '<div style="font-size:12.5px;line-height:1.65;opacity:.78;margin-top:3px;">开着时面板头部有「小窗」按钮，点一下面板缩到右下角，分类在后台继续跑，小窗外面能正常点酒馆正文聊天；点「大窗」恢复。关掉这个开关会隐藏小窗按钮并恢复大窗，防小窗出bug时一键关掉。</div></div>' +
                '<div style="flex:0 0 auto;text-align:center;">' +
                '<button id="gacha-mini-toggle" role="switch" aria-checked="' + (miniOn ? 'true' : 'false') + '" aria-label="小窗功能" style="position:relative;width:62px;height:36px;border-radius:999px;border:0;padding:0;cursor:pointer;background:' + (miniOn ? 'linear-gradient(135deg,#3fae87,#7cc7a5)' : '#c7c7c7') + ';box-shadow:inset 0 1px 4px rgba(0,0,0,.18);transition:background .2s;" onclick="window.__gachaToggleMiniEnabled()">' +
                '<span style="position:absolute;top:3px;left:' + (miniOn ? '32px' : '3px') + ';width:30px;height:30px;border-radius:50%;background:#fff;box-shadow:0 2px 7px rgba(0,0,0,.28);transition:left .2s;"></span></button>' +
                '<div id="gacha-mini-toggle-state" style="font-size:13px;font-weight:900;margin-top:5px;color:' + (miniOn ? '#2e7d5b' : '#8a8a8a') + ';">现在：' + (miniOn ? '开' : '关') + '</div>' +
                '</div></div></div>';
            """
src=src.replace(old_ret, mini_section+"return reviewSection + mascotSection + miniSection +",1)

MINI=r'''
    /* 小窗模式：缩右下角边分类边玩酒馆，可整个关掉防bug */
    function ensureMini59Style() {
    var id='gacha-mini59-style'; var el=hostDoc.getElementById(id);
    if(!el){el=hostDoc.createElement('style');el.id=id;}
    el.textContent=
    '#gacha-overlay.gacha-mini59{background:transparent!important;pointer-events:none!important;align-items:flex-end!important;justify-content:flex-end!important;padding:10px!important}' +
    '#gacha-overlay.gacha-mini59 #gacha-modal{pointer-events:auto!important;width:min(348px,74vw)!important;max-width:74vw!important;max-height:54vh!important;border-radius:18px!important;box-shadow:0 18px 44px rgba(20,30,50,.4)!important}' +
    '#gacha-overlay.gacha-mini59 .gacha-head-title{font-size:17px!important}';
    if(hostDoc.head)hostDoc.head.appendChild(el);
    return el;
    }
    function applyMini59() {
    try{
    ensureMini59Style();
    var ov=hostDoc.getElementById('gacha-overlay'); if(!ov)return;
    var on = state.miniEnabled!==false && !!state.miniWindow;
    if(on) ov.classList.add('gacha-mini59'); else ov.classList.remove('gacha-mini59');
    ov.setAttribute('data-mini59', on?'mini':'big');
    }catch(e){}
    }
    hostWindow.__gachaToggleMini=function(){
    if(state.miniEnabled===false){toast('小窗功能已在设置里关掉，去设置页打开');return;}
    state.miniWindow=!state.miniWindow; saveState(); openPanel(); applyMini59();
    toast(state.miniWindow?'已切小窗：分类继续跑，外面能玩酒馆正文':'已恢复大窗');
    };
    hostWindow.__gachaToggleMiniEnabled=function(){
    state.miniEnabled = state.miniEnabled===false ? true : false;
    if(!state.miniEnabled) state.miniWindow=false;
    saveState(); openPanel(); applyMini59();
    toast(state.miniEnabled?'小窗功能已打开，面板头部点「小窗」':'小窗功能已关掉，已恢复大窗');
    };
    try{ensureMini59Style();}catch(e){}
    setInterval(applyMini59,900);
    if(hostWindow.__gachaV59Internals){hostWindow.__gachaV59Internals.applyMini59=applyMini59;hostWindow.__gachaV59Internals.ensureMini59Style=ensureMini59Style;}
'''
anchor=" console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor, MINI+"\n"+anchor,1)
write('gacha-v3.js',src); write('gacha-main.js',src); write('index.js',src)
vj=json.loads(read('versions.json'))
vj['history'][0]['feature']='全部重分全量/停止不卡/深色逐条日志/标签看清/分类读取修/摇签塔罗可再来/小窗边分类边玩'
if '小窗模式' not in vj['history'][0]['notes']: vj['history'][0]['notes']+=MINI_CL
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.59',f))
prev=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.59.json'))
def swap(o):
    if isinstance(o,dict): return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list): return [swap(v) for v in o]
    if isinstance(o,str) and len(o)>500000: return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.59.json',json.dumps(swap(prev),ensure_ascii=False))
mk=read('test-env/mock-test.js')
mk=mk.replace("V59.state.summaries.x59.png.tags","V59.state.summaries['x59.png'].tags")
mk=mk.replace("delete V59.state.summaries.x59.png;","delete V59.state.summaries['x59.png'];")
if '小窗边分类' not in mk:
    anchor2=" // ---- v8.3.28 回退修复"
    tests=r'''// 小窗边分类边玩 + 可关防bug
host.__gachaTab('settings'); await sleep(50);
assert(!!host.document.getElementById('gacha-mini-toggle') && !!host.document.getElementById('gacha-mini-btn'), '小窗开关+头部小窗按钮都在');
host.__gachaToggleMini(); await sleep(60);
assert(V59.state.miniWindow === true && host.document.getElementById('gacha-overlay').classList.contains('gacha-mini59') && host.document.getElementById('gacha-overlay').getAttribute('data-mini59') === 'mini', '切小窗生效');
const miniCss59 = host.document.getElementById('gacha-mini59-style').textContent;
assert(miniCss59.includes('pointer-events:none') && miniCss59.includes('pointer-events:auto') && miniCss59.includes('54vh'), '小窗外穿透玩酒馆');
host.__gachaToggleMini(); await sleep(60);
assert(V59.state.miniWindow === false && !host.document.getElementById('gacha-overlay').classList.contains('gacha-mini59'), '切回大窗');
host.__gachaToggleMini(); await sleep(40);
host.__gachaTab('settings'); await sleep(40);
host.__gachaToggleMiniEnabled(); await sleep(60);
assert(V59.state.miniEnabled === false && V59.state.miniWindow === false && !host.document.getElementById('gacha-mini-btn'), '小窗功能可关并恢复大窗藏按钮');
host.__gachaToggleMiniEnabled(); await sleep(60);
assert(V59.state.miniEnabled === true && !!host.document.getElementById('gacha-mini-btn'), '小窗功能可重新打开');
'''
    assert anchor2 in mk
    mk=mk.replace(anchor2,tests+anchor2,1)
write('test-env/mock-test.js',mk)
print('v59b mini done')
