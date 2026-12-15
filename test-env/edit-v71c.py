#!/usr/bin/env python3
# v8.3.71c: 切换页面闪屏修
# 根源: 切页签走openPanel整面板innerHTML重建(横幅/公告/头部/页签/正文全销毁重建,
# 图片重解码+动画重播+多套样式ensure搬到head末尾触发重算), 眼睛看到闪屏。
# 修: 正文区包一层display:contents的#gacha-body71; 切页签只换正文区,
# 横幅/公告/头部/页签DOM原地保留只改选中态, 先回顶部再换内容防跳闪;
# 主题不一致/滑动冻结/无面板时才走整页openPanel兜底。
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.71';" in src and '__gachaTabTop71' in src

old_body="                    bodyHtml(cards) +\n                    '<button style=\"width:100%;margin-top:18px;"
new_body="                    '<div id=\"gacha-body71\" style=\"display:contents;\">' + bodyHtml(cards) + '</div>' +\n                    '<button style=\"width:100%;margin-top:18px;"
assert old_body in src; src=src.replace(old_body,new_body,1)

old_tab_fn="hostWindow.__gachaTab = function (t) { hostWindow.__gachaListLimit = 24; tab = t; detailCard = null; reviewMode = false; playReviewEdit = false; suspListMode = false; suspReturn = false; hostWindow.__gachaTabTop71 = true; openPanel(); try { var _m71 = hostDoc.getElementById('gacha-modal'); if (_m71 && !hostWindow.__gachaScrolling66) { _m71.scrollTop = 0; hostWindow.__gachaTabTop71 = false; } } catch (e) {} };"
new_tab_fn="""hostWindow.__gachaTab = function (t) { hostWindow.__gachaListLimit = 24; tab = t; detailCard = null; reviewMode = false; playReviewEdit = false; suspListMode = false; suspReturn = false; hostWindow.__gachaTabTop71 = true;
        try {
            var _ov71 = hostDoc.getElementById('gacha-overlay'), _md71 = hostDoc.getElementById('gacha-modal'), _bw71 = hostDoc.getElementById('gacha-body71');
            if (_ov71 && _md71 && _bw71 && _ov71.contains(_md71) && _md71.getAttribute('data-gacha-theme') === (state.uiTheme || 'fresh') && !hostWindow.__gachaScrolling66) {
                var _cards71 = readCards();
                _md71.scrollTop = 0;
                _bw71.innerHTML = bodyHtml(_cards71);
                var _tabs71 = ['draw', 'owned', 'pool', 'classify', 'memes', 'fortune', 'settings'];
                Array.prototype.forEach.call(_md71.querySelectorAll('.gacha-tab'), function (el, i) { if (el.classList) el.classList.toggle('gacha-tab-on', _tabs71[i] === t); });
                try {
                    var _chips71 = _md71.querySelectorAll('.gacha-chips > span');
                    if (_chips71.length >= 3) {
                        var _owned71 = _cards71.filter(function (c) { return state.owned[c.id]; }).length;
                        _chips71[0].textContent = '卡池 ' + _cards71.length + ' 张';
                        _chips71[1].textContent = '已收集 ' + _owned71 + '/' + _cards71.length;
                        _chips71[2].textContent = 'SSR保底 ' + state.pitySSR + '/50';
                    }
                } catch (e) {}
                hostWindow.__gachaTabTop71 = false;
                if (!hostDoc.getElementById('gacha-v71-style')) { try { ensureV71Style(); } catch (e) {} }
                return;
            }
        } catch (e) {}
        openPanel(); try { var _m71 = hostDoc.getElementById('gacha-modal'); if (_m71 && !hostWindow.__gachaScrolling66) { _m71.scrollTop = 0; hostWindow.__gachaTabTop71 = false; } } catch (e) {} };"""
assert old_tab_fn in src; src=src.replace(old_tab_fn,new_tab_fn,1)

src=src.replace('④面板满宽守卫保持上一版原样','④切换页面不闪屏（切页签只换正文区，横幅/公告/头部/页签原地保留不再整页重建）；⑤面板满宽守卫保持上一版原样')
src=src.replace('点页签回顶部/面板满宽保持','点页签回顶部/切换不闪屏/面板满宽保持')

write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
vj=json.loads(read('versions.json'))
assert vj['beta']=='8.3.71' and vj['stable']=='8.3.41'
h=vj['history'][0];assert h['version']=='8.3.71'
h['feature']='开关缩小锁尺寸/页签等宽不截断/点页签回顶部/切换不闪屏/面板满宽保持'
h['notes']=h['notes'].replace('④面板满宽守卫保持上一版原样','④切换页面不闪屏（切页签只换正文区，横幅/公告/头部/页签原地保留不再整页重建）；⑤面板满宽守卫保持上一版原样')
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('④面板满宽守卫保持上一版原样','④切换页面不闪屏（切页签只换正文区，横幅/公告/头部/页签原地保留不再整页重建）；⑤面板满宽守卫保持上一版原样',1)
write('README.md',readme)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.71',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.71.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.71'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.71.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

mk=read('test-env/mock-test.js')
old_mk="assert(!!host.document.getElementById('gacha-quick-review-toggle'), 'v71常用组开关回来');\nhost.__gachaTab('draw'); await sleep(60);"
new_mk="""assert(!!host.document.getElementById('gacha-quick-review-toggle'), 'v71常用组开关回来');
// 切换不闪屏: 切页签只换正文, 头部/页签栏DOM原地保留
const head71 = host.document.querySelector('#gacha-modal .gacha-head');
const tabbar71 = host.document.querySelector('#gacha-modal .gacha-tabbar');
const body71 = host.document.getElementById('gacha-body71');
assert(!!head71 && !!tabbar71 && !!body71, 'v71正文区包装存在');
host.__gachaTab('owned'); await sleep(60);
assert(host.document.querySelector('#gacha-modal .gacha-head') === head71, 'v71切页头部不重建不闪');
assert(host.document.querySelector('#gacha-modal .gacha-tabbar') === tabbar71, 'v71切页页签栏不重建不闪');
assert(host.document.getElementById('gacha-body71') === body71, 'v71切页正文容器保留只换内容');
const onTab71 = host.document.querySelector('#gacha-modal .gacha-tab-on');
assert(!!onTab71 && onTab71.textContent.trim() === '收藏', 'v71切页选中态跟随');
host.__gachaTab('settings'); await sleep(60);
assert(host.document.querySelector('#gacha-modal .gacha-head') === head71 && host.document.querySelectorAll('[data-drawer66]').length === 7, 'v71切回设置抽屉齐全不闪');
host.__gachaTab('draw'); await sleep(60);"""
assert old_mk in mk; mk=mk.replace(old_mk,new_mk,1)
write('test-env/mock-test.js',mk)
print('v71c done')
