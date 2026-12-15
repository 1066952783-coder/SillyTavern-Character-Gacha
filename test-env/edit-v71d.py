#!/usr/bin/env python3
# v8.3.71d: 局部切页后整页HTML缓存失效
# 局部切页改了DOM但overlay.__gachaLastHtml还记着上次整页HTML;
# 之后打开详情算出的整页HTML若与缓存相同, openPanel会跳过渲染, 页面停在列表。
# 修: 局部切页后把缓存置空, 下次整页渲染必替换。
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.71';" in src and 'gacha-body71' in src
old="                _bw71.innerHTML = bodyHtml(_cards71);"
new="                _bw71.innerHTML = bodyHtml(_cards71);\n                _ov71.__gachaLastHtml = null;"
assert old in src; src=src.replace(old,new,1)
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.71',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.71.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.71'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.71.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))
print('v71d done')
