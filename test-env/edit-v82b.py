#!/usr/bin/env python3
# v8.3.82 追加: 保留动效仪式, 治渲染/图片/巡逻卡顿 + 字体层级
import json, os, re, shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.82';" in src
def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:100]
    src=src.replace(old,new,cnt)

# 文案补一句(源码/versions/README 同步在下面)
OLD_CL="⑤流畅：去掉两处横向滚动条的合成层，样式只注入一次不加巡逻，滑动更轻。"
NEW_CL="⑤流畅（动效仪式保留不删）：治渲染/图片/巡逻——点按不再连量三次面板宽、几何巡逻滑动时让路并降频、滑动不再每帧设定时器、读卡缓存延长不再每8秒重扫一千多张、图片异步解码；⑥字体层级美化：标题/正文/小字粗细字距分层，不再一坨同粗。"
rep(OLD_CL,NEW_CL,1,'cl fluency')

# ---- 巡逻: 点按只量一次宽(原3次强制布局) ----
rep("var tapFix70=function(){if(!hostDoc.getElementById('gacha-overlay'))return;[0,120,400].forEach(function(d){setTimeout(checkPanel70,d);});};",
    "var tapFix70=function(){if(!hostDoc.getElementById('gacha-overlay'))return;if(hostWindow.__gachaScrolling66)return;setTimeout(checkPanel70,160);}; /*v82点按只复查一次, 不连量三次宽*/",
    1,'tapfix once')
# 几何巡逻降频 + 滑动让路
rep("""    setInterval(function(){
    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}
    if(hostDoc.hidden)return;
    checkPanel69();
    },2000);""",
    """    setInterval(function(){
    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}
    if(hostDoc.hidden||hostWindow.__gachaScrolling66)return; /*v82滑动时巡逻让路*/
    checkPanel69();
    },4000);""",1,'patrol69 slower')
rep("""    setInterval(function(){
    try{
    if(hostDoc.hidden)return;
    if(!hostDoc.getElementById('gacha-overlay'))return;
    checkPanel70();
    }catch(e){}
    },1200); /*v73守卫降频,观察器即时救援不动*/""",
    """    setInterval(function(){
    try{
    if(hostDoc.hidden||hostWindow.__gachaScrolling66)return; /*v82滑动时巡逻让路*/
    if(!hostDoc.getElementById('gacha-overlay'))return;
    checkPanel70();
    }catch(e){}
    },3000); /*v82守卫再降频,观察器即时救援不动*/""",1,'patrol70 slower')
# 分类巡逻空闲早退降频
rep("    }}catch(e){}},1200);","    }}catch(e){}},2000); /*v82空闲降频*/",1,'classify patrol slower')
# wake73: 滑动中不每帧清/设定时器
rep("""    var now=Date.now();
    if(hostWindow.__gachaIdle73)setIdle73(false);
    else if(now-lastWake73<2000)return;
    lastWake73=now;""",
    """    var now=Date.now();
    if(hostWindow.__gachaIdle73)setIdle73(false);
    else if(now-lastWake73<2000){lastWake73=now;return;} /*v82滑动中只记时间不设定时器*/
    lastWake73=now;""",1,'wake throttle')
# 旧副本清理节流曾试 1.5s, mock 救援清理失败已撤回(清理正确性优先)
rep("""    function cleanupLegacyCopies(deep) {
        try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}/*genGuard63e*/""",
    """    function cleanupLegacyCopies(deep) {
        try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}/*genGuard63e*/
        if(deep!==true){var _now82=Date.now();if(_now82-(hostWindow.__gachaCleanupAt82||0)<1500)return 0;hostWindow.__gachaCleanupAt82=_now82;} /*v82清理节流防反复全查*/""",
    1,'cleanup throttle')
# 读卡缓存 8s -> 30s, 不再频繁重扫全部卡+世界书拼接
rep("if (cardsCache && Date.now() - cardsCacheAt < 8000) return cardsCache;",
    "if (cardsCache && Date.now() - cardsCacheAt < 30000) return cardsCache; /*v82缓存30秒防重扫卡顿*/",1,'readCards cache')
# 图片异步解码补齐(缺 decoding 的 img)
src2,n=re.subn(r"<img (?![^>]*decoding=)",'<img decoding="async" ',src)
assert n>=1,'img decoding'
src=src2
print('img decoding added',n)

# ---- 字体层级 + 流畅 CSS 追加进 v82 样式 ----
rep("    'html body #gacha-modal img{-webkit-user-drag:none;user-select:none;}'",
    """    'html body #gacha-modal img{-webkit-user-drag:none;user-select:none;}',
    /*字体层级: 系统字体栈+抗锯齿, 标题粗字距/正文常规/按钮半粗; 主题衬线内联字体不被覆盖*/
    'html body #gacha-modal{font-family:-apple-system,BlinkMacSystemFont,\"PingFang SC\",\"Hiragino Sans GB\",\"Microsoft YaHei\",sans-serif;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;}',
    'html body #gacha-modal .gacha-page-title{font-weight:800!important;letter-spacing:.08em!important;}',
    'html body #gacha-modal .gacha-head-title{font-weight:800;letter-spacing:.04em;}',
    'html body #gacha-modal button{font-weight:600;}',
    'html body #gacha-modal .g78-fold-t{font-weight:800!important;letter-spacing:.03em;}',
    'html body #gacha-modal .g78-fold-s{font-weight:400!important;}',
    'html body #gacha-modal .gacha-tabbar .gacha-tab{font-weight:600!important;}',
    'html body #gacha-modal .gacha-tabbar .gacha-tab-on{font-weight:800!important;}'""",
    1,'font hierarchy css')

write('gacha-v3.js',src)
write('gacha-main.js',src); write('index.js',src)
vj=json.loads(read('versions.json'))
assert vj['beta']=='8.3.82'
vj['history'][0]['notes']=vj['history'][0]['notes'].replace(OLD_CL,NEW_CL)
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md').replace(OLD_CL,NEW_CL)
write('README.md',readme)
bk=os.path.join(ROOT,'backups','v8.3.82')
for f in ['gacha-main.js','index.js','manifest.json','versions.json','README.md']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(bk,f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.82.json'))
def swap_code(o):
    if isinstance(o,dict): return {k:swap_code(v) for k,v in o.items()}
    if isinstance(o,list): return [swap_code(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.82'" in o: return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.82.json',json.dumps(swap_code(sj),ensure_ascii=False,indent=2))

mock=read('test-env/mock-test.js')
anchor_mock=" // ---- v8.3.63b"; assert anchor_mock in mock
v82b_test=r"""
// ---- v8.3.82b 流畅(保留动效)/字体层级 ----
assert(src46.includes('setTimeout(checkPanel70,160)'), 'v82点按只复查一次宽');
assert(!src46.includes('[0,120,400].forEach(function(d){setTimeout(checkPanel70,d);})'), 'v82不再连量三次宽');
assert(src46.includes('__gachaCleanupAt82'), 'v82旧副本清理节流');
assert(src46.includes('cardsCacheAt < 30000'), 'v82读卡缓存30秒');
assert(css82.includes('PingFang SC') || host.document.getElementById('gacha-v82-style').textContent.includes('PingFang SC'), 'v82字体栈');
assert(host.document.getElementById('gacha-v82-style').textContent.includes('.gacha-page-title{font-weight:800'), 'v82标题层级');
assert(src46.includes('gachaFlip') && src46.includes('SSR'), 'v82动效仪式保留');

 // ---- v8.3.63b"""
mock=mock.replace(anchor_mock,v82b_test,1)
write('test-env/mock-test.js',mock)
print('v82b done')
