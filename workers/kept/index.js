/* Kept: The Useful Life monthly book test. 9 Dec 2026 (Raja, build plan "A", https://claude.ai/artifact/JXfW3bv4CZ9rxVhaZMfMef)
   Routes on theusefulmedia.com:
     /kept/api/*   JSON API for the static pages in /kept/ (signup, sign-in, today, check-in, numbers, settings, delete)
     /kept/cal/*   private calendar feed per member (.ics), all 30 days
   Data: D1 useful-kept. Email: the useful-apps Worker's private KeptMail entrypoint (service binding MAIL), which holds the Resend key.
   Cron every 15 minutes: the daily nudge at each member's chosen local time, retries, and 1 alert to Raja if more than 5% fail.
   Check-ins only happen on a tap in the page (POST), so email scanners that open links never log anything. */
import { KIT } from "./kit.js";
import { appliedApi, runApplied } from "./applied.js";
import { clockApi } from "./clock.js";
import { wantApi } from "./want.js";

const SITE = "https://theusefulmedia.com";
const ORIGINS = [SITE, "https://www.theusefulmedia.com"];
const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,}$/i;
const DEVICES = ["android", "iphone", "windows", "mac", "none"];
const PUBLIC_START = "2027-01-04"; // public start, Mon 4 Jan 2027 (Raja "A", 8 Dec)
const SESSION_DAYS = 90;
const RAJA = "raja@theusefultech.com";

const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
const rnd = (n) => { const a = new Uint8Array(n); crypto.getRandomValues(a); return hex(a); };
const sha = async (s) => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));
const clean = (s, n) => String(s ?? "").replace(/[\u0000-\u001f\u007f<>]/g, " ").replace(/\s+/g, " ").trim().slice(0, n);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

function cors(req) {
  const o = req.headers.get("origin");
  return ORIGINS.includes(o) ? { "access-control-allow-origin": o, "access-control-allow-credentials": "true", vary: "origin" } : {};
}
const J = (req, data, status = 200, extra = {}) => new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-robots-tag": "noindex", ...cors(req), ...extra } });
const bad = (req, error, status = 400) => J(req, { ok: false, error }, status);

// ---------- time ----------
function okTz(tz) { try { new Intl.DateTimeFormat("en-US", { timeZone: tz }); return true; } catch (e) { return false; } }
function localParts(tz, t = Date.now()) {
  const f = new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
  const p = Object.fromEntries(f.formatToParts(new Date(t)).map((x) => [x.type, x.value]));
  return { date: `${p.year}-${p.month}-${p.day}`, min: (+p.hour % 24) * 60 + +p.minute };
}
const dayMs = 864e5;
const addDays = (d, n) => new Date(Date.parse(d + "T00:00:00Z") + n * dayMs).toISOString().slice(0, 10);
const diffDays = (a, b) => Math.round((Date.parse(b + "T00:00:00Z") - Date.parse(a + "T00:00:00Z")) / dayMs);
function dayOf(m, t = Date.now()) { return diffDays(m.start_date, localParts(m.tz, t).date) + 1; } // 1..30 during the test
// UTC ms for a local wall time in tz (2 passes handle daylight saving edges)
function zonedUtc(date, min, tz) {
  const want = Date.parse(date + "T00:00:00Z") + min * 60000;
  let t = want;
  for (let i = 0; i < 2; i++) {
    const p = localParts(tz, t);
    const got = Date.parse(p.date + "T00:00:00Z") + p.min * 60000;
    t += want - got;
  }
  return t;
}
const icsStamp = (t) => new Date(t).toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");

// ---------- storage helpers ----------
async function rateLimited(env, key, max, windowSec) {
  const now = Math.floor(Date.now() / 1000), k = `${key}:${Math.floor(now / windowSec)}`;
  await env.DB.prepare("INSERT INTO rate (k, n, exp) VALUES (?1, 1, ?2) ON CONFLICT(k) DO UPDATE SET n = n + 1").bind(k, now + windowSec).run();
  const r = await env.DB.prepare("SELECT n FROM rate WHERE k = ?1").bind(k).first();
  return r && r.n > max;
}
async function ipKey(req) { return (await sha((req.headers.get("cf-connecting-ip") || "0") + "kept")).slice(0, 16); }
async function kv(env, k) { return (await env.DB.prepare("SELECT v FROM kv WHERE k = ?1").bind(k).first().catch(() => null))?.v ?? null; }

async function newLink(env, memberId, hours) {
  const code = rnd(18);
  await env.DB.prepare("INSERT INTO links (code_hash, member_id, exp) VALUES (?1, ?2, ?3)").bind(await sha(code), memberId, Date.now() + hours * 3600e3).run();
  return code;
}
async function session(req, env) {
  const c = req.headers.get("cookie") || "", m = c.match(/(?:^|;\s*)kept=([a-f0-9]{48})/);
  if (!m) return null;
  const s = await env.DB.prepare("SELECT member_id, exp FROM sessions WHERE token_hash = ?1").bind(await sha(m[1])).first();
  if (!s || s.exp < Date.now()) return null;
  return env.DB.prepare("SELECT * FROM members WHERE id = ?1").bind(s.member_id).first();
}
async function startSession(env, memberId) {
  const tok = rnd(24);
  await env.DB.prepare("INSERT INTO sessions (token_hash, member_id, exp) VALUES (?1, ?2, ?3)").bind(await sha(tok), memberId, Date.now() + SESSION_DAYS * dayMs).run();
  return `kept=${tok}; Path=/kept; Max-Age=${SESSION_DAYS * 86400}; HttpOnly; Secure; SameSite=Lax`;
}

// ---------- email ----------
const fmtMin = (n) => n == null ? "" : `${Math.floor(n / 60)}h ${String(n % 60).padStart(2, "0")}m`;
function shell(m, inner, pre) {
  const unsub = `${SITE}/kept/api/unsub?k=${m.cal_key}`, del = `${SITE}/kept/settings/#delete`;
  return `<!DOCTYPE html><html><head><meta name="color-scheme" content="light dark"><meta name="supported-color-schemes" content="light dark"></head>
<body style="margin:0;padding:0;background:#FAFAF8"><div style="display:none;max-height:0;overflow:hidden">${esc(pre)}</div>
<div style="font:16px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#17172B;max-width:520px;margin:0 auto;padding:24px 20px">
<p style="margin:0 0 18px;font-weight:700;font-size:15px"><span style="display:inline-block;width:10px;height:14px;background:#7C5CFC;vertical-align:-2px;margin-right:8px"></span>Kept</p>
${inner}
<p style="margin:28px 0 0;font-size:13px;color:#6A6982">Kept is a 30-day test from The Useful Life. You get 1 email a day at the time you chose.<br>
<a href="${unsub}" style="color:#6A6982">Stop these emails</a> · <a href="${del}" style="color:#6A6982">Delete everything</a> · <a href="${SITE}/kept/settings/" style="color:#6A6982">Change the time</a></p>
</div></body></html>`;
}
const button = (href, label) => `<a href="${href}" style="display:inline-block;background:#7C5CFC;color:#ffffff;text-decoration:none;font-weight:700;padding:13px 22px;border-radius:12px">${label}</a>`;
function listHeaders(m) { return { "List-Unsubscribe": `<${SITE}/kept/api/unsub?k=${m.cal_key}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" }; }

async function send(env, m, kind, day, subject, html, text) {
  let res = { ok: false, error: "no mail binding" };
  if (env.MAIL) { try { res = await env.MAIL.send({ to: m.email, subject, html, text, headers: listHeaders(m) }); } catch (e) { res = { ok: false, error: String(e && e.message || e).slice(0, 160) }; } }
  await env.DB.prepare("INSERT INTO mail_log (member_id, kind, day, status, tries, err) VALUES (?1, ?2, ?3, ?4, 1, ?5)").bind(m.id, kind, day ?? null, res.ok ? "sent" : "failed", res.ok ? null : res.error || "").run().catch(() => {});
  return res.ok;
}

async function signinMail(env, m, code, fresh) {
  const link = `${SITE}/kept/in/#c=${code}`;
  const starts = m.start_date > localParts(m.tz).date;
  const inner = fresh
    ? `<h1 style="font-size:24px;line-height:1.2;margin:0 0 10px">Your spot is saved.</h1>
<p style="margin:0 0 6px">Kept starts on <b>${esc(longDate(m.start_date))}</b>: Indistractable by Nir Eyal, 30 days, measured by your daily phone time.</p>
<p style="margin:0 0 18px;color:#4E4E64">Tap below to confirm it's you. This link works for 7 days on any device.</p>${button(link, "Confirm my spot")}`
    : `<h1 style="font-size:24px;line-height:1.2;margin:0 0 10px">Sign in to Kept</h1>
<p style="margin:0 0 18px;color:#4E4E64">Tap below on the device you want to use. The link works for 7 days. You stay signed in on that device for 90 days.</p>${button(link, "Open Kept")}`;
  const text = `${fresh ? "Your Kept spot is saved." : "Sign in to Kept."}\n\nOpen this link: ${link}\n`;
  return send(env, m, fresh ? "welcome" : "signin", null, fresh ? (starts ? `Your Kept spot: starts ${shortDate(m.start_date)}` : "Your Kept spot is saved") : "Your Kept sign-in link", shell(m, inner, "Tap to confirm"), text);
}
const longDate = (d) => new Date(d + "T12:00:00Z").toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", timeZone: "UTC" });
const shortDate = (d) => new Date(d + "T12:00:00Z").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" });

async function nudgeMail(env, m, day) {
  const k = KIT.days[day];
  const code = await newLink(env, m.id, 48);
  const open = `${SITE}/kept/today/?k=${code}`;
  const wk = KIT.weeks.find((w) => day >= w.from && day <= w.to);
  const kept = await env.DB.prepare("SELECT COUNT(*) n FROM checkins WHERE member_id = ?1 AND status = 'kept'").bind(m.id).first();
  const guide = k.g ? `<p style="margin:14px 0 0"><a href="${SITE}/kept/guide/${m.device === "none" ? "paper" : m.device}/${k.g === "average" ? "" : k.g + "/"}" style="color:#6545E0;font-weight:700">Open the ${deviceName(m.device)} guide</a></p>` : "";
  const inner = `<p style="margin:0 0 4px;color:#6A6982;font-size:14px">Day ${day} of 30 · Week ${wk.n}: ${esc(wk.title)}</p>
<h1 style="font-size:22px;line-height:1.3;margin:0 0 10px">${esc(k.a)}</h1>
<p style="margin:0 0 20px;color:#4E4E64">${esc(k.w)}</p>
${button(open, "Check in for today")}${guide}
<p style="margin:22px 0 0;color:#6A6982;font-size:14px">${kept?.n || 0} ${kept?.n === 1 ? "day" : "days"} kept so far. Missed one? You can log yesterday until midnight.</p>`;
  return send(env, m, "nudge", day, k.s, shell(m, inner, k.a), `Day ${day} of 30\n\n${k.a}\n\n${k.w}\n\nCheck in: ${open}\n`);
}
const deviceName = (d) => ({ android: "Android", iphone: "iPhone", windows: "Windows", mac: "Mac", none: "paper" })[d] || "device";

// ---------- calendar ----------
function icsFor(m) {
  const lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//The Useful Life//Kept//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    "X-WR-CALNAME:Kept: Indistractable", "X-WR-CALDESC:Your 30-day Kept test from The Useful Life", "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"];
  const stamp = icsStamp(Date.now());
  for (const [d, at, len, title, g] of KIT.cal) {
    const date = addDays(m.start_date, d - 1);
    const min = at === "nudge" ? m.nudge_min : +at.slice(0, 2) * 60 + +at.slice(3);
    const t = zonedUtc(date, min, m.tz);
    const k = KIT.days[d];
    const url = g ? `${SITE}/kept/guide/${m.device === "none" ? "paper" : m.device}/${g === "average" ? "" : g + "/"}` : `${SITE}/kept/today/`;
    const desc = `Day ${d} of 30. ${k.a} ${k.w} Open Kept: ${url}`;
    lines.push("BEGIN:VEVENT", `UID:kept-${m.cal_key.slice(0, 12)}-${d}-${at.replace(":", "")}@theusefulmedia.com`, `DTSTAMP:${stamp}`,
      `DTSTART:${icsStamp(t)}`, `DTEND:${icsStamp(t + len * 60000)}`, `SUMMARY:${icsText(title || "Kept " + k.s.replace(/^Day (\d+): /, "day $1: "))}`, `DESCRIPTION:${icsText(desc)}`, `URL:${url}`, "TRANSP:TRANSPARENT", "END:VEVENT");
  }
  lines.push("END:VCALENDAR");
  return lines.map(fold).join("\r\n") + "\r\n";
}
const icsText = (s) => String(s).replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\n/g, "\\n");
function fold(l) { const out = []; let s = l; while (new TextEncoder().encode(s).length > 74) { let i = 74; while (new TextEncoder().encode(s.slice(0, i)).length > 74) i--; out.push(s.slice(0, i)); s = " " + s.slice(i); } out.push(s); return out.join("\r\n"); }

// ---------- today state ----------
async function state(env, m) {
  const now = localParts(m.tz), day = diffDays(m.start_date, now.date) + 1;
  const rows = (await env.DB.prepare("SELECT day, status, note FROM checkins WHERE member_id = ?1 ORDER BY day").bind(m.id).all()).results;
  const k = day >= 1 && day <= 30 ? KIT.days[day] : null;
  const wk = k ? KIT.weeks.find((w) => day >= w.from && day <= w.to) : null;
  return {
    ok: true,
    me: { name: m.name || "", device: m.device, tz: m.tz, nudge: m.nudge_min, email: m.email.replace(/^(.).*?(@.*)$/, "$1•••$2"), confirmed: !!m.confirmed },
    test: { id: KIT.id, book: KIT.book, author: KIT.author, link: KIT.link, measure: KIT.measure },
    start: m.start_date, today: now.date, day, inTest: day >= 1 && day <= 30, ended: day > 30,
    action: k ? { a: k.a, w: k.w, guide: k.g || null } : null, week: wk,
    weeks: KIT.weeks,
    checkins: rows,
    before: m.before_min, after: m.after_min,
    cal: `${SITE}/kept/cal/${m.cal_key}.ics`,
    crewFrom: PUBLIC_START,
  };
}

// ---------- API ----------
async function api(req, env, url, ctx) {
  const p = url.pathname.replace(/^\/kept\/api\/?/, "").replace(/\/$/, "");
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...cors(req), "access-control-allow-methods": "GET, POST", "access-control-allow-headers": "content-type" } });

  if (p === "unsub") {
    const k = clean(url.searchParams.get("k"), 64);
    const m = /^[a-f0-9]{32}$/.test(k) ? await env.DB.prepare("SELECT id FROM members WHERE cal_key = ?1").bind(k).first() : null;
    if (req.method === "POST") { if (m) await env.DB.prepare("UPDATE members SET unsub = 1 WHERE id = ?1").bind(m.id).run(); return new Response("Unsubscribed", { status: 200 }); }
    return Response.redirect(`${SITE}/kept/settings/?u=${m ? k : ""}`, 302);
  }

  if (req.method !== "POST") return bad(req, "Not found", 404);
  const o = req.headers.get("origin");
  if (o && !ORIGINS.includes(o)) return bad(req, "Not allowed", 403);
  let b = {};
  try { b = await req.json(); } catch (e) { return bad(req, "Send JSON."); }
  const ik = await ipKey(req);

  if (p === "join") {
    const email = clean(b.email, 120).toLowerCase();
    if (!EMAIL.test(email)) return bad(req, "That email doesn't look right. Check it and try again.");
    if (b.website) return J(req, { ok: true }); // honeypot
    if (await rateLimited(env, "join:" + ik, 8, 3600) || await rateLimited(env, "joine:" + email, 3, 86400)) return bad(req, "That's a lot of tries. Wait an hour and try again.", 429);
    const device = DEVICES.includes(b.device) ? b.device : "none";
    const tz = okTz(b.tz) ? clean(b.tz, 60) : "Asia/Kolkata";
    const name = clean(b.name, 30);
    const src = clean(b.src, 60);
    let m = await env.DB.prepare("SELECT * FROM members WHERE email = ?1").bind(email).first();
    let fresh = false;
    if (!m) {
      const start = (await kv(env, "start_override")) || PUBLIC_START;
      await env.DB.prepare("INSERT INTO members (email, name, device, tz, start_date, cal_key, src) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)").bind(email, name || null, device, tz, start, rnd(16), src || null).run();
      m = await env.DB.prepare("SELECT * FROM members WHERE email = ?1").bind(email).first();
      fresh = true;
    }
    const code = await newLink(env, m.id, 24 * 7);
    const sent = await signinMail(env, m, code, fresh || !m.confirmed);
    if (!sent) return bad(req, "We saved your spot, but the email didn't go out. Try again in a minute.", 502);
    return J(req, { ok: true, start: m.start_date, fresh });
  }

  if (p === "signin") {
    const email = clean(b.email, 120).toLowerCase();
    if (!EMAIL.test(email)) return bad(req, "That email doesn't look right.");
    if (await rateLimited(env, "si:" + ik, 10, 3600) || await rateLimited(env, "sie:" + email, 4, 3600)) return bad(req, "That's a lot of tries. Wait an hour and try again.", 429);
    const m = await env.DB.prepare("SELECT * FROM members WHERE email = ?1").bind(email).first();
    if (m) await signinMail(env, m, await newLink(env, m.id, 24 * 7), false);
    return J(req, { ok: true }); // same answer either way, so nobody can test which emails are members
  }

  if (p === "in") {
    const code = clean(b.c, 64);
    if (!/^[a-f0-9]{36}$/.test(code)) return bad(req, "That link is broken. Ask for a new one below.", 400);
    if (await rateLimited(env, "in:" + ik, 30, 3600)) return bad(req, "Too many tries. Wait an hour.", 429);
    const l = await env.DB.prepare("SELECT * FROM links WHERE code_hash = ?1").bind(await sha(code)).first();
    if (!l || l.exp < Date.now()) return bad(req, "That link has expired. Ask for a new one below.", 410);
    await env.DB.prepare("UPDATE members SET confirmed = 1 WHERE id = ?1").bind(l.member_id).run();
    const cookie = await startSession(env, l.member_id);
    const m = await env.DB.prepare("SELECT * FROM members WHERE id = ?1").bind(l.member_id).first();
    return J(req, await state(env, m), 200, { "set-cookie": cookie });
  }

  // everything below needs a session
  const m = await session(req, env);
  if (!m) return bad(req, "signin", 401);

  if (p === "me") return J(req, await state(env, m));

  if (p === "checkin") {
    const st = b.status === "kept" ? "kept" : b.status === "miss" ? "miss" : null;
    const d = +b.day, today = dayOf(m);
    if (!st || !Number.isInteger(d) || d < 1 || d > 30) return bad(req, "Pick a day between 1 and 30.");
    if (d > today) return bad(req, "That day hasn't come yet.");
    if (d < today - 1) return bad(req, "You can log today or yesterday. Older days stay as they are.");
    const note = clean(b.note, 140) || null;
    await env.DB.prepare("INSERT INTO checkins (member_id, day, status, note) VALUES (?1, ?2, ?3, ?4) ON CONFLICT(member_id, day) DO UPDATE SET status = ?3, note = COALESCE(?4, note), at = datetime('now')").bind(m.id, d, st, note).run();
    return J(req, await state(env, m));
  }

  if (p === "number") {
    const which = b.which === "after" ? "after_min" : "before_min";
    const min = Math.round(+b.min);
    if (!Number.isFinite(min) || min < 1 || min > 1200) return bad(req, "Enter hours and minutes between 0h 01m and 20h 00m.");
    await env.DB.prepare(`UPDATE members SET ${which} = ?1 WHERE id = ?2`).bind(min, m.id).run();
    const n = await env.DB.prepare("SELECT * FROM members WHERE id = ?1").bind(m.id).first();
    return J(req, await state(env, n));
  }

  if (p === "settings") {
    const sets = [], vals = [];
    if (b.device !== undefined && DEVICES.includes(b.device)) { sets.push("device = ?"); vals.push(b.device); }
    if (b.name !== undefined) { sets.push("name = ?"); vals.push(clean(b.name, 30) || null); }
    if (b.tz !== undefined && okTz(b.tz)) { sets.push("tz = ?"); vals.push(clean(b.tz, 60)); }
    if (b.nudge !== undefined && Number.isInteger(+b.nudge) && +b.nudge >= 300 && +b.nudge <= 1320) { sets.push("nudge_min = ?"); vals.push(+b.nudge); }
    if (b.unsub !== undefined) { sets.push("unsub = ?"); vals.push(b.unsub ? 1 : 0); }
    if (sets.length) await env.DB.prepare(`UPDATE members SET ${sets.join(", ")} WHERE id = ?`).bind(...vals, m.id).run();
    const n = await env.DB.prepare("SELECT * FROM members WHERE id = ?1").bind(m.id).first();
    return J(req, await state(env, n));
  }

  if (p === "signout") {
    return J(req, { ok: true }, 200, { "set-cookie": "kept=; Path=/kept; Max-Age=0; HttpOnly; Secure; SameSite=Lax" });
  }

  if (p === "delete") {
    if (b.confirm !== "delete") return bad(req, "Type delete to confirm.");
    await env.DB.batch([
      env.DB.prepare("DELETE FROM checkins WHERE member_id = ?1").bind(m.id),
      env.DB.prepare("DELETE FROM sessions WHERE member_id = ?1").bind(m.id),
      env.DB.prepare("DELETE FROM links WHERE member_id = ?1").bind(m.id),
      env.DB.prepare("UPDATE mail_log SET member_id = NULL WHERE member_id = ?1").bind(m.id),
      env.DB.prepare("DELETE FROM members WHERE id = ?1").bind(m.id),
    ]);
    return J(req, { ok: true, deleted: true }, 200, { "set-cookie": "kept=; Path=/kept; Max-Age=0; HttpOnly; Secure; SameSite=Lax" });
  }

  return bad(req, "Not found", 404);
}

// ---------- cron ----------
async function runNudges(env, t) {
  const rows = (await env.DB.prepare("SELECT * FROM members WHERE confirmed = 1 AND unsub = 0 AND start_date <= ?1").bind(addDays(new Date(t).toISOString().slice(0, 10), 1)).all()).results;
  let sent = 0, failed = 0;
  for (const m of rows) {
    const now = localParts(m.tz, t), day = diffDays(m.start_date, now.date) + 1;
    if (day < 1 || day > 30 || m.last_nudge === now.date || now.min < m.nudge_min) continue;
    if (now.min > m.nudge_min + 240) { // more than 4 hours late (site was down): skip today's email, the Today page still works
      await env.DB.prepare("UPDATE members SET last_nudge = ?1 WHERE id = ?2").bind(now.date, m.id).run(); continue;
    }
    const tries = await env.DB.prepare("SELECT COUNT(*) n FROM mail_log WHERE member_id = ?1 AND kind = 'nudge' AND day = ?2 AND status = 'failed'").bind(m.id, day).first();
    if ((tries?.n || 0) >= 3) { await env.DB.prepare("UPDATE members SET last_nudge = ?1 WHERE id = ?2").bind(now.date, m.id).run(); failed++; continue; }
    const ok = await nudgeMail(env, m, day);
    if (ok) { await env.DB.prepare("UPDATE members SET last_nudge = ?1 WHERE id = ?2").bind(now.date, m.id).run(); sent++; }
    else failed++;
  }
  await alertIfFailing(env, t);
  await env.DB.prepare("DELETE FROM rate WHERE exp < ?1").bind(Math.floor(t / 1000)).run().catch(() => {});
  await env.DB.prepare("DELETE FROM links WHERE exp < ?1").bind(t - dayMs).run().catch(() => {});
  await env.DB.prepare("DELETE FROM sessions WHERE exp < ?1").bind(t).run().catch(() => {});
  return { sent, failed };
}

// 1 alert a day to Raja if more than 5% of today's nudges failed after 3 tries (8 AM to 5 PM IST only)
async function alertIfFailing(env, t) {
  const ist = localParts("Asia/Kolkata", t);
  if (ist.min < 480 || ist.min >= 1020) return;
  if ((await kv(env, "alert_day")) === ist.date) return;
  const r = await env.DB.prepare("SELECT SUM(status = 'sent') s, SUM(status = 'failed') f FROM mail_log WHERE kind = 'nudge' AND at >= datetime('now', '-24 hours')").first();
  const s = r?.s || 0, f = r?.f || 0;
  if (f < 3 || f / Math.max(1, s + f) <= 0.05) return;
  const err = (await env.DB.prepare("SELECT err FROM mail_log WHERE status = 'failed' AND at >= datetime('now', '-24 hours') ORDER BY id DESC LIMIT 1").first())?.err || "";
  const fake = { id: 0, email: RAJA, cal_key: "0".repeat(32) };
  const html = shell(fake, `<h1 style="font-size:22px;margin:0 0 10px">Kept: ${f} of ${s + f} nudges failed today</h1><p style="margin:0 0 10px">Each one was tried 3 times. The Today page still works for members, so nobody is locked out.</p><p style="margin:0;color:#4E4E64">Last error: ${esc(err)}</p>`, "Kept nudges are failing");
  if (env.MAIL) await env.MAIL.send({ to: RAJA, subject: `Kept: ${f} of ${s + f} nudges failed today`, html }).catch(() => {});
  await env.DB.prepare("INSERT INTO kv (k, v) VALUES ('alert_day', ?1) ON CONFLICT(k) DO UPDATE SET v = ?1").bind(ist.date).run();
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (url.pathname.startsWith("/library/api/applied/")) {
      if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...cors(req), "access-control-allow-methods": "POST", "access-control-allow-headers": "content-type" } });
      const o = req.headers.get("origin");
      if (o && !ORIGINS.includes(o)) return bad(req, "Not allowed", 403);
      try { return await appliedApi(req, env, url.pathname.replace(/^\/library\/api\//, "").replace(/\/$/, ""), J, bad); } catch (e) { console.log("applied api", e && e.stack); return bad(req, "Something broke on our side. Try again in a minute.", 500); }
    }
    if (url.pathname.startsWith("/library/api/clock/")) {
      if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...cors(req), "access-control-allow-methods": "POST", "access-control-allow-headers": "content-type" } });
      const o = req.headers.get("origin");
      if (o && !ORIGINS.includes(o)) return bad(req, "Not allowed", 403);
      try { return await clockApi(req, env, url.pathname.replace(/^\/library\/api\//, "").replace(/\/$/, ""), J, bad); } catch (e) { console.log("clock api", e && e.stack); return bad(req, "Something broke on our side. Try again in a minute.", 500); }
    }
    if (url.pathname.startsWith("/library/api/want/")) {
      if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...cors(req), "access-control-allow-methods": "POST", "access-control-allow-headers": "content-type" } });
      const o = req.headers.get("origin");
      if (o && !ORIGINS.includes(o)) return bad(req, "Not allowed", 403);
      try { return await wantApi(req, env, url.pathname.replace(/^\/library\/api\//, "").replace(/\/$/, ""), J, bad); } catch (e) { console.log("want api", e && e.stack); return bad(req, "Something broke on our side. Try again in a minute.", 500); }
    }
    if (url.pathname.startsWith("/kept/api")) {
      try { return await api(req, env, url, ctx); } catch (e) { console.log("kept api", e && e.stack); return bad(req, "Something broke on our side. Try again in a minute.", 500); }
    }
    const cal = url.pathname.match(/^\/kept\/cal\/([a-f0-9]{32})\.ics$/);
    if (cal) {
      const m = await env.DB.prepare("SELECT * FROM members WHERE cal_key = ?1").bind(cal[1]).first();
      if (!m) return new Response("Not found", { status: 404 });
      const dl = url.searchParams.has("download");
      return new Response(icsFor(m), { headers: { "content-type": "text/calendar; charset=utf-8", "cache-control": "private, max-age=3600", "x-robots-tag": "noindex",
        ...(dl ? { "content-disposition": 'attachment; filename="kept-indistractable.ics"' } : {}) } });
    }
    return fetch(req); // anything else on these routes falls through to the static site
  },
  async scheduled(evt, env, ctx) {
    ctx.waitUntil(runNudges(env, evt.scheduledTime).catch((e) => console.log("kept cron", e && e.stack)));
    ctx.waitUntil(runApplied(env).catch((e) => console.log("applied cron", e && e.stack)));
  },
};
export { icsFor, state, zonedUtc, localParts, diffDays, addDays }; // for tests
