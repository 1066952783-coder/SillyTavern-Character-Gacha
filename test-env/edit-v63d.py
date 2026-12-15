#!/usr/bin/env python3
# v8.3.63d: 旧副本/热更新代次守卫, 旧定时器不再抢小窗/日志/大窗
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.63';" in src and 'genGuard63' not in src
CL_ADD="旧副本不再抢小窗——热更新/回退/双份运行时旧版的定时器还在后台动小窗和日志，看着像闪回，现在新版一接管旧版立刻停手。"
src=src.replace("v8.3.62（加强版）：",CL_ADD+"v8.3.62（加强版）：",1)
GEN="try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}"
# enforceMini63 本体加守卫(定时器捕获的是本体, 包一层没用)
a="function enforceMini63(){\n    try{ensureV63Style();"
assert a in src; src=src.replace(a,"function enforceMini63(){\n    "+GEN+"\n    try{ensureV63Style();",1)
a="renderMini60=function(){\n    try{"
assert a in src; src=src.replace(a,"renderMini60=function(){\n    "+GEN+"\n    try{",1)
a="openPanel=function(){\n    if(miniOn63()"
assert a in src; src=src.replace(a,"openPanel=function(){\n    "+GEN+"\n    if(miniOn63()",1)
a="function renderApiLogFixed63(){\n    try{"
assert a in src; src=src.replace(a,"function renderApiLogFixed63(){\n    "+GEN+"\n    try{",1)
BLOCK=r'''
    // ================= v8.3.63d 代次守卫 =================
    function genGuard63(){try{return !hostWindow.__gachaGen||typeof __gachaGen==='undefined'||hostWindow.__gachaGen===__gachaGen;}catch(e){return true;}}
    var origQuickReview63d=hostWindow.__gachaQuickReview;
    if(origQuickReview63d)hostWindow.__gachaQuickReview=function(){
    if(miniOn63()&&Date.now()-miniOpenedAt63<700)return;
    return origQuickReview63d.apply(null,arguments);};
    if(hostWindow.__gachaV63Internals)hostWindow.__gachaV63Internals.genGuard63=genGuard63;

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
print('v63d done')
