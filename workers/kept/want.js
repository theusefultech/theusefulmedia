/* The Useful Library: "Break this one down" votes (10 Dec 2026, Library queue item 3).
   Readers ask for a chapter-by-chapter breakdown of a book the Library doesn't cover yet.
   The counts pick which book pages get built next (queue item 7). 1 vote per device per book.
   No names, emails or IPs stored: the device id is hashed.
   Routes on theusefulmedia.com/library/api/want/*  (served by the kept Worker)
     POST want/add     {book, dev}    book = title-author slug, like nudge-richard-thaler-and-cass-sunstein
     POST want/counts  {books: [..]}  up to 12 slugs
     POST want/ask     {q, dev, page}  a reader's own "Is there a book for that?" question (10 Dec 2026)
     POST want/vote    {cat, book, dev}  The Useful Library Awards 2026 (parity row 7). 1 vote per device per category,
                       changeable until voting closes 31 Dec 2026 23:59 IST.
     POST want/tally   {dev}  per-category counts, only for categories this device voted in (or all, once closed) */

const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
const sha = async (s) => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));
const OK_BOOK = /^[a-z0-9][a-z0-9-]{2,90}$/;

const SCHEMA = [
  "CREATE TABLE IF NOT EXISTS lib_want (book TEXT NOT NULL, dev TEXT NOT NULL, page TEXT, country TEXT, at INTEGER NOT NULL, PRIMARY KEY (book, dev))",
  "CREATE INDEX IF NOT EXISTS lib_want_book ON lib_want(book)",
  "CREATE TABLE IF NOT EXISTS lib_asks (id INTEGER PRIMARY KEY AUTOINCREMENT, q TEXT NOT NULL, dev TEXT NOT NULL, page TEXT, country TEXT, status TEXT DEFAULT 'new', at INTEGER NOT NULL)",
  "CREATE TABLE IF NOT EXISTS lib_votes (cat TEXT NOT NULL, dev TEXT NOT NULL, book TEXT NOT NULL, country TEXT, at INTEGER NOT NULL, PRIMARY KEY (cat, dev))",
  "CREATE TABLE IF NOT EXISTS lib_rate (k TEXT PRIMARY KEY, n INTEGER NOT NULL, exp INTEGER NOT NULL)",
];
// Awards 2026 nominees: every book the Library has broken down, by area. Kept in step with scripts/build_awards.py.
const AWARDS = {
  habits: ["atomic-habits", "tiny-habits", "the-power-of-habit", "the-7-habits-of-highly-effective-people", "the-willpower-instinct", "the-craving-mind"],
  focus: ["deep-work", "indistractable", "digital-minimalism", "four-thousand-weeks", "essentialism", "the-one-thing", "rest", "make-time"],
  money: ["the-psychology-of-money", "i-will-teach-you-to-be-rich", "your-money-or-your-life", "the-little-book-of-common-sense-investing", "the-total-money-makeover", "the-millionaire-next-door", "broke-millennial", "thinking-fast-and-slow"],
  mindset: ["meditations", "the-obstacle-is-the-way", "mindset", "mans-search-for-meaning", "the-courage-to-be-disliked", "the-subtle-art-of-not-giving-a-f-ck"],
};
AWARDS.year = [].concat(AWARDS.habits, AWARDS.focus, AWARDS.money, AWARDS.mindset);
const CLOSE = Date.parse("2026-12-31T18:30:00Z"); // 1 Jan 2027 00:00 IST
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

async function counts(env, books) {
  const out = {};
  for (const b of books) out[b] = 0;
  if (!books.length) return out;
  const q = books.map((_, i) => "?" + (i + 1)).join(",");
  const r = await env.DB.prepare(`SELECT book, COUNT(*) n FROM lib_want WHERE book IN (${q}) GROUP BY book`).bind(...books).all();
  for (const row of r.results || []) out[row.book] = row.n;
  return out;
}

export async function wantApi(req, env, p, J, bad) {
  await schema(env);
  if (req.method !== "POST") return bad(req, "Use POST.", 405);
  let b = {};
  try { b = await req.json(); } catch (e) { return bad(req, "Bad request."); }

  if (p === "want/counts") {
    const books = (Array.isArray(b.books) ? b.books : []).map(String).filter((x) => OK_BOOK.test(x)).slice(0, 12);
    return J(req, { ok: true, counts: await counts(env, books) });
  }

  if (p === "want/add") {
    const book = String(b.book || ""), dev = String(b.dev || ""), page = String(b.page || "").slice(0, 120);
    if (!OK_BOOK.test(book) || !/^[a-f0-9]{16,64}$/.test(dev)) return bad(req, "Bad request.");
    const ua = (req.headers.get("user-agent") || "").toLowerCase();
    if (!ua || /bot|crawl|spider|headless|curl|wget|python|preview|scan/.test(ua)) return J(req, { ok: true, skipped: true });
    const ip = req.headers.get("cf-connecting-ip") || "x";
    if (await limited(env, "w:" + (await sha(ip)), 30, 3600e3)) return bad(req, "Too many taps from here. Try again in an hour.", 429);
    const country = (req.cf && req.cf.country) || "";
    await env.DB.prepare("INSERT OR IGNORE INTO lib_want (book, dev, page, country, at) VALUES (?1, ?2, ?3, ?4, ?5)")
      .bind(book, await sha(dev), page, country, Date.now()).run();
    return J(req, { ok: true, counts: await counts(env, [book]) });
  }
  if (p === "want/ask") {
    const q = String(b.q || "").replace(/\s+/g, " ").trim().slice(0, 300), dev = String(b.dev || ""), page = String(b.page || "").slice(0, 120);
    if (q.length < 8 || !/^[a-f0-9]{16,64}$/.test(dev)) return bad(req, "Write a little more so we can find the right book.");
    const ua = (req.headers.get("user-agent") || "").toLowerCase();
    if (!ua || /bot|crawl|spider|headless|curl|wget|python|preview|scan/.test(ua)) return J(req, { ok: true, skipped: true });
    if (/https?:\/\/|www\./i.test(q)) return bad(req, "No links, please. Just the question.");
    const ip = req.headers.get("cf-connecting-ip") || "x";
    if (await limited(env, "a:" + (await sha(ip)), 5, 3600e3)) return bad(req, "That's a lot of questions. Try again in an hour.", 429);
    await env.DB.prepare("INSERT INTO lib_asks (q, dev, page, country, at) VALUES (?1, ?2, ?3, ?4, ?5)").bind(q, await sha(dev), page, (req.cf && req.cf.country) || "", Date.now()).run();
    return J(req, { ok: true });
  }
  if (p === "want/vote") {
    const cat = String(b.cat || ""), book = String(b.book || ""), dev = String(b.dev || "");
    if (!AWARDS[cat] || !AWARDS[cat].includes(book) || !/^[a-f0-9]{16,64}$/.test(dev)) return bad(req, "Bad request.");
    if (Date.now() >= CLOSE) return bad(req, "Voting closed on 31 Dec. The winners are on this page.", 410);
    const ua = (req.headers.get("user-agent") || "").toLowerCase();
    if (!ua || /bot|crawl|spider|headless|curl|wget|python|preview|scan/.test(ua)) return J(req, { ok: true, skipped: true });
    const ip = req.headers.get("cf-connecting-ip") || "x";
    if (await limited(env, "v:" + (await sha(ip)), 40, 3600e3)) return bad(req, "Too many votes from here. Try again in an hour.", 429);
    await env.DB.prepare("INSERT INTO lib_votes (cat, dev, book, country, at) VALUES (?1, ?2, ?3, ?4, ?5) ON CONFLICT(cat, dev) DO UPDATE SET book = ?3, at = ?5")
      .bind(cat, await sha(dev), book, (req.cf && req.cf.country) || "", Date.now()).run();
    return J(req, { ok: true, ...(await tally(env, await sha(dev))) });
  }
  if (p === "want/tally") {
    const dev = String(b.dev || "");
    return J(req, { ok: true, ...(await tally(env, /^[a-f0-9]{16,64}$/.test(dev) ? await sha(dev) : "")) });
  }
  return bad(req, "Not found.", 404);
}

// Counts are shown only for categories this device has voted in, so early votes don't sway later ones.
// Once voting closes, everyone sees every count (the build at 00:10 IST on 1 Jan bakes the winners into the page).
async function tally(env, hdev) {
  const closed = Date.now() >= CLOSE;
  const mine = {};
  if (hdev) {
    const r = await env.DB.prepare("SELECT cat, book FROM lib_votes WHERE dev = ?1").bind(hdev).all();
    for (const row of r.results || []) mine[row.cat] = row.book;
  }
  const r = await env.DB.prepare("SELECT cat, book, COUNT(*) n FROM lib_votes GROUP BY cat, book").all();
  const counts = {}, totals = {};
  for (const row of r.results || []) {
    totals[row.cat] = (totals[row.cat] || 0) + row.n;
    if (!closed && !mine[row.cat]) continue;
    (counts[row.cat] = counts[row.cat] || {})[row.book] = row.n;
  }
  const voters = (await env.DB.prepare("SELECT COUNT(DISTINCT dev) n FROM lib_votes").first() || {}).n || 0;
  return { closed, mine, counts, totals, voters };
}
