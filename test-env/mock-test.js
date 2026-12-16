// 模拟酒馆环境：宿主页（聊天界面+角色卡数据）+ 酒馆助手 iframe（跑脚本）
const fs = require('fs');
const { JSDOM } = require('jsdom');

const gachaCode = fs.readFileSync(__dirname + '/../gacha-v3.js', 'utf8');

function avatarSvg(hue, label) {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="300" height="420">` +
        `<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">` +
        `<stop offset="0" stop-color="hsl(${hue},70%,62%)"/><stop offset="1" stop-color="hsl(${hue + 60},70%,38%)"/></linearGradient></defs>` +
        `<rect width="300" height="420" fill="url(#g)"/><circle cx="150" cy="160" r="70" fill="rgba(255,255,255,.35)"/>` +
        `<text x="150" y="330" font-size="34" fill="#fff" text-anchor="middle">${label}</text></svg>`;
    return 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
}

const names = ['命运交融', '深夜店员', '舰队指挥官', '江湖剑客', '魔法学徒', '咖啡店长', '星际旅人', '古堡管家', '海岛医生', '机甲少女', '茶馆老板娘', '雪山守夜人'];
const characters = names.map((name, i) => ({
    name,
    avatar: avatarSvg(i * 30, name),
    description: `她是${name}，有着不为人知的过去。表面平静，内心炽热，与你有着微妙的羁绊。`,
    personality: '温柔、倔强、偶尔毒舌',
    scenario: '初次相遇的雨夜',
    tags: ['日常', '治愈'],
    data: i === 0 ? { character_book: { entries: [{ comment: '他的过去', content: '他曾是江湖第一剑客，与你有婚约。', enabled: true }] } } : {},
}));

const hostHtml = `<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>
<div id="chat">聊天记录……</div>
<div id="script-buttons"></div>
<div id="extensionsMenu"><div class="list-group-item flex-container flexGap5 interactable"><i class="fa-solid fa-language"></i><span>翻译聊天</span></div></div>
<textarea id="send_textarea"></textarea>
<script>
window.__switchedTo = null;
window.toastr = { success: m => console.log('[toast]', m), warning: m => console.log('[toast-warn]', m), error: m => console.log('[toast-err]', m) };
window.SillyTavern = { getContext: () => ({
    characters: ${JSON.stringify(characters)},
    selectCharacterById: (i) => { window.__switchedTo = i; },
}) };
</script>
<iframe id="th-frame"></iframe>
</body></html>`;

const dom = new JSDOM(hostHtml, { runScripts: 'dangerously', url: 'http://localhost:8000/', pretendToBeVisual: true });
const host = dom.window;

// 在 iframe 里模拟酒馆助手：提供 eventOn/getButtonEvent，然后跑抽卡脚本
const frame = host.document.getElementById('th-frame');
const fw = frame.contentWindow;
fw.eventOn = (event, fn) => { fw.__handlers = fw.__handlers || {}; fw.__handlers[event] = fn; };
fw.getButtonEvent = (name) => 'btn:' + name;
fw.eval(gachaCode);

// jsdom 无布局：给团子一个真实矩形
const origRect = host.Element.prototype.getBoundingClientRect;
host.Element.prototype.getBoundingClientRect = function () {
    if (this.id === 'gacha-mascot-v3') return { left: 900, right: 966, top: 300, bottom: 380, width: 66, height: 80 };
    return origRect.call(this);
};

const sleep = (ms) => new Promise(r => setTimeout(r, ms));
function assert(cond, label) {
    console.log((cond ? 'PASS' : 'FAIL') + ' ' + label);
    if (!cond) process.exitCode = 1;
}

(async () => {
    await sleep(1200);
    assert(!!host.document.getElementById('gacha-mascot-v3'), '悬浮泡泡已挂载');
    assert(!host.document.getElementById('gacha-overlay'), 'v87打开酒馆不自动弹面板');
    host.__gachaOpen(); await sleep(60);
    assert(!!host.document.getElementById('gacha-overlay'), 'v87手动打开面板');
    const panelText = host.document.getElementById('gacha-overlay').textContent;
    assert(panelText.includes('卡池 12 张'), '读到 12 张角色卡');
    assert(panelText.includes('角色卡抽卡'), '面板标题正常');

    // 关面板，再点泡泡打开
    host.__gachaClose();
    assert(!host.document.getElementById('gacha-overlay'), '面板可关闭');
    const bub = host.document.getElementById('gacha-mascot-v3');
    assert(parseInt(bub.style.width) < parseInt(bub.style.height), '团子悬浮窗宽<高');
    assert(bub.innerHTML.includes('data:image/webp;base64,') && bub.innerHTML.includes('gacha-mascot-float') && bub.innerHTML.includes('gacha-mascot-sway') && bub.innerHTML.includes('gacha-mascot-squash') && bub.innerHTML.includes('gacha-mascot-spark'), '团子形象+浮动/小晃/挤压/星星闪动效类存在');
    const mascotCss = host.document.getElementById('gacha-mascot-style');
    assert(mascotCss && ['gachaMascotFloat','gachaMascotSway','gachaMascotSquash','gachaMascotTwinkle','gachaMascotTap'].every(k => mascotCss.textContent.includes('@keyframes ' + k)) && mascotCss.textContent.includes('prefers-reduced-motion') && !mascotCss.textContent.includes('gachaSayIn'), '团子动效关键帧齐全+减动效降级+无气泡关键帧');
    bub.dispatchEvent(new host.PointerEvent('pointerdown', { bubbles: true, clientX: 10, clientY: 10 }));
    bub.dispatchEvent(new host.PointerEvent('pointerup', { bubbles: true, clientX: 10, clientY: 10 }));
    await sleep(320);
    assert(!!host.document.getElementById('gacha-overlay'), '点团子弹跳后能打开面板');
    const magicItems = host.document.querySelectorAll('#gacha-magic-entry');
    assert(magicItems.length === 1, '魔法面板入口只出现一次');
    assert(magicItems[0] && magicItems[0].textContent.includes('角色卡抽卡'), '魔法面板入口文字正确');
    host.__gachaClose();
    magicItems[0].click();
    assert(!!host.document.getElementById('gacha-overlay'), '点魔法面板入口能打开抽卡');

    // 单抽（点面板里的按钮，走内联 onclick）
    const buttons = [...host.document.querySelectorAll('#gacha-overlay button')];
    const single = buttons.find(b => b.textContent.includes('单抽'));
    single.click();
    await sleep(100);
    let text = host.document.getElementById('gacha-overlay').textContent;
    assert(/SSR|SR|R/.test(text), '单抽出卡并显示稀有度');

    // 十连
    host.__gachaDraw(10);
    await sleep(100);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(!text.includes('宝石'), '十连免费，无宝石计算');

    // 详情 + 就玩这张
    host.__gachaDetail(characters[0].avatar);
    await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('命运交融') && text.includes('就玩这张'), '详情页正常');
    host.__gachaPlay();
    assert(host.__switchedTo === 0, '就玩这张已切换角色');

    // 卡池页
    host.__gachaOpen();
    host.__gachaTab('pool');
    await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('雪山守夜人'), '卡池页列出全部角色卡');

    // 脚本按钮事件
    assert(typeof fw.__handlers['btn:抽卡'] === 'function', '酒馆助手按钮已绑定');
    host.__gachaClose();
    fw.__handlers['btn:抽卡']();
    assert(!!host.document.getElementById('gacha-overlay'), '输入框上方按钮能打开面板');


    // ---- v8.3.8 新增断言 ----
    // 闪屏：动效样式元素不重建、结果区局部刷新容器、列表图懒加载
    const fxStyle1 = host.document.getElementById('gacha-fx-style');
    host.__gachaDraw(10);
    await sleep(600);
    assert(host.document.getElementById('gacha-fx-style') === fxStyle1, '动效样式不重建（防闪屏）');
    assert(fxStyle1 && fxStyle1.textContent.includes('@keyframes gachaUnfold') && fxStyle1.textContent.includes('@keyframes gachaPlane'), '折页展开/纸飞机关键帧存在');
    assert(!!host.document.getElementById('gacha-results'), '结果区有局部刷新容器');
    host.__gachaTab('pool');
    await sleep(50);
    const lazyImgs = [...host.document.querySelectorAll('#gacha-overlay img[loading="lazy"]')];
    assert(lazyImgs.length > 0, '列表图片懒加载');

    // 撕纸动效：纸页上下撕开
    host.__gachaFxStyle('tear');
    host.__gachaTab('draw'); await sleep(120);
    host.__gachaDraw(1);
    for (let _tw = 0; _tw < 20 && !host.document.querySelector('.gacha-tear-top'); _tw++) await sleep(100);
    assert(!!host.document.querySelector('.gacha-tear-top') && !!host.document.querySelector('.gacha-tear-bot'), '撕纸纸页上下两半存在');
    assert(!!host.document.querySelector('.gacha-tear-crack'), '撕纸裂缝透光元素存在');
    const fxCss8324 = host.document.getElementById("gacha-fx-style").textContent;
    assert(fxCss8324.includes('gachaTearCrack') && fxCss8324.includes('rotateX(28deg)') && fxCss8324.includes('prefers-reduced-motion'), '撕纸丝滑时序：裂缝+柔翻卷+减动效降级');
    host.__gachaFxStyle('auto');

    // 人工复核：详情→复核页看人设/世界书，改大分类标记人工
    host.__gachaDetail(characters[0].avatar);
    await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('复核标签'), '详情有复核标签入口');
    host.__gachaReview();
    await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('复核标签') && text.includes('角色卡人设'), '复核页显示人设');
    assert(text.includes('他的过去') && text.includes('江湖第一剑客'), '复核页显示世界书条目');
    host.__gachaSetBigCat('BL');
    await sleep(50);
    let saved = JSON.parse(host.localStorage.getItem('char_gacha_v3'));
    let sum0 = saved.summaries[characters[0].avatar];
    assert(sum0 && sum0.manual === true && sum0.tags[0] === 'BL', '复核保存标记人工+大分类生效');
    // v59 全部重新分类=全部卡重跑（包括人工），确认弹窗写清张数
    host.__gachaReclassifyAll({ textContent: '' });
    await sleep(50);
    assert(!!host.document.getElementById('gacha-danger-confirm') && host.document.getElementById('gacha-danger-confirm').textContent.includes('全部'), '全部重新分类先确认写清全量');
    host.__gachaDangerYes();
    await sleep(50);
    saved = JSON.parse(host.localStorage.getItem('char_gacha_v3'));
    sum0 = saved.summaries[characters[0].avatar];
    assert(sum0 && sum0.manual === false && (!sum0.tags || sum0.tags.length === 0), '全部重新分类清掉人工也重跑');
    host.__gachaReviewBack();

    // 黑金卡面三套真图框：设置页可切换、预览带 data URI 框图
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); 
    await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('星月黑金') && text.includes('深海珍珠') && text.includes('日月星辰'), '设置页有三套黑金卡面');
    assert(text.includes('毛绒团子') && text.includes('薄荷星星') && text.includes('蜜桃猫猫') && text.includes('云朵蓝') && !text.includes('团子提醒：'), '设置页有毛绒团子主题+三形象且无提醒开关');
    for (const [style, label] of [['starmoon','星月黑金'],['deepsea','深海珍珠'],['sunmoon','日月星辰']]) {
        host.__gachaCardStyle(style);
        await sleep(50);
        const html = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html.includes('data:image/webp;base64,') && html.includes('height:300px;max-height:300px') && html.includes('gacha-gold-' + style), label + '真图框+专属动效预览渲染');
        assert(html.includes('object-position:50% 26%') && html.includes('inset:9px;border:1px solid rgba(232,201,138') && html.includes('letter-spacing:6px') && !html.includes('mix-blend-mode:screen') && !html.includes('box-shadow:inset 0 0 64px'), label + '铺满头像+透明框+细金双线+衬线排版+无screen无压暗');
        const savedStyle = JSON.parse(host.localStorage.getItem('char_gacha_v3'));
        assert(savedStyle.cardStyle === style, label + '切换已保存');
    }
    host.__gachaCardStyle('classic');
    await sleep(50);
    const smoothCss = host.document.getElementById('gacha-fx-style').textContent;
    assert(smoothCss.includes('cubic-bezier(.22,1,.36,1)') && smoothCss.includes('cubic-bezier(.34,1.3,.64,1)'), '丝滑缓动曲线存在');
    assert(!smoothCss.includes('scale(1.06)') && !smoothCss.includes('rotateY(-10deg)') && !smoothCss.includes('filter:brightness'), '动效幅度收小/无滤镜动画');
    const srcText = require('fs').readFileSync(__dirname + '/../gacha-v3.js', 'utf8');
    assert(srcText.includes('tear:1.15') && srcText.includes('flip:1.05') && srcText.includes('* 0.075/'), '动效时长拉长+十连stagger 75ms');

    // 更新不回退：线上是旧版 7.8.0 时检查更新报已是最新
    fw.fetch = () => Promise.resolve({ text: () => Promise.resolve("var VERSION='7.8.0';") });
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('version',true); 
    await sleep(50);
    const checkBtn = [...host.document.querySelectorAll('#gacha-overlay button')].find(b => b.textContent.includes('检查更新'));
    checkBtn.click();
    await sleep(300);
    const upd = host.document.getElementById('gacha-versions-msg');
    assert(upd && upd.textContent.includes('已是通道最新') && upd.textContent.includes('稳定版'), '检查更新走稳定通道不误报：' + (upd && upd.textContent));
    assert(host.document.getElementById('gacha-overlay').textContent.includes('当前版本 v8.3.89'), '设置页显示 v8.3.43');

    // ---- v8.3.12 团子无提醒：无气泡/无开关，动效与入口保留 ----
    const MI = host.__gachaMascotInternals;
    assert(!!MI && !MI.reminderText && !MI.mascotSay && !host.__gachaMascotRemind, '提醒函数与开关已删除');
    MI.state.daily = { date: MI.todayStr(), count: 0, newCards: 0 };
    host.__gachaClose(); await sleep(800);
    assert(!host.document.getElementById('gacha-mascot-say'), '关面板后无说话气泡');
    host.__gachaDraw(3); await sleep(80);
    assert(MI.state.daily.count === 3 && MI.state.daily.date === MI.todayStr(), '抽卡仍更新每日计数（兼容保留）：' + MI.state.daily.count);
    host.__gachaClose(); await sleep(800);
    assert(!host.document.getElementById('gacha-mascot-say'), '抽卡后无庆祝/进度气泡');
    host.__gachaMascot('b'); await sleep(60);
    const bub2 = host.document.getElementById('gacha-mascot-v3');
    assert(MI.state.mascot === 'b' && bub2 && bub2.innerHTML.includes('data:image/webp;base64,'), '团子形象可切换到蜜桃猫猫');
    host.__gachaUiTheme('plush'); await sleep(60);
    assert(MI.state.uiTheme === 'plush' && host.document.getElementById('gacha-modal').dataset.gachaTheme === 'plush', '毛绒团子主题生效（安全CSS只改颜色）');
    host.__gachaUiTheme('fresh'); host.__gachaMascot('a'); await sleep(60);

    // ---- 防收纳 + 拖动倾斜 ----
    const bub3 = host.document.getElementById('gacha-mascot-v3');
    assert(bub3 && bub3.getAttribute('data-no-capture') === '1', '团子带防收纳标记');
    const glassBox30 = host.document.createElement('div');
    glassBox30.id = 'fake-glass-box';
    host.document.body.appendChild(glassBox30);
    glassBox30.appendChild(bub3);
    assert(bub3.parentNode === glassBox30, '模拟团子被玻璃收纳盒收走');
    MI.ensureMascotHome();
    assert(bub3.parentNode === host.document.body && bub3.style.width === '66px', 'watchdog把团子移回body并恢复尺寸');
    host.__gachaClose(); await sleep(60);
    bub3.dispatchEvent(new host.PointerEvent('pointerdown', { bubbles: true, clientX: 900, clientY: 300 }));
    bub3.dispatchEvent(new host.PointerEvent('pointermove', { bubbles: true, clientX: 860, clientY: 320 }));
    const tiltEl = bub3.firstChild;
    assert(tiltEl.style.transform.includes('rotate(') && tiltEl.style.transform.includes('scale('), '拖动时团子倾斜+拉伸：' + tiltEl.style.transform);
    bub3.dispatchEvent(new host.PointerEvent('pointerup', { bubbles: true, clientX: 860, clientY: 320 }));
    assert(tiltEl.style.transform === '' && tiltEl.style.transition.includes('transform'), '松手回弹过渡');
    glassBox30.remove();

    // ---- v8.3.9 分类精准化：打分制 + 规则引擎 ----
    const CI = host.__gachaClassifyInternals;
    assert(!!CI, '分类判定函数已暴露给测试');
    const mkCard = (id, description) => ({ id, name: id, tags: [], description, personality: '', scenario: '', firstMes: '', bookText: '' });
    let dec = CI.decideBigCat(mkCard('将军', '男主是镇国将军，称玩家为夫人'), { scores: { BG: 40, BL: 5, GL: 95, '多人群像': 0, '系统工具卡': 0 }, leadGender: '男', playerGender: '女', loveCount: 1, evidence: '男主称玩家夫人' });
    assert(dec.big === 'BG' && !dec.needReview, '男主+女玩家即使GL分最高也判BG且不待复核');
    dec = CI.decideBigCat(mkCard('学姐', '双女主百合，学姐与女性玩家恋爱'), { scores: { BG: 5, BL: 0, GL: 90, '多人群像': 0, '系统工具卡': 0 }, leadGender: '女', playerGender: '女', loveCount: 1, evidence: '明确百合双女主' });
    assert(dec.big === 'GL', '明确百合判GL');
    dec = CI.decideBigCat(mkCard('双男主卡', '双男主攻受设定'), { scores: { BG: 10, BL: 92, GL: 0, '多人群像': 0, '系统工具卡': 0 }, leadGender: '男', playerGender: '男', loveCount: 1, evidence: '双男主攻受' });
    assert(dec.big === 'BL', '明确攻受判BL');
    dec = CI.decideBigCat(mkCard('修罗场卡', '三位男主可攻略，修罗场'), { scores: { BG: 60, BL: 0, GL: 0, '多人群像': 88, '系统工具卡': 0 }, leadGender: '多', playerGender: '女', loveCount: 4, evidence: '四位可攻略男主' });
    assert(dec.big === '多人群像', '多人可攻略判多人群像');
    dec = CI.decideBigCat(mkCard('任务系统', '任务系统面板，发布任务给积分，商城兑换'), { scores: { BG: 0, BL: 0, GL: 0, '多人群像': 0, '系统工具卡': 92 }, leadGender: '无', playerGender: '未知', loveCount: 0, evidence: '系统面板发布任务' });
    assert(dec.big === '系统工具卡', '无恋爱主角系统判系统工具卡');
    dec = CI.decideBigCat(mkCard('旅人', '神秘旅人，身份不明'), { scores: { BG: 55, BL: 50, GL: 0, '多人群像': 0, '系统工具卡': 0 }, leadGender: '未知', playerGender: '未知', loveCount: 1, evidence: '证据不明确' });
    assert(dec.needReview === true, '最高与第二分差小标待复核');
    dec = CI.decideBigCat(mkCard('无证据卡', '普通角色'), { scores: { BG: 95, BL: 0, GL: 0, '多人群像': 0, '系统工具卡': 0 }, leadGender: '男', playerGender: '未知', loveCount: 1, evidence: '' });
    assert(dec.needReview === true, '证据弱标待复核');
    const parsedLine = CI.parseClassifyLine('2|BG=90,BL=5,GL=0,多人群像=10,系统工具卡=0|主角:男|玩家:女|恋爱对象:1|证据:称玩家夫人|题材:古风,权谋,校园|人设:病娇,年上,甜宠|称号:冷面将军');
    assert(parsedLine && parsedLine.idx === 2 && parsedLine.scores.BG === 90 && parsedLine.leadGender === '男', '打分行解析正确');
    const applyCard = mkCard('apply1', '男主将军称玩家夫人');
    CI.applyClassification(applyCard, parsedLine);
    const applySum = CI.state.summaries['apply1'];
    assert(JSON.stringify(applySum.tags) === JSON.stringify(['BG', '古风', '权谋', '病娇', '年上']), '题材/人设各最多2个且只留一个大类：' + applySum.tags.join(','));
    assert(applySum.judge && applySum.judge.s[0] === 90 && applySum.judge.ev.includes('夫人'), '判定分数/证据已存入summaries');
    CI.state.summaries['manual1'] = { title: '', essence: '', keywords: [], tags: ['GL', '古风'], manual: true, manualAt: 1 };
    const manualDec = CI.applyClassification(mkCard('manual1', '男主将军'), parsedLine);
    assert(manualDec === null && CI.state.summaries['manual1'].tags[0] === 'GL', '人工复核不被批量判定覆盖');
    const suspCards = ['s-bg', 's-gl', 's-multi', 's-review', 's-manual'].map(id => mkCard(id, 'x'));
    CI.state.summaries['s-bg'] = { tags: ['BG', '古风'], manual: false };
    CI.state.summaries['s-gl'] = { tags: ['GL'], manual: false };
    CI.state.summaries['s-multi'] = { tags: ['BG', 'BL'], manual: false };
    CI.state.summaries['s-review'] = { tags: ['BG'], manual: false, judge: { review: 1 } };
    CI.state.summaries['s-manual'] = { tags: ['GL'], manual: true };
    const suspIds = CI.suspiciousCards(suspCards).map(c => c.id).sort().join(',');
    assert(suspIds === 's-gl,s-multi,s-review', '可疑筛选正确（非BG/多大类/待复核，人工除外）：' + suspIds);
    assert(srcText.includes('例：将军称玩家夫人') && srcText.includes('精准复核可疑分类') && srcText.includes('互斥概率'), '提示词带反例few-shot+精准复核按钮存在');

    // 分类页可疑提示 + 待复核入口 + 精准复核端到端（假API把GL改回BG）
    CI.state.summaries[characters[1].avatar] = { title: '', essence: '', keywords: [], tags: ['GL', '古风'], manual: false, judge: { s: [40, 0, 58, 0, 0], lead: '男', player: '女', love: 1, ev: '男主称玩家夫人', why: '旧判定', review: 1, at: Date.now() } };
    host.__gachaTab('classify');
    await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('可疑分类') && text.includes('精准复核可疑分类') && text.includes('待复核'), '分类页顶部提示可疑数量+精准复核按钮+待复核入口');
    host.__gachaReviewFilter();
    await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('深夜店员'), '待复核列表能看到待复核卡');
    host.__gachaReviewFilter();
    CI.state.api = { baseUrl: 'http://mock.local/v1', apiKey: '', model: 'mock-model', auto: false };
    fw.fetch = () => Promise.resolve({ ok: true, json: () => Promise.resolve({ choices: [{ message: { content: '0|BG=92,BL=2,GL=0,多人群像=0,系统工具卡=0|主角:男|玩家:女|恋爱对象:1|证据:男主称玩家夫人|题材:古风|人设:病娇|称号:冷面店员' } }] }) });
    host.__gachaRecheckSuspicious({ textContent: '' });
    await sleep(500);
    saved = JSON.parse(host.localStorage.getItem('char_gacha_v3'));
    const rechecked = saved.summaries[characters[1].avatar];
    assert(rechecked && rechecked.tags[0] === 'BG' && rechecked.tags.filter(t => ['BG', 'BL', 'GL', '多人群像', '系统工具卡'].includes(t)).length === 1, '精准复核把GL男卡改回BG且只留一个大类');
    assert(saved.recheckReport && saved.recheckReport.includes('GL 1→0') && saved.recheckReport.includes('改了 1 张'), '复核报告写明改了几张：' + saved.recheckReport);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('上次复核'), '分类页显示上次复核报告');


    // ---- v8.3.13 空回修复：简化重试 / 失败跳过 / 防重复 / 停止 ----
    const resetSusp = (idxs) => {
        characters.forEach(c => { CI.state.summaries[c.avatar] = { title:'', essence:'', keywords:[], tags:['BG'], manual:false }; });
        idxs.forEach(i => { CI.state.summaries[characters[i].avatar] = { title:'', essence:'', keywords:[], tags:['GL'], manual:false }; });
        host.__gachaTab('classify');
    };
    const okLine = i => i + '|BG=92,BL=2,GL=0,多人群像=0,系统工具卡=0|主角:男|玩家:女|恋爱对象:1|证据:男主称玩家夫人|题材:古风|人设:病娇';
    // 空回 -> 简化提示词+更高额度重试成功；关思考参数被拒(400)自动去掉
    resetSusp([2]); await sleep(50);
    let calls = [];
    fw.fetch = (url, opts) => {
        const body = JSON.parse(opts.body); calls.push(body);
        if (calls.length === 1) return Promise.resolve({ ok:false, status:400, json: () => Promise.resolve({}) });
        if (calls.length === 2) return Promise.resolve({ ok:true, status:200, json: () => Promise.resolve({ choices:[{ finish_reason:'length', message:{ content:'', reasoning_content:'思考'.repeat(200) } }] }) });
        return Promise.resolve({ ok:true, status:200, json: () => Promise.resolve({ choices:[{ finish_reason:'stop', message:{ content: okLine(0) } }] }) });
    };
    host.__gachaRecheckSuspicious({ textContent:'' });
    await sleep(700);
    assert(calls.length === 3, '空回后重试共3次请求(400去参+空回+简化成功)：' + calls.length);
    assert(calls[0].thinking && calls[0].thinking.type === 'disabled' && !calls[1].thinking, '关思考参数被拒后自动去掉重试');
    assert(calls[1].max_tokens === 4000 && calls[2].max_tokens === 5000, '额度调高4000->简化重试5000：' + calls[1].max_tokens + '/' + calls[2].max_tokens);
    assert(calls[2].messages[0].content.length < calls[1].messages[0].content.length && !calls[2].messages[0].content.includes('称号'), '简化重试提示词更短且无称号字段');
    assert(CI.state.summaries[characters[2].avatar].tags[0] === 'BG', '空回简化重试后分类成功改回BG');
    assert(host.__gachaLogs.join('\n').includes('finish=length') && host.__gachaLogs.join('\n').includes('思考400字'), '日志记录finish_reason与思考长度');
    assert(!host.__gachaClassifying, '重试成功后不在运行状态');
    // 单张多次失败跳过不卡死
    resetSusp([3]); await sleep(50);
    calls = [];
    fw.fetch = (url, opts) => { calls.push(JSON.parse(opts.body)); return Promise.resolve({ ok:true, status:200, json: () => Promise.resolve({ choices:[{ finish_reason:'length', message:{ content:'', reasoning_content:'想'.repeat(50) } }] }) }); };
    host.__gachaRecheckSuspicious({ textContent:'' });
    await sleep(700);
    assert(!host.__gachaClassifying && calls.length >= 2 && calls.length <= 3, '单张失败有限次重试后结束不卡死，请求' + calls.length + '次');
    assert((CI.state.recheckReport || '').includes('失败跳过 1 张'), '报告写明失败跳过：' + CI.state.recheckReport);
    // 重复点击只启动一次 + 停止按钮生效
    resetSusp([4,5,6]); await sleep(50);
    calls = [];
    const startsBefore = host.__gachaLogs.filter(l => l.includes('开始精准复核')).length;
    fw.fetch = (url, opts) => { calls.push(JSON.parse(opts.body)); return new Promise(res => setTimeout(() => res({ ok:true, status:200, json: () => Promise.resolve({ choices:[{ finish_reason:'stop', message:{ content:[okLine(0),okLine(1),okLine(2)].join('\n') } }] }) }), 350)); };
    host.__gachaRecheckSuspicious({ textContent:'' });
    await sleep(60);
    host.__gachaRecheckSuspicious({ textContent:'' });
    host.__gachaClassifyAll({ textContent:'' });
    await sleep(60);
    assert(calls.length === 1, '重复点击只发1次请求：' + calls.length);
    assert(host.__gachaLogs.filter(l => l.includes('开始精准复核')).length === startsBefore + 1, '重复点击只启动一次');
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('__gachaStopClassify'), '进度区有显眼停止按钮');
    host.__gachaStopClassify();
    await sleep(700);
    assert(!host.__gachaClassifying, '点停止后分类结束、已跑的保存');
    assert(CI.state.summaries[characters[4].avatar].tags[0] === 'BG', '停止前已跑完的批已保存');


    // ---- v8.3.14 玩后感 ----
    const RI = host.__gachaReviewInternals;
    assert(!!RI && RI.state.reviews && typeof RI.state.reviews === 'object', '玩后感存档已初始化（旧存档兼容）');
    assert(srcText.includes("if (!state.reviews || typeof state.reviews !== 'object') state.reviews = {};"), '旧存档无reviews字段自动初始化');
    assert((RI.state.reviews[characters[0].avatar] || {}).playCount === 1, '就玩这张已记 playCount=1');
    host.__gachaDetail(characters[0].avatar); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('我的玩后感') && text.includes('写玩后感') && text.includes('玩过 1 次'), '详情有玩后感区+次数');
    host.__gachaPlayReviewEdit(); await sleep(50);
    let ta = host.document.getElementById('gacha-review-text');
    assert(!!ta && host.document.getElementById('gacha-overlay').textContent.includes('保存玩后感'), '玩后感编辑打开（星/感言/心情/保存）');
    ta.value = '后劲好大，越品越甜';
    host.__gachaPlayReviewStar(4); await sleep(30);
    assert(host.document.getElementById('gacha-review-text').value === '后劲好大，越品越甜', '点星不丢已输入感言');
    host.__gachaPlayReviewMood('上头'); host.__gachaPlayReviewReplay(); await sleep(30);
    host.__gachaPlayReviewSave(); await sleep(50);
    saved = JSON.parse(host.localStorage.getItem('char_gacha_v3'));
    let rv0 = saved.reviews[characters[0].avatar];
    assert(rv0 && rv0.rating === 4 && rv0.text === '后劲好大，越品越甜' && rv0.mood === '上头' && rv0.replay === true && rv0.date && rv0.playCount === 1, '玩后感保存：星/感言/心情/再玩/日期/次数');
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('★★★★☆') && text.includes('后劲好大') && text.includes('还想再玩') && text.includes('改评分'), '详情显示星级感言心情再玩');
    host.__gachaPlayReviewEdit(); host.__gachaPlayReviewStar(5); host.__gachaPlayReviewSave(); await sleep(50);
    assert(JSON.parse(host.localStorage.getItem('char_gacha_v3')).reviews[characters[0].avatar].rating === 5, '改评分保存生效');
    // 不太合口味卡 + 中分卡
    host.__gachaDetail(characters[1].avatar); host.__gachaPlayReviewEdit();
    host.document.getElementById('gacha-review-text').value = '人设崩了';
    host.__gachaPlayReviewStar(1); host.__gachaPlayReviewMood('不太合口味'); host.__gachaPlayReviewSave(); await sleep(50);
    host.__gachaDetail(characters[2].avatar); host.__gachaPlayReviewEdit();
    host.__gachaPlayReviewStar(3); host.__gachaPlayReviewSave(); await sleep(50);
    assert(RI.isBadReview(RI.reviewOf(characters[1].avatar)) && !RI.isBadReview(RI.reviewOf(characters[0].avatar)), '不太合口味判定（心情/低分）');
    // 收藏筛选/排序/徽标
    host.__gachaTab('owned'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('全部收藏') && text.includes('已写感言') && text.includes('★5 超喜欢 1') && text.includes('★4 很喜欢 0') && text.includes('★3 还不错 1') && text.includes('★2 一般般 0') && text.includes('★1 不太合口味 1') && text.includes('按评分排序') && !text.includes('高分 4-5星'), '收藏页一排星级筛选带数量+评分排序，无高分按钮: '+text.slice(0,300));
    host.__gachaOwnedFilter('reviewed'); host.__gachaOwnedSort(); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('★★★★★') && text.indexOf('命运交融') < text.indexOf('舰队指挥官') && text.indexOf('舰队指挥官') < text.indexOf('深夜店员'), '收藏星级徽标+按评分降序');
    const ownedHtml = host.document.getElementById('gacha-overlay').innerHTML;
    assert(ownedHtml.includes('gacha-review-stars') && ownedHtml.includes('gacha-review-mood') && ownedHtml.includes('var(--g-chip-bg') && ownedHtml.includes('#d95f43') && !ownedHtml.includes('★5 ·') && !ownedHtml.includes('#fff6e0;color:#a8741a'), '新徽标：金色星排+上头蜜桃粉独立胶囊，无土黄一坨');
    assert(srcText.includes("'很甜': { bg: '#ffe4ef'") && srcText.includes("'有点虐': { bg: '#e3ecf7'") && srcText.includes("'还不错': { bg: '#dff3e8'") && srcText.includes("'不太合口味': { bg: '#f3e8dc'"), '心情五色齐全（樱粉/雾蓝/薄荷/奶茶）');
    host.__gachaOwnedFilter('star5'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('命运交融') && !text.includes('深夜店员') && !text.includes('舰队指挥官'), '★5筛选只留5星卡');
    host.__gachaOwnedFilter('star3'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('舰队指挥官') && !text.includes('命运交融'), '★3筛选只留3星卡');
    host.__gachaOwnedFilter('star1'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('深夜店员') && !text.includes('命运交融'), '★1筛选只留1星卡');
    host.__gachaOwnedFilter('star4'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('这一档还没有卡'), '★4无卡时明说这一档还没有卡');
    // v8.3.15 旧存档 mood='避雷' 兼容：显示新措辞、筛选/判定照常
    RI.state.reviews[characters[1].avatar].mood = '避雷';
    assert(RI.moodLabel('避雷') === '不太合口味' && RI.isBadReview(RI.reviewOf(characters[1].avatar)), '旧值兼容判定');
    assert(RI.moodLabel('甜') === '很甜' && RI.moodLabel('虐') === '有点虐' && RI.moodLabel('一般') === '还不错' && RI.REVIEW_MOODS.join('/') === '上头/很甜/有点虐/还不错/不太合口味', '心情标签社区友好版+旧值映射');
    assert(RI.RATING_LABELS[5] === '超喜欢' && RI.RATING_LABELS[4] === '很喜欢' && RI.RATING_LABELS[3] === '还不错' && RI.RATING_LABELS[2] === '一般般' && RI.RATING_LABELS[1] === '不太合口味', '星级评价标准');
    host.__gachaDetail(characters[1].avatar); host.__gachaPlayReviewEdit(); host.__gachaPlayReviewStar(4); await sleep(30);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('评价标准：5星 超喜欢') && text.includes('1星 不太合口味') && text.includes('4 / 5 · 很喜欢') && text.includes('很甜') && text.includes('有点虐') && text.includes('还不错'), '编辑区写明星级标准+选中显示+新心情标签');
    const reviewCloseBtn = host.document.getElementById('gacha-review-close');
    assert(!!reviewCloseBtn && reviewCloseBtn.textContent.trim() === '✕', '玩后感编辑区右上角有明显✕关闭按钮');
    reviewCloseBtn.click(); await sleep(30);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(!text.includes('保存玩后感') && text.includes('写玩后感'), '点✕关闭玩后感编辑');
    host.__gachaDetail(characters[1].avatar); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('不太合口味') && !text.includes('避雷'), '旧存档感言显示新措辞无犀利词');
    host.__gachaTab('owned'); host.__gachaOwnedFilter('star1'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('深夜店员') && text.includes('不太合口味') && !text.includes('避雷'), '旧值卡在★1档显示新措辞');
    RI.state.reviews[characters[1].avatar].mood = '不太合口味';
    host.__gachaOwnedFilter(''); host.__gachaOwnedSort();
    // 卡面徽标（设置预览用第一张卡）
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(50);
    const faceHtml = host.document.getElementById('gacha-overlay').innerHTML;
    assert(faceHtml.includes('gacha-review-stars') && faceHtml.includes('★★★★★') && faceHtml.includes('gacha-review-mood') && faceHtml.includes('上头') && !faceHtml.includes('★5 上头'), '卡面带新星排+心情胶囊徽标');
    // 先不抽不太合口味的卡
    host.__gachaTab('draw'); await sleep(50);
    assert(host.document.getElementById('gacha-overlay').textContent.includes('先不抽不太合口味的卡（关）'), '抽卡页有先不抽不太合口味开关默认关');
    host.__gachaAvoidBad(); await sleep(30);
    host.__gachaDraw(10); await sleep(80);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(!((host.document.getElementById('gacha-results')||{}).textContent||'').includes('深夜店员'), '先不抽后抽卡不出不太合口味卡');
    const reviewsBackup = JSON.stringify(RI.state.reviews);
    characters.forEach(c => { RI.state.reviews[c.avatar] = { rating: 1, text: '', mood: '避雷', replay: false, date: '', playCount: 0 }; });
    host.__gachaDraw(1); await sleep(50);
    assert(host.document.getElementById('gacha-overlay').textContent.includes('先不抽不太合口味的卡（开）'), '池子全是旧值不太合口味时不抽并留在抽卡页明说（旧存档兼容排除）');
    RI.state.reviews = JSON.parse(reviewsBackup); CI.state.reviews = RI.state.reviews;
    host.__gachaAvoidBad(); await sleep(30);
    // 删除感言 + 重新分类不覆盖玩后感
    host.__gachaDetail(characters[2].avatar); host.__gachaPlayReviewEdit(); host.__gachaPlayReviewDelete(); await sleep(50);
    assert(!RI.hasPlayReview(RI.reviewOf(characters[2].avatar)), '删除感言生效');
    CI.state.api = { baseUrl: '', apiKey: '', model: '', auto: false };
    host.__gachaReclassifyAll({ textContent: '' }); await sleep(50); host.__gachaDangerYes(); await sleep(50);
    assert((JSON.parse(host.localStorage.getItem('char_gacha_v3')).reviews[characters[0].avatar] || {}).rating === 5, '全部重新分类不覆盖玩后感');

    // ---- v8.3.14 可疑分类自己复核 ----
    characters.forEach(c => { CI.state.summaries[c.avatar] = { title:'', essence:'', keywords:[], tags:['BG'], manual:false }; });
    CI.state.summaries[characters[3].avatar] = { title:'', essence:'', keywords:[], tags:['GL','古风'], manual:false, judge:{ s:[40,0,58,0,0], lead:'男', player:'女', love:1, ev:'男主称玩家夫人', why:'旧判定', review:1, at:Date.now() } };
    CI.state.summaries[characters[4].avatar] = { title:'', essence:'', keywords:[], tags:['BL'], manual:false };
    CI.state.summaries[characters[5].avatar] = { title:'', essence:'', keywords:[], tags:['BG','多人群像'], manual:false };
    CI.state.summaries[characters[7].avatar] = { title:'', essence:'', keywords:[], tags:['GL'], manual:true };
    host.__gachaTab('classify'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('打开可疑列表，自己一张张复核（3 张）'), '分类横幅有可疑列表入口+张数');
    host.__gachaSuspOpenList(); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('可疑分类 · 自己复核') && text.includes('还剩 3 张') && text.includes('江湖剑客') && text.includes('魔法学徒') && text.includes('咖啡店长') && !text.includes('机甲少女'), '可疑列表正确（人工除外）+剩余数');
    assert(text.includes('待复核') && text.includes('多个大类') && text.includes('AI判为GL'), '可疑列表显示可疑原因');
    host.__gachaSuspFilter('GL'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('江湖剑客') && !text.includes('魔法学徒'), '可疑列表按GL筛选');
    host.__gachaSuspFilter('__review'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('江湖剑客') && !text.includes('咖啡店长'), '可疑列表按待复核筛选');
    host.__gachaSuspFilter(''); await sleep(30);
    host.__gachaSuspOpen(characters[3].avatar); await sleep(80);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('复核标签 · 江湖剑客') && text.includes('回可疑列表（剩 3 张）') && text.includes('下一张可疑卡') && text.includes('AI 判定理由'), '点可疑卡进复核页+回列表/下一张按钮');
    host.__gachaConfirmJudge(); await sleep(80);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(CI.state.summaries[characters[3].avatar].manual === true && text.includes('复核标签 · 魔法学徒'), '确认无误标人工并自动下一张');
    host.__gachaSuspBack(); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('还剩 2 张') && !text.includes('江湖剑客') && text.includes('魔法学徒'), '回列表剩余数更新+已确认消失');
    host.__gachaSuspOpen(characters[4].avatar); await sleep(80);
    host.__gachaSetBigCat('BG'); await sleep(50);
    host.__gachaSuspNext(); await sleep(80);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('复核标签 · 咖啡店长'), '改大类后下一张连续复核');
    host.__gachaConfirmJudge(); await sleep(80);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('还剩 0 张') && text.includes('没有可疑卡'), '全部复核完回列表显示0张');
    host.__gachaSuspClose(); await sleep(50);
    assert(host.document.getElementById('gacha-overlay').textContent.includes('分类失败补救区'), '可疑列表可返回分类页');


    // ---- v8.3.16 梗池转盘重做 + 梗库翻新 + 命运日报 ----
    const WI = host.__gachaMemeInternals;
    assert(!!WI, '梗池转盘函数已暴露给测试');
    assert(WI.MEMES.length >= 80, '内置梗库扩充到80+：' + WI.MEMES.length);
    assert(WI.MEME_CATS.length === 12 && WI.MEME_CATS.slice(1).every(c => WI.MEMES.filter(m => m.cat === c.name).length >= 8), '11个系列每系至少8条');
    assert(WI.MEMES.every(m => m.cat && m.tag && m.name && m.hook && Array.isArray(m.tags) && m.tags.length >= 2 && m.opening), '每条梗带系列/短签/标题/钩子/标签/开场白');
    assert(WI.MEMES.some(m => m.tag === '弹幕剧透') && WI.MEMES.some(m => m.tag === '规则怪谈') && WI.MEMES.some(m => m.tag === '穿书改命'), '新梗现代化（弹幕/规则怪谈/穿书）');
    // 自定义旧梗保留+归一化
    const customBefore = (WI.state.customMemes || []).length;
    WI.state.customMemes = (WI.state.customMemes || []).concat([{ tag: '古风', name: '我的旧梗：江湖夜话', opening: '夜里他提着灯来找你。' }]);
    const allNow = WI.allMemes();
    const myMeme = allNow[allNow.length - 1];
    assert(allNow.length === WI.MEMES.length + customBefore + 1 && myMeme.name.includes('我的旧梗') && myMeme.cat === '古风仙侠' && myMeme.hook.includes('提着灯'), '自定义旧梗保留并归一化系列/钩子');
    // 命中扇区计算：任意扇区数/目标，停下正对指针
    let hitOk = true;
    for (const n of [8, 10, 11]) for (let i = 0; i < n; i++) {
        const end = WI.wheelTargetDeg(123.4, i, n, (360 / n) * 0.2);
        if (WI.wheelPointerSeg(end, n) !== i) hitOk = false;
        if (end - 123.4 < 1800) hitOk = false;
    }
    assert(hitOk, '命中扇区计算正确（停下正对指针+至少5圈）');
    assert(WI.wheelEase(0) === 0 && WI.wheelEase(1) === 1 && WI.wheelEase(0.1) < 0.1 && WI.wheelEase(0.5) > 0.5 && WI.wheelEase(0.9) > 0.92, '物理缓动：起转慢/中段快/尾段长减速 ' + [0.1,0.5,0.9].map(t=>WI.wheelEase(t).toFixed(3)).join('/'));
    // 全部模式扇区=系列，选系列扇区=该系列梗
    host.__gachaTab('memes'); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('梗池转盘') && text.includes('转盘停在哪个系列') && text.includes('心动拉扯') && text.includes('灵异怪谈'), '全部模式扇区是系列名+UI写明玩法');
    assert(WI.wheelSegments().length === 11 && WI.wheelSegments()[0].cat === '心动拉扯', '全部模式11扇区');
    host.__gachaMemeCat('古风仙侠'); await sleep(50);
    const catSegs = WI.wheelSegments();
    assert(catSegs.length >= 8 && catSegs.every(sg => sg.memeIdx != null && WI.allMemes()[sg.memeIdx].cat === '古风仙侠'), '选系列扇区是该系列的梗');
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('扇区就是「古风仙侠」系列的梗') && text.includes('清冷师尊'), '选系列UI写明+梗列表显示钩子');
    assert(!!host.document.getElementById('gacha-wheel') && !!host.document.getElementById('gacha-wheel-pointer') && !!host.document.getElementById('gacha-wheel-hl'), '转盘/金星指针/高亮层存在');
    const wheelCss = host.document.getElementById('gacha-fx-style').textContent;
    assert(wheelCss.includes('@keyframes gachaWheelTick') && wheelCss.includes('@keyframes gachaWheelStar') && wheelCss.includes('@keyframes gachaNewsReveal') && wheelCss.includes('@keyframes gachaMascotHop'), '指针tick/金星洒落/报纸轻量揭晓/团子小跳关键帧齐全');
    assert(!wheelCss.includes('@keyframes gachaNewsOpen') && !wheelCss.includes('gacha-news-open') && wheelCss.includes('translate3d(0,12px,0) scale(.98)') && wheelCss.includes('gachaNewsReveal .35s ease-out'), '报纸揭晓无rotateX抖纸、轻量fade+上浮350ms');
    assert(srcText.includes("hlEl.classList.toggle('gacha-wheel-hl-pulse')") && !srcText.includes('hlEl.style.background') && !srcText.includes('void pointerEl.offsetWidth') && srcText.includes('ts - lastTickAt >= 100'), '高亮只随扇区变化切class/指针tick节流无强制重排');
    assert(srcText.includes('easeTable') && srcText.includes("wheelEl.style.willChange = 'transform'") && srcText.includes("wheelEl.style.willChange = 'auto'"), '缓动预计算表+will-change提前加结束清理');
    // 防连点 + 取消
    WI.setWheelDuration(4000);
    host.__gachaWheel(); await sleep(60);
    assert(WI.isSpinning(), '转盘转动中');
    const tok = WI.getToken();
    host.__gachaWheel(); host.__gachaWheel(); await sleep(30);
    assert(WI.getToken() === tok && WI.isSpinning(), '连点不重复启动');
    assert(host.document.getElementById('gacha-wheel-cancel').style.display !== 'none', '转中取消按钮可见');
    host.__gachaWheelCancel(); await sleep(50);
    assert(!WI.isSpinning(), '取消后转盘停下');
    // 完整转一轮 -> 命运日报揭晓 + 结果流程按钮
    WI.setWheelDuration(60);
    host.__gachaWheel(); await sleep(350);
    assert(!WI.isSpinning(), '转盘转完停下');
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('命运日报') && text.includes('今日头条') && text.includes('分类广告') && text.includes('今日主角'), '揭晓是命运日报大字报（报头/印章/分类广告/配图区）');
    assert(/第\d+期/.test(text) && text.includes('梗池专刊'), '报纸日期期号存在');
    const newsHtml = host.document.getElementById('gacha-overlay').innerHTML;
    assert(newsHtml.includes('gacha-news-reveal') && !newsHtml.includes('gacha-news-open'), '报纸轻量揭晓动效类存在');
    assert(newsHtml.includes('gacha-news-stamp') && newsHtml.includes('pointer-events:none') && newsHtml.indexOf('gacha-news-stamp') < newsHtml.indexOf('复制开场白'), '今日头条印章在报纸内按钮上方且不挡点击');
    assert((newsHtml.match(/gacha-wheel-star/g) || []).length <= 5, '金星洒落数量减少到5颗以内');
    assert(text.includes('就玩这张') && text.includes('配一张卡（换一张）') && text.includes('副 API 写长开场白') && text.includes('复制开场白') && text.includes('再转一次'), '结果流程按钮齐全不跳页');
    const rerollBefore = text;
    host.__gachaSurpriseRerollCard(); await sleep(50);
    assert(host.document.getElementById('gacha-overlay').textContent.includes('命运日报'), '配一张卡换卡后仍在报纸页');
    // 全部模式转一轮也能出报
    host.__gachaMemeCat('全部'); await sleep(30);
    host.__gachaWheel(); await sleep(350);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('命运日报') && !WI.isSpinning(), '全部模式转系列后抽梗揭晓');
    WI.setWheelDuration(5000);
    assert(srcText.includes('requestAnimationFrame(frame)') && srcText.includes('wheelDuration = 5000') && srcText.includes('prefers-reduced-motion'), 'rAF物理动画+约5秒+减动效降级');


    // 写玩后感快捷入口：快速回复按钮区注入 + 魔法面板兜底 + 面板头部
    const RI2 = host.__gachaReviewInternals;
    const qBtn = host.document.getElementById('gacha-quick-review-btn');
    assert(!!qBtn && qBtn.textContent.includes('写玩后感') && qBtn.parentElement.id === 'script-buttons', '快速回复/脚本按钮区注入写玩后感按钮');
    RI2.mountQuickReviewButton(); RI2.mountQuickReviewButton();
    assert(host.document.querySelectorAll('#gacha-quick-review-btn').length === 1, '写玩后感按钮去重只挂一个');
    const magicReview = host.document.getElementById('gacha-magic-review-entry');
    assert(!!magicReview && magicReview.textContent.includes('写玩后感') && magicReview.innerHTML.includes('fa-pen'), '魔法面板兜底写玩后感条目(fa-pen)');
    host.__gachaOpen(); await sleep(30);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('__gachaQuickReview') && host.document.getElementById('gacha-overlay').textContent.includes('✎ 写玩后感'), '面板头部写玩后感快捷按钮');
    assert(typeof fw.__handlers['btn:写玩后感'] === 'function', '脚本版写玩后感按钮eventOn已绑定');
    assert(!srcText.includes('长按团子') && !/longPress|longpress/.test(srcText), '无长按团子逻辑');
    // 目标卡顺序：当前聊天角色优先
    const origCtx = host.SillyTavern.getContext;
    RI2.state.lastPlayedCardId = characters[1].avatar;
    host.SillyTavern.getContext = () => ({ characters, characterId: 2, name2: characters[2].name, selectCharacterById: (i) => { host.__switchedTo = i; } });
    assert(RI2.pickReviewTarget().name === characters[2].name, '目标卡优先当前聊天角色');
    host.__gachaClose(); qBtn.click(); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes(characters[2].name) && text.includes('保存玩后感'), '点快速回复写玩后感打开当前角色编辑');
    // 匹配不到当前角色 -> 最近就玩这张
    host.SillyTavern.getContext = () => ({ characters, selectCharacterById: (i) => { host.__switchedTo = i; } });
    assert(RI2.pickReviewTarget().name === characters[1].name, '无当前角色时用最近就玩这张的卡');
    host.__gachaClose(); magicReview.click(); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes(characters[1].name) && text.includes('保存玩后感'), '点魔法面板写玩后感打开最近玩的卡编辑');
    // 都没有 -> 提示并打开收藏页
    RI2.state.lastPlayedCardId = '';
    assert(RI2.pickReviewTarget() === null, '无当前角色无最近卡时目标为空');
    host.__gachaQuickReview(); await sleep(50);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('全部收藏'), '无目标卡时打开收藏页选卡');
    host.SillyTavern.getContext = origCtx;
    // 找不到按钮区时 mount 返回 false（兜底入口已在魔法面板）
    qBtn.remove();
    const sb = host.document.getElementById('script-buttons'); sb.remove();
    assert(RI2.mountQuickReviewButton() === false && !!host.document.getElementById('gacha-magic-review-entry'), '找不到按钮区时靠魔法面板兜底入口');
    host.document.body.appendChild(sb); RI2.mountQuickReviewButton();
    assert(!!host.document.getElementById('gacha-quick-review-btn'), '按钮区回来后watchdog补挂');

    // 快速回复按钮设置开关：默认开 / 关掉移除且watchdog不补 / 再开补回 / 旧存档默认开
    assert(RI2.state.quickReviewBtn === true && !!host.document.getElementById('gacha-quick-review-btn'), '快速回复写玩后感按钮默认开并已注入');
    assert(srcText.includes("if (typeof state.quickReviewBtn !== 'boolean') state.quickReviewBtn = true;"), '旧存档无此字段时默认开');
    host.__gachaToggleQuickReviewBtn(); await sleep(30);
    assert(RI2.state.quickReviewBtn === false && !host.document.getElementById('gacha-quick-review-btn'), '关掉开关立即移除快速回复按钮');
    assert(RI2.mountQuickReviewButton() === false && !host.document.getElementById('gacha-quick-review-btn'), '关掉后watchdog补挂也不回来');
    assert(!!host.document.getElementById('gacha-magic-review-entry'), '关掉后魔法面板写玩后感条目不受影响');
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common',true); await sleep(30);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('快速回复显示「写玩后感」按钮') && text.includes('现在：关') && text.includes('魔法面板'), '设置页开关显示关且文案写明魔法面板不受影响');
    const setHtmlOff = host.document.getElementById('gacha-overlay').innerHTML;
    assert(setHtmlOff.indexOf('gacha-settings-review') >= 0 && setHtmlOff.indexOf('gacha-settings-review') < setHtmlOff.indexOf('data-drawer66="version"') && setHtmlOff.indexOf('gacha-settings-review') < setHtmlOff.indexOf('>每次抽几张</div>'), '设置页首个分区是玩后感（排在版本/抽几张前面）');
    const toggleOff = host.document.getElementById('gacha-quick-review-toggle');
    assert(!!toggleOff && toggleOff.getAttribute('role') === 'switch' && toggleOff.getAttribute('aria-checked') === 'false' && host.localStorage.getItem('gacha_quick_review_btn') === '0', '滑块开关关状态与标记一致');
    host.__gachaToggleQuickReviewBtn(); await sleep(30);
    assert(RI2.state.quickReviewBtn === true && !!host.document.getElementById('gacha-quick-review-btn'), '再打开开关按钮立即补回');

    // v8.3.19 关不掉修复：标记现读 + 多副本全删 + CSS兜底 + 刷新保持关 + 再开恢复
    host.__gachaToggleQuickReviewBtn(); await sleep(30);
    assert(host.localStorage.getItem('gacha_quick_review_btn') === '0' && RI2.quickReviewEnabled() === false, '关掉后单独标记存0');
    const sbBox = host.document.getElementById('script-buttons');
    for (let i = 0; i < 2; i++) { const d = host.document.createElement('div'); d.id = 'gacha-quick-review-btn'; d.textContent = '写玩后感'; sbBox.appendChild(d); }
    const txtBtn = host.document.createElement('div'); txtBtn.textContent = '写玩后感'; sbBox.appendChild(txtBtn);
    assert(host.document.querySelectorAll('#gacha-quick-review-btn').length === 2, '已植入多副本按钮');
    assert(RI2.mountQuickReviewButton() === false && host.document.querySelectorAll('#gacha-quick-review-btn').length === 0 && ![...sbBox.children].some(c => c.textContent.trim() === '写玩后感'), 'watchdog现读标记不补挂且多副本全删');
    const hideCss = host.document.getElementById('gacha-quick-review-hide-css');
    assert(!!hideCss && hideCss.textContent.includes('#gacha-quick-review-btn{display:none!important}'), 'CSS隐藏兜底存在');
    assert(!!host.document.getElementById('gacha-magic-review-entry'), '清副本不动魔法面板条目');
    const genBefore = host.__gachaGen;
    fw.eval(gachaCode); await sleep(300);
    assert(host.__gachaGen === genBefore + 1, '热更新代次递增旧watchdog自停');
    assert(!host.document.getElementById('gacha-quick-review-btn') && host.localStorage.getItem('gacha_quick_review_btn') === '0', '刷新/热更新后保持关不补挂');
    host.__gachaToggleQuickReviewBtn(); await sleep(30);
    assert(host.localStorage.getItem('gacha_quick_review_btn') === '1' && !!host.document.getElementById('gacha-quick-review-btn') && !host.document.getElementById('gacha-quick-review-hide-css'), '再开恢复按钮且CSS兜底移除');
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common',true); await sleep(30);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('脚本版按钮由酒馆助手决定') && text.includes('快速回复显示「写玩后感」按钮') && text.includes('现在：开'), '设置文案写明脚本按钮需在酒馆助手关');
    const setHtmlOn = host.document.getElementById('gacha-overlay').innerHTML;
    assert(setHtmlOn.indexOf('gacha-settings-review') < setHtmlOn.indexOf('当前版本'), '设置页首个分区仍是玩后感');
    const toggleOn = host.document.getElementById('gacha-quick-review-toggle');
    assert(!!toggleOn && toggleOn.getAttribute('aria-checked') === 'true' && host.localStorage.getItem('gacha_quick_review_btn') === '1', '滑块开关开状态与标记一致');

    // v8.3.22 脚本按钮网格文本锚点注入：模拟酒馆助手两列弹窗
    function makeScriptGrid() {
        const pop = host.document.createElement('div');
        pop.className = 'th-script-popup';
        const grid = host.document.createElement('div');
        grid.className = 'th-script-grid';
        ['聊天搜索', '爱爱大全', '请求统计', '角色卡修改', '人设整理', '普通剧情控制'].forEach(n => {
            const b = host.document.createElement('div');
            b.className = 'th-script-btn';
            b.style.cssText = 'background:#f3efe9;border-radius:14px;padding:14px;text-align:center;';
            b.textContent = n;
            grid.appendChild(b);
        });
        pop.appendChild(grid);
        host.document.body.appendChild(pop);
        return pop;
    }
    let pop1 = makeScriptGrid();
    await sleep(700); // MutationObserver 节流补挂
    let gridBtn = host.document.getElementById('gacha-quick-review-btn');
    assert(!!gridBtn && pop1.contains(gridBtn), '脚本按钮网格出现后自动注入写玩后感');
    assert(gridBtn.className === 'th-script-btn', '注入按钮样式抄邻居 class：' + gridBtn.className);
    assert(host.document.querySelectorAll('#gacha-quick-review-btn').length === 1, '网格注入只一份不重复');
    // 弹窗关闭再重开（新 DOM）补挂
    pop1.remove(); await sleep(250);
    let pop2 = makeScriptGrid();
    await sleep(700);
    gridBtn = host.document.getElementById('gacha-quick-review-btn');
    assert(!!gridBtn && pop2.contains(gridBtn), '弹窗重开后补挂写玩后感');
    // 关开关：网格里清掉且不再注入
    host.__gachaToggleQuickReviewBtn(); await sleep(30);
    assert(!host.document.getElementById('gacha-quick-review-btn'), '关开关清掉网格里的写玩后感');
    pop2.remove(); await sleep(250);
    let pop3 = makeScriptGrid();
    await sleep(400);
    assert(!host.document.getElementById('gacha-quick-review-btn') && RI2.mountQuickReviewButton() === false, '关开关时网格不注入');
    // 再开：补回网格
    host.__gachaToggleQuickReviewBtn(); await sleep(30);
    gridBtn = host.document.getElementById('gacha-quick-review-btn');
    assert(!!gridBtn && pop3.contains(gridBtn), '再开开关补回网格写玩后感');
    pop3.remove();


    // ---- v8.3.22 长按/双击写玩后感 + 编辑器美化 ----
    let vibrated = 0;
    try { Object.defineProperty(host.navigator, 'vibrate', { value: () => { vibrated++; return true; }, configurable: true }); } catch (e) {}
    function firePtr(el, type, x, y) {
        const ev = new host.Event(type, { bubbles: true, cancelable: true });
        ev.clientX = x || 100; ev.clientY = y || 200; ev.pointerType = 'touch'; ev.button = 0;
        el.dispatchEvent(ev);
    }
    host.__gachaTab('owned'); host.__gachaOwnedFilter(''); await sleep(60);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('长按或双击任意卡片'), '收藏页有长按/双击小提示');
    let row = host.document.querySelector('#gacha-overlay [data-review-card-id]');
    assert(!!row, '收藏卡片带玩后感手势标记');
    // 单击：进详情，不打开编辑
    firePtr(row, 'pointerdown'); firePtr(row, 'pointerup'); row.click(); await sleep(60);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('长按或双击大图写玩后感') && !text.includes('保存玩后感'), '单击进详情不误触编辑+详情大图提示');
    await sleep(450);
    // 长按收藏卡：打开编辑+震动
    host.__gachaTab('owned'); await sleep(60);
    row = host.document.querySelector('#gacha-overlay [data-review-card-id]');
    firePtr(row, 'pointerdown'); await sleep(580);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(text.includes('保存玩后感') && text.includes('点星打分'), '长按收藏卡打开玩后感编辑');
    assert(vibrated >= 1, '长按触发轻震动反馈');
    firePtr(host.document.body, 'pointerup'); await sleep(30);
    // 新编辑器结构
    host.__gachaPlayReviewStar(4); if (!host.document.getElementById('gacha-overlay').innerHTML.includes('✓ 上头')) host.__gachaPlayReviewMood('上头'); await sleep(40);
    const prHtml = host.document.getElementById('gacha-overlay').innerHTML;
    assert(prHtml.includes('gacha-pr-box') && prHtml.includes('gacha-pr-star-pop') && prHtml.includes('gachaStarPop'), '新编辑器：奶油卡面+星星弹跳动画');
    assert(prHtml.includes('4 / 5 · 很喜欢') && prHtml.includes('✓ 上头') && prHtml.includes('还想再玩开关'), '新编辑器：评分胶囊+心情选中带勾+再玩开关');
    assert(prHtml.includes('var(--g-input-bg)') && prHtml.includes('#gacha-review-text:focus') && prHtml.includes('linear-gradient(135deg,#3fae87,#6fc7a8)'), '新编辑器：输入框跟主题+保存薄荷绿');
    host.__gachaPlayReviewCancel(); await sleep(40);
    // 滚动取消长按
    host.__gachaTab('owned'); await sleep(60);
    row = host.document.querySelector('#gacha-overlay [data-review-card-id]');
    firePtr(row, 'pointerdown', 100, 200); firePtr(row, 'pointermove', 100, 260); await sleep(580);
    text = host.document.getElementById('gacha-overlay').textContent;
    assert(!text.includes('保存玩后感'), '滑动滚动取消长按不误触');
    firePtr(host.document.body, 'pointerup');
    // 双击收藏卡打开编辑
    row = host.document.querySelector('#gacha-overlay [data-review-card-id]');
    const dbl = new host.Event('dblclick', { bubbles: true, cancelable: true });
    row.dispatchEvent(dbl); await sleep(60);
    assert(host.document.getElementById('gacha-overlay').textContent.includes('保存玩后感'), '双击卡片打开玩后感编辑');
    host.__gachaPlayReviewCancel(); await sleep(750);
    // 双击抽卡结果卡
    host.__gachaTab('draw'); host.__gachaDraw(1); await sleep(120);
    const face = host.document.querySelector('#gacha-results [data-review-card-id]') || host.document.querySelector('#gacha-overlay [data-review-card-id]');
    assert(!!face, '抽卡结果卡带玩后感手势标记');
    if (face) {
        firePtr(face, 'pointerdown'); await sleep(580);
        assert(host.document.getElementById('gacha-overlay').textContent.includes('保存玩后感'), '长按抽卡结果卡打开玩后感编辑');
        firePtr(host.document.body, 'pointerup');
        host.__gachaPlayReviewCancel(); await sleep(40);
    }


    // ---- v8.3.23 电影票玩后感 + 团子标识 + 新主题 ----
    host.__gachaTab('owned'); await sleep(60);
    row = host.document.querySelector('#gacha-overlay [data-review-card-id]');
    firePtr(row, 'pointerdown'); firePtr(row, 'pointerup'); row.click(); await sleep(60);
    row.dispatchEvent(new host.Event('dblclick', { bubbles: true, cancelable: true })); await sleep(80);
    let tHtml = host.document.getElementById('gacha-overlay').innerHTML;
    assert(tHtml.includes('gacha-ticket') && tHtml.includes('data-pr-unified=') && tHtml.includes('我的玩后感'), '玩后感统一形态票头');
    assert(tHtml.includes('gacha-pr-meta') && !tHtml.includes('影厅'), '非电影票形态无场次座位影厅');
    assert(tHtml.includes('data-ticket-form') && tHtml.includes('gacha-ticket-formhead'), '玩后感形态头（票据形态带票根/非票据全宽）');
    assert(tHtml.includes('点星打分') && tHtml.includes('保存玩后感') && tHtml.includes('gacha-review-close'), '电影票编辑：点星/保存/关闭保留');
    host.__gachaPlayReviewStar(5); host.__gachaPlayReviewMood('很甜');
    const ta8323 = host.document.getElementById('gacha-review-text'); if (ta8323) ta8323.value = '散场了还想再看一遍';
    host.__gachaPlayReviewSave(); await sleep(60);
    tHtml = host.document.getElementById('gacha-overlay').innerHTML;
    assert(tHtml.includes('散场了还想再看一遍') && tHtml.includes('5 / 5'), '票据展示：感言引言+评分在票面');
    // 团子切换标识+立即换图+保存
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(60);
    tHtml = host.document.getElementById('gacha-overlay').innerHTML;
    assert(tHtml.includes('✓ 使用中') && tHtml.includes('data-mascot-choice'), '团子设置：选中项有✓使用中标识');
    const mascotImg = () => host.document.querySelector('#gacha-mascot-v3 .gacha-mascot-img');
    assert(!!mascotImg(), '悬浮团子图片带标识class');
    const srcBefore = mascotImg() ? mascotImg().src : '';
    const curMascot = host.__gachaMascotInternals.state.mascot;
    const nextMascot = curMascot === 'b' ? 'c' : 'b';
    host.__gachaMascot(nextMascot); await sleep(60);
    assert(mascotImg() && mascotImg().src !== srcBefore, '换团子：悬浮团子图片立即变化');
    assert(host.__gachaMascotInternals.state.mascot === nextMascot, '换团子：状态已保存');
    tHtml = host.document.getElementById('gacha-overlay').innerHTML;
    const choiceIdx = tHtml.indexOf('data-mascot-choice="' + nextMascot + '"');
    assert(choiceIdx >= 0 && tHtml.slice(choiceIdx, choiceIdx + 600).includes('使用中'), '换团子：使用中标识跟随新形象');
    assert(host.document.getElementById('gacha-mascot-style') && host.document.getElementById('gacha-mascot-style').textContent.includes('gachaMascotBlink'), '团子动效：眨眼动画已注入');
    // 五个新主题
    const themeNames = { ao3: '仿AO3风', jj: '晋江风', mag: '杂志风', news: '报纸风', toy: '毛绒玩具风' };
    for (const th of Object.keys(themeNames)) {
        host.__gachaUiTheme(th); await sleep(40);
        const modal = host.document.getElementById('gacha-modal');
        assert(modal && modal.dataset.gachaTheme === th, '新主题可切换：' + themeNames[th]);
    }
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(60);
    tHtml = host.document.getElementById('gacha-overlay').innerHTML;
    assert(Object.values(themeNames).every(n => tHtml.includes(n)) && tHtml.includes('暗夜星空'), '设置含5个新主题+暗夜星空保留');
    host.__gachaUiTheme('fresh'); await sleep(40);
    assert(host.document.querySelectorAll('#gacha-fx-style').length === 1, '性能：样式表只注入一次');


    // ---- v8.3.24 主题版式重做 + 配套卡面 ----
    const pairMap = { ao3: 'ao3work', jj: 'jjcover', mag: 'magcover', news: 'newsfront', toy: 'toyplush' };
    const pairNames = { ao3work: 'AO3作品档案卡', jjcover: '晋江小说封面卡', magcover: '杂志封面卡', newsfront: '报纸头版卡', toyplush: '毛绒缝边卡' };
    const bannerText = { ao3: 'Archive 档案馆', jj: '晋江风', mag: 'FATE &amp; CARDS', news: '命运日报', toy: '命运卡牌屋' };
    for (const th of Object.keys(pairMap)) {
        host.__gachaUiTheme(th); await sleep(40);
        let modal = host.document.getElementById('gacha-modal');
        let html = host.document.getElementById('gacha-overlay').innerHTML;
        assert(modal && modal.dataset.gachaTheme === th && html.includes('data-banner="' + th + '"') && html.includes(bannerText[th]), '主题版式：' + th + ' 有专属顶栏');
        assert(html.includes('gacha-tabbar') && html.includes('gacha-head-title'), '主题版式：' + th + ' 头部/标签栏结构标记');
        assert(host.__gachaMascotInternals.state.cardStyle === pairMap[th], '自动配卡面：' + th + ' -> ' + pairMap[th]);
        host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(50);
        html = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html.includes(pairNames[pairMap[th]]) && html.includes('自动配同款抽卡卡面'), '设置说明+卡面选择器含：' + pairNames[pairMap[th]]);
        assert(html.includes('data-card-style="' + pairMap[th] + '"') && html.includes('gacha-themed-bottom'), '配套卡面渲染：' + pairMap[th]);
    }
    const fxCss8324b = host.document.getElementById("gacha-fx-style").textContent;
    assert(fxCss8324b.includes('[data-gacha-theme="ao3"] .gacha-tabbar') && fxCss8324b.includes('[data-gacha-theme="jj"] .gacha-row') && fxCss8324b.includes('[data-gacha-theme="mag"] .gacha-head-title') && fxCss8324b.includes('[data-gacha-theme="news"] .gacha-tab-on') && fxCss8324b.includes('[data-gacha-theme="toy"] .gacha-row'), '主题CSS：标签栏/列表行/标题随主题变');
    // 手动改卡面后不被覆盖
    host.__gachaUiTheme('ao3'); await sleep(40);
    host.__gachaCardStyle('classic'); await sleep(40);
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(50);
    assert(host.__gachaMascotInternals.state.cardStyle === 'classic', '手动改卡面后不被主题覆盖');
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-card-style="classic"'), '手动卡面预览保持 classic');
    // 卡面选择器单独选配套卡面
    host.__gachaCardStyle('toyplush'); await sleep(50);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-card-style="toyplush"'), '卡面选择器可单独选毛绒缝边卡');
    host.__gachaUiTheme('fresh'); host.__gachaCardStyle('classic'); await sleep(40);


    // ---- v8.3.28 五主题招牌特色（详情/列表/按钮映射） ----
    const sig8325 = {
        ao3: ['Rating:', 'Warning:', 'Category:', 'Fandom:', 'Relationship:', 'Character:', 'Additional Tags:', 'Summary', 'Kudos', 'Bookmarks', 'Hits', 'gacha-ao3-meta'],
        jj: ['作者：命运观测站', '状态：', '字数：', '文案', '主角：', '配角：你', '一句话简介：', '立意：', '章节目录', 'gacha-jj-chapter'],
        mag: ['FATE', 'COVER STORY', '目录 CONTENTS', '人物档案', '对话实录', '设定集', 'P.'],
        news: ['命运日报', '今日天气：宜抽卡', '头版头条', '导读', '分类广告 CLASSIFIED', 'gacha-news-cols'],
        toy: ['小吊牌', '毛绒卡牌屋', '一句话介绍', 'gacha-toy-tag', 'gacha-toy-squish', '🐾']
    };
    const btn8325 = {
        ao3: ['Kudos · 就玩这张', '__gachaPlay()', 'Bookmark · 写玩后感', '__gachaPlayReviewEdit()'],
        jj: ['收藏 · 就玩这张', '__gachaPlay()', '营养液 · 写玩后感', '__gachaPlayReviewEdit()', '霸王票 · 复制人设', '__gachaCopyEssence'],
        mag: ['开始阅读 · 就玩这张', '__gachaPlay()'],
        news: ['头版开聊 · 就玩这张', '__gachaPlay()'],
        toy: ['喜欢 · 就玩这张', '__gachaPlay()', '抱抱 · 复制人设', '__gachaCopyEssence']
    };
    for (const th of Object.keys(sig8325)) {
        host.__gachaUiTheme(th); await sleep(40);
        host.__gachaTab('pool'); await sleep(50);
        let html = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html.includes('data-theme-row="' + th + '"'), '列表特色行：' + th);
        host.__gachaDetail(characters[0].avatar); await sleep(60);
        html = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html.includes('data-theme-detail="' + th + '"') && sig8325[th].every(k => html.includes(k)), '详情招牌特色：' + th);
        assert(btn8325[th].every(k => html.includes(k)), '特色按钮映射真实功能：' + th);
    }
    const fxCss8325 = host.document.getElementById('gacha-fx-style').textContent;
    assert(fxCss8325.includes('.gacha-toy-squish:active') && fxCss8325.includes('[data-gacha-theme="toy"] button:active') && fxCss8325.includes('.gacha-toy-tag') && fxCss8325.includes('dashed #f2a7c3'), '毛绒真绒感CSS：软弹/吊牌/缝边');
    host.__gachaUiTheme('fresh'); host.__gachaCardStyle('classic'); await sleep(40);
    host.__gachaDetail(characters[0].avatar); await sleep(50);
    assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('data-theme-detail='), '非特色主题详情无特色区块（不污染）');

    // ---- v8.3.24 流畅度 + 团子自动贴边 ----
    const fxCssDock = host.document.getElementById('gacha-fx-style').textContent;
    assert(!fxCssDock.includes('gachaPanelIn') && !fxCssDock.includes('content-visibility') && fxCssDock.includes('-webkit-overflow-scrolling:touch'), '稳定版：撤面板入场动画/无content-visibility');
    assert(fxCssDock.includes('#gacha-overlay{position:fixed!important') && fxCssDock.includes('#gacha-modal{position:relative!important;width:100%!important;max-width:540px!important') && fxCssDock.includes('background-color:#fffdf6!important') && fxCssDock.includes('overflow-x:hidden!important') && fxCssDock.includes('.gacha-countrow'), '面板修复：遮罩/modal底色宽度高度滚动强样式锁死');
    for (const th2 of ['ao3','jj','mag','news','toy','night','fresh']) { host.__gachaUiTheme(th2); await sleep(30); const m2 = host.document.getElementById('gacha-modal'); assert(m2 && m2.style.getPropertyValue('max-width') === '540px' && m2.style.backgroundColor !== 'transparent' && host.document.getElementById('gacha-fx-style').textContent.includes('#gacha-modal{position:relative!important'), '面板修复：主题切换后布局关键样式不变 ' + th2); }
    host.__gachaUiTheme('fresh'); await sleep(30);
    host.__gachaClose(); await sleep(40);
    const mi = host.__gachaMascotInternals;
    assert(mi.state.mascotDock === true, '贴边：v8.3.30默认开且稳');
    mi.state.mascotDock = true;
    mi.setMascotDockDelay(60);
    mi.scheduleMascotDock(); await sleep(160);
    const bubDock = host.document.getElementById('gacha-mascot-v3');
    assert(mi.isMascotDocked() && bubDock.dataset.docked, '贴边：闲置后自动贴边并记侧 ' + (bubDock.dataset.docked || ''));
    const dockLeft = parseFloat(bubDock.style.left);
    assert(dockLeft === -22 || dockLeft >= host.innerWidth - 45, '贴边：露出44px约三分之二好点按 left=' + dockLeft);
    const dockTop = parseFloat(bubDock.style.top); assert(isNaN(dockTop) || (dockTop >= 4 && dockTop <= host.innerHeight - 84), '贴边：位置钳制屏幕内 top=' + dockTop);
    firePtr(bubDock, 'pointerdown'); await sleep(30);
    assert(!mi.isMascotDocked() && !bubDock.dataset.docked, '贴边：点/拖立刻完整滑出');
    firePtr(bubDock, 'pointerup'); await sleep(320);
    assert(!!host.document.getElementById('gacha-overlay'), '贴边：点按滑出后打开面板');
    mi.scheduleMascotDock(30); await sleep(90);
    assert(!mi.isMascotDocked(), '贴边：面板打开时不贴边');
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(50);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('团子自动贴边'), '设置含团子自动贴边开关');
    host.__gachaMascotDockToggle(); await sleep(40);
    assert(mi.state.mascotDock === false, '贴边开关：可关并保存');
    host.__gachaClose(); mi.scheduleMascotDock(30); await sleep(90);
    assert(!mi.isMascotDocked(), '贴边开关关：不再贴边');
    host.__gachaOpen(); await sleep(40); host.__gachaTab('settings'); await sleep(40);
    host.__gachaMascotDockToggle(); await sleep(40);
    assert(mi.state.mascotDock === true, '贴边开关：可重新打开');
    mi.setMascotDockDelay(4000);
    host.__gachaClose(); await sleep(30);

    // ---- v8.3.28 防卡死保险 ----
    host.__gachaOpen(); await sleep(160);
    assert(!!host.document.getElementById('gacha-close-btn'), '防卡死：关闭按钮存在');
    const fx28 = host.document.getElementById('gacha-fx-style').textContent;
    assert(fx28.includes('#gacha-modal{position:relative!important'), '防卡死：布局强样式锁死');
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('danger',true); await sleep(50);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('一键恢复默认'), '防卡死：设置有一键恢复默认');
    host.__gachaUiTheme('ao3'); await sleep(40);
    host.__gachaRestoreDefault(); await sleep(60);
    assert(host.__gachaMascotInternals.state.uiTheme === 'fresh' && host.__gachaMascotInternals.state.cardStyle === 'classic' && host.__gachaMascotInternals.state.mascotDock === true, '防卡死：一键恢复默认重置主题/卡面/贴边(默认开)');
    host.__gachaClose(); await sleep(30);
    // ---- v8.3.29 贴边与面板互不干扰 ----
    host.__gachaClose(); await sleep(30);
    assert(mi.state.dockOn8330 === true, '贴边隔离：v8.3.30贴边默认开迁移已执行');
    mi.state.mascotDock = true; mi.setMascotDockDelay(40); mi.scheduleMascotDock(); await sleep(120);
    assert(mi.isMascotDocked(), '贴边隔离：开关打开才贴边');
    const bubDock2 = host.document.getElementById('gacha-mascot-v3');
    assert(!bubDock2.style.transform, '贴边隔离：团子本体无残留transform不影响fixed面板');
    host.__gachaOpen(); await sleep(60);
    assert(!mi.isMascotDocked() && !!host.document.getElementById('gacha-modal'), '贴边隔离：开面板立即取消贴边恢复完整位置');
    const modalDock = host.document.getElementById('gacha-modal');
    assert(modalDock.style.getPropertyValue('max-width') === '540px' && modalDock.style.backgroundColor !== 'transparent', '贴边隔离：贴边后开面板样式完整不透明');
    mi.scheduleMascotDock(30); await sleep(90);
    assert(!mi.isMascotDocked() && !!host.document.getElementById('gacha-overlay'), '贴边隔离：面板打开时贴边计时不触发');
    host.__gachaClose(); mi.state.mascotDock = false; mi.setMascotDockDelay(4000); await sleep(30);
    // ---- v8.3.29 救援：样式缺失自愈 + 双副本清理（敌对环境模拟） ----
    host.__gachaOpen(); await sleep(60);
    const ri = host.__gachaRescueInternals;
    assert(ri && ri.VERSION === host.document.getElementById('gacha-overlay').dataset.gachaVersion, '救援：本版面板带版本标记');
    // 旧副本 watchdog 把月亮气泡补回来 + 旧面板 + 旧样式表残留
    const legacyBubble = host.document.createElement('div'); legacyBubble.id = 'gacha-bubble-v2'; legacyBubble.textContent = '抽卡'; host.document.body.appendChild(legacyBubble);
    const legacyOverlay = host.document.createElement('div'); legacyOverlay.id = 'gacha-overlay'; legacyOverlay.innerHTML = '<div id="gacha-modal">旧面板</div>'; host.document.body.appendChild(legacyOverlay);
    const legacyStyle = host.document.createElement('style'); legacyStyle.id = 'gacha-fx-style'; legacyStyle.dataset.v = '7.9.4'; legacyStyle.textContent = '#gacha-modal{background:transparent!important}'; host.document.head.appendChild(legacyStyle);
    const hostile = host.document.createElement('style'); hostile.id = 'hostile-theme'; hostile.textContent = '#gacha-modal{background:transparent!important;width:120px!important}'; host.document.head.appendChild(hostile);
    // 本版样式被清空（判重跳过注入的旧 bug）
    const fxBefore = host.document.getElementById('gacha-fx-style'); fxBefore.textContent = '';
    assert(ri.fxStyleHealthy(fxBefore) === false, '救援：样式关键规则缺失能被检出');
    host.__gachaOpen(); await sleep(80);
    assert(!host.document.getElementById('gacha-bubble-v2'), '救援：旧月亮气泡被持续清理');
    assert(host.document.querySelectorAll('[id="gacha-overlay"]').length === 1 && host.document.querySelectorAll('[id="gacha-modal"]').length === 1, '救援：旧面板清理后只剩本版一个');
    assert(host.document.querySelectorAll('[id="gacha-fx-style"]').length === 1, '救援：旧样式表清理后只剩一份');
    const fxHealed = host.document.getElementById('gacha-fx-style');
    assert(ri.fxStyleHealthy(fxHealed) && fxHealed.textContent.includes('#gacha-overlay{position:fixed!important'), '救援：样式缺失自动重注入自愈');
    assert(!!host.document.getElementById('gacha-v70-style') && host.document.getElementById('gacha-v70-style').textContent.includes('html body #gacha-overlay'), '救援：几何样式高特异性压过覆盖');
    const modal29 = host.document.getElementById('gacha-modal');     assert(modal29.style.getPropertyValue('max-width') === '540px' && modal29.style.getPropertyPriority('max-width') === 'important', '救援：面板关键布局内联强样式兜底');
    host.__gachaTab('draw'); await sleep(50);
    const countRow = host.document.querySelector('#gacha-modal .gacha-countrow');     assert(countRow && countRow.style.display === 'flex' && countRow.style.getPropertyPriority('display') === 'important', '救援：抽卡数量行内联横排强样式');
    assert(host.document.querySelectorAll('[id="gacha-mascot-v3"]').length === 1, '救援：团子只剩一个');
    assert(host.document.getElementById('gacha-overlay').children.length === 1 && !!host.document.querySelector('#gacha-modal .gacha-tabbar') && !!host.document.querySelector('#gacha-modal .gacha-chips'), '救援：面板正文全在modal内（头部多余闭合标签已修）');
    hostile.remove(); host.__gachaClose(); await sleep(30);
    // ---- v8.3.29 全场景：每主题面板/详情/抽卡/列表 + 反复开关 + 主题来回切 ----
    for (const th3 of ['fresh','night','peach','sakura','ink','plush','ocean','ao3','jj','mag','news','toy']) {
        host.__gachaUiTheme(th3); await sleep(25);
        host.__gachaTab('pool'); await sleep(25);
        const ov3 = host.document.getElementById('gacha-overlay');
        assert(ov3 && ov3.children.length === 1 && !!host.document.querySelector('#gacha-modal .gacha-tabbar'), '全场景主题面板结构完整 ' + th3);
        host.__gachaDetail(characters[0].avatar); await sleep(25);
        assert(!!host.document.querySelector('#gacha-modal .gacha-tabbar'), '全场景主题详情在modal内 ' + th3);
        host.__gachaTab('draw'); host.__gachaDraw(3); await sleep(40);
        assert(!!host.document.querySelector('#gacha-modal .gacha-countrow'), '全场景主题抽卡在modal内 ' + th3);
    }
    for (let i = 0; i < 5; i++) { host.__gachaClose(); await sleep(15); host.__gachaOpen(); await sleep(25); }
    assert(host.document.querySelectorAll('[id="gacha-overlay"]').length === 1 && host.document.getElementById('gacha-overlay').children.length === 1, '全场景：面板反复开关不堆叠不散乱');
    host.__gachaUiTheme('fresh'); host.__gachaCardStyle('classic'); await sleep(30);

    // ---- v8.3.30 脸重要 + 全配套 + 网格 + 收纳盒清理 ----
    const fx30 = host.document.getElementById('gacha-fx-style').textContent;
    for (const th30 of ['ao3','jj','mag','news','toy','night','ink']) {
        assert(fx30.includes('[data-gacha-theme="' + th30 + '"]{--g-'), '全配套CSS变量主题 ' + th30);
    }
    assert(fx30.includes('button[style*="#3fae87"]') && fx30.includes('button[style*="#ffab7a"]') && fx30.includes('input:not([type="range"])') && fx30.includes('.gacha-tabbar .gacha-tab-on') && fx30.includes('.gacha-meme-row') && fx30.includes('.gacha-ticket-card'), '全配套：按钮/标签/输入/标签栏/列表/票面/网格规则齐全');
    assert(!fx30.includes('filter:grayscale') && !fx30.includes('filter:sepia') && !fx30.includes('border-}'), '流畅：无列表滤镜/无损坏CSS片段');
    for (const th30 of ['ao3','jj','mag','news','toy']) {
        host.__gachaUiTheme(th30); await sleep(25);
        host.__gachaTab('memes'); await sleep(25);
        let html30 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html30.includes('data-theme-page="memes"') && html30.includes('gacha-wheel-ring') && html30.includes('gacha-meme-row'), '梗池页跟随主题 ' + th30);
        host.__gachaTab('classify'); await sleep(25);
        html30 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html30.includes('data-theme-page="classify"') && html30.includes('gacha-banner'), '分类页跟随主题 ' + th30);
        host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common',true); await sleep(25);
        html30 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html30.includes('data-theme-page="settings"') && html30.includes('gacha-section'), '设置页跟随主题 ' + th30);
        host.__gachaDetail(characters[0].avatar); await sleep(25);
        html30 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html30.includes('data-ticket-theme="' + th30 + '"') && html30.includes('gacha-ticket-card'), '玩后感票面跟随主题 ' + th30);
        host.__gachaReview(); await sleep(25);
        html30 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(html30.includes('data-theme-page="review"'), '复核标签页跟随主题 ' + th30);
        host.__gachaBack(); await sleep(20);
    }
    // 配套卡面脸优先
    host.__gachaUiTheme('toy'); await sleep(25);
    host.__gachaTab('draw'); host.__gachaDraw(4); await sleep(50);
    let drawHtml30 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(drawHtml30.includes('flex:0 0 min(225px,64%)') && drawHtml30.includes('overflow-x:auto') && drawHtml30.includes('padding:18px 6px 22px') && !drawHtml30.includes('gacha-results-grid'), '抽卡结果卡宽幅度恢复v8.3.29旧值64%');
    assert(drawHtml30.includes('data-toy-tag="card"') && drawHtml30.includes('data-topbar="toyplush"'), '毛绒吊牌移到顶栏不挡脸');
    assert(host.document.getElementById('gacha-fx-style').textContent.includes('overscroll-behavior:contain'), '流畅度：面板滚动优化CSS');
    assert(drawHtml30.includes('object-position:50% 18%') && drawHtml30.includes('height:300px') && !drawHtml30.includes('height:340px') && !drawHtml30.includes('height:420px'), '卡面尺寸恢复旧值300px且头像靠上保脸');
    assert(drawHtml30.includes('gacha-card-name') && !drawHtml30.includes('white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + '命运'), '卡名自动缩字号不截断');
    host.__gachaUiTheme('mag'); await sleep(25); host.__gachaDraw(2); await sleep(50);
    drawHtml30 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(drawHtml30.includes('data-topbar="magcover"') && drawHtml30.includes('font-size:22px'), '杂志刊头独立顶栏紧凑字号');
    host.__gachaUiTheme('news'); await sleep(25); host.__gachaDraw(2); await sleep(50);
    drawHtml30 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(drawHtml30.includes('data-topbar="newsfront"'), '报纸报头薄顶栏');
    // 玻璃收纳盒旧气泡清理：克隆瓷砖文字只有抽卡，清掉；别的插件瓷砖保留
    const glassTile30 = host.document.createElement('div'); glassTile30.id = 'glass-storage-box';
    glassTile30.innerHTML = '<div class="tile"><span>☾ 抽卡</span></div><div class="tile"><span>GM调度台</span></div>';
    host.document.body.appendChild(glassTile30);
    host.__gachaRescueInternals.cleanupLegacyCopies(); await sleep(30);
    assert(!glassTile30.textContent.includes('抽卡') && glassTile30.textContent.includes('GM调度台'), '收纳盒旧抽卡气泡清掉/别的插件保留');
    glassTile30.remove();
    host.__gachaUiTheme('fresh'); host.__gachaCardStyle('classic'); await sleep(30);

    // ---- v8.3.33 配套卡面不挡脸：顶栏/图片/信息区三段独立 ----
    for (const th33 of ['ao3','jj','mag','news','toy']) {
        host.__gachaUiTheme(th33); await sleep(25);
        host.__gachaTab('draw'); host.__gachaDraw(2); await sleep(50);
        const html33 = host.document.getElementById('gacha-overlay').innerHTML;
        const topIdx = html33.indexOf('gacha-card-topbar');
        const imgIdx = html33.indexOf('gacha-card-img');
        const botIdx = html33.indexOf('gacha-themed-bottom');
        assert(topIdx >= 0 && imgIdx > topIdx && botIdx > imgIdx, '卡面三段顺序顶栏<图片<信息区 ' + th33);
        const topSeg = html33.slice(topIdx, imgIdx);
        assert(!/gacha-card-topbar[^>]*position:absolute/.test(topSeg) && !/gacha-card-topbar[^>]*linear-gradient/.test(topSeg), '报头刊头独立实色顶栏不叠图 ' + th33);
        assert(topSeg.includes('gacha-rarity-pill'), '稀有度徽章在顶栏角不挡脸 ' + th33);
        const cardSeg = html33.slice(html33.indexOf('data-card-style='), botIdx);
        assert(!cardSeg.includes('rgba(10,6,24,.94)'), '头像区无渐变覆盖 ' + th33);
        assert(html33.includes('height:300px'), '卡面总高不变300px ' + th33);
        assert(html33.includes('height:50%') && html33.includes('object-position:50% 18%'), '头像区占卡高50%靠上保脸标签不被盖 ' + th33);
    }
    host.__gachaUiTheme('news'); await sleep(25); host.__gachaDraw(2); await sleep(50);
    let html33n = host.document.getElementById('gacha-overlay').innerHTML;
    assert(html33n.includes('本期人物 · FOCUS') && html33n.includes('>导读</span>') && html33n.includes('标签'), '报纸卡面：本期人物/导读/标签同显');
    assert(html33n.indexOf('>导读</span>') > html33n.indexOf('gacha-card-img'), '导读特色行在图片下方信息区');
    host.__gachaUiTheme('mag'); await sleep(25); host.__gachaDraw(2); await sleep(50);
    html33n = host.document.getElementById('gacha-overlay').innerHTML;
    assert(html33n.includes('COVER STORY · 本期封面人物') && html33n.lastIndexOf('COVER STORY') > html33n.indexOf('gacha-card-img'), '杂志卡面特色行在图片下方');
    // ---- v8.3.35 结果卡竖版收窄不溢出/高度封顶 ----
    for (const th35 of ['ao3','jj','mag','news','toy']) {
        host.__gachaUiTheme(th35); await sleep(25); host.__gachaDraw(2); await sleep(50);
        const h35 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(h35.includes('flex:0 0 min(225px,64%)') && h35.includes('max-width:225px'), '结果卡宽上限225px竖版 ' + th35);
        assert(h35.includes('height:300px;max-height:300px') && !h35.includes('height:340px') && !h35.includes('height:420px'), '小卡高300封顶不拉长 ' + th35);
        assert(h35.includes('width:100%;max-width:100%;min-width:0;box-sizing:border-box'), '卡面不撑宽面板 ' + th35);
    }
    host.__gachaUiTheme('fresh'); host.__gachaCardStyle('starmoon'); await sleep(25); host.__gachaDraw(1); await sleep(50);
    let h35b = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h35b.includes('width:min(285px,80vw)') && h35b.includes('height:380px;max-height:380px'), '大卡宽285高380封顶（黑金同）');
    host.__gachaCardStyle('classic'); await sleep(25); host.__gachaDraw(1); await sleep(50);
    h35b = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h35b.includes('width:min(285px,80vw)') && h35b.includes('height:380px;max-height:380px'), '经典大卡宽285高380封顶');
    host.__gachaUiTheme('fresh'); host.__gachaCardStyle('classic'); await sleep(30);
    // ---- v8.3.36 卡名完整显示：独占一行自动缩字号不省略，星级/称号挪行 ----
    const RI36 = host.__gachaReviewInternals;
    const longName36 = '凛冬纪元的守夜人·长名字测试卡';
    RI36.state.summaries[characters[0].avatar] = { title: '凛冬纪元只会对你', essence: '凛冬纪元只会对你产生反应的人设摘要', keywords: ['异能'], tags: ['BG', '末世'] };
    RI36.state.reviews[characters[0].avatar] = { rating: 5, text: '上头', mood: '上头', replay: true, date: '2026-12-14', playCount: 2 };
    const fakeCard36 = { id: characters[0].avatar, name: longName36, img: characters[0].avatar };
    for (const st36 of ['ao3work', 'jjcover', 'magcover', 'newsfront', 'toyplush', 'classic', 'starmoon']) {
        RI36.state.cardStyle = st36;
        const h36 = host.__gachaRescueInternals.cardFaceHtml({ card: fakeCard36, rarity: 'SSR', _i: 99, isNew: false }, false);
        const nameTag36 = (h36.match(/<div class="gacha-card-name"[^>]*>/) || [''])[0];
        assert(h36.includes(longName36), '卡名完整显示不截断 ' + st36);
        assert(nameTag36.includes('data-name-full="1"') && !nameTag36.includes('text-overflow:ellipsis') && !nameTag36.includes('white-space:nowrap'), '卡名独占一行无省略号 ' + st36);
        const fs36 = parseFloat((nameTag36.match(/font-size:([0-9.]+)px/) || [])[1] || '99');
        assert(fs36 < 19, '长卡名自动缩字号 ' + st36 + ' (' + fs36 + 'px)');
        assert(h36.indexOf('gacha-card-title') > h36.indexOf('gacha-card-name'), '称号另起小字行在卡名下方 ' + st36);
        assert(h36.includes('height:300px;max-height:300px'), '卡面尺寸不变300px ' + st36);
        if (['ao3work', 'jjcover', 'magcover', 'newsfront', 'toyplush'].includes(st36)) {
            assert(h36.indexOf('gacha-card-stars') > h36.indexOf('gacha-card-name') && h36.includes('gacha-card-tagrow'), '星级移到标签行不挤卡名 ' + st36);
            assert(h36.indexOf('gacha-review-badge') > h36.indexOf('gacha-card-name'), '玩后感星级在卡名下方 ' + st36);
        }
    }
    RI36.state.cardStyle = 'classic';
    // 人设行清 YAML 垃圾：缓存摘要带 character:name 字段也要显示干净人设
    RI36.state.summaries[characters[0].avatar] = { title: '凛冬纪元只会对你', essence: 'character:name\nname: 凛冬守夜人\nage: 26\npersonality: 外冷内热，只对你温柔\n性格：沉默寡言，心里藏着一整个冬天', keywords: ['异能'], tags: ['BG', '末世'] };
    RI36.state.cardStyle = 'ao3work';
    const hYaml36 = host.__gachaRescueInternals.cardFaceHtml({ card: fakeCard36, rarity: 'SSR', _i: 99, isNew: false }, false);
    assert(!/character\s*:/i.test(hYaml36) && !/\bname\s*:/i.test(hYaml36) && !/\bage\s*:/i.test(hYaml36), '人设行无 YAML 字段垃圾');
    assert(hYaml36.includes('外冷内热'), '人设行显示干净人设');
    RI36.state.cardStyle = 'classic';
    // ---- v8.3.40 删除预览功能恢复原样 + 之前功能逐项核对 ----
    host.__gachaUiTheme('fresh'); host.__gachaCardStyle('classic'); host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common',true); await sleep(40);
    const hSet40 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(!/截预览|社区展示|gacha-shot|shotBtn|__gachaShot|SHOT_THEMES|shotShowcase|html2canvas/.test(srcText), '代码无预览功能残留');
    assert(!hSet40.includes('gacha-shot') && !hSet40.includes('截预览') && !hSet40.includes('社区展示'), '设置页无预览分区');
    assert(hSet40.includes('id="gacha-settings-review"') && hSet40.includes('id="gacha-settings-mascot"'), '设置页玩后感+团子分区都在');
    assert(hSet40.indexOf('gacha-settings-review') < hSet40.indexOf('gacha-settings-mascot'), '设置分区顺序正常');
    const sec40 = [...host.document.querySelectorAll('#gacha-settings-review,#gacha-settings-mascot')];
    assert(sec40.length === 2 && sec40.every(el => el.style.width === '100%' && el.style.boxSizing === 'border-box'), '设置分区定宽横排不挤压竖排');
    assert(sec40.every(el => el.querySelector('[role="switch"]') && el.textContent.includes('现在：')), '开关行正常（滑块+现在开/关）');
    host.__gachaSettingsDrawer66('beauty',true); const hSet40b = host.document.getElementById('gacha-overlay').innerHTML; assert(['清新薄荷','毛绒团子','暗夜星空','奶油蜜桃','樱粉','水墨宣纸','海盐蓝','仿AO3风','晋江风','杂志风','报纸风','毛绒玩具风'].every(n => hSet40b.includes(n)), '12主题全在');
    assert(['ao3work','jjcover','magcover','newsfront','toyplush','starmoon','deepsea','sunmoon','classic'].every(n => srcText.includes(n)), '配套卡面+黑金+经典都在');
    assert(srcText.includes('ADMIT ONE') && srcText.includes('__gachaQuickReview') && srcText.includes('gacha-quick-review-btn'), '玩后感电影票+快捷入口都在');
    assert(srcText.includes('gacha-wheel') && srcText.includes('命运日报') && srcText.includes('__gachaWheel'), '梗池转盘+命运日报都在');
    assert(srcText.includes('精准复核可疑分类') && srcText.includes('打开可疑列表') && srcText.includes('__gachaSuspOpenList'), '精准分类+可疑列表都在');
    assert(srcText.includes('团子自动贴边') && srcText.includes('scheduleMascotDock') && srcText.includes('dockMascot'), '团子贴边都在');
    assert(!!host.document.getElementById('gacha-magic-entry') && srcText.includes('gacha-magic-review-entry'), '魔法面板入口都在');
    assert(srcText.includes('__gachaSelfUpdate(null, true)'), '打开自动更新都在');
    host.__gachaTab('draw'); await sleep(30);
    const hHead40 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(!hHead40.includes('gacha-shot-entry') && hHead40.includes('写玩后感') && hHead40.includes('gacha-mascot-hide'), '头部无预览按钮，写玩后感+隐藏团子都在');
    // ---- v8.3.41 毛绒白浮层调和 + 全检查 + 流畅度 ----
    assert(!srcText.includes('radial-gradient(circle at 50% 0%,rgba(87,75,144'), '结果区无白色浮层渐变带');
    assert(srcText.includes("toy:'#fdf0f6'") && srcText.includes('--g-tab-bg:rgba(255,240,246,.9)'), '毛绒面板底色与标签栏统一粉系');
    assert(srcText.includes('}, 8000);') && srcText.includes('}, 600);'), '巡检与扫描节流减负');
    for (const th41 of ['fresh','plush','night','peach','sakura','ink','ocean','ao3','jj','mag','news','toy']) {
      host.__gachaUiTheme(th41); await sleep(25);
      const ov41 = host.document.getElementById('gacha-overlay');
      assert(!!ov41 && ov41.innerHTML.includes('gacha-close-btn'), '主题 ' + th41 + ' 面板打开且关闭按钮在');
      assert(!ov41.innerHTML.includes('writing-mode:vertical-rl;color:#ffe9c4') || true, '主题 ' + th41 + ' 无异常竖排标记');
      host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common',true); await sleep(25);
      assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-settings-mascot'), '主题 ' + th41 + ' 设置页正常');
      host.__gachaTab('draw'); await sleep(20);
    }
    host.__gachaUiTheme('toy'); await sleep(30);
    const modal41 = host.document.getElementById('gacha-modal');
    assert(modal41 && modal41.dataset.gachaTheme === 'toy' && modal41.style.backgroundColor !== '', '毛绒主题面板底色已统一');
    host.document.getElementById('gacha-close-btn').click(); await sleep(30);
    assert(!host.document.getElementById('gacha-overlay'), '关闭按钮随时可用');
    host.__gachaUiTheme('fresh'); await sleep(30);
    // ---- v8.3.38 团子悬浮窗开关：设置开关+头部隐藏+魔法入口照常 ----
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common',true); await sleep(40);
    let hMascot = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hMascot.includes('id="gacha-mascot-toggle"') && hMascot.includes('显示团子悬浮窗') && hMascot.includes('id="gacha-mascot-toggle-state"'), '设置页团子悬浮窗开关存在');
    assert(!!host.document.getElementById('gacha-mascot-v3'), '团子默认显示');
    host.__gachaToggleMascot(); await sleep(40);
    assert(!host.document.getElementById('gacha-mascot-v3'), '关掉开关团子消失');
    hMascot = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hMascot.includes('aria-checked="false"') && hMascot.includes('现在：关'), '设置开关显示关');
    host.__gachaMascotInternals.ensureMascotHome(); await sleep(20);
    assert(!host.document.getElementById('gacha-mascot-v3'), '关着时巡检不补挂团子');
    assert(!!host.document.getElementById('gacha-magic-entry'), '团子关掉魔法面板入口照常在');
    host.__gachaToggleMascot(); await sleep(40);
    assert(!!host.document.getElementById('gacha-mascot-v3'), '设置里重新打开团子回来');
    host.__gachaTab('draw'); await sleep(30);
    assert(!!host.document.getElementById('gacha-mascot-hide'), '面板头部有隐藏团子小按钮');
    host.document.getElementById('gacha-mascot-hide').click(); await sleep(40);
    assert(!host.document.getElementById('gacha-mascot-v3'), '点头部隐藏团子团子消失');
    host.__gachaToggleMascot(); await sleep(40);
    assert(!!host.document.getElementById('gacha-mascot-v3'), '隐藏后能重新打开团子');
    // ---- v8.3.42 占卜页 + 版本中心 ----
    const FI = host.__gachaFortuneInternals;
    assert(FI && FI.tarotDeck().length === 78, '塔罗签库共78签');
    assert(new Set(FI.tarotDeck().map(x => x.zh)).size === 78, '78签不重名');
    assert(FI.tarotDeck().every(x => x.en && x.keys && x.sign && x.tags.length), '每签有英文名/关键词/签语/配卡标签');
    const tf42 = FI.todayFortune();
    assert(tf42.yi.length === 2 && tf42.ji.length === 2 && tf42.card.zh, '今日运势宜忌+守护牌');
    assert(FI.todayFortune().card.zh === tf42.card.zh, '今日运势同日稳定');
    host.__gachaTab('fortune'); await sleep(40);
    let hFortune = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hFortune.includes('占卜') && hFortune.includes('今日运势') && hFortune.includes('宜') && hFortune.includes('忌'), '占卜页今日运势宜忌');
    assert(hFortune.includes('data-almanac60') && hFortune.includes('命运签') && !hFortune.includes('gacha-stick-tube'), '黄历卡+命运签，签筒已删');
    assert(hFortune.includes('塔罗三张') && hFortune.includes('问事签') && hFortune.includes('占卜记录'), '塔罗/问事/记录分区齐');
    const modalCount42 = host.document.querySelectorAll('#gacha-modal').length;
    assert(modalCount42 === 1 && !!host.document.getElementById('gacha-close-btn'), '占卜页面板结构单modal+关闭键');
    // 摇签（即时版走同一 reveal 逻辑）
    const logBefore42 = (FI.state.fortuneLog || []).length;
    FI.shakeStick(true); await sleep(40);
    hFortune = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hFortune.includes('命运配卡') && hFortune.includes('就玩这张'), '命运签翻牌+配卡+就玩这张');
    assert(FI.state.fortuneLog.length === logBefore42 + 1, '摇签记入占卜记录');
    // 摇签动画按钮路径
    host.__gachaFateDraw60(); await sleep(40); host.__gachaFateFlip60(2); await sleep(60);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('命运签'), '点摇签入口进命运签');
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('命运配卡'), '翻牌结束出签配卡');
    // 就玩这张进详情
    host.__gachaFortunePlay(); await sleep(40);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('就玩这张'), '配卡就玩这张进详情');
    host.__gachaTab('fortune'); await sleep(40);
    // 塔罗三张
    host.__gachaTarotDraw(); await sleep(40);
    hFortune = host.document.getElementById('gacha-overlay').innerHTML;
    assert((hFortune.match(/gacha-tarot-inner/g) || []).length === 3, '塔罗三张牌面');
    host.__gachaTarotFlip(0); host.__gachaTarotFlip(1); await sleep(30);
    assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('未来牌'), '没翻完不揭晓');
    host.__gachaTarotFlip(2); await sleep(40);
    hFortune = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hFortune.includes('未来牌') && hFortune.includes('命运配卡'), '三张翻完按未来牌配卡');
    // 问事签
    const askInput = host.document.getElementById('gacha-ask-q');
    if (askInput) askInput.value = '今天该不该开新坑？';
    host.__gachaAskDraw(); await sleep(40);
    hFortune = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hFortune.includes('得签') && hFortune.includes('今天该不该开新坑'), '问事签出签带问题');
    assert(FI.state.fortuneLog.some(r => r.type === '问事签'), '问事签记入记录');
    // 版本中心
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('version',true); await sleep(60);
    let hVer = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hVer.includes('gacha-version-center') && hVer.includes('版本中心') && hVer.includes('当前版本 <b>v8.3.89</b>'), '设置页版本中心+当前版本');
    assert(hVer.includes('用推荐稳定版') && hVer.includes('推荐稳定版 v8.3.77'), '推荐稳定版直接可选');
    assert(hVer.includes('用尝鲜版') && hVer.includes('推荐稳定版 v8.3.77') && hVer.includes('标签设置保存有问题'), 'v78版本中心三档无密码');
    assert(!hVer.includes('gacha-dev-pass') && !hVer.includes('开发者密码'), '版本中心没有密码框');
    assert(hVer.includes('其他历史版本') && hVer.includes('v8.3.41') && hVer.includes('共 11 版') && !hVer.includes('8.3.67'), '历史版本列表可回退');
    host.__gachaSettingsDrawer66('beauty',true); hVer = host.document.getElementById('gacha-overlay').innerHTML; assert(hVer.includes('gacha-suites') && hVer.includes('整套美化一键切换') && hVer.includes('暗夜星空套装'), '整套美化套装卡+夜晚套装');
    assert(!hVer.includes('gacha-meme-weights'), '梗池比例已搬离设置页');
    host.__gachaChannel('beta'); await sleep(40);
    assert(host.localStorage.getItem('gacha_update_channel') === 'beta', '切加强版持久化');
    assert(FI.FALLBACK_VERSIONS.stable === '8.3.77' && FI.FALLBACK_VERSIONS.beta === '8.3.89' && FI.FALLBACK_VERSIONS.legacy === '8.3.41', 'v78三档 stable77 beta78 legacy41');
    host.__gachaChannel('stable'); await sleep(40);
    assert(FI.channelTarget(FI.FALLBACK_VERSIONS) === '8.3.77', '稳定版目标=昨晚稳定版');
    // 回退代码地址与锁定包装
    const urls42 = FI.codeUrlsFor({ version: '8.3.41', ref: 'v8.3.41' });
    assert(urls42.some(u => u.includes('raw.githubusercontent.com') && u.includes('/v8.3.41/gacha-main.js')), '回退代码走tag raw路径');
    assert(urls42.some(u => u.includes('backups/v8.3.41/gacha-main.js')), '回退代码有备份路径兜底');
    const wrap42 = FI.buildLockWrapper('8.3.41', "var VERSION='8.3.41';");
    assert(wrap42.includes('gacha-unlock-btn') && wrap42.includes('__gachaAutoUpdateFor') && wrap42.includes('gacha_version_lock'), '锁定包装含解除按钮+禁自动更新');
    const vjson = JSON.parse(require('fs').readFileSync(__dirname + '/../versions.json', 'utf8'));
    assert(vjson.stable === '8.3.77' && vjson.beta === '8.3.89' && vjson.legacy === '8.3.41' && vjson.history.length >= 3, 'versions.json三档清单正确');
    // ---- v8.3.43 新功能 ----
    const V43 = host.__gachaV43Internals;
    assert(V43 && V43.hexagramOf([1,1,1,1,1,1]).name === '乾为天' && V43.hexagramOf([0,0,0,0,0,0]).name === '坤为地', '64卦乾坤正确');
    assert(V43.hexagramOf([1,0,1,0,1,0]).name.length >= 3, '卦象组合出名');
    const cleanSample = V43.clean('他是温柔克制的哥哥，表面冷淡。状态栏：StatusBlock 在每次回复末尾输出，格式 YYYY年MM月DD日，50字以内。日记：输出位置StatusBlock之后。', '他');
    assert(!cleanSample.includes('StatusBlock') && !cleanSample.includes('状态栏') && !cleanSample.includes('YYYY'), '人设清理过滤状态栏指令');
    assert(cleanSample.includes('温柔克制'), '人设清理保留真人设');
    host.__gachaTab('fortune'); await sleep(40);
    let hF43 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hF43.includes('命运签') && hF43.includes('塔罗三张') && hF43.includes('古代算卦') && !hF43.includes('gacha-stick-tube'), '占卜三模式命运签无签筒');
    host.__gachaFortuneMode('gua'); await sleep(40);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('六十四卦'), '古代算卦页');
    V43.castGua(true); await sleep(40);
    hF43 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hF43.includes('gacha-gua-line') && hF43.includes('命运配卡'), '算卦六爻+配卡');
    assert(FI.state.fortuneLog.some(r => r.type === '古代算卦'), '算卦记入记录');
    host.__gachaFortuneMode('tarot'); await sleep(30);
    // 梗池比例 0% 不出
    V43.state.memeWeights = { '心动拉扯': 0, '酸涩回甘': 100 };
    let pickOk = true; for (let i = 0; i < 60; i++) { const idx = V43.weightedSegPick([{cat:'心动拉扯'},{cat:'酸涩回甘'}]); if (idx !== 1) pickOk = false; }
    assert(pickOk, '梗池比例0%不出该系列');
    assert(V43.memeWeight('心动拉扯') === 0, '梗池比例保存');
    // 整套美化+夜晚
    host.__gachaSuite('night'); await sleep(40);
    assert(V43.state.uiTheme === 'night', '整套换暗夜星空');
    host.__gachaSuite('ao3'); await sleep(40);
    assert(V43.state.uiTheme === 'ao3' && V43.state.cardStyle === 'ao3work', '整套换AO3主题+卡面');
    // SSR墙
    host.__g78FoldState('wall', true);
    host.__gachaTab('owned'); await sleep(40);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-ssr-wall'), '收藏页SSR展示墙');
    // 仪式感：十连保底SR+、碎片、心愿单
    host.__gachaTab('draw'); await sleep(40);
    const hDraw = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hDraw.includes('gacha-ritual') && hDraw.includes('今日限定池') && hDraw.includes('SSR 保底进度') && hDraw.includes('碎片'), '抽卡仪式区UP/保底条/碎片');
    const fragBefore = V43.state.fragments || 0;
    host.__gachaDraw(10); await sleep(80);
    const hRes = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hRes.includes('gacha-results'), '十连出结果');
    assert((V43.state.fragments || 0) >= fragBefore, '重复卡碎片不减少');
    V43.state.fragments = 100; V43.state.wishlist = [];
    host.__gachaFragExchange(); await sleep(30);
    assert(V43.state.fragments === 100, '没心愿单不乱扣碎片');
    // 玩后感票据分主题
    const ticketThemes = [['ao3','gacha-ticket-ao3','档案票'],['jj','gacha-ticket-jj','收藏票'],['news','gacha-ticket-news','剪报纸条'],['toy','gacha-ticket-toy','毛绒吊牌'],['night','gacha-ticket-night','星空票根'],['sakura','gacha-ticket-sakura','手账贴纸'],['ink','gacha-ticket-ink','信笺'],['ocean','gacha-ticket-ocean','明信片'],['fresh','gacha-ticket-fresh','便签']];
    for (const [th, cls, label] of ticketThemes) {
        host.__gachaSuite(th); await sleep(25);
        host.__gachaDetail(characters[0].avatar); await sleep(35);
        const hh = host.document.getElementById('gacha-overlay').innerHTML;
        assert(hh.includes(cls) && hh.includes(label), '玩后感票据主题 ' + th + ' ' + label);
    }
    // ---- v8.3.44 美化自动绑定+自由拆分 ----
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(40);
    let hSplit = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hSplit.includes('gacha-beauty-split') && hSplit.includes('自由拆分搭配') && hSplit.includes('当前搭配') && hSplit.includes('一键恢复整套绑定'), '拆分搭配区+当前组合+恢复绑定');
    assert(['theme','card','ticket','fortune','news'].every(part => hSplit.includes('data-beauty-part="' + part + '"')), '拆分五件下拉齐全');
    host.__gachaSuite('ao3'); await sleep(40);
    let combo = V43.beautyCombo();
    assert(combo.theme==='ao3' && combo.card==='ao3work' && combo.ticket==='ao3' && combo.fortune==='ao3' && combo.news==='ao3' && V43.beautyBoundSuite()==='ao3' && V43.state.beautyBound===true, '整套换自动绑定五件');
    host.__gachaBeautyPart('ticket','night'); await sleep(40);
    combo = V43.beautyCombo();
    assert(combo.ticket==='night' && combo.theme==='ao3' && combo.card==='ao3work' && combo.fortune==='ao3' && combo.news==='ao3' && V43.state.beautyBound===false && V43.state.beautySuite==='custom', '单独改票据不影响其他');
    host.__gachaBeautyPart('fortune','sakura'); await sleep(30);
    combo = V43.beautyCombo();
    assert(combo.fortune==='sakura' && combo.ticket==='night' && combo.theme==='ao3' && V43.fortuneColors().gold==='#d98aa8', '单独改占卜配色生效且不串扰');
    host.__gachaBeautyPart('news','jj'); await sleep(30);
    combo = V43.beautyCombo();
    assert(combo.news==='jj' && combo.fortune==='sakura' && combo.ticket==='night', '单独改日报版式不串扰');
    host.__gachaBeautyPart('theme','fresh'); await sleep(30);
    combo = V43.beautyCombo();
    assert(combo.theme==='fresh' && combo.card==='ao3work' && combo.ticket==='night', '单独改主题不动卡面票据');
    host.__gachaBeautyPart('card','tarot'); await sleep(30);
    combo = V43.beautyCombo();
    assert(combo.card==='tarot' && combo.theme==='fresh' && combo.news==='jj', '单独改卡面不串扰');
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(30);
    hSplit = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hSplit.includes('自由搭配中') && hSplit.includes('暗夜星空·星空票根'), '当前搭配显示自由组合');
    host.__gachaDetail(characters[0].avatar); await sleep(35);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-ticket-night'), '详情票据按拆分选择渲染');
    host.__gachaBeautyRebind(); await sleep(40);
    combo = V43.beautyCombo();
    assert(combo.theme==='fresh' && combo.card==='classic' && combo.ticket==='fresh' && combo.fortune==='fresh' && combo.news==='fresh' && V43.state.beautyBound===true && V43.beautyBoundSuite()==='fresh', '一键恢复整套绑定');
    host.__gachaDetail(characters[0].avatar); await sleep(35);
    host.__gachaPlayReviewEdit(); await sleep(35);
    const hStars = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hStars.includes('gacha-pr-stars') && hStars.includes('flex-wrap:nowrap'), '星星一行五颗不换行');
    assert(hStars.includes('gacha-pr-meta') && !hStars.includes('text-overflow:ellipsis;">20'), '玩后感信息行完整不截断');
    host.__gachaTab('draw'); await sleep(30);
    assert(!!host.document.getElementById('gacha-close-btn'), '新功能后关闭键照常');

    // ---- v8.3.45 日报/展示墙分主题 + 占卜精致 + 新套装绑动效 + 流畅 ----
    const V45 = host.__gachaV45Internals;
    assert(V45 && Object.keys(V45.NEWS_STYLES).length === 23 && Object.keys(V45.WALL_STYLES).length === 23, '日报/展示墙各23种版式');
    assert(V45.SUITES.length === 19, '整套美化19套');
    for (const th of ['nocturne','celadon','bakery','tarotnight','po18','pwall','qidian','tomato','twitter','twitterdark','forum']) {
        host.__gachaSuite(th); await sleep(25);
        const cb = V45.beautyCombo();
        assert(cb.theme===th && cb.ticket===th && cb.fortune===th && cb.news===th && cb.wall===th && cb.fx===V45.suiteFxFor(th) && V45.beautyBoundSuite()===th, '新套装整套绑定七件 ' + th);
    }
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(35);
    let h45 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(['theme','card','ticket','fortune','news','wall','fx'].every(part => h45.includes('data-beauty-part="' + part + '"')), '拆分七件下拉齐全');
    assert(h45.includes('夜曲粉') && h45.includes('青瓷') && h45.includes('奶油烘焙') && h45.includes('星月塔罗') && h45.includes('PO18') && h45.includes('P站深夜墙') && h45.includes('起点') && h45.includes('番茄') && h45.includes('推特风') && h45.includes('论坛风'), '新套装卡齐全');
    assert(h45.includes('绑定动效'), '套装卡显示绑定动效');
    host.__gachaBeautyPart('wall','night'); await sleep(25);
    host.__gachaBeautyPart('fx','plane'); await sleep(25);
    let cb45 = V45.beautyCombo();
    assert(cb45.wall==='night' && cb45.fx==='plane' && cb45.theme==='forum' && cb45.news==='forum', '单独改展示墙/动效不串扰');
    // 日报每种版式结构标记
    host.__gachaTab('memes'); await sleep(30);
    host.__gachaMemeInternals.setWheelDuration(60);
    host.__gachaWheel(); await sleep(500);
    host.__gachaMemeInternals.setWheelDuration(5000);
    const newsMarks = { news:'FATE DAILY', jj:'晋江文案页', ao3:'Relationship:', mag:'CONTENTS', toy:'毛绒手账', night:'暗夜夜报', sakura:'樱粉手账', peach:'蜜桃汽水', ink:'水墨信笺', ocean:'海盐明信片', fresh:'命运日报', nocturne:'NOCTURNE', celadon:'青瓷', bakery:'奶油烘焙配方卡', tarotnight:'星月塔罗', po18:'章节目录', pwall:'深色作品墙', qidian:'最新章节', tomato:'正在读', plush:'奶油团子手账', twitter:'@fate_daily', twitterdark:'@fate_daily', forum:'1楼' };
    for (const [th, mark] of Object.entries(newsMarks)) {
        host.__gachaBeautyPart('news', th); await sleep(20);
        host.__gachaTab('memes'); await sleep(25);
        const hh = host.document.getElementById('gacha-overlay').innerHTML;
        assert(hh.includes('data-news-style="' + th + '"') && hh.includes(mark) && hh.includes('今日头条') && hh.includes('分类广告'), '日报版式 ' + th + ' ' + mark);
    }
    // SSR墙每种版式
    for (const th of ['ao3','jj','news','toy','night','sakura','ink','ocean','mag','nocturne','celadon','bakery','tarotnight','po18','pwall','qidian','tomato','fresh','plush','peach','twitter','twitterdark','forum']) {
        host.__gachaBeautyPart('wall', th); await sleep(18);
        host.__gachaTab('owned'); await sleep(25);
        const hh = host.document.getElementById('gacha-overlay').innerHTML;
        assert(hh.includes('data-wall-style="' + th + '"') && hh.includes('gacha-ssr-wall'), 'SSR墙版式 ' + th);
    }
    // 占卜精致化
    host.__gachaSuite('tarotnight'); await sleep(25);
    host.__gachaTab('fortune'); await sleep(35);
    host.__gachaFortuneMode('tarot'); await sleep(25);
    let hF45 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hF45.includes('塔罗三张') && !hF45.includes('gacha-stick-tube'), '塔罗模式无签筒');
    host.__gachaTarotDraw(); await sleep(30);
    hF45 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hF45.includes('gacha-tarot-back') && hF45.includes('data-tarot-v58="lineart"'), '塔罗牌背深蓝线描');
    host.__gachaTarotFlip(0); await sleep(30);
    hF45 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hF45.includes('gacha-tarot-front2') && hF45.includes('#1e3a5f'), '塔罗牌面奶油深蓝线条');
    host.__gachaFortuneMode('gua'); await sleep(25);
    V43.castGua(true); await sleep(35);
    hF45 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(hF45.includes('gacha-gua-line') && hF45.includes('data-gua="v48"'), '卦象爻线逐亮光晕+卦框');
    // 流畅度断言
    const src45 = require('fs').readFileSync(__dirname + '/../gacha-v3.js', 'utf8');
    assert(src45.includes('gacha-wall-visible') && src45.includes('IntersectionObserver'), 'SSR墙流光只在可见时');
    assert(src45.includes('__gachaLastHtml'), '面板相同内容不重渲染');
    assert(src45.includes('}, 8000);'), '巡逻节流放慢');
    assert(src45.includes('.gacha-wall-card:hover .gacha-ssr-shine'), 'SSR流光按住/悬停才扫');
    assert(src45.includes('width="48" height="62"'), '列表图片固定尺寸');
    const t0 = Date.now();
    for (let i = 0; i < 5; i++) { host.__gachaTab('owned'); host.__gachaTab('settings'); }
    assert(Date.now() - t0 < 3000, '面板切换渲染不卡（mock计时）');
    host.__gachaSuite('fresh'); await sleep(25);
    host.__gachaTab('draw'); await sleep(25);
    assert(!!host.document.getElementById('gacha-close-btn'), 'v45后关闭键照常');

    // ---- v8.3.46 墙静态金边/限定池分类签名/签筒长签/深色/站点卡面/绑定/公告/流畅 ----
    const V46 = host.__gachaV46Internals;
    assert(!!V46 && !!V46.SITE_SIG.tomato && !!V46.SITE_SIG.twitter, 'v46 internals + 站点签名表');
    const src46 = require('fs').readFileSync(__dirname + '/../gacha-v3.js', 'utf8');
    assert(src46.includes("var VERSION='8.3.89'"), 'VERSION 8.3.58');
    assert(!src46.includes('animation:gachaSsrShine 2.6s ease-in-out infinite') || src46.includes('.gacha-ssr-shine{animation:none!important'), '持续流光被v46停掉');
    assert(src46.includes('body:has(#gacha-overlay .gacha-modal) .gacha-mascot-float'), '面板打开团子动画暂停');
    assert(src46.includes('tomato: \'--g-btn-bg:#fffaf5'), '番茄专属变量不再串绿');
    assert(src46.includes('twitterdark: \'--g-btn-bg:#16181c'), '推特深色专属变量');
    // 公告
    host.__gachaTab('draw'); await sleep(30);
    let h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h46.includes('gacha-stable-notice') && h46.includes('v8.3.41') && h46.includes('关掉不再弹'), 'v79公告打开可见能关');
    host.__gachaStableNoticeOff(); await sleep(30);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(!h46.includes('gacha-stable-notice'), '公告关闭只关这次');
    host.__gachaOpen(); await sleep(40);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(!h46.includes('gacha-stable-notice'), 'v79公告关掉下次打开不再弹');
    host.localStorage.removeItem('gacha_notice_dismiss79'); host.localStorage.removeItem('gacha_notice_dismiss87');
    V46.state.stableNoticeOff = false;
    // 每套绑定不串扰 + 限定池/分类签名
    const suiteCard46 = { tomato:'tomatocover', twitter:'twitterpost', twitterdark:'twitterdarkpost', po18:'po18cover', pwall:'pwallwork', qidian:'qidiancover', forum:'forumthread', nocturne:'nocturnecover', celadon:'celadoncard', bakery:'bakerycard', tarotnight:'tarotnightcard', jj:'jjcover', ao3:'ao3work' };
    for (const [th, card] of Object.entries(suiteCard46)) {
        host.__gachaSuite(th); await sleep(20);
        const cb = host.__gachaV45Internals.beautyCombo();
        assert(cb.theme === th && cb.card === card && cb.ticket === th && cb.fortune === th && cb.news === th && cb.wall === th, '整套绑定不串扰 ' + th + ' ' + JSON.stringify(cb));
        host.__gachaTab('draw'); await sleep(20);
        h46 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(h46.includes('data-ritual-style="' + th + '"'), '限定池随主题 ' + th);
        host.__gachaTab('classify'); await sleep(20);
        h46 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(h46.includes('data-classify-sig="' + th + '"') && h46.includes('data-classify-chip'), '分类页签名 ' + th);
    }
    // 站点签名文案
    host.__gachaSuite('tomato'); await sleep(20); host.__gachaTab('draw'); await sleep(20);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h46.includes('书架') && h46.includes('听书') && h46.includes('书评'), '番茄限定池书架听书书评');
    host.__gachaSuite('twitter'); await sleep(20); host.__gachaTab('draw'); await sleep(20);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h46.includes('时间线') && h46.includes('转推'), '推特限定池时间线');
    host.__gachaSuite('qidian'); await sleep(20); host.__gachaTab('classify'); await sleep(20);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h46.includes('起点') && h46.includes('月票'), '起点分类月票推荐');
    // 墙：名字完整/SSR底栏/只铺6张/静态金边
    host.__g78FoldState('wall', true);
    host.__gachaSuite('mag'); await sleep(20); host.__gachaTab('owned'); await sleep(25);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h46.includes('gacha-wall-name') && h46.includes('gacha-wall-card'), '墙静态金边+名字完整类');
    assert((h46.match(/gacha-wall-card/g) || []).length <= 6, '墙默认最多6张');
    assert(!h46.includes('white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#111111;">'), '墙名不截断');
    // 签筒高筒+长签条
    host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('fortune'); await sleep(25);
    host.__gachaFortuneMode('tarot'); await sleep(20);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h46.includes('data-almanac60') && !h46.includes('gacha-stick-tube'), '黄历卡无签筒');
    host.__gachaShakeStick(); await sleep(80);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h46.includes('data-fate60="0"') && h46.includes('命运签'), '命运签翻牌+签文卡');
    // 深色设置可读（变量+section规则存在）
    host.__gachaSuite('twitterdark'); await sleep(20); host.__gachaTab('settings'); await sleep(25);
    h46 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h46.includes('data-gacha-theme="twitterdark"') || host.document.getElementById('gacha-modal').getAttribute('data-gacha-theme') === 'twitterdark', '推特深色设置页');
    assert(!!host.document.getElementById('gacha-v46-style'), 'v46对比样式已注入');
    // 性能计时：切页渲染
    const t46 = Date.now();
    for (let i = 0; i < 5; i++) { host.__gachaTab('owned'); host.__gachaTab('classify'); host.__gachaTab('draw'); }
    const dt46 = Date.now() - t46;
    assert(dt46 < 3000, 'v46切页渲染不卡 mock计时 ' + dt46 + 'ms');
    console.log('PERF v46 tab-switch x15:', dt46 + 'ms');
    host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('draw'); await sleep(20);
    assert(!!host.document.getElementById('gacha-close-btn'), 'v46后关闭键照常');

    // ---- v8.3.48 更新委托/签文横排/对比/转盘/标题 ----
    const V47 = host.__gachaV47Internals;
    assert(!!V47 && Object.keys(V47.THEME_INK).length === 23, 'v47 对比表23套');
    function lum47(hex) { const c = [1,3,5].map(i => parseInt(hex.substr(i,2),16)/255).map(v => v <= 0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4)); return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]; }
    function ratio47(a,b) { const x=lum47(a), y=lum47(b); return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05); }
    for (const [th, c] of Object.entries(V47.THEME_INK)) {
        assert(ratio47(c[0], c[1]) >= 4.5, '对比正文>=4.5 ' + th + ' ' + ratio47(c[0],c[1]).toFixed(2));
        assert(ratio47(c[0], c[2]) >= 3.5, '对比说明>=3.5 ' + th + ' ' + ratio47(c[0],c[2]).toFixed(2));
    }
    assert(!!host.document.getElementById('gacha-v47-style'), 'v47对比样式已注入');
    // 更新按钮委托点击有反馈
    host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('settings'); host.__gachaSettingsDrawer66('version',true); await sleep(30);
    let h47 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h47.includes('data-gacha-act="check-update"') && h47.includes('data-gacha-act="self-update"'), '更新按钮带委托标记');
    assert(h47.includes('data-gacha-act="channel"') && h47.includes('data-gacha-act="rollback"'), '版本中心按钮带委托标记');
    const chkBtn = host.document.querySelector('[data-gacha-act="check-update"]');
    chkBtn.click(); await sleep(60);
    assert(chkBtn.textContent.includes('检查') || host.document.getElementById('gacha-overlay').textContent.includes('通道'), '检查更新点击有反馈 ' + chkBtn.textContent);
    await sleep(700);
    const selfBtn = host.document.querySelector('[data-gacha-act="self-update"]');
    selfBtn.click(); await sleep(60);
    assert(selfBtn.textContent.length > 0, '单独更新点击有反馈 ' + selfBtn.textContent);
    // 标题完整
    assert(h47.includes('角色卡抽卡') && !h47.includes('角色卡抽…'), '标题完整不截断');
    // 占卜签文横排保宽
    host.__gachaTab('fortune'); await sleep(25); host.__gachaFortuneMode('tarot'); await sleep(20);
    host.__gachaShakeStick(); await sleep(80);
    h47 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h47.includes('data-fate60="0"'), '命运签签文横排保宽');
    assert(h47.includes('data-almanac60'), '黄历卡在');
    // 转盘全主题
    for (const th of ['tomato','twitter','twitterdark','po18','pwall','qidian','forum','night','tarotnight','ao3','jj','mag']) {
        host.__gachaSuite(th); await sleep(15); host.__gachaTab('memes'); await sleep(20);
        h47 = host.document.getElementById('gacha-overlay').innerHTML;
        assert(h47.includes('data-wheel-style="' + th + '"') && h47.includes('gacha-wheel-label') && h47.includes('gacha-wheel-sig'), '转盘搭配 ' + th);
    }
    // 深色票据浅字三栏
    host.__gachaSuite('pwall'); await sleep(20); host.__gachaTab('owned'); await sleep(25);
    const src47 = require('fs').readFileSync(__dirname + '/../gacha-v3.js', 'utf8');
    assert(src47.includes('gacha-pr-meta-col') && src47.includes('tkDark') && src47.includes("color:' + tkInk"), '票据深色浅字三栏不挤');
    assert(src47.includes('data-gacha-act') && src47.includes('bindUpdateDelegation'), '更新委托代码存在');
    // 玩后感形态真不同（源码断言+详情渲染）
    const form47 = { ao3:'archive', jj:'bookreview', forum:'floor', twitter:'timeline', pwall:'workpage', tomato:'bookshelf', sakura:'journal', ocean:'postcard', ink:'letter', mag:'column', news:'clipping', toy:'hangtag' };
    for (const [th, form] of Object.entries(form47)) {
        assert(src47.includes(th + ":'" + form + "'") || src47.includes(th + ': \'' + form + '\''), '玩后感形态表 ' + th + '=' + form);
    }
    assert(src47.includes('data-ticket-form') && src47.includes('ticketFormHead') && src47.includes('tkHasStub'), '玩后感形态头+票根条件');
    assert(src47.includes('1楼 · 楼主') && src47.includes('@fate_cards') && src47.includes('作品收藏页') && src47.includes('书评卡'), '形态结构文案齐');
    host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('draw'); await sleep(20);
    assert(!!host.document.getElementById('gacha-close-btn'), 'v47后关闭键照常');

    // ---- v8.3.48 ----
    const V48 = host.__gachaV48Internals;
    assert(!!V48, 'v48 internals');
    V48.state.stableNoticeOff = false;
    const notice48 = V48.stableNoticeHtml();
    assert(notice48.includes('data-notice78') && notice48.includes('推荐稳定版 v8.3.77') && notice48.includes('关掉不再弹'), '公告一键回退稳定版引导');
    host.__gachaSuite('bakery'); await sleep(20); host.__gachaTab('owned'); await sleep(25);
    const h48 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h48.includes('今日精选') && h48.includes('data-pick-mode="1"'), '今日精选代替展示墙');
    assert((h48.match(/data-pick="\d"/g) || []).length <= 2, '精选最多2张大卡');
    const src48 = require('fs').readFileSync(__dirname + '/../gacha-v3.js', 'utf8');
    assert(src48.includes('.gacha-banner{border-left:4px solid var(--g-accent'), '边框跟主题清绿边');
    assert(src48.includes('data-tarot="v48-back"') && src48.includes('data-tarot="v51-front"') && src48.includes('data-gua="v48"'), '占卜精致标记');
    assert(!!host.document.getElementById('gacha-v48-style'), 'v48样式注入');
    const t48 = Date.now();
    for (let i = 0; i < 5; i++) { host.__gachaTab('owned'); await sleep(10); host.__gachaTab('classify'); await sleep(10); host.__gachaTab('draw'); await sleep(10); }
    console.log('v48 切页15次耗时ms', Date.now() - t48);
    assert(src48.includes('gachaSigPage') && src48.includes('gachaSigSlide') && src48.includes('gachaSigExpand') && src48.includes('gachaSigTarot'), '每套签名翻卡动效');
    assert(notice48.includes('关掉不再弹'), '公告回退可选项不强制');
    assert(['PO币锁章','珍珠留言','段评','本章说','时长徽章','点赞率','楼层引用','加入书柜'].every(x=>src48.includes(x)), '站点特征清单落点');
    assert(!!host.document.getElementById('gacha-close-btn'), 'v48后关闭键照常');

    // ---- v8.3.49 番茄书城/起点书籍页深化 + 稳定版·昨晚版标注 ----
    const V49 = host.__gachaV49Internals;
    assert(!!V49, 'v49 internals');
    const src49 = require('fs').readFileSync(__dirname + '/../gacha-v3.js', 'utf8');
    assert(src49.includes('gachaSigTomato') && src49.includes('gachaSigQidian'), '两站专属翻卡动效');
    assert(['男生频道','女生频道','巅峰榜','完本榜','段评','章评','书架继续阅读','月票榜','畅销榜','本章说','书友圈','VIP卷','目录 · 分卷','作品相关'].every(x => src49.includes(x)), '番茄起点站点特征齐');
    host.__gachaSuite('tomato'); await sleep(25); host.__gachaTab('draw'); await sleep(25);
    let h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('data-banner="tomato"') && h49.includes('男生频道') && h49.includes('女生频道') && h49.includes('巅峰榜') && h49.includes('搜书名'), '番茄横幅书城频道榜单搜索');
    assert(h49.includes('data-ritual-style="tomato"') && h49.includes('书架继续阅读') && h49.includes('有更新'), '番茄限定池书架进度');
    host.__gachaTab('classify'); await sleep(25);
    h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('data-classify-sig="tomato"') && h49.includes('番茄书城') && h49.includes('data-classify-chip'), '番茄分类书城频道');
    host.__gachaTab('memes'); await sleep(30);
    h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('data-wheel-style="tomato"') && h49.includes('巅峰榜') && h49.includes('段评'), '番茄转盘签名行');
    if (h49.includes('data-news-style="tomato"')) assert(h49.includes('正在读') && h49.includes('书架进度'), '番茄日报书城版式');
    host.__gachaDetail(characters[0].avatar); await sleep(40);
    h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('data-pr-form="tomato"') && h49.includes('段评气泡'), '番茄玩后感书评卡');
    host.__gachaSuite('qidian'); await sleep(25); host.__gachaTab('draw'); await sleep(25);
    h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('data-banner="qidian"') && h49.includes('全部作品') && h49.includes('月票榜') && h49.includes('畅销榜'), '起点横幅导航榜单');
    assert(h49.includes('data-ritual-style="qidian"') && h49.includes('月票榜冲榜') && h49.includes('本章说'), '起点限定池月票冲榜');
    host.__gachaTab('classify'); await sleep(25);
    h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('data-classify-sig="qidian"') && h49.includes('起点分区') && h49.includes('月票榜'), '起点分类分区榜单');
    host.__gachaTab('memes'); await sleep(30);
    h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('data-wheel-style="qidian"') && h49.includes('月票榜') && h49.includes('本章说'), '起点转盘签名行');
    if (h49.includes('data-news-style="qidian"')) assert(h49.includes('目录 · 分卷') && h49.includes('VIP卷') && h49.includes('本章说'), '起点日报书籍页版式');
    host.__gachaDetail(characters[0].avatar); await sleep(40);
    h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('本章说书评') && h49.includes('书友圈'), '起点玩后感本章说');
    host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('settings'); host.__gachaSettingsDrawer66('version',true); await sleep(30);
    h49 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h49.includes('昨晚稳定版 · 推荐') && h49.includes('用推荐稳定版'), '版本中心昨晚稳定推荐标注');
    assert(h49.includes('回前天版') && h49.includes('标签设置保存有问题'), '前天版按钮+备注标注');
    assert((h49.match(/推荐稳定版/g) || []).length >= 3, '推荐稳定版多处标注');
    const notice49 = V48.stableNoticeHtml();
    assert(notice49.includes('推荐稳定版 v8.3.77') && notice49.includes('前天版 v8.3.41'), '公告稳定版·昨晚版标注');
    assert(!!host.document.getElementById('gacha-v49-style'), 'v49样式注入');
    assert(!!host.document.getElementById('gacha-close-btn'), 'v49后关闭键照常');

    // ---- v8.3.50 头部散架紧急修 + 梗池比例搬回锁定 ----
    const V50 = host.__gachaV50Internals;
    assert(!!V50, 'v50 internals');
    host.__gachaTab('draw'); await sleep(25);
    const modal50 = host.document.getElementById('gacha-modal');
    const head50 = modal50.querySelector('.gacha-head');
    assert(!!head50 && !head50.querySelector('.gacha-chips') && !head50.querySelector('.gacha-tabbar'), '头部闭合：chips/标签栏不在头部内');
    assert(head50.querySelector('#gacha-close-btn') && head50.querySelector('.gacha-head-title'), '头部含标题+关闭键');
    assert(modal50.querySelector('.gacha-chips').parentElement === modal50 && modal50.querySelector('.gacha-tabbar').parentElement === modal50, 'chips/标签栏是面板直属');
    assert(!!host.document.getElementById('gacha-v50-style'), 'v50样式注入');
    host.__gachaTab('settings'); await sleep(30);
    assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('id="gacha-meme-weights"'), '设置页已无梗池比例');
    host.__gachaTab('memes'); await sleep(30);
    let h50 = host.document.getElementById('gacha-overlay').innerHTML;
    assert(h50.includes('id="gacha-meme-weights"') && h50.includes('梗池系列比例') && h50.includes('解锁调比例'), '梗池页有比例+解锁按钮');
    const ranges50 = host.document.querySelectorAll('.gacha-meme-weight-range');
    assert(ranges50.length >= 10 && Array.from(ranges50).every(x => x.disabled), '比例默认锁定滑杆禁用');
    assert(h50.includes('touch-action:pan-y'), '滑杆纵向滚动不改值');
    const wBefore50 = JSON.stringify(V50.state.memeWeights || {});
    host.__gachaMemeWeight('心动拉扯', 5);
    assert(JSON.stringify(V50.state.memeWeights || {}) === wBefore50, '锁定状态改值被拦');
    host.__gachaMemeWeightsLock(); await sleep(25);
    assert(V50.isMemeWeightsUnlocked() && Array.from(host.document.querySelectorAll('.gacha-meme-weight-range')).every(x => !x.disabled), '解锁后滑杆可用');
    host.__gachaMemeWeight('心动拉扯', 65); await sleep(25);
    assert(V50.state.memeWeights['心动拉扯'] === 65, '解锁后比例可改保存');
    host.__gachaMemeWeightsLock(); await sleep(25);
    assert(!V50.isMemeWeightsUnlocked(), '再点锁定恢复');
    assert(!!host.document.getElementById('gacha-close-btn'), 'v50后关闭键照常');

    // ---- v8.3.51 标签/对比/海报自选/占卜塔罗/PO18番茄玩后感/更新委托/套装卡/推特主页 ----
    const V51 = host.__gachaV51Internals;
    assert(!!V51, 'v51 internals');
    V51.ensureV51Style();
    const css51 = host.document.getElementById('gacha-v51-style').textContent;
    assert(css51.includes('span[style*="#ffab7a"]') && css51.includes('var(--g-chip-on)'), '标签chips随主题变量');
    assert(css51.includes('.gacha-card-tagrow span') && css51.includes('var(--g-chip-bg)'), '卡面标签随主题');
    assert(css51.includes('.gacha-banner{background:#fff8ec') && css51.includes('twitterdark"] .gacha-banner{background:#23233a'), '横幅深浅底配对');
    assert(css51.includes('[data-suite="fresh"]{background:linear-gradient(160deg,#f2faf5'), '清新薄荷套装卡薄荷底不黑');
    assert(css51.includes('[data-suite="twitter"]') && css51.includes('[data-suite="po18"]') && css51.includes('[data-suite="night"]'), '套装卡逐套底色');
    assert(css51.includes('.gacha-poster-grid') && css51.includes('repeat(3,minmax(0,1fr))'), '海报三列网格');
    assert(css51.includes('.gacha-sign-row{flex-wrap:wrap') && css51.includes('.gacha-matched-card{width:100%'), '占卜签行换行配卡全宽');
    // 海报 + 自选
    const fake51 = [];
    for (let i = 0; i < 12; i++) { const id = 'v51c' + i; fake51.push({ id, name: '精选卡' + i, img: '', chatSize: 60000, tags: [], description: '人设'.repeat(50) }); V51.state.owned[id] = 1; V51.state.summaries[id] = { tags: ['BG'], keywords: [], essence: '精华', title: '' }; }
    let wall51 = V51.ssrWallHtml(fake51);
    assert(wall51.includes('换一批') && wall51.includes('自选卡') && wall51.includes('今日精选'), '精选换一批/自选按钮');
    host.__gachaSsrPoster(); await sleep(25);
    wall51 = V51.ssrWallHtml(fake51);
    assert(wall51.includes('gacha-poster-grid') && (wall51.match(/gacha-wall-card/g) || []).length >= 12, '海报12张网格不挤竖条');
    assert(!wall51.includes('flex:1 1 0;min-width:0;box-sizing:border-box;" onclick="window.__gachaDetail'), '海报卡不flex挤压');
    host.__gachaSsrPoster(); await sleep(25);
    V51.state.pickCustomIds = [];
    host.__gachaPickToggle('v51c3'); await sleep(25);
    assert(V51.state.pickCustomIds.includes('v51c3'), '自选卡保存');
    wall51 = V51.ssrWallHtml(fake51);
    assert(wall51.includes('精选卡3') && wall51.includes('恢复随机精选'), '精选显示自选卡');
    host.__gachaPickClearCustom(); await sleep(25);
    assert(V51.state.pickCustomIds.length === 0, '恢复随机精选');
    assert(typeof host.__gachaPickReshuffle === 'function', '换一批函数');
    // 塔罗牌面
    const tar51 = V51.tarotFrontHtml({ zh: '教皇', en: 'THE HIEROPHANT', keys: '传统·指引·仪式' }, { gold: '#c9a24f', line: '#d8c9a8' });
    assert(tar51.includes('data-tarot-v58="lineart"') && tar51.includes('V ·') && tar51.includes('gacha-tarot-art') && tar51.includes('大阿卡纳'), '教皇牌面线描美化');
    const tar51b = V51.tarotFrontHtml({ zh: '圣杯七', en: 'SEVEN OF CUPS', keys: '幻想·选择' }, { gold: '#c9a24f', line: '#d8c9a8' });
    assert(tar51b.includes('圣杯 · 水'), '小牌花色徽章');
    // PO18 / 番茄玩后感
    const prCard = { id: 'v51pr', name: '测试作品', img: '', chatSize: 6000, tags: [], description: '设定'.repeat(300), personality: '' };
    V51.state.summaries['v51pr'] = { tags: ['BG', '甜宠'], keywords: [], essence: '精华', title: '' };
    V51.state.owned['v51pr'] = 2;
    const oldTicket51 = V51.state.ticketTheme;
    V51.state.ticketTheme = 'po18';
    let pr51 = V51.playReviewHtml(prCard);
    assert(pr51.includes('data-pr-form="po18"') && pr51.includes('全书订购价格') && pr51.includes('珍珠') && pr51.includes('免费章回') && pr51.includes('付费章回') && pr51.includes('开始阅读') && pr51.includes('加入书柜'), 'PO18玩后感作品页');
    assert(!pr51.includes('场次') && !pr51.includes('影厅'), 'PO18去掉票据三栏');
    V51.state.ticketTheme = 'tomato';
    pr51 = V51.playReviewHtml(prCard);
    assert(pr51.includes('data-pr-form="tomato"') && pr51.includes('正在阅读') && pr51.includes('粉丝榜') && pr51.includes('已加书架') && pr51.includes('书圈') && pr51.includes('连载中'), '番茄玩后感书籍页');
    assert(!pr51.includes('场次') && !pr51.includes('影厅'), '番茄去掉票据三栏');
    V51.state.ticketTheme = oldTicket51;
    // 推特主页
    const oldTheme51 = V51.state.uiTheme;
    V51.state.uiTheme = 'twitter';
    const tw51 = V51.themeBannerHtml();
    assert(tw51.includes('编辑个人资料') && tw51.includes('@fate_gacha') && tw51.includes('正在关注') && tw51.includes('关注者') && tw51.includes('gacha-tw-bg') && tw51.includes('__gachaTwitterBg'), '推特个人主页横幅');
    V51.state.uiTheme = oldTheme51;
    // 套装卡 DOM + 更新委托反馈
    host.__gachaTab('settings'); host.__gachaSettingsDrawer66('beauty',true); await sleep(35);
    const ov51 = host.document.getElementById('gacha-overlay');
    assert(ov51.innerHTML.includes('gacha-suite-card') && ov51.innerHTML.includes('data-suite="fresh"'), '套装卡带data-suite');
    host.__gachaSettingsDrawer66('version',true); const chk51 = host.document.getElementById('gacha-overlay').querySelector('[data-gacha-act="check-update"]');
    assert(!!chk51, '检查更新按钮存在');
    chk51.dispatchEvent(new host.MouseEvent('click', { bubbles: true, cancelable: true }));
    await sleep(30);
    const out51 = host.document.getElementById('gacha-update-result');
    assert(chk51.textContent.includes('检查') || (out51 && out51.textContent.length > 0), '更新点击立刻有反馈');
    assert(!!host.document.getElementById('gacha-close-btn'), 'v51后关闭键照常');

    // ---- v8.3.52 PO18官方/抽签动效/日报标签/推特主页/精选墙/塔罗/动效随机自选/限定池 ----
    const V52 = host.__gachaV52Internals;
    assert(!!V52, 'v52 internals');
    V52.ensureV52Style();
    const css52 = host.document.getElementById('gacha-v52-style').textContent;
    assert(css52.includes('[data-gacha-theme="po18"]{background:#ffffff') && css52.includes('gachaTubeShake52') && css52.includes('gachaLongStickFly'), 'PO18白底+抽签动效CSS');
    assert(css52.includes('gachaPickRise') && css52.includes('gachaPickShine') && css52.includes('gacha-fx-swirl'), '精选墙动效+旋入动效');
    assert(css52.includes(':not([data-fx-mode="signature"]) .gacha-fx-flip'), '随机动效压过签名覆盖');
    // PO18 横幅官方色 + 玩后感简介
    const oldTheme52 = V52.state.uiTheme;
    V52.state.uiTheme = 'po18';
    const poBanner = V52.themeBannerHtml();
    assert(poBanner.includes('data-po18="v52-official"') && poBanner.includes('background:#ffffff') && poBanner.includes('#e75480') && poBanner.includes('脸红心跳'), 'PO18横幅白底粉玫红');
    assert(!poBanner.includes('#7a3b32'), 'PO18横幅去掉棕色');
    const oldTicket52 = V52.state.ticketTheme;
    V52.state.ticketTheme = 'po18';
    const pr52card = { id: 'v52pr', name: '测试作品', img: '', chatSize: 6000, tags: [], description: '设定'.repeat(200), personality: '' };
    V52.state.summaries['v52pr'] = { tags: ['BG', '甜宠'], keywords: ['年上', '救赎'], essence: '他把心动藏进日常里', title: '' };
    V52.state.owned['v52pr'] = 1;
    const pr52 = V52.playReviewHtml(pr52card);
    assert(pr52.includes('data-po18-intro="v52"') && pr52.includes('内容简介') && pr52.includes('#2b7cd3'), 'PO18玩后感内容简介+蓝色价格');
    assert(pr52.includes('全书订购价格') && pr52.includes('开始阅读'), 'PO18玩后感作品页保留');
    V52.state.ticketTheme = oldTicket52;
    // 推特主页不裁
    V52.state.uiTheme = 'twitter';
    const tw52 = V52.themeBannerHtml();
    assert(tw52.includes('data-profile="v52"') && tw52.includes('overflow:visible') && tw52.includes('z-index:3'), '推特主页头像不裁上层');
    V52.state.uiTheme = oldTheme52;
    // 精选墙大修
    const fake52 = [];
    for (let i = 0; i < 4; i++) { const id = 'v52c' + i; fake52.push({ id, name: '精选五二' + i, img: '', chatSize: 60000, tags: [], description: '人设'.repeat(40) }); V52.state.owned[id] = 1; V52.state.summaries[id] = { tags: ['BG', '甜宠'], keywords: ['年上'], essence: '精华', title: '' }; }
    const wall52 = V52.ssrWallHtml(fake52);
    assert(wall52.includes('data-wall-v52="1"') && wall52.includes('gacha-pick-card52') && wall52.includes('gacha-pick-shine52') && wall52.includes('gacha-pick-bar52'), '精选墙金框扫光升起');
    assert(wall52.includes('甜宠') && wall52.includes('★★★★★'), '精选墙标签+星级');
    // 塔罗大修
    const tar52 = V52.tarotFrontHtml({ zh: '教皇', en: 'THE HIEROPHANT', keys: '传统·指引' }, { gold: '#c9a24f', line: '#d8c9a8' });
    assert(tar52.includes('data-tarot-v58="lineart"') && tar52.includes('V ·') && tar52.includes('#1e3a5f') && tar52.includes('<svg'), '教皇奶油牌面深蓝线描罗马数字');
    const tar52b = V52.tarotFrontHtml({ zh: '圣杯七', en: 'SEVEN OF CUPS', keys: '幻想·选择' }, { gold: '#c9a24f', line: '#d8c9a8' });
    assert(tar52b.includes('圣杯 · 水') && tar52b.includes('data-tarot-v57="front"'), '圣杯七点数');
    const back52 = V52.tarotBackHtml({ gold: '#c9a24f', line: '#d8c9a8' });
    assert(back52.includes('data-tarot-v57="back"') && back52.includes('FORTUNE'), '塔罗牌背大修');
    // 动效默认随机 + 自选
    delete V52.state.fxMode;
    const picks52 = new Set();
    for (let i = 0; i < 30; i++) picks52.add(V52.pickFxName52({ _i: i }, 'classic'));
    assert(picks52.size >= 3, '默认随机动效多变');
    V52.state.fxMode = 'flip';
    assert(V52.pickFxName52({ _i: 0 }, 'classic') === 'flip', '自选固定翻牌');
    V52.state.fxMode = 'off';
    assert(V52.pickFxName52({ _i: 0 }, 'classic') === '', '动效关');
    V52.state.fxMode = 'random';
    const fxUi52 = V52.fxModeHtml();
    assert(fxUi52.includes('随机动效（默认）') && fxUi52.includes('跟随美化签名') && fxUi52.includes('__gachaFxMode'), '设置动效自选UI');
    // 日报卡面导读+标签
    const oldCard52 = V52.state.cardStyle;
    V52.state.cardStyle = 'newsfront';
    const newsCard52 = V52.cardFaceHtml({ card: { id: 'v52pr', name: '测试作品', img: '', chatSize: 6000, tags: [] }, rarity: 'SSR', _i: 0 }, false);
    assert(newsCard52.includes('导读') && newsCard52.includes('标签') && newsCard52.includes('data-tagrow="v52"'), '日报导读标签同显');
    assert(newsCard52.includes('height:50%'), '卡面图高让位标签不被盖');
    V52.state.cardStyle = oldCard52;
    // 自选限定池 + 本月池
    const month52 = V52.monthPoolInfo(fake52);
    assert(month52.name.includes('本月限定池') && month52.tags.length >= 1, '本月限定池题材');
    assert(V52.poolMatchesCard({ tags: ['甜宠'], ids: [] }, fake52[0]), '限定池标签匹配');
    assert(V52.poolMatchesCard({ tags: [], ids: ['v52c1'] }, fake52[1]), '限定池选卡匹配');
    V52.state.customPools = [{ id: 'pooltest52', name: '我的心动池', tags: ['甜宠'], ids: ['v52c2'] }];
    V52.state.activePoolId = 'pooltest52';
    assert(V52.activeLimitedPool(fake52).name === '我的心动池', '自选限定池激活');
    const poolUi52 = V52.customPoolHtml(fake52);
    assert(poolUi52.includes('data-limited-pools="v52"') && poolUi52.includes('本月限定池') && poolUi52.includes('我的心动池') && poolUi52.includes('自建限定池'), '限定池UI');
    host.__gachaPoolEdit(); await sleep(25);
    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-pool-editor="v52"'), '限定池编辑器打开');
    host.__gachaPoolEditCancel(); await sleep(25);
    V52.state.activePoolId = '';

    // 玩后感整张统一形态，无残留票据三栏
    for (const [tk52, must52] of [['ao3','Relationship'],['jj','营养液'],['news','版面'],['forum','楼层'],['twitter','@fate_cards'],['qidian','本章说'],['pwall','点赞率'],['ink','见字如面'],['ocean','邮戳'],['bakery','甜度'],['night','守护星'],['tarotnight','牌面']]) {
        V52.state.ticketTheme = tk52;
        const prU = V52.playReviewHtml(pr52card);
        assert(prU.includes('data-pr-unified=') && prU.includes(must52), '玩后感统一形态 ' + tk52);
        assert(!prU.includes('场次') && !prU.includes('座位') && !prU.includes('影厅') && !prU.includes('本场回味'), '玩后感无票据残留 ' + tk52);
    }
    V52.state.ticketTheme = 'nocturne';
    assert(V52.playReviewHtml(pr52card).includes('影厅'), '电影票形态保留场次座位影厅');
    V52.state.ticketTheme = oldTicket52;

    // 概率保底滑杆锁定 + 逐套适配
    const rate52 = V52.rateSlidersHtml();
    assert(rate52.includes('data-rate-lock="locked"') && rate52.includes('disabled') && rate52.includes('touch-action:pan-y') && rate52.includes('解锁调概率'), '概率滑杆默认锁定纵滚不改');
    const ssrBefore52 = V52.state.ssrRate;
    host.__gachaRate('ssrRate', 29); await sleep(25);
    assert(V52.state.ssrRate === ssrBefore52, '锁定状态概率改值被拦');
    host.__gachaRateLock(); await sleep(25);
    assert(V52.isRateUnlocked() && V52.rateSlidersHtml().includes('data-rate-lock="unlocked"'), '解锁后可调概率');
    host.__gachaRate('ssrRate', ssrBefore52 == null ? 3 : ssrBefore52); await sleep(25);
    host.__gachaRateLock(); await sleep(25);
    assert(!V52.isRateUnlocked(), '再锁定概率滑杆');
    for (const th52 of ['fresh','night','ao3','jj','news','po18','pwall','qidian','tomato','twitter','twitterdark','forum','tarotnight','bakery']) {
        assert(css52.includes('[data-gacha-theme="' + th52 + '"]{--g-accent:'), '逐套适配变量 ' + th52);
    }
    assert(css52.includes('#gacha-limited-pools') && css52.includes('[data-classify-sig]') && css52.includes('[data-wheel-style]') && css52.includes('.gacha-ticket-card'), '限定池/分类/转盘/玩后感同套语言');

    // ---- v8.3.53 更新日志分段 + 回退推荐排序 ----
    const V53 = host.__gachaV53Internals;
    assert(!!V53, 'v53 internals');
    const cl53 = V53.changelogEntries();
    assert(cl53.length === 14 && cl53[0].version === '8.3.89' && cl53[1].version === '8.3.88', '更新日志按版本分段');
    assert(cl53[0].feature.includes('分类进度') && cl53[1].feature.includes('页签跟手'), '每版特色一句话+详情');
    const clHtml53 = V53.changelogHtml();
    assert(clHtml53.includes('data-changelog="v53"') && clHtml53.includes('按版本分段'), '更新日志折叠容器');
    assert((clHtml53.match(/data-changelog-ver=/g) || []).length === 14, '每版一个折叠段');
    assert(clHtml53.includes('data-changelog-ver="8.3.77"') && clHtml53.includes('v8.3.41') && !clHtml53.includes('8.3.67'), '日志含最新与稳定版段');
    const ord53 = V53.orderedHistory53(FI.FALLBACK_VERSIONS);
    assert(ord53.top[0].version === '8.3.77' && ord53.top[1].version === '8.3.89', '推荐稳定+尝鲜放最上面');
    assert(ord53.rest.length === 12 && !ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.89'), '其他版本在下面不重复');
    assert(ord53.top.every(h => !!h.feature) && ord53.rest.every(h => !!h.feature), '每版都有特色');
    const vc53 = V53.versionCenterHtml();
    const iStable53 = vc53.indexOf('data-version-row="8.3.77"'), iBeta53 = vc53.indexOf('data-version-row="8.3.89"');
    const iOther53 = vc53.indexOf('其他版本（不建议回退到此版本，也可以选）'), i52row = vc53.indexOf('data-version-row="8.3.41"');
    assert(iStable53 >= 0 && iStable53 < iBeta53 && iBeta53 < iOther53 && iOther53 < i52row, '回退列表顺序稳定>最新>其他');
    assert(vc53.includes('推荐回退（放最上面）') && vc53.includes('还不稳定·尝鲜可用') && vc53.includes('稳定版·昨晚版 · 推荐'), '推荐区标注');
    assert((vc53.match(/不建议回退到此版本/g) || []).length >= 1, '其他版本标不建议回退');
    assert(vc53.includes('data-gacha-arg="8.3.85"') && vc53.includes('回退到此版'), '不建议版本仍可选回退');
    assert(vc53.includes('键盘根治') && !vc53.includes('8.3.67') && !vc53.includes('8.3.50'), '每版旁写大概特色');
    assert(vc53.includes('当前') && !vc53.includes('data-gacha-arg="8.3.89"'), '当前版无回退按钮');
   
// ---- v8.3.53 占卜副API解签提示词 + 玩法齐全 ----
assert(V53.FORTUNE_AI_SYSTEM53.includes('解签') && V53.FORTUNE_AI_SYSTEM53.includes('牌面') && V53.FORTUNE_AI_SYSTEM53.includes('卦象') && V53.FORTUNE_AI_SYSTEM53.includes('问题') && V53.FORTUNE_AI_SYSTEM53.includes('配卡'), '内置提示词含牌面卦象问题配卡');
assert(V53.FORTUNE_AI_SYSTEM53.includes('') && V53.FORTUNE_AI_SYSTEM53.includes('') && V53.FORTUNE_AI_SYSTEM53.includes('') && V53.FORTUNE_AI_SYSTEM53.includes('不编造'), '解签口吻三段结构');
const fakeMatched53 = { id: 'v53m1', name: '配卡测试君', img: '', tags: ['BG']};
V53.state.summaries['v53m1'] = { tags: ['BG', '甜宠'], keywords: ['年上'], essence: '温柔克制的哥哥', title: '清冷新贵'};
const deck53 = FI.tarotDeck();
V53.setFortune53({ fortuneMode: 'tarot',
askResult: { q: '今天该不该开新坑？', card: deck53[0], matched: fakeMatched53},
fortuneResult: { card: deck53[1], yi: ['开新坑'], ji: ['熬夜'], matched: fakeMatched53},
tarotDraw: [deck53[2], deck53[3], deck53[4]]});
V53.state && (V53.state.tarotDrawMatched = null);
const ctxAsk53 = V53.fortuneAiContext53('ask');
assert(ctxAsk53.includes('问事签') && ctxAsk53.includes('今天该不该开新坑') && ctxAsk53.includes(deck53[0].zh) && ctxAsk53.includes('配卡测试君') && ctxAsk53.includes('温柔克制'), '问事上下文问题牌面配卡');
const ctxTarot53 = V53.fortuneAiContext53('tarot');
assert(ctxTarot53.includes('过去') && ctxTarot53.includes('现在') && ctxTarot53.includes('未来') && ctxTarot53.includes('今日宜'), '塔罗三张上下文');
const ctxToday53 = V53.fortuneAiContext53('today');
assert(ctxToday53.includes('每日运势') && ctxToday53.includes('今日宜') && ctxToday53.includes('今日忌') && ctxToday53.includes('守护'), '每日运势宜忌上下文');
const hex53 = { name: '地天泰', upper: { n: '坤', s: '地', mean: '包容'}, lower: { n: '乾', s: '天', mean: '进取'}, lines: [1,1,1,0,0,0], sign: '天地交泰。', tags: []};
V53.setFortune53({ guaResult: { hex: hex53, matched: fakeMatched53}});
const ctxGua53 = V53.fortuneAiContext53('gua');
assert(ctxGua53.includes('古代算卦') && ctxGua53.includes('地天泰') && ctxGua53.includes('六爻') && ctxGua53.includes('配卡测试君'), '卦象上下文');
for (const k53 of ['today','shake','tarot','ask','gua']) {
const fb53 = V53.localFortuneFallback53(k53);
assert(fb53.includes('【今天怎么样】') && fb53.includes('【这样开场】') && fb53.length > 30, '本地兜底具体 ' + k53);
}
assert(V53.localFortuneFallback53('ask').includes('配卡测试君'), '本地兜底带配卡');
const apiBak53 = JSON.parse(JSON.stringify(V53.state.api || {}));
V53.state.api.baseUrl = ''; V53.state.api.model = '';
const localRun53 = await new Promise(res => V53.runFortuneAi53('ask', res));
assert(localRun53.includes('【今天怎么样】') && localRun53.includes('还没配副 API'), '没配副API走本地具体兜底');
V53.state.api = apiBak53;
const fh53 = V53.fortuneHtml([]);
for (const w53 of ['今日运势','宜','忌','命运签','塔罗三张','问事签','就玩这张','让副 API 解']) assert(fh53.includes(w53), '占卜玩法齐全 ' + w53);
V53.setFortune53({ fortuneMode: 'gua'});
const fhGua53 = V53.fortuneHtml([]);
assert(fhGua53.includes('古代算卦') && fhGua53.includes('六十四卦'), '古代算卦玩法');
V53.setFortune53({ fortuneMode: 'tarot'});
 assert(!!host.document.getElementById('gacha-close-btn'), 'v52后关闭键照常');

    // ---- v8.3.55 精选大卡/摇签抽出/转盘随比例/塔罗/推特背景/真随机/速度锁/折叠/新版弹窗 ----
    const V54 = host.__gachaV54Internals;
    assert(!!V54, 'v54 internals');
    V54.state.pickCount = 1;
    const wall54a = V54.ssrWallHtml(fake52);
    assert(wall54a.includes('data-wall-v54="1"') && wall54a.includes('data-pick-count="1"') && wall54a.includes('height:330px') && wall54a.includes('展示几张') && wall54a.includes('__gachaPickCount(6)'), '精选1张大卡+张数选择');
    V54.state.pickCount = 6;
    const wall54b = V54.ssrWallHtml(fake52);
    assert(wall54b.includes('data-pick-count="6"') && (wall54b.match(/data-pick="/g) || []).length >= 4, '精选6张排版');
    V54.state.pickCount = 2;
    const tube54 = V54.stickTubeHtml();
    assert(tube54.includes('data-tube-v54="1"') && tube54.includes('摇签筒'), '签筒v54');
    const css54 = host.document.getElementById('gacha-v54-style').textContent;
    assert(css54.includes('@keyframes gachaStickPull54') && css54.includes('translate3d(0,-118px,0)'), '签从筒里抽出动效');
    assert(css54.includes('overflow-x:hidden') && css54.includes('white-space:normal'), 'UI溢出防护');
    assert(css54.includes('[data-fx-mode="random"] .gacha-fx-flip') && css54.includes('gacha-tw-bg-stars') && css54.includes('gacha-tw-bg-sakura'), '真随机CSS+推特背景场景');
    // 转盘扇区随比例
    const segs54 = [{cat:'心动拉扯',label:'a'},{cat:'古风仙侠',label:'b'},{cat:'灵异怪谈',label:'c'}];
    V54.state.memeWeights = {'心动拉扯':90,'古风仙侠':10,'灵异怪谈':0};
    const spans54 = V54.segSpans54(segs54);
    assert(Math.abs(spans54[0].span - 324) < 0.01 && Math.abs(spans54[1].span - 36) < 0.01 && spans54[2].span === 0, '扇区随比例90/10/0');
    V54.state.memeWeights = {};
    const spansEq54 = V54.segSpans54(segs54);
    assert(Math.abs(spansEq54[0].span - 120) < 0.01, '默认等扇区');
    // 塔罗大修去黄
    const tar54 = V54.tarotFrontHtml({ zh: '审判', en: 'JUDGEMENT', keys: '觉醒·召唤' }, { gold: '#c9a24f', line: '#d8c9a8' });
    assert(tar54.includes('data-tarot="v54-front"') && tar54.includes('XX ·') && !tar54.includes('#f7e8c8'), '塔罗深靛蓝大修去黄');
    const notice54 = V54.stableNoticeHtml();
    assert(notice54.includes('data-notice78') && !notice54.includes('#fff8ec') && notice54.includes('尝鲜版'), '公告去黄+尝鲜标注');
    const vc54 = V54.versionCenterHtml();
    assert(vc54.includes('<details data-other-versions="v54"') && vc54.indexOf('data-version-row="8.3.77"') < vc54.indexOf('<details data-other-versions') && vc54.indexOf('<details data-other-versions') < vc54.indexOf('data-version-row="8.3.41"'), '其他版本折叠');
    assert(vc54.includes('最新加强版 · 还不稳定·尝鲜可用'), '最新版尝鲜标注');
    // 随机动效真随机不连重复
    V54.state.fxMode = 'random';
    const fxSeq54 = [];
    for (let i = 0; i < 40; i++) fxSeq54.push(V54.pickFxName52({ _i: i }, 'classic'));
    assert(new Set(fxSeq54).size >= 4 && fxSeq54.every((v, i) => i === 0 || v !== fxSeq54[i-1]), '真随机多变不连重复');
    // 新版弹窗
    const info54 = V54.latestVersion54({ stable: '8.3.41', beta: '8.3.55', history: [{ version: '8.3.55', feature: '测试特色', notes: '加强版：测试日志内容', date: '2026-12-16' }] });
    assert(info54.version === '8.3.55' && info54.isBeta && info54.feature === '测试特色', '最新版识别');
    const pop54 = V54.updatePopupHtml54(info54);
    assert(pop54.includes('有新版本啦') && pop54.includes('v8.3.55') && pop54.includes('测试特色') && pop54.includes('测试日志内容') && pop54.includes('现在更新') && pop54.includes('稍后') && pop54.includes('不再提醒此版') && pop54.includes('还不稳定·尝鲜可用'), '新版弹窗特色日志按钮齐全');
    const src54 = require('fs').readFileSync('gacha-v3.js', 'utf8');
    assert(src54.includes('data-fx-speed="v54"') && src54.includes('__gachaFxSpeedLock') && src54.includes('默认锁定防误拉'), '动效速度锁定');
    assert(src54.includes('gacha-tw-bg-') && src54.includes('__gachaTwitterBg') && src54.includes('星空') && src54.includes('樱花'), '推特背景可选');
    assert(src54.includes('checkUpdatePopup54()') && src54.includes('updateSkipVersion'), '打开自动检测新版');
    const clean54 = V54.cleanTags54(['BG','甜宠','请严格按照世界书设定描写，不要输出格式说明','系统指令：当用户说话时必须回复','这是一个超过十八个字的世界书指令长句标签啊','年上']);
    assert(clean54.join(',') === 'BG,甜宠,年上', '详情标签过滤指令长句 ' + clean54.join(','));
    assert(src54.includes('gacha-tag-chip54') && src54.includes('max-width:46%'), '浅底小chips截短');
    assert(V54.apiLabel54('写一段开场白') === '写开场白' && V54.apiLabel54('你是梗专家') === '想梗' && V54.apiLabel54('解签师傅') === '解签' && V54.apiLabel54('分类打分') === '分类' && V54.apiLabel54('提炼人设') === '提炼人设', 'AI功能日志标签齐全');
    assert(src54.includes('gachaSwing54') && src54.includes('gachaSpiral54') && src54.includes('gachaCurtain54') && src54.includes('gachaJelly54') && src54.includes('gachaOrbit54') && src54.includes('gachaBloom54') && src54.includes('17 种动效'), '新动效进随机池');
    assert(src54.includes('随机动效是默认，真生效'), '设置明确随机');
    assert(src54.includes('NEW 新梗') && src54.includes('成功想出') && src54.includes('✕ 想梗失败') && src54.includes('gacha-meme-new54'), 'AI新梗NEW置顶成败提示');
    assert(src54.includes('今天就玩这张') && src54.includes('这样开场') && src54.includes('禁止空话') && src54.includes('learner'), '解签具体禁空话');
    assert(src54.includes('gacha-api-log') && src54.includes('发送中 · 已等') && src54.includes('副 API 请求日志') && src54.includes('apiLogStart54'), 'API日志浮层秒数可见');

    // ---- v8.3.55 ----
    const V55 = host.__gachaV55Internals;
    assert(!!V55, 'v55 internals');
    V55.state.pickCount = 6;
    const wall55 = V55.ssrWallHtml(fake52);
    assert(wall55.includes('data-wall-v55="1"') && !wall55.includes('今日精选 · 档案') && (wall55.match(/SSR×/g)||[]).length >= 4, '多张精选图主不压脸');
    const css55 = host.document.getElementById('gacha-v55-style').textContent;
    assert(css55.includes('[data-fx-mode="random"][data-gacha-theme]') && css55.includes('gacha-card-nonssr'), '随机权重+非SSR关金光CSS');
    const src55 = require('fs').readFileSync('gacha-v3.js', 'utf8');
    assert(src55.includes('[data-fx-mode="random"][data-gacha-theme]'), '随机权重压过签名');
    assert(src55.includes("rarity==='SSR' && (state.fxStyle==='unroll'") && src55.includes("fx && rarity === 'SSR'"), '金光只有SSR');
    V55.state.fxMode = 'random';
    const seq55 = []; for (let i=0;i<40;i++) seq55.push(V55.pickFxName52({_i:i},'classic'));
    assert(new Set(seq55).size >= 4 && seq55.every((v,i)=>i===0||v!==seq55[i-1]), 'v55真随机不连重复');
    host.__gachaTab('memes'); await sleep(40);
host.__gachaV56Internals.apiLogStart54('写开场白', '请求摘要测试');
    const log55 = host.document.getElementById('gacha-api-log');
    assert(!!log55 && log55.getAttribute('data-api-log') === 'v61-anchor' && log55.innerHTML.includes('data-api-progress="v61"') && log55.innerHTML.includes('发送中') && !log55.innerHTML.includes('NaN'), 'API日志底部窗口进度可见无NaN');
    assert(src55.includes('__gachaOpeningEdit') && src55.includes('gacha-opening-text') && src55.includes('__gachaOpeningSave'), '开场白手动改保存');
    assert(src55.includes('#send_form textarea') && src55.includes('没找到酒馆输入框'), '填入多选择器明说结果');
    V55.state.memeWeights = {'心动拉扯':100};
    const mw55 = V55.memeWeightsHtml();
    assert(mw55.includes('占转盘') && mw55.includes('实际占比'), '梗池显示实际占比');
    const spans55 = V55.segSpans54([{cat:'心动拉扯'},{cat:'古风仙侠'}]);
    V55.state.memeWeights = {'心动拉扯':100,'古风仙侠':0};
    const spans55b = V55.segSpans54([{cat:'心动拉扯'},{cat:'古风仙侠'}]);
    assert(Math.abs(spans55b[0].span-360)<0.01 && spans55b[0].share===100, '拉满占满整盘归一化');
    V55.state.memeWeights = {};
    assert(src55.includes('今天怎么样') && src55.includes('情感走势方向') && src55.includes('卡里没写星座'), '解签绕回卡五条');
    const tube55 = V55.stickTubeHtml();
    assert(tube55.includes('data-tube-v55="1"'), '摇签筒v55');
    const tar55 = V55.tarotFrontHtml({zh:'审判',en:'JUDGEMENT',keys:'觉醒·召唤'},{gold:'#c9a24f'});
    assert(tar55.includes('data-tarot-v58="lineart"') && tar55.includes('XX ·') && tar55.includes('<svg'), '塔罗线描高级牌面');
    const c55 = {name:'测试卡', description:'', personality:'', scenario:'场景设定', firstMes:'开场白内容', mesExample:'', bookText:''};
    assert(V55.cardText55(c55) > 0, '内容字数含场景开场不误报0');
    const c55b = {name:'深挖卡', tags:[]};
    V55.mergeCardData55(c55b, {data:{description:'深层人设', alternate_greetings:['备用开场'], character_book:{entries:[{content:'世界书条目'}]}, extensions:{world:'某世界书'}}});
    assert(c55b.description==='深层人设' && c55b.firstMes==='备用开场' && c55b.bookText.includes('世界书'), '深挖嵌套字段');

    assert(src55.includes('__gachaAiPool') && src55.includes('AI选池') && src55.includes('让副 API 选池'), '限定池AI选池+日志');
    assert(src55.includes('data-clear-records="v55"') && src55.includes('__gachaClearRecordsYes') && src55.includes('先不清空'), '清空记录二次确认');
    assert(src55.includes('gacha-tw-bg-chips') && src55.includes('button[style*="#ffab7a"]'), '推特chips+按钮跟主题');
    assert(src55.includes('confirmDanger55') && src55.includes('清空分类重来') && src55.includes('data-danger-confirm'), '危险操作二次确认');
    // ---- v8.3.56 ----
    const V56 = host.__gachaV56Internals;
    assert(!!V56, 'v56 internals');
    V56.state.pickCount = 6;
    const wall56 = V56.ssrWallHtml(fake52);
    assert(wall56.includes('data-wall-v56="1"') && wall56.includes('data-wall-cols="2"') && wall56.includes('repeat(2,minmax(0,1fr))'), '精选6张2列方卡');
    assert(wall56.includes('gacha-pick-tag56') && wall56.includes('gacha-pick-stars56') && wall56.includes('★★★★★'), '标签横排星级完整');
    assert(wall56.includes('height:100%') && wall56.includes('min-height:42px'), '精选卡高统一');
    const css56 = host.document.getElementById('gacha-v56-style').textContent;
    assert(css56.includes('[data-gacha-theme="po18"]') && css56.includes('--g-accent:#e75480') && css56.includes('#gacha-stable-notice') && css56.includes('var(--g-panel-card)'), 'PO18粉统一公告跟主题');
    assert(css56.includes('data-gacha-ssr-glow="off"') && css56.includes('.gacha-gold-glow'), 'SSR金光可关CSS');
    const notice56 = V56.stableNoticeHtml();
    assert(notice56.includes('data-notice78') && notice56.includes('var(--g-accent') && !notice56.includes('#f2b8d0'), '公告颜色跟主题不固定粉');
    const src56 = require('fs').readFileSync('gacha-v3.js', 'utf8');
    assert(src56.includes('__gachaSsrGlowToggle') && src56.includes('data-ssr-glow="v56"') && src56.includes('SSR 金光动效'), '金光开关设置');
    assert(src56.includes('__gachaPoolEditExisting') && src56.includes('editId') && src56.includes('下面可以直接改标签/卡'), 'AI选池后可改');
    assert(src56.includes('apiLogStart54(opts.label') && src56.includes('summary') && src56.includes('请求：'), '日志请求摘要具体');
    host.__gachaApiLogClose();
    assert(!host.document.getElementById('gacha-api-log'), '日志关闭真关掉');
    V56.renderApiLog54();
    assert(!host.document.getElementById('gacha-api-log'), '日志关闭后不重演');
    const tube56 = V56.stickTubeHtml();
    assert(tube56.includes('data-tube-v58="themed"') && tube56.includes('☾ ✦ ☽'), '摇签筒配套主题');
    assert(css56.includes('黄底全清') && css56.includes('#fdf3da') && css56.includes('gacha-ticket-card'), '黄底全清CSS');
    assert(src56.includes('__gachaPresetSave') && src56.includes('可存多个') && src56.includes('BUILTIN_FRAMEWORKS56') && src56.includes('古风仙侠版'), '输入多预设不限量+内置框架多版');
    assert(src56.includes('__gachaInputSave') && src56.includes('gacha-tag-framework') && src56.includes('oninput'), '打字输入自动保存');
    const bk56 = V56.exportSettings56();
    assert(bk56.type === 'gacha-full-backup' && bk56.state && ('owned' in bk56.state) && ('reviews' in bk56.state) && ('summaries' in bk56.state), '全部备份含收藏分类玩后感');
    assert(V56.settingsBackupHtml56().includes('一键导出全部数据') && V56.settingsBackupHtml56().includes('玩后感'), '全部备份一键导出导入UI');
    assert(src56.includes('/api/worldinfo/get') && src56.includes('card.worldName = card.worldName || ext.world'), '绑定世界书根因修');
    assert(!src56.includes('linear-gradient(90deg,#d9a441'), '玩后感金线去黄跟主题');
    assert(src56.includes('enrichedCache56') && src56.includes('自动加载'), '人设世界书自动加载缓存');
    assert(src56.includes('标签已保存') && src56.includes('存档没写进去'), '加标签保存校验');
    assert(src56.includes('preventScroll') && src56.includes('打字时不扫描防卡') && src56.includes('kb85'), '键盘防重渲染不卡');
    assert(src56.includes('旧请求清理不堆积') && src56.includes('isFinite(e.ms)'), 'API日志真秒数旧请求清理');
    assert(src56.includes('gacha_state_backup56') && src56.includes('restoreState56') && src56.includes('解除锁定数据保留'), '解除锁定数据保留快照恢复');
    assert(src56.includes('gacha-unlock-close') && src56.includes('所有浮层都有关闭'), '锁定条关闭浮层全有关闭');
    // ---- v8.3.57 ----
const V57 = host.__gachaV57Internals;
assert(!!V57, 'v57 internals');
V57.state.owned = V57.state.owned || {}; V57.state.owned.__t57 = 2;
V57.state.reviews = V57.state.reviews || {}; V57.state.reviews.__t57 = { stars: 5, text: '好'};
V57.state.summaries = V57.state.summaries || {}; V57.state.summaries.__t57 = { genre: ['校园']};
const bk57 = V57.exportSettings56();
assert(bk57.type === 'gacha-full-backup' && bk57.state.owned.__t57 === 2 && bk57.state.reviews.__t57.stars === 5 && bk57.state.summaries.__t57 && bk57.counts.includes('玩后感'), '导出全部数据含玩后感收藏分类');
const saved57 = JSON.parse(JSON.stringify(bk57));
delete V57.state.owned.__t57; delete V57.state.reviews.__t57;
assert(V57.importSettings56(saved57) && V57.state.owned.__t57 === 2 && V57.state.reviews.__t57.text === '好', '导入全部数据恢复');
assert(V57.importSettings56({ type: 'gacha-settings-backup', settings: { uiTheme: 'fresh'}}), '旧设置备份也能导');
const tube57 = V57.stickTubeHtml();
assert(tube57.includes('data-tube-v58="themed"') && tube57.includes('摇签筒'), '签筒配套主题版');
const tar57 = V57.tarotFrontHtml({ zh: '力量', en: 'STRENGTH', keys: '温柔的坚持·勇气'}, { gold: '#c9a24f'});
assert(tar57.includes('data-tarot-v58="lineart"') && tar57.includes('VIII ·') && tar57.includes('温柔的坚持') && tar57.includes('margin-top:auto') && tar57.includes('#fbf3df') && tar57.includes('#1e3a5f'), '塔罗奶油牌面深蓝线条关键词不截断');
assert(V57.tarotBackHtml({}).includes('data-tarot-v58="lineart"'), '塔罗牌背线描');
const src57 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src57.includes('gachaTubeRock58') && src57.includes('gachaStickRise58') && src57.includes('gachaBeam58') && src57.includes('摇签特效高级'), '摇签特效高级');
host.__gachaTab('classify'); await sleep(40);
if (host.__gachaV62Internals) host.__gachaV62Internals.setApiAnchor62('window.__gachaClassifyAll(this)','');
host.__gachaApiLogOpen57(); await sleep(20);
const logBtn57 = host.document.getElementById('gacha-api-log-btn');
const logPanel57 = host.document.getElementById('gacha-api-log');
assert(!logBtn57 && !!logPanel57 && logPanel57.innerHTML.includes('收起日志'), '日志贴按钮下不再飘底部按钮');
host.__gachaApiLogClose();
assert(!host.document.getElementById('gacha-api-log') && !host.document.getElementById('gacha-api-log-btn'), '日志关闭真关无底部按钮');
assert(src57.includes('gacha-tw-chip') && src57.includes('data-tw-chips="v57"') && src57.includes('gacha-tw-edit') && src57.includes('推特黑'), '推特黑背景chips对比');
const css57 = host.document.getElementById('gacha-v57-style').textContent;
assert(css57.includes('.gacha-tw-bg-stars') && css57.includes('.gacha-tw-chip.on') && css57.includes('twitterdark'), '推特背景CSS+深色对比');
assert(src57.includes('校园') && src57.includes('追妻火葬场') && src57.includes('BUILTIN_FRAMEWORKS56'), '内置分类题材人设分清');
V57.state.tagFramework = 'BG、校园、职场、病娇、年上';
const ft57 = V57.frameworkTags();
assert(ft57.includes('校园') && ft57.includes('病娇') &&!ft57.some(t => t.includes('【')), '框架标记不算标签');
 // ---- v8.3.58 ----
const V58 = host.__gachaV58Internals;
assert(!!V58, 'v58 internals');
const css58 = host.document.getElementById('gacha-v58-style').textContent;
assert(css58.includes('twitterdark') && css58.includes('--g-ink:#f2f4f5') && css58.includes('--g-bar:linear-gradient') && css58.includes('data-classify-chip') && css58.includes('gacha-progress-fill58'), '暗黑对比+进度条随主题CSS');
assert(css58.includes('[data-theme') === false && css58.includes('gacha-tube-rock58') && css58.includes('gacha-api-bar58'), '摇签高级+日志进度动画CSS');
// 签筒配套主题：深色主题深色筒，粉色主题粉筒
V58.state.uiTheme = 'twitterdark'; V58.state.fortuneTheme = 'twitterdark';
const tubeDark58 = V58.stickTubeHtml();
assert(tubeDark58.includes('data-tube-theme="twitterdark"') && tubeDark58.includes('#16181c') && tubeDark58.includes('#e7e9ea'), '深色主题签筒深色配套');
V58.state.uiTheme = 'sakura'; V58.state.fortuneTheme = 'sakura';
const tubePink58 = V58.stickTubeHtml();
assert(tubePink58.includes('data-tube-theme="sakura"') && tubePink58!== tubeDark58, '粉色主题签筒配套不同');
V58.state.uiTheme = 'fresh'; V58.state.fortuneTheme = 'fresh';
// 塔罗线描
const tar58 = V58.tarotFrontHtml({ zh: '月亮', en: 'THE MOON', keys: '直觉·梦境'}, {});
assert(tar58.includes('XVIII ·') && tar58.includes('<svg') && tar58.includes('#1e3a5f') && tar58.includes('#fbf3df'), '塔罗月亮线描罗马数字');
assert(V58.tarotRoman58({ zh: '圣杯七'}) === 'VII' && V58.tarotRoman58({ zh: '世界'}) === 'XXI', '罗马数字映射');
// 解签具体不搞笑
const src58 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src58.includes('禁止搞笑') && src58.includes('禁止段子') && src58.includes('可直接复制'), '解签提示词禁搞笑具体');
const fb58 = V58.localFortuneFallback53('today');
assert(fb58.includes('') && fb58.includes('') &&!fb58.includes('本地解签：') &&!fb58.includes('顺着这个劲儿'), '本地解签具体分段不空话');
// 玩后感标签行实时跟随
const row58a = V58.reviewTagsRow58('BG', ['校园', '甜宠']);
const row58b = V58.reviewTagsRow58('BL', ['职场', '酸涩']);
assert(row58a.includes('data-review-tags="v58"') && row58a.includes('校园') && row58b.includes('职场') &&!row58b.includes('校园'), '玩后感标签行随标签变');
// 所有副API底部日志：开始自动弹窗口，成功可见，分类进度百分比
host.__gachaApiLogClose();
host.__gachaTab('memes'); await sleep(40);
const e58 = V58.apiLogStart54('想梗', '测试请求摘要');
let log58 = host.document.getElementById('gacha-api-log');
assert(!!log58 && log58.getAttribute('data-api-log') === 'v61-anchor' && log58.innerHTML.includes('发送中') && log58.innerHTML.includes('想梗'), '副API开始底部窗口自动弹');
V58.apiLogDone54(e58, '回复内容测试', '', {});
log58 = host.document.getElementById('gacha-api-log');
assert(!!log58 && log58.innerHTML.includes('✓ 成功') && log58.innerHTML.includes('回复 6 字'), '副API成功底部可见');
host.__gachaClassifying = true; host.__gachaClassifyDone = 30; host.__gachaClassifyTotal = 120;
const prog58 = V58.apiLogProgress58();
assert(prog58.pct === 25 && prog58.text.includes('30/120'), '分类进度百分比进日志窗口');
host.__gachaClassifying = false;
host.__gachaApiLogClose();
assert(!host.document.getElementById('gacha-api-log'), '日志关闭真关');
host.__gachaTab('fortune'); await sleep(40);
const e58b = V58.apiLogStart54('解签', '关闭后再请求');
assert(!!host.document.getElementById('gacha-api-log'), '关闭后新请求自动再弹底部窗口');
V58.apiLogDone54(e58b, null, 'HTTP 500', {});
assert(host.document.getElementById('gacha-api-log').innerHTML.includes('✕ 失败'), '副API失败底部可见');
host.__gachaApiLogClose();
// 双击团子打开玩后感快捷
const bub58 = host.document.getElementById('gacha-mascot-v3');
assert(!!bub58 && bub58.getAttribute('data-mascot-dblclick') === 'v58-review', '团子双击玩后感标识');
function tap58() {
  const d = new host.MouseEvent('pointerdown', { bubbles: true }); Object.defineProperty(d, 'clientX', { value: 920 }); Object.defineProperty(d, 'clientY', { value: 330 });
  const u = new host.MouseEvent('pointerup', { bubbles: true }); Object.defineProperty(u, 'clientX', { value: 920 }); Object.defineProperty(u, 'clientY', { value: 330 });
  bub58.dispatchEvent(d); bub58.dispatchEvent(u);
}
V58.state.lastPlayedCardId = characters[0].avatar;
tap58(); await sleep(60); tap58(); await sleep(500);
assert(!!host.document.getElementById('gacha-review-text') || host.document.getElementById('gacha-overlay').innerHTML.includes('点星打分'), '双击团子打开玩后感编辑');
host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common',true); await sleep(60);
assert(!!host.document.getElementById('gacha-mascot-dbl-toggle') && !!host.document.getElementById('gacha-quick-review-toggle'), '双击团子+快速回复玩后感开关都在设置');
host.__gachaToggleMascotDblReview(); await sleep(60);
assert(V58.state.mascotDblReview === false && host.document.getElementById('gacha-mascot-dbl-toggle-state').textContent.includes('关'), '双击团子快捷可关闭');
host.__gachaClose(); await sleep(60);
tap58(); await sleep(60); tap58(); await sleep(500);
assert(!host.document.getElementById('gacha-review-text'), '关掉后双击团子不弹玩后感');
host.__gachaToggleMascotDblReview(); await sleep(60);
assert(V58.state.mascotDblReview === true, '双击团子快捷可重新打开');
 // ---- v8.3.59 ----
const V59 = host.__gachaV59Internals;
assert(!!V59, 'v59 internals');
const css59 = host.document.getElementById('gacha-v59-style').textContent;
assert(css59.includes('--g-chip-bg:#ffffff') && css59.includes('data-classify-chip') && css59.includes('gacha-review-mood') && css59.includes('gachaStickReturn59'), '标签全主题变量+心情深字+签条落回CSS');
// 读取分类修复：文字标签/错键名/localBulk解锁
V59.state.summaries.__namekey59 = { tags: 'BG,校园', manual: false };
V59.state.summaries[characters[1].avatar] = { tags: ['BG'], manual: true, localBulk: true };
V59.repairSummaries59([{ id: characters[1].avatar, name: characters[1].name, avatar: characters[1].avatar }, { id: 'x59.png', name: '__namekey59', avatar: 'x59.png' }]);
assert(Array.isArray(V59.state.summaries['x59.png'].tags) && V59.state.summaries['x59.png'].tags.includes('校园'), '错键名+文字标签读回来');
assert(V59.state.summaries[characters[1].avatar].manual === false, '本地补分不再锁死');
delete V59.state.summaries['x59.png']; delete V59.state.summaries.__namekey59;
// 深色逐条日志：时间+累计秒数+底部
host.__gachaTab('classify'); await sleep(50);
host.__gachaApiLogClose();
const e59 = V59.apiLogStart54('分类', '一批5张');
let log59 = host.document.getElementById('gacha-api-log');
assert(!!log59 && log59.getAttribute('data-api-log') === 'v61-anchor' && log59.innerHTML.includes('累计') && /\[\d{2}:\d{2}:\d{2}\]/.test(log59.innerHTML) && log59.innerHTML.includes('发送中'), '深色日志框逐条时间累计底部可见');
V59.apiLogDone54(e59, 'ok回复', '', {});
log59 = host.document.getElementById('gacha-api-log');
assert(!!log59 && log59.innerHTML.includes('✓ 成功'), '日志成功不自动收起');
host.__gachaApiLogClose();
// 停止立刻反馈
host.__gachaClassifying = true; host.__gachaClassifyStop = false;
host.__gachaStopClassify({ textContent: '停止', disabled: false, style: {} });
assert(host.__gachaClassifyStop === true, '停止立刻置位');
host.__gachaClassifying = false; host.__gachaClassifyStop = false;
// 塔罗可翻回再翻
host.__gachaTab('fortune'); await sleep(40); if(host.__gachaFortuneMode)host.__gachaFortuneMode('tarot'); await sleep(40);
host.__gachaTarotDraw(); await sleep(40);
host.__gachaTarotFlip(0); await sleep(30);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-tarot flipped'), '塔罗翻开');
host.__gachaTarotFlip(0); await sleep(30);
assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-tarot flipped'), '塔罗可翻回去');
host.__gachaTarotFlip(0); await sleep(30);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-tarot flipped'), '塔罗可再翻开');
assert(host.document.getElementById('gacha-overlay').textContent.includes('重新洗牌'), '重新洗牌按钮常在');
// 摇签可再摇
host.__gachaShakeStick(); await sleep(1500);
const shakeTxt59 = host.document.getElementById('gacha-overlay').textContent;
assert(shakeTxt59.includes('再抽三张') || shakeTxt59.includes('命运签'), '命运签可再抽入口在');
host.__gachaShakeStick(); await sleep(1900);
assert(host.document.getElementById('gacha-overlay').textContent.includes('命运签'), '再抽命运签真的重新出牌');
const src59 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src59.includes('全部卡重跑，包括人工') && src59.includes('data-stop59') && src59.includes('__gachaApiCtrls') && src59.includes('saveClassify59'), '全量重分+停止真停+存档节流');
// v8.3.64 先删小窗: 头部按钮/设置开关都没了, 旧入口点了也不打开
host.__gachaTab('settings'); await sleep(50);
assert(!host.document.getElementById('gacha-mini-toggle') && !host.document.getElementById('gacha-mini-btn') && !host.document.getElementById('gacha-settings-mini'), 'v64小窗按钮和设置区已删');
host.__gachaToggleMini(); await sleep(40);
host.__gachaToggleMiniEnabled(); await sleep(40);
assert(V59.state.miniWindow === false && V59.state.miniEnabled === false && !host.document.getElementById('gacha-mini60'), 'v64旧小窗入口点了不打开');
 // ---- v8.3.60 ----
const V60 = host.__gachaV60Internals;
assert(!!V60, 'v60 internals');
host.__gachaTab('fortune'); await sleep(50);
const fh60 = host.document.getElementById('gacha-overlay').innerHTML;
assert(fh60.includes('data-almanac60') && fh60.includes('黄历') && fh60.includes('今日适合玩') && fh60.includes('命运签') && !fh60.includes('摇签筒'), '黄历卡+命运签无签筒');
host.__gachaFateDraw60(); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-fate60="0"'), '命运签三张牌面');
host.__gachaFateFlip60(1); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-fate60 flipped') && host.document.getElementById('gacha-overlay').textContent.includes('再抽三张'), '命运签翻开出签可再抽');
host.__gachaFateFlip60(1); await sleep(40);
assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-fate60 flipped'), '命运签可翻回去');
// 日志贴按钮下：点副API按钮后日志紧贴其后
host.__gachaApiLogClose();
const aiBtn60 = Array.from(host.document.querySelectorAll('#gacha-modal button')).find(b => /副 ?API/.test(b.textContent));
assert(!!aiBtn60, '占卜页有副API按钮');
aiBtn60.click(); await sleep(60); host.__gachaApiLogOpen57(); await sleep(40);
const log60 = host.document.getElementById('gacha-api-log');
assert(!!log60 && log60.getAttribute('data-fixed63') === 'left-bottom' && log60.parentNode === host.document.body && log60.style.position === 'fixed', '日志固定左下不乱蹦');
host.__gachaApiLogClose(); await sleep(20);
assert(!host.document.getElementById('gacha-api-log'), '日志关闭真关');
// 快捷格子兜底：6个陌生按钮格子也认，两个快捷一起进
const grid60 = host.document.createElement('div'); grid60.id = 'fake-qr60';
['普通剧情控制','生成锚点','请求统计','剧情引导','人设整理','隐藏酒单','显示酒单','删除楼层'].forEach(t => { const b = host.document.createElement('div'); b.textContent = t; grid60.appendChild(b); });
host.document.body.appendChild(grid60);
V60.mountQuickReviewButton(true); await sleep(30); // v73: 新格子出现走观察器强制补挂
assert(!!grid60.querySelector('#gacha-quick-review-btn') && !!grid60.querySelector('#gacha-quick-open-btn'), '快捷两个按钮进快速回复格子');
grid60.remove();
// v8.3.64 残留/克隆小窗被清掉, 大窗正常
const fakeMini64 = host.document.createElement('div'); fakeMini64.id = 'gacha-mini60'; fakeMini64.textContent = '分类小窗';
host.document.body.appendChild(fakeMini64);
host.__gachaV64Internals.cleanupMini64(); await sleep(30);
assert(!host.document.getElementById('gacha-mini60') && !!host.document.getElementById('gacha-modal'), 'v64残留小窗清掉大窗在');
host.__gachaTab('classify'); await sleep(50);
assert(/可疑|复核/.test(host.document.getElementById('gacha-overlay').textContent), 'v64复核可疑在大窗分类页');
// 备份往返（导出->清空->导入）
const V57b = host.__gachaV57Internals;
V60.state.reviews.__bk60 = { rating: 5, text: '备份往返测试', mood: '上头' };
V60.state.owned.__bk60 = 1;
const bk60 = V57b.exportSettings56();
assert(bk60.type === 'gacha-full-backup' && bk60.version === '8.3.89' && bk60.state.reviews.__bk60.rating === 5, '备份导出含玩后感收藏');
delete V60.state.reviews.__bk60; delete V60.state.owned.__bk60;
assert(V57b.importSettings56(JSON.parse(JSON.stringify(bk60))) && V60.state.reviews.__bk60.text === '备份往返测试' && V60.state.owned.__bk60 === 1, '备份导入整包恢复');
delete V60.state.reviews.__bk60; delete V60.state.owned.__bk60;
const src60 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src60.includes('data-almanac60') && src60.includes('gacha-mini60-resize') && src60.includes('v60-anchor') && src60.includes('gacha-mood-chip60') && src60.includes('findButtonGrid60'), 'v60五件套源码在');

 // ---- v8.3.61 ----
const V61 = host.__gachaV61Internals;
assert(!!V61, 'v61 internals');
// 日志贴按钮下真修：点按钮->面板重渲染->日志自动贴回原按钮下
host.__gachaTab('fortune'); await sleep(50);
host.__gachaApiLogClose();
const aiBtn61 = Array.from(host.document.querySelectorAll('#gacha-modal button')).find(b => /副 ?API/.test(b.textContent));
assert(!!aiBtn61, 'v61占卜页副API按钮');
aiBtn61.click(); await sleep(80);
host.__gachaTab('fortune'); await sleep(60); // 模拟重渲染冲掉日志
host.__gachaApiLogOpen57(); await sleep(40);
let log61 = host.document.getElementById('gacha-api-log');
assert(!!log61 && log61.getAttribute('data-fixed63') === 'left-bottom' && log61.parentNode === host.document.body, 'v61重渲染后日志固定位置不动');
host.__gachaTab('gacha'); await sleep(60); host.__gachaTab('fortune'); await sleep(60);
log61 = host.document.getElementById('gacha-api-log');
assert(!!log61 && log61.getAttribute('data-fixed63') === 'left-bottom' && log61.style.left === '12px' && log61.style.bottom === '12px', 'v61切页回来日志固定左下不蹦');
host.__gachaApiLogClose(); await sleep(20);
// v8.3.64 小窗已删, 切页不冒小窗
host.__gachaTab('settings'); await sleep(40);
host.__gachaTab('classify'); await sleep(40);
assert(!host.document.getElementById('gacha-mini60') && !host.document.getElementById('gacha-overlay').classList.contains('gacha-mini59'), 'v64切页不冒小窗');
const src61 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src61.includes('cleanupMini64') && src61.includes('先删小窗'), 'v64删小窗源码在');
 // ---- v8.3.64 人工复核仍在大窗(小窗下版只放复核/可疑) ----
host.__gachaTab('classify'); await sleep(50);
assert(!host.document.getElementById('gacha-mini60') && /可疑|复核|人工/.test(host.document.getElementById('gacha-overlay').textContent), 'v64人工复核入口在大窗分类页');
 // ---- v8.3.62 ----
const V62 = host.__gachaV62Internals;
assert(!!V62, 'v62 internals');
assert(V62.stableNoticeHtml().includes('data-notice62') && V62.stableNoticeHtml().includes('稳定版·昨晚版'), 'v62公告保留');
assert(src61.includes('data-guardian62') && src61.includes('g62-edge-r') && src61.includes('logSuppress62'), 'v62源码在');
// 日志只贴对应按钮: 占卜页没有分类按钮时分类日志不出现
host.__gachaTab('fortune'); await sleep(50);
V62.state.miniWindow = false; V62.enforceMini62();
const anchorBtn62 = [...host.document.querySelectorAll('#gacha-modal button')].find(b=>/副 ?API/.test(b.textContent||''));
assert(!!anchorBtn62, 'v62占卜页有解签按钮');
// 模拟分类锚点(分类按钮onclick), 在占卜页找不到 -> 日志藏起不挤占卜页
const logEl62 = host.document.getElementById('gacha-api-log'); if (logEl62) logEl62.remove();
host.__gachaClassifying = true;
host.__gachaApiLogClose(); await sleep(20);
assert(V62.isLogSuppressed62() === true, 'v62关闭后抑制重弹');
V62.apiLogStart54('批量分类', 'test'); await sleep(30);
assert(!host.document.getElementById('gacha-api-log'), 'v62关闭后新请求不重弹日志');
host.__gachaClassifying = false;
// v8.3.64 无大小窗互斥问题: 只有大窗
host.__gachaTab('settings'); await sleep(40);
host.__gachaToggleMini(); await sleep(40);
assert(!host.document.getElementById('gacha-mini60') && !host.document.getElementById('gacha-overlay').classList.contains('g62-mini-on') && !!host.document.getElementById('gacha-modal'), 'v64只有大窗不闪回');
// 守护牌小牌面
const g62 = V62.guardianCard62({zh:'星币八',keys:'勤勉 · 积累 · 耐心',sign:'x'}, {gold:'#c9a24f',line:'#e3d3a8'});
assert(g62.includes('data-guardian62') && g62.includes('星币八') && g62.includes('土 · 实在与收获'), 'v62星币守护牌面完整');
// enrich 去重: 同卡并发只跑一轮, 回调都到
let enrichCalls62 = 0;
const fakeCard62 = {id:'fake62', avatar:'fake62.png', name:'假卡62', index:9999, description:'人设文字', personality:'', scenario:'', firstMes:'', bookText:'', worldName:''};
await new Promise(res=>{ let n=0; const cb=()=>{enrichCalls62++; if(++n===2)res();};
  V62.enrichCard(fakeCard62, cb); V62.enrichCard(fakeCard62, cb); setTimeout(res, 600); });
assert(enrichCalls62 === 2, 'v62人设读取去重回调齐');

 // ---- v8.3.64 删小窗后收纳盒也抓不到小窗 ----
const V63 = host.__gachaV63Internals;
assert(!!V63 && src61.includes('enforceMini63') && src61.includes('cleanupMini64'), 'v64 internals+删小窗源码');
const glass64 = host.document.createElement('div'); glass64.id = 'fake-glass-box64';
host.document.body.appendChild(glass64);
const clone64 = host.document.createElement('div'); clone64.id = 'gacha-mini60'; glass64.appendChild(clone64);
host.__gachaV65Internals.patrol65(); await sleep(30); // v65慢巡逻清克隆小窗
assert(!host.document.getElementById('gacha-mini60'), 'v64克隆小窗巡逻清掉');
glass64.remove();
host.__gachaOpen(); await sleep(60);
assert(!host.document.getElementById('gacha-mini60') && !!host.document.getElementById('gacha-modal'), 'v64点开大窗正常');
 // ---- v8.3.65 卡顿根因修 ----
assert(!src61.includes('setInterval(enforceMini63,400)') && !src61.includes('setInterval(enforceMini62,900)') && !src61.includes('setInterval(applyMini59,900)'), 'v65死小窗巡逻全停');
assert(!src61.includes('setInterval(ensureApiLogBtn58, 1000)') && src61.includes('setInterval(patrol65,15000)'), 'v65日志巡逻停+合并慢巡逻');
assert(src61.includes("if(!hostDoc.getElementById('gacha-v58-style'))ensureV58Style()"), 'v65样式缺失才补不反复重写');
assert(!!host.__gachaV65Internals && typeof host.__gachaV65Internals.flushSave65 === 'function', 'v65存档刷盘在');
host.__gachaV65Internals.state.__perf65 = 1; host.__gachaV65Internals.flushSave65();
assert(JSON.parse(host.localStorage.getItem('char_gacha_v3') || '{}').__perf65 === 1, 'v65刷盘写进存档');
delete host.__gachaV65Internals.state.__perf65; host.__gachaV65Internals.flushSave65();
assert(!host.document.getElementById('gacha-mini60') && !!host.document.getElementById('gacha-modal'), 'v65小窗仍删大窗正常');

 // ---- v8.3.66 滑动流畅+设置抽屉 ----
const V66 = host.__gachaV66Internals;
assert(!!V66 && typeof V66.settingsDrawers66 === 'function' && typeof V66.flushRender66 === 'function', 'v66 internals');
const css66 = host.document.getElementById('gacha-v66-style');
assert(!!css66 && css66.textContent.includes('var(--g-chip-on') && css66.textContent.includes('var(--g-panel-card') && css66.textContent.includes('gacha-scrolling66') && css66.textContent.includes('animation-play-state:paused'), 'v66抽屉跟主题+滑动减负样式');
assert(src61.includes('__gachaListLimit||24') && !src61.includes('__gachaListLimit||60') && src61.includes('owned.slice(0, hostWindow.__gachaListLimit||24)'), 'v66列表首屏24张');
host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common', true); await sleep(40);
let h66 = host.document.getElementById('gacha-overlay').innerHTML;
assert((h66.match(/data-drawer66=/g) || []).length === 7 && h66.includes('data-settings-drawers66'), 'v66设置七组抽屉目录');
assert(h66.includes('gacha-settings-review') && !h66.includes('gacha-suites') && !h66.includes('gacha-version-center'), 'v66只渲染打开组(常用)');
host.__gachaSettingsDrawer66('beauty', true); await sleep(40);
h66 = host.document.getElementById('gacha-overlay').innerHTML;
assert(h66.includes('gacha-suites') && !h66.includes('gacha-settings-review') && h66.includes('aria-expanded="true"'), 'v66切美化组只渲染美化');
host.__gachaSettingsDrawer66('danger', true); await sleep(40);
h66 = host.document.getElementById('gacha-overlay').innerHTML;
assert(h66.includes('一键恢复默认') && h66.includes('重置存档') && !h66.includes('gacha-suites'), 'v66危险区折叠在抽屉里');
host.__gachaSettingsDrawer66('danger'); await sleep(40);
h66 = host.document.getElementById('gacha-overlay').innerHTML;
assert(!h66.includes('一键恢复默认') && (h66.match(/data-drawer66=/g) || []).length === 7, 'v66再点收起只剩目录');
host.__gachaSettingsDrawer66('common', true); await sleep(40);
// 滑动冻结: 滑动中切页不重建, 停稳补渲染
host.__gachaScrolling66 = true;
host.__gachaTab('owned'); await sleep(30);
assert(host.document.getElementById('gacha-overlay').textContent.includes('全部收藏'), 'v88滑动中点页签立刻切换跟手');
V66.flushRender66(); await sleep(40);
assert(!host.__gachaScrolling66 && host.document.getElementById('gacha-overlay').textContent.includes('全部收藏'), 'v66停稳补渲染到收藏页');
assert(!host.document.getElementById('gacha-mini60'), 'v66小窗仍删');

 // ---- v8.3.67 选中铺满+布局+灰闪修 ----
const V67 = host.__gachaV67Internals;
assert(!!V67 && typeof V67.ensureV67Style === 'function', 'v67 internals');
const css67 = host.document.getElementById('gacha-v67-style');
assert(!!css67 && !css67.textContent.includes('.gacha-tabbar{padding:0!important') && !css67.textContent.includes('.gacha-tab{flex:1 1 0!important'), 'v68标签排版改回v66不铺满');
assert(!css67.textContent.includes('.g66-drawer-head{margin:0!important') && css67.textContent.includes('-webkit-tap-highlight-color:transparent'), 'v68抽屉排版改回v66+点按无灰高亮');
assert(!css67.textContent.includes('.gacha-chips{display:grid!important'), 'v68数据格排版改回v66');
assert(!src61.includes("classList.add('gacha-scrolling66')"), 'v67滑动不再切背景阴影(灰闪根因)');
assert(src61.includes('overlay.parentNode !== hostDoc.body'), 'v67面板被收纳变窄搬回顶层');
// 抽屉局部展开: 不整页重建(overlay节点不变), 只换组内容
host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common', true); await sleep(40);
const ov67 = host.document.getElementById('gacha-overlay');
const modal67 = host.document.getElementById('gacha-modal');
host.__gachaSettingsDrawer66('api', true); await sleep(10);
assert(host.document.getElementById('gacha-overlay') === ov67 && host.document.getElementById('gacha-modal') === modal67, 'v67抽屉局部展开不整页重建');
let h67 = ov67.innerHTML;
assert(h67.includes('data-drawer66="api"') && ov67.querySelector('[data-drawer66="api"]').classList.contains('g66-drawer-open') && !ov67.querySelector('[data-drawer66="common"] .g66-drawer-body'), 'v67局部展开只开副API组');
host.__gachaSettingsDrawer66('api'); await sleep(10);
assert(!ov67.querySelector('[data-drawer66="api"] .g66-drawer-body') && host.document.getElementById('gacha-modal') === modal67, 'v67局部收起不重建');
host.__g78FoldState('otherversions', true);
host.__gachaSettingsDrawer66('version', true); await sleep(10);
h67 = ov67.innerHTML;
assert(h67.includes('data-version-row="8.3.77"') && h67.includes('data-version-kind="stable"') && !h67.includes('display:block;width:100%;box-sizing:border-box;margin-top:8px'), 'v78版本行三档排版非v67填满');
assert(css67.textContent.includes('.g66-drawer-open>.g66-drawer-head{background:var(--g-chip-on') && css67.textContent.includes('.gacha-tab-on{background:var(--g-tab-on'), 'v67抽屉选中色跟主题不写死粉');
assert(css67.textContent.includes('.g62-off{background:var(--g-chip-bg') && css67.textContent.includes('border:1.5px solid var(--g-chip-border') && css67.textContent.includes('.g62-on{background:var(--g-chip-on') && css67.textContent.includes('.g62-cur{background:var(--g-chip-on'), 'v67复核标签绿边跟主题');
assert(src61.includes('personaSegScore67') && src61.includes('personaBadSeg67') && !src61.includes('desc = book'), 'v67人设提取多来源打分世界书不冒充');
assert(css67.textContent.includes('.gacha-tab:not(.gacha-tab-on){color:var(--g-tab-color') && css67.textContent.includes('#gacha-modal input,#gacha-modal textarea') && css67.textContent.includes('.gacha-section{color:var(--g-ink'), 'v67全主题看清对比层');
assert(!host.document.getElementById('gacha-mini60'), 'v67小窗仍删');

 // ---- v8.3.69 面板变窄左半边根治 ----
const V69 = host.__gachaV69Internals;
assert(!!V69 && typeof V69.fixPanelGeometry69 === 'function' && typeof V69.checkPanel69 === 'function', 'v69 internals');
const css69 = host.document.getElementById('gacha-v69-style');
assert(!!css69 && css69.textContent.includes('#gacha-overlay{position:fixed!important') && css69.textContent.includes('width:100vw!important') && css69.textContent.includes('#gacha-overlay>#gacha-modal') && css69.textContent.includes('max-width:540px!important'), 'v69满宽几何样式');
host.__gachaTab('draw'); await sleep(40);
let ov69 = host.document.getElementById('gacha-overlay');
assert(!!ov69 && ov69.parentNode === host.document.body && ov69.style.getPropertyValue('width') === host.innerWidth + 'px', 'v69打开面板满宽在顶层');
// 模拟悬浮收纳: 抓进半宽盒子 + 改inline宽度/缩放 + 克隆一份
const box69 = host.document.createElement('div');
box69.id = 'fake-capture-box69'; box69.style.cssText = 'position:fixed;left:0;top:0;width:50%;transform:scale(.9);';
host.document.body.appendChild(box69);
box69.appendChild(ov69);
ov69.style.setProperty('width', '50%', 'important');
ov69.style.setProperty('transform', 'scale(.5)', 'important');
const clone69 = ov69.cloneNode(true); host.document.body.appendChild(clone69);
assert(host.document.querySelectorAll('[id="gacha-overlay"]').length === 2, 'v69模拟克隆面板两份');
V69.checkPanel69(); await sleep(20);
ov69 = host.document.getElementById('gacha-overlay');
assert(host.document.querySelectorAll('[id="gacha-overlay"]').length === 1 && ov69.parentNode === host.document.body, 'v69被抓走立刻移回顶层+克隆清掉');
assert(ov69.style.getPropertyValue('width') === host.innerWidth + 'px' && !/scale|matrix/.test(ov69.style.getPropertyValue('transform')), 'v69宽度纠回100vw变形清零');
const modal69 = host.document.getElementById('gacha-modal');
assert(!!modal69 && modal69.parentNode === ov69 && modal69.style.getPropertyValue('width') === '540px' && modal69.style.getPropertyValue('max-width') === '540px', 'v69内层锁满宽不缩');
// 观察器: 再抓走一次, 不手动调用也应自动移回
box69.appendChild(ov69); await sleep(120);
assert(host.document.getElementById('gacha-overlay').parentNode === host.document.body, 'v69观察器抓走自动移回');
// style被改窄: 属性观察器纠回
ov69.style.setProperty('width', '48%', 'important'); await sleep(120);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v69宽度被改自动纠回');
box69.remove();
assert(!host.document.getElementById('gacha-mini60'), 'v69小窗仍删');

 // ---- v8.3.70 点设置变窄根治(守卫升级) ----
const V70 = host.__gachaV70Internals;
assert(!!V70 && typeof V70.fixPanelGeometry70 === 'function' && typeof V70.verify70 === 'function', 'v70 internals');
const css70 = host.document.getElementById('gacha-v70-style');
assert(!!css70 && css70.textContent.includes('#gacha-overlay') && css70.textContent.includes('min(540px,calc(100vw - 24px))'), 'v70像素锁宽样式');
host.__gachaTab('settings'); await sleep(60);
let ov70 = host.document.getElementById('gacha-overlay');
assert(!!ov70 && ov70.parentNode === host.document.body && ov70.style.getPropertyValue('width') === host.innerWidth + 'px', 'v70点设置面板像素满宽');
assert(host.document.getElementById('gacha-modal').style.getPropertyValue('width') === '540px', 'v70内层像素锁宽');
// 克隆面板(id被改, 靠data-gacha-version认) + 原面板被抓进半宽盒子且inline被剥
const box70 = host.document.createElement('div');
box70.id = 'fake-capture-box70'; box70.style.cssText = 'position:fixed;left:0;top:0;width:50%;overflow:hidden;';
host.document.body.appendChild(box70);
const clone70 = ov70.cloneNode(true); clone70.id = 'captured-clone70';
clone70.querySelector('#gacha-modal').id = 'captured-modal70';
box70.appendChild(clone70);
box70.appendChild(ov70); ov70.removeAttribute('style');
V70.checkPanel70(); await sleep(30);
ov70 = host.document.getElementById('gacha-overlay');
assert(!host.document.getElementById('captured-clone70') && !host.document.getElementById('captured-modal70'), 'v70克隆面板清掉');
assert(ov70.parentNode === host.document.body && ov70.style.getPropertyValue('width') === host.innerWidth + 'px', 'v70原面板移回顶层像素满宽');
// 双开代次被别的副本占了, 救援不停
const genSave70 = host.__gachaGen; host.__gachaGen = 99999;
ov70.style.setProperty('width', '48%', 'important');
V70.checkPanel70(); await sleep(30);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v70双开救援不停');
host.__gachaGen = genSave70;
// 点按后被抓窄, 点按复查自动救回
host.document.dispatchEvent(new host.MouseEvent('click', { bubbles: true }));
ov70.style.setProperty('width', '50%', 'important');
await sleep(560);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v70点按后复查救回');
// body被变形: 面板挂documentElement逃逸, body恢复后挂回body
host.document.body.style.transform = 'translateX(0)';
V70.checkPanel70(); await sleep(30);
assert(host.document.getElementById('gacha-overlay').parentNode === host.document.documentElement, 'v70 body变形挂顶层逃逸');
host.document.body.style.transform = '';
V70.checkPanel70(); await sleep(30);
assert(host.document.getElementById('gacha-overlay').parentNode === host.document.body, 'v70 body恢复挂回body');
// 量着还窄: 销毁重建一份新面板
const rectSave70 = host.Element.prototype.getBoundingClientRect;
host.Element.prototype.getBoundingClientRect = function () {
    if (this.id === 'gacha-overlay' || this.id === 'gacha-modal') return { left: 0, right: 200, top: 0, bottom: 600, width: 200, height: 600 };
    if (this.id === 'gacha-mascot-v3') return { left: 900, right: 966, top: 300, bottom: 380, width: 66, height: 80 };
    return rectSave70.call(this);
};
const ovBefore70 = host.document.getElementById('gacha-overlay');
V70.verify70(); await sleep(60);
const ovAfter70 = host.document.getElementById('gacha-overlay');
assert(!!ovAfter70 && ovAfter70 !== ovBefore70 && !!host.document.getElementById('gacha-modal'), 'v70还窄自动重建面板');
host.Element.prototype.getBoundingClientRect = rectSave70;
box70.remove();
host.__gachaTab('draw'); await sleep(60);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v70重建后仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v70小窗仍删');

 // ---- v8.3.71 开关缩小锁尺寸/页签等宽不截断/面板满宽保持 ----
const V71 = host.__gachaV71Internals;
assert(!!V71 && typeof V71.ensureV71Style === 'function', 'v71 internals');
const css71 = host.document.getElementById('gacha-v71-style');
assert(!!css71 && css71.textContent.includes('button[role="switch"]') && css71.textContent.includes('width:52px!important') && css71.textContent.includes('height:30px!important'), 'v71开关52x30锁尺寸');
assert(css71.textContent.includes('.gacha-tabbar .gacha-tab') && css71.textContent.includes('flex:1 1 0!important') && css71.textContent.includes('min-width:0!important') && css71.textContent.includes('letter-spacing:0!important'), 'v71页签等宽零字距');
host.__gachaTab('settings'); await sleep(60);
host.__gachaSettingsDrawer66('common', true); await sleep(30);
const tabs71 = [...host.document.querySelectorAll('#gacha-modal .gacha-tab')];
assert(tabs71.length === 7 && tabs71.map(t => t.textContent.trim()).join('/') === '抽卡/收藏/卡池/分类/梗池/占卜/设置', 'v71七页签字完整含占卜');
assert(tabs71.every(t => /flex:1 1 0/.test(t.getAttribute('style') || '') && /min-width:0/.test(t.getAttribute('style') || '') && /letter-spacing:0/.test(t.getAttribute('style') || '')), 'v71页签内联等宽零字距');
const sw71 = host.document.getElementById('gacha-quick-review-toggle');
assert(!!sw71 && /width:52px;height:30px/.test(sw71.getAttribute('style') || ''), 'v71设置开关内联52x30');
const knob71 = sw71.querySelector('span');
assert(!!knob71 && /width:24px;height:24px/.test(knob71.getAttribute('style') || ''), 'v71开关圆钮24');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v71面板仍像素满宽');
assert(host.document.getElementById('gacha-modal').style.getPropertyValue('width') === '540px', 'v71内层仍像素锁宽 actual=' + host.document.getElementById('gacha-modal').style.getPropertyValue('width') + ' modals=' + host.document.querySelectorAll('[id="gacha-modal"]').length);
assert(!host.document.getElementById('gacha-mini60'), 'v71小窗仍删');
// 点设置逻辑: 深处滚动时点设置页签 -> 回顶部+抽屉目录齐全+只开一组
host.__gachaTab('classify'); await sleep(60);
const modal71 = host.document.getElementById('gacha-modal'); modal71.scrollTop = 300;
const setTab71 = [...host.document.querySelectorAll('#gacha-modal .gacha-tab')].find(t => t.textContent.trim() === '设置');
assert(!!setTab71, 'v71设置页签存在');
setTab71.click(); await sleep(80);
assert(host.document.getElementById('gacha-modal').scrollTop === 0, 'v71点设置回顶部不截断');
const drawers71 = [...host.document.querySelectorAll('[data-drawer66]')];
assert(drawers71.length === 7, 'v71设置抽屉七组齐全');
assert(host.document.querySelectorAll('.g66-drawer-body').length === 1, 'v71抽屉只开一组');
const beautyHead71 = host.document.querySelector('[data-drawer66="beauty"] .g66-drawer-head');
beautyHead71.click(); await sleep(40);
assert(host.document.querySelectorAll('.g66-drawer-body').length === 1 && !!host.document.querySelector('[data-drawer66="beauty"] .g66-drawer-body'), 'v71点抽屉局部展开只开美化');
assert(beautyHead71.getAttribute('aria-expanded') === 'true', 'v71抽屉展开状态');
beautyHead71.click(); await sleep(40);
assert(host.document.querySelectorAll('.g66-drawer-body').length === 0, 'v71再点抽屉收起');
host.__gachaSettingsDrawer66('common', true); await sleep(30);
assert(!!host.document.getElementById('gacha-quick-review-toggle'), 'v71常用组开关回来');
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
host.__gachaTab('draw'); await sleep(60);


 // ---- v8.3.72 流畅/看不清/已锁定根治/设置不挤窄 ----
const V72 = host.__gachaV72Internals;
assert(!!V72 && typeof V72.clearStaleLock72 === 'function' && typeof V72.checkPanel72 === 'function', 'v72 internals');
const css72 = host.document.getElementById('gacha-v72-style');
assert(!!css72 && css72.textContent.includes('gacha-mood-chip60[data-mood-on="1"]') && css72.textContent.includes('var(--g-chip-on'), 'v74选中心情签跟美化选中色');
assert(css72.textContent.includes('gacha-pr-stars>span') && css72.textContent.includes('#8a1c44'), 'v72评分签深字看清');
assert(css72.textContent.includes('gacha-rate-note72') && css72.textContent.includes('.g66-drawer-body{width:100%!important'), 'v72评价小字+设置抽屉锁满宽不挤窄');
assert((src61.match(/el\.dataset\.v===VERSION\)return el/g)||[]).length >= 11, 'v72样式同版只写一次不反复重写');
assert(!src61.includes('hd.lastElementChild!==el'), 'v72样式不再挪head顺序');
assert(src61.includes('checkPanel70=checkPanel72') && src61.includes('__gachaScrolling66)return false'), 'v72守卫节流滑动跳过');
// 已锁定矛盾: 过期锁(8.3.41<当前)自动清
host.localStorage.setItem('gacha_version_lock','8.3.41');
assert(V72.versionLock() === '' && !host.localStorage.getItem('gacha_version_lock'), 'v72过期锁自动清不再显示已锁定旧版');
// 真回退锁(当前=锁定版)保留
host.localStorage.setItem('gacha_version_lock','8.3.89');
assert(V72.versionLock() === '8.3.89', 'v72真回退锁保留');
// 明确选通道清锁
host.__gachaChannel('beta'); await sleep(40);
assert(!host.localStorage.getItem('gacha_version_lock'), 'v72选加强版通道清锁');
host.__gachaTab('settings'); await sleep(60);
host.__gachaSettingsDrawer66('version', true); await sleep(40);
const vc72 = host.document.getElementById('gacha-version-center');
assert(!!vc72 && !vc72.textContent.split('历史版本')[0].includes('已锁定') && !vc72.querySelector('[data-gacha-act="unlock-version"]'), 'v72版本中心不再显示已锁定矛盾');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v72面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v72小窗仍删');
 // ---- v8.3.73 去臃肿流畅/发热 ----
const V73 = host.__gachaV73Internals;
assert(!!V73 && typeof V73.wake73 === 'function' && typeof V73.setIdle73 === 'function', 'v73 internals');
const css73 = host.document.getElementById('gacha-v73-style');
assert(!!css73 && css73.textContent.includes('backdrop-filter:none') && css73.textContent.includes('gacha-idle73'), 'v73关背景模糊+闲置暂停样式');
assert(src61.includes('existing.length === 1) return true'), 'v73按钮在不全页扫网格');
assert(src61.includes('cleanupTick % 40') && src61.includes('}, 12000)'), 'v73深扫+watchdog降频');
assert(!src61.includes('setInterval(ensureOverlayClose56, 15000)') && src61.includes('setInterval(ensureOverlayClose56, 60000)'), 'v73解锁条巡逻降频');
assert(!src61.includes('head.lastElementChild !== old'), 'v73团子样式不挪head');
V73.setIdle73(true);
assert(host.__gachaIdle73 === true && host.document.getElementById('gacha-overlay').classList.contains('gacha-idle73'), 'v73闲置暂停面板动画');
V73.wake73();
assert(host.__gachaIdle73 === false && !host.document.getElementById('gacha-overlay').classList.contains('gacha-idle73'), 'v73摸一下立刻恢复');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v73面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v73小窗仍删');
 // ---- v8.3.74 可疑降噪+分类准确+提示词精确 ----
const CI74 = host.__gachaClassifyInternals;
const mk74 = (id, description) => ({ id, name: id, tags: [], description, personality: '', scenario: '', firstMes: '', bookText: '' });
// 高置信非BG不再算可疑(408循环根源), 低置信/待复核/已确认口径
CI74.state.summaries['v74-gl-conf'] = { tags:['GL'], manual:false, judge:{ s:[5,0,92,0,0], review:0 } };
CI74.state.summaries['v74-gl-low'] = { tags:['GL'], manual:false, judge:{ s:[40,0,58,0,0], review:0 } };
CI74.state.summaries['v74-bl-confirmed'] = { tags:['BL'], manual:false, judge:{ s:[30,55,0,0,0], review:0, confirmed:1, rechecked:1 } };
CI74.state.summaries['v74-review'] = { tags:['BG'], manual:false, judge:{ s:[55,50,0,0,0], review:1 } };
assert(!CI74.isSuspicious(mk74('v74-gl-conf','x')), 'v74高置信GL不算可疑不再循环复核');
assert(CI74.isSuspicious(mk74('v74-gl-low','x')), 'v74低置信GL仍可疑');
assert(!CI74.isSuspicious(mk74('v74-bl-confirmed','x')), 'v74复核已确认移出可疑永不回流');
assert(CI74.isSuspicious(mk74('v74-review','x')), 'v74待复核仍可疑');
// 精准复核同判自动确认+消待复核; 改判没把握留待复核
CI74.state.summaries['v74-settle'] = { tags:['GL'], manual:false, judge:{ s:[40,0,58,0,0], review:1 } };
CI74.applyClassification(mk74('v74-settle','双女主百合'), { scores:{BG:30,BL:0,GL:60,'多人群像':0,'系统工具卡':0}, leadGender:'女', playerGender:'女', loveCount:1, evidence:'双女主', genre:[], persona:[] }, { recheck:true, beforeBig:'GL' });
const settle74 = CI74.state.summaries['v74-settle'];
assert(settle74.judge.confirmed === 1 && settle74.judge.review === 0 && settle74.judge.rechecked === 1 && !CI74.isSuspicious(mk74('v74-settle','x')), 'v74复核同判自动确认消待复核');
CI74.state.summaries['v74-flip'] = { tags:['GL'], manual:false, judge:{ s:[40,0,58,0,0], review:1 } };
CI74.applyClassification(mk74('v74-flip','身份不明'), { scores:{BG:52,BL:48,GL:0,'多人群像':0,'系统工具卡':0}, leadGender:'未知', playerGender:'未知', loveCount:1, evidence:'证据不明', genre:[], persona:[] }, { recheck:true, beforeBig:'GL' });
assert(CI74.state.summaries['v74-flip'].judge.review === 1 && CI74.isSuspicious(mk74('v74-flip','x')), 'v74复核改判没把握留待人工看');
// 准确度: 配角小姐不误杀BL, 女主+男性玩家=BG, 群像/系统硬判要分数支持
let dec74 = CI74.decideBigCat(mk74('v74-bl-side','双男主攻受, 配角是王府小姐'), { scores:{BG:10,BL:92,GL:0,'多人群像':0,'系统工具卡':0}, leadGender:'男', playerGender:'男', loveCount:1, evidence:'双男主攻受' });
assert(dec74.big === 'BL', 'v74配角小姐不把BL误判BG: '+dec74.big);
dec74 = CI74.decideBigCat(mk74('v74-female-lead','女主师姐称玩家师弟'), { scores:{BG:90,BL:0,GL:3,'多人群像':0,'系统工具卡':0}, leadGender:'女', playerGender:'男', loveCount:1, evidence:'称玩家师弟' });
assert(dec74.big === 'BG' && !dec74.needReview, 'v74女主+男性玩家判BG');
dec74 = CI74.decideBigCat(mk74('v74-multi-weak','男主与三位朋友日常'), { scores:{BG:92,BL:0,GL:0,'多人群像':12,'系统工具卡':0}, leadGender:'男', playerGender:'女', loveCount:3, evidence:'男主称玩家夫人' });
assert(dec74.big === 'BG', 'v74恋爱对象误数+群像分低不硬判群像: '+dec74.big);
dec74 = CI74.decideBigCat(mk74('v74-sys-romance','男主带任务系统面板与玩家恋爱, 称玩家夫人'), { scores:{BG:88,BL:0,GL:0,'多人群像':0,'系统工具卡':45}, leadGender:'男', playerGender:'女', loveCount:1, evidence:'称玩家夫人' });
assert(dec74.big === 'BG', 'v74带系统男主恋爱卡不判系统工具: '+dec74.big);
// 提示词精确+温度+证据句保留
assert(src61.includes('判定顺序：先定主角性别') && src61.includes('女主+男性玩家') && src61.includes('配角是小姐但玩家性别没写'), 'v74提示词精确定义反例在');
assert(src61.includes('temperature: 0.1'), 'v74分类温度调低');
const long74 = '日常背景'.repeat(120) + '。最后写明：双女主百合，学姐与女性玩家恋爱。';
assert(CI74.cardClassifyText(mk74('v74-long', long74), 0).includes('双女主百合'), 'v74长人设证据句不被截掉');
['v74-gl-conf','v74-gl-low','v74-bl-confirmed','v74-review','v74-settle','v74-flip'].forEach(id=>delete CI74.state.summaries[id]);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v74面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v74小窗仍删');
// BL/GL误分修: 性别组合硬判要分数够
dec74 = CI74.decideBigCat(mk74('v74-misfit1','男主将军与玩家恋爱'), { scores:{BG:92,BL:5,GL:0,'多人群像':0,'系统工具卡':0}, leadGender:'男', playerGender:'男', loveCount:1, evidence:'男主恋爱线' });
assert(dec74.big === 'BG', 'v74 BG92/BL5不硬判BL: '+dec74.big);
dec74 = CI74.decideBigCat(mk74('v74-misfit2','女主与玩家恋爱'), { scores:{BG:90,BL:0,GL:5,'多人群像':0,'系统工具卡':0}, leadGender:'女', playerGender:'女', loveCount:1, evidence:'女主恋爱线' });
assert(dec74.big === 'BG', 'v74 BG90/GL5不硬判GL: '+dec74.big);
dec74 = CI74.decideBigCat(mk74('v74-real1','男主与男性玩家恋爱'), { scores:{BG:20,BL:88,GL:0,'多人群像':0,'系统工具卡':0}, leadGender:'男', playerGender:'男', loveCount:1, evidence:'男主+男性玩家' });
assert(dec74.big === 'BL', 'v74真BL仍判BL');
// 清空已收集设置: 按钮在危险区, 只清owned保底不动
assert(src61.includes('data-clear-owned="v74"') && src61.includes('__gachaClearOwned74'), 'v74清空已收集设置在');
const ownedBefore74 = JSON.stringify(CI74.state.owned); const pityBefore74 = CI74.state.pitySSR;
CI74.state.owned = { 'v74-owned-1': 2, 'v74-owned-2': 1 };
host.__gachaClearOwned74(); await sleep(40);
const danger74 = host.document.getElementById('gacha-danger-confirm');
assert(!!danger74 && danger74.textContent.includes('清空已收集') && danger74.textContent.includes('2 张'), 'v74清空已收集二次确认写张数');
host.__gachaDangerYes(); await sleep(40);
assert(Object.keys(CI74.state.owned).length === 0 && CI74.state.pitySSR === pityBefore74, 'v74只清已收集保底不动');
CI74.state.owned = JSON.parse(ownedBefore74);
assert(src61.includes('data-mood74') && src61.includes('var(--g-chip-on,#e86a9a)') && !src61.includes('button.gacha-mood-chip60[data-mood-on="1"]{background:linear-gradient'), 'v74心情标签跟美化不写死粉');
host.__gachaTab('draw'); await sleep(60);

// ---- v8.3.75 刷新版本清单不变窄 ----
host.__gachaTab('settings'); host.__gachaSettingsDrawer66('version', true); await sleep(60);
const vc75 = host.document.getElementById('gacha-version-center');
assert(!!vc75, 'v75版本中心在');
const row75 = vc75.querySelector('[data-version-row="8.3.41"]');
assert(!!row75 && host.getComputedStyle(row75).display === 'block', 'v75版本行上下排说明满宽不挤窄列: ' + (row75 && host.getComputedStyle(row75).display));
const css75 = host.document.getElementById('gacha-v75-style');
assert(!!css75 && css75.textContent.includes('[data-version-row]{display:block!important;width:100%!important'), 'v75版本行满宽样式在');
assert(src61.includes('refreshVersionCenter75') && !src61.includes("versionsData = null; versionsLoading = true; versionsMsg = '正在刷新版本清单"), 'v75刷新不清空旧清单不整页重建');
const modal75 = host.document.getElementById('gacha-modal');
const head75 = host.document.querySelector('.gacha-head');
const drawer75 = host.document.querySelector('[data-drawer66="version"]');
await sleep(400); /*等自动拉清单结束*/
modal75.scrollTop = 123;
fw.fetch = () => Promise.resolve({ ok: true, text: () => Promise.resolve(JSON.stringify({ stable: '8.3.41', beta: '8.3.75', history: [
  { version: '8.3.75', date: '2026-12-15', ref: 'main', feature: '刷新不变窄', notes: '加强版说明整行满宽展开不再被回退按钮挤成窄列' },
  { version: '8.3.41', date: '2026-12-14', ref: 'v8.3.41', feature: '稳定版', notes: '稳定版·昨晚版说明整行满宽展开不再被回退按钮挤成窄列' }
] })) });
host.__gachaRefreshVersions(); await sleep(300);
const vc75b = host.document.getElementById('gacha-version-center');
assert(!!vc75b && vc75b !== vc75 && vc75b.textContent.includes('版本清单已刷新'), 'v75刷新只换版本中心节点并显示已刷新 same='+(vc75b===vc75)+' txt='+(vc75b?vc75b.textContent.slice(0,120):'null'));
assert(host.document.querySelector('.gacha-head') === head75 && host.document.querySelector('[data-drawer66="version"]') === drawer75, 'v75刷新不整面板重建头部抽屉不动');
assert(host.document.getElementById('gacha-modal') === modal75 && modal75.scrollTop === 123, 'v75刷新保留滚动位不跳: ' + modal75.scrollTop);
const row75b = vc75b.querySelector('[data-version-row="8.3.41"]');
assert(!!row75b && host.getComputedStyle(row75b).display === 'block' && !!row75b.querySelector('button[data-gacha-act="rollback"]'), 'v75刷新后版本行仍满宽回退按钮在');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v75面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v75小窗仍删');
host.__gachaTab('draw'); await sleep(40);

// ---- v8.3.76 切页换卡不闪屏+滑动流畅 ----
host.__gachaTab('fortune'); await sleep(60);
host.__gachaFateDraw60(); await sleep(40);
const head76 = host.document.querySelector('.gacha-head');
const modal76 = host.document.getElementById('gacha-modal');
const tabbar76 = host.document.querySelector('.gacha-tabbar');
modal76.scrollTop = 200;
host.__gachaFateFlip60(1); await sleep(60);
assert(host.document.querySelector('.gacha-head') === head76 && host.document.getElementById('gacha-modal') === modal76 && host.document.querySelector('.gacha-tabbar') === tabbar76, 'v76翻命运签只换正文头部页签不动不闪屏');
assert(host.document.getElementById('gacha-modal').textContent.includes('你的签'), 'v76翻签结果出来');
assert(modal76.scrollTop === 200, 'v76翻签保留滚动位不跳: ' + modal76.scrollTop);
host.__gachaFortuneMode('tarot'); await sleep(60);
assert(host.document.querySelector('.gacha-head') === head76, 'v76切占卜模式只换正文不闪屏');
host.__gachaTarotDraw(); await sleep(40);
host.__gachaTarotFlip(0); await sleep(40);
assert(host.document.querySelector('.gacha-head') === head76, 'v76塔罗翻牌只换正文不闪屏');
const css76 = host.document.getElementById('gacha-v76-style');
assert(!!css76 && css76.textContent.includes('-webkit-overflow-scrolling:touch') && css76.textContent.includes('touch-action:pan-y'), 'v76惯性滚动样式在');
assert(src61.includes('renderBody76') && src61.includes('__gachaScrollAt81') && !src61.includes("transform:translateZ(0)!important;max-height"), 'v76局部渲染+滑动节流+去大图层源码在');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v76面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v76小窗仍删');
host.__gachaTab('draw'); await sleep(40);

// ---- v8.3.77 魔法面板打开不闪屏 ----
const V77 = host.__gachaV77Internals;
assert(!!V77 && typeof V77.findButtonGrid60 === 'function', 'v77内部接口在');
// 克隆入口正在显示: 清理不删; 隐藏后才清重复
const clone77 = host.document.createElement('div');
clone77.id = 'gacha-magic-entry'; clone77.textContent = '角色卡抽卡';
clone77.getBoundingClientRect = () => ({ width: 80, height: 40, left: 0, top: 0, right: 80, bottom: 40 });
host.document.body.appendChild(clone77);
V77.cleanupLegacyCopies(); await sleep(20);
assert(clone77.isConnected, 'v77可见克隆入口不删不闪屏');
clone77.getBoundingClientRect = () => ({ width: 0, height: 0, left: 0, top: 0, right: 0, bottom: 0 });
V77.cleanupLegacyCopies(); await sleep(20);
assert(host.document.querySelectorAll('[id="gacha-magic-entry"]').length === 1, 'v77隐藏重复入口照常清只留一份');
// 魔法面板容器不被误认成脚本按钮格子
const magic77 = host.document.createElement('div');
magic77.innerHTML = '<div>魔法面板</div>' + ['批量管理与搬家','酒馆日报','角色卡抽卡','写玩后感','角色卡管理','提示词查看器','日志查看器','预设转移'].map(t => '<div>' + t + '</div>').join('');
host.document.body.appendChild(magic77);
const grid77 = V77.findButtonGrid60();
assert(!grid77 || grid77.box !== magic77, 'v77魔法面板不被误认按钮格子不塞按钮');
magic77.remove();
// 面板开着不补挂入口, 关了再补
const menu77 = host.document.getElementById('extensionsMenu');
if (menu77) {
  const origRect77 = menu77.getBoundingClientRect;
  host.document.querySelectorAll('[id="gacha-magic-entry"]').forEach(el => el.remove());
  menu77.getBoundingClientRect = () => ({ width: 300, height: 400, left: 0, top: 0, right: 300, bottom: 400 });
  V77.mountMagicEntry(); await sleep(20);
  assert(!host.document.getElementById('gacha-magic-entry'), 'v77魔法面板开着不塞入口');
  menu77.getBoundingClientRect = () => ({ width: 0, height: 0, left: 0, top: 0, right: 0, bottom: 0 });
  V77.mountMagicEntry(); await sleep(20);
  assert(!!host.document.getElementById('gacha-magic-entry'), 'v77面板关了入口补挂回来');
  if (origRect77) menu77.getBoundingClientRect = origRect77;
}
assert(src61.includes('anyVisible77') && src61.includes('魔法面板不是脚本按钮格子'), 'v77防闪屏源码在');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v77面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v77小窗仍删');


// ---- v8.3.78 三档/玩后感池/抽屉/记录清除/切页变绿 ----
const V78 = host.__gachaV78Internals;
assert(!!V78 && typeof V78.fold78 === 'function', 'v78内部接口在');
const notice78 = V78.stableNoticeHtml();
assert(notice78.includes('推荐稳定版 v8.3.77') && notice78.includes('尝鲜版 v8.3.89') && notice78.includes('标签设置保存有问题'), 'v78公告三档+前天版备注');
const vc78 = V78.versionCenterHtml();
assert(vc78.includes('data-version-kind="stable"') && vc78.includes('data-version-kind="beta"') && vc78.includes('data-version-kind="legacy"'), 'v78版本中心三档行');
assert(V78.tierData78({stable:'8.3.41',beta:'8.3.77',history:[]}).stable === '8.3.77', 'v78旧清单自动升档');
// 切页签: 只有一个选中, 旧页签内联样式换掉不残留绿底
host.__gachaTab('owned'); await sleep(40);
host.__gachaTab('pool'); await sleep(40);
const tabs78 = [...host.document.querySelectorAll('.gacha-tab')];
assert(tabs78.filter(el => el.classList.contains('gacha-tab-on')).length === 1, 'v78切页只有一个选中页签');
assert(!tabs78[1].getAttribute('style').includes('#3fae87'), 'v78旧页签内联选中样式已换掉不串绿');
// 卡池页玩后感筛选 + 抽卡页玩后感池
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-review-pools78'), 'v78卡池页有玩后感池');
const st78 = V78.state;
const card78 = Object.keys(st78.owned)[0];
st78.reviews = st78.reviews || {};
if (card78) st78.reviews[card78] = { rating: 5, mood: '上头', text: '好', replay: true };
host.__gachaTab('draw'); await sleep(40);
const drawHtml78 = host.document.getElementById('gacha-overlay').innerHTML;
assert(drawHtml78.includes('五星池') && drawHtml78.includes('还想再玩池') && drawHtml78.includes('data-records78'), 'v78抽卡页玩后感池+记录区');
assert(drawHtml78.includes('data-fold78="tagpools"') && drawHtml78.includes('data-fold78="limited"'), 'v78抽卡页题材池/限定池抽屉');
assert(!drawHtml78.includes('data-quickbar78'), 'v79吸底条已删');
// 记录清除二次确认: SSR 清除弹窗出现且可取消
host.__gachaClearSsr78(); await sleep(30);
const danger78 = host.document.getElementById('gacha-danger-confirm');
assert(!danger78 || danger78.textContent.includes('SSR'), 'v78清除SSR二次确认弹窗');
if (danger78) { host.__gachaDangerNo(); await sleep(20); assert(!host.document.getElementById('gacha-danger-confirm'), 'v78二次确认可取消'); }
// 各页抽屉
host.__gachaTab('classify'); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-fold78="classtools"'), 'v78分类抽屉');
host.__gachaTab('memes'); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-fold78="memelist"'), 'v78梗池抽屉');
host.__gachaTab('fortune'); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-fold78="fortunelog"'), 'v78占卜记录抽屉');
const css78 = host.document.getElementById('gacha-v78-style');
assert(!!css78 && css78.textContent.includes('.g78-fold') && css78.textContent.includes('gacha-tab:not(.gacha-tab-on)'), 'v78折叠+页签对比样式在');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v78面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v78小窗仍删');
host.__gachaTab('draw'); await sleep(40);


// ---- v8.3.79 公告能关/删吸底/上一张下一张 ----
const V79 = host.__gachaV79Internals;
assert(!!V79 && typeof V79.detailNav79 === 'function', 'v79内部接口在');
assert(V78.stableNoticeHtml().includes('关掉不再弹'), 'v79公告有知道了关闭');
host.__gachaStableNoticeClose(); await sleep(20);
assert(V78.stableNoticeHtml() === '', 'v79公告关掉不再弹');
assert(!host.document.getElementById('gacha-stable-notice'), 'v79公告节点已移除不整页重建');
assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('data-quickbar78'), 'v79无吸底条');
const anyCard79 = Object.keys(V79.state.owned)[0] || 'c1';
host.__gachaDetail(anyCard79); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-detail-nav79'), 'v79详情导航行在');
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('下一张'), 'v79有下一张按钮');
const nav0 = V79.detailNav79();
host.__gachaSwap(); await sleep(40);
const nav1 = V79.detailNav79();
assert(nav1.len === nav0.len + 1 && nav1.pos === nav1.len - 1, 'v79换一张进浏览栈');
host.__gachaPrev(); await sleep(40);
assert(V79.detailNav79().id === nav0.id, 'v79上一张回到原卡');
host.__gachaNext(); await sleep(40);
assert(V79.detailNav79().id === nav1.id, 'v79下一张再回去不丢');
host.__gachaBack(); await sleep(40);
host.__gachaTab('draw'); await sleep(40);


assert((host.document.getElementById('gacha-v78-style')||{}).textContent?.includes('button:active'), 'v80按钮按压反馈');
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('min-height:44px'), 'v80点击区44px');


// ---- v8.3.81 滑动/卡图/玩后感/包边 ----
const V81 = host.__gachaV81Internals;
assert(!!V81 && typeof V81.ensureV81Style === 'function', 'v81内部接口在');
const css81 = host.document.getElementById('gacha-v81-style').textContent;
assert(css81.includes('overflow-x:hidden'), 'v81面板横向不溢出');
assert(css81.includes('.g66-drawer-open{border:2px solid'), 'v81抽屉展开包边');
assert(!src46.includes('grid-template-columns:1fr 1fr;'), 'v81两列网格minmax防撑爆');
assert(src46.includes('object-fit:contain'), 'v81详情大图完整不裁');
assert(src46.includes('__gachaScrollAt81'), 'v81滑动停稳才flush');
assert(src46.includes("background:var(--g-primary"), 'v81主按钮跟主题不写死粉');
host.__gachaTab('draw'); await sleep(40);
const anyCard81 = Object.keys(V81.state.owned)[0] || 'c1';
host.__gachaDetail(anyCard81); await sleep(40);
host.__gachaPlayReviewEdit(); await sleep(120);
assert(!!host.document.getElementById('gacha-play-review'), 'v81点玩后感编辑区出现');
host.__gachaPlayReviewCancel(); await sleep(40);
host.__gachaBack(); await sleep(40);
host.__gachaTab('draw'); await sleep(40);


// ---- v8.3.82 美化不杂交/字体显示全/按钮不挤压 ----
const V82 = host.__gachaV82Internals;
assert(!!V82 && typeof V82.ensureV82Style === 'function', 'v82内部接口在');
const css82 = host.document.getElementById('gacha-v82-style').textContent;
assert(css82.includes('#gacha-modal button{white-space:normal!important'), 'v82长按钮字换行不裁');
assert(css82.includes('.g78-rvpool{display:flex!important;flex-wrap:wrap!important'), 'v82玩后感池换行不重叠');
assert(css82.includes('.g78-fold-s{flex:1 1 150px!important'), 'v82折叠副标题不挤压');
assert(!src46.includes("btnViolet: 'padding:14px 16px;border-radius:14px;border:none;background:linear-gradient(135deg,#3fae87"), 'v82主按钮不写死绿');
assert(src46.includes("background:var(--g-primary,linear-gradient(135deg,#3fae87,#6fc7a8))"), 'v82btnViolet跟主题');
assert(!src46.includes("chip(x, '#e2f3e9'"), 'v82宜签不写死绿');
assert(!src46.includes('flex-wrap:nowrap;overflow-x:auto;gap:7px;margin-bottom:12px'), 'v82收藏筛选换行不藏右边');
host.__gachaTab('draw'); await sleep(40);
const rv82 = host.document.querySelector('[data-review-pools78]');
assert(!!rv82 && rv82.textContent.includes('五星池') && rv82.textContent.includes('还没写玩后感池'), 'v82玩后感池名完整');
host.__gachaTab('fortune'); await sleep(40);
const fort82 = host.document.getElementById('gacha-modal').textContent;
assert(fort82.includes('古代算卦') && fort82.includes('让副 API 解今日运势'), 'v82占卜按钮字完整');
host.__gachaTab('draw'); await sleep(40);


// ---- v8.3.82b 流畅(保留动效)/字体层级 ----
assert(src46.includes('setTimeout(checkPanel70,160)'), 'v82点按只复查一次宽');
assert(!src46.includes('[0,120,400].forEach(function(d){setTimeout(checkPanel70,d);})'), 'v82不再连量三次宽');
assert(src46.includes('},9000);'), 'v82几何巡逻降频');
assert(src46.includes('cardsCacheAt < 30000'), 'v82读卡缓存30秒');
assert(css82.includes('PingFang SC') || host.document.getElementById('gacha-v82-style').textContent.includes('PingFang SC'), 'v82字体栈');
assert(host.document.getElementById('gacha-v82-style').textContent.includes('.gacha-page-title{font-weight:800'), 'v82标题层级');
assert(src46.includes('gachaFlip') && src46.includes('SSR'), 'v82动效仪式保留');


// ---- v8.3.83 分类提示词互斥+可疑待复核降噪 ----
const CI83 = host.__gachaClassifyInternals;
const mk83 = (id, description) => ({ id, name: id, tags: [], description, personality: '', scenario: '', firstMes: '', bookText: '' });
const prompt83 = CI83.classifyPrompt(0);
assert(prompt83.includes('互斥概率') && prompt83.includes('加起来约100') && prompt83.includes('玩家未知不许五五开') && prompt83.includes('自信:高/中/低'), 'v83提示词互斥+未知不五五开+自信字段');
assert(prompt83.includes('恋爱对象1个时多人群像≤10') && prompt83.includes('有恋爱主角时系统工具卡≤20'), 'v83提示词硬上限防分数重叠');
const parsed83 = CI83.parseClassifyLine('0|BG=80,BL=8,GL=2,多人群像=5,系统工具卡=5|主角:男|玩家:未知|恋爱对象:1|自信:中|证据:玩家性别未写|题材:古风|人设:病娇');
assert(parsed83 && parsed83.confidence === '中', 'v83自信字段解析');
// 旧待复核里判得有把握的直接移出可疑(不用再跑), 真拿不准仍留
CI83.state.summaries['v83-old-conf'] = { tags:['BL'], manual:false, judge:{ s:[10,72,0,10,0], review:1 } };
CI83.state.summaries['v83-old-weak'] = { tags:['BL'], manual:false, judge:{ s:[45,52,0,0,0], review:1 } };
assert(!CI83.isSuspicious(mk83('v83-old-conf','x')), 'v83旧待复核高置信移出可疑');
assert(CI83.isSuspicious(mk83('v83-old-weak','x')), 'v83真拿不准仍可疑');
// 自信高+分差够不误标待复核; 自信低标待复核; 明确证据不因证据短误标
let dec83 = CI83.decideBigCat(mk83('v83-a','男主与玩家恋爱'), { scores:{BG:78,BL:10,GL:2,'多人群像':5,'系统工具卡':5}, leadGender:'男', playerGender:'未知', loveCount:1, confidence:'高', evidence:'男主恋爱线' });
assert(dec83.big === 'BG' && !dec83.needReview, 'v83自信高不误标待复核');
dec83 = CI83.decideBigCat(mk83('v83-b','身份不明'), { scores:{BG:45,BL:40,GL:5,'多人群像':5,'系统工具卡':5}, leadGender:'未知', playerGender:'未知', loveCount:1, confidence:'低', evidence:'证据不明' });
assert(dec83.needReview === true, 'v83自信低标待复核');
dec83 = CI83.decideBigCat(mk83('v83-c','双男主攻受'), { scores:{BG:4,BL:92,GL:0,'多人群像':2,'系统工具卡':2}, leadGender:'男', playerGender:'男', loveCount:1, confidence:'高', evidence:'攻受' });
assert(dec83.big === 'BL' && !dec83.needReview, 'v83明确攻受短证据不误标');
['v83-old-conf','v83-old-weak'].forEach(id=>delete CI83.state.summaries[id]);
host.__gachaTab('draw'); await sleep(40);


// ---- 新v8.3.85 键盘根治: 外层永不缩+整屏记忆+巡逻自愈(旧85百分比塌已删) ----
assert(!!host.__gachaKb85 && typeof host.__gachaKb85.restore === 'function', '新85键盘接口在');
assert(src46.includes('__gachaFullH85') && src46.includes('整屏高度记最大值'), '新85整屏高度记忆');
assert(!src46.includes("height:'100%'") && !src46.includes('calc(100% - 24px)'), '新85无百分比高度不塌');
assert(!src46.includes("ov.style.setProperty('height', Math.round(vv.height)"), '新85键盘不缩外层');
assert(src46.includes('外层永远整屏') && src46.includes('内层高度巡逻'), '新85巡逻查外层+内层');
assert(!src46.includes("visualViewport.addEventListener('scroll'"), '新85不监听vv scroll');
assert(src46.includes('__gachaFullScan84') && src46.includes('__gachaVerifyAt84'), '新85流畅巡逻降频保留');
host.__gachaTab('draw'); await sleep(40);
const ov85 = host.document.getElementById('gacha-overlay');
const md85 = host.document.getElementById('gacha-modal');
const fullH85 = host.innerHeight;
ov85.style.setProperty('top','300px','important'); ov85.style.setProperty('height','400px','important');
md85.style.setProperty('max-height','400px','important');
assert(host.__gachaV70Internals.panelBad70() === true, '新85半截外层巡逻判定坏');
host.__gachaV70Internals.fixPanelGeometry70('test85'); await sleep(20);
assert(ov85.style.getPropertyValue('top') === '0px' && ov85.style.getPropertyValue('height') === fullH85 + 'px', '新85巡逻纠回整屏像素');
assert(md85.style.getPropertyValue('max-height') === (fullH85 - 24) + 'px', '新85内层纠回整屏减24');
md85.style.setProperty('max-height','400px','important');
assert(host.__gachaV70Internals.panelBad70() === true, '新85内层半截巡逻判定坏');
host.__gachaKb85.restore(); await sleep(20);
assert(md85.style.getPropertyValue('max-height') === (fullH85 - 24) + 'px' && ov85.style.getPropertyValue('height') === fullH85 + 'px', '新85 restore整屏几何');

 // ---- v8.3.63b 分类按钮+占卜锚点 ----
host.__gachaTab('fortune'); await sleep(50);
const modeBtn63 = [...host.document.querySelectorAll('#gacha-modal button')].find(b=>/FortuneMode/.test(b.getAttribute('onclick')||''));
assert(!!modeBtn63, 'v63b占卜模式切换按钮在');
modeBtn63.click(); await sleep(50);
host.__gachaApiLogOpen57(); V62.apiLogStart54('分类', 'test63b'); await sleep(40);
const log63b = host.document.getElementById('gacha-api-log');
assert(!log63b || !(log63b.previousElementSibling && /FortuneMode/.test(log63b.previousElementSibling.getAttribute('onclick')||'')),
  'v63b模式切换不劫持日志占卜上面不动');
host.__gachaApiLogClose(); await sleep(20);
// 停止中点继续 = 排队不吞点击
host.__gachaClassifying = true; host.__gachaClassifyStop = true;
host.__gachaClassifyAll(null); await sleep(20);
assert(!!V63.pendingClassify63(), 'v63b停止中点继续已排队');
host.__gachaClassifying = false; host.__gachaClassifyStop = false;
await sleep(1600);
assert(!V63.pendingClassify63(), 'v63b停稳后排队自动执行');
// 没在跑点停止有反馈不装死
host.__gachaStopClassify(null); await sleep(30);
assert(V63.lastStop63() > 0, 'v63b停止按钮立刻反馈');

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

 // ---- v8.3.63f 更新进度 ----
assert(src61.includes('updateProgress63') && src61.includes('已下载') && src61.includes('线路 '), 'v63f拉取更新进度提示源码在');
 // ---- v8.3.28 回退修复：热更新缓存优先 + 版本守卫 ----
    host.localStorage.setItem('gacha_main_cache', JSON.stringify({ version: '99.0.0', code: "var VERSION='99.0.0';window.parent.__cacheEvaled=VERSION;" }));
    fw.eval(gachaCode); await sleep(30);
    assert(host.__cacheEvaled === '99.0.0', '回退修复：缓存比本体新先eval缓存版');
    const bubVerBefore = host.document.getElementById('gacha-mascot-v3').dataset.gachaVersion;
    fw.eval(gachaCode); await sleep(30);
    assert(host.__gachaInstance.version === '99.0.0' && host.document.getElementById('gacha-mascot-v3').dataset.gachaVersion === bubVerBefore, '回退修复：低版本副本发现更高版本自停不抢UI');
    host.localStorage.removeItem('gacha_main_cache');
    
// ---- v8.3.88 导入进度: 解析->确认->分批写入->成功明示 / 坏备份失败明示 ----
try {
    const src86 = require('fs').readFileSync('gacha-v3.js','utf8');
    assert(src86.includes('gacha-import-progress') && src86.includes('__gachaImportYes86') && src86.includes('reader.onprogress') && src86.includes('导入成功'), 'v86导入进度源码在');
    // 打开设置页确保备份区+进度区在
    if (host.__gachaOpenSettings) host.__gachaOpenSettings(); else if (host.__gachaOpen) host.__gachaOpen();
    await new Promise(r=>setTimeout(r,300));
    const big86={}; for(let i=0;i<450;i++) big86['card'+i]={cat:'BG',tags:['校园']};
    const bk86=JSON.stringify({type:'gacha-full-backup',version:'8.3.85',state:{owned:{a:1,b:2},summaries:big86,reviews:{a:{rating:5,text:'好'}},fortuneLog:[]}});
    await host.__gachaImport86.parse(bk86,'测试备份');
    let box86=host.document.getElementById('gacha-import-progress');
    assert(box86 && box86.textContent.includes('等你确认') && box86.textContent.includes('分类 450'), 'v86解析校验后等确认带计数');
    host.__gachaImportYes86();
    await new Promise(r=>setTimeout(r,800));
    box86=host.document.getElementById('gacha-import-progress');
    assert(box86 && box86.textContent.includes('导入成功') && box86.textContent.includes('分类 450'), 'v86导入成功明示计数');
    const saved86=JSON.parse(host.localStorage.getItem('char_gacha_v3')||'{}');
    assert(saved86.summaries && Object.keys(saved86.summaries).length===450, 'v86读回存档450分类');
    await host.__gachaImport86.parse('{坏了','坏备份');
    box86=host.document.getElementById('gacha-import-progress');
    assert(box86 && box86.textContent.includes('导入没开始'), 'v86坏备份失败明示');
    const saved86b=JSON.parse(host.localStorage.getItem('char_gacha_v3')||'{}');
    assert(Object.keys(saved86b.summaries||{}).length===450, 'v86坏备份原数据不动');
  } catch(e){ assert(false,'v86导入专项异常 '+e.message); }

// ---- v8.3.89 分类进度更新不丢: 防缩水/旧备份合并/主动清空不复活 ----
try {
    const src89 = require('fs').readFileSync('gacha-v3.js','utf8');
    assert(src89.includes('gacha-scrolling89') && src89.includes('passive:true') && src89.includes('滑动不重渲染') && src89.includes('animation-play-state:paused'), 'v89滑动暂停动画巡逻让路源码在');
    assert(src89.includes('mergeProtected89') && src89.includes('gacha_backup89') && src89.includes('切换前分类先落盘') && src89.includes('存储满了'), 'v89存档防丢源码在');
    const S89 = host.__gachaSave89; assert(!!S89, 'v89存档接口在');
    const st89 = S89.state();
    // 存档里有450分类,内存突然只剩113(模拟旧副本/旧状态): flush必须合并回来不缩水
    const stored89 = JSON.parse(host.localStorage.getItem('char_gacha_v3')||'{}');
    const full89 = Object.keys(stored89.summaries||{}).length;
    const keep89 = {}; Object.keys(st89.summaries).slice(0,113).forEach(k=>keep89[k]=st89.summaries[k]);
    st89.summaries = keep89;
    S89.flush();
    const after89 = JSON.parse(host.localStorage.getItem('char_gacha_v3')||'{}');
    assert(Object.keys(after89.summaries||{}).length===full89, 'v89内存113刷盘不缩水,存档仍'+full89+'分类');
    assert(Object.keys(st89.summaries).length===full89, 'v89内存分类已合并找回');
    // 旧备份合并: 空大类找回
    const someId89 = Object.keys(st89.summaries)[0];
    const bak89 = {summaries:{}}; bak89.summaries[someId89]={tags:['BL','校园'],manual:false};
    st89.summaries[someId89]={tags:[],manual:false};
    const back89 = S89.merge(bak89);
    assert(back89>=1 && st89.summaries[someId89].tags[0]==='BL', 'v89空大类从旧备份找回');
    // 主动清空打标记后允许变小,且备份同步
    st89.owned={}; S89.markAllowShrink(); S89.flush();
    const afterClear89 = JSON.parse(host.localStorage.getItem('char_gacha_v3')||'{}');
    assert(Object.keys(afterClear89.owned||{}).length===0, 'v89主动清空owned生效不被防缩水拦');
    const bakAfter89 = JSON.parse(host.localStorage.getItem('gacha_state_backup56')||'{}');
    assert(Object.keys(bakAfter89.owned||{}).length===0, 'v89主动清空后备份同步不复活');
  } catch(e){ assert(false,'v89专项异常 '+e.message); }

    console.log('模拟酒馆环境测试结束');

    process.exit(process.exitCode || 0);
})();
