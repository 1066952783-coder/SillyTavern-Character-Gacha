// 今日翻牌 · 反馈直达 Worker (Cloudflare free tier, KV binding: FB_KV, secret: ADMIN_TOKEN)
// No Discord. Players submit in-plugin; author reads/replies at /admin.
const TYPES = ['bug', 'wish', 'beauty', 'other'];
const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type,Authorization' };
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json; charset=utf-8', ...cors } });
async function sha(s) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(String(s))); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
const clean = (v, n) => String(v == null ? '' : v).slice(0, n).trim();
function receipt() { const c = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; let s = ''; const a = new Uint8Array(6); crypto.getRandomValues(a); for (const x of a) s += c[x % c.length]; return 'FB-' + s; }
const esc = s => String(s || '').replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
    try {
      if (!env.FB_KV) return json({ ok: false, error: 'FB_KV 未绑定' }, 500);
      if (url.pathname === '/health') return json({ ok: true, service: 'gacha-feedback' });

      if (req.method === 'POST' && url.pathname === '/feedback') {
        const body = await req.json().catch(() => null);
        if (!body || body.website) return json({ ok: false, error: '提交无效' }, 400);
        const type = TYPES.includes(body.type) ? body.type : 'other';
        const content = clean(body.content, 2000);
        if (content.length < 2) return json({ ok: false, error: '请写一下具体问题或想要的功能' }, 400);
        if (/^https?:\/\/\S+$/.test(content)) return json({ ok: false, error: '请写文字说明，不要只发链接' }, 400);
        const idem = clean(body.idem, 80);
        if (!idem) return json({ ok: false, error: '缺少提交编号，请重试' }, 400);
        const idemKey = 'fb:idem:' + await sha(idem);
        const old = await env.FB_KV.get(idemKey);
        if (old) return json({ ok: true, receipt: old, duplicate: true });
        // rate limit: 5/hour per ip+client (KV counter)
        const ip = req.headers.get('CF-Connecting-IP') || 'unknown';
        const rlKey = 'fb:rl:' + (await sha(ip + '|' + clean(body.client, 80))).slice(0, 32) + ':' + Math.floor(Date.now() / 3600000);
        const used = parseInt(await env.FB_KV.get(rlKey) || '0', 10) || 0;
        if (used >= 5) return json({ ok: false, error: '这一小时反馈太多次啦，稍后再发' }, 429);
        const rc = receipt();
        const rec = {
          receipt: rc, created: Date.now(), type, content,
          nickname: clean(body.nickname, 40), contact: clean(body.contact, 80),
          version: clean(body.version, 20), theme: clean(body.theme, 60),
          page: clean(body.page, 40), screen: clean(body.screen, 30),
          status: 'unread', reply: '', queryHash: await sha(clean(body.queryKey, 120))
        };
        await env.FB_KV.put('fb:item:' + rc, JSON.stringify(rec));
        await env.FB_KV.put(idemKey, rc, { expirationTtl: 86400 * 30 });
        await env.FB_KV.put(rlKey, String(used + 1), { expirationTtl: 7200 });
        return json({ ok: true, receipt: rc });
      }

      const m = url.pathname.match(/^\/feedback\/(FB-[A-Z0-9]{6})$/);
      if (req.method === 'GET' && m) {
        const raw = await env.FB_KV.get('fb:item:' + m[1]);
        if (!raw) return json({ ok: false, error: '找不到这条反馈' }, 404);
        const rec = JSON.parse(raw);
        if (rec.queryHash !== await sha(url.searchParams.get('key') || '')) return json({ ok: false, error: '查询密钥不对' }, 403);
        return json({ ok: true, receipt: rec.receipt, status: rec.status, reply: rec.reply || '', created: rec.created });
      }

      if (url.pathname === '/admin' && req.method === 'GET') {
        return new Response(adminHtml(), { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
      }
      if (url.pathname.startsWith('/admin/api/')) {
        if (!env.ADMIN_TOKEN || req.headers.get('Authorization') !== 'Bearer ' + env.ADMIN_TOKEN)
          return json({ ok: false, error: '管理员令牌不对' }, 403);
        if (url.pathname === '/admin/api/list') {
          const list = await env.FB_KV.list({ prefix: 'fb:item:', limit: 200 });
          const items = [];
          for (const k of list.keys) { const v = await env.FB_KV.get(k.name); if (v) { const r = JSON.parse(v); delete r.queryHash; items.push(r); } }
          items.sort((a, b) => b.created - a.created);
          return json({ ok: true, items });
        }
        if (url.pathname === '/admin/api/reply' && req.method === 'POST') {
          const body = await req.json().catch(() => null);
          if (!body || !body.receipt) return json({ ok: false, error: '缺少回执号' }, 400);
          const raw = await env.FB_KV.get('fb:item:' + body.receipt);
          if (!raw) return json({ ok: false, error: '找不到' }, 404);
          const rec = JSON.parse(raw);
          if (body.reply != null) rec.reply = clean(body.reply, 1000);
          rec.status = ['unread', 'seen', 'fixed', 'replied'].includes(body.status) ? body.status : (rec.reply ? 'replied' : rec.status);
          await env.FB_KV.put('fb:item:' + rec.receipt, JSON.stringify(rec));
          return json({ ok: true });
        }
      }
      return json({ ok: false, error: 'not found' }, 404);
    } catch (e) { return json({ ok: false, error: '服务器出错，请稍后再试' }, 500); }
  }
};
function adminHtml() {
  return `<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>今日翻牌 · 玩家反馈</title>
<style>body{font-family:system-ui,sans-serif;background:#fff8f2;color:#243044;margin:0;padding:16px}h1{font-size:20px}.card{background:#fff;border:1px solid #f0dcc8;border-radius:14px;padding:14px;margin:12px 0}input,textarea,select,button{font:inherit;padding:10px;border-radius:10px;border:1px solid #ddd}button{background:#e88ca0;color:#fff;border:0;font-weight:700}.meta{color:#888;font-size:13px}.content{white-space:pre-wrap;line-height:1.7;margin:8px 0}</style></head>
<body><h1>💌 今日翻牌 · 玩家反馈（bug / 许愿）</h1>
<p>输入管理员令牌后点「看反馈」。令牌只存在这台设备的浏览器里。</p>
<input id="tok" type="password" placeholder="管理员令牌" style="width:min(420px,90%)"> <button onclick="load()">看反馈</button>
<div id="out"></div>
<script>
tok.value=sessionStorage.getItem('fb_tok')||'';
const esc=s=>String(s||'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const names={bug:'🐛 bug',wish:'💡 许愿功能',beauty:'🎨 美化',other:'💬 其他'};
async function load(){sessionStorage.setItem('fb_tok',tok.value);out.textContent='加载中…';
 const r=await fetch('/admin/api/list',{headers:{Authorization:'Bearer '+tok.value}});const d=await r.json();
 if(!d.ok){out.textContent=d.error||'失败';return}
 if(!d.items.length){out.innerHTML='<p>还没有反馈。</p>';return}
 out.innerHTML=d.items.map(it=>'<div class="card"><b>'+esc(names[it.type]||it.type)+'</b> <span class="meta">'+esc(it.receipt)+' · '+new Date(it.created).toLocaleString()+' · v'+esc(it.version)+' · '+esc(it.theme)+' · '+esc(it.status)+'</span><div class="content">'+esc(it.content)+'</div><div class="meta">'+esc(it.nickname)+' '+esc(it.contact)+' '+esc(it.screen)+'</div><textarea id="r-'+esc(it.receipt)+'" rows="2" style="width:100%" placeholder="回复玩家（玩家在插件里能看到）">'+esc(it.reply)+'</textarea><br><button onclick="reply(\\''+esc(it.receipt)+'\\')">保存回复</button></div>').join('');}
async function reply(rc){const v=document.getElementById('r-'+rc).value;const r=await fetch('/admin/api/reply',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+tok.value},body:JSON.stringify({receipt:rc,reply:v,status:'replied'})});const d=await r.json();alert(d.ok?'已回复':'失败：'+(d.error||''));load();}
</script></body></html>`;
}
