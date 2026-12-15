#!/usr/bin/env python3
# v70b: body恢复后挂回body + mock旧断言改查计算值(max-width被序列化成max-size)
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.70';" in src
old="    if(ov.parentNode!==hostDoc.body&&ov.parentNode!==hostDoc.documentElement)return true;\n    if(ancestorBad70(ov))return true;"
new="    if(ov.parentNode!==hostDoc.body&&ov.parentNode!==hostDoc.documentElement)return true;\n    if(ancestorBad70(ov))return true;\n    if(ov.parentNode===hostDoc.documentElement&&hostDoc.body&&ancestorBad70({parentNode:hostDoc.body})!==hostDoc.body)return true;"
assert old in src
src=src.replace(old,new,1)
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
for f in ['gacha-main.js','index.js']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.70',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.70.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.70'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.70.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))
mk=read('test-env/mock-test.js')
for a,b in [
("assert(m2 && /max-width:\\s*540px/.test(m2.getAttribute('style'))","assert(m2 && m2.style.getPropertyValue('max-width') === '540px'"),
("assert(/max-width:\\s*540px/.test(modalDock.getAttribute('style'))","assert(modalDock.style.getPropertyValue('max-width') === '540px'"),
("assert(/max-width:\\s*540px/.test(modal29.getAttribute('style'))","assert(modal29.style.getPropertyValue('max-width') === '540px'")]:
    assert a in mk,a
    mk=mk.replace(a,b)
write('test-env/mock-test.js',mk)
print('v70b done')
