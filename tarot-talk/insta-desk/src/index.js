// TT Insta Desk — Tarot Talk By Sakshi
// Comment auto-reply rules per post + profile analytics, on Cloudflare Workers + D1.
// Login: Google (only ALLOWED_EMAILS). Instagram: "Instagram API with Instagram Login".
import { PAGE } from "./page.js";

const STOP_CODES = new Set([4, 17, 32, 613, 368]); // rate limit / action blocked -> pause

export default {
  async fetch(req, env, ctx) {
    try {
      return await route(req, env, ctx);
    } catch (e) {
      return json({ error: String(e && e.message || e) }, 500);
    }
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(runPoll(env, "cron"));
  },
};

// ---------- helpers ----------
const json = (o, s = 200, h = {}) =>
  new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", ...h } });
const now = () => Date.now();

async function getSetting(env, k) {
  const r = await env.DB.prepare("SELECT v FROM settings WHERE k=?").bind(k).first();
  return r ? r.v : null;
}
async function setSetting(env, k, v) {
  await env.DB.prepare("INSERT INTO settings(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v")
    .bind(k, String(v)).run();
}
async function log(env, msg) {
  await env.DB.prepare("INSERT INTO runlog(at,msg) VALUES(?,?)").bind(now(), msg.slice(0, 1000)).run();
  await env.DB.prepare("DELETE FROM runlog WHERE id < (SELECT MAX(id) - 500 FROM runlog)").run();
}

async function token(env) {
  let t = await getSetting(env, "ig_token");
  if (!t && env.IG_TOKEN_BOOTSTRAP) {
    t = env.IG_TOKEN_BOOTSTRAP;
    await setSetting(env, "ig_token", t);
    await setSetting(env, "ig_token_at", now());
  }
  return t;
}

async function ig(env, path, opts = {}) {
  const t = await token(env);
  if (!t) throw new Error("Instagram token not set");
  const url = new URL(env.GRAPH + path);
  const method = opts.method || "GET";
  let body;
  if (method === "GET" || method === "DELETE") {
    for (const [k, v] of Object.entries(opts.params || {})) url.searchParams.set(k, v);
    url.searchParams.set("access_token", t);
  } else {
    body = JSON.stringify(opts.body || {});
  }
  const res = await fetch(url, {
    method,
    headers: method === "POST" ? { "content-type": "application/json", authorization: "Bearer " + t } : {},
    body,
  });
  const data = await res.json().catch(() => ({}));
  if (data.error) {
    const err = new Error(`IG ${data.error.code}: ${data.error.message}`);
    err.code = data.error.code;
    throw err;
  }
  return data;
}

// Refresh the long-lived token when older than 20 days (valid 60 days).
async function maybeRefresh(env) {
  const at = Number(await getSetting(env, "ig_token_at") || 0);
  if (at && now() - at < 20 * 864e5) return;
  const t = await token(env);
  if (!t) return;
  const r = await fetch(`https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=${encodeURIComponent(t)}`);
  const d = await r.json();
  if (d.access_token) {
    await setSetting(env, "ig_token", d.access_token);
    await setSetting(env, "ig_token_at", now());
    await log(env, "Token refreshed");
  } else {
    await log(env, "Token refresh failed: " + JSON.stringify(d).slice(0, 300));
  }
}

// ---------- auth ----------
async function hmac(secret, msg) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(msg));
  return btoa(String.fromCharCode(...new Uint8Array(sig))).replace(/[+/=]/g, c => ({ "+": "-", "/": "_", "=": "" }[c]));
}
async function makeCookie(env, email) {
  const exp = now() + 30 * 864e5;
  const payload = `${email}|${exp}`;
  return `${btoa(payload)}.${await hmac(env.SESSION_SECRET, payload)}`;
}
async function whoAmI(req, env) {
  const auth = req.headers.get("authorization") || "";
  if (env.ADMIN_KEY && auth === "Bearer " + env.ADMIN_KEY) return "admin";
  const m = (req.headers.get("cookie") || "").match(/ttdesk=([^;]+)/);
  if (!m) return null;
  const [b, sig] = m[1].split(".");
  let payload;
  try { payload = atob(b); } catch { return null; }
  if (sig !== await hmac(env.SESSION_SECRET, payload)) return null;
  const [email, exp] = payload.split("|");
  if (Number(exp) < now()) return null;
  return allowed(env, email) ? email : null;
}
function allowed(env, email) {
  return (env.ALLOWED_EMAILS || "").toLowerCase().split(",").map(s => s.trim()).includes((email || "").toLowerCase());
}

// ---------- routes ----------
async function route(req, env, ctx) {
  const url = new URL(req.url);
  const p = url.pathname;

  if (p === "/" ) return new Response(PAGE.replace("%%CLIENT_ID%%", env.GOOGLE_CLIENT_ID), { headers: { "content-type": "text/html; charset=utf-8" } });
  if (p === "/privacy") return new Response("TT Insta Desk is a private tool used only by Tarot Talk By Sakshi to manage its own Instagram comments. No data is sold or shared. Contact: via Instagram @tarottalkbysakshi.", { headers: { "content-type": "text/plain" } });

  if (p === "/api/login" && req.method === "POST") {
    const { credential } = await req.json();
    const r = await fetch("https://oauth2.googleapis.com/tokeninfo?id_token=" + encodeURIComponent(credential));
    const info = await r.json();
    if (info.aud !== env.GOOGLE_CLIENT_ID || info.email_verified !== "true" || !allowed(env, info.email))
      return json({ error: "This Google account is not allowed" }, 403);
    const c = await makeCookie(env, info.email);
    return json({ ok: true, email: info.email }, 200, {
      "set-cookie": `ttdesk=${c}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${30 * 86400}`,
    });
  }
  if (p === "/api/logout") return json({ ok: true }, 200, { "set-cookie": "ttdesk=; Path=/; Max-Age=0" });

  const me = await whoAmI(req, env);
  if (p.startsWith("/api/") && !me) return json({ error: "login" }, 401);

  if (p === "/api/me") return json({ email: me, paused: (await getSetting(env, "paused")) === "1" });

  if (p === "/api/posts") {
    const d = await ig(env, "/me/media", {
      params: { fields: "id,caption,media_type,media_product_type,thumbnail_url,media_url,permalink,timestamp,comments_count,like_count", limit: url.searchParams.get("limit") || "30" },
    });
    return json(d.data || []);
  }

  if (p === "/api/rules" && req.method === "GET") {
    const { results } = await env.DB.prepare("SELECT * FROM rules ORDER BY priority DESC, id DESC").all();
    return json(results);
  }
  if (p === "/api/rules" && req.method === "POST") {
    const b = await req.json();
    if (!b.name || !b.replies || !b.replies.trim()) return json({ error: "Name and at least one reply needed" }, 400);
    if (b.id) {
      await env.DB.prepare("UPDATE rules SET name=?,media_id=?,media_label=?,keywords=?,replies=?,dm_text=?,active=?,priority=? WHERE id=?")
        .bind(b.name, b.media_id || "*", b.media_label || null, b.keywords || "", b.replies, b.dm_text || null, b.active ? 1 : 0, Number(b.priority || 0), b.id).run();
    } else {
      await env.DB.prepare("INSERT INTO rules(name,media_id,media_label,keywords,replies,dm_text,active,priority,created_at) VALUES(?,?,?,?,?,?,?,?,?)")
        .bind(b.name, b.media_id || "*", b.media_label || null, b.keywords || "", b.replies, b.dm_text || null, b.active === false ? 0 : 1, Number(b.priority || 0), now()).run();
    }
    return json({ ok: true });
  }
  if (p.startsWith("/api/rules/") && req.method === "DELETE") {
    await env.DB.prepare("DELETE FROM rules WHERE id=?").bind(Number(p.split("/").pop())).run();
    return json({ ok: true });
  }

  if (p === "/api/activity") {
    const { results } = await env.DB.prepare("SELECT * FROM handled WHERE status!='skipped' ORDER BY at DESC LIMIT 200").all();
    const logs = (await env.DB.prepare("SELECT * FROM runlog ORDER BY id DESC LIMIT 50").all()).results;
    return json({ replies: results, log: logs, last_run: await getSetting(env, "last_run") });
  }

  if (p === "/api/pause" && req.method === "POST") {
    const { paused } = await req.json();
    await setSetting(env, "paused", paused ? "1" : "0");
    await log(env, `${paused ? "Paused" : "Resumed"} by ${me}`);
    return json({ ok: true });
  }
  if (p === "/api/run" && req.method === "POST") {
    return json(await runPoll(env, "manual:" + me));
  }

  if (p === "/api/insights") return json(await insights(env, url.searchParams.get("days") || "28"));
  if (p === "/api/media-insights") return json(await mediaInsights(env, url.searchParams.get("limit") || "25"));

  // Admin-only: let Claude set a fresh token
  if (p === "/api/token" && req.method === "POST" && me === "admin") {
    const { access_token } = await req.json();
    await setSetting(env, "ig_token", access_token);
    await setSetting(env, "ig_token_at", now());
    return json({ ok: true });
  }

  return json({ error: "not found" }, 404);
}

// ---------- analytics ----------
async function insights(env, days) {
  const profile = await ig(env, "/me", { params: { fields: "user_id,username,name,account_type,followers_count,follows_count,media_count,biography,profile_picture_url" } });
  const until = Math.floor(now() / 1000);
  const since = until - Math.min(Number(days), 30) * 86400;
  const out = { profile, totals: {}, daily: {}, demographics: {} };
  try {
    const t = await ig(env, "/me/insights", { params: { metric: "reach,views,accounts_engaged,total_interactions,likes,comments,shares,saves,profile_links_taps,follows_and_unfollows", period: "day", metric_type: "total_value", since, until } });
    for (const m of t.data || []) out.totals[m.name] = m.total_value;
  } catch (e) { out.totals_error = e.message; }
  try {
    const d = await ig(env, "/me/insights", { params: { metric: "reach,follower_count", period: "day", since, until } });
    for (const m of d.data || []) out.daily[m.name] = m.values;
  } catch (e) { out.daily_error = e.message; }
  for (const b of ["age", "gender", "city", "country"]) {
    try {
      const d = await ig(env, "/me/insights", { params: { metric: "follower_demographics", period: "lifetime", timeframe: "this_month", metric_type: "total_value", breakdown: b } });
      out.demographics[b] = d.data?.[0]?.total_value?.breakdowns?.[0]?.results || [];
    } catch (e) { out.demographics[b + "_error"] = e.message; }
  }
  return out;
}
async function mediaInsights(env, limit) {
  const media = (await ig(env, "/me/media", { params: { fields: "id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count", limit } })).data || [];
  const rows = [];
  for (const m of media) {
    const metrics = m.media_product_type === "REELS"
      ? "views,reach,likes,comments,shares,saved,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time"
      : "views,reach,likes,comments,shares,saved,total_interactions";
    try {
      const d = await ig(env, `/${m.id}/insights`, { params: { metric: metrics } });
      const o = {};
      for (const x of d.data || []) o[x.name] = x.values?.[0]?.value ?? x.total_value?.value;
      rows.push({ ...m, caption: (m.caption || "").slice(0, 140), insights: o });
    } catch (e) { rows.push({ ...m, caption: (m.caption || "").slice(0, 140), insights_error: e.message }); }
  }
  return rows;
}

// ---------- auto reply loop ----------
function norm(s) { return (s || "").toLowerCase().normalize("NFKC"); }
function matches(rule, text) {
  const kws = rule.keywords.split(",").map(k => norm(k).trim()).filter(Boolean);
  if (!kws.length) return true;
  const t = norm(text);
  return kws.some(k => t.includes(k));
}
function pickReply(rule, username, lastUsed) {
  const vars = rule.replies.split("\n").map(s => s.trim()).filter(Boolean);
  let pool = vars.filter(v => v !== lastUsed);
  if (!pool.length) pool = vars;
  const v = pool[Math.floor(Math.random() * pool.length)];
  return v.replace(/\{name\}/g, "@" + username);
}

async function runPoll(env, who) {
  const summary = { who, checked: 0, replied: 0, errors: 0 };
  if ((await getSetting(env, "paused")) === "1") return { ...summary, paused: true };
  // simple lock (cron + manual overlap)
  const lock = Number(await getSetting(env, "lock") || 0);
  if (now() - lock < 90e3) return { ...summary, busy: true };
  await setSetting(env, "lock", now());
  try {
    await maybeRefresh(env);
    const rules = (await env.DB.prepare("SELECT * FROM rules WHERE active=1 ORDER BY priority DESC, id DESC").all()).results;
    await setSetting(env, "last_run", now());
    if (!rules.length) return summary;

    const meInfo = await ig(env, "/me", { params: { fields: "user_id,username" } });
    const myName = norm(meInfo.username);
    const specific = new Set(rules.map(r => r.media_id).filter(m => m !== "*"));
    const hasGlobal = rules.some(r => r.media_id === "*");

    let mediaIds = [...specific];
    if (hasGlobal) {
      const recent = (await ig(env, "/me/media", { params: { fields: "id,timestamp", limit: "10" } })).data || [];
      for (const m of recent) if (!specific.has(m.id)) mediaIds.push(m.id);
    }
    mediaIds = mediaIds.slice(0, 12);

    const max = Number(env.MAX_REPLIES_PER_RUN || 15);
    let lastUsed = await getSetting(env, "last_reply_text");
    for (const mid of mediaIds) {
      if (summary.replied >= max) break;
      const mediaRules = rules.filter(r => r.media_id === mid || r.media_id === "*");
      const oldest = Math.min(...mediaRules.map(r => r.created_at));
      let comments;
      try {
        comments = (await ig(env, `/${mid}/comments`, { params: { fields: "id,text,username,timestamp", limit: "50" } })).data || [];
      } catch (e) {
        summary.errors++; await log(env, `comments ${mid}: ${e.message}`);
        if (STOP_CODES.has(e.code)) { await setSetting(env, "paused", "1"); await log(env, "AUTO-PAUSED: rate limit / block signal"); return summary; }
        continue;
      }
      const ids = comments.map(c => c.id);
      if (!ids.length) continue;
      const done = new Set((await env.DB.prepare(`SELECT comment_id FROM handled WHERE comment_id IN (${ids.map(() => "?").join(",")})`).bind(...ids).all()).results.map(r => r.comment_id));

      for (const c of comments) {
        if (summary.replied >= max) break;
        if (done.has(c.id)) continue;
        summary.checked++;
        const ts = Date.parse(c.timestamp);
        const rule = norm(c.username) === myName ? null : mediaRules.find(r => r.created_at <= ts + 60e3 && matches(r, c.text));
        if (!rule) {
          // remember so we never look again (own comments, old comments, no keyword)
          await env.DB.prepare("INSERT OR IGNORE INTO handled(comment_id,media_id,username,comment_text,status,at) VALUES(?,?,?,?,?,?)")
            .bind(c.id, mid, c.username, (c.text || "").slice(0, 500), "skipped", now()).run();
          continue;
        }
        const reply = pickReply(rule, c.username, lastUsed);
        let replyId = null, status = "replied", dm = null;
        try {
          const r = await ig(env, `/${c.id}/replies`, { method: "POST", body: { message: reply } });
          replyId = r.id; lastUsed = reply; summary.replied++;
        } catch (e) {
          status = "error"; summary.errors++; await log(env, `reply ${c.id}: ${e.message}`);
          if (STOP_CODES.has(e.code)) {
            await setSetting(env, "paused", "1"); await log(env, "AUTO-PAUSED: rate limit / block signal");
            await env.DB.prepare("INSERT OR IGNORE INTO handled(comment_id,media_id,rule_id,username,comment_text,reply_text,status,at) VALUES(?,?,?,?,?,?,?,?)")
              .bind(c.id, mid, rule.id, c.username, (c.text || "").slice(0, 500), reply, "error", now()).run();
            return summary;
          }
        }
        if (rule.dm_text && status === "replied" && now() - ts < 7 * 864e5) {
          try {
            await ig(env, `/me/messages`, { method: "POST", body: { recipient: { comment_id: c.id }, message: { text: rule.dm_text.replace(/\{name\}/g, c.username) } } });
            dm = "sent";
          } catch (e) { dm = "failed: " + e.message.slice(0, 120); }
        }
        await env.DB.prepare("INSERT OR IGNORE INTO handled(comment_id,media_id,rule_id,username,comment_text,reply_text,reply_id,dm_status,status,at) VALUES(?,?,?,?,?,?,?,?,?,?)")
          .bind(c.id, mid, rule.id, c.username, (c.text || "").slice(0, 500), reply, replyId, dm, status, now()).run();
        await new Promise(r => setTimeout(r, 1500)); // space replies out
      }
    }
    if (lastUsed) await setSetting(env, "last_reply_text", lastUsed);
    if (summary.replied || summary.errors) await log(env, `${who}: replied ${summary.replied}, errors ${summary.errors}`);
    return summary;
  } finally {
    await setSetting(env, "lock", 0);
  }
}
