// The Useful Library: "Save my progress". Email + 4-digit PIN, progress kept in KV.
// POST {act:"login", email, pin, d}  -> creates or opens the account, merges d, returns {token, d, created}
// POST {act:"push", token, d}        -> merges d into the account, returns {d}
// POST {act:"pull", token}           -> returns {d}
// d is a map of localStorage keys to {v: string, t: last-changed ms}. Newest wins, except list keys, which are joined.
const ORIGINS = ["https://theusefulmedia.com", "https://www.theusefulmedia.com"];
const RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const LISTS = ["stamps", "seen"];
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
const rnd = (n) => { const a = new Uint8Array(n); crypto.getRandomValues(a); return hex(a); };
const sha = async (s) => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));

function clean(d) {
  const out = {};
  if (!d || typeof d !== "object") return out;
  let n = 0;
  for (const k of Object.keys(d)) {
    if (n >= 400) break;
    if (k.length > 80 || !/^[a-z0-9:_\-.]+$/i.test(k)) continue;
    const e = d[k];
    if (!e || typeof e.v !== "string" || e.v.length > 4000) continue;
    out[k] = { v: e.v, t: Math.min(+e.t || 0, Date.now() + 60000) };
    n++;
  }
  return out;
}
function merge(a, b) {
  const o = Object.assign({}, a);
  for (const k of Object.keys(b)) {
    if (LISTS.includes(k) && o[k]) {
      try {
        const x = JSON.parse(o[k].v), y = JSON.parse(b[k].v);
        if (Array.isArray(x) && Array.isArray(y)) {
          const u = x.concat(y.filter((i) => !x.includes(i)));
          o[k] = { v: JSON.stringify(u), t: Math.max(o[k].t, b[k].t) };
          continue;
        }
      } catch (e) {}
    }
    if (!o[k] || b[k].t > o[k].t) o[k] = b[k];
  }
  return o;
}


// Reading Challenge 2027: on the 1st of each month (6 PM IST) post that month's prompt in its Discord channel.
// Webhook links live in D1 table rc_hooks (month, url, last_posted), never in this file.
const RC_MSGS = {"1": "**January: Start the habit you keep restarting**\nPick 1 habit you've started and dropped at least twice. This month you rebuild it small enough that it survives February.\n\nThis month's picks: Atomic Habits, Tiny Habits and The Power of Habit. The chapters to read, skim or skip are in today's email.\n\nWhich habit are you rebuilding this month, and what's its 2 minute version? Reply here with your answer and the book you picked.", "2": "**February: Take back 1 hour a day**\nFind the hour your phone eats every day. Win it back for real work or real rest, and keep it for 30 days.\n\nThis month's picks: Deep Work, Indistractable and Digital Minimalism. The chapters to read, skim or skip are in today's email.\n\nWhere does your lost hour go right now: which app, which time of day? Reply here with your answer and the book you picked.", "3": "**March: See where your money goes**\nTrack every rupee, dollar or euro for 30 days. No budget yet. Just the truth, written down.\n\nThis month's picks: Your Money or Your Life, The Psychology of Money and I Will Teach You to Be Rich. The chapters to read, skim or skip are in today's email.\n\nWhat's 1 spend that surprised you after the first week of tracking? Reply here with your answer and the book you picked.", "4": "**April: Stay steady when plans break**\nSomething will go wrong this month. Decide now how you'll answer it, then test that answer when it comes.\n\nThis month's picks: The Obstacle Is the Way, Meditations and Four Thousand Weeks. The chapters to read, skim or skip are in today's email.\n\nWhat went wrong this month, and how did your planned answer hold up? Reply here with your answer and the book you picked.", "5": "**May: Break 1 habit you don't want**\nName the cue and the reward behind 1 habit you'd like gone. Keep both and swap the routine.\n\nThis month's picks: The Power of Habit, Tiny Habits and Atomic Habits. The chapters to read, skim or skip are in today's email.\n\nWhich habit are you breaking, and what's the cue behind it? Reply here with your answer and the book you picked.", "6": "**June: Make your phone boring**\nStrip your phone back to the tools you chose on purpose. See what you reach for when the feed is gone.\n\nThis month's picks: Digital Minimalism, Indistractable and Deep Work. The chapters to read, skim or skip are in today's email.\n\nWhich apps did you delete, and what did you reach for instead? Reply here with your answer and the book you picked.", "7": "**July: Put saving on autopilot**\nSet up 1 automatic transfer on payday, so saving happens before you can spend it.\n\nThis month's picks: I Will Teach You to Be Rich, The Psychology of Money and Your Money or Your Life. The chapters to read, skim or skip are in today's email.\n\nHow much did you set to move on payday, and did it go through? Reply here with your answer and the book you picked.", "8": "**August: Worry less about what you can't control**\nSplit every worry this month into 2 lists: yours to act on, and not yours. Act only on the first.\n\nThis month's picks: Meditations, The Obstacle Is the Way and Four Thousand Weeks. The chapters to read, skim or skip are in today's email.\n\nWhat's 1 worry you moved to the not-yours list this month? Reply here with your answer and the book you picked.", "9": "**September: Choose what to neglect**\nWrite the 3 things you'll do badly or not at all this month, so the 1 thing that matters gets your best hours.\n\nThis month's picks: Four Thousand Weeks, Deep Work and Digital Minimalism. The chapters to read, skim or skip are in today's email.\n\nWhat are your 3 things to do badly this month? Reply here with your answer and the book you picked.", "10": "**October: Keep a habit alive on busy days**\nWrite the 2 minute version of your best habit. On the worst days of October, do only that.\n\nThis month's picks: Atomic Habits, Tiny Habits and The Power of Habit. The chapters to read, skim or skip are in today's email.\n\nWhat's the 2 minute version of your best habit? Reply here with your answer and the book you picked.", "11": "**November: Decide what enough means**\nWrite your number for enough: the point where more money stops changing your life. Check 1 big purchase against it.\n\nThis month's picks: The Psychology of Money, Your Money or Your Life and I Will Teach You to Be Rich. The chapters to read, skim or skip are in today's email.\n\nWhat's your number for enough, and which purchase did you check against it? Reply here with your answer and the book you picked.", "12": "**December: Review the year you just read**\nGo back through your 11 notes. Keep the 3 changes that lasted, and pick the problem for 2028.\n\nThis month's picks: Meditations, Four Thousand Weeks and The Obstacle Is the Way. The chapters to read, skim or skip are in today's email.\n\nWhich 3 changes from this year are you keeping? Reply here with your answer and the book you picked."};
async function postChallenge(env) {
  const ist = new Date(Date.now() + 5.5 * 3600 * 1000);
  if (ist.getUTCFullYear() !== 2027) return "not 2027";
  const m = ist.getUTCMonth() + 1, tag = "2027-" + String(m).padStart(2, "0");
  const row = await env.DB.prepare("SELECT url, last_posted FROM rc_hooks WHERE month = ?").bind(m).first();
  if (!row || row.last_posted === tag) return "skip " + tag;
  const res = await fetch(row.url + "?wait=true", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ username: "Raja", content: RC_MSGS[String(m)] }) });
  if (!res.ok) throw new Error("discord " + res.status);
  await env.DB.prepare("UPDATE rc_hooks SET last_posted = ? WHERE month = ?").bind(tag, m).run();
  return "posted " + tag;
}

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(postChallenge(env));
  },
  async fetch(r, env) {
    const origin = r.headers.get("Origin") || "";
    const ok = ORIGINS.includes(origin);
    const H = { "Access-Control-Allow-Origin": ok ? origin : ORIGINS[0], "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin", "Content-Type": "application/json", "Cache-Control": "no-store" };
    const out = (o, s) => new Response(JSON.stringify(o), { status: s || 200, headers: H });
    if (r.method === "OPTIONS") return new Response(null, { status: 204, headers: H });
    if (r.method !== "POST" || !ok) return out({ ok: false, code: "forbidden" }, 403);
    let b;
    try { b = await r.json(); } catch (e) { return out({ ok: false, code: "bad" }, 400); }

    // Reading Challenge: check a Gumroad license key. Needs the product id in env.GUMROAD_PRODUCT_ID.
    if (b.act === "license") {
      const key = String(b.key || "").trim().slice(0, 80);
      if (!/^[A-Z0-9-]{20,60}$/i.test(key)) return out({ ok: false, code: "format" }, 400);
      if (!env.GUMROAD_PRODUCT_ID) return out({ ok: false, code: "not_ready" }, 503);
      const ck = "lic:" + (await sha(key));
      if (await env.SYNC.get(ck)) return out({ ok: true });
      const g = await fetch("https://api.gumroad.com/v2/licenses/verify", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ product_id: env.GUMROAD_PRODUCT_ID, license_key: key, increment_uses_count: "false" }) });
      let j = {};
      try { j = await g.json(); } catch (e) {}
      const p = j.purchase || {};
      if (!j.success || p.refunded || p.chargebacked || p.disputed) return out({ ok: false, code: "invalid" }, 404);
      await env.SYNC.put(ck, "1");
      return out({ ok: true });
    }

    if (b.act === "login") {
      const email = String(b.email || "").trim().toLowerCase().slice(0, 200);
      const pin = String(b.pin || "");
      if (!RE.test(email)) return out({ ok: false, code: "format" }, 400);
      if (!/^\d{4}$/.test(pin)) return out({ ok: false, code: "pin" }, 400);
      const ip = r.headers.get("CF-Connecting-IP") || "x";
      const fk = "f:" + email, ik = "i:" + ip;
      const [fails, ipHits] = await Promise.all([env.SYNC.get(fk), env.SYNC.get(ik)]);
      if (+fails >= 5 || +ipHits >= 40) return out({ ok: false, code: "wait" }, 429);
      const ak = "a:" + email;
      let acc = await env.SYNC.get(ak, "json");
      let created = false;
      if (acc) {
        if ((await sha(acc.s + ":" + pin)) !== acc.h) {
          await Promise.all([
            env.SYNC.put(fk, String((+fails || 0) + 1), { expirationTtl: 900 }),
            env.SYNC.put(ik, String((+ipHits || 0) + 1), { expirationTtl: 900 })
          ]);
          return out({ ok: false, code: "wrong", left: Math.max(0, 4 - (+fails || 0)) }, 401);
        }
      } else {
        const s = rnd(16);
        acc = { s, h: await sha(s + ":" + pin), d: {}, c: Date.now() };
        created = true;
      }
      acc.d = merge(acc.d || {}, clean(b.d));
      acc.u = Date.now();
      const token = rnd(24);
      await Promise.all([
        env.SYNC.put(ak, JSON.stringify(acc)),
        env.SYNC.put("t:" + token, email, { expirationTtl: 60 * 60 * 24 * 400 })
      ]);
      return out({ ok: true, token, created, d: acc.d });
    }

    if (b.act === "delete") {
      const token = String(b.token || "");
      if (!/^[a-f0-9]{48}$/.test(token)) return out({ ok: false, code: "signed_out" }, 401);
      const email = await env.SYNC.get("t:" + token);
      if (!email) return out({ ok: false, code: "signed_out" }, 401);
      await Promise.all([env.SYNC.delete("a:" + email), env.SYNC.delete("t:" + token)]);
      return out({ ok: true, deleted: true });
    }
    if (b.act === "push" || b.act === "pull") {
      const token = String(b.token || "");
      if (!/^[a-f0-9]{48}$/.test(token)) return out({ ok: false, code: "signed_out" }, 401);
      const email = await env.SYNC.get("t:" + token);
      if (!email) return out({ ok: false, code: "signed_out" }, 401);
      const acc = await env.SYNC.get("a:" + email, "json");
      if (!acc) return out({ ok: false, code: "signed_out" }, 401);
      if (b.act === "push") {
        const inc = clean(b.d);
        const next = merge(acc.d || {}, inc);
        if (JSON.stringify(next) !== JSON.stringify(acc.d)) { acc.d = next; acc.u = Date.now(); await env.SYNC.put("a:" + email, JSON.stringify(acc)); }
      }
      return out({ ok: true, d: acc.d, u: acc.u });
    }
    return out({ ok: false, code: "bad" }, 400);
  }
};
