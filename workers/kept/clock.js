/* The Useful Library: Reading Clock results (10 Dec 2026, Raja's Library queue item 1).
   Each device keeps 1 row (its latest test). Readers see how they compare with other Library readers
   once 30 tests are in. No names, no emails, no IPs stored: the device id is hashed.
   Routes on theusefulmedia.com/library/api/clock/*  (served by the kept Worker)
     POST clock/save   {dev, wpm, comp, mins}   comp = questions right out of 3
     POST clock/stats  {eff}                    eff = the reader's effective words a minute */

const MIN_SHOW = 30;
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
const sha = async (s) => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));

const SCHEMA = [
  "CREATE TABLE IF NOT EXISTS lib_clock (dev TEXT PRIMARY KEY, wpm INTEGER NOT NULL, comp INTEGER NOT NULL, eff INTEGER NOT NULL, mins INTEGER, country TEXT, at INTEGER NOT NULL)",
  "CREATE INDEX IF NOT EXISTS lib_clock_eff ON lib_clock(eff)",
  "CREATE TABLE IF NOT EXISTS lib_rate (k TEXT PRIMARY KEY, n INTEGER NOT NULL, exp INTEGER NOT NULL)",
];
let ready = false;
async function schema(env) {
  if (ready) return;
  await env.DB.batch(SCHEMA.map((s) => env.DB.prepare(s)));
  ready = true;
}

async function limited(env, key, max, ttlMs) {
  const now = Date.now();
  const row = await env.DB.prepare("SELECT n, exp FROM lib_rate WHERE k = ?1").bind(key).first();
  if (!row || row.exp < now) { await env.DB.prepare("INSERT INTO lib_rate (k, n, exp) VALUES (?1, 1, ?2) ON CONFLICT(k) DO UPDATE SET n = 1, exp = ?2").bind(key, now + ttlMs).run(); return false; }
  if (row.n >= max) return true;
  await env.DB.prepare("UPDATE lib_rate SET n = n + 1 WHERE k = ?1").bind(key).run();
  return false;
}

async function stats(env, eff) {
  const all = await env.DB.prepare("SELECT COUNT(*) n, AVG(wpm) avg FROM lib_clock").first();
  const n = all?.n || 0;
  const out = { ok: true, n, min: MIN_SHOW };
  if (n >= MIN_SHOW) {
    out.avg = Math.round(all.avg || 0);
    if (eff > 0) {
      const below = await env.DB.prepare("SELECT COUNT(*) n FROM lib_clock WHERE eff < ?1").bind(eff).first();
      out.pct = Math.round(((below?.n || 0) / n) * 100);
    }
  }
  return out;
}

export async function clockApi(req, env, p, J, bad) {
  await schema(env);
  if (req.method !== "POST") return bad(req, "Use POST.", 405);
  let b = {};
  try { b = await req.json(); } catch (e) { return bad(req, "Bad request."); }

  if (p === "clock/stats") return J(req, await stats(env, Math.max(0, Math.min(2000, parseInt(b.eff, 10) || 0))));

  if (p === "clock/save") {
    const dev = String(b.dev || ""), wpm = parseInt(b.wpm, 10), comp = parseInt(b.comp, 10), mins = parseInt(b.mins, 10) || null;
    if (!/^[a-f0-9]{16,64}$/.test(dev) || !(wpm >= 60 && wpm <= 1200) || !(comp >= 0 && comp <= 3)) return bad(req, "Bad request.");
    const ua = (req.headers.get("user-agent") || "").toLowerCase();
    if (!ua || /bot|crawl|spider|headless|curl|wget|python|preview|scan/.test(ua)) return J(req, { ok: true, skipped: true });
    const ip = req.headers.get("cf-connecting-ip") || "x";
    if (await limited(env, "c:" + (await sha(ip)), 20, 3600e3)) return bad(req, "Too many tests from here. Try again in an hour.", 429);
    const eff = Math.round((wpm * comp) / 3);
    const country = (req.cf && req.cf.country) || "";
    await env.DB.prepare("INSERT INTO lib_clock (dev, wpm, comp, eff, mins, country, at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7) ON CONFLICT(dev) DO UPDATE SET wpm = ?2, comp = ?3, eff = ?4, mins = ?5, country = ?6, at = ?7")
      .bind(await sha(dev), wpm, comp, eff, mins, country, Date.now()).run();
    return J(req, await stats(env, eff));
  }
  return bad(req, "Not found.", 404);
}
