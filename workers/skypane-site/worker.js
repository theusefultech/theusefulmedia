// skypane.app (11 Dec 2026, Raja "A"): the Skypane page's own address.
// The files stay in 1 place, theusefulmedia.com/skypane/, and this Worker serves them on skypane.app.
// theusefulmedia.com/skypane/ forwards people here with a Redirect Rule; this Worker reads /skypane/index.html, which the rule leaves alone.
const ORIGIN = "https://theusefulmedia.com";
// Only the Skypane page's own files are served here. Every other theusefulmedia.com path goes back to theusefulmedia.com.
const FILES = new Set(["/favicon.svg", "/apple-touch-icon.png", "/tech/tech.js", "/apps/hit.js"]);
const own = (p) => p.startsWith("/skypane/") || p.startsWith("/apps/api/") || FILES.has(p);

export default {
  async fetch(req) {
    const u = new URL(req.url);
    if (u.hostname === "www.skypane.app") return Response.redirect("https://skypane.app" + u.pathname + u.search, 301);
    let path = u.pathname;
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
          else if (v.startsWith("/") && !v.startsWith("//") && !v.startsWith("/skypane/")) e.setAttribute("href", ORIGIN + v);
        },
      })
      .transform(res);
  },
};
