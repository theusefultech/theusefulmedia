/* The Useful Library: the Applied card (10 Dec 2026, Raja "A" on the build plan and style frame).
   Readers react to a book in 1 tap. "Still applying it" can ask for a day-30 email. The day-30 answer
   (still applying or dropped it) is the Applied score. The score is only shown once a book has 10 answers.
   Routes on theusefulmedia.com/library/api/applied/*  (served by the kept Worker, which already holds the mail binding)
     POST react  {book, kind, dev, email?}  kind: applying | changed | summary | reread
     POST stats  {book}
     POST answer {t, yes}   (from the day-30 email link; the page posts on a tap, so email scanners log nothing)
   Cron (every 15 min, from kept): sends due day-30 emails, max 40 a run, 3 tries each. */

const SITE = "https://theusefulmedia.com";
const KINDS = ["applying", "changed", "summary", "reread"];
const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,}$/i;
const BOOK = /^[a-z0-9-]{2,80}$/;
const MIN_SHOW = 10;
const DAY = 864e5;
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
const rnd = (n) => { const a = new Uint8Array(n); crypto.getRandomValues(a); return hex(a); };
const sha = async (s) => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const SCHEMA = [
  "CREATE TABLE IF NOT EXISTS lib_react (book TEXT NOT NULL, kind TEXT NOT NULL, dev TEXT NOT NULL, at INTEGER NOT NULL, PRIMARY KEY (book, kind, dev))",
  "CREATE TABLE IF NOT EXISTS lib_check (id INTEGER PRIMARY KEY AUTOINCREMENT, book TEXT NOT NULL, title TEXT, email TEXT NOT NULL, tok TEXT NOT NULL UNIQUE, due INTEGER NOT NULL, sent INTEGER NOT NULL DEFAULT 0, tries INTEGER NOT NULL DEFAULT 0, answer INTEGER, answered INTEGER, country TEXT, UNIQUE (book, email))",
  "CREATE INDEX IF NOT EXISTS lib_check_due ON lib_check(sent, due)",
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

function botLike(req) {
  const ua = (req.headers.get("user-agent") || "").toLowerCase();
  return !ua || /bot|crawl|spider|headless|curl|wget|python|preview|scan/.test(ua);
}

export async function stats(env, book) {
  const r = await env.DB.prepare("SELECT kind, COUNT(*) n FROM lib_react WHERE book = ?1 GROUP BY kind").bind(book).all();
  const counts = Object.fromEntries(KINDS.map((k) => [k, 0]));
  for (const x of r.results || []) counts[x.kind] = x.n;
  const a = await env.DB.prepare("SELECT COUNT(*) n, SUM(answer) yes FROM lib_check WHERE book = ?1 AND answer IS NOT NULL").bind(book).first();
  const n = a?.n || 0, yes = a?.yes || 0;
  const out = { ok: true, counts, answers: n, min: MIN_SHOW };
  if (n >= MIN_SHOW) {
    out.pct = Math.round((yes / n) * 100);
    out.yes = yes; out.no = n - yes;
    const rows = await env.DB.prepare("SELECT answer, country FROM lib_check WHERE book = ?1 AND answer IS NOT NULL ORDER BY answered DESC LIMIT 4").bind(book).all();
    out.recent = (rows.results || []).map((x) => ({ yes: !!x.answer, where: x.country || "" }));
  }
  return out;
}

export async function appliedApi(req, env, p, J, bad) {
  await schema(env);
  if (req.method !== "POST") return bad(req, "Use POST.", 405);
  let b = {};
  try { b = await req.json(); } catch (e) { return bad(req, "Bad request."); }
  const ip = req.headers.get("cf-connecting-ip") || "x";

  if (p === "applied/stats") {
    const book = String(b.book || "");
    if (!BOOK.test(book)) return bad(req, "Unknown book.");
    return J(req, await stats(env, book));
  }

  if (p === "applied/react") {
    const book = String(b.book || ""), kind = String(b.kind || ""), dev = String(b.dev || "");
    if (!BOOK.test(book) || !KINDS.includes(kind) || !/^[a-f0-9]{16,64}$/.test(dev)) return bad(req, "Bad request.");
    if (botLike(req)) return J(req, { ok: true, skipped: true });
    if (await limited(env, "r:" + (await sha(ip)), 40, 3600e3)) return bad(req, "Too many taps. Try again in an hour.", 429);
    await env.DB.prepare("INSERT OR IGNORE INTO lib_react (book, kind, dev, at) VALUES (?1, ?2, ?3, ?4)").bind(book, kind, await sha(dev), Date.now()).run();
    let check = false;
    const email = String(b.email || "").trim().toLowerCase();
    if (kind === "applying" && email) {
      if (!EMAIL.test(email)) return bad(req, "That email doesn't look right.");
      if (await limited(env, "e:" + (await sha(ip)), 10, DAY)) return bad(req, "Too many sign-ups from here today.", 429);
      const title = String(b.title || "").replace(/[<>\u0000-\u001f]/g, "").slice(0, 120);
      const country = (req.cf && req.cf.country) || "";
      await env.DB.prepare("INSERT OR IGNORE INTO lib_check (book, title, email, tok, due, country) VALUES (?1, ?2, ?3, ?4, ?5, ?6)")
        .bind(book, title, email, rnd(16), Date.now() + 30 * DAY, country).run();
      check = true;
    }
    return J(req, { ok: true, check, ...(await stats(env, book)) });
  }

  if (p === "applied/answer") {
    const t = String(b.t || "");
    if (!/^[a-f0-9]{32}$/.test(t)) return bad(req, "This link has expired.");
    const row = await env.DB.prepare("SELECT id, book, answer FROM lib_check WHERE tok = ?1").bind(t).first();
    if (!row) return bad(req, "This link has expired.");
    if (row.answer === null) await env.DB.prepare("UPDATE lib_check SET answer = ?1, answered = ?2 WHERE id = ?3").bind(b.yes ? 1 : 0, Date.now(), row.id).run();
    return J(req, { ok: true, already: row.answer !== null, ...(await stats(env, row.book)) });
  }
  return bad(req, "Not found.", 404);
}

function mail(row) {
  const link = `${SITE}/library/books/${row.book}/?applied=${row.tok}#applied`;
  const t = esc(row.title || "the book");
  const btn = (href, label, bg) => `<a href="${href}" style="display:inline-block;background:${bg};color:#ffffff;text-decoration:none;font-weight:600;padding:13px 22px;border-radius:12px;margin:0 8px 8px 0">${label}</a>`;
  const html = `<div style="font-family:-apple-system,BlinkMacSystemFont,system-ui,sans-serif;font-size:16px;line-height:1.55;color:#1C2B24;max-width:520px">
<p>30 days ago you said you were applying ${t}.</p>
<p>Are you still using it? 1 tap, and your answer goes on the book's Applied card for the next reader.</p>
<p>${btn(link + "&a=1", "Still applying it", "#2F6B4F")}${btn(link + "&a=0", "Dropped it", "#9A3B2E")}</p>
<p style="color:#4A5A52;font-size:14px">No other emails come from this check. You signed up on The Useful Library.</p>
<p>Regards,<br>Raja<br><a href="${SITE}" style="color:#2F6B4F">theusefulmedia.com</a></p></div>`;
  const text = `30 days ago you said you were applying ${row.title || "the book"}. Are you still using it? Answer here: ${link}\n\nRegards,\nRaja\ntheusefulmedia.com`;
  return { subject: `Still using ${row.title || "it"}?`, html, text };
}

export async function runApplied(env) {
  await schema(env);
  const due = await env.DB.prepare("SELECT * FROM lib_check WHERE sent = 0 AND tries < 3 AND due <= ?1 ORDER BY due LIMIT 40").bind(Date.now()).all();
  let sent = 0, failed = 0;
  for (const row of due.results || []) {
    const m = mail(row);
    let res = { ok: false };
    if (env.MAIL) { try { res = await env.MAIL.send({ to: row.email, subject: m.subject, html: m.html, text: m.text }); } catch (e) { res = { ok: false }; } }
    if (res.ok) { sent++; await env.DB.prepare("UPDATE lib_check SET sent = 1, tries = tries + 1 WHERE id = ?1").bind(row.id).run(); }
    else { failed++; await env.DB.prepare("UPDATE lib_check SET tries = tries + 1 WHERE id = ?1").bind(row.id).run(); }
  }
  return { sent, failed };
}
