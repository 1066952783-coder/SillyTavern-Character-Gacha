// 角色卡抽卡 v3.0 — 酒馆助手脚本
// 作用：你有很多角色卡不知道玩哪张，抽一张决定。
// 抽的是酒馆里已有的全部角色卡：卡面=角色卡头像，人设从卡里读。
// 导入后刷新页面，面板会自动弹出来一次；之后点右侧泡泡或输入框上方「抽卡」按钮打开。

(function () {
    var VERSION='8.3.4';
    var CHANGELOG = 'v8.3.4：补救区显示剩余失败卡数，全部分完会明说。v8.3.3：分类页顶部加失败补救区，一键补分入口显眼。v8.3.2：英文/yaml卡人设不再空白，提取中文片段兜底。v8.3.1：详情人设清理yaml花括号/字段名，只留具体人设，显示更长。v8.3.0：失败卡一键本地关键词补分/全部先按BG，不用逐张分。v8.2.9：人工分类改一次一张，带图/人设/自带标签/详情入口，看清再分。v8.2.8：SSR/SR概率与保底滑杆可调，写明初始稀有度标准；梗池开场白复制兜底。v8.2.7：分类回空自动拆小批重试；分类页人工分类失败卡；转盘更顺；手账/拍立得不挡标签。v8.2.6：新增撕纸揭晓/折页展开/纸飞机飞入动效并智能配套；动效速度改滑杆自己拉。v8.2.5：信笺/黑白杂志高级版式（刊头+条码，白带更薄不挡图）；新增暗序撕纸。v8.2.4：信笺白带变薄，SSR牌不挡字。v8.2.3：删除折扇/竹简卡面；智能配套动效放慢更顺。v8.2.2：删除黑胶唱片卡面；设置预览大小与抽卡一致。v8.2.1：更新日志改折叠，不占地方。v8.2.0：设置页实时预览；智能配套修复；黑白杂志白带变薄、竹简青绿、黑胶变小不挡字；新增早安粉蓝。v8.1.9：新增少女漫画封面卡面（竖排大标题+期号圈+闪光）。v8.1.8：卷轴木轴变细不挡字；竹简改两侧竹节边；选动效/卡面不再跳回顶部。v8.1.7：新卡面折扇/竹简/信笺/黑胶唱片；动效新增画卷展开（配古风卷轴上下展开）。v8.1.6：动效选择新增弹跳放大/柔和淡入/横滑入场/天降落卡。v8.1.5：修复滑动到后面卡又翻一次（动效只播一次，刷新不再重播）。v8.1.4：新增动效选择（升起淡入/自动翻牌）；更新加 GitHub 官方接口线路绕缓存。v8.1.3：动效流畅修复（去掉翻转/流光，改升起淡入；样式强制刷新）。v8.1.2：动效改翻牌入场，SSR翻牌更久+流光扫过。v8.1.1：稀有度更醒目（SSR金边粗框+大金牌，SR紫边，R蓝边）。v8.1.0：SSR/SR/R标识恢复到卡面左上角（金色SSR牌）。v8.0.9：更新多线路（4条线路逐条试，旧缓存不再挡更新）。v8.0.8：暗夜输入框文字改白色看得清。v8.0.7：动效流畅修复（卡图用缩略图、补人设延后且只刷新一次，不再打断动画）。v8.0.6：梗池/列表白底改深色字；SSR出卡去掉金光阴影防卡。v8.0.5：动效再减负（幅度更小、阴影减弱、图片异步解码）；暗夜深底文字纯白。v8.0.4：暗夜字体真正修复（浅色按钮/版本框改深色字，不再白字压白底）。v8.0.3：修复单独更新后上下版本号对不上（更新后强制刷新面板）；输入框文字改深色看得清。v8.0.2：暗夜主题文字看不清修复（正文/按钮/输入框改高对比亮色，说明文字不再发灰）。v8.0.1：暗夜星空恢复并重做（深蓝夜空，不再灰紫），奶油蜜桃保留为新主题；抽卡动效减负防卡（只用位移缩放、时长缩短、逐张间隔减小、去掉阴影呼吸动画）。v8.0.0：暗夜星空主题删除，换成奶油蜜桃浅色主题（原来选暗夜的自动变蜜桃）；塔罗/海报/扑克卡面左上角稀有度不再和装饰字重叠。v7.9.2：进度条移到批量分类按钮下面，不挡返回键。v7.9.0：新增单独更新按钮，点一下只更新抽卡，不用去扩展页更新所有。v7.8.9：检查更新修复（双线路+结果直接显示）；设置页顶部显示当前版本；新增作者有话说。v7.8.8：打开酒馆时有新版只提醒。v7.8.5：新增检查更新。';
    var TAROT_BACK = 'data:image/jpeg;base64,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';
    var hostWindow = (window.parent && window.parent !== window) ? window.parent : window;
    var hostDoc = hostWindow.document;
    var KEY = 'char_gacha_final_v1';

    // ---------- 存档（只用 localStorage，简单可靠） ----------
    var state = { gems: 1600, pitySSR: 0, pitySR: 0, total: 0, owned: {}, summaries: {}, drawCount: 10, rarityOverrides: {}, api: { baseUrl: '', apiKey: '', model: '', auto: false } };
    try {
        var saved = JSON.parse(hostWindow.localStorage.getItem(KEY) || 'null');
        if (saved) {
            for (var k in saved) state[k] = saved[k];
            if (!state.api) state.api = { baseUrl: '', apiKey: '', model: '', auto: false };
            if (!state.owned) state.owned = {};
            if (!state.summaries) state.summaries = {};
        }
    } catch (e) {}
    function save() {
        try { hostWindow.localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
    }
    var saveState = save;

    function toast(msg, type) {
        try {
            if (hostWindow.toastr) hostWindow.toastr[type || 'success'](msg, '角色卡抽卡');
        } catch (e) {}
        console.log('[角色卡抽卡]', msg);
    }
    function esc(s) {
        return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
            return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
        });
    }

    // ---------- 读取酒馆里的全部角色卡 ----------
    var cardsCache = null, cardsCacheAt = 0;
    function readCards() {
        if (cardsCache && Date.now() - cardsCacheAt < 8000) return cardsCache;
        var list = [];
        try {
            var ctx = hostWindow.SillyTavern && hostWindow.SillyTavern.getContext && hostWindow.SillyTavern.getContext();
            var chars = (ctx && ctx.characters) || [];
            for (var i = 0; i < chars.length; i++) {
                var c = chars[i] || {};
                var d = c.data || {};
                var name = c.name || d.name || '';
                if (!name) continue;
                var avatar = typeof c.avatar === 'string' ? c.avatar : '';
                var img = '';
                if (avatar) {
                    img = /^(https?:|data:|blob:)/.test(avatar)
                        ? avatar
                        : hostWindow.location.origin + '/thumbnail?type=avatar&file=' + encodeURIComponent(avatar);
                }
                var tags = Array.isArray(c.tags) ? c.tags : (Array.isArray(d.tags) ? d.tags : []);
                list.push({
                    index: i,
                    id: avatar || name,
                    name: name,
                    avatar: avatar,
                    img: img,
                    description: c.description || d.description || '',
                    personality: c.personality || d.personality || '',
                    scenario: c.scenario || d.scenario || '',
                    tags: tags.map(String).filter(Boolean),
                    firstMes: c.first_mes || d.first_mes || '',
                    worldName: (d.extensions && d.extensions.world) || '',
                    chatSize: c.chat_size || 0,
                    lastChat: c.date_last_chat || 0,
                    bookText: (function () {
                        var book = d.character_book || c.character_book || (d.extensions && d.extensions.character_book);
                        var entries = book && Array.isArray(book.entries) ? book.entries : [];
                        return entries.filter(function (e) { return e && e.content && e.enabled !== false; })
                            .map(function (e) { return ((e.comment || e.name || '') + '：' + e.content); })
                            .join('\n').slice(0, 6000);
                    })(),
                });
            }
        } catch (e) {
            console.warn('[角色卡抽卡] 读卡失败', e);
        }
        cardsCache = list; cardsCacheAt = Date.now();
        return list;
    }

    var chatThresholds = null;
    function rarityOf(card) {
        var ov = state.rarityOverrides && state.rarityOverrides[card.id];
        if (ov === 'SSR' || ov === 'SR' || ov === 'R') return ov;
        var ownedCount = (state.owned && state.owned[card.id]) || 0;
        if (ownedCount >= 5) return 'SSR';
        if (!card.chatSize) return ownedCount >= 3 ? 'SR' : 'R';
        if (!chatThresholds) {
            var sizes = readCards().map(function (c) { return c.chatSize || 0; })
                .filter(function (n) { return n > 0; }).sort(function (a, b) { return b - a; });
            chatThresholds = sizes.length ? {
                ssr: sizes[Math.floor(sizes.length * 0.10)] || 0,
                sr: sizes[Math.floor(sizes.length * 0.40)] || 0,
            } : { ssr: Infinity, sr: Infinity };
        }
        var base = card.chatSize >= chatThresholds.ssr ? 'SSR'
            : (card.chatSize >= chatThresholds.sr ? 'SR' : 'R');
        if (ownedCount >= 3 && base === 'R') return 'SR';
        return base;
    }
    function chatInfo(card) {
        if (!card.chatSize) return '还没聊过';
        var kb = Math.round(card.chatSize / 1024);
        var floors = Math.max(1, Math.round(card.chatSize / 600));
        return '约聊了 ' + floors + ' 楼（' + kb + 'KB）';
    }
    function rarityColor(r) { return r === 'SSR' ? '#ffd24d' : (r === 'SR' ? '#cf9fff' : '#a8d4f5'); }

    function clean(text, name) {
        return String(text || '')
            .replace(/\{\{char\}\}/gi, name || '她')
            .replace(/\{\{user\}\}/gi, '你')
            .replace(/<[^>]+>/g, ' ')
            .replace(/[#>*_`~\[\](){}]/g, ' ')
            .replace(/\byaml\b/gi, ' ')
            .replace(/[A-Za-z][A-Za-z ]{1,24}:/g, ' ')
            .replace(/(姓名|名字|道号|昵称|曾用名|别名|性别|年龄|身高|体重)\s*[:：]\s*[^,，;；。]+[,，;；]?/g, ' ')
            .replace(/([\u4e00-\u9fff]{2,8})\s*[:：]\s*/g, '$1：')
            .replace(/"([^"]{1,30})"/g, '$1')
            .replace(/\s+/g, ' ')
            .trim();
    }
    function essenceOf(card) {
        var cached = state.summaries[card.id];
        if (cached && cached.essence) return cached;
        var cachedTags = cached && cached.tags ? cached.tags : null;
        var cachedTitle = cached && cached.title && cached.title.length<=12 && !/[?？。]|称号|标签|框架|合理|世界书/.test(cached.title) ? cached.title : '';
        var p = clean(card.personality, card.name);
        var desc = clean(card.description, card.name); var book = clean(card.bookText, card.name); if (!/[\u4e00-\u9fff]/.test(desc.slice(0,30)) && book) desc = book; desc = desc || book || clean(card.scenario, card.name) || clean(card.firstMes, card.name);
        var text = p;
        if (!text || text.length < 12) {
            var parts = desc.match(/[^。！？.!?]+[。！？.!?]?/g) || [];
            text = parts.map(function (x) { return x.trim(); }).filter(function (x) { return x.length > 4; }).slice(0, 2).join('') || desc;
        }
        if (!/[\u4e00-\u9fff]/.test(text.slice(0,20))) text = desc;
        if (!text || text.replace(/[.。…\s]/g,'').length < 8) { var raw = String(card.description||card.personality||card.bookText||''); var zh = raw.match(/[\u4e00-\u9fff][^\n]{8,120}/g); text = zh ? zh.slice(0,3).join(' ') : raw.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim().slice(0,260); } if (text.length > 260) text = text.slice(0, 260) + '…';
        return { title: cachedTitle, essence: text || (desc ? desc.slice(0,260) : '这张卡没写人设描述，抽到就是缘分。'), keywords: card.tags.slice(0, 4), tags: cachedTags || [] };
    }

    // ---------- 副 API ----------
    function askApi(systemPrompt, userContent, done) { var finished=false; var origDone=done; done=function(a,b){ if(finished) return; finished=true; origDone(a,b); }; hostWindow.setTimeout(function(){ done(null,'请求超时(30秒)'); }, 32000);
        var base = String(state.api.baseUrl || '').replace(/\/+$/, '');
        if (!base || !state.api.model) { done(null, '副 API 地址或模型没填'); return; }
        var urls = [base + '/chat/completions'];
        if (!/\/v1$/.test(base)) urls.push(base + '/v1/chat/completions');
        var i = 0;
        var lastErr = '';
        function attempt() {
            if (i >= urls.length) { done(null, lastErr || '请求失败'); return; }
            var url = urls[i++];
            var headers = { 'Content-Type': 'application/json' };
            if (state.api.apiKey) headers.Authorization = 'Bearer ' + state.api.apiKey;
            var ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
            var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, 45000) : null;
            fetch(url, {
                signal: ctrl ? ctrl.signal : undefined,
                method: 'POST',
                headers: headers,
                body: JSON.stringify({
                    model: state.api.model, temperature: 0.7, max_tokens: 1600, stream: false,
                    messages: [
                        { role: 'system', content: systemPrompt },
                        { role: 'user', content: userContent },
                    ],
                }),
            }).then(function (res) { if (timer) clearTimeout(timer); if (!res.ok) lastErr = 'HTTP ' + res.status; return res.ok ? res.json() : null; })
              .then(function (data) {
                  var msg = data && data.choices && data.choices[0] && data.choices[0].message;
                  var text = msg && (msg.content || ''); if (!text && msg && msg.reasoning_content) { var rl = msg.reasoning_content.split(/\n/).filter(function(l){return /^\s*\d+\s*[|：:.、]/.test(l);}); text = rl.join('\n'); }
                  if (!text && data) lastErr = '回复为空，字段:' + Object.keys(data).join(',') + (msg ? '/' + Object.keys(msg).join(',') : '');
                  if (text) done(text); else attempt();
              })
              .catch(function (e) { lastErr = (e && e.name === 'AbortError') ? '请求超时' : '连不上副 API'; attempt(); });
        }
        attempt();
    }
    var csrfToken = '';
    function enrichCard(card, cb) {
        if (card.description || card.personality || card.bookText || card._enriched) { cb(); return; }
        card._enriched = true;
        function merge(full) {
            if (!full) return;
            var d = full.data || full;
            card.description = card.description || full.description || d.description || '';
            card.personality = card.personality || full.personality || d.personality || '';
            card.scenario = card.scenario || full.scenario || d.scenario || '';
            card.firstMes = card.firstMes || full.first_mes || d.first_mes || '';
            if (!card.tags.length && Array.isArray(d.tags)) card.tags = d.tags.map(String);
            if (!card.worldName && d.extensions && d.extensions.world) card.worldName = d.extensions.world;
            var book = d.character_book || full.character_book;
            if (!card.bookText && book && Array.isArray(book.entries)) {
                card.bookText = book.entries.filter(function (e) { return e && e.content; })
                    .map(function (e) { return ((e.comment || e.name || '') + '：' + e.content); })
                    .join('\n').slice(0, 6000);
            }
        }
        if (typeof window.getCharacter === 'function') {
            try {
                Promise.resolve(window.getCharacter(card.name)).then(function (full) { merge(full); if (card.description || card.personality || card.bookText) cb(); else doFetch(); }).catch(function () { doFetch(); });
                return;
            } catch (e) {}
        }
        function doFetch() {
            fetch(hostWindow.location.origin + '/api/characters/get', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrfToken },
                body: JSON.stringify({ avatar_url: card.avatar }),
            }).then(function (r) { return r.ok ? r.json() : null; })
              .then(function (full) { merge(full); cb(); })
              .catch(function () { cb(); });
        }
        if (csrfToken) doFetch();
        else fetch(hostWindow.location.origin + '/csrf-token')
            .then(function (r) { return r.json(); })
            .then(function (j) { csrfToken = j.token || ''; doFetch(); })
            .catch(function () { cb(); });
    }
    function fetchWorldbook(card, cb) {
        if (card.bookText || !card.worldName) { cb(card.bookText || ''); return; }
        var fns = ['getWorldbook', 'getLorebookEntries', 'getWorldbookEntries', 'getLorebook'];
        for (var i = 0; i < fns.length; i++) {
            if (typeof window[fns[i]] === 'function') {
                try {
                    Promise.resolve(window[fns[i]](card.worldName)).then(function (book) {
                        var entries = Array.isArray(book) ? book : (book && book.entries ? (Array.isArray(book.entries) ? book.entries : Object.values(book.entries)) : []);
                        cb(entries.filter(function (e) { return e && e.content; })
                            .map(function (e) { return ((e.comment || e.name || '') + '：' + e.content); })
                            .join('\n').slice(0, 6000));
                    }).catch(function () { cb(''); });
                    return;
                } catch (e) {}
            }
        }
        cb('');
    }
    function aiSummarize(card, done) {
        enrichCard(card, function () {
        fetchWorldbook(card, function (bookText) {
            if (bookText) card.bookText = bookText;
            aiSummarizeInner(card, done);
        });
        });
    }
    function aiSummarizeInner(card, done) {
        var source = '角色名：' + card.name + '\n' +
            (card.tags.length ? '标签：' + card.tags.join('、') + '\n' : '') +
            (card.personality ? '性格：' + clean(card.personality, card.name).slice(0, 800) + '\n' : '') +
            (card.description ? '人设：' + clean(card.description, card.name).slice(0, 2500) + '\n' : '') +
            (card.scenario ? '场景：' + clean(card.scenario, card.name).slice(0, 600) + '\n' : '') +
            (card.bookText ? '绑定世界书内容（人设可能全在这里）：' + clean(card.bookText, card.name).slice(0, 3000) : '');
        askApi(
            '为抽卡游戏提炼角色卡人设并分类。只输出一个 JSON：{"title":"四到八字称号","essence":"六十到一百字图鉴文案，抓身份、性格反差、羁绊感","keywords":["词1","词2","词3"],"tags":["分类标签1","分类标签2"]}。tags 从这类词里选最贴的 2~4 个，也可以自创同风格的：追妻火葬场、酸涩、甜宠、虐恋、破镜重圆、先婚后爱、强制爱、病娇、年上、年下、青梅竹马、校园、职场、古风、仙侠、末世、科幻、悬疑、治愈、日常、救赎、双向暗恋、契约婚姻、豪门、江湖、宫廷、娱乐圈、师生、邻居、竹马、重生、穿越、系统、双男主、百合、群像',
            source,
            function (text, err) {
                if (!text) { done(null, err); return; }
                var m = text.match(/\{[\s\S]*\}/);
                if (!m) { done(null, 'AI 没按格式回复'); return; }
                try {
                    var parsed = JSON.parse(m[0]);
                    if (!parsed.essence) { done(null, 'AI 回复里没有人设'); return; }
                    var summary = {
                        title: String(parsed.title || ''),
                        essence: String(parsed.essence),
                        keywords: Array.isArray(parsed.keywords) ? parsed.keywords.map(String).slice(0, 4) : [],
                        tags: Array.isArray(parsed.tags) ? parsed.tags.map(String).slice(0, 4) : [],
                    };
                    state.summaries[card.id] = summary;
                    save();
                    done(summary);
                } catch (e) { done(null); }
            }
        );
    }

    // ---------- 界面（全部内联样式，不依赖外部 CSS） ----------
    var tab = 'draw';
    var lastResults = [];
    var detailCard = null;
    var classifyFilter = '';
    var classifySearch = '';
    var poolRarity = '';
    var drawPool = '';
    var surprise = null;

    var S = {
        overlay: 'position:fixed;inset:0;z-index:2147483000;background:rgba(70,85,75,.45);display:flex;align-items:flex-start;justify-content:center;padding:12px;box-sizing:border-box;',
        modal: 'width:100%;max-width:540px;max-height:calc(100vh - 24px);overflow-y:auto;color:#3d3a33;background:radial-gradient(130% 55% at 50% 0%,rgba(168,230,207,.55),transparent 62%),radial-gradient(90% 40% at 100% 0%,rgba(255,214,196,.6),transparent 60%),linear-gradient(175deg,#fffef9,#fdf6ec);border:1px solid rgba(140,190,165,.5);border-radius:30px;padding:22px 18px 24px;box-sizing:border-box;font-family:sans-serif;box-shadow:0 22px 55px rgba(60,90,75,.35);',
        title: 'font-size:24px;font-weight:900;letter-spacing:1px;background:linear-gradient(90deg,#2e8b6e,#e8876b);-webkit-background-clip:text;background-clip:text;color:transparent;',
        chip: 'display:inline-block;padding:5px 11px;margin:0 6px 6px 0;border-radius:999px;background:rgba(255,255,255,.75);border:1px solid rgba(140,190,165,.45);font-size:13px;white-space:nowrap;color:#4a5a50;',
        tabBtn: 'flex:1;padding:10px 0;border-radius:999px;border:none;background:transparent;color:#5f7267;font-size:15px;font-weight:600;',
        tabActive: 'flex:1;padding:10px 0;border-radius:999px;border:none;background:linear-gradient(135deg,#3fae87,#7cc7a5);color:#fff;font-size:15px;font-weight:700;box-shadow:0 5px 14px rgba(63,174,135,.4);',
        btn: 'padding:12px 16px;border-radius:14px;border:1px solid rgba(140,190,165,.55);background:rgba(255,255,255,.85);color:#3d5a4c;font-size:15px;white-space:nowrap;',
        btnPrimary: 'padding:14px 16px;border-radius:14px;border:none;background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;font-size:16px;font-weight:800;white-space:nowrap;box-shadow:0 8px 20px rgba(255,140,120,.45);',
        btnViolet: 'padding:14px 16px;border-radius:14px;border:none;background:linear-gradient(135deg,#3fae87,#6fc7a8);color:#fff;font-size:16px;font-weight:800;white-space:nowrap;box-shadow:0 8px 20px rgba(63,174,135,.42);',
        input: 'width:100%;box-sizing:border-box;padding:11px 12px;border-radius:12px;border:1px solid rgba(140,190,165,.55);background:#fff;color:#222;font-size:15px;margin:5px 0 12px;',
        label: 'display:block;font-size:14px;opacity:.92;margin-top:10px;',
        note: 'font-size:13px;opacity:.92;line-height:1.65;margin-top:10px;',
    };

    function ensureFxStyle() {
        var oldFx=hostDoc.getElementById('gacha-fx-style'); if(oldFx) oldFx.remove();
        var st = hostDoc.createElement('style');
        st.id = 'gacha-fx-style';
        st.textContent =
            '@keyframes gachaFlip{0%{transform:translate3d(0,26px,0) scale(.97);opacity:0;}100%{transform:translate3d(0,0,0) scale(1);opacity:1;}}' +
            '@keyframes gachaShine{0%{transform:translateX(-130%) skewX(-18deg)}100%{transform:translateX(240%) skewX(-18deg)}}' +
            '@keyframes gachaPulse{0%,100%{box-shadow:0 0 18px rgba(255,190,60,.55)}50%{box-shadow:0 0 42px rgba(255,190,60,.95)}}' +
            '@keyframes gachaFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}' +
            '.gacha-fx-card{animation:gachaFlip .45s cubic-bezier(.22,.9,.28,1) both;transform-origin:center;will-change:transform,opacity;backface-visibility:hidden;}' +
            '.gacha-fx-ssr{animation:gachaFlip .55s cubic-bezier(.22,.9,.28,1) both;will-change:transform,opacity;backface-visibility:hidden;}' +
            '.gacha-fx-shine{position:absolute;top:0;bottom:0;width:45%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.5),transparent);animation:gachaShine 1.1s ease .35s both;pointer-events:none;}' + '@keyframes gachaAutoFlip{0%{transform:perspective(800px) rotateY(88deg);opacity:.4;}55%{transform:perspective(800px) rotateY(-10deg);opacity:1;}100%{transform:perspective(800px) rotateY(0);opacity:1;}}' + '@keyframes gachaBackFade{0%,35%{opacity:1;}60%,100%{opacity:0;}}' + '.gacha-fx-flip{animation:gachaAutoFlip .8s cubic-bezier(.22,.9,.28,1) both;will-change:transform,opacity;backface-visibility:hidden;}' + '@keyframes gachaPop{0%{transform:scale(.7);opacity:0;}60%{transform:scale(1.06);opacity:1;}100%{transform:scale(1);opacity:1;}}' + '@keyframes gachaFade{0%{opacity:0;}100%{opacity:1;}}' + '@keyframes gachaSlide{0%{transform:translate3d(70px,0,0);opacity:0;}100%{transform:translate3d(0,0,0);opacity:1;}}' + '@keyframes gachaDrop{0%{transform:translate3d(0,-46px,0) scale(.98);opacity:0;}70%{transform:translate3d(0,4px,0);opacity:1;}100%{transform:translate3d(0,0,0);opacity:1;}}' + '.gacha-fx-pop{animation:gachaPop .5s cubic-bezier(.22,.9,.28,1) both;will-change:transform,opacity;}' + '.gacha-fx-fade{animation:gachaFade .55s ease both;will-change:opacity;}' + '.gacha-fx-slide{animation:gachaSlide .5s cubic-bezier(.22,.9,.28,1) both;will-change:transform,opacity;}' + '.gacha-fx-drop{animation:gachaDrop .55s cubic-bezier(.22,.9,.28,1) both;will-change:transform,opacity;}' + '@keyframes gachaUnroll{0%{clip-path:inset(47% 0 47% 0);opacity:.5;filter:brightness(1.6);}55%{filter:brightness(1.25);}100%{clip-path:inset(0 0 0 0);opacity:1;filter:brightness(1);}}' + '@keyframes gachaRollTop{0%{transform:translateY(140px);}100%{transform:translateY(0);}}' + '@keyframes gachaRollBot{0%{transform:translateY(-140px);}100%{transform:translateY(0);}}' + '@keyframes gachaGoldGlow{0%{opacity:0;}35%{opacity:1;}100%{opacity:0;}}' + '.gacha-fx-unroll{animation:gachaUnroll .95s cubic-bezier(.22,.9,.28,1) both;will-change:clip-path,opacity;box-shadow:0 0 34px rgba(255,190,60,.55)!important;}' + '.gacha-roll-top{animation:gachaRollTop .95s cubic-bezier(.22,.9,.28,1) both;}' + '.gacha-roll-bot{animation:gachaRollBot .95s cubic-bezier(.22,.9,.28,1) both;}' + '.gacha-gold-glow{position:absolute;inset:0;z-index:4;background:radial-gradient(circle at 50% 50%,rgba(255,214,110,.75),rgba(255,170,40,.25) 45%,transparent 72%);animation:gachaGoldGlow 1.1s ease both;pointer-events:none;}' + '@keyframes gachaFanOpen{0%{transform:rotate(-14deg) scale(.92);opacity:0;}60%{transform:rotate(3deg) scale(1.01);opacity:1;}100%{transform:none;opacity:1;}}' + '@keyframes gachaBamboo{0%{clip-path:inset(0 47% 0 47%);opacity:.6;}100%{clip-path:inset(0 0 0 0);opacity:1;}}' + '@keyframes gachaLetter{0%{transform:translate3d(0,90px,0) scale(.96);opacity:0;}70%{transform:translate3d(0,-4px,0);opacity:1;}100%{transform:none;opacity:1;}}' + '@keyframes gachaVinyl{0%{transform:translate3d(0,-30px,0) rotate(-10deg);opacity:0;}70%{transform:translate3d(0,3px,0) rotate(2deg);opacity:1;}100%{transform:none;opacity:1;}}' + '.gacha-fx-fan{transform-origin:50% 100%;animation:gachaFanOpen .8s cubic-bezier(.22,.9,.28,1) both;will-change:transform,opacity;}' + '.gacha-fx-bamboo{animation:gachaBamboo .8s cubic-bezier(.22,.9,.28,1) both;will-change:clip-path,opacity;}' + '.gacha-fx-letter{animation:gachaLetter .8s cubic-bezier(.22,.9,.28,1) both;will-change:transform,opacity;}' + '.gacha-fx-vinyl{animation:gachaVinyl .7s cubic-bezier(.22,.9,.28,1) both;will-change:transform,opacity;}' + '@keyframes gachaTear{0%{clip-path:polygon(0 0,100% 0,100% 18%,78% 8%,55% 20%,30% 6%,0 16%);opacity:.7;transform:translateY(8px);}100%{clip-path:polygon(0 0,100% 0,100% 100%,0 100%);opacity:1;transform:none;}}' + '@keyframes gachaUnfold{0%{transform:perspective(900px) rotateX(72deg);opacity:.4;}70%{transform:perspective(900px) rotateX(-6deg);opacity:1;}100%{transform:none;opacity:1;}}' + '@keyframes gachaPlane{0%{transform:translate(-120px,70px) rotate(-24deg) scale(.7);opacity:0;}55%{transform:translate(24px,-18px) rotate(6deg) scale(1.02);opacity:1;}100%{transform:none;opacity:1;}}' + '.gacha-fx-tear{animation:gachaTear .9s cubic-bezier(.22,.9,.28,1) both;}' + '.gacha-fx-unfold{transform-origin:50% 0;animation:gachaUnfold .85s cubic-bezier(.22,.9,.28,1) both;}' + '.gacha-fx-plane{animation:gachaPlane .9s cubic-bezier(.22,.9,.28,1) both;}' + '.gacha-card-back{position:absolute;inset:0;z-index:5;background:radial-gradient(80% 60% at 50% 38%,#3a4a7a,#141c38 75%);display:flex;align-items:center;justify-content:center;color:#ffe3a3;font-size:30px;letter-spacing:6px;animation:gachaBackFade .65s ease both;pointer-events:none;}';
        hostDoc.head.appendChild(st);
    }
    function themeModal() {
        var t = state.uiTheme || 'fresh';
        if (t === 'night') return 'background:radial-gradient(120% 60% at 50% 0%,#2b3a5e 0%,#16203a 45%,#0d1526 100%);color:#eef2ff;border-color:rgba(150,175,255,.35);';
        if (t === 'peach') return 'background:linear-gradient(175deg,#fff8f0,#ffe9d6);color:#5a4632;border-color:rgba(255,180,120,.55);';
        if (t === 'sakura') return 'background:linear-gradient(175deg,#fff5f8,#ffe3ee);color:#5a3a44;border-color:rgba(255,160,190,.55);';
        if (t === 'ink') return 'background:linear-gradient(175deg,#f7f3e8,#ece2cc);color:#3a3428;border-color:rgba(140,120,80,.5);';
        if (t === 'ocean') return 'background:linear-gradient(175deg,#eef7ff,#d9ecff);color:#2c4258;border-color:rgba(110,170,230,.5);';
        return '';
    }
    function cardFaceHtml(result, big) {
        var card = result.card, rarity = result.rarity;
        var sum = essenceOf(card);
        var h = big ? '380px' : '300px';
        var style = state.cardStyle || 'classic';
        if (!state.fxStyle) state.fxStyle = 'auto'; if (style==='vinyl'||style==='fan'||style==='bamboo') style='classic';
        var fx = state.fx !== false && result._i != null;
        var deco = '';
        if (style === 'tarot') deco = '<div style="position:absolute;inset:8px;border:1px solid rgba(232,201,122,.85);border-radius:14px;pointer-events:none;"></div><div style="position:absolute;inset:14px;border:1px solid rgba(255,215,130,.55);border-radius:10px;pointer-events:none;"></div><div style="position:absolute;top:16px;left:0;right:0;text-align:center;color:#ffe3a3;letter-spacing:6px;font-size:13px;text-shadow:0 2px 8px #000;">✦ ' + (rarity === 'SSR' ? 'XXI · THE WORLD' : rarity === 'SR' ? 'XVII · THE STAR' : 'VI · THE LOVERS') + ' ✦</div>';
        else if (style === 'magazine') deco = '<div style="position:absolute;top:0;left:0;right:0;padding:10px 14px 26px;background:linear-gradient(180deg,rgba(0,0,0,.55),transparent);color:#fff;"><div style="font-size:26px;font-weight:900;letter-spacing:4px;font-family:Georgia,serif;">VOGUE</div><div style="font-size:11px;letter-spacing:3px;opacity:.9;">TAVERN ISSUE · ' + rarity + ' EDITION</div></div>';
        else if (style === 'polaroid') deco = '<div style="position:absolute;inset:0;border:8px solid #f7f3ea;border-bottom:48px solid #f7f3ea;border-radius:4px;box-shadow:inset 0 0 0 1px rgba(120,100,70,.18),inset 0 -18px 30px rgba(255,250,238,.25);pointer-events:none;"></div><div style="position:absolute;bottom:13px;left:0;right:0;text-align:center;color:#9a8a72;font-size:12px;letter-spacing:6px;z-index:6;font-family:Georgia,serif;">— TODAY, YOU —</div>';
        else if (style === 'scroll') deco = '<div class="' + (fx && (state.fxStyle==='unroll' || (state.fxStyle==='auto' && style==='scroll')) ? 'gacha-roll-top' : '') + '" style="position:absolute;top:0;z-index:6;left:0;right:0;height:16px;background:linear-gradient(180deg,#8a5a2b,#c89b5a 55%,#8a5a2b);border-radius:20px 20px 6px 6px;"></div><div class="' + (fx && (state.fxStyle==='unroll' || (state.fxStyle==='auto' && style==='scroll')) ? 'gacha-roll-bot' : '') + '" style="position:absolute;bottom:0;z-index:6;left:0;right:0;height:16px;background:linear-gradient(180deg,#8a5a2b,#c89b5a 55%,#8a5a2b);border-radius:6px 6px 20px 20px;"></div><div style="position:absolute;top:34px;right:12px;writing-mode:vertical-rl;color:#ffe9c4;letter-spacing:5px;font-size:14px;text-shadow:0 2px 8px #000;">江湖夜雨十年灯</div>';
        else if (style === 'poster') deco = '<div style="position:absolute;top:0;left:0;right:0;padding:12px 14px;background:linear-gradient(180deg,rgba(0,0,0,.65),transparent);color:#fff;"><div style="font-size:12px;letter-spacing:4px;">A TAVERN FILM</div><div style="font-size:20px;font-weight:900;letter-spacing:2px;">今夜上映</div></div><div style="position:absolute;bottom:0;left:0;right:0;height:34px;background:#000;color:#fff;font-size:10px;letter-spacing:2px;display:flex;align-items:center;justify-content:center;">★ ' + rarity + ' ★ COMING SOON ★</div>';
        else if (style === 'poker') deco = '<div style="position:absolute;top:10px;left:12px;color:#fff;font-size:22px;font-weight:900;text-shadow:0 2px 8px #000;">' + (rarity === 'SSR' ? 'A♠' : rarity === 'SR' ? 'K♥' : 'Q♦') + '</div><div style="position:absolute;bottom:10px;right:12px;color:#fff;font-size:22px;font-weight:900;transform:rotate(180deg);text-shadow:0 2px 8px #000;">' + (rarity === 'SSR' ? 'A♠' : rarity === 'SR' ? 'K♥' : 'Q♦') + '</div><div style="position:absolute;inset:6px;border:2px solid rgba(255,255,255,.75);border-radius:16px;pointer-events:none;"></div>';
        else if (style === 'neon') deco = '<div style="position:absolute;inset:0;border:1px solid rgba(140,240,225,.75);border-radius:20px;box-shadow:inset 0 0 18px rgba(120,230,215,.28),inset 0 0 44px rgba(200,150,255,.18);pointer-events:none;"></div>';
        else if (style === 'fan') deco = '<div style="position:absolute;top:-40px;left:50%;width:220px;height:220px;margin-left:-110px;border-radius:50%;background:repeating-conic-gradient(from -60deg,rgba(255,230,180,.28) 0 8deg,transparent 8deg 16deg);pointer-events:none;"></div><div style="position:absolute;top:14px;left:0;right:0;text-align:center;color:#ffe9c4;letter-spacing:8px;font-size:14px;text-shadow:0 2px 8px #000;">折 扇</div>';
        else if (style === 'bamboo') deco = '<div style="position:absolute;top:0;bottom:0;left:0;width:14px;background:linear-gradient(90deg,#5f7a5a,#a8c09a,#5f7a5a);opacity:.92;"></div><div style="position:absolute;top:0;bottom:0;right:0;width:14px;background:linear-gradient(90deg,#5f7a5a,#a8c09a,#5f7a5a);opacity:.92;"></div><div style="position:absolute;top:34px;right:22px;writing-mode:vertical-rl;color:#f0dfba;letter-spacing:6px;font-size:13px;text-shadow:0 2px 8px #000;">竹简留名</div>';
        else if (style === 'letter') deco = '<div style="position:absolute;top:0;left:0;right:0;padding:8px 14px 12px;background:linear-gradient(180deg,rgba(252,250,246,.96) 55%,transparent);z-index:4;"><div style="font-family:Georgia,serif;font-size:24px;letter-spacing:3px;color:#1a1a1a;line-height:1;">LETTER</div><div style="font-size:8px;letter-spacing:3px;color:#666;margin-top:2px;">A LUV LETTER IN PINK & GREY</div></div><div style="position:absolute;top:64px;right:10px;writing-mode:vertical-rl;font-size:9px;letter-spacing:4px;color:#fff;text-shadow:0 2px 8px #000;z-index:5;">PAUSE FOR LOVE</div><div style="position:absolute;bottom:0;left:0;right:0;padding:10px 14px 7px;background:linear-gradient(0deg,rgba(252,250,246,.95) 55%,transparent);z-index:4;display:flex;justify-content:space-between;align-items:flex-end;"><div style="font-family:Georgia,serif;font-style:italic;color:#333;font-size:12px;">September Issue ♡</div><div style="width:34px;height:22px;background:repeating-linear-gradient(90deg,#111 0 2px,#fff 2px 4px,#111 4px 7px,#fff 7px 9px);"></div></div>';
        else if (style === 'vinyl') deco = '<div style="position:absolute;top:-34px;right:-34px;width:104px;height:104px;border-radius:50%;background:repeating-radial-gradient(circle,#111 0 3px,#222 3px 6px);border:2px solid rgba(255,255,255,.35);pointer-events:none;"></div><div style="position:absolute;top:44px;left:14px;color:#fff;letter-spacing:3px;font-size:11px;text-shadow:0 2px 8px #000;">♪ NOW PLAYING</div>';
        else if (style === 'manga') deco = '<div style="position:absolute;top:0;left:0;right:0;height:44px;background:linear-gradient(180deg,rgba(255,240,246,.96),rgba(255,240,246,0));z-index:4;"></div><div style="position:absolute;top:10px;left:14px;color:#c97a9a;font-size:11px;letter-spacing:4px;z-index:5;">SHOUJO ✦ VOL.1</div><div style="position:absolute;top:52px;right:12px;writing-mode:vertical-rl;color:#fff;font-size:23px;font-weight:800;letter-spacing:6px;text-shadow:0 2px 12px rgba(180,90,130,.55);z-index:5;">' + esc(card.name).slice(0,7) + '</div><div style="position:absolute;bottom:64px;right:14px;color:#ffd7ea;font-size:14px;z-index:5;">✦ ♡</div>';
        else if (style === 'scrap') deco = '<div style="position:absolute;inset:0;border:7px solid rgba(252,248,244,.95);border-bottom:44px solid rgba(252,248,244,.95);border-radius:5px;z-index:2;pointer-events:none;"></div><div style="position:absolute;top:0;left:50%;width:64px;height:16px;margin-left:-32px;background:rgba(246,232,210,.85);transform:rotate(-2deg);z-index:6;"></div><div style="position:absolute;right:12px;top:84px;width:42px;z-index:6;transform:rotate(4deg);">' + (card.img ? '<img src="' + esc(card.img) + '" style="width:42px;height:52px;object-fit:cover;border:4px solid #fff;border-bottom:12px solid #fff;border-radius:3px;display:block;box-shadow:0 6px 14px rgba(0,0,0,.25);">' : '') + '</div><div style="position:absolute;bottom:12px;left:0;right:0;text-align:center;color:#b08a9a;font-size:11px;letter-spacing:5px;z-index:6;">♡ TODAY ♡</div>';
        else if (style === 'vogue') deco = '<div style="position:absolute;top:0;left:0;right:0;padding:7px 12px 12px;background:linear-gradient(180deg,rgba(252,252,250,.96) 58%,transparent);z-index:4;"><div style="font-family:Georgia,serif;font-size:32px;font-weight:900;letter-spacing:4px;color:#111;line-height:1;">VOGUE</div><div style="display:flex;justify-content:space-between;font-size:8px;letter-spacing:3px;color:#444;margin-top:2px;"><span>THE FASHION ISSUE</span><span>style</span></div></div><div style="position:absolute;bottom:9px;right:12px;width:38px;height:26px;background:repeating-linear-gradient(90deg,#111 0 2px,#fff 2px 4px,#111 4px 7px,#fff 7px 9px);z-index:5;"></div><div style="position:absolute;bottom:11px;left:14px;font-size:8px;letter-spacing:3px;color:#fff;text-shadow:0 2px 8px #000;z-index:5;">LIMITED EDITION</div>';
        else if (style === 'ohayou') deco = '<div style="position:absolute;inset:0;border:10px solid rgba(248,196,220,.9);border-radius:14px;pointer-events:none;z-index:2;"></div><div style="position:absolute;top:8px;left:12px;color:#a8d8f0;font-size:26px;font-weight:900;letter-spacing:2px;text-shadow:2px 2px 0 #fff,-1px -1px 0 #fff,0 4px 10px rgba(240,150,190,.6);z-index:5;">おはよう</div><div style="position:absolute;top:52px;right:14px;color:#ffd7ea;font-size:18px;z-index:5;">♡ ✦</div><div style="position:absolute;bottom:52px;left:14px;color:#fff;font-family:Georgia,serif;font-style:italic;font-size:16px;text-shadow:0 2px 10px rgba(240,150,190,.8);z-index:5;">Good morning</div>';
        else if (style === 'dark') deco = '<div style="position:absolute;top:0;left:0;right:0;height:44px;background:rgba(244,242,238,.96);clip-path:polygon(0 0,100% 0,100% 55%,72% 82%,38% 62%,0 92%);z-index:4;padding:7px 14px;"><div style="font-weight:900;letter-spacing:3px;color:#111;font-size:14px;">EDGE STYLE</div></div><div style="position:absolute;top:56px;right:10px;writing-mode:vertical-rl;letter-spacing:5px;font-size:11px;font-weight:800;color:#fff;text-shadow:0 2px 8px #000;z-index:5;">NEO TOKYO 001</div><div style="position:absolute;bottom:0;left:0;right:0;height:48px;background:rgba(244,242,238,.96);clip-path:polygon(0 38%,34% 12%,68% 34%,100% 8%,100% 100%,0 100%);z-index:4;padding:18px 14px 0;"><div style="font-weight:900;color:#111;font-size:17px;letter-spacing:1px;">DARK YOUTH</div></div>';
        if (fx) ensureFxStyle();
        return '<div class="' + (fx ? (state.fxStyle==='auto' ? ({scroll:'gacha-fx-unroll',bamboo:'gacha-fx-bamboo',fan:'gacha-fx-fan',letter:'gacha-fx-plane',vinyl:'gacha-fx-vinyl',manga:'gacha-fx-slide',scrap:'gacha-fx-drop',vogue:'gacha-fx-unfold',ohayou:'gacha-fx-pop',dark:'gacha-fx-tear',tarot:'gacha-fx-flip',poker:'gacha-fx-flip',magazine:'gacha-fx-unfold',poster:'gacha-fx-fade',polaroid:'gacha-fx-drop',neon:'gacha-fx-fade'}[style] || 'gacha-fx-card') : ({flip:'gacha-fx-flip',pop:'gacha-fx-pop',fade:'gacha-fx-fade',slide:'gacha-fx-slide',drop:'gacha-fx-drop',unroll:'gacha-fx-unroll',tear:'gacha-fx-tear',unfold:'gacha-fx-unfold',plane:'gacha-fx-plane'}[state.fxStyle] || (rarity === 'SSR' ? 'gacha-fx-ssr' : 'gacha-fx-card'))) : '') + '" onclick="window.__gachaDetail(\'' + esc(card.id).replace(/'/g, "\\'") + '\')" ' +
            'style="animation-duration:' + ((state.fxStyle==='unroll'||(state.fxStyle==='auto'&&style==='scroll'))?0.95:0.6)/(state.fxSpeed||1) + 's;animation-delay:' + Math.min((result._i || 0),9) * 0.07/(state.fxSpeed||1) + 's;position:relative;border-radius:20px;overflow:hidden;box-shadow:0 4px 12px rgba(0,0,0,.25);contain:layout paint;height:' + h + ';background:#2a2148;border:' + (rarity==='SSR'?'3px solid #ffbf2e':rarity==='SR'?'2px solid #b26bff':'2px solid #7fb6e8') + ';' +
            ('') + '">' +
            (card.img ? '<img decoding="async" src="' + esc(card.img) + '" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top center;">' : '') +
            '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.3),transparent 35%,transparent 42%,rgba(10,6,24,.94) 88%);"></div>' +
            deco + (fx && (state.fxStyle==='unroll' || (state.fxStyle==='auto' && style==='scroll')) ? '<div class="gacha-gold-glow" style="animation-delay:' + Math.min((result._i || 0),9) * 0.09 + 's;"></div>' : '') + (fx && state.fxStyle==='flip' ? '<div class="gacha-card-back" style="animation-delay:' + Math.min((result._i || 0),9) * 0.09 + 's;">✦ ☾ ✦</div>' : '') +
            ('<div style="position:absolute;top:' + (style==='tarot'?'46px':style==='scroll'?'24px':style==='manga'?'52px':style==='scrap'?'24px':style==='magazine'?'64px':style==='poster'?'64px':style==='vogue'?'70px':style==='ohayou'?'48px':style==='letter'?'56px':style==='dark'?'52px':style==='vinyl'?'10px':'10px') + ';left:12px;font-weight:900;font-size:17px;padding:3px 12px;letter-spacing:1px;border-radius:999px;background:' + (rarity==='SSR'?'linear-gradient(135deg,#ffd76a,#ff9d3c)':rarity==='SR'?'rgba(170,110,255,.9)':'rgba(90,140,200,.9)') + ';color:#fff;text-shadow:0 1px 4px rgba(0,0,0,.5);">' + rarity + '</div>') +
            (result.isNew ? '<div style="position:absolute;top:10px;right:10px;background:linear-gradient(135deg,#ff5ca8,#ffb03a);color:#fff;font-size:12px;font-weight:900;padding:3px 9px;border-radius:999px;">NEW</div>' : '') +
            '<div style="position:absolute;left:0;right:0;bottom:0;padding:12px 14px ' + (style==='scroll'?'26px':(style==='scrap'||style==='polaroid')?'58px':style==='dark'?'56px':style==='letter'?'44px':'12px') + ';color:#fff;">' +
                '<div style="color:' + rarityColor(rarity) + ';letter-spacing:3px;font-size:17px;text-shadow:0 2px 6px #000;">' + (rarity === 'SSR' ? '★★★★★' : rarity === 'SR' ? '★★★★' : '★★★') + '</div>' +
                '<div style="font-size:19px;font-weight:800;text-shadow:0 2px 8px #000;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(card.name) + '</div>' +
                (sum.title ? '<div style="color:#ffd98a;font-size:14px;">「' + esc(sum.title) + '」</div>' : '') +
                '<div style="font-size:12px;line-height:1.5;color:#fff;text-shadow:0 1px 6px rgba(0,0,0,.8);margin-top:5px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;">' + esc(sum.essence) + '</div>' +
                ((sum.tags && sum.tags.length) || sum.keywords.length ? '<div style="margin-top:7px;">' +
                    (sum.tags || []).filter(function(k,i,a){return a.indexOf(k)===i;}).map(function (k) {
                        return '<span style="display:inline-block;padding:2px 9px;margin:0 5px 5px 0;border-radius:999px;background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;font-weight:700;font-size:12px;">' + esc(k) + '</span>';
                    }).join('') + sum.keywords.map(function (k) {
                    return '<span style="display:inline-block;padding:2px 9px;margin:0 5px 5px 0;border-radius:999px;background:rgba(255,255,255,.18);font-size:12px;">' + esc(k) + '</span>';
                }).join('') + '</div>' : '') +
            '</div></div>';
    }

    function rowHtml(card) {
        var rarity = rarityOf(card);
        var count = state.owned[card.id] || 0;
        var sum = essenceOf(card);
        return '<div onclick="window.__gachaDetail(\'' + esc(card.id).replace(/'/g, "\\'") + '\')" ' +
            'style="display:flex;align-items:center;gap:12px;padding:8px;margin-bottom:8px;border-radius:14px;background:rgba(255,255,255,.92);color:#243044;border:1px solid rgba(140,190,165,.35);">' +
            (card.img ? '<img decoding="async" src="' + esc(card.img) + '" style="width:48px;height:62px;object-fit:cover;object-position:top;border-radius:9px;background:#2a2148;">' : '<div style="width:48px;height:62px;border-radius:9px;background:#2a2148;"></div>') +
            '<div style="flex:1;min-width:0;">' +
                '<div style="font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(card.name) +
                (count ? ' <span style="opacity:.65;font-weight:400;">×' + count + '</span>' : '') + '</div>' +
                '<div style="font-size:13px;opacity:.78;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(sum.title || (sum.essence.indexOf('没写人设') >= 0 ? (card.tags.slice(0, 4).join(' · ') || '点开看详情') : sum.essence)) + '</div>' +
            '</div>' +
            '<div style="font-weight:900;color:' + rarityColor(rarity) + ';">' + rarity + '</div></div>';
    }

    function surpriseHtmlFn() {
        var surpriseHtml = '';
        if (surprise) {
            surpriseHtml = '<div style="margin-top:14px;padding:16px;border-radius:20px;background:linear-gradient(150deg,rgba(255,214,196,.85),rgba(168,230,207,.7));border:1px solid rgba(255,170,140,.6);box-shadow:0 10px 26px rgba(255,160,120,.3);">' +
                '<div style="font-size:13px;font-weight:700;letter-spacing:2px;color:#c05a4a;">今日惊喜梗</div>' +
                '<div style="font-size:21px;font-weight:900;margin:4px 0;">' + esc(surprise.meme) + '</div>' +
                '<div style="font-size:15px;">今天就用「<b>' + esc(surprise.cardName) + '</b>」玩这个梗</div>' +
                '<div style="margin-top:10px;padding:12px;border-radius:14px;background:rgba(255,255,255,.92);color:#243044;line-height:1.8;font-size:15px;">' + esc(surprise.opening) + '</div>' +
                '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;">' +
                '<button style="' + S.btnPrimary + '" onclick="window.__gachaSurprisePlay()">就玩这张</button>' +
                '<button style="' + S.btn + '" onclick="window.__gachaCopyOpening(this)">复制开场白</button>' +
                '<button style="' + S.btnViolet + '" onclick="window.__gachaImproveOpening(this)">就这个梗，副 API 写长开场白</button>' +
                '<button style="' + S.btn + '" onclick="window.__gachaSurpriseFill()">开场白填入输入框</button>' +
                '<button style="' + S.btn + '" onclick="window.__gachaSurprise()">换一个梗</button>' +
                '</div></div>';
        }
        return surpriseHtml;
    }
    function bodyHtml(cards) {
        if (detailCard) {
            var card = detailCard, rarity = rarityOf(card), sum = essenceOf(card);
            var count = state.owned[card.id] || 0;
            return '<div style="display:flex;gap:8px;margin-bottom:10px;">' +
                '<button style="' + S.btn + 'flex:1;" onclick="window.__gachaBack()">← 返回列表</button>' +
                '<button style="' + S.btn + 'flex:1;" onclick="window.__gachaPrev()">上一张</button>' +
                '<button style="' + S.btnViolet + 'flex:1;" onclick="window.__gachaSwap()">换一张</button></div>' +
                (card.img ? '<img decoding="async" src="' + esc(card.img) + '" style="width:100%;max-height:36vh;object-fit:cover;object-position:top;border-radius:16px;">' : '') +
                '<div style="margin-top:12px;"><span style="font-weight:900;font-size:18px;color:' + rarityColor(rarity) + ';">' + rarity + '</span>' +
                '<span style="' + S.chip + 'margin-left:8px;">' + (count ? '已抽到 ×' + count : '尚未抽到') + '</span></div>' +
                '<div style="font-size:26px;font-weight:800;margin-top:4px;">' + esc(card.name) + '</div>' +
                (sum.title ? '<div style="color:#ffd98a;">「' + esc(sum.title) + '」</div>' : '') +
                ((sum.tags && sum.tags.length) || sum.keywords.length ? '<div style="margin-top:8px;">' +
                    (sum.tags || []).filter(function(k,i,a){return a.indexOf(k)===i;}).map(function (k) {
                        return '<button onclick="window.__gachaDelTag(\'' + esc(k).replace(/'/g, "\\'") + '\')" style="border:0;cursor:pointer;display:inline-block;padding:4px 12px;margin:0 5px 5px 0;border-radius:999px;background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;font-weight:700;font-size:13px;">' + esc(k) + ' ×</button>';
                    }).join('') + sum.keywords.map(function (k) {
                    return '<span style="display:inline-block;padding:2px 9px;margin:0 5px 5px 0;border-radius:999px;background:rgba(140,190,165,.25);font-size:12px;">' + esc(k) + '</span>';
                }).join('') + '</div>' : '') +
                (card.tags && card.tags.length ? '<div style="margin-top:6px;"><span style="' + S.note + '">卡自带标签（点标签找同类）：</span>' + card.tags.filter(function (t) { return !/^fmt-/i.test(t); }).slice(0, 12).map(function (t) { return '<button onclick="window.__gachaTagJump(\'' + esc(t).replace(/'/g, "\\\\'") + '\')" style="border:1px solid #cfe3d8;background:#fff;cursor:pointer;display:inline-block;padding:3px 10px;margin:0 5px 5px 0;border-radius:999px;font-size:12px;color:#5b7a6a;">' + esc(t) + '</button>'; }).join('') + '</div>' : '') +
                '<div style="line-height:1.8;margin-top:10px;">' + esc(sum.essence) + '</div>' +
                '<div style="' + S.note + '">已读到内容共 ' + ((card.description||'').length + (card.personality||'').length + (card.bookText||'').length) + ' 字（卡内人设 ' + (card.description ? card.description.length : 0) + ' · 性格 ' + (card.personality ? card.personality.length : 0) + ' · 世界书 ' + (card.bookText ? card.bookText.length : 0) + '）' + (card.worldName ? '（绑定：' + esc(card.worldName) + '）' : '') + ' · ' + chatInfo(card) + '</div>' +
                (card.scenario ? '<div style="' + S.note + '">场景：' + esc(clean(card.scenario, card.name).slice(0, 160)) + '</div>' : '') +
                '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:16px;">' +
                    '<button style="' + S.btnPrimary + '" onclick="window.__gachaPlay()">就玩这张</button>' +
                    '<button style="' + S.btnViolet + '" onclick="window.__gachaAi(this)">AI 提炼人设+分类</button>' +
                    '<button style="' + S.btn + '" onclick="window.__gachaCopyEssence(this)">复制人设</button>' +
                    '<button style="' + S.btn + '" onclick="window.__gachaBack()">返回</button>' +
                '</div>' +
                '<div style="margin-top:16px;font-weight:700;">给这张卡加标签（自己分类）</div>' +
                '<div style="display:flex;gap:8px;margin-top:8px;"><input id="gacha-new-tag" placeholder="比如 酸涩 / 追妻火葬场" style="' + S.input + 'margin:0;flex:1;">' +
                '<button style="' + S.btnViolet + '" onclick="window.__gachaAddTag()">加上</button></div>' +
                ((sum.tags && sum.tags.length) ? '<div style="' + S.note + '">点标签上的 × 可以删掉不准的分类。</div>' : '') +
                '<div style="margin-top:16px;font-weight:700;">这张卡的稀有度（你说了算）</div>' +
                '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;">' +
                    ['SSR', 'SR', 'R'].map(function (r) {
                        var active = rarityOf(card) === r;
                        return '<button style="padding:9px 18px;border-radius:999px;border:1px solid rgba(140,190,165,.55);font-size:15px;font-weight:700;' +
                            (active ? 'background:' + rarityColor(r) + ';color:#5a4630;' : 'background:#fff;color:#3d5a4c;') +
                            '" onclick="window.__gachaSetRarity(\'' + r + '\')">' + r + '</button>';
                    }).join('') +
                    '<button style="padding:9px 16px;border-radius:999px;border:1px solid rgba(140,190,165,.55);background:#fff;color:#7a8a7f;font-size:14px;" onclick="window.__gachaSetRarity(\'\')">恢复默认</button>' +
                '</div>';
        }
        if (!cards.length) {
            return '<div style="text-align:center;line-height:1.9;padding:24px 8px;">没有读到角色卡。<br>' +
                '如果你酒馆里明明有卡，把这个面板截图发给我。<br>' +
                '<span style="opacity:.7;font-size:13px;">诊断：SillyTavern=' + (hostWindow.SillyTavern ? '有' : '无') +
                ' · getContext=' + (hostWindow.SillyTavern && hostWindow.SillyTavern.getContext ? '有' : '无') + '</span></div>';
        }
        if (tab === 'pool') {
            var order = { SSR: 0, SR: 1, R: 2 };
            var sorted = cards.slice().sort(function (a, b) { return order[rarityOf(a)] - order[rarityOf(b)]; });
            var counts = { SSR: 0, SR: 0, R: 0 };
            cards.forEach(function (c) { counts[rarityOf(c)]++; });
            var rarityBtns = ['', 'SSR', 'SR', 'R'].map(function (r) {
                var active = poolRarity === r;
                var label = r === '' ? '全部 ' + cards.length : r + ' ' + counts[r];
                return '<button style="padding:8px 16px;border-radius:999px;border:1px solid rgba(140,190,165,.55);font-size:15px;font-weight:700;' +
                    (active ? 'background:' + (r ? rarityColor(r) : 'linear-gradient(135deg,#3fae87,#7cc7a5)') + ';color:' + (r ? '#5a4630' : '#fff') + ';' : 'background:#fff;color:#3d5a4c;') +
                    '" onclick="window.__gachaPoolRarity(\'' + r + '\')">' + label + '</button>';
            }).join(' ');
            var poolList = poolRarity ? sorted.filter(function (c) { return rarityOf(c) === poolRarity; }) : sorted;
            return (hostWindow.__gachaClassifying ? '<div style="background:#eef6f1;border:1px solid #bfe3d2;border-radius:14px;padding:10px 14px;margin-bottom:12px;font-size:14px;">AI 分类中 <b id="gacha-classify-progress">' + (hostWindow.__gachaClassifyDone || 0) + '/' + (hostWindow.__gachaClassifyTotal || 0) + '</b><div style="height:10px;background:#dcefe4;border-radius:99px;margin-top:8px;overflow:hidden;"><div id="gacha-classify-bar" style="height:100%;width:' + (hostWindow.__gachaClassifyTotal ? Math.round((hostWindow.__gachaClassifyDone||0)/hostWindow.__gachaClassifyTotal*100) : 0) + '%;background:linear-gradient(90deg,#57b98d,#ffb03a);border-radius:99px;transition:width .4s;"></div></div></div>' : '') +
            '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">' + rarityBtns + '</div>' +
                '<div style="' + S.note + 'margin:0 0 10px;">点任意一张看详情，详情里可以自己定 SSR/SR/R。' + (poolList.length > (hostWindow.__gachaListLimit||100) ? '共 ' + poolList.length + ' 张，已显示 ' + (hostWindow.__gachaListLimit||100) + ' 张，滑到底点显示更多。' : '共 ' + poolList.length + ' 张。') + '</div>' +
                poolList.slice(0, hostWindow.__gachaListLimit||100).map(rowHtml).join('') + (poolList.length > (hostWindow.__gachaListLimit||100) ? '<button style="' + S.btnViolet + 'width:100%;margin-top:10px;" onclick="window.__gachaShowMore()">显示更多（再 100 张）</button>' : '');
        }
        if (tab === 'classify') {
            var tagCounts = {};
            cards.forEach(function (c) {
                var sum = state.summaries[c.id];
                var ts = (sum && sum.tags && sum.tags.length) ? sum.tags : [];
                ts.forEach(function (t) { if (/^fmt-/i.test(t) || /^[A-Za-z0-9]{8,}$/.test(t)) return; tagCounts[t] = (tagCounts[t] || 0) + 1; });
            });
            var tagNames = Object.keys(tagCounts).sort(function (a, b) { return tagCounts[b] - tagCounts[a]; });
            var classified = cards.filter(function (c) { return state.summaries[c.id] && state.summaries[c.id].tags; }).length;
            var chips = tagNames.slice(0, 60).map(function (t) {
                var active = classifyFilter === t;
                return '<button style="padding:7px 13px;border-radius:999px;border:1px solid rgba(255,140,120,.55);font-size:14px;' +
                    (active ? 'background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;font-weight:700;' : 'background:#fff;color:#8a5a4a;') +
                    '" onclick="window.__gachaTagFilter(\'' + esc(t).replace(/'/g, "\\'") + '\')">' + esc(t) + ' ' + tagCounts[t] + '</button>';
            }).join(' ');
            var list = cards.filter(function (c) {
                var sum = state.summaries[c.id];
                var ts = (sum && sum.tags && sum.tags.length) ? sum.tags : c.tags;
                if (classifyFilter && ts.indexOf(classifyFilter) < 0) return false;
                if (classifySearch && c.name.indexOf(classifySearch) < 0 && ts.join(' ').indexOf(classifySearch) < 0) return false;
                return true;
            });
            return '<div style="background:linear-gradient(135deg,#57b98d,#2f8f6e);color:#fff;border-radius:16px;padding:14px;margin-bottom:12px;"><div style="font-weight:900;font-size:17px;">分类失败补救区</div><div style="font-size:14px;line-height:1.6;margin:5px 0 10px;">'+(function(){var pend=cards.filter(function(c){var t=state.summaries[c.id]&&state.summaries[c.id].tags;return !t||!t.some(function(x){return ['BG','BL','GL','多人群像','系统工具卡'].indexOf(x)>=0;});}).length;return pend?('还有 '+pend+' 张没分上：可一键本地补分全部，也可往下滑一次一张手动分。'):('全部卡都已分类完成，没有失败卡，不用补分。');})()+'</div><button style="'+S.btnPrimary+'background:#fff;color:#1d6b52;" onclick="window.__gachaBulkManual(\'local\')">一键本地关键词补分全部</button></div>' + '<div style="' + S.note + 'margin:0 0 10px;">已 AI 分类 ' + classified + '/' + cards.length + ' 张。点标签筛选，点卡看详情。</div>' +
                '<div style="font-size:14px;font-weight:700;margin:4px 0 6px;">标签框架：前半题材分类，后半人设分类（AI 只能从这里选）</div><textarea id="gacha-tag-framework" rows="3" style="' + S.input + 'resize:vertical;">' + esc(state.tagFramework || 'BG、BL、GL、多人群像、系统工具卡、追妻火葬场、酸涩、甜宠、虐恋、破镜重圆、先婚后爱、强制爱、病娇、年上、年下、青梅竹马、校园、职场、古风、仙侠、末世、科幻、悬疑、救赎、双向暗恋、契约婚姻、豪门、江湖、宫廷、娱乐圈、师生、重生、穿越、系统、权谋、末世、异能、星际、abo、哨向') + '</textarea>' +
                '<input id="gacha-classify-guide" placeholder="告诉副 API 你想要的分类倾向：比如 多分酸涩和追妻，BG/BL要分开" value="' + esc(state.classifyGuide || '') + '" style="' + S.input + '">' +
                '<button style="' + S.btnViolet + 'width:100%;margin-bottom:8px;" onclick="window.__gachaClassifyAll(this)">批量 AI 分类（没分过的卡）</button>' + '<div id="gacha-inline-progress" style="display:none;background:#eef6f1;border:1px solid #bfe3d2;border-radius:14px;padding:10px 14px;margin-bottom:8px;font-size:14px;font-weight:700;"></div>' + '<button style="' + S.btn + 'width:100%;margin-bottom:8px;" onclick="window.__gachaReclassifyAll(this)">全部重新分类（清空旧标签重跑）</button>' +
                (function(){ var pend = cards.filter(function(c){ var t=state.summaries[c.id]&&state.summaries[c.id].tags; return !t || !t.some(function(x){return ['BG','BL','GL','多人群像','系统工具卡'].indexOf(x)>=0;}); }); if(!pend.length) return ''; var c=pend[0]; var sum=essenceOf(c); return '<div style="font-weight:900;margin:10px 0 8px;">人工分类（还剩 '+pend.length+' 张，一次看一张）</div><div style="background:rgba(255,255,255,.75);border-radius:16px;padding:14px;margin-bottom:12px;color:#243044;">' + (c.img?'<img src="'+esc(c.img)+'" style="width:100%;height:220px;object-fit:cover;object-position:top;border-radius:12px;">':'') + '<div style="font-size:19px;font-weight:900;margin-top:10px;">'+esc(c.name)+'</div>' + (sum.title?'<div style="color:#b06a2a;">「'+esc(sum.title)+'」</div>':'') + '<div style="font-size:14px;line-height:1.65;margin:7px 0;">'+esc(sum.essence||'（暂无人设摘要，点查看详情看原卡）')+'</div>' + ((c.tags&&c.tags.length)?'<div style="font-size:13px;color:#667;">卡自带标签：'+esc(c.tags.join(' / '))+'</div>':'') + '<button style="'+S.btn+'margin:10px 6px 8px 0;" onclick="window.__gachaDetail(\''+esc(c.id).replace(/'/g,"\\'")+'\')">查看详情</button><div>' + ['BG','BL','GL','多人群像','系统工具卡','甜宠','酸涩','虐恋','古风','校园','职场','豪门'].map(function(t){ return '<button style="'+S.btnViolet+'padding:8px 14px;margin:0 6px 7px 0;" onclick="window.__gachaManualTag(\''+esc(c.id).replace(/'/g,"\\'")+'\',\''+t+'\')">'+t+'</button>'; }).join('') + '</div><div style="font-size:13px;color:#667;">先点大类（BG/BL/GL…）这张就过关，自动跳下一张；小类可多点。</div></div>'; })() + '<button style="' + S.btn + 'width:100%;margin-bottom:12px;" onclick="window.__gachaShowLog()">查看运行日志（出问题截图发我）</button><pre id="gacha-log" style="display:none;white-space:pre-wrap;word-break:break-all;background:#22352c;color:#c8f0dc;border-radius:14px;padding:12px;font-size:12px;max-height:260px;overflow-y:auto;margin-bottom:12px;"></pre>' +
                '<div style="display:flex;gap:8px;margin-bottom:12px;">' +
                '<input id="gacha-search" style="' + S.input + 'flex:1;margin:0;" placeholder="搜卡名或标签，如 酸涩" value="' + esc(classifySearch) + '">' +
                '<button style="' + S.btnViolet + 'padding:11px 18px;" onclick="window.__gachaSearch()">搜索</button>' +
                (classifyFilter || classifySearch ? '<button style="' + S.btn + '" onclick="window.__gachaTagFilter(\'\');window.__gachaSearchClear()">清除</button>' : '') +
                '</div>' +
                (chips ? '<div style="display:flex;flex-wrap:wrap;gap:7px;margin-bottom:14px;">' + chips + '</div>' : '<div style="' + S.note + '">还没有分类标签，先去设置页批量分类。</div>') +
                '<div style="' + S.note + 'margin:0 0 8px;">共 ' + list.length + ' 张' + (list.length > (hostWindow.__gachaListLimit||100) ? '，已显示 ' + (hostWindow.__gachaListLimit||100) + ' 张，滑到底点显示更多' : '') + '</div>' +
                list.slice(0, hostWindow.__gachaListLimit||100).map(rowHtml).join('') + (list.length > (hostWindow.__gachaListLimit||100) ? '<button style="' + S.btnViolet + 'width:100%;margin-top:10px;" onclick="window.__gachaShowMore()">显示更多（再 100 张）</button>' : '');
        }
        if (tab === 'owned') {
            var owned = cards.filter(function (c) { return state.owned[c.id]; });
            if (!owned.length) return '<div style="text-align:center;padding:26px 8px;opacity:.85;">还没有抽到任何角色卡，先来一抽。</div>';
            var ord = { SSR: 0, SR: 1, R: 2 };
            owned.sort(function (a, b) { return ord[rarityOf(a)] - ord[rarityOf(b)]; });
            return owned.map(rowHtml).join('');
        }
        if (tab === 'memes') {
            var all = allMemes();
            var catBtns = MEME_CATS.map(function(c){ var n = all.filter(function(m){return memeInCat(m,c.name);}).length; return '<button onclick="window.__gachaMemeCat(\''+c.name+'\')" style="padding:8px 14px;border-radius:999px;border:1px solid rgba(255,140,120,.55);font-size:14px;'+(memeCat===c.name?'background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;font-weight:700;':'background:#fff;color:#8a5a4a;')+'">'+c.name+' '+n+'</button>'; }).join(' ');
            var wheelMemes = all.filter(function(m){return memeInCat(m,memeCat);}).slice(0,6);
            var wheelLabels = wheelMemes.map(function(m,i){ var a = i*60+30; return '<div style="position:absolute;left:50%;top:50%;width:84px;margin-left:-42px;text-align:center;font-size:13px;font-weight:800;color:#6b4a3a;transform:rotate('+a+'deg) translateY(-72px);transform-origin:center;">'+esc(m.tag)+'</div>'; }).join('');
            var wheel = '<div style="text-align:center;margin:6px 0 14px;"><div style="position:relative;width:190px;height:190px;margin:0 auto;"><div style="position:absolute;left:50%;top:-6px;transform:translateX(-50%);z-index:2;color:#ff7e8a;font-size:22px;">▼</div><div id="gacha-wheel" style="width:190px;height:190px;border-radius:50%;border:6px solid #fff;box-shadow:0 4px 12px rgba(255,140,120,.25);background:conic-gradient(#ffb3a7 0 60deg,#ffd9a0 60deg 120deg,#a8e6cf 120deg 180deg,#a0c4ff 180deg 240deg,#ffc6ff 240deg 300deg,#fdffb6 300deg 360deg);transform:rotate('+wheelDeg+'deg);transition:transform 1.9s cubic-bezier(.12,.8,.08,1);will-change:transform;backface-visibility:hidden;transform:translateZ(0) rotate('+wheelDeg+'deg);transform-origin:center;position:relative;">' + wheelLabels + '<div style="position:absolute;left:50%;top:50%;margin:-32px 0 0 -32px;width:64px;height:64px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ff7e8a;box-shadow:0 4px 14px rgba(0,0,0,.15);">梗</div></div></div><button style="'+S.btnPrimary+'margin-top:12px;padding:13px 34px;font-size:16px;" onclick="window.__gachaWheel()">转盘抽梗（'+memeCat+'）</button></div>';
            return surpriseHtmlFn() + wheel + '<div style="font-weight:900;font-size:17px;margin:4px 0 8px;">梗池大分类</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:14px;">' + catBtns + '</div>' +
                '<div style="' + S.note + 'margin:0 0 10px;">梗池共 ' + all.length + ' 个梗（内置 ' + MEMES.length + ' + AI 新增 ' + (state.customMemes || []).length + '）。点梗名直接玩这个梗，今日惊喜也会从整个梗池抽。</div>' +
                '<input id="gacha-meme-guide" placeholder="引导方向（可不填）：比如 多来点古风虐恋 / 只要甜的 / 校园暗恋向" value="' + esc(state.memeGuide || '') + '" style="' + S.input + '">' +
                '<button style="' + S.btnViolet + 'width:100%;margin-bottom:12px;" onclick="window.__gachaGenMemes(this)">让副 API 再想 10 个新梗加入梗池</button>' +
                all.map(function (m, i) { if (!memeInCat(m, memeCat)) return '';
                    var custom = i >= MEMES.length;
                    return '<div style="display:flex;align-items:center;gap:8px;padding:10px 12px;margin-bottom:8px;background:#fff;color:#243044;border:1px solid #e3efe7;border-radius:14px;">' +
                        '<div style="flex:1;min-width:0;" onclick="window.__gachaSurprise(' + i + ')">' +
                        '<div style="font-weight:700;">' + esc(m.name) + (custom ? ' <span style="color:#ff7e8a;font-size:12px;">AI新增</span>' : '') + '</div>' +
                        '<div style="' + S.note + 'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(m.opening) + '</div></div>' +
                        (custom ? '<button style="' + S.btn + 'padding:6px 10px;" onclick="window.__gachaDelMeme(' + (i - MEMES.length) + ')">删</button>' : '') +
                        '</div>';
                }).join('');
        }
        if (tab === 'settings') {
            var countBtns = [1, 3, 5, 10, 20].map(function (n) {
                var active = state.drawCount === n;
                return '<button style="padding:9px 16px;border-radius:999px;border:1px solid rgba(140,190,165,.55);font-size:15px;' +
                    (active ? 'background:linear-gradient(135deg,#3fae87,#7cc7a5);color:#fff;font-weight:700;' : 'background:#fff;color:#3d5a4c;') +
                    '" onclick="window.__gachaSetCount(' + n + ')">' + n + ' 张</button>';
            }).join(' ');
            return '<div style="background:rgba(255,255,255,.88);border:1px solid #dcebe2;border-radius:16px;padding:14px 16px;margin-bottom:14px;color:#243044;">' +
                '<div style="font-weight:800;font-size:16px;">当前版本 v' + VERSION + '</div>' +
                '<div style="font-size:13px;line-height:1.7;margin-top:6px;opacity:.85;"><b>作者有话说：</b>卡太多不知道玩哪张，就抽一张决定。有新版打开酒馆会提醒，点设置页「单独更新抽卡」即可，不用重新下载。分类分错了去分类页点全部重新分类。</div>' +
                '<details style="font-size:13px;line-height:1.7;margin-top:8px;opacity:.85;"><summary style="cursor:pointer;font-weight:700;">更新日志（点开看）</summary><div style="margin-top:6px;opacity:.8;">' + CHANGELOG + '</div></details></div>' +
                '<div style="font-weight:700;margin-top:4px;">每次抽几张</div>' +
                '<div style="display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 4px;">' + countBtns + '</div>' +
                '<div style="display:flex;gap:8px;align-items:center;margin:8px 0 6px;">' +
                '<input id="gacha-count" type="number" min="1" max="50" value="' + state.drawCount + '" style="' + S.input + 'width:110px;margin:0;">' +
                '<button style="' + S.btn + '" onclick="window.__gachaSetCount(parseInt(document.getElementById(\'gacha-count\').value,10)||10)">自定义</button>' +
                '<span style="font-size:13px;opacity:.75;">1~50 张，免费抽</span></div>' +
                '<label style="' + S.label + '"><input type="checkbox" id="gacha-api-auto" ' + (state.api.auto ? 'checked' : '') +
                '> 抽到卡后自动用副 API 提炼人设</label>' +
                '<div style="font-weight:700;margin-top:14px;">UI 主题风格</div><div style="display:flex;flex-wrap:wrap;gap:8px;margin:8px 0;">' +
                [['fresh','清新薄荷'],['night','暗夜星空'],['peach','奶油蜜桃'],['sakura','樱粉'],['ink','水墨宣纸'],['ocean','海盐蓝']].map(function (st) {
                    var on = (state.uiTheme || 'fresh') === st[0];
                    return '<button style="' + (on ? S.btnViolet : S.btn) + 'padding:9px 15px;font-size:14px;" onclick="window.__gachaUiTheme(\'' + st[0] + '\')">' + st[1] + '</button>';
                }).join('') + '</div>' +
                '<div style="font-weight:700;margin-top:14px;">卡面美化风格</div><div style="display:flex;flex-wrap:wrap;gap:8px;margin:8px 0;">' +
                [['classic','经典'],['tarot','塔罗牌'],['magazine','杂志封面'],['scroll','古风卷轴'],['poster','电影海报'],['poker','扑克牌'],['polaroid','拍立得'],['neon','霓虹'],['letter','信笺'],['manga','少女漫画封面'],['scrap','手账拼贴'],['vogue','黑白杂志'],['ohayou','早安粉蓝'],['dark','暗序撕纸']].map(function (st) {
                    var on = (state.cardStyle || 'classic') === st[0];
                    return '<button style="' + (on ? S.btnPrimary : S.btn) + 'padding:9px 15px;font-size:14px;" onclick="window.__gachaCardStyle(\'' + st[0] + '\')">' + st[1] + '</button>';
                }).join('') + '</div>' +
                '<div style="margin:14px 0;"><button style="' + (state.fx !== false ? S.btnViolet : S.btn) + '" onclick="window.__gachaToggleFx()">抽卡动效：' + (state.fx !== false ? '开' : '关') + '</button></div>' +
                '<div style="margin:0 0 14px;background:rgba(255,255,255,.55);border-radius:16px;padding:14px;color:#243044;"><div style="font-weight:900;margin-bottom:8px;">概率与保底（自己拉）</div>' +
                'SSR概率 <b>' + (state.ssrRate!=null?state.ssrRate:3) + '%</b><input type="range" min="1" max="30" step="1" value="' + (state.ssrRate!=null?state.ssrRate:3) + '" style="width:100%;height:34px;" onchange="window.__gachaRate(\'ssrRate\',this.value)">' +
                'SR概率 <b>' + (state.srRate!=null?state.srRate:17) + '%</b><input type="range" min="5" max="60" step="1" value="' + (state.srRate!=null?state.srRate:17) + '" style="width:100%;height:34px;" onchange="window.__gachaRate(\'srRate\',this.value)">' +
                'SSR保底 <b>' + (state.pitySSRMax||50) + '抽</b><input type="range" min="10" max="100" step="5" value="' + (state.pitySSRMax||50) + '" style="width:100%;height:34px;" onchange="window.__gachaRate(\'pitySSRMax\',this.value)">' +
                'SR保底 <b>' + (state.pitySRMax||10) + '抽</b><input type="range" min="3" max="30" step="1" value="' + (state.pitySRMax||10) + '" style="width:100%;height:34px;" onchange="window.__gachaRate(\'pitySRMax\',this.value)">' +
                '<div style="font-size:13px;line-height:1.6;margin-top:6px;">初始稀有度标准：按聊天量排——聊得最多的前10%是SSR，接下来30%是SR，没聊过的是R；同一张抽到3次升SR、5次升SSR；详情页可手动改。</div></div>' +
                '<div style="margin:0 0 14px;"><div style="font-weight:700;margin-bottom:8px;">卡面+动效预览（点选立刻看）</div><div style="width:64%;margin:0 auto;">' + (cards.length ? cardFaceHtml({card:cards[0],rarity:'SSR',_i:0,isNew:false},false) : '') + '</div></div>' +
                '<div style="margin:0 0 14px;">动效选择：<button style="' + (state.fxStyle==='auto' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'auto\')">智能配套（按卡面）</button> <button style="' + (state.fxStyle!=='flip' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'rise\')">升起淡入（流畅）</button> <button style="' + (state.fxStyle==='flip' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'flip\')">自动翻牌</button> <button style="' + (state.fxStyle==='pop' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'pop\')">弹跳放大</button> <button style="' + (state.fxStyle==='fade' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'fade\')">柔和淡入</button> <button style="' + (state.fxStyle==='slide' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'slide\')">横滑入场</button> <button style="' + (state.fxStyle==='drop' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'drop\')">天降落卡</button> <button style="' + (state.fxStyle==='unroll' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'unroll\')">画卷展开</button> <button style="' + (state.fxStyle==='tear' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'tear\')">撕纸揭晓</button> <button style="' + (state.fxStyle==='unfold' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'unfold\')">折页展开</button> <button style="' + (state.fxStyle==='plane' ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxStyle(\'plane\')">纸飞机飞入</button><div style="margin-top:10px;">动效速度 <span id="gacha-speed-val">' + (state.fxSpeed||1).toFixed(1) + 'x</span>（左慢右快，拉完松手看预览）<input type="range" min="0.4" max="2.5" step="0.1" value="' + (state.fxSpeed||1) + '" style="width:100%;height:36px;" oninput="document.getElementById(\'gacha-speed-val\').textContent=Number(this.value).toFixed(1)+\'x\'" onchange="window.__gachaFxSpeed(Number(this.value))"></div><div style="margin-top:4px;">快捷：<button style="' + ((state.fxSpeed||1)===0.7 ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxSpeed(0.7)">慢（仪式感）</button> <button style="' + ((state.fxSpeed||1)===1 ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxSpeed(1)">中</button> <button style="' + ((state.fxSpeed||1)===1.5 ? S.btnViolet : S.btn) + '" onclick="window.__gachaFxSpeed(1.5)">快（流畅）</button></div></div>' +
                '<div style="display:flex;flex-wrap:wrap;gap:7px;margin:10px 0;">' +
                (state.apiPresets || []).map(function (pr, i) { return pr ? '<span style="display:inline-flex;gap:4px;align-items:center;"><button style="' + S.btn + '" onclick="window.__gachaApiPreset(' + i + ')">保存' + (i+1) + (pr.model ? '·' + esc(pr.model) : '') + '</button><button style="' + S.btn + 'padding:8px 10px;color:#e05a6b;" onclick="window.__gachaApiPresetDel(' + i + ')">删</button></span>' : ''; }).join('') +
                '<button style="' + S.btn + '" onclick="window.__gachaApiPresetAdd()">＋新增保存</button>' +
                '</div>' +
                '<div style="' + S.note + '">点保存1/2/3 把当前地址+Key+模型存成预设，再点一次切换（已存的会直接载入）。</div>' +
                '<label style="' + S.label + '">副 API 地址 Base URL（OpenAI 兼容，如 https://api.xxx.com/v1）</label>' +
                '<input style="' + S.input + '" type="text" id="gacha-api-base" value="' + esc(state.api.baseUrl) + '" placeholder="https://...">' +
                '<label style="' + S.label + '">API Key（只存在你这台设备里）</label>' +
                '<input style="' + S.input + '" type="text" autocomplete="off" id="gacha-api-key" value="' + esc(state.api.apiKey) + '" placeholder="sk-...">' +
                '<label style="' + S.label + '">模型名</label>' +
                '<div style="display:flex;gap:8px;align-items:flex-start;">' +
                '<input style="' + S.input + 'flex:1;" type="text" id="gacha-api-model" value="' + esc(state.api.model) + '" placeholder="模型 id">' +
                '<button style="' + S.btn + 'padding:11px 16px;" onclick="window.__gachaFetchModels(this)">拉取模型</button></div>' +
                '<div id="gacha-model-list"></div>' +
                '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px;">' +
                    '<button style="' + S.btnViolet + '" onclick="window.__gachaSaveApi()">保存设置</button>' +
                    '<button style="' + S.btn + '" onclick="window.__gachaTestApi(this)">测试连接</button>' +
                    '<button style="' + S.btn + '" onclick="window.__gachaClassifyAll(this)">批量AI分类全部卡</button>' +
                    
                    '<button style="' + S.btn + '" onclick="window.__gachaReset()">重置存档</button>' +
                    '<button style="' + S.btn + '" onclick="window.__gachaCheckUpdate(this)">检查更新</button><button style="' + S.btnViolet + '" onclick="window.__gachaSelfUpdate(this)">单独更新抽卡</button><span id="gacha-update-result" style="align-self:center;font-size:13px;color:#5a7a6a;"></span>' +
                '</div>' +
                '<div style="' + S.note + '">不填副 API 也能玩，人设精髓从卡里本地提取。填了之后详情页可点「AI 提炼人设」，结果会缓存。' +
                '概率 SSR 3% / SR 17% / R 80%，50 抽必出 SSR，10 抽必出 SR 或以上。版本 ' + VERSION + '</div>';
        }
        var results = '';
        if (lastResults.length === 1) {
            results = '<div style="max-width:260px;margin:14px auto 0;">' + cardFaceHtml(lastResults[0], true) + '</div>' +
                '<div style="text-align:center;' + S.note + '">点卡面看详情，决定了就点「就玩这张」</div>';
        } else if (lastResults.length > 1) {
            results = '<div style="display:flex;gap:14px;margin-top:16px;overflow-x:auto;padding:18px 6px 22px;scroll-snap-type:x mandatory;background:radial-gradient(circle at 50% 0%,rgba(87,75,144,.16),transparent 65%);border-radius:22px;">' +
                lastResults.map(function (r) { return '<div style="flex:0 0 64%;scroll-snap-align:center;">' + cardFaceHtml(r, false) + '</div>'; }).join('') + '</div>' +
                '<div style="text-align:center;' + S.note + '">点任意一张看详情</div>';
        } else {
            results = '<div style="text-align:center;line-height:1.9;padding:20px 8px 8px;opacity:.95;">' +
                '<svg viewBox="0 0 120 74" width="118" height="73" fill="none">' +
                '<rect x="14" y="16" width="40" height="54" rx="6" transform="rotate(-14 34 43)" fill="rgba(168,212,245,.28)" stroke="#a8d4f5" stroke-width="2"/>' +
                '<rect x="66" y="16" width="40" height="54" rx="6" transform="rotate(14 86 43)" fill="rgba(207,159,255,.28)" stroke="#cf9fff" stroke-width="2"/>' +
                '<rect x="40" y="8" width="40" height="56" rx="6" fill="rgba(255,210,77,.3)" stroke="#ffd24d" stroke-width="2"/>' +
                '<path d="M60 24l3.2 7.4 7.4 3.2-7.4 3.2L60 45.2l-3.2-7.4-7.4-3.2 7.4-3.2z" fill="#ffd24d"/></svg>' +
                '<div>卡池里有 <b>' + cards.length + '</b> 张你的角色卡</div>' +
                '<div style="opacity:.8;font-size:14px;">抽一张，决定今天玩谁</div></div>';
        }
        var tagCounts2 = {};
            cards.forEach(function (c) { var sm = state.summaries[c.id]; ((sm && sm.tags) || []).forEach(function (t) { tagCounts2[t] = (tagCounts2[t] || 0) + 1; }); });
            var poolTags = Object.keys(tagCounts2).sort(function (a, b) { return tagCounts2[b] - tagCounts2[a]; }).slice(0, 14);
            var poolBar = '<div style="' + S.note + 'margin:12px 0 6px;">选卡池抽：大池 / BG池 / BL池 / GL池 / 多人群像池 / 题材人设池（分类后出现）：</div><div style="display:flex;flex-wrap:wrap;gap:7px;">' +
                '<button style="' + (drawPool ? S.btn : S.btnViolet) + 'padding:8px 14px;font-size:14px;" onclick="window.__gachaDrawPool(\'\')">大池 ' + cards.length + '</button>' +
                poolTags.map(function (t) {
                    return '<button style="' + (drawPool === t ? S.btnPrimary : S.btn) + 'padding:8px 14px;font-size:14px;" onclick="window.__gachaDrawPool(\'' + esc(t).replace(/'/g, "\\'") + '\')">' + esc(t) + '池 ' + tagCounts2[t] + '</button>';
                }).join('') + '</div>';
            return '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px;">' +
            '<button style="' + S.btnViolet + 'padding:13px 8px;" onclick="window.__gachaDraw(1)">单抽<div style="font-size:12px;font-weight:400;opacity:.9;margin-top:2px;">命运一抽</div></button>' +
            '<button style="' + S.btnPrimary + 'padding:13px 8px;" onclick="window.__gachaDrawCustom()">抽 ' + state.drawCount + ' 张<div style="font-size:12px;font-weight:400;opacity:.92;margin-top:2px;">一次看个够</div></button></div>' +
            '<div style="display:flex;flex-wrap:wrap;gap:7px;justify-content:center;margin-top:10px;">' +
                [1,3,5,10,20,30].map(function (n) { var on = state.drawCount === n; return '<button style="' + (on ? S.btnPrimary : S.btn) + 'padding:7px 14px;font-size:14px;" onclick="window.__gachaSetCount(' + n + ')">抽' + n + '张</button>'; }).join('') +
                '<input id="gacha-count2" type="number" min="1" max="50" placeholder="自定义" style="width:76px;padding:7px 10px;border-radius:12px;border:1px solid rgba(140,190,165,.55);font-size:14px;">' +
                '<button style="' + S.btn + 'padding:7px 12px;font-size:14px;" onclick="window.__gachaSetCount(parseInt(document.getElementById(\'gacha-count2\').value,10)||10)">定</button></div>' +
                '<div style="text-align:center;font-size:13px;opacity:.75;margin-top:6px;">现在每次抽 ' + state.drawCount + ' 张，点上面就能改（1~50）</div>' + results + poolBar;
    }

    function openPanel() {
        try {
            var cards = readCards();
            var old = hostDoc.getElementById('gacha-overlay'); var _oldModal = hostDoc.getElementById('gacha-modal'); var _scrollTop = _oldModal ? _oldModal.scrollTop : 0;
            var ownedCount = cards.filter(function (c) { return state.owned[c.id]; }).length;
            var overlay = old || hostDoc.createElement('div');
            overlay.id = 'gacha-overlay';
            overlay.setAttribute('style', S.overlay);
            overlay.innerHTML =
                '<div id="gacha-modal" style="' + S.modal + themeModal() + '">' + ((state.uiTheme==='night') ? '<style>#gacha-modal{color:#ffffff!important}#gacha-modal button{color:#243044!important}#gacha-modal .gacha-lightbox{color:#243044!important}#gacha-modal input,#gacha-modal textarea,#gacha-modal select{background:rgba(255,255,255,.12)!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border-color:rgba(170,190,255,.45)!important}#gacha-modal ::placeholder{color:rgba(230,238,255,.65)}</style>' : '') +
                    '<div style="display:flex;justify-content:space-between;align-items:flex-start;">' +
                        '<div><div style="' + S.title + '">角色卡抽卡 <span style="font-size:12px;color:#8aa89a;font-weight:600;">v' + VERSION + '</span></div>' +
                        '<div style="font-size:13px;opacity:.78;margin-top:3px;">卡太多不知道玩哪张？命运替你选一张</div></div>' +
                        '<button style="width:42px;height:42px;flex:none;border-radius:50%;border:1px solid rgba(140,190,165,.5);background:#fff;color:#c0392b!important;font-size:20px;font-weight:700;line-height:1;" onclick="window.__gachaClose()">×</button>' +
                    '</div>' +
                    '<div style="margin-top:10px;">' +
                        
                        '<span style="' + S.chip + '">卡池 ' + cards.length + ' 张</span>' +
                        '<span style="' + S.chip + '">已收集 ' + ownedCount + '/' + cards.length + '</span>' +
                        '<span style="' + S.chip + '">SSR保底 ' + state.pitySSR + '/50</span>' +
                    '</div>' +
                    '<div style="display:flex;gap:4px;margin:10px 0 6px;padding:4px;border-radius:999px;background:rgba(255,255,255,.65);border:1px solid rgba(140,190,165,.4);">' +
                        [['draw', '抽卡'], ['owned', '收藏'], ['pool', '卡池'], ['classify', '分类'], ['memes', '梗池'], ['settings', '设置']].map(function (t) {
                            return '<button style="' + (tab === t[0] && !detailCard ? S.tabActive : S.tabBtn) +
                                '" onclick="window.__gachaTab(\'' + t[0] + '\')">' + t[1] + '</button>';
                        }).join('') +
                    '</div>' +
                    bodyHtml(cards) +
                    '<button style="width:100%;margin-top:18px;padding:14px;border-radius:16px;border:1px solid rgba(140,190,165,.55);background:rgba(255,255,255,.85);color:#3d5a4c;font-size:16px;font-weight:700;" onclick="window.__gachaClose()">关闭抽卡</button>' +
                '</div>';
            overlay.addEventListener('click', function (e) {
                if (e.target === overlay) overlay.remove();
            });
            if (!old) hostDoc.body.appendChild(overlay); var _newModal = hostDoc.getElementById('gacha-modal'); if (_newModal && _scrollTop) _newModal.scrollTop = _scrollTop;
            var oldSpread = hostDoc.getElementById('gacha-spread'); if (oldSpread) oldSpread.remove();
            if (spreadNeed > 0) { overlay.style.display = 'none'; var sp = hostDoc.createElement('div'); sp.id = 'gacha-spread'; sp.setAttribute('style','position:fixed;left:0;top:0;width:100vw;height:100vh;z-index:2147483001;background:#f6ead9;overflow-y:auto;'); sp.innerHTML = spreadHtml(); hostDoc.body.appendChild(sp); }
        } catch (e) {
            toast('面板打开失败：' + e.message, 'error');
            console.error('[角色卡抽卡]', e);
        }
    }

    var spreadNeed = 0, spreadResults = [], spreadPicked = {}, memeCat = '全部', wheelDeg = 0, wheelSpinning = false;
    hostWindow.__gachaLogs = hostWindow.__gachaLogs || [];
    function glog(msg) { var t = new Date(); hostWindow.__gachaLogs.push(('0'+t.getHours()).slice(-2)+':'+('0'+t.getMinutes()).slice(-2)+':'+('0'+t.getSeconds()).slice(-2)+' '+msg); if (hostWindow.__gachaLogs.length > 200) hostWindow.__gachaLogs.shift(); var el = hostDoc.getElementById('gacha-log'); if (el) { el.textContent = hostWindow.__gachaLogs.join('\n'); el.scrollTop = el.scrollHeight; } }
    hostWindow.__gachaBulkManual = function (mode) { var pend = readCards().filter(function(c){ var t=state.summaries[c.id]&&state.summaries[c.id].tags; return !t || !t.some(function(x){return ['BG','BL','GL','多人群像','系统工具卡'].indexOf(x)>=0;}); }); pend.forEach(function(c){ var old=state.summaries[c.id]||{}; var tags=old.tags||[]; if(mode==='bg' && tags.indexOf('BG')<0) tags.unshift('BG'); if(mode==='local'){ var text=c.name+' '+(c.tags||[]).join(' '); if(/双男主|耽美|\bBL\b/.test(text)) tags.unshift('BL'); else if(/百合|双女主|\bGL\b/.test(text)) tags.unshift('GL'); else if(/群像|多人/.test(text)) tags.unshift('多人群像'); else if(/系统|工具|助手/.test(text)) tags.unshift('系统工具卡'); else tags.unshift('BG'); [['甜宠',/甜|宠/],['酸涩',/酸涩|暗恋/],['虐恋',/虐/],['古风',/古风|江湖|王爷|皇帝|将军|仙/],['校园',/校园|学校|学长/],['豪门',/豪门|总裁|联姻/],['病娇',/病娇|占有/],['追妻火葬场',/追妻|火葬场/]].forEach(function(r){ if(r[1].test(text)&&tags.indexOf(r[0])<0&&tags.length<4) tags.push(r[0]); }); } state.summaries[c.id]={title:old.title||'',essence:old.essence||'',keywords:old.keywords||[],tags:tags.slice(0,4)}; }); save(); toast(pend.length?('已批量补分 '+pend.length+' 张'):'没有失败卡，全部已分类'); openPanel(); };
        hostWindow.__gachaManualTag = function (id, tag) { var old = state.summaries[id] || {}; var tags = old.tags || []; if (tags.indexOf(tag) < 0) tags.push(tag); state.summaries[id] = {title: old.title||'', essence: old.essence||'', keywords: old.keywords||[], tags: tags}; save(); toast('已人工分类：' + tag); openPanel(); };
        hostWindow.__gachaShowLog = function () { var el = hostDoc.getElementById('gacha-log'); if (el) { el.style.display = el.style.display === 'none' ? 'block' : 'none'; el.textContent = hostWindow.__gachaLogs.join('\n') || '暂无日志'; el.scrollTop = el.scrollHeight; } };
    function draw(times, append) {
        var cards = readCards();
        if (drawPool) {
            var inPool = cards.filter(function (c) {
                var sum = state.summaries[c.id];
                var ts = (sum && sum.tags && sum.tags.length) ? sum.tags : c.tags;
                return ts.indexOf(drawPool) >= 0;
            });
            if (inPool.length) cards = inPool;
            else toast('「' + drawPool + '池」还没有卡，先批量分类', 'warning');
        }
        if (!cards.length) { toast('没有读到角色卡', 'warning'); openPanel(); revealFx(); return; }
        if (!append && times > cards.length) {
            toast('「' + (drawPool || '大') + '池」只有 ' + cards.length + ' 张，这次自动抽 ' + cards.length + ' 张不重复。想抽满 ' + times + ' 张可以换大池或别的标签池', 'warning');
            times = cards.length;
        }
        var byRarity = { SSR: [], SR: [], R: [] };
        cards.forEach(function (c) { byRarity[rarityOf(c)].push(c); });
        if (!append) lastResults = [];
        for (var i = 0; i < times; i++) {
            var rarity;
            if (state.pitySSR + 1 >= (state.pitySSRMax||50)) rarity = 'SSR';
            else {
                var roll = Math.random();
                var ssrR=(state.ssrRate!=null?state.ssrRate:3)/100, srR=(state.srRate!=null?state.srRate:17)/100; rarity = roll < ssrR ? 'SSR' : (roll < ssrR+srR ? 'SR' : 'R');
                if (rarity === 'R' && state.pitySR + 1 >= (state.pitySRMax||10)) rarity = 'SR';
            }
            var pool = byRarity[rarity];
            if (!pool.length) {
                var order = ['SSR', 'SR', 'R'];
                for (var j = 0; j < order.length; j++) {
                    if (byRarity[order[j]].length) { rarity = order[j]; pool = byRarity[rarity]; break; }
                }
            }
            var pickIdx = Math.floor(Math.random() * pool.length); var card = pool[pickIdx]; if (!append) pool.splice(pickIdx, 1);
            var isNew = !state.owned[card.id];
            state.owned[card.id] = (state.owned[card.id] || 0) + 1;
            state.pitySSR = rarity === 'SSR' ? 0 : state.pitySSR + 1;
            state.pitySR = rarity === 'R' ? state.pitySR + 1 : 0;
            state.total++;
            lastResults.push({ card: card, rarity: rarity, isNew: isNew, _i: lastResults.length });
        }
        save();
        tab = 'draw'; detailCard = null;
        openPanel();
        setTimeout(function(){ var pend=lastResults.length; if(!pend)return; lastResults.forEach(function(r){ enrichCard(r.card, function(){ if(--pend<=0 && hostDoc.getElementById('gacha-overlay') && !detailCard){ lastResults.forEach(function(x){x._i=null;}); openPanel(); } }); }); },900);
        if (state.api.auto && state.api.baseUrl && state.api.model) {
            var seen = {};
            lastResults.forEach(function (r) {
                if (!seen[r.card.id] && !state.summaries[r.card.id]) {
                    seen[r.card.id] = true;
                    aiSummarize(r.card, function (summary) {
                        if (summary && hostDoc.getElementById('gacha-overlay')) openPanel();
                    });
                }
            });
        }
    }

    // ---------- 全局函数（内联 onclick 用，最稳） ----------
    hostWindow.__gachaOpen = function () { tab = 'draw'; detailCard = null; openPanel(); };
    hostWindow.__gachaClose = function () {
        var o = hostDoc.getElementById('gacha-overlay');
        if (o) o.remove();
    };
    hostWindow.__gachaTab = function (t) { tab = t; detailCard = null; openPanel(); };
    var detailHistory = [];
    hostWindow.__gachaBack = function () { detailCard = null; detailHistory = []; openPanel(); };
    hostWindow.__gachaPrev = function () {
        var prev = detailHistory.pop();
        if (!prev) { toast('没有上一张了'); return; }
        detailCard = prev; openPanel();
        enrichCard(detailCard, function () { if (detailCard) openPanel(); });
    };
    hostWindow.__gachaSwap = function () {
        var cards = readCards();
        if (cards.length < 2) return;
        if (detailCard) detailHistory.push(detailCard);
        var next = detailCard;
        while (next === detailCard) next = cards[Math.floor(Math.random() * cards.length)];
        detailCard = next; openPanel();
        enrichCard(detailCard, function () { if (detailCard) openPanel(); });
    };
    hostWindow.__gachaDraw = function (times) { draw(times); };
    hostWindow.__gachaUiTheme = function (st) { state.uiTheme = st; saveState(); openPanel(); };
    hostWindow.__gachaShowMore = function () { hostWindow.__gachaListLimit = (hostWindow.__gachaListLimit||100) + 100; openPanel(); };
    hostWindow.__gachaCardStyle = function (st) { state.cardStyle = st; saveState(); openPanel(); toast('卡面风格已切换，抽一张看看'); };
    hostWindow.__gachaToggleFx = function () { state.fx = state.fx === false ? true : false; saveState(); openPanel(); };
    hostWindow.__gachaFxStyle = function (v) { state.fxStyle = v; state.fx = true; saveState(); openPanel(); };
    hostWindow.__gachaRate = function (k, v) { state[k] = Number(v); save(); openPanel(); };
        hostWindow.__gachaFxSpeed = function (v) { state.fxSpeed = v; saveState(); openPanel(); };
    hostWindow.__gachaDrawPool = function (t) { drawPool = t; openPanel(); if (t) toast('已切换到「' + t + '池」，抽卡只出这个分类'); };
    function revealFx() {
        if (state.fx === false && state.fxUserOff) return;
        var els = hostDoc.querySelectorAll('.gacha-fx-card,.gacha-fx-ssr');
        els.forEach(function (el, i) {
            el.style.willChange = 'transform,opacity';
            var anim = el.animate([
                { transform: 'perspective(900px) rotateY(82deg) translateY(46px) scale(.78)', opacity: 0, filter: 'brightness(1.6) saturate(1.3)' },
                { transform: 'perspective(900px) rotateY(-8deg) translateY(-12px) scale(1.22)', opacity: 1, offset: 0.5, boxShadow: '0 24px 60px rgba(255,176,58,.55)' },
                { transform: 'perspective(900px) rotateY(3deg) translateY(-6px) scale(1.04)', opacity: 1, offset: 0.72 },
                { transform: 'perspective(900px) rotateY(0deg) translateY(0) scale(1)', opacity: 1, filter: 'brightness(1)' },
            ], { duration: 1250, delay: i * 340, easing: 'cubic-bezier(.22,.9,.28,1)', fill: 'backwards' });
            anim.onfinish = function () { el.style.willChange = ''; };
        });
    }
    function spreadHtml() {
        var backs = '';
        for (var i = 0; i < 22; i++) {
            var sel = !!spreadPicked[i];
            backs += '<div class="gacha-back" onclick="window.__gachaPick(' + i + ')" style="animation-delay:' + (i * 0.045) + 's;aspect-ratio:0.58;border-radius:8px;cursor:pointer;background-image:url(' + TAROT_BACK + ');background-size:cover;background-position:center;border:2px solid ' + (sel ? '#c9a45c' : 'rgba(201,164,92,.35)') + ';box-shadow:' + (sel ? '0 14px 24px rgba(160,120,50,.45),0 0 0 3px rgba(232,200,119,.55)' : '0 4px 10px rgba(120,90,50,.18)') + ';transform:' + (sel ? 'translateY(-12px) scale(1.05)' : 'none') + ';transition:transform .3s cubic-bezier(.22,.9,.28,1),box-shadow .3s;opacity:' + (sel ? '1' : '.92') + ';"></div>';
        }
        return '<style>@keyframes gachaDeal{from{opacity:0;transform:translateY(46px) rotate(-4deg) scale(.85)}to{opacity:1}}.gacha-back{animation:gachaDeal .55s cubic-bezier(.22,.9,.28,1) backwards}@keyframes gachaFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}</style>' +
            '<div style="position:relative;width:100%;min-height:100%;background:radial-gradient(120% 90% at 50% 0%,#2a2148 0%,#171233 55%,#0d0a24 100%);padding:52px 14px 30px;text-align:center;">' +
            '<button onclick="window.__gachaSpreadClose()" style="position:absolute;top:14px;right:14px;width:42px;height:42px;border-radius:50%;border:1px solid rgba(160,130,90,.5);background:rgba(255,255,255,.08);color:#e8c877;font-size:20px;cursor:pointer;">×</button>' +
            '<div style="color:#e8c877;font-size:21px;font-weight:800;letter-spacing:10px;font-family:Georgia,serif;text-shadow:0 0 22px rgba(232,200,119,.5);">命运牌阵</div>' +
            '<div style="color:#b8c0e0;font-size:13px;margin:8px 0 14px;letter-spacing:2px;">静心默念，凭直觉选 ' + spreadNeed + ' 张</div>' +
            '<div style="display:flex;gap:8px;justify-content:center;margin-bottom:14px;">' + [1,3,5,10].map(function(n){return '<button onclick="window.__gachaSpreadNeed('+n+')" style="padding:7px 16px;border-radius:999px;border:1px solid #c9a45c;background:'+(spreadNeed===n?'linear-gradient(135deg,#e8c877,#c9a45c)':'rgba(255,255,255,.06)')+';color:'+(spreadNeed===n?'#171233':'#e8c877')+';font-size:14px;font-weight:700;">抽'+n+'张</button>';}).join('') + '</div>' +
            
            '<div style="display:grid;grid-template-columns:repeat(11,1fr);gap:6px;max-width:460px;margin:0 auto;">' + backs + '</div>' +
            '<button onclick="window.__gachaReveal()" style="margin-top:20px;padding:14px 44px;border-radius:999px;border:none;background:linear-gradient(135deg,#e8c877,#c9a45c);color:#fff;font-size:17px;font-weight:800;letter-spacing:3px;box-shadow:0 10px 24px rgba(201,164,92,.45);animation:gachaFloat 2.4s ease-in-out infinite;">揭晓命运（' + Object.keys(spreadPicked).length + '/' + spreadNeed + '）</button>' +
            '<div style="color:#8b93b8;font-size:12px;margin-top:10px;letter-spacing:2px;">点牌选中，再点一次放回去</div>' +
            (spreadResults.length ? '<div style="display:flex;gap:14px;overflow-x:auto;padding:16px 6px 20px;scroll-snap-type:x mandatory;">' + spreadResults.map(function (r) { return '<div style="flex:0 0 62%;scroll-snap-align:center;text-align:left;">' + cardFaceHtml(r, false) + '</div>'; }).join('') + '</div>' : '') + '</div>';
    }
    hostWindow.__gachaMemeCat = function (c) { memeCat = c; openPanel(); };
    hostWindow.__gachaWheel = function () {
        if (wheelSpinning) return;
        var all = allMemes();
        var idxs = all.map(function(m,i){return i;}).filter(function(i){return memeInCat(all[i], memeCat);});
        if (!idxs.length) { toast('这个池子还没有梗', 'warning'); return; }
        wheelSpinning = true;
        wheelDeg += 1080 + Math.floor(Math.random()*360);
        openPanel();
        var pick = idxs[Math.floor(Math.random()*idxs.length)];
        setTimeout(function(){ wheelSpinning = false; hostWindow.__gachaSurprise(pick); }, 2000);
    };
    hostWindow.__gachaSpread = function () {
        spreadNeed = Math.min(state.drawCount || 3, 10);
        spreadResults = []; lastResults = []; spreadPicked = {};
        tab = 'draw'; detailCard = null; openPanel();
    };
    hostWindow.__gachaSpreadClose = function () { spreadNeed = 0; openPanel(); };
    hostWindow.__gachaSpreadNeed = function (n) { spreadNeed = n; spreadPicked = {}; spreadResults = []; lastResults = []; openPanel(); };
    hostWindow.__gachaPick = function (i) {
        if (spreadPicked[i]) delete spreadPicked[i];
        else {
            if (Object.keys(spreadPicked).length >= spreadNeed) { toast('已经选满 ' + spreadNeed + ' 张了，点一张已选的放回去再换', 'warning'); return; }
            spreadPicked[i] = true;
        }
        openPanel();
    };
    hostWindow.__gachaReveal = function () {
        var n = Object.keys(spreadPicked).length;
        if (!n) { toast('先点几张牌选中', 'warning'); return; }
        draw(n, false);
        spreadResults = lastResults.slice();
        spreadPicked = {};
        toast('命运已揭晓，点右上角×返回');
        openPanel(); revealFx();
    };
    hostWindow.__gachaDrawCustom = function () { draw(state.drawCount || 10); };
    hostWindow.__gachaSetCount = function (n) { state.drawCount = Math.max(1, Math.min(50, n)); save(); openPanel(); };
    hostWindow.__gachaDetail = function (id) {
        var cards = readCards();
        for (var i = 0; i < cards.length; i++) {
            if (cards[i].id === id) { detailCard = cards[i]; break; }
        }
        openPanel();
        if (detailCard) enrichCard(detailCard, function () { if (detailCard) openPanel(); });
    };
    hostWindow.__gachaPlay = function () {
        if (!detailCard) return;
        var card = detailCard;
        hostWindow.__gachaClose();
        var done = false;
        try {
            var ctx = hostWindow.SillyTavern.getContext();
            if (ctx && typeof ctx.selectCharacterById === 'function') {
                ctx.selectCharacterById(card.index);
                done = true;
            }
        } catch (e) {}
        if (!done) {
            try {
                if (typeof triggerSlash === 'function') { triggerSlash('/go ' + card.name); done = true; }
            } catch (e) {}
        }
        toast(done ? '已切换到「' + card.name + '」，开玩吧' : '抽中了「' + card.name + '」，在角色列表搜这个名字打开她',
            done ? 'success' : 'warning');
    };
    hostWindow.__gachaAi = function (btn) {
        if (!detailCard) return;
        if (!state.api.baseUrl || !state.api.model) {
            toast('先去设置页填副 API 地址和模型', 'warning');
            tab = 'settings'; detailCard = null; openPanel();
            return;
        }
        if (btn) { btn.disabled = true; btn.textContent = '提炼中…'; }
        aiSummarize(detailCard, function (summary, err) {
            if (summary) { toast('提炼完成'); openPanel(); }
            else {
                toast('提炼失败：' + (err || '检查副 API 设置'), 'error');
                if (btn) { btn.disabled = false; btn.textContent = 'AI 提炼人设'; }
            }
        });
    };
    function readApiForm() {
        var base = hostDoc.getElementById('gacha-api-base');
        var key = hostDoc.getElementById('gacha-api-key');
        var model = hostDoc.getElementById('gacha-api-model');
        var auto = hostDoc.getElementById('gacha-api-auto');
        state.api = {
            baseUrl: base ? base.value.trim() : (state.api.baseUrl || ''),
            apiKey: key ? key.value.trim() : (state.api.apiKey || ''),
            model: model ? model.value.trim() : (state.api.model || ''),
            auto: auto ? auto.checked : false,
        };
        save();
    }
    hostWindow.__gachaCheckUpdate = function (btn) {
        var out = hostDoc.getElementById('gacha-update-result');
        if (btn) btn.textContent = '检查中...';
        if (out) out.textContent = '正在查最新版...';
        var urls = [
            'https://api.github.com/repos/1066952783-coder/SillyTavern-Character-Gacha/contents/gacha-main.js?ref=main',
            'https://raw.githubusercontent.com/1066952783-coder/SillyTavern-Character-Gacha/main/gacha-main.js',
            'https://cdn.jsdelivr.net/gh/1066952783-coder/SillyTavern-Character-Gacha@main/gacha-main.js',
            'https://raw.githack.com/1066952783-coder/SillyTavern-Character-Gacha/main/gacha-main.js',
            'https://gh-proxy.com/https://raw.githubusercontent.com/1066952783-coder/SillyTavern-Character-Gacha/main/gacha-main.js'
        ];
        function done(msg) { if (btn) btn.textContent = '检查更新'; if (out) out.textContent = msg; toast(msg); }
        function tryUrl(i) {
            if (i >= urls.length) { done('检查失败：网络连不上，当前 v' + VERSION); return; }
            var ctrl = null; try { ctrl = new AbortController(); setTimeout(function(){ try{ctrl.abort();}catch(e){} }, 8000); } catch (e) {}
            fetch(urls[i] + (urls[i].indexOf('api.github')>-1?'&t=':'?t=') + Date.now(), { signal: ctrl ? ctrl.signal : undefined, headers: urls[i].indexOf('api.github')>-1 ? {Accept:'application/vnd.github.raw'} : undefined }).then(function(r){ return r.text(); }).then(function(code){
                var m = code.match(/VERSION\s*=\s*'([0-9.]+)'/);
                if (!m) { tryUrl(i + 1); return; }
                if (m[1] === VERSION && i + 1 < urls.length) { tryUrl(i + 1); return; } done(m[1] === VERSION ? '当前 v' + VERSION + '，已是最新版' : '当前 v' + VERSION + '，最新 v' + m[1] + '，点设置页单独更新抽卡');
            }).catch(function(){ tryUrl(i + 1); });
        }
        tryUrl(0);
    };
    hostWindow.__gachaSelfUpdate = function (btn) {
        var out = hostDoc.getElementById('gacha-update-result');
        if (btn) btn.textContent = '更新中...';
        if (out) out.textContent = '正在拉最新版...';
        var urls = [
            'https://api.github.com/repos/1066952783-coder/SillyTavern-Character-Gacha/contents/gacha-main.js?ref=main',
            'https://raw.githubusercontent.com/1066952783-coder/SillyTavern-Character-Gacha/main/gacha-main.js',
            'https://cdn.jsdelivr.net/gh/1066952783-coder/SillyTavern-Character-Gacha@main/gacha-main.js',
            'https://raw.githack.com/1066952783-coder/SillyTavern-Character-Gacha/main/gacha-main.js',
            'https://gh-proxy.com/https://raw.githubusercontent.com/1066952783-coder/SillyTavern-Character-Gacha/main/gacha-main.js'
        ];
        function fail() { if (btn) btn.textContent = '单独更新抽卡'; if (out) out.textContent = '更新失败：网络连不上，当前 v' + VERSION; toast('更新失败：网络连不上', 'error'); }
        function tryUrl(i) {
            if (i >= urls.length) { fail(); return; }
            var ctrl = null; try { ctrl = new AbortController(); setTimeout(function(){ try{ctrl.abort();}catch(e){} }, 10000); } catch (e) {}
            fetch(urls[i] + (urls[i].indexOf('api.github')>-1?'&t=':'?t=') + Date.now(), { signal: ctrl ? ctrl.signal : undefined, headers: urls[i].indexOf('api.github')>-1 ? {Accept:'application/vnd.github.raw'} : undefined }).then(function(r){ return r.text(); }).then(function(code){
                var m = code.match(/VERSION\s*=\s*'([0-9.]+)'/);
                if (!m) { tryUrl(i + 1); return; }
                function verCmp(a,b){var x=a.split('.').map(Number),y=b.split('.').map(Number);for(var i=0;i<3;i++){if((x[i]||0)!==(y[i]||0))return (x[i]||0)-(y[i]||0);}return 0;} if (verCmp(m[1], VERSION) <= 0) { if (i + 1 < urls.length) { tryUrl(i + 1); return; } if (btn) btn.textContent = '单独更新抽卡'; if (out) out.textContent = '已是最新版 v' + VERSION; toast('已是最新版 v' + VERSION); return; }
                try { localStorage.setItem('gacha_main_cache', code); } catch (e) {}
                toast('已更新到 v' + m[1] + '，正在刷新面板');
                try{var ov=hostDoc.getElementById('gacha-overlay');if(ov)ov.remove();}catch(e){}
                (0, eval)(code);
            }).catch(function(){ tryUrl(i + 1); });
        }
        tryUrl(0);
    };
    hostWindow.__gachaSaveApi = function () { readApiForm(); toast('设置已保存'); };
    hostWindow.__gachaApiPreset = function (i) {
        state.apiPresets = state.apiPresets || [];
        if (!state.apiPresets[i]) { toast('这个保存是空的', 'warning'); return; }
        state.api = JSON.parse(JSON.stringify(state.apiPresets[i]));
        save(); toast('已切换到保存' + (i+1) + '：' + (state.api.model || '')); openPanel();
    };
    hostWindow.__gachaApiPresetDel = function (i) { (state.apiPresets||[]).splice(i,1); save(); toast('已删除保存' + (i+1)); openPanel(); };
    hostWindow.__gachaApiPresetAdd = function () { readApiForm(); state.apiPresets = state.apiPresets || []; state.apiPresets.push(JSON.parse(JSON.stringify(state.api))); save(); toast('已新增保存' + state.apiPresets.length); openPanel(); };
    hostWindow.__gachaFollowMain = function () {
        try {
            var ctx = hostWindow.SillyTavern.getContext();
            var oai = hostWindow.oai_settings || (ctx && ctx.oai_settings) || {};
            var base = oai.custom_url || oai.reverse_proxy || '';
            var model = oai.custom_model || oai.openai_model || '';
            if (base) { state.api.baseUrl = base; if (model) state.api.model = model; save(); toast('已跟随主模型：' + model); openPanel(); }
            else toast('读不到酒馆主接口（可能不是自定义接口），请手动填或用保存预设', 'warning');
        } catch (e) { toast('读取主模型失败：' + e.message, 'error'); }
    };
    hostWindow.__gachaPoolRarity = function (r) { poolRarity = r; openPanel(); };

    var MEME_CATS = [
        { name: '全部', keys: [] },
        { name: '酸涩狗血池', keys: ['酸涩','追妻','替身','白月光','带球','失忆','破镜','虐'] },
        { name: '甜宠治愈池', keys: ['甜宠','日常','青梅','救赎','先婚','暗恋','双向'] },
        { name: '疯批强制池', keys: ['病娇','强制','疯批','黑化','占有'] },
        { name: '爽文逆袭池', keys: ['重生','真假','退婚','马甲','万人迷','读心'] },
        { name: '修罗场池', keys: ['修罗场','年上','悬疑','美强惨'] },
        { name: '古风仙侠池', keys: ['古风','仙侠','宫廷','江湖','师徒','权谋'] },
        { name: '校园青春池', keys: ['校园','青梅','师生','暗恋'] },
        { name: '娱乐圈池', keys: ['娱乐圈','偶像','影帝','综艺'] },
        { name: '末世科幻池', keys: ['末世','科幻','星际','系统','穿越'] },
        { name: '豪门职场池', keys: ['豪门','职场','契约','年上','年下'] }
    ];
    function memeInCat(m, cat) {
        if (!cat || cat === '全部') return true;
        var c = MEME_CATS.filter(function(x){return x.name===cat;})[0];
        if (!c) return true;
        return c.keys.some(function(k){ return (m.tag+' '+m.name).indexOf(k) >= 0; });
    }
    var MEMES = [
        { tag: '追妻火葬场', name: '追妻火葬场：他跪在雨里求你回头', opening: '雨下得很大。他站在你楼下，浑身湿透，手里还攥着你落下的那把伞。「我知道错了。」他的声音哑得不成样子，「你能不能……再给我一次机会？」' },
        { tag: '酸涩', name: '酸涩拉扯：差一点就说出口的喜欢', opening: '他把热牛奶推到你面前，状似随意地问：「他对你好吗？」你抬头，正撞进他来不及收回去的眼神里。有些话，差一点就说出口了。' },
        { tag: '破镜重圆', name: '破镜重圆：多年后在便利店重逢', opening: '凌晨的便利店，你伸手去拿最后一盒草莓牛奶，另一只手同时覆了上来。「好久不见。」他笑得和当年一模一样，只是眼底多了些你看不懂的东西。' },
        { tag: '先婚后爱', name: '先婚后爱：契约夫妻的第一个清晨', opening: '你醒来时，他已经系着围裙站在厨房里。见你愣在门口，他耳尖微红地别开脸：「看什么，契约里写了要一起吃早餐。」' },
        { tag: '病娇', name: '病娇占有：他记得你所有的习惯', opening: '「你今天换了洗发水。」他凑近你颈侧，声音轻得像叹息，「为什么不告诉我？我不喜欢你身上有我不知道的味道。」' },
        { tag: '甜宠', name: '甜宠日常：他把你宠成了小废物', opening: '你刚伸手，他已经把剥好的虾放进你碗里，顺手擦掉你嘴角的酱汁。「慢点吃，」他无奈又纵容，「没人跟你抢。」' },
        { tag: '救赎', name: '双向救赎：黑暗里伸过来的手', opening: '所有人都说他没救了。只有你蹲下来，朝他伸出手：「跟我走吧。」他盯着那只手看了很久，久到你以为他会拒绝。' },
        { tag: '青梅竹马', name: '青梅竹马：他从小就把你划进他的地盘', opening: '「你又跟他一起回家？」他堵在巷口，校服外套搭在肩上，语气酸得藏不住，「小时候说好只跟我走的，忘了？」' },
        { tag: '年上', name: '年上克制：他把喜欢藏进分寸里', opening: '他替你拉开车门，手掌虚虚护在你头顶。「小朋友，」他低声说，「下次别一个人等到这么晚。」' },
        { tag: '强制爱', name: '强制爱：他把门反锁了', opening: '门锁咔哒一声。他一步步逼近，把你困在墙与他的臂弯之间：「跑啊。跑了这么多次，哪次不是自己回来？」' },
        { tag: '日常', name: '治愈日常：一起去买菜的傍晚', opening: '夕阳把影子拉得很长。他拎着购物袋，另一只手自然地牵住你：「今晚想吃什么？我学了新菜。」' },
        { tag: '悬疑', name: '悬疑开局：他知道你昨晚去了哪', opening: '「昨晚十一点，你在城西。」他把照片推到你面前，目光沉沉，「现在，告诉我你到底在查什么。」' },
        { tag: '替身', name: '替身文学：他透过你看另一个人', opening: '他醉后攥住你的手腕，喃喃喊着另一个名字。你抽回手，笑得比哭还难看：「看清楚，我不是她。」' },
        { tag: '白月光', name: '白月光回国：修罗场开局', opening: '机场广播响起时，他下意识松开了牵着你的手。那个女人站在不远处，笑着朝他挥手——你第一次知道，原来自己一直是备选。' },
        { tag: '带球跑', name: '带球跑：五年后他堵住了你', opening: '小团子抱着你的腿喊妈妈。男人站在三步外，眼神从孩子移到你脸上，声音发紧：「解释一下。谁的？」' },
        { tag: '失忆', name: '失忆梗：他只记得爱你', opening: '医生说他什么都忘了。他却精准地握住你的手，皱眉问：「你哭什么？谁欺负你了？」' },
        { tag: '重生', name: '重生复仇：这一世换我护你', opening: '睁开眼回到三年前，他站在你面前完好无损。你扑过去抱住他，哽咽着说：「这次，换我来保护你。」' },
        { tag: '真假千金', name: '真假千金：宴会上的对峙', opening: '满堂宾客注视下，她挽着你父母的手臂笑得得体。你端着酒杯站在角落，听见有人小声说：「这才是真千金啊。」' },
        { tag: '退婚', name: '退婚流：莫欺少年穷', opening: '退婚书拍在桌上那天，所有人都在看笑话。他抬起头，眼神冷得像淬了冰：「三十年河东，三十年河西。」' },
        { tag: '马甲', name: '马甲掉不停：大佬竟是你身边人', opening: '黑客榜第一、神医、幕后总裁……身份一个个曝光。最后他摘下眼镜看你：「还有最后一个马甲，你想不想知道？」' },
        { tag: '读心', name: '读心术：他听见了你的心里话', opening: '你表面乖巧点头，心里疯狂吐槽。下一秒他忽然轻笑出声：「骂得挺有创意。继续，我听着。」' },
        { tag: '修罗场', name: '修罗场：两个男人同时伸手', opening: '左边是前任，右边是现任，两只手同时伸到你面前。空气安静得可怕，所有人都在等你选。' },
        { tag: '万人迷', name: '万人迷：全场目光都在你身上', opening: '你只是推门进来，整个包厢的声音就低了下去。有人低声问：「她是谁？」而他已经起身，替你拉开了身边的椅子。' },
        { tag: '疯批', name: '疯批美人：笑着说最狠的话', opening: '他笑着替你擦掉脸上的血，语气温柔得不像话：「别怕。欺负你的人，我一个都不会放过。」' },
        { tag: '美强惨', name: '美强惨：他把伤口藏得很好', opening: '你撞见他独自换药，背上全是旧伤。他迅速拉好衣服，若无其事地笑：「看什么，没见过帅哥？」' },
        { tag: '黑化', name: '黑化前兆：他开始不对劲了', opening: '他把你的手机轻轻放回原处，笑意不达眼底：「刚才和你聊天的人，是谁？」' },
        { tag: '契约', name: '契约情人：假戏真做', opening: '「契约第三条，不许动心。」他念完抬头看你，喉结滚动了一下，「你先管好你自己。」' },
        { tag: '直球', name: '直球选手：喜欢就说出口', opening: '「我喜欢你。」他说得坦荡，一点退路不留，「不是朋友那种。你考虑一下，不行我明天再问。」' },
        { tag: '反差萌', name: '反差萌：大佬私下是妻管严', opening: '会议上杀伐果断的男人，回家第一件事是蹲下来给你换拖鞋，小声汇报：「今天没喝酒，夸我。」' },
        { tag: '爹系', name: '爹系男友：把你当女儿宠', opening: '他检查完你的包，往里塞了暖宝宝和零食，又把围巾给你系紧：「降温了，敢感冒试试。」' },
        { tag: '禁欲', name: '禁欲系破防：他忍了很久了', opening: '他解开领带的手顿了顿，哑声警告：「别再撩了。我不是什么正人君子。」' },
        { tag: '斯文败类', name: '斯文败类：眼镜后面是算计', opening: '他推了推金丝眼镜，笑得温文尔雅：「合同我签了。接下来，该谈谈你欠我的了。」' },
        { tag: '暗恋', name: '暗恋成真：他早就喜欢你了', opening: '你鼓起勇气表白，他却笑了：「我等这句话，等了整整六年。」' },
        { tag: '久别重逢', name: '久别重逢：他一眼认出你', opening: '人群里他忽然停下脚步，目光穿过所有人落在你身上：「好久不见。你一点没变。」' },
        { tag: '一见钟情', name: '一见钟情：他开始制造偶遇', opening: '第三次「偶遇」后你忍不住问，他坦然承认：「不是偶遇。我在追你，看不出来吗？」' },
        { tag: '日久生情', name: '日久生情：习惯成自然', opening: '他顺手把香菜挑出你的碗，你愣住。他头也不抬：「你不吃香菜，我记得。」' },
        { tag: '欢喜冤家', name: '欢喜冤家：吵着吵着就心动了', opening: '你们又吵起来，他忽然凑近，声音低下去：「你再瞪我，我就亲你了。」' },
        { tag: '双向奔赴', name: '双向奔赴：两个人都在偷偷努力', opening: '你为他学的菜，他为你改的作息。某天对视一笑，原来喜欢从来不是一个人的事。' },
        { tag: '破镜重圆', name: '破镜重圆：他带着戒指回来', opening: '分开三年，他站在你楼下，掌心躺着那枚你退回去的戒指：「这次，不退了。」' },
        { tag: '追妻火葬场', name: '追妻火葬场：他跪了', opening: '雨下得很大，他跪在你门前浑身湿透：「我错了。你要我怎样都行，别不要我。」' },
        { tag: '酸涩', name: '酸涩拉扯：爱在心口难开', opening: '他送你到楼下，欲言又止。最终只说：「早点休息。」转身时眼眶通红。' },
        { tag: '甜宠', name: '甜宠日常：他把你宠上天', opening: '你随口说想吃城东的蛋糕，他已经拿起车钥匙：「等着，我去买。回来要夸我。」' },
        { tag: '虐恋', name: '虐恋情深：相爱却不能相守', opening: '「忘了我吧。」他说得决绝，手却死死攥着你的衣角，不肯松开。' },
        { tag: '救赎', name: '双向救赎：你是我唯一的光', opening: '他从噩梦中惊醒，下意识抓住你的手：「别走。就今晚，陪我待一会儿。」' },
        { tag: '病娇', name: '病娇占有：他的爱有点偏执', opening: '他翻着你的聊天记录，笑意温柔：「这个人是谁？删掉，好不好？」' },
        { tag: '强制爱', name: '强制爱：他不许你离开', opening: '门锁咔哒一声。他站在你身后，声音平静：「外面太危险，你就留在我身边。」' },
        { tag: '先婚后爱', name: '先婚后爱：协议到期他不肯离', opening: '离婚协议推到他面前，他看都不看撕成两半：「协议作废。这婚，我不离。」' },
        { tag: '契约婚姻', name: '契约婚姻：假夫妻真心动', opening: '「契约里说好不干涉彼此。」他把你抵在墙边，「但我反悔了。」' },
        { tag: '豪门', name: '豪门联姻：他护短护到没边', opening: '宴会上有人嘲讽你，他放下酒杯，语气淡淡：「她是我太太。刚才的话，收回去。」' },
        { tag: '校园', name: '校园暗恋：操场边的告白', opening: '晚自习后他拦住你，耳尖通红，递出一封叠得整整齐齐的信：「看完……给我答复。」' },
        { tag: '职场', name: '职场恋情：上司他不对劲', opening: '加班到深夜，他把外套披在你肩上：「明天放你假。今晚，我送你回家。」' },
        { tag: '古风', name: '古风江湖：他为你折腰', opening: '刀光剑影里他挡在你身前，回头一笑：「别怕，有我在，谁也伤不了你。」' },
    ];
    function allMemes() { return MEMES.concat(state.customMemes || []); }
    hostWindow.__gachaSurprise = function (idx) {
        var cards = readCards();
        if (!cards.length) { toast('没有读到角色卡', 'warning'); return; }
        var pool0 = allMemes();
        var meme = (typeof idx === 'number' && pool0[idx]) ? pool0[idx] : pool0[Math.floor(Math.random() * pool0.length)];
        var matched = cards.filter(function (c) {
            var sum = state.summaries[c.id];
            var ts = (sum && sum.tags && sum.tags.length) ? sum.tags : c.tags;
            return ts.indexOf(meme.tag) >= 0;
        });
        var pool = matched.length ? matched : cards;
        var card = pool[Math.floor(Math.random() * pool.length)];
        surprise = { meme: meme.name, tag: meme.tag, cardId: card.id, cardName: card.name, opening: meme.opening };
        tab = 'memes'; detailCard = null; openPanel();
        if (state.api.baseUrl && state.api.model) {
            askApi('为角色扮演写一段开场白，只输出开场白正文，不要解释。120字以内，有画面感，结尾留钩子让对方接话。',
                '梗：' + meme.name + '\n角色：' + card.name + '\n人设：' + (clean(card.personality, card.name) || clean(card.description, card.name) || clean(card.bookText, card.name)).slice(0, 800),
                function (text) {
                    if (text && surprise && surprise.cardId === card.id) { surprise.opening = text.trim(); openPanel(); }
                });
        }
    };
    hostWindow.__gachaDelMeme = function (i) {
        (state.customMemes || []).splice(i, 1); saveState(); openPanel();
    };
    hostWindow.__gachaGenMemes = function (btn) {
        if (!state.api.baseUrl || !state.api.model) { toast('先去设置页填副 API', 'warning'); return; }
        btn.disabled = true; btn.textContent = 'AI 想梗中…';
        var guideEl = hostDoc.getElementById('gacha-meme-guide');
        var guide = guideEl ? guideEl.value.trim() : '';
        state.memeGuide = guide; saveState();
        var existing = allMemes().map(function (m) { return m.name; }).join('、');
        askApi('你是网文/同人圈梗专家。只输出 JSON 数组：[{"tag":"两到四字标签","name":"梗名：一句画面感副标题","opening":"八十字以内的开场白，有画面感结尾留钩子"}]。给 10 个网上流行的言情/同人梗，不要和已有梗重复，不要输出数组以外的文字。',
            (guide ? '用户想要的方向（优先按这个来）：' + guide + '\n' : '') + '已有梗：' + existing,
            function (text, err) {
                btn.disabled = false; btn.textContent = '让副 API 再想 10 个新梗加入梗池';
                if (!text) { toast('生成失败：' + (err || '未知'), 'warning'); return; }
                var m = text.match(/\[[\s\S]*\]/);
                var arr = null;
                try { arr = JSON.parse(m ? m[0] : text); } catch (e) {}
                if (!Array.isArray(arr) || !arr.length) { toast('AI 没按格式回复，再点一次试试', 'warning'); return; }
                state.customMemes = (state.customMemes || []).concat(arr.filter(function (x) { return x && x.name && x.opening; })
                    .map(function (x) { return { tag: String(x.tag || '新梗'), name: String(x.name), opening: String(x.opening) }; }));
                saveState(); openPanel();
                toast('新梗已加入梗池，现在共 ' + allMemes().length + ' 个');
            });
    };
    hostWindow.__gachaSurprisePlay = function () {
        if (!surprise) return;
        var cards = readCards();
        for (var i = 0; i < cards.length; i++) if (cards[i].id === surprise.cardId) { detailCard = cards[i]; openPanel(); enrichCard(detailCard, function () { if (detailCard) openPanel(); }); return; }
    };
    function copyText(text, btn, label) {
        function ok() { if (btn) { btn.textContent = '已复制 ✓'; setTimeout(function () { btn.textContent = label; }, 1800); } toast('已复制'); }
        if (hostWindow.navigator && hostWindow.navigator.clipboard && hostWindow.navigator.clipboard.writeText) {
            hostWindow.navigator.clipboard.writeText(text).then(ok).catch(function () { fallbackCopy(); });
        } else fallbackCopy();
        function fallbackCopy() {
            var ta = hostDoc.createElement('textarea');
            ta.value = text; ta.style.cssText = 'position:fixed;left:12px;right:12px;bottom:90px;height:120px;z-index:2147483003;font-size:15px;';
            hostDoc.body.appendChild(ta); ta.select();
            try { if (hostDoc.execCommand('copy')) { ok(); ta.remove(); } else { ta.focus(); ta.select(); toast('已选中开场白，长按复制', 'warning'); setTimeout(function(){ta.remove();},8000); } } catch (e) { ta.focus(); ta.select(); toast('已选中开场白，长按复制', 'warning'); setTimeout(function(){ta.remove();},8000); }
        }
    }
    hostWindow.__gachaCopyOpening = function (btn) { if (surprise) copyText(surprise.opening, btn, '复制开场白'); };
    hostWindow.__gachaImproveOpening = function (btn) {
        if (!surprise) return;
        if (btn) { btn.disabled = true; btn.textContent = '改写中…'; }
        askApi('你是网文开场白写手。你是酒馆角色扮演开场白写手。用户确定玩这个梗，用第三人称写角色、用你称呼用户，写一段自然的长开场白：300到500字。要求：直接进入场景，不要介绍梗、不要提AI、不要旁白解说、不要替用户说话做决定；对话贴合角色性格，情绪推进自然，结尾停在角色对你说完一句话或做出一个动作，等你回应。只输出正文。',
            '梗：' + surprise.meme + '\n角色：' + surprise.cardName + '\n原开场白：' + surprise.opening,
            function (text, err) {
                if (text) { surprise.opening = text.trim(); toast('长开场白写好了'); }
                else toast('改写失败：' + (err || ''), 'error');
                openPanel();
            });
    };
    hostWindow.__gachaCopyEssence = function (btn) { if (detailCard) copyText(essenceOf(detailCard).essence, btn, '复制人设'); };
    hostWindow.__gachaSurpriseFill = function () {
        if (!surprise) return;
        var input = hostDoc.getElementById('send_textarea');
        if (input) { input.value = surprise.opening; input.dispatchEvent(new hostWindow.Event('input', { bubbles: true })); toast('开场白已填入输入框'); }
        else toast('没找到输入框，手动复制吧', 'warning');
    };
    hostWindow.__gachaTagFilter = function (t) { classifyFilter = (classifyFilter === t) ? '' : t; openPanel(); };
    hostWindow.__gachaAddTag = function () {
        if (!detailCard) return;
        var el = hostDoc.getElementById('gacha-new-tag');
        var t = el ? el.value.trim() : '';
        if (!t) { toast('先输入标签名', 'warning'); return; }
        var sum = state.summaries[detailCard.id] || (state.summaries[detailCard.id] = {});
        sum.tags = sum.tags || [];
        t.split(/[,，、\s]+/).forEach(function (x) { if (x && sum.tags.indexOf(x) < 0) sum.tags.push(x); });
        saveState(); openPanel(); toast('标签已加上，分类页和卡池都能用了');
    };
    hostWindow.__gachaDelTag = function (t) {
        if (!detailCard) return;
        var sum = state.summaries[detailCard.id];
        if (sum && sum.tags) sum.tags = sum.tags.filter(function (x) { return x !== t; });
        saveState(); openPanel();
    };
    hostWindow.__gachaTagJump = function (t) { detailCard = null; tab = 'classify'; classifyFilter = t; classifySearch = ''; openPanel(); };
    hostWindow.__gachaSearch = function () { var el = hostDoc.getElementById('gacha-search'); classifySearch = el ? el.value.trim() : ''; openPanel(); };
    hostWindow.__gachaSearchClear = function () { classifySearch = ''; openPanel(); };
    hostWindow.__gachaSetRarity = function (r) {
        if (!detailCard) return;
        if (!state.rarityOverrides) state.rarityOverrides = {};
        if (r) state.rarityOverrides[detailCard.id] = r; else delete state.rarityOverrides[detailCard.id];
        save(); openPanel();
        toast(r ? '已把「' + detailCard.name + '」定为 ' + r : '已恢复默认稀有度');
    };
    hostWindow.__gachaFetchModels = function (btn) {
        readApiForm();
        var base = String(state.api.baseUrl || '').replace(/\/+$/, '');
        if (!base) { toast('先填副 API 地址', 'warning'); return; }
        btn.disabled = true; btn.textContent = '拉取中…';
        var urls = [base + '/models'];
        if (!/\/v1$/.test(base)) urls.push(base + '/v1/models');
        var i = 0;
        (function attempt() {
            if (i >= urls.length) { btn.disabled = false; btn.textContent = '拉取模型'; toast('拉取失败，检查地址和 Key', 'error'); return; }
            var headers = {};
            if (state.api.apiKey) headers.Authorization = 'Bearer ' + state.api.apiKey;
            fetch(urls[i++], { headers: headers })
                .then(function (res) { return res.ok ? res.json() : null; })
                .then(function (data) {
                    var list = data && (data.data || data.models);
                    if (!list || !list.length) { attempt(); return; }
                    var ids = list.map(function (m) { return typeof m === 'string' ? m : m.id; }).filter(Boolean);
                    btn.disabled = false; btn.textContent = '拉取模型';
                    var box = hostDoc.getElementById('gacha-model-list');
                    if (box) box.innerHTML = '<div style="display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 12px;">' + ids.map(function (id) {
                        return '<button style="padding:6px 12px;border-radius:999px;border:1px solid rgba(140,190,165,.55);background:#fff;color:#3d5a4c;font-size:13px;" onclick="document.getElementById(\'gacha-api-model\').value=\'' + esc(id).replace(/'/g, "\\'") + '\'">' + esc(id) + '</button>';
                    }).join('') + '</div>';
                    toast('拉到 ' + ids.length + ' 个模型，点一个填入');
                })
                .catch(function () { attempt(); });
        })();
    };
    hostWindow.__gachaReclassifyAll = function (btn) { Object.keys(state.summaries).forEach(function(k){ if(state.summaries[k]) state.summaries[k].tags=[]; }); save(); toast('旧标签已清空，开始全部重新分类'); hostWindow.__gachaClassifyAll(btn); };
    hostWindow.__gachaClassifyAll = function (btn) {
        if (hostWindow.__gachaClassifying) {
            hostWindow.__gachaClassifying = false;
            btn.textContent = '正在停止…';
            return;
        }
        readApiForm();
        if (!state.api.baseUrl || !state.api.model) { toast('先填副 API 地址和模型', 'warning'); return; }
        var pending = readCards().filter(function (c) { var t = state.summaries[c.id] && state.summaries[c.id].tags; return !t || (t.length === 1 && t[0] === '日常') || !t.some(function(x){return ['BG','BL','GL','多人群像','系统工具卡'].indexOf(x)>=0;}); });
        if (!pending.length) { glog('没有待分类的卡'); toast('全部卡都已经分类过了'); return; }
        var chunks = [];
        for (var i = 0; i < pending.length; i += 5) chunks.push(pending.slice(i, i + 5));
        var total = pending.length, doneCards = 0, nextChunk = 0, running = 0;
        hostWindow.__gachaClassifying = true;
        var cg = hostDoc.getElementById('gacha-classify-guide'); if (cg) { state.classifyGuide = cg.value.trim(); } var tf = hostDoc.getElementById('gacha-tag-framework'); if (tf) { state.tagFramework = tf.value.trim(); } save();
        glog('开始分类 ' + total + ' 张，模型 ' + state.api.model + (state.classifyGuide ? '，倾向：' + state.classifyGuide : '')); hostWindow.__gachaClassifyTotal = total; hostWindow.__gachaClassifyDone = 0;
        toast('开始分类 ' + total + ' 张，一批 10 张、6 路并行，再点按钮可停'); openPanel();
        function progress() {
            hostWindow.__gachaClassifyDone = doneCards;
            if (btn && btn.isConnected) btn.textContent = '分类中 ' + doneCards + '/' + total + '（点我停止）';
            var el = hostDoc.getElementById('gacha-classify-progress');
            if (el) el.textContent = doneCards + '/' + total;
            var bar = hostDoc.getElementById('gacha-classify-bar'); if (bar && total) bar.style.width = Math.round(doneCards/total*100) + '%'; var pp=hostDoc.getElementById('gacha-progress-pill'); if(!pp){pp=hostDoc.createElement('div');pp.id='gacha-progress-pill';pp.style.cssText='position:fixed;left:12px;bottom:100px;z-index:2147483002;background:rgba(35,70,55,.95);color:#fff;padding:10px 16px;border-radius:999px;font-size:14px;font-weight:800;box-shadow:0 8px 24px rgba(0,0,0,.35);';hostDoc.body.appendChild(pp);} pp.textContent='AI 分类中 '+doneCards+'/'+total+'（'+(total?Math.round(doneCards/total*100):0)+'%）'; pp.style.display='none';
            var tb=hostDoc.getElementById('gacha-inline-progress'); if(tb){tb.innerHTML='AI 分类中 '+doneCards+'/'+total+'（'+(total?Math.round(doneCards/total*100):0)+'%）<div style="height:14px;background:#dcefe4;border-radius:99px;margin-top:8px;overflow:hidden;"><div style="height:100%;width:'+(total?Math.round(doneCards/total*100):0)+'%;background:linear-gradient(90deg,#57b98d,#ffb03a);border-radius:99px;transition:width .4s;"></div></div>'; tb.style.display='block';}
        }
        progress();
        function finish() {
            hostWindow.__gachaClassifying = false;
            btn.textContent = '批量AI分类全部卡';
            save();
            var pp2=hostDoc.getElementById('gacha-progress-pill'); if(pp2) pp2.style.display='none'; var tb2=hostDoc.getElementById('gacha-inline-progress'); if(tb2) tb2.style.display='none'; toast('分类停在 ' + doneCards + '/' + total + '，已分类的都存好了，下次接着跑');
            openPanel();
        }
        function worker() {
            if (!hostWindow.__gachaClassifying || nextChunk >= chunks.length) {
                running--;
                if (running <= 0) finish();
                return;
            }
            var chunk = chunks[nextChunk++];
            classifyChunk(chunk); return;
        }
        function localTags(c) {
            var text = c.name + ' ' + (c.tags || []).join(' ');
            var rules = [['追妻火葬场',/追妻|火葬场|后悔/],['酸涩',/酸涩|暗恋|遗憾/],['甜宠',/甜|宠|糖/],['虐恋',/虐|be|BE/],['破镜重圆',/破镜|重逢|旧爱|前任/],['病娇',/病娇|占有|囚禁/],['强制爱',/强制|强取/],['年上',/年上|叔|哥哥|上司|老师/],['校园',/校园|学校|学长|同桌|校草/],['职场',/职场|总裁|秘书|公司|老板/],['古风',/古风|江湖|王爷|皇帝|将军|师尊|仙/],['仙侠',/仙侠|修仙|师尊|宗门/],['末世',/末世|丧尸|废土/],['科幻',/科幻|星际|机甲|AI|机器人/],['悬疑',/悬疑|侦探|凶手|谜/],['豪门',/豪门|联姻|财阀/],['重生',/重生/],['穿越',/穿越|穿书/],['系统',/系统/],['双男主',/双男主|bl|BL|耽美/],['百合',/百合|gl|GL/],['治愈',/治愈|温暖/],['日常',/日常/]];
            var out = [];
            rules.forEach(function (r) { if (r[1].test(text) && out.length < 4) out.push(r[0]); });
            return out.length ? out : ['日常'];
        }
        function classifyChunk(chunk, retried) {
            var lines = chunk.map(function (c, idx) {
                var brief = clean(c.personality, c.name) || clean(c.description, c.name) || clean(c.bookText, c.name) || clean(c.scenario, c.name) || clean(c.firstMes, c.name);
                return idx + '. ' + c.name + (c.worldName ? '（世界书：' + c.worldName + '）' : '') + (c.tags.length ? ' [' + c.tags.join('/') + ']' : '') + '：' + brief.slice(0, 400);
            }).join('\n');
            askApi(
                '给角色卡批量分类。每张卡输出一行，格式严格为：序号|标签1,标签2,标签3|四到八字称号。标签只能从这个框架里选，禁止自创框架外标签：' + (state.tagFramework || 'BG、BL、GL、多人群像、系统工具卡、追妻火葬场、酸涩、甜宠、虐恋、破镜重圆、先婚后爱、强制爱、病娇、年上、年下、青梅竹马、校园、职场、古风、仙侠、末世、科幻、悬疑、救赎、双向暗恋、契约婚姻、豪门、江湖、宫廷、娱乐圈、师生、重生、穿越、系统、权谋、末世、异能、星际、abo、哨向') + '。每张选3~4个最贴的，第一个必须是 BG、BL、GL、多人群像、系统工具卡 之一。BG/BL判断规则：看玩家(user)性别设定——男角色+默认女性玩家=BG；只有明确写玩家是男性/双男主/攻受才算BL；只有明确写双女主/百合/女角色与女性玩家恋爱才算GL，普通女角色或出现女性配角不算GL；拿不准优先BG。出现她/女主/妻子/老婆/小姐/夫人称呼玩家的一律BG，禁止分BL。' + (state.classifyGuide ? '用户分类倾向：' + state.classifyGuide + '。' : '') + '不要输出行格式以外的任何文字，不要解释。',
                lines,
                function (text, err) {
                    var got = 0;
                    if (!text && !retried && chunk.length > 1) { glog('一批回空，拆小批重试 ' + chunk.length + ' 张'); running++; classifyChunk(chunk.slice(0, Math.ceil(chunk.length/2)), true); classifyChunk(chunk.slice(Math.ceil(chunk.length/2)), true); return; }
                    if (!text) glog('一批失败：' + (err || '无回复') + '（可在下方人工分类）');
                    if (text) {
                        text.split('\n').forEach(function (line) {
                            var m = line.match(/^(\d+)\s*[|：:.、]\s*([^|]+)\|?\s*(.*)$/);
                            if (!m) { var parts = line.split('|'); if (parts.length >= 2) m = [line, String(got), parts[0], parts[1]]; else return; }
                            var card = chunk[Number(m[1])] || chunk[got];
                            if (!card) return;
                            var fw = (state.tagFramework || '').split(/[,，、\s]+/).filter(Boolean); var tags = m[2].split(/[,，、\s]+/).filter(function (t) { return t && (!fw.length || fw.indexOf(t) >= 0) && t.length <= 8 && t !== '日常' && t !== '治愈' && t !== '温馨' && !/需要|序号|标签\d|处理|分类|根据|信息|推断|严格|共\d+行|可能|\?|？|likely|用户向|名字|真实|角色卡|世界书/.test(t); }).slice(0, 4);
                            if (!tags.length) return;
                            var old = state.summaries[card.id] || {};
                            got++; state.summaries[card.id] = { title: String(m[3] || old.title || '').trim(), essence: old.essence || '', keywords: old.keywords || [], tags: tags };
                        });
                    }
                    glog('一批完成：成功 ' + got + '/' + chunk.length + '，累计 ' + (doneCards + chunk.length) + '/' + total);
                    doneCards += chunk.length;
                    save();
                    progress();
                    worker();
                }
            );
        }
        for (var w = 0; w < Math.min(2, chunks.length); w++) { running++; worker(); }
    };
    hostWindow.__gachaTestApi = function (btn) {
        readApiForm();
        if (btn) { btn.disabled = true; btn.textContent = '测试中…'; }
        askApi('只回复两个字：成功', '测试', function (text, err) {
            glog('测试连接：' + (text ? '成功，回复=' + String(text).slice(0,40) : '失败 ' + (err || '')));
            toast(text ? '连接成功' : '连接失败：' + (err || ''), text ? 'success' : 'error');
            if (btn) { btn.disabled = false; btn.textContent = '测试连接'; }
        });
    };
    hostWindow.__gachaClaim = function () {
        state.gems += 1600; save(); toast('领取了 1600 宝石'); openPanel();
    };
    hostWindow.__gachaReset = function () {
        if (!hostWindow.confirm('重置抽卡存档？保底、收藏、分类清空（副 API 设置保留）。')) return;
        var api = state.api;
        state = { gems: 1600, pitySSR: 0, pitySR: 0, total: 0, owned: {}, summaries: {}, api: api };
        lastResults = []; detailCard = null;
        save(); openPanel();
    };

    // ---------- 悬浮泡泡（固定位置，点开面板） ----------
    function mountBubble() {
        var old = hostDoc.getElementById('gacha-bubble-v2');
        if (old) old.remove();
        var bubble = hostDoc.createElement('div');
        bubble.id = 'gacha-bubble-v2';
        bubble.setAttribute('onclick', 'window.__gachaOpen()');
        bubble.setAttribute('style',
            'position:fixed;right:10px;top:38%;z-index:2147482999;width:64px;height:78px;cursor:pointer;' +
            'display:flex;flex-direction:column;align-items:center;justify-content:flex-start;' +
            'font-family:sans-serif;-webkit-tap-highlight-color:transparent;user-select:none;-webkit-user-select:none;');
        bubble.innerHTML = '<div style="width:52px;height:84px;border-radius:26px;background:linear-gradient(160deg,rgba(255,255,255,.92),rgba(255,240,226,.85));border:1.5px solid rgba(255,255,255,.95);box-shadow:0 14px 34px rgba(120,90,60,.35),inset 0 1px 0 #fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;"><svg viewBox="0 0 24 24" width="26" height="26"><path d="M20 13.5A8.5 8.5 0 1 1 10.5 4a7 7 0 0 0 9.5 9.5z" fill="#e8a34c"/></svg><span style="font-size:12px;font-weight:800;letter-spacing:4px;color:#8a5a3a;writing-mode:vertical-rl;">抽卡</span></div>';
        hostDoc.body.appendChild(bubble);
    }
    mountBubble();
    setInterval(function () {
        if (!hostDoc.getElementById('gacha-bubble-v2')) mountBubble();
    }, 3000);


    // 更新提醒：打开酒馆时查一次，有新版只提醒，不自动更新
    setTimeout(function () {
        fetch('https://raw.githubusercontent.com/1066952783-coder/SillyTavern-Character-Gacha/main/gacha-main.js?t=' + Date.now()).then(function(r){ return r.text(); }).then(function(code){
            var m = code.match(/VERSION\s*=\s*'([0-9.]+)'/);
            if (m && m[1] !== VERSION) toast('抽卡有新版 v' + m[1] + '（当前 v' + VERSION + '），点设置页单独更新抽卡', 'warning');
        }).catch(function(){});
    }, 5000);

    // 输入框上方按钮
    try {
        eventOn(getButtonEvent('抽卡'), function () { hostWindow.__gachaOpen(); });
        eventOn(getButtonEvent('单抽'), function () { draw(1); });
        eventOn(getButtonEvent('十连'), function () { draw(10); });
    } catch (e) { console.warn('[角色卡抽卡] 按钮绑定失败', e); }

    // 导入/刷新后自动弹一次面板，证明脚本在运行，也不用先找泡泡
    var cardsAtLoad = readCards();
    console.log('[角色卡抽卡] v' + VERSION + ' 已加载，读到 ' + cardsAtLoad.length + ' 张角色卡');
    setTimeout(function () {
        openPanel();
        toast(cardsAtLoad.length
            ? '抽卡已就绪，卡池里有 ' + cardsAtLoad.length + ' 张角色卡'
            : '抽卡已加载，但没读到角色卡，看面板里的诊断', cardsAtLoad.length ? 'success' : 'warning');
    }, 800);
})();
