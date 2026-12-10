// The Useful Library offline support. Pages: network first (with 1 retry), then this page's saved copy, then the offline page.
// v3 (10 Dec 2026): a single failed load used to show "You're offline" and stay there. Now it retries, prefers the page's
// own saved copy, and the offline page reloads itself as soon as the connection is back. New cache name clears old copies.
var V = "lib-v3";
self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(V).then(function (c) { return c.addAll(["/library/", "/library/game/", "/library/offline/"]); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k !== V; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); }));
});
function later(ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); }
self.addEventListener("fetch", function (e) {
  var r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.indexOf("/library/") !== 0 || u.pathname.indexOf("/library/api/") === 0) return;
  if (r.mode === "navigate") {
    e.respondWith(fetch(r)
      .catch(function () { return later(1200).then(function () { return fetch(r.url, { credentials: "include" }); }); })
      .then(function (res) {
        if (res && res.ok && res.type === "basic" && !res.redirected) { var cp = res.clone(); caches.open(V).then(function (c) { c.put(r.url, cp); }); }
        return res;
      })
      .catch(function () { return caches.match(r.url, { ignoreSearch: true }).then(function (m) { return m || caches.match("/library/offline/"); }); }));
    return;
  }
  // Files: serve the cached copy fast, but always refresh it in the background so updated images and files show up next time
  e.respondWith(caches.open(V).then(function (c) {
    return c.match(r).then(function (m) {
      var net = fetch(r).then(function (res) { if (res.ok) c.put(r, res.clone()); return res; }).catch(function () { return m || Response.error(); });
      return m || net;
    });
  }));
});
