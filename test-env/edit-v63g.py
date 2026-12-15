#!/usr/bin/env python3
import json,os,shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
 with open(os.path.join(ROOT,p),encoding='utf-8') as f:return f.read()
def write(p,s):
 with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f:f.write(s)
src=read('gacha-v3.js')
assert 'closeLog63g' not in src
# mount 旧代次返回 false 而非 undefined
idx=src.rfind("function mountQuickReviewButton() {")
seg=src[idx:idx+400]
seg2=seg.replace("if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;",
"if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return false;",1)
assert seg2!=seg
src=src[:idx]+seg2+src[idx+400:]
BLOCK=r'''
    /* 日志关闭立刻显示重开钮, 不等定时器 */
    var origApiLogClose63g=hostWindow.__gachaApiLogClose;
    hostWindow.__gachaApiLogClose=function(){var r=origApiLogClose63g.apply(null,arguments);
    try{renderApiLogFixed63();}catch(e){}return r;};
    hostWindow.__gachaApiLogHide=hostWindow.__gachaApiLogClose;
    var closeLog63g=1;

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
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
print('v63g done')
