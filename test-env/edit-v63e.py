#!/usr/bin/env python3
# v8.3.63e: 旧代次(双份/热更新前副本)所有周期函数停手, 不再删小窗/抢日志/覆盖存档
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.63';" in src and 'genGuard63e' not in src
GEN="try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}/*genGuard63e*/"
pairs=[
("function enforceMini62(){\n    try{ensureV62Style();",
 "function enforceMini62(){\n    "+GEN+"\n    try{ensureV62Style();"),
("function renderMini60b() {\n    try {",
 "function renderMini60b() {\n    "+GEN+"\n    try {"),
("function applyMini59() { try { var ov = hostDoc.getElementById('gacha-overlay'); if (ov) ov.classList.remove('gacha-mini59'); } catch (e) {} }",
 "function applyMini59() { "+GEN+" try { var ov = hostDoc.getElementById('gacha-overlay'); if (ov) ov.classList.remove('gacha-mini59'); } catch (e) {} }"),
("function cleanupLegacyCopies(deep) {\n        var removed = 0;",
 "function cleanupLegacyCopies(deep) {\n        "+GEN+"\n        var removed = 0;"),
("function ensureApiLogBtn58() { try { var b = hostDoc.getElementById('gacha-api-log-btn'); if (b) b.remove(); } catch (e) {} }",
 "function ensureApiLogBtn58() { "+GEN+" try { var b = hostDoc.getElementById('gacha-api-log-btn'); if (b) b.remove(); } catch (e) {} }"),
]
for a,b in pairs:
    assert a in src,a[:60]
    src=src.replace(a,b,1)
# mountQuickReviewButton 本体(v60版, 最后一个定义)
idx=src.rfind("function mountQuickReviewButton() {")
assert idx>0
src=src[:idx]+src[idx:].replace("function mountQuickReviewButton() {\n    try {",
"function mountQuickReviewButton() {\n    "+GEN+"\n    try {",1)
# save 本体: 旧副本不覆盖新存档
a="function save() {\n        try { hostWindow.localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}"
assert a in src
src=src.replace(a,"function save() {\n        "+GEN+"\n        try { hostWindow.localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}",1)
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
print('v63e done')
