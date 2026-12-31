// 今日翻牌 · 反馈直达 Worker (Cloudflare free tier, KV binding: FB_KV, secret: ADMIN_TOKEN)
// No Discord. Players submit in-plugin; author reads/replies at /admin.
const TYPES = ['bug', 'wish', 'beauty', 'other'];
const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type,Authorization,X-Query-Key' };
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json; charset=utf-8', ...cors } });
// admin 接口同源使用,不回 CORS *(插件的公开接口仍走上面的 cors)
const adminJson = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });
const htmlSecHeaders = {
  'Content-Type': 'text/html; charset=utf-8',
  'X-Frame-Options': 'DENY',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer',
  'Content-Security-Policy': "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'"
};
async function sha(s) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(String(s))); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
const clean = (v, n) => String(v == null ? '' : v).slice(0, n).trim();
function safeEqHash(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || !a.length || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}
async function readJsonBody(req, maxBytes = 16384) {
  const cl = parseInt(req.headers.get('Content-Length') || '0', 10);
  if (cl > maxBytes) return { tooLarge: true, body: null };
  const txt = await req.text().catch(() => null);
  if (txt == null) return { tooLarge: false, body: null };
  if (new TextEncoder().encode(txt).length > maxBytes) return { tooLarge: true, body: null };
  try { return { tooLarge: false, body: JSON.parse(txt) }; } catch (e) { return { tooLarge: false, body: null }; }
}
// 管理员令牌:两边先 hash 成等长串再逐字异或比较,不因对错位置提前返回
async function tokenOk(req, env) {
  const h = req.headers.get('Authorization') || '';
  const given = h.startsWith('Bearer ') ? h.slice(7) : '';
  if (!given || !env.ADMIN_TOKEN) return false;
  return safeEqHash(await sha(given), await sha(env.ADMIN_TOKEN));
}
function receipt() { const c = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; let s = ''; const a = new Uint8Array(6); crypto.getRandomValues(a); for (const x of a) s += c[x % c.length]; return 'FB-' + s; }
function messagesOf(rec){ if(Array.isArray(rec.messages)&&rec.messages.length) return rec.messages; const m=[{role:'player',content:rec.content||'',at:rec.created||Date.now()}]; if(rec.reply) m.push({role:'author',content:rec.reply,at:rec.updated||rec.created||Date.now()}); return m; }
const esc = s => String(s || '').replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
// v909 索引摘要:后台列表只读 fb:index 一次,不再逐条 get(N+1 会爆免费层 50 子请求)。
// 详情走 /admin/api/item 单条读。索引在提交/回复时维护;老数据无索引时首次列表扫一遍建好。
function summaryOf(rec) {
  const msgs = messagesOf(rec);
  return { receipt: rec.receipt, created: rec.created, updated: rec.updated || rec.created, type: rec.type,
    content: String(rec.content || '').slice(0, 500), nickname: rec.nickname || '', contact: rec.contact || '',
    version: rec.version || '', theme: rec.theme || '', screen: rec.screen || '', page: rec.page || '',
    status: rec.status, reply: rec.reply || '', msgCount: msgs.length,
    lastRole: msgs.length ? msgs[msgs.length - 1].role : 'player' };
}
async function readIndex(env) {
  const raw = await env.FB_KV.get('fb:index');
  if (raw) { try { const d = JSON.parse(raw); if (Array.isArray(d)) return d; } catch (e) {} }
  return null;
}
async function upsertIndex(env, rec) {
  let idx = await readIndex(env);
  if (!idx) idx = [];
  const sum = summaryOf(rec);
  const at = idx.findIndex(x => x.receipt === rec.receipt);
  if (at >= 0) idx[at] = sum; else idx.push(sum);
  idx.sort((a, b) => (b.updated || b.created) - (a.updated || a.created));
  await env.FB_KV.put('fb:index', JSON.stringify(idx));
}
async function buildIndex(env) {
  // cursor 循环拉完所有 fb:item: 直到 list_complete；优先读 KV metadata 免掉 N 次 get() 防止超 50 子请求上限
  const idx = [];
  let cursor;
  do {
    const list = await env.FB_KV.list({ prefix: 'fb:item:', limit: 1000, ...(cursor ? { cursor } : {}) });
    for (const k of list.keys) {
      if (k.metadata && k.metadata.receipt) { idx.push(k.metadata); continue; }
      const v = await env.FB_KV.get(k.name);
      if (v) { try { idx.push(summaryOf(JSON.parse(v))); } catch (e) {} }
    }
    if (list.list_complete || !list.cursor || list.cursor === cursor) break;
    cursor = list.cursor;
  } while (cursor);
  idx.sort((a, b) => (b.updated || b.created) - (a.updated || a.created));
  await env.FB_KV.put('fb:index', JSON.stringify(idx));
  return idx;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS') return url.pathname.startsWith('/admin/api/') ? new Response(null, { status: 204 }) : new Response(null, { headers: cors });
    try {
      if (!env.FB_KV) return url.pathname.startsWith('/admin/api/') ? adminJson({ ok: false, error: 'FB_KV 未绑定' }, 500) : json({ ok: false, error: 'FB_KV 未绑定' }, 500);
      if (url.pathname === '/health') return json({ ok: true, service: 'gacha-feedback' });

      if (req.method === 'POST' && url.pathname === '/feedback') {
        const parsed = await readJsonBody(req, 16384);
        if (parsed.tooLarge) return json({ ok: false, error: '反馈内容太大啦，请精简后再试' }, 413);
        const body = parsed.body;
        if (!body || body.website) return json({ ok: false, error: '提交无效' }, 400);
        const type = TYPES.includes(body.type) ? body.type : 'other';
        const content = clean(body.content, 2000);
        if (content.length < 2) return json({ ok: false, error: '请写一下具体问题或想要的功能' }, 400);
        if (/^https?:\/\/\S+$/.test(content)) return json({ ok: false, error: '请写文字说明，不要只发链接' }, 400);
        const queryKey = clean(body.queryKey, 120);
        if (queryKey.length < 8) return json({ ok: false, error: '查询密钥太短，请刷新插件后重试' }, 400);
        const idem = clean(body.idem, 80);
        if (!idem) return json({ ok: false, error: '缺少提交编号，请重试' }, 400);
        const idemKey = 'fb:idem:' + await sha(idem);
        const old = await env.FB_KV.get(idemKey);
        if (old) return json({ ok: true, receipt: old, duplicate: true });
        // rate limit: primary 15/hour per IP (防伪造 client 绕过) + 5/hour per ip+client
        const ip = req.headers.get('CF-Connecting-IP') || 'unknown';
        const hourSlot = Math.floor(Date.now() / 3600000);
        const ipRlKey = 'fb:rl:ip:' + (await sha(ip)).slice(0, 32) + ':' + hourSlot;
        const ipUsed = parseInt(await env.FB_KV.get(ipRlKey) || '0', 10) || 0;
        if (ipUsed >= 15) return json({ ok: false, error: '这一小时反馈太多次啦，稍后再发' }, 429);
        const rlKey = 'fb:rl:' + (await sha(ip + '|' + clean(body.client, 80))).slice(0, 32) + ':' + hourSlot;
        const used = parseInt(await env.FB_KV.get(rlKey) || '0', 10) || 0;
        if (used >= 5) return json({ ok: false, error: '这一小时反馈太多次啦，稍后再发' }, 429);
        let rc = '';
        for (let i = 0; i < 10 && !rc; i++) { const cand = receipt(); if (!await env.FB_KV.get('fb:item:' + cand)) rc = cand; }
        if (!rc) return json({ ok: false, error: '回执号生成失败，请重试' }, 500);
        const rec = {
          receipt: rc, created: Date.now(), type, content,
          nickname: clean(body.nickname, 40), contact: clean(body.contact, 80),
          version: clean(body.version, 20), theme: clean(body.theme, 60),
          page: clean(body.page, 40), screen: clean(body.screen, 30),
          status: 'unread', reply: '', messages: [{ role: 'player', content, at: Date.now() }], updated: Date.now(), queryHash: await sha(queryKey)
        };
        await env.FB_KV.put('fb:item:' + rc, JSON.stringify(rec), { metadata: summaryOf(rec) });
        await upsertIndex(env, rec);
        await env.FB_KV.put(idemKey, rc, { expirationTtl: 86400 * 30 });
        await env.FB_KV.put(ipRlKey, String(ipUsed + 1), { expirationTtl: 7200 });
        await env.FB_KV.put(rlKey, String(used + 1), { expirationTtl: 7200 });
        return json({ ok: true, receipt: rc });
      }

      const m = url.pathname.match(/^\/feedback\/(FB-[A-Z0-9]{6})$/);
      if (req.method === 'GET' && m) {
        const ip = req.headers.get('CF-Connecting-IP') || 'unknown';
        const qRlKey = 'fb:rl:q:' + (await sha(ip)).slice(0, 32) + ':' + Math.floor(Date.now() / 3600000);
        const qUsed = parseInt(await env.FB_KV.get(qRlKey) || '0', 10) || 0;
        if (qUsed >= 60) return json({ ok: false, error: '查询太频繁啦，稍后再试' }, 429);
        await env.FB_KV.put(qRlKey, String(qUsed + 1), { expirationTtl: 7200 });
        const raw = await env.FB_KV.get('fb:item:' + m[1]);
        if (!raw) return json({ ok: false, error: '找不到这条反馈' }, 404);
        const rec = JSON.parse(raw);
        const qKey = req.headers.get('X-Query-Key') || url.searchParams.get('key') || '';
        if (!safeEqHash(rec.queryHash, await sha(qKey))) return json({ ok: false, error: '查询密钥不对' }, 403);
        const msgs = messagesOf(rec);
        const lastAuthor = [...msgs].reverse().find(x => x.role === 'author');
        return json({ ok: true, receipt: rec.receipt, status: rec.status, reply: lastAuthor ? lastAuthor.content : (rec.reply || ''), messages: msgs, created: rec.created, updated: rec.updated || rec.created });
      }
      const mr = url.pathname.match(/^\/feedback\/(FB-[A-Z0-9]{6})\/reply$/);
      if (req.method === 'POST' && mr) {
        const parsed = await readJsonBody(req, 16384);
        if (parsed.tooLarge) return json({ ok: false, error: '追评内容太大啦，请精简后再试' }, 413);
        const body = parsed.body;
        if (!body) return json({ ok: false, error: '提交无效' }, 400);
        const raw = await env.FB_KV.get('fb:item:' + mr[1]);
        if (!raw) return json({ ok: false, error: '找不到这条反馈' }, 404);
        const rec = JSON.parse(raw);
        const rKey = req.headers.get('X-Query-Key') || clean(body.key, 120);
        if (!safeEqHash(rec.queryHash, await sha(rKey))) return json({ ok: false, error: '查询密钥不对' }, 403);
        const content = clean(body.content, 2000);
        if (content.length < 1) return json({ ok: false, error: '写一句再发' }, 400);
        rec.messages = messagesOf(rec);
        const idem = clean(body.idem, 80);
        rec.idems = Array.isArray(rec.idems) ? rec.idems : [];
        if (idem && rec.idems.includes(idem)) return json({ ok: true, receipt: rec.receipt, messages: rec.messages, duplicate: true });
        if (rec.messages.length >= 200) return json({ ok: false, error: '这一串聊太长啦，新开一条反馈吧' }, 400);
        const ip = req.headers.get('CF-Connecting-IP') || 'unknown';
        const rlKey = 'fb:rl:reply:' + (await sha(ip + '|' + rec.receipt)).slice(0, 32) + ':' + Math.floor(Date.now() / 3600000);
        const used = parseInt(await env.FB_KV.get(rlKey) || '0', 10) || 0;
        if (used >= 20) return json({ ok: false, error: '这一小时追评太多次啦，稍后再发' }, 429);
        rec.messages.push({ role: 'player', content, at: Date.now() });
        if (idem) rec.idems = [...rec.idems.slice(-19), idem];
        rec.status = 'unread'; rec.updated = Date.now();
        await env.FB_KV.put('fb:item:' + rec.receipt, JSON.stringify(rec), { metadata: summaryOf(rec) });
        await upsertIndex(env, rec);
        await env.FB_KV.put(rlKey, String(used + 1), { expirationTtl: 7200 });
        return json({ ok: true, receipt: rec.receipt, messages: rec.messages, status: rec.status, updated: rec.updated });
      }

      if (url.pathname === '/' && req.method === 'GET') {
        return new Response(landingHtml(), { headers: htmlSecHeaders });
      }
      if (url.pathname === '/admin' && req.method === 'GET') {
        return new Response(adminHtml(), { headers: htmlSecHeaders });
      }
      if (url.pathname.startsWith('/admin/api/')) {
        const ip = req.headers.get('CF-Connecting-IP') || 'unknown';
        const failKey = 'fb:rl:adminfail:' + (await sha(ip)).slice(0, 32) + ':' + Math.floor(Date.now() / 900000);
        const fails = parseInt(await env.FB_KV.get(failKey) || '0', 10) || 0;
        if (fails >= 10) return adminJson({ ok: false, error: '令牌输错太多次，15 分钟后再试' }, 429);
        if (!await tokenOk(req, env)) {
          await env.FB_KV.put(failKey, String(fails + 1), { expirationTtl: 1800 });
          return adminJson({ ok: false, error: '管理员令牌不对' }, 403);
        }
        if (fails > 0 && env.FB_KV.delete) await env.FB_KV.delete(failKey);
        if (url.pathname === '/admin/api/list') {
          let idx = await readIndex(env);
          if (!idx) idx = await buildIndex(env); // 老数据首次建索引,之后列表只读一次
          const limit = Math.max(1, Math.min(200, parseInt(url.searchParams.get('limit') || '100', 10) || 100));
          const offset = Math.max(0, parseInt(url.searchParams.get('offset') || '0', 10) || 0);
          const items = idx.slice(offset, offset + limit).map(x => ({ ...x, messages: [] }));
          return adminJson({ ok: true, items, total: idx.length, offset, limit,
            nextOffset: offset + limit < idx.length ? offset + limit : null });
        }
        if (url.pathname === '/admin/api/item') {
          const rc = url.searchParams.get('receipt') || '';
          if (!/^FB-[A-Z0-9]{6}$/.test(rc)) return adminJson({ ok: false, error: '回执号不对' }, 400);
          const raw = await env.FB_KV.get('fb:item:' + rc);
          if (!raw) return adminJson({ ok: false, error: '找不到' }, 404);
          const r = JSON.parse(raw); delete r.queryHash; delete r.idems; delete r.adminIdems;
          r.messages = messagesOf(r); r.updated = r.updated || r.created;
          return adminJson({ ok: true, item: r });
        }
        if (url.pathname === '/admin/api/rebuild-index' && req.method === 'POST') {
          const idx = await buildIndex(env);
          return adminJson({ ok: true, total: idx.length });
        }
        if (url.pathname === '/admin/api/reply' && req.method === 'POST') {
          const body = await req.json().catch(() => null);
          if (!body || !/^FB-[A-Z0-9]{6}$/.test(body.receipt || '')) return adminJson({ ok: false, error: '回执号不对' }, 400);
          const raw = await env.FB_KV.get('fb:item:' + body.receipt);
          if (!raw) return adminJson({ ok: false, error: '找不到' }, 404);
          const rec = JSON.parse(raw);
          const adminIdem = clean(body.idem, 80);
          rec.adminIdems = Array.isArray(rec.adminIdems) ? rec.adminIdems : [];
          if (adminIdem && rec.adminIdems.includes(adminIdem)) return adminJson({ ok: true, duplicate: true });
          rec.messages = messagesOf(rec);
          const replyText = body.reply != null ? clean(body.reply, 1000) : '';
          if (replyText) { rec.messages.push({ role: 'author', content: replyText, at: Date.now() }); rec.reply = replyText; rec.updated = Date.now(); }
          rec.status = ['unread', 'seen', 'fixed', 'replied'].includes(body.status) ? body.status : (replyText ? 'replied' : rec.status);
          if (adminIdem) rec.adminIdems = [...rec.adminIdems.slice(-19), adminIdem];
          await env.FB_KV.put('fb:item:' + rec.receipt, JSON.stringify(rec), { metadata: summaryOf(rec) });
          await upsertIndex(env, rec);
          return adminJson({ ok: true });
        }
      }
      if (url.pathname.startsWith('/admin/api/')) return adminJson({ ok: false, error: 'not found' }, 404);
      return json({ ok: false, error: 'not found' }, 404);
    } catch (e) { return url.pathname.startsWith('/admin/api/') ? adminJson({ ok: false, error: '服务器出错，请稍后再试' }, 500) : json({ ok: false, error: '服务器出错，请稍后再试' }, 500); }
  }
};
function landingHtml() {
  return `<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>今日翻牌 · 反馈论坛</title>
<style>*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f6f7f9;color:#343a42;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;padding:20px}.box{width:100%;max-width:440px;background:#fff;border:1px solid #e4e7ec;border-radius:14px;padding:34px 28px}.mark{width:38px;height:38px;border-radius:9px;background:#171a1f;color:#fff;display:grid;place-items:center;font-weight:700;margin-bottom:18px}h1{font-size:23px;color:#171a1f;margin:0 0 8px}p{color:#667085;line-height:1.7;margin:0 0 24px;font-size:14.5px}a{display:inline-block;background:#d93a5e;color:#fff;text-decoration:none;font-weight:700;padding:13px 24px;border-radius:10px}</style></head>
<body><div class="box"><div class="mark">翻</div><h1>今日翻牌 · 反馈论坛</h1><p>玩家在插件里发的 bug 和许愿，都变成帖子排在这里。作者进后台就能看、能回。</p><a href="/admin">作者进后台</a></div></body></html>`;
}
function adminHtml() {
  return `<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>今日翻牌 · 反馈论坛</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
:root{--bg:#f6f7f9;--surface:#fff;--ink:#171a1f;--body:#343a42;--muted:#667085;--faint:#98a2b3;--line:#e4e7ec;--line2:#eef0f3;--accent:#d93a5e;--accent-soft:#fdf0f3;--green:#1f7a4d;--green-soft:#eaf5ee;--violet:#6d4fc2;--teal:#0f766e;--radius:12px}
body{margin:0;background:var(--bg);color:var(--body);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;font-size:14px;line-height:1.55;-webkit-font-smoothing:antialiased}
button{font:inherit;cursor:pointer;background:none;border:0;color:inherit}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
.topbar{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.94);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.topbar-in{max-width:880px;margin:0 auto;padding:0 16px;height:54px;display:flex;align-items:center;gap:10px}
.mark{width:30px;height:30px;border-radius:8px;background:var(--ink);color:#fff;display:grid;place-items:center;font-size:14px;font-weight:700;flex:none}
.brand{line-height:1.2}.brand b{display:block;font-size:14.5px;color:var(--ink)}.brand span{font-size:11.5px;color:var(--faint)}
.topbar .sp{flex:1}
.topbtn{min-height:38px;padding:8px 12px;border-radius:9px;color:var(--muted);font-weight:600;font-size:13.5px}
.topbtn:hover{background:var(--line2);color:var(--ink)}
.me{width:32px;height:32px;border-radius:50%;background:var(--accent);color:#fff;display:grid;place-items:center;font-size:13px;font-weight:700;flex:none}
.me-wrap{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:600;color:var(--ink)}
@media(max-width:520px){.me-wrap em{display:none}}
.wrap{max-width:880px;margin:0 auto;padding:26px 16px 72px}
.hidden{display:none!important}
.login{max-width:460px;margin:8vh auto 0;background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:30px 26px}
.login h1{font-size:23px;color:var(--ink);margin:0 0 7px}
.login p{color:var(--muted);line-height:1.7;margin:0 0 20px;font-size:14px}
.login label{font-size:12px;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.login .row{display:flex;gap:9px;margin-top:9px;flex-wrap:wrap}
#tok{flex:1;min-width:190px;min-height:48px;font:inherit;color:var(--ink);background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px;outline:none}
#tok:focus{border-color:#e8a7b8;box-shadow:0 0 0 3px var(--accent-soft)}
.login .hint{font-size:12.5px;color:var(--faint);margin:14px 0 0}
.warn{margin-top:16px;background:#fff8e6;border:1px solid #f0dcab;color:#7a5a10;border-radius:10px;padding:12px 15px;font-size:13.5px;line-height:1.65}
.pagehead{display:flex;align-items:flex-end;gap:16px;flex-wrap:wrap}
h1.big{font-size:25px;line-height:1.25;color:var(--ink);margin:0;letter-spacing:-.01em;font-weight:750}
.lede{margin:6px 0 0;color:var(--muted);font-size:13.5px}
.headstats{margin-left:auto;display:flex;gap:22px;text-align:right}
.headstats div b{display:block;font-size:19px;color:var(--ink);font-weight:750;line-height:1.2;font-variant-numeric:tabular-nums}
.headstats div.hot b{color:var(--accent)}
.headstats div span{font-size:11.5px;color:var(--faint)}
.toolbar{display:flex;align-items:center;gap:14px;margin-top:22px;border-bottom:1px solid var(--line)}
.tabs{display:flex;gap:2px;overflow-x:auto;scrollbar-width:none;flex:1}
.tabs::-webkit-scrollbar{display:none}
.tab{flex:none;min-height:44px;padding:10px 12px 9px;font-size:14px;font-weight:600;color:var(--muted);border-bottom:2px solid transparent;margin-bottom:-1px;white-space:nowrap}
.tab sup{font-size:11px;color:var(--faint);font-weight:600;margin-left:3px}
.tab:hover{color:var(--ink)}
.tab.on{color:var(--ink);border-bottom-color:var(--accent)}
.tab.on sup{color:var(--accent)}
.search{flex:none;display:flex;align-items:center;gap:7px;background:var(--surface);border:1px solid var(--line);border-radius:9px;padding:0 11px;height:36px;color:var(--faint)}
.search input{border:0;outline:0;font:inherit;font-size:13.5px;width:150px;color:var(--ink);background:none}
.msearch{display:none;margin-top:12px}
@media(max-width:640px){.toolbar .search{display:none}.msearch{display:flex}.msearch input{width:100%}}
.board{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);margin-top:16px;overflow:hidden}
.boardhead{display:flex;justify-content:space-between;align-items:center;padding:11px 18px;border-bottom:1px solid var(--line2);font-size:12px;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.boardhead span:last-child{letter-spacing:0;font-weight:500}
.thread{display:flex;gap:14px;width:100%;text-align:left;padding:16px 18px;border-bottom:1px solid var(--line2);align-items:flex-start;transition:background .15s}
.thread:last-child{border-bottom:0}
.thread:hover{background:#fafbfc}.thread:active{background:#f4f5f7}
.avatar{flex:none;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;color:#fff;font-size:15px;font-weight:650}
.av-rose{background:#d96a84}.av-amber{background:#c08a3e}.av-violet{background:#7d68b8}.av-teal{background:#2e8b80}.av-slate{background:#5b6b7f}
.tmain{flex:1;min-width:0}
.ttitle{font-size:15px;font-weight:650;color:var(--ink);line-height:1.45;display:flex;gap:8px;align-items:baseline;word-break:break-word}
.thread.unread .ttitle{font-weight:750}
.udot{flex:none;width:7px;height:7px;border-radius:50%;background:var(--accent);transform:translateY(-1px)}
.texcerpt{margin-top:3px;color:var(--muted);font-size:13.5px;line-height:1.55;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden}
.tmeta{margin-top:7px;display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:12.5px;color:var(--faint)}
.cat{display:inline-flex;align-items:center;gap:5px;font-weight:650;color:var(--body)}
.cat i{width:7px;height:7px;border-radius:2px;display:inline-block}
.cat.bug i{background:var(--accent)}.cat.wish i{background:#d9a13b}.cat.beauty i{background:var(--violet)}.cat.other i{background:var(--teal)}
.sep{color:#d0d5dd}
.tright{flex:none;text-align:right;font-size:12.5px;color:var(--faint);line-height:1.75;padding-top:1px;min-width:52px}
.tright .replies{color:var(--muted);font-variant-numeric:tabular-nums}
.st{font-weight:700}.st.unread{color:var(--accent)}.st.replied,.st.fixed{color:var(--green)}.st.seen{color:var(--faint)}
@media(max-width:520px){.thread{padding:15px 14px;gap:11px}.tright{min-width:44px}.boardhead{padding:10px 14px}.headstats{gap:16px}}
.empty,.state{padding:52px 20px;text-align:center;color:var(--muted);background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);margin-top:16px;line-height:1.8}
.empty b{display:block;color:var(--ink);font-size:15px;margin-bottom:5px}
.back{display:inline-flex;align-items:center;gap:5px;min-height:40px;font-size:13.5px;font-weight:600;color:var(--muted);padding:6px 2px}
.back:hover{color:var(--ink)}
.row1{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:4px}
.statuspill{font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;background:var(--accent-soft);color:var(--accent)}
.statuspill.done{background:var(--green-soft);color:var(--green)}
h2.tt{font-size:22px;line-height:1.4;color:var(--ink);margin:10px 0 8px;font-weight:750;letter-spacing:-.01em;word-break:break-word}
.threadmeta{font-size:13px;color:var(--faint);display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.posts{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);margin-top:18px;overflow:hidden}
.post{padding:18px;border-bottom:1px solid var(--line2)}
.post:last-child{border-bottom:0}
.post.author{background:#fcfcfd;box-shadow:inset 3px 0 0 var(--ink)}
.posthead{display:flex;align-items:center;gap:11px}
.posthead .avatar{width:38px;height:38px;font-size:14px}
.pname{font-size:14px;font-weight:700;color:var(--ink);display:flex;align-items:center;gap:7px}
.authorbadge{font-size:11px;font-weight:700;background:var(--ink);color:#fff;padding:2px 8px;border-radius:5px;letter-spacing:.04em}
.ptime{font-size:12.5px;color:var(--faint);margin-top:1px}
.floor{margin-left:auto;font-size:12px;color:var(--faint);font-variant-numeric:tabular-nums;flex:none}
.content{margin:14px 0 0;font-size:15px;line-height:1.8;color:var(--body);white-space:pre-wrap;word-break:break-word}
.attach{margin-top:14px;display:flex;gap:6px;flex-wrap:wrap}
.attach span{font-size:12px;color:var(--muted);background:#f6f7f9;border:1px solid var(--line2);padding:4px 10px;border-radius:6px;font-variant-numeric:tabular-nums}
.attach .rc{cursor:pointer;font-weight:650;background:none;font:inherit;font-size:12px}
.attach .rc:hover{color:var(--accent);border-color:#f3cdd7}
.composer{margin-top:16px}
.composer label{font-size:12px;font-weight:700;letter-spacing:.06em;color:var(--faint)}
textarea{width:100%;margin-top:9px;font:inherit;font-size:14.5px;line-height:1.7;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px;min-height:84px;resize:vertical;outline:none;transition:border-color .15s,box-shadow .15s}
textarea:focus{border-color:#e8a7b8;box-shadow:0 0 0 3px var(--accent-soft)}
textarea::placeholder{color:var(--faint)}
.quick{display:flex;gap:7px;flex-wrap:wrap;margin-top:10px}
.quick button{min-height:36px;padding:7px 13px;border:1px solid var(--line);border-radius:999px;font-size:13px;color:var(--muted);background:var(--surface);transition:all .15s}
.quick button:hover{border-color:#cbd2dc;color:var(--ink)}
.actions{display:flex;gap:9px;margin-top:14px;flex-wrap:wrap;align-items:center}
.primary{min-height:46px;padding:11px 26px;border-radius:10px;background:var(--accent);color:#fff;font-weight:700;font-size:14.5px;transition:background .15s,transform .1s}
.primary:hover{background:#c22f52}.primary:active{transform:scale(.98)}.primary:disabled{opacity:.55;cursor:wait}
.ghost{min-height:46px;padding:11px 18px;border-radius:10px;border:1px solid var(--line);background:var(--surface);color:var(--body);font-weight:600;font-size:14px}
.ghost:hover{border-color:#cbd2dc;color:var(--ink)}
.actions .hint{margin-left:auto;font-size:12.5px;color:var(--faint)}
@media(max-width:520px){.actions .hint{display:none}.primary{flex:1}h2.tt{font-size:20px}.post{padding:16px 14px}}
.morewrap{text-align:center;margin-top:16px}.loadnote{margin-top:10px;text-align:center;font-size:12.5px;color:var(--faint)}
.note{margin-top:26px;text-align:center;font-size:12.5px;color:var(--faint);line-height:1.8}
#toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,14px);background:var(--ink);color:#fff;padding:11px 20px;border-radius:10px;font-size:13.5px;font-weight:600;opacity:0;pointer-events:none;transition:all .25s cubic-bezier(.22,1,.36,1);z-index:30;max-width:90vw;text-align:center;box-shadow:0 12px 32px rgba(23,26,31,.28)}
#toast.show{opacity:1;transform:translate(-50%,0)}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head>
<body>
<div class="topbar"><div class="topbar-in">
<div class="mark">翻</div>
<div class="brand"><b>今日翻牌</b><span>反馈论坛 · 作者后台</span></div>
<div class="sp"></div>
<button class="topbtn hidden" id="rebuildBtn" onclick="rebuildIndex(this)">重建索引</button>
<button class="topbtn hidden" id="refreshBtn" onclick="load()">刷新</button>
<button class="topbtn hidden" id="logoutBtn" onclick="logout()">退出</button>
<div class="me-wrap"><div class="me">作</div><em>作者</em></div>
</div></div>

<div class="wrap">
<section class="login" id="loginView">
<h1>反馈论坛</h1>
<p>玩家在插件里发的 bug 和许愿，都变成帖子排在这里。输入管理员令牌打开。</p>
<label for="tok">管理员令牌</label>
<div class="row"><input id="tok" type="password" placeholder="输入你设定的令牌" autocomplete="current-password"><button class="primary" id="go" onclick="load()">打开论坛</button></div>
<p class="hint">令牌只存在这台设备的浏览器里。输错了会直接告诉你。</p>
<div id="loginMsg"></div>
</section>

<div id="forumView" class="hidden">
<div class="warn hidden" id="warn">你现在的令牌太短、太好猜，别人可能进后台看反馈。建议尽快去 Cloudflare 把 <b>ADMIN_TOKEN</b> 换成一长串随机字符，换完用新令牌进来就行。</div>

<div id="listView">
<div class="pagehead">
<div><h1 class="big">反馈论坛</h1><p class="lede">玩家在插件里发的 bug 和许愿，都变成帖子排在这里。点开一帖就能回。</p></div>
<div class="headstats">
<div class="hot"><b id="s-unread">0</b><span>未看</span></div>
<div><b id="s-replied">0</b><span>已回复</span></div>
<div><b id="s-all">0</b><span>全部帖子</span></div>
</div>
</div>
<div class="toolbar">
<nav class="tabs" id="tabs"></nav>
<label class="search"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="q" type="text" placeholder="搜帖子…" oninput="syncQ(this)"></label>
</div>
<label class="search msearch"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="q2" type="text" placeholder="搜内容、昵称、回执号" oninput="syncQ(this)"></label>
<section class="board"><div class="boardhead"><span>玩家帖子</span><span>按最新排</span></div><div id="threadList"></div></section>
<div id="moreWrap"></div>
<div id="listState"></div>
</div>

<div id="threadView" class="hidden"></div>
<p class="note">今日翻牌 · 反馈直达<br>玩家不用去 Discord，在插件里写好点发送，帖子就出现在这里</p>
</div>
</div>
<div id="toast"></div>
<script>
var tok=document.getElementById('tok'),items=[],filter='all',loaded=false,cur=null,totalCount=0,nextOffset=null,loadingMore=false,saving=false,saveIdem='',saveIdemKey='';
tok.value=sessionStorage.getItem('fb_tok')||'';
tok.addEventListener('keydown',function(e){if(e.key==='Enter')load()});
var esc=function(s){return String(s||'').replace(/[&<>"']/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]})};
var catNames={bug:'Bug',wish:'许愿',beauty:'美化',other:'其他'};
var stNames={unread:'未看',seen:'已看',replied:'已回复',fixed:'已修好'};
var filters=[['all','全部'],['unread','未看'],['bug','Bug'],['wish','许愿'],['beauty','美化'],['other','其他'],['replied','已回复'],['fixed','已修好']];
var quicks=['收到啦，下一版修','谢谢许愿，已经记下了','这个已经修好啦，更新到最新版看看','能再说细一点吗：哪个页面、点了什么？'];
var avCls=['av-rose','av-amber','av-violet','av-teal','av-slate'];
function toast(m){var t=document.getElementById('toast');t.textContent=m;t.classList.add('show');clearTimeout(t._h);t._h=setTimeout(function(){t.classList.remove('show')},2600)}
function ago(ts){var s=(Date.now()-ts)/1000;if(s<3600)return Math.max(1,Math.floor(s/60))+' 分钟前';if(s<86400)return Math.floor(s/3600)+' 小时前';if(s<86400*7)return Math.floor(s/86400)+' 天前';return new Date(ts).toLocaleDateString()}
function nameOf(it){return it.nickname||'匿名玩家'}
function avOf(it){var n=nameOf(it);return n.charAt(0).toUpperCase()}
function avClsOf(it){var s=nameOf(it)+it.receipt,h=0;for(var i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return avCls[h%avCls.length]}
function titleOf(it){var first=String(it.content||'').split(/\\n/)[0].trim();return first.length>52?first.slice(0,52)+'…':(first||'（没写标题）')}
function excerptOf(it){var t=String(it.content||'').replace(/\\s+/g,' ').trim();var ti=titleOf(it).replace(/…$/,'');if(t.indexOf(ti)===0)t=t.slice(ti.length).trim();return t||String(it.content||'').replace(/\\s+/g,' ').trim()}
async function load(){
 if(!tok.value.trim()){toast('先输入管理员令牌');tok.focus();return}
 sessionStorage.setItem('fb_tok',tok.value);
 var go=document.getElementById('go');go.disabled=true;go.textContent='打开中…';
 try{
  var r=await fetch('/admin/api/list?limit=100&offset=0',{headers:{Authorization:'Bearer '+tok.value}});
  var d=await r.json().catch(function(){return{}});
  if(!d.ok){document.getElementById('loginMsg').innerHTML='<div class="warn">'+esc(d.error||'打不开')+'，检查一下令牌有没有输错。</div>';return}
  items=d.items||[];totalCount=(d.total!=null?d.total:items.length);nextOffset=(d.nextOffset!=null?d.nextOffset:null);loaded=true;
  document.getElementById('loginView').classList.add('hidden');
  document.getElementById('forumView').classList.remove('hidden');
  document.getElementById('refreshBtn').classList.remove('hidden');
  document.getElementById('rebuildBtn').classList.remove('hidden');
  document.getElementById('logoutBtn').classList.remove('hidden');
  document.getElementById('warn').classList.toggle('hidden',tok.value.length>=12);
  renderList();
  if(cur){await openThread(cur.receipt)}
 }catch(e){document.getElementById('loginMsg').innerHTML='<div class="warn">网络连不上，稍后再点「打开论坛」试试。</div>';toast('网络连不上，稍后再试')}
 finally{go.disabled=false;go.textContent='打开论坛'}
}
function logout(){sessionStorage.removeItem('fb_tok');tok.value='';items=[];loaded=false;cur=null;totalCount=0;nextOffset=null;document.getElementById('forumView').classList.add('hidden');document.getElementById('loginView').classList.remove('hidden');document.getElementById('refreshBtn').classList.add('hidden');document.getElementById('rebuildBtn').classList.add('hidden');document.getElementById('logoutBtn').classList.add('hidden');document.getElementById('loginMsg').innerHTML='';toast('已退出，令牌清掉了')}
async function loadMore(){
 if(nextOffset==null||loadingMore)return;
 loadingMore=true;renderList();
 try{
  var r=await fetch('/admin/api/list?limit=100&offset='+nextOffset,{headers:{Authorization:'Bearer '+tok.value}});
  var d=await r.json().catch(function(){return{}});
  if(!d.ok){toast('加载更多失败：'+(d.error||'稍后再试'));return}
  var seen={};items.forEach(function(i){seen[i.receipt]=1});
  (d.items||[]).forEach(function(i){if(!seen[i.receipt])items.push(i)});
  totalCount=(d.total!=null?d.total:items.length);nextOffset=(d.nextOffset!=null?d.nextOffset:null);
 }catch(e){toast('网络连不上，稍后再试')}
 finally{loadingMore=false;renderList()}
}
async function rebuildIndex(btn){
 if(btn.disabled)return;
 var old=btn.textContent;btn.disabled=true;btn.textContent='重建中…';
 try{
  var r=await fetch('/admin/api/rebuild-index',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+tok.value},body:'{}'});
  var d=await r.json().catch(function(){return{}});
  if(!d.ok){toast('重建失败：'+(d.error||'稍后再试'));return}
  toast('索引重建好啦，共 '+d.total+' 帖');await load();
 }catch(e){toast('网络连不上，稍后再试')}
 finally{btn.disabled=false;btn.textContent=old}
}
function setFilter(f){filter=f;renderList()}
function syncQ(el){var v=el.value;document.getElementById('q').value=v;document.getElementById('q2').value=v;renderList()}
function matchF(it,f){if(f==='all')return true;if(f==='unread'||f==='replied'||f==='fixed')return it.status===f;return it.type===f}
function renderList(){
 document.getElementById('s-unread').textContent=items.filter(function(i){return i.status==='unread'}).length;
 document.getElementById('s-replied').textContent=items.filter(function(i){return i.status==='replied'}).length;
 document.getElementById('s-all').textContent=Math.max(totalCount,items.length);
 document.getElementById('moreWrap').innerHTML=(nextOffset!=null)
  ?'<div class="morewrap"><button class="ghost" id="moreBtn" onclick="loadMore()"'+(loadingMore?' disabled':'')+'>'+(loadingMore?'加载中…':'加载更多')+'</button></div>'
   +'<p class="loadnote">已加载 '+items.length+' / 共 '+Math.max(totalCount,items.length)+' 帖，搜索和分类只看已加载的</p>'
  :(totalCount>items.length?'<p class="loadnote">已加载 '+items.length+' / 共 '+totalCount+' 帖</p>':'');
 document.getElementById('tabs').innerHTML=filters.map(function(f){
  var n=items.filter(function(i){return matchF(i,f[0])}).length;
  return '<button class="tab'+(filter===f[0]?' on':'')+'" onclick="setFilter(\\''+f[0]+'\\')">'+f[1]+'<sup>'+n+'</sup></button>'}).join('');
 var q=(document.getElementById('q').value||'').trim().toLowerCase();
 var list=items.filter(function(it){return matchF(it,filter)}).filter(function(it){return !q||(it.content+' '+it.nickname+' '+it.receipt).toLowerCase().indexOf(q)>-1});
 var box=document.getElementById('threadList'),state=document.getElementById('listState');
 if(!items.length){box.innerHTML='';state.innerHTML='<div class="empty"><b>还没有帖子</b>玩家在插件里发了反馈，就会变成帖子出现在这里。</div>';return}
 if(!list.length){box.innerHTML='';state.innerHTML='<div class="empty"><b>这一类暂时没有帖子</b>换个分类看看，或者清掉搜索词。</div>';return}
 state.innerHTML='';
 box.innerHTML=list.map(function(it){
  return '<button class="thread'+(it.status==='unread'?' unread':'')+'" onclick="openThread(\\''+esc(it.receipt)+'\\')">'
   +'<span class="avatar '+avClsOf(it)+'">'+esc(avOf(it))+'</span>'
   +'<span class="tmain"><span class="ttitle">'+(it.status==='unread'?'<span class="udot"></span>':'')+esc(titleOf(it))+'</span>'
   +'<span class="texcerpt">'+esc(excerptOf(it))+'</span>'
   +'<span class="tmeta"><span class="cat '+esc(it.type)+'"><i></i>'+esc(catNames[it.type]||it.type)+'</span><span class="sep">·</span>'+esc(nameOf(it))
   +(it.version?'<span class="sep">·</span>v'+esc(it.version):'')+'<span class="sep">·</span>'+ago(it.updated||it.created)+'</span></span>'
   +'<span class="tright"><span class="st '+esc(it.status)+'">'+esc(stNames[it.status]||it.status)+'</span><br><span class="replies">'+Math.max(0,((it.msgCount!=null?it.msgCount:(it.messages||[]).length)-1))+' 回复</span></span></button>'}).join('');
}
async function openThread(rc){
 try{
  var r=await fetch('/admin/api/item?receipt='+encodeURIComponent(rc),{headers:{Authorization:'Bearer '+tok.value}});
  var d=await r.json().catch(function(){return{}});
  if(!d.ok){toast('这帖打不开：'+(d.error||'稍后再试'));return}
  renderThread(d.item);document.getElementById('listView').classList.add('hidden');document.getElementById('threadView').classList.remove('hidden');window.scrollTo(0,0)
 }catch(e){toast('网络连不上，稍后再试')}
}
function closeThread(){cur=null;document.getElementById('threadView').classList.add('hidden');document.getElementById('listView').classList.remove('hidden');renderList();window.scrollTo(0,0)}
function renderThread(it){
 cur=it;
 var attach='<button class="rc" onclick="copyRc(\\''+esc(it.receipt)+'\\')">'+esc(it.receipt)+' 复制</button>';
 if(it.version)attach+='<span>v'+esc(it.version)+'</span>';
 if(it.theme)attach+='<span>'+esc(it.theme)+'</span>';
 if(it.screen)attach+='<span>'+esc(it.screen)+'</span>';
 if(it.page)attach+='<span>'+esc(it.page)+'</span>';
 if(it.contact)attach+='<span>'+esc(it.contact)+'</span>';
 var msgs=(it.messages&&it.messages.length)?it.messages:[{role:'player',content:it.content,at:it.created}].concat(it.reply?[{role:'author',content:it.reply,at:it.updated||it.created}]:[]);
 var postsHtml=msgs.map(function(msg,i){var isA=msg.role==='author';
  return '<article class="post'+(isA?' author':'')+'"><div class="posthead"><span class="avatar '+(isA?'':avClsOf(it))+'"'+(isA?' style="background:var(--accent)"':'')+'>'+(isA?'作':esc(avOf(it)))+'</span>'
  +'<div><div class="pname">'+(isA?'作者<span class="authorbadge">作者</span>':esc(nameOf(it)))+'</div><div class="ptime">'+ago(msg.at||it.created)+' · '+new Date(msg.at||it.created).toLocaleString()+'</div></div><span class="floor">'+(i===0?'楼主 · ':'')+(i+1)+' 楼</span></div>'
  +'<p class="content">'+esc(msg.content)+'</p>'+(i===0?'<div class="attach">'+attach+'</div>':'')+'</article>'}).join('');
 document.getElementById('threadView').innerHTML=
  '<button class="back" onclick="closeThread()"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m14 6-6 6 6 6"/></svg>返回帖子列表</button>'
  +'<div class="row1"><span class="cat '+esc(it.type)+'"><i></i>'+esc(catNames[it.type]||it.type)+'</span>'
  +'<span class="statuspill'+((it.status==='replied'||it.status==='fixed')?' done':'')+'">'+esc(stNames[it.status]||it.status)+'</span></div>'
  +'<h2 class="tt">'+esc(titleOf(it))+'</h2>'
  +'<div class="threadmeta">'+esc(nameOf(it))+' 发表 · '+ago(it.created)+' · '+new Date(it.created).toLocaleString()+' · 回执号 '+esc(it.receipt)+'</div>'
  +'<section class="posts">'+postsHtml+'</section>'
  +'<section class="composer"><label for="reply">回复这一帖</label>'
  +'<textarea id="reply" placeholder="接着回一句…（发出去是新的一楼，不会盖掉之前的回复）"></textarea>'
  +'<div class="quick">'+quicks.map(function(s,i){return '<button onclick="fillQ('+i+')">'+esc(s)+'</button>'}).join('')+'</div>'
  +'<div class="actions"><button class="primary" id="saveBtn" onclick="saveReply(this)">保存回复</button>'
  +(it.status==='unread'?'<button class="ghost" onclick="mark(\\'seen\\',this)">标已看</button>':'')
  +(it.status!=='fixed'?'<button class="ghost" onclick="mark(\\'fixed\\',this)">标已修好</button>':'')
  +'<span class="hint">可以一来一回接着聊，玩家那边有新回复提醒（可关）</span></div></section>';
}
function fillQ(i){var r=document.getElementById('reply');r.value=quicks[i];r.focus()}
function copyRc(rc){if(navigator.clipboard)navigator.clipboard.writeText(rc).then(function(){toast('回执号 '+rc+' 已复制')})}
async function save(body,msg,btn){
 if(saving)return;
 saving=true;
 var key=body.receipt+'|'+(body.status||'')+'|'+(body.reply||'');
 if(saveIdemKey!==key){saveIdemKey=key;saveIdem='a'+Date.now().toString(36)+Math.random().toString(36).slice(2,12)}
 body.idem=saveIdem;
 var btns=document.querySelectorAll('#threadView .actions button'),oldText=btn?btn.textContent:'';
 btns.forEach(function(b){b.disabled=true});
 if(btn)btn.textContent='发送中…';
 try{
  var r=await fetch('/admin/api/reply',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+tok.value},body:JSON.stringify(body)});
  var d=await r.json().catch(function(){return{}});
  if(!d.ok){toast('失败：'+(d.error||'稍后再试'));return}
  saveIdem='';saveIdemKey='';
  toast(msg);await load();
 }catch(e){toast('网络连不上，稍后再试')}
 finally{
  saving=false;
  btns.forEach(function(b){b.disabled=false});
  if(btn)btn.textContent=oldText;
 }
}
function saveReply(btn){var v=document.getElementById('reply').value.trim();if(!v){toast('先写一句回复，或者点上面的快捷句');return}save({receipt:cur.receipt,reply:v,status:'replied'},'已回复，玩家会收到提醒（没关提醒的话）',btn)}
function mark(st,btn){save({receipt:cur.receipt,status:st},st==='fixed'?'标好啦：已修好':'标好啦：已看',btn)}
if(tok.value)load();
</script></body></html>`;
}
