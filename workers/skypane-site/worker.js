// skypane.app (11 Dec 2026, Raja "A"): the Skypane page's own address.
// The files stay in 1 place, theusefulmedia.com/skypane/, and this Worker serves them on skypane.app.
// theusefulmedia.com/skypane/ forwards people here with a Redirect Rule; this Worker reads /skypane/index.html, which the rule leaves alone.
const ORIGIN = "https://theusefulmedia.com";
// Only the Skypane page's own files are served here. Every other theusefulmedia.com path goes back to theusefulmedia.com.
const FILES = new Set(["/favicon.svg", "/apple-touch-icon.png", "/tech/tech.js", "/apps/hit.js"]);
const own = (p) => p.startsWith("/skypane/") || p.startsWith("/apps/api/") || FILES.has(p);

// ---------- Fog notes (11 Dec 2026): a note written on the rainy window, kept in KV, opened at /c/<id> ----------
const J = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const num = (v, lo, hi) => (typeof v === "number" && isFinite(v) ? Math.min(hi, Math.max(lo, v)) : null);

async function cardSave(req, env) {
  if (!env.CARDS) return J({ ok: false, code: "off" }, 503);
  const raw = await req.text();
  if (raw.length > 120000) return J({ ok: false, code: "big" }, 413);
  let b; try { b = JSON.parse(raw); } catch (e) { return J({ ok: false, code: "json" }, 400); }
  const w = num(b && b.w, 100, 10000), h = num(b && b.h, 100, 10000);
  if (!w || !h || !Array.isArray(b.strokes) || !b.strokes.length || b.strokes.length > 400) return J({ ok: false, code: "shape" }, 400);
  let pts = 0; const strokes = [];
  for (const st of b.strokes) {
    if (!Array.isArray(st) || !st.length) continue;
    const out = [];
    for (const p of st) {
      if (!Array.isArray(p)) continue;
      const x = num(p[0], -0.2, 1.2), y = num(p[1], -0.2, 1.2), t = num(p[2], 0, 3600);
      if (x === null || y === null || t === null) continue;
      out.push([Math.round(x * 1e4) / 1e4, Math.round(y * 1e4) / 1e4, Math.round(t * 100) / 100]);
      if (++pts > 4000) return J({ ok: false, code: "long" }, 400);
    }
    if (out.length) strokes.push(out);
  }
  if (!strokes.length) return J({ ok: false, code: "empty" }, 400);
  // At most 30 notes an hour from 1 address.
  const ip = req.headers.get("cf-connecting-ip") || "x", hour = Math.floor(Date.now() / 36e5), rk = "rl:" + ip + ":" + hour;
  const n = parseInt((await env.CARDS.get(rk)) || "0", 10);
  if (n >= 30) return J({ ok: false, code: "slow" }, 429);
  await env.CARDS.put(rk, String(n + 1), { expirationTtl: 3700 });
  const abc = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  const id = Array.from(crypto.getRandomValues(new Uint8Array(9)), (v) => abc[v % abc.length]).join("");
  const world = typeof b.world === "string" && /^[a-z0-9-]{1,40}$/.test(b.world) ? b.world : "lake-village-painted";
  await env.CARDS.put("c:" + id, JSON.stringify({ v: 1, world, w: Math.round(w), h: Math.round(h), strokes, at: new Date().toISOString().slice(0, 10) }), { expirationTtl: 400 * 86400 });
  return J({ ok: true, id, url: "https://skypane.app/c/" + id });
}

async function cardGet(id, env) {
  if (!env.CARDS || !/^[A-Za-z0-9]{6,16}$/.test(id)) return J({ ok: false }, 404);
  const v = await env.CARDS.get("c:" + id);
  return v ? J({ ok: true, card: JSON.parse(v) }) : J({ ok: false }, 404);
}

// ---------- Friends and gifts between Macs (11 Dec 2026, L-125) ----------
// A Mac says hello once and gets an id, a secret key and a 6-letter friend code. 2 Macs that add each other's code
// are friends. Friends can send each other a gift, a snowball or a short note; the other Mac picks them up from its
// inbox. No names, no emails, no accounts. Everything lives in the CARDS store and expires by itself.
const CODE_ABC = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789", KINDS = new Set(["gift", "snowball", "note", "wave"]);
const hex = (n) => Array.from(crypto.getRandomValues(new Uint8Array(n)), (b) => b.toString(16).padStart(2, "0")).join("");
const sha = async (t) => Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t))), (b) => b.toString(16).padStart(2, "0")).join("");
const YEAR = 400 * 86400;
async function macAuth(env, b) {
  if (!b || !/^[0-9a-f]{16}$/.test(b.id || "") || !/^[0-9a-f]{32}$/.test(b.key || "")) return null;
  const m = JSON.parse((await env.CARDS.get("mac:" + b.id)) || "null");
  return m && m.k === (await sha(b.key)) ? m : null;
}
async function limit(env, key, max, ttl) {
  const n = parseInt((await env.CARDS.get(key)) || "0", 10);
  if (n >= max) return false;
  await env.CARDS.put(key, String(n + 1), { expirationTtl: ttl });
  return true;
}
async function macApi(path, req, env) {
  if (!env.CARDS) return J({ ok: false, code: "off" }, 503);
  if (req.method !== "POST") return J({ ok: false, code: "method" }, 405);
  let b; try { b = JSON.parse((await req.text()).slice(0, 2000)); } catch (e) { return J({ ok: false, code: "json" }, 400); }
  const day = Math.floor(Date.now() / 864e5);
  if (path === "/api/mac/hello") {
    const ip = req.headers.get("cf-connecting-ip") || "x";
    if (!(await limit(env, "rlh:" + ip + ":" + day, 20, 90000))) return J({ ok: false, code: "slow" }, 429);
    const id = hex(8), key = hex(16); let code = "";
    for (let t = 0; t < 5; t++) { code = Array.from(crypto.getRandomValues(new Uint8Array(6)), (x) => CODE_ABC[x % 32]).join(""); if (!(await env.CARDS.get("code:" + code))) break; code = ""; }
    if (!code) return J({ ok: false, code: "busy" }, 503);
    await env.CARDS.put("mac:" + id, JSON.stringify({ k: await sha(key), code, f: [] }), { expirationTtl: YEAR });
    await env.CARDS.put("code:" + code, id, { expirationTtl: YEAR });
    return J({ ok: true, id, key, code });
  }
  const me = await macAuth(env, b);
  if (!me) return J({ ok: false, code: "who" }, 401);
  if (path === "/api/mac/ping") { // 1 mark per Mac per week, for an honest count of Macs in use; also keeps the Mac's record alive
    const week = Math.floor((day + 3) / 7);
    await env.CARDS.put("act:" + week + ":" + b.id, "1", { expirationTtl: 21 * 86400 });
    await env.CARDS.put("mac:" + b.id, JSON.stringify(me), { expirationTtl: YEAR });
    await env.CARDS.put("code:" + me.code, b.id, { expirationTtl: YEAR });
    return J({ ok: true, code: me.code, friends: me.f.length });
  }
  if (path === "/api/mac/friend") {
    const code = String(b.code || "").toUpperCase().replace(/[^A-Z0-9]/g, "");
    if (code.length !== 6 || code === me.code) return J({ ok: false, code: "code" }, 400);
    if (!(await limit(env, "rlf:" + b.id + ":" + day, 30, 90000))) return J({ ok: false, code: "slow" }, 429);
    const other = await env.CARDS.get("code:" + code);
    if (!other) return J({ ok: false, code: "nobody" }, 404);
    if (!me.f.includes(code)) { if (me.f.length >= 20) return J({ ok: false, code: "full" }, 400); me.f.push(code); await env.CARDS.put("mac:" + b.id, JSON.stringify(me), { expirationTtl: YEAR }); }
    const o = JSON.parse((await env.CARDS.get("mac:" + other)) || "null");
    return J({ ok: true, friends: me.f, mutual: !!(o && o.f.includes(me.code)) }); // a friendship counts once both sides added each other
  }
  if (path === "/api/mac/gift") {
    const to = String(b.to || "").toUpperCase(), kind = String(b.kind || ""), text = String(b.text || "").replace(/[\u0000-\u001f<>]/g, "").slice(0, 80);
    if (!KINDS.has(kind) || !me.f.includes(to)) return J({ ok: false, code: "shape" }, 400);
    const other = await env.CARDS.get("code:" + to), o = other && JSON.parse((await env.CARDS.get("mac:" + other)) || "null");
    if (!o || !o.f.includes(me.code)) return J({ ok: false, code: "not_friends" }, 403);
    if (!(await limit(env, "rlg:" + b.id + ":" + day, 60, 90000))) return J({ ok: false, code: "slow" }, 429);
    const box = JSON.parse((await env.CARDS.get("inbox:" + other)) || "[]");
    box.push({ from: me.code, kind, text, at: Date.now() });
    await env.CARDS.put("inbox:" + other, JSON.stringify(box.slice(-20)), { expirationTtl: 30 * 86400 });
    return J({ ok: true });
  }
  if (path === "/api/mac/inbox") { // hands over what is waiting and empties the box
    const box = JSON.parse((await env.CARDS.get("inbox:" + b.id)) || "[]");
    if (box.length) await env.CARDS.delete("inbox:" + b.id);
    return J({ ok: true, items: box, friends: me.f });
  }
  return J({ ok: false }, 404);
}

export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    if (u.hostname === "www.skypane.app") return Response.redirect("https://skypane.app" + u.pathname + u.search, 301);
    let path = u.pathname;
    if (path.startsWith("/api/mac/")) return macApi(path, req, env);
    if (path === "/api/card" && req.method === "POST") return cardSave(req, env);
    if (path.startsWith("/api/card/") && req.method === "GET") return cardGet(path.slice(10), env);
    if (path === "/card" || path === "/card/" || /^\/c\/[A-Za-z0-9]{6,16}\/?$/.test(path)) {
      const page = await fetch(ORIGIN + "/skypane/card/index.html", { headers: { "x-skypane-proxy": "1" } });
      return new Response(page.body, { status: page.status, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "max-age=300" } });
    }
    if (path === "/" || path === "/index.html") path = "/skypane/index.html";
    else if (path === "/skypane/" || path === "/skypane" || path === "/skypane/index.html") return Response.redirect("https://skypane.app/" + u.search, 301);
    else if (path === "/robots.txt") return new Response("User-agent: *\nAllow: /\n", { headers: { "content-type": "text/plain" } });
    else if (!own(path)) return path.length > 1 && /^\/[a-z0-9]/.test(path) && !path.startsWith("/skypane") ? Response.redirect(ORIGIN + path + u.search, 301) : Response.redirect("https://skypane.app/", 302);

    const headers = new Headers(req.headers);
    headers.set("x-skypane-proxy", "1");
    let body = null;
    if (req.method === "POST" && path.startsWith("/apps/api/")) {
      // Visitor stats: count this page as /skypane/, not as the home page.
      // The stats API only takes calls from theusefulmedia.com, and both sites are Raja's own.
      headers.set("origin", ORIGIN);
      headers.set("referer", ORIGIN + "/skypane/");
      body = await req.text();
      try {
        const j = JSON.parse(body);
        if (j.path === "/") j.path = "/skypane/";
        if (j.l === "/") j.l = "/skypane/";
        body = JSON.stringify(j);
      } catch (e) {}
    } else if (req.method !== "GET" && req.method !== "HEAD") {
      return new Response("Method not allowed", { status: 405 });
    }

    const res = await fetch(ORIGIN + path + u.search, { method: req.method, headers, body, redirect: "manual" });
    if (path !== "/skypane/index.html") return res;

    return new HTMLRewriter()
      .on('link[rel="canonical"]', { element(e) { e.setAttribute("href", "https://skypane.app/"); } })
      .on('meta[property="og:url"]', { element(e) { e.setAttribute("content", "https://skypane.app/"); } })
      .on("a[href]", {
        element(e) {
          const v = e.getAttribute("href") || "";
          if (v === "/skypane/") e.setAttribute("href", "/");
          else if (v === "/skypane/card/") e.setAttribute("href", "/card");
          else if (v.startsWith("/") && !v.startsWith("//") && !v.startsWith("/skypane/")) e.setAttribute("href", ORIGIN + v);
        },
      })
      .transform(res);
  },
};
