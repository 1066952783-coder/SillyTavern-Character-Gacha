const fs = require('fs');
const assert = require('assert');
const { JSDOM } = require('jsdom');

const code = fs.readFileSync('C:/Users/10669/.gemini/antigravity/scratch/SillyTavern-Character-Gacha-optimized/index.js', 'utf8');

const chars = [
  {
    name: '沈砚', avatar: 'shenyan.png',
    description: '高冷克制的豪门契约丈夫，雨夜总会开车来接你回家。他的妹妹正在读大学。',
    personality: '冷淡、克制', scenario: '现代都市雨夜',
    first_mes: '夫人，外面风大，上车吧。', tags: [],
    data: { character_book: { entries: [{ comment: '沈砚·人物背景', keys: ['沈砚'], content: '出身财阀家族，三年契约婚姻。', enabled: true }] } }
  },
  {
    name: '苏晚', avatar: 'suwan.png',
    description: '大学自习室里的温柔学姐，每天给你带热牛奶。',
    personality: '温柔', scenario: '大学图书馆',
    first_mes: '学妹，这道题我教你。', tags: [], data: {}
  },
  {
    name: '陆星野', avatar: 'luxingye.png',
    description: '片场搭戏的顶流男演员。',
    personality: '粘人', scenario: '古装剧组',
    first_mes: '下一场戏准备好了吗？', tags: [],
    data: { character_book: { entries: [{ comment: '陆星野·片场设定', keys: ['陆星野'], content: '现代横店剧组拍摄古装剧，私下暗恋身为经纪人的你。', enabled: true }] } }
  }
];

let mockApiResponder = null;

const dom = new JSDOM('<!DOCTYPE html><html><head></head><body><div id="chat"></div><div id="script-buttons"></div><div id="extensionsMenu"></div><textarea id="send_textarea"></textarea></body></html>', {
  url: 'http://localhost:8000/',
  pretendToBeVisual: true,
  runScripts: 'dangerously'
});
const w = dom.window;
w.toastr = { success() {}, warning() {}, error() {}, info() {} };
w.SillyTavern = { getContext: () => ({ characters: chars, selectCharacterById() {} }) };
w.eventOn = () => {};
w.getButtonEvent = n => n;
w.fetch = async (url, opts) => {
  if (String(url).includes('/chat/completions') && mockApiResponder) {
    const body = JSON.parse(opts.body);
    const content = await mockApiResponder(body);
    return {
      ok: true, status: 200,
      json: async () => ({
        choices: [{ message: { content }, finish_reason: 'stop' }],
        usage: { prompt_tokens: 300, completion_tokens: 120, total_tokens: 420 }
      })
    };
  }
  return { ok: false, status: 404, text: async () => '', json: async () => ({}) };
};

w.eval(code);

(async () => {
  const v851 = w.__gachaV850Internals;
  const state = w.__gachaV65Internals.state;
  state.api = { baseUrl: 'https://mock.api/v1', apiKey: 'sk-test123456', model: 'mock-gpt', auto: false };

  assert.strictEqual(w.__gachaInstance.version, '8.5.1');
  console.log('1. [PASS] v8.5.1 实例加载成功');

  // 测试 2: 可疑率压低验证（假 suspect 如 "无"/"暂无"/"次要细节未展开" + 大类同义词 "言情"/"百合" + conf=62 均不应误标可疑）
  assert.strictEqual(v851.cleanSuspect851('无'), '');
  assert.strictEqual(v851.cleanSuspect851('暂无明显疑点'), '');
  assert.strictEqual(v851.normalizeBig851('言情'), 'BG');
  assert.strictEqual(v851.normalizeBig851('百合向'), 'GL');
  assert.strictEqual(v851.normalizeBig851('无CP'), '系统工具卡');

  const parsedBatch = v851.parseJson850(JSON.stringify([
    { i: 0, big: '言情', conf: 62, tags: ['现代都市', '校园', '高冷'], suspect: '无明显疑点', brief: '高冷契约丈夫', facts: '男主/现代/妹妹读大学', reason: '唤玩家夫人' },
    { i: 1, big: '百合', conf: 85, tags: ['校园', '温柔'], suspect: '暂无', brief: '温柔大学学姐', facts: '女主/大学图书馆', reason: '自习室学姐' },
    { i: 2, big: '', conf: 40, tags: ['娱乐圈'], suspect: '无法判断大类，现代剧组还是古风待深读', brief: '片场演员', facts: '片场古装', reason: '信息短' }
  ]), 3);
  const r0 = v851.applyItem850({ id: 'shenyan.png', name: '沈砚' }, parsedBatch[0]);
  const r1 = v851.applyItem850({ id: 'suwan.png', name: '苏晚' }, parsedBatch[1]);
  const r2 = v851.applyItem850({ id: 'luxingye.png', name: '陆星野' }, parsedBatch[2]);
  assert.strictEqual(r0.isSusp, false, '言情+conf62+无明显疑点 应判为已分好 BG，不进可疑');
  assert.strictEqual(r0.big, 'BG');
  assert.strictEqual(r1.isSusp, false, '百合+暂无 应判为已分好 GL，不进可疑');
  assert.strictEqual(r1.big, 'GL');
  assert.strictEqual(r2.isSusp, true, '大类为空+conf40 的真疑难卡才进可疑');
  console.log('2. [PASS] 假疑点过滤 + 大类同义词归一生效：3 张卡仅真疑难 1 张进可疑');

  // 测试 3: 自定义新系列 + 自定义标签(带判定说明) -> 100% 实时强同步进提示词
  w.__gachaOpen();
  w.__gachaTab('classify');
  w.__gacha850('panel', 'tags');
  w.document.getElementById('g851-new-series-inp').value = '世界设定';
  w.__gacha850('addSeries');
  w.document.getElementById('g850-add-tag-inp').value = 'ABO';
  w.document.getElementById('g851-add-tag-def').value = '含信息素或Alpha/Omega设定才贴';
  w.__gacha850('addTag');

  // 同时写入额外补充要求，验证不阻碍标签表同步
  w.__gacha850('panel', 'prompt');
  w.document.getElementById('g851-extra-note-ta').value = '请保持简介温和简洁';
  w.__gacha850('saveExtraNote');

  const livePrompt = v851.buildPrompt850(false);
  assert(livePrompt.includes('世界设定：ABO(含信息素或Alpha/Omega设定才贴)'), '新建系列与标签说明必须实时同步进提示词');
  assert(livePrompt.includes('请保持简介温和简洁'), '额外补充要求应同时并入提示词');
  console.log('3. [PASS] 自定义系列 + 标签判定说明 + 补充要求 100% 强绑定实时同步提示词');

  // 测试 4: 修改意见「真卡前后对比试跑看效果」（先不改正式卡池！）
  let callStep = 0;
  mockApiResponder = async (body) => {
    callStep++;
    if (callStep === 1) {
      return JSON.stringify({
        rule: '仅配角或家人在上学不贴校园，必须主角或玩家在学校生活',
        filterTags: ['校园'],
        filterKeywords: ['大学', '妹妹']
      });
    }
    // 第二次调用是拿真卡(沈砚+苏晚)用新提示词实测
    assert(body.messages[0].content.includes('仅配角或家人在上学不贴校园'), '试跑请求必须带上刚提炼的新规则');
    return JSON.stringify([
      { i: 0, big: 'BG', conf: 92, tags: ['现代都市', '高冷'], suspect: '', brief: '高冷契约丈夫', facts: '男主/现代', reason: '仅妹妹读大学，去掉校园' },
      { i: 1, big: 'GL', conf: 90, tags: ['校园', '温柔'], suspect: '', brief: '温柔学姐', facts: '女主/大学', reason: '主角本人在大学自习室，保留校园' }
    ]);
  };

  w.document.getElementById('g850-fb-input').value = '【沈砚】只是妹妹在读大学，别贴校园';
  w.__gacha850('feedback');
  await new Promise(r => setTimeout(r, 120));

  const pv = v851.st850().rulePreview;
  assert(pv && pv.rows && pv.rows.length >= 2, '应生成真卡前后对比预览结果');
  assert(state.summaries['shenyan.png'].tags.includes('校园'), '在用户确认满意前，正式卡池绝不能被提前偷改！');
  const shenRow = pv.rows.find(r => r.name === '沈砚');
  assert(shenRow && shenRow.changed && !shenRow.afterTags.includes('校园'), '真卡对比应直观显示沈砚已去掉校园');
  console.log('4. [PASS] 修改意见「真卡前后对比看效果」实测通过（未提前偷改正式卡池）');

  // 测试 5: 一键深读 + 深读前后对比效果报告 + 具体 AI 对话日志展开
  mockApiResponder = async () => JSON.stringify([
    { i: 0, big: 'BG', conf: 91, tags: ['现代都市', '娱乐圈'], suspect: '', brief: '古装片场粘人影帝', facts: '现代剧组拍古装', reason: '世界书确认是现代横店剧组' }
  ]);
  w.__gacha850('deep');
  await new Promise(r => setTimeout(r, 350));

  const dr = v851.st850().deepReport;
  assert(dr && dr.length === 1 && dr[0].resolved === true && dr[0].newBig === 'BG', '一键深读后应生成深读前后对比效果报告');
  const logs = v851.st850().logs;
  const dlgLog = logs.find(l => l.sysPrompt && l.userPrompt && l.rawResp);
  assert(dlgLog, '日志应完整保存发送的 System/User 原文与 AI 原始 JSON 回复');
  console.log('5. [PASS] 一键深读对比报告 + 具体 AI 对话原文记录全部验证通过');

  // 测试 6: 一键彻底清空分类 -> 穿透 allowShrink89 防缩水水位线 -> 存盘后绝不复活！
  state.summaries['suwan.png'].manual = true; // 设 1 张人工锁定
  w.__gachaSave89.flush(); // 先把水位线推高
  const beforeWater = Number(w.localStorage.getItem('gacha_classified_count92') || 0);
  assert(beforeWater >= 3, '清空前水位线应 >= 3');

  v851.clearClassifications851(false); // 只清 AI 分类，保留人工锁
  const savedAfter = JSON.parse(w.localStorage.getItem('char_gacha_v3'));
  assert(!savedAfter.summaries['shenyan.png'], '沈砚的旧 AI 分类必须从 localStorage 彻底清除，不被防缩水复活');
  assert(!savedAfter.summaries['luxingye.png'], '陆星野的旧 AI 分类必须彻底清除');
  assert(savedAfter.summaries['suwan.png'] && savedAfter.summaries['suwan.png'].manual, '人工锁定的苏晚必须完好保留');
  assert.strictEqual(Number(w.localStorage.getItem('gacha_classified_count92')), 1, '分类水位线应同步降为 1');
  console.log('6. [PASS] 彻底清空旧分类穿透防缩水水位线，localStorage 实测不回弹且保留人工锁定');

  // 测试 7: 断链函数已全部补齐
  assert.strictEqual(typeof w.__gachaPickShuffle, 'function');
  assert.strictEqual(typeof w.__gachaExport843, 'function');
  assert.strictEqual(typeof w.__gachaHotUpgrade851, 'function');
  console.log('7. [PASS] 断链按钮与免刷新热升级入口全部就绪');

  console.log('\n✅ v8.5.1 全部 7 大端到端场景回归测试 100% 通过！');
  process.exit(0);
})().catch(e => {
  console.error('TEST FAILED:', e);
  process.exit(1);
});
