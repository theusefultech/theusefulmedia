/* Daily reading for theusefulmedia.com/stats/ (Raja "ok, but ensure stats page is updated daily", 2 Jan 2027).
   Medium blocks scripts from outside, so this runs inside medium.com/me/audience in the Chrome that is signed in as @theusefultech.
   Read only: it asks for the same numbers the Stats page shows and returns a short list of text pieces. Save the list as it is to a file, then:
     python3 stats/collect.py --from-compact FILE
   Takes about 60 seconds. Call it again with the same text until it stops answering "reading". */
window.__ust = window.__ust || (() => {
  const T = { out: '', n: 0 }, U = 'theusefultech', nap = ms => new Promise(r => setTimeout(r, ms));
  const ask = async (operationName, query, variables) => {
    const r = await fetch('/_/graphql', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify([{ operationName, query, variables }]) });
    const t = await r.text(); if (t.trim()[0] === '<') throw new Error('Medium sent a web page, status ' + r.status);
    const j = JSON.parse(t)[0]; if (j.errors || !j.data || !j.data.user) throw new Error('refused: ' + JSON.stringify(j.errors || j).slice(0, 160));
    return j.data.user;
  };
  const P = 'query P($username: ID!, $first: Int!, $after: String!, $orderBy: UserPostsOrderBy, $filter: UserPostsFilter){ user(username:$username){ id socialStats{followerCount} postsConnection(first:$first, after:$after, orderBy:$orderBy, filter:$filter){ edges{ node{ id title firstPublishedAt clapCount postResponses{count} previewImage{id} totalStats{presentations views reads} } } pageInfo{endCursor hasNextPage} } } }';
  const M = 'query T($username: ID!, $input: UserPostsAggregateStatsInput!){ user(username:$username){ id postsAggregateTimeseriesStats(input:$input){ __typename ... on AggregatePostTimeseriesStats { totalStats{ presentations viewers readers netFollowersGained netSubscribersGained } } } } }';
  (async () => {
    try {
      const posts = []; let after = '', followers = 0;
      for (let i = 0; i < 80; i++) {
        const u = await ask('P', P, { username: U, first: 20, after, orderBy: { publishedAt: 'DESC' }, filter: { published: true } });
        followers = u.socialStats.followerCount; const c = u.postsConnection; posts.push(...c.edges.map(e => e.node)); T.n = posts.length;
        if (!c.pageInfo.hasNextPage) break; after = c.pageInfo.endCursor; await nap(250);
      }
      const months = [], now = new Date();
      for (let i = 12; i > 0; i--) {
        const s = Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - i, 1), e = Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - i + 1, 1);
        const t = (await ask('T', M, { username: U, input: { startTime: s, endTime: e } })).postsAggregateTimeseriesStats.totalStats;
        months.push([new Date(s).toISOString().slice(0, 7), t.presentations, t.viewers, t.readers, t.netFollowersGained, t.netSubscribersGained]); await nap(150);
      }
      const L = posts.filter(p => p.totalStats), v = p => p.totalStats.views, sum = (l, f) => l.reduce((a, p) => a + f(p), 0);
      if (L.length < posts.length * 0.9) throw new Error('private numbers missing, this Chrome is not signed in as @' + U);
      const by = [...L].sort((a, b) => v(b) - v(a)), yr = L.filter(p => p.firstPublishedAt >= Date.now() - 365 * 864e5), new30 = L.slice(0, 30);
      const img = p => (p.previewImage || {}).id || '', dayOf = p => new Date(p.firstPublishedAt).toISOString().slice(0, 10);
      const m = /([\d,]{4,})\s*Email Subscribers/i.exec((document.querySelector('main') || document.body).innerText || '');
      const d = {
        at: new Date().toISOString().slice(0, 19) + 'Z', followers, email: m ? +m[1].replace(/,/g, '') : 0, posts: L.length, views: sum(L, v), reads: sum(L, p => p.totalStats.reads),
        claps: sum(L, p => p.clapCount), comments: sum(L, p => p.postResponses.count), impressions: sum(L, p => p.totalStats.presentations),
        over10k: L.filter(p => v(p) >= 1e4).length, over50k: L.filter(p => v(p) >= 5e4).length, posts12m: yr.length,
        avg12m: Math.round(sum(yr, p => p.totalStats.presentations) / Math.max(1, yr.length)), last30: Math.round(sum(new30, p => p.totalStats.presentations) / Math.max(1, new30.length)),
        since21: L.filter(p => p.firstPublishedAt >= Date.UTC(2021, 0, 1)).length, months,
        top: by.slice(0, 12).map(p => [p.id, v(p), p.totalStats.reads, p.clapCount, p.postResponses.count]),
        // posts that may be new on the 10,000 list since the last reading: [id, views, cover, date, title]
        near: by.filter(p => v(p) >= 1e4 && (v(p) < 10300 || p.firstPublishedAt > Date.now() - 45 * 864e5)).map(p => [p.id, v(p), img(p), dayOf(p), p.title])
      };
      // every number added up, so a mistyped digit is caught by collect.py
      const nums = JSON.stringify([d.followers, d.email, d.posts, d.views, d.reads, d.claps, d.comments, d.impressions, d.over10k, d.over50k, d.posts12m, d.avg12m, d.last30, d.since21, d.months, d.top]).match(/-?\d+(?![\w-]*")/g) || [];
      let c = 0; for (const x of nums) c = (c * 31 + Math.abs(+x)) % 1000000007; d.check = c; d.count = nums.length;
      T.out = JSON.stringify(d);
    } catch (e) { T.out = 'FAILED: ' + String(e && e.message || e); }
  })();
  return T;
})();
for (let k = 0; k < 40 && !window.__ust.out; k++) await new Promise(r => setTimeout(r, 800));
window.__ust.out ? window.__ust.out.match(/[\s\S]{1,900}/g) : 'reading, ' + window.__ust.n + ' posts so far. Run this again.'
