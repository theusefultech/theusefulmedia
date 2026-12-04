#!/usr/bin/env python3
"""Daily collector for theusefulmedia.com/stats/ (Raja, 4 Dec 2026, "A"). Free, no Claude.

Runs on Raja's Mac mini every morning. Asks Medium's own GraphQL feed (the one medium.com/me/stats
loads from) for @theusefultech, using the account's signed-in cookies, then writes stats/data.json
and rebuilds stats/index.html. Medium has no public stats API; views and reads are private.

    python3 stats/collect.py --cookie-file ~/.config/useful-stats/medium-cookie.txt
    python3 stats/collect.py --from-json raw.json      # rebuild from a saved raw answer (tests)

Cookie file: the Cookie header for medium.com from a browser signed in as @theusefultech
(at least sid and uid). Exit codes: 0 ok, 2 signed out or blocked, 3 numbers look wrong.
On any failure the old data.json stays, so the page never shows broken numbers.
"""
import argparse, datetime as dt, json, os, subprocess, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'stats', 'data.json')
USER = 'theusefultech'
URL = 'https://medium.com/_/graphql'

POSTS_Q = """query P($username: ID!, $first: Int!, $after: String!, $orderBy: UserPostsOrderBy, $filter: UserPostsFilter){
 user(username:$username){ id socialStats{followerCount} newsletterV3{ subscribersCount }
  postsConnection(first:$first, after:$after, orderBy:$orderBy, filter:$filter){
   edges{ node{ id title firstPublishedAt clapCount postResponses{count} previewImage{id} collection{slug} mediumUrl totalStats{presentations views reads} } }
   pageInfo{endCursor hasNextPage} } } }"""
MONTH_Q = """query T($username: ID!, $input: UserPostsAggregateStatsInput!){
 user(username:$username){ id postsAggregateTimeseriesStats(input:$input){ __typename
  ... on AggregatePostTimeseriesStats { totalStats{ presentations viewers readers netFollowersGained netSubscribersGained } } } } }"""

# Best story per kind is picked from the data; labels match stats/build.py.
def kind(title):
    t = title.lower()
    import re
    if re.search(r'claude|chatgpt|\bai\b|gemini', t): return 'ai'
    mac, ip, app = re.search(r'\bmac(os|book)?\b', t), re.search(r'iphone|\bios\b', t), re.search(r'\bapps?\b', t)
    if mac and app: return 'mac-apps'
    if ip and app: return 'iphone-apps'
    if re.search(r'ipad|watch|airpods|homepod|apple tv', t): return 'other-apple'
    if mac: return 'mac-tips'
    if ip: return 'iphone-tips'
    return 'other'


def gql(cookie, name, query, variables):
    body = json.dumps([{'operationName': name, 'query': query, 'variables': variables}]).encode()
    req = urllib.request.Request(URL, data=body, method='POST', headers={
        'content-type': 'application/json', 'accept': 'application/json', 'cookie': cookie,
        'origin': 'https://medium.com', 'referer': 'https://medium.com/me/stats',
        'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'})
    with urllib.request.urlopen(req, timeout=40) as r:
        txt = r.read().decode('utf-8', 'ignore')
    if txt.lstrip().startswith('<'):
        raise PermissionError('Medium answered with a web page (Cloudflare check or signed out)')
    j = json.loads(txt)[0]
    if j.get('errors') or not (j.get('data') or {}).get('user'):
        raise PermissionError('Medium refused the stats query: ' + json.dumps(j.get('errors'))[:300])
    return j['data']['user']


def fetch_raw(cookie):
    posts, after, followers, subs = [], '', None, None
    for _ in range(40):
        u = gql(cookie, 'P', POSTS_Q, {'username': USER, 'first': 50, 'after': after,
                                       'orderBy': {'publishedAt': 'DESC'}, 'filter': {'published': True}})
        followers = u['socialStats']['followerCount']
        subs = (u.get('newsletterV3') or {}).get('subscribersCount')
        c = u['postsConnection']
        posts += [e['node'] for e in c['edges']]
        if not c['pageInfo']['hasNextPage']: break
        after = c['pageInfo']['endCursor']
        time.sleep(0.4)
    months, now = [], dt.datetime.now(dt.timezone.utc)
    for i in range(12, 0, -1):
        y, m = now.year, now.month - i
        while m <= 0: y, m = y - 1, m + 12
        s = dt.datetime(y, m, 1, tzinfo=dt.timezone.utc)
        e = dt.datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=dt.timezone.utc)
        u = gql(cookie, 'T', MONTH_Q, {'username': USER, 'input': {'startTime': int(s.timestamp() * 1000), 'endTime': int(e.timestamp() * 1000)}})
        t = u['postsAggregateTimeseriesStats']['totalStats']
        months.append({'month': s.strftime('%Y-%m'), 'presentations': t['presentations'], 'views': t['viewers'],
                       'reads': t['readers'], 'followers': t['netFollowersGained'], 'subscribers': t['netSubscribersGained']})
        time.sleep(0.4)
    return {'followers': followers, 'emailSubscribers': subs, 'posts': posts, 'months': months}


# Raja, 4 Dec 2026: Medium's audience page shows 7,913 email subscribers; the API field reads lower (7,518).
# Keep the number he sees until the fetched one passes it.
SUBS_FLOOR = 7913

def shape(raw):
    posts = [p for p in raw['posts'] if p.get('totalStats')]
    day = lambda ms: dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime('%Y-%m-%d')
    views = sum(p['totalStats']['views'] for p in posts)
    cats = {}
    for p in posts:
        k = kind(p['title']); v = p['totalStats']['views']
        c = cats.setdefault(k, {'n': 0, 'v': 0, 'max': 0, 'best': None})
        c['n'] += 1; c['v'] += v
        if v > c['max']: c['max'], c['best'] = v, {'t': p['title'], 'u': 'https://medium.com/p/' + p['id'], 'v': v}
    for c in cats.values(): c['avg'] = round(c['v'] / c['n'])
    top = sorted(posts, key=lambda p: -p['totalStats']['views'])[:12]
    recent = posts[:30]
    now = dt.datetime.now(dt.timezone.utc).timestamp() * 1000
    yr = [p for p in posts if p['firstPublishedAt'] >= now - 365 * 86400000]
    since21 = [p for p in posts if day(p['firstPublishedAt']) >= '2021-01-01']
    return {
        'updated': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'source': "Medium stats for @theusefultech, read with the account owner's sign-in",
        'account': {
            'followers': raw['followers'], 'emailSubscribers': max(raw.get('emailSubscribers') or 0, SUBS_FLOOR), 'posts': len(posts), 'views': views,
            'reads': sum(p['totalStats']['reads'] for p in posts),
            'claps': sum(p['clapCount'] for p in posts),
            'comments': sum(p['postResponses']['count'] for p in posts),
            'over10k': sum(p['totalStats']['views'] >= 10000 for p in posts),
            'over50k': sum(p['totalStats']['views'] >= 50000 for p in posts),
            'first': day(min(p['firstPublishedAt'] for p in posts)),
            'impressions': sum(p['totalStats']['presentations'] for p in posts),
            'posts12m': len(yr),
            'avgImpressions12m': round(sum(p['totalStats']['presentations'] for p in yr) / max(1, len(yr))),
            'postsSince2021': len(since21),
            'recentPresentations': round(sum(p['totalStats']['presentations'] for p in recent) / max(1, len(recent))),
        },
        'months': raw['months'],
        # every post past 10,000 views, for the cover wall on /stats/
        'hits': [{'id': p['id'], 'img': (p.get('previewImage') or {}).get('id') or '', 'views': p['totalStats']['views']}
                 for p in sorted(posts, key=lambda p: -p['totalStats']['views']) if p['totalStats']['views'] >= 10000],
        'categories': cats,
        'top': [{'id': p['id'], 'title': p['title'].replace(' — The Useful Tech', ''), 'views': p['totalStats']['views'],
                 'reads': p['totalStats']['reads'], 'claps': p['clapCount'], 'comments': p['postResponses']['count'],
                 'date': day(p['firstPublishedAt']), 'img': (p.get('previewImage') or {}).get('id') or '',
                 'url': 'https://medium.com/p/' + p['id']} for p in top],
    }


def sane(new, old):
    a = new['account']
    if a['followers'] < 50000 or a['posts'] < 400 or a['views'] < 3_000_000:
        return f"numbers look wrong: {a['followers']} followers, {a['posts']} posts, {a['views']} views"
    if old and a['views'] < old['account']['views'] * 0.98:
        return f"views fell from {old['account']['views']} to {a['views']}"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cookie-file', default=os.path.expanduser('~/.config/useful-stats/medium-cookie.txt'))
    ap.add_argument('--from-json')
    ap.add_argument('--save-raw')
    a = ap.parse_args()
    old = json.load(open(OUT)) if os.path.exists(OUT) else None
    try:
        raw = json.load(open(a.from_json)) if a.from_json else fetch_raw(open(a.cookie_file).read().strip())
    except (PermissionError, FileNotFoundError) as e:
        print('SIGNED_OUT_OR_BLOCKED:', e, file=sys.stderr); sys.exit(2)
    if a.save_raw: json.dump(raw, open(a.save_raw, 'w'))
    new = shape(raw)
    bad = sane(new, old)
    if bad:
        print('NOT SAVED:', bad, file=sys.stderr); sys.exit(3)
    json.dump(new, open(OUT, 'w'), ensure_ascii=False, indent=1)
    subprocess.run([sys.executable, os.path.join(ROOT, 'stats', 'build.py'), '--auto'], check=True)
    print('ok', new['account'])


if __name__ == '__main__':
    main()
