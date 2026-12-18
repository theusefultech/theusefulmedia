/* Skypane 1.2 v10: MacBook Pro stage + mood glow, Auto/Dark/Light theme, OS detection, Bento Before/After, horizontal world rail, WebGL rain glass. */
(function () {
  var d = document, w = window, root = d.documentElement;
  var $ = function (s, r) { return (r || d).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); };
  var phone = root.getAttribute("data-os") === "phone" || w.matchMedia("(max-width: 760px)").matches;
  var calm = w.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function track(name) { try { if (w.zaraz && w.zaraz.track) w.zaraz.track(name); } catch (e) {} }

  // ---------- Christmas price countdown (ends 25 Dec 23:59 Pacific = 26 Dec 07:59 UTC) ----------
  if (Date.now() >= Date.UTC(2026, 11, 26, 7, 59)) {
    $$("[data-after]").forEach(function (e) { e.innerHTML = e.getAttribute("data-after"); });
  }
  var left = Math.floor((Date.UTC(2026, 11, 26, 7, 59) - Date.now()) / 864e5);
  if (left >= 0) {
    $$("[data-left]").forEach(function (e) {
      e.textContent = left >= 2 ? " (" + left + " days left)" : left === 1 ? " (1 day left)" : " (last day)";
    });
  }

  // ---------- True 3-state Auto / Dark / Light theme + live OS change listener ----------
  var tbtn = $("[data-theme-toggle]");
  var tlbl = $("[data-theme-label]");
  var mql = w.matchMedia("(prefers-color-scheme: dark)");
  function readSavedTheme() {
    try {
      var v = localStorage.getItem("skypane-theme-v2");
      return (v === "light" || v === "dark") ? v : "auto";
    } catch (e) { return "auto"; }
  }
  function applyTheme(mode) {
    if (mode === "light" || mode === "dark") root.setAttribute("data-theme", mode);
    else { root.removeAttribute("data-theme"); mode = "auto"; }
    try {
      if (mode === "auto") localStorage.removeItem("skypane-theme-v2");
      else localStorage.setItem("skypane-theme-v2", mode);
    } catch (e) {}
    var label = mode === "auto" ? "Auto" : (mode === "dark" ? "Dark" : "Light");
    if (tlbl) tlbl.textContent = label;
    if (tbtn) tbtn.setAttribute("aria-label", "Theme mode: " + label);
  }
  if (tbtn) {
    applyTheme(readSavedTheme());
    tbtn.addEventListener("click", function () {
      var cur = readSavedTheme();
      var next = cur === "auto" ? (mql.matches ? "light" : "dark") : (cur === "dark" ? "light" : "auto");
      applyTheme(next);
      track("theme_" + next);
    });
    if (mql.addEventListener) {
      mql.addEventListener("change", function () { if (readSavedTheme() === "auto") applyTheme("auto"); });
    }
  }

  // ---------- Subtle Apple scroll reveals ----------
  var revs = $$(".reveal");
  if (!calm && "IntersectionObserver" in w && revs.length) {
    var rio = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); rio.unobserve(e.target); }
      });
    }, { threshold: 0.08, rootMargin: "0px 0px -30px 0px" });
    revs.forEach(function (el) { rio.observe(el); });
  } else {
    revs.forEach(function (el) { el.classList.add("in"); });
  }

  // ---------- Videos: lazy load + single active sound channel ----------
  var clips = $$("[data-clip]"), soundTarget = null, ratios = new Map();
  clips.forEach(function (v) {
    var po = v.getAttribute(phone ? "data-phone-poster" : "data-wide-poster");
    if (po) v.poster = po;
  });
  function loadClip(v) { if (!v.getAttribute("src")) v.src = v.getAttribute(phone ? "data-phone" : "data-wide"); }
  function syncSoundButtons() {
    $$("[data-sound]").forEach(function (b) {
      var v = b.parentNode.querySelector("[data-clip]");
      var on = !!(soundTarget && v === soundTarget && !v.muted);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }
  function mixClips() {
    clips.forEach(function (v) {
      var r = ratios.get(v) || 0;
      if (r >= 0.15 && !calm) {
        loadClip(v);
        v.muted = !(soundTarget && v === soundTarget);
        var p = v.play(); if (p && p.catch) p.catch(function () {});
      } else {
        if (soundTarget === v) soundTarget = null;
        v.muted = true;
        if (!v.paused) v.pause();
      }
    });
    syncSoundButtons();
  }
  if (!calm && "IntersectionObserver" in w) {
    var cio = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        ratios.set(e.target, e.isIntersecting ? e.intersectionRatio : 0);
        if (e.isIntersecting) loadClip(e.target);
      });
      mixClips();
    }, { threshold: [0, 0.15, 0.35, 0.65, 1], rootMargin: "200px 0px" });
    clips.forEach(function (v) { cio.observe(v); });
  }
  $$("[data-sound]").forEach(function (b) {
    if (calm) { b.hidden = true; return; }
    b.addEventListener("click", function () {
      var v = b.parentNode.querySelector("[data-clip]");
      if (!v) return;
      loadClip(v);
      soundTarget = (soundTarget === v && !v.muted) ? null : v;
      clips.forEach(function (other) { other.muted = (other !== soundTarget); });
      if (soundTarget) { var p = soundTarget.play(); if (p && p.catch) p.catch(function () {}); }
      syncSoundButtons();
      track(soundTarget ? "sound_on" : "sound_off");
    });
  });
  d.addEventListener("visibilitychange", function () {
    if (d.hidden) clips.forEach(function (v) { v.pause(); });
    else mixClips();
  });

  // ---------- MacBook Pro Hero 5-scene switcher + ambient mood glow ----------
  var sw = $("[data-hero-switcher]");
  if (sw) {
    var hvid = $("[data-hero-video]", sw);
    var hcap = $("[data-scene-caption]", sw);
    var htabs = $$("[data-scene-src]", sw);
    htabs.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var src = btn.getAttribute("data-scene-src");
        var poster = btn.getAttribute("data-scene-poster");
        var text = btn.getAttribute("data-scene-cap") || "";
        var mood = btn.getAttribute("data-mood-set") || "snow";
        sw.setAttribute("data-mood", mood);
        htabs.forEach(function (b) { b.setAttribute("aria-selected", b === btn ? "true" : "false"); });
        if (hcap) hcap.textContent = text;
        if (hvid && src) {
          var wasMuted = hvid.muted;
          hvid.setAttribute("data-wide", src);
          hvid.setAttribute("data-phone", src);
          if (poster) hvid.poster = poster;
          hvid.src = src;
          hvid.muted = wasMuted;
          var p = hvid.play(); if (p && p.catch) p.catch(function () {});
        }
        track("scene_" + mood);
      });
    });
  }

  // ---------- Before / After interactive slider ----------
  var ba = $("[data-ba]");
  if (ba) {
    var range = $("[data-ba-range]", ba);
    var clip = $("[data-ba-clip]", ba);
    var line = $("[data-ba-line]", ba);
    var updateBA = function () {
      var v = Math.max(8, Math.min(92, Number(range.value) || 44));
      clip.style.clipPath = "inset(0 " + (100 - v) + "% 0 0)";
      line.style.left = v + "%";
    };
    if (range && clip && line) {
      updateBA();
      range.addEventListener("input", updateBA);
      range.addEventListener("change", function () { track("ba_drag"); });
    }
  }

  // ---------- 12 Worlds Horizontal Rail (mouse drag + buttons + arrow keys, SB-04) + Lightbox ----------
  var rail = $("[data-rail]");
  if (rail) {
    var prevBtn = $("[data-rail-prev]"), nextBtn = $("[data-rail-next]");
    var step = function (dir) { rail.scrollBy({ left: dir * 340, behavior: "smooth" }); };
    if (prevBtn) prevBtn.addEventListener("click", function () { step(-1); });
    if (nextBtn) nextBtn.addEventListener("click", function () { step(1); });
    rail.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); step(1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); step(-1); }
    });
    var down = false, dragged = false, startX = 0, startL = 0;
    rail.addEventListener("mousedown", function (e) { down = true; dragged = false; startX = e.pageX; startL = rail.scrollLeft; });
    w.addEventListener("mouseup", function () { down = false; });
    rail.addEventListener("mousemove", function (e) {
      if (!down) return;
      if (Math.abs(e.pageX - startX) > 6) dragged = true;
      e.preventDefault();
      rail.scrollLeft = startL - (e.pageX - startX);
    });
    var box = $("[data-world-box]");
    if (box) {
      var bimg = $("[data-world-img]", box);
      var btitle = $("[data-world-title]", box);
      var bclose = $("[data-world-close]", box);
      var closeBox = function () { box.hidden = true; };
      $$("[data-world-preview]", rail).forEach(function (card) {
        card.addEventListener("click", function () {
          if (dragged) return;
          if (bimg) { bimg.src = card.getAttribute("data-world-preview"); bimg.alt = card.getAttribute("data-world-name") || ""; }
          if (btitle) btitle.textContent = card.getAttribute("data-world-name") || "";
          box.hidden = false;
        });
      });
      if (bclose) bclose.addEventListener("click", closeBox);
      box.addEventListener("click", function (e) { if (e.target === box) closeBox(); });
      d.addEventListener("keydown", function (e) { if (e.key === "Escape" && !box.hidden) closeBox(); });
    }
  }

  // ---------- Buy clicks, sticky mobile bar, copy link, wallpapers modals ----------
  $$("[data-buy]").forEach(function (a) { a.addEventListener("click", function () { track("buy_" + a.getAttribute("data-buy")); }); });

  var bar = $("[data-bar]"), hero = $("[data-hero]"), price = $("#price");
  if (bar && hero && "IntersectionObserver" in w) {
    var st = { hero: true, price: false };
    var bio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { st[e.target === hero ? "hero" : "price"] = e.isIntersecting; });
      var on = !st.hero && !st.price;
      bar.classList.toggle("on", on);
      bar.setAttribute("aria-hidden", on ? "false" : "true");
      $$("a", bar).forEach(function (a) { a.tabIndex = on ? 0 : -1; });
    });
    bio.observe(hero);
    if (price) bio.observe(price);
  }

  $$("[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var url = b.getAttribute("data-copy"), label = b.textContent;
      var done = function () { b.textContent = "Copied"; track("copy_link"); setTimeout(function () { b.textContent = label; }, 1800); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () {});
    });
  });

  var wallModal = $("[data-wall-modal]");
  var gift = $("[data-gift]"), opener = null;
  function openWallModal() { if (wallModal) { opener = d.activeElement; wallModal.hidden = false; } }
  function closeWallModal() { if (wallModal) { wallModal.hidden = true; if (opener && opener.focus) opener.focus(); } }
  $$("[data-open-wall-modal]").forEach(function (b) { b.addEventListener("click", openWallModal); });
  if (wallModal) {
    wallModal.addEventListener("click", function (e) { if (e.target === wallModal || e.target.closest("[data-wall-close]")) closeWallModal(); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape" && !wallModal.hidden) closeWallModal(); });
  }

  function openGift() { if (!gift) return; if (wallModal) wallModal.hidden = true; opener = d.activeElement; gift.hidden = false; track("wallpapers"); var x = $("[data-gift-close]", gift); if (x) x.focus(); }
  function closeGift() { if (!gift) return; gift.hidden = true; if (opener && opener.focus) opener.focus(); }
  d.addEventListener("signup:done", function (e) {
    var f = e.target, m = f.parentNode.querySelector(".signup-msg");
    if (f.getAttribute("data-list") === "skypane") {
      track("email_link");
      var l = f.querySelector(".btn-label");
      if (l) l.textContent = "Sent";
      if (m) m.textContent = "Sent. Open the email on your Mac.";
      return;
    }
    track("signup_wallpapers");
    if (m) {
      m.innerHTML = "<button class=\"btn btn-ghost btn-sm\" type=\"button\">Open the wallpapers</button>";
      var b = $("button", m);
      if (b) b.addEventListener("click", openGift);
    }
    openGift();
  });
  if (gift) {
    gift.addEventListener("click", function (e) { if (e.target === gift || e.target.closest("[data-gift-close]")) closeGift(); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape" && !gift.hidden) closeGift(); });
  }

  // ---------- Live rain-on-glass demo (WebGL 2 with RGBA8 FBO + interactive 2D Canvas fallback; hover, drag, touch, & window wipe) ----------
  var frame = $("[data-demo]");
  if (!frame) return;
  var canvas = $("canvas", frame), win = $("[data-demo-win]", frame), wbar = $("[data-demo-bar]", frame), hint = $("[data-demo-hint]", frame);

  // Shared window drag & pointer wipe state (works for both WebGL2 and 2D fallback)
  var wr = { x: 0, y: 0, w: 1, h: 1 }, cw = 1, ch = 1, drawn = 0;
  function readWin() { var f = frame.getBoundingClientRect(), r = win.getBoundingClientRect(); wr = { x: r.left - f.left, y: r.top - f.top, w: r.width, h: r.height }; }
  var drag = null, used = false;
  function firstUse() { if (!used) { used = true; track("demo_used"); if (hint) hint.classList.add("off"); } }
  wbar.addEventListener("pointerdown", function (e) { e.stopPropagation(); try { wbar.setPointerCapture(e.pointerId); } catch (_) {} readWin(); drag = { x: e.clientX, y: e.clientY, wx: wr.x, wy: wr.y }; firstUse(); });
  wbar.addEventListener("pointermove", function (e) {
    if (!drag) return; e.stopPropagation();
    var nx = Math.max(-wr.w * 0.5, Math.min(cw - wr.w * 0.5, drag.wx + e.clientX - drag.x));
    var ny = Math.max(0, Math.min(ch - 30, drag.wy + e.clientY - drag.y));
    win.style.left = nx + "px"; win.style.top = ny + "px"; readWin();
  });
  var endWin = function () { drag = null; };
  wbar.addEventListener("pointerup", endWin); wbar.addEventListener("pointercancel", endWin);

  $$("[data-look]").forEach(function (b) {
    b.addEventListener("click", function () {
      drawn = +b.getAttribute("data-look");
      $$("[data-look]").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      firstUse(); track(drawn ? "look_drawn" : "look_glass");
    });
  });

  var segs = [], last = null, pointerDown = false;
  function local(e) { var f = frame.getBoundingClientRect(); return [e.clientX - f.left, e.clientY - f.top]; }
  frame.addEventListener("pointerdown", function (e) {
    if (e.target.closest("[data-demo-win]")) return;
    pointerDown = true;
    try { frame.setPointerCapture(e.pointerId); } catch (_) {}
    var p = local(e);
    segs.push([p[0], p[1], p[0] + 0.5, p[1] + 0.5]);
    last = p;
    firstUse();
  });
  frame.addEventListener("pointermove", function (e) {
    if (drag || e.target.closest("[data-demo-win]")) { last = null; return; }
    // Wipe on mouse hover OR active touch/mouse drag!
    if (e.pointerType !== "mouse" && !pointerDown) return;
    var p = local(e);
    if (!last) { last = p; return; }
    if (Math.hypot(p[0] - last[0], p[1] - last[1]) > 1.5) {
      segs.push([last[0], last[1], p[0], p[1]]);
      last = p;
      firstUse();
    }
  });
  frame.addEventListener("pointerup", function () { pointerDown = false; last = null; });
  frame.addEventListener("pointercancel", function () { pointerDown = false; last = null; });
  frame.addEventListener("pointerleave", function () { pointerDown = false; last = null; });

  var img = new Image();
  img.src = phone ? "/skypane/m/demo-lake-night.jpg" : "/skypane/m/plate-lake-village.jpg";

  // Interactive 2D Canvas fallback (runs if WebGL2 is unavailable or FBO unsupported)
  function start2DFallback() {
    var ctx = canvas.getContext("2d");
    if (!ctx) {
      var still = $("[data-demo-still]", frame);
      if (still) still.hidden = false;
      return;
    }
    var fogC = d.createElement("canvas"), fctx = fogC.getContext("2d");
    var blurC = d.createElement("canvas"), bctx = blurC.getContext("2d");
    var ready = false, DPR = Math.min(w.devicePixelRatio || 1, 1.5);
    var drops = [];
    for (var i = 0; i < 95; i++) drops.push({ x: Math.random(), y: Math.random(), v: 0.25 + Math.random() * 0.55, r: 1.2 + Math.random() * 2.2 });

    function drawCover(c, image, W, H) {
      var va = W / H, pa = image.naturalWidth / image.naturalHeight;
      var sx = 0, sy = 0, sw = image.naturalWidth, sh = image.naturalHeight;
      if (va > pa) { sh = sw / va; sy = (image.naturalHeight - sh) * 0.5; }
      else { sw = sh * va; sx = (image.naturalWidth - sw) * 0.45; }
      c.drawImage(image, sx, sy, sw, sh, 0, 0, W, H);
    }
    function initFogLayer() {
      if (!ready || cw < 2 || ch < 2) return;
      bctx.clearRect(0, 0, blurC.width, blurC.height);
      bctx.save();
      bctx.filter = "blur(10px) brightness(0.92)";
      drawCover(bctx, img, blurC.width, blurC.height);
      bctx.restore();
      bctx.fillStyle = "rgba(180, 198, 224, 0.24)";
      bctx.fillRect(0, 0, blurC.width, blurC.height);
      fctx.globalCompositeOperation = "source-over";
      fctx.drawImage(blurC, 0, 0);
    }
    function resize2D() {
      var r = frame.getBoundingClientRect(); cw = Math.max(1, r.width); ch = Math.max(1, r.height);
      canvas.width = Math.round(cw * DPR); canvas.height = Math.round(ch * DPR);
      fogC.width = canvas.width; fogC.height = canvas.height;
      blurC.width = canvas.width; blurC.height = canvas.height;
      readWin();
      initFogLayer();
    }
    img.onload = function () { ready = true; resize2D(); };
    if (img.complete && img.naturalWidth) { ready = true; }
    resize2D();
    if ("ResizeObserver" in w) new ResizeObserver(function () { var r = frame.getBoundingClientRect(); if (Math.abs(r.width - cw) > 1 || Math.abs(r.height - ch) > 1) resize2D(); }).observe(frame);

    var vis = false, run = false, prevT = performance.now();
    function loop2D(now) {
      if (!vis || d.hidden) { run = false; return; }
      var dt = Math.min(0.05, (now - prevT) / 1000); prevT = now;
      if (ready) {
        var W = canvas.width, H = canvas.height;
        // Slowly re-fog over time
        fctx.globalCompositeOperation = "source-over";
        fctx.globalAlpha = Math.min(0.04, dt * 0.08);
        fctx.drawImage(blurC, 0, 0);
        fctx.globalAlpha = 1;
        // Wipe trails + window footprint
        fctx.globalCompositeOperation = "destination-out";
        fctx.lineCap = "round"; fctx.lineJoin = "round";
        fctx.lineWidth = (phone ? 54 : 46) * DPR;
        fctx.strokeStyle = "rgba(0,0,0,0.95)";
        while (segs.length) {
          var s = segs.shift();
          fctx.beginPath(); fctx.moveTo(s[0] * DPR, s[1] * DPR); fctx.lineTo(s[2] * DPR, s[3] * DPR); fctx.stroke();
        }
        fctx.fillStyle = "rgba(0,0,0,0.92)";
        fctx.fillRect((wr.x - 10) * DPR, (wr.y - 10) * DPR, (wr.w + 20) * DPR, (wr.h + 20) * DPR);

        // Composite clear scene + fogged glass + animated raindrops
        ctx.globalCompositeOperation = "source-over";
        drawCover(ctx, img, W, H);
        if (!drawn) {
          ctx.drawImage(fogC, 0, 0);
          ctx.fillStyle = "rgba(235, 244, 255, 0.55)";
          for (var i = 0; i < drops.length; i++) {
            var dr = drops[i];
            dr.y += dr.v * dt * 0.45;
            if (dr.y > 1.05) { dr.y = -0.05; dr.x = Math.random(); }
            ctx.beginPath(); ctx.ellipse(dr.x * W, dr.y * H, dr.r * DPR, dr.r * 1.45 * DPR, 0, 0, Math.PI * 2); ctx.fill();
          }
        } else {
          ctx.strokeStyle = "rgba(220, 232, 255, 0.45)";
          ctx.lineWidth = 1.2 * DPR;
          for (var j = 0; j < drops.length; j++) {
            var r2 = drops[j];
            r2.y += r2.v * dt * 1.6;
            if (r2.y > 1.1) { r2.y = -0.1; r2.x = Math.random(); }
            ctx.beginPath(); ctx.moveTo(r2.x * W, r2.y * H); ctx.lineTo(r2.x * W - 4 * DPR, (r2.y * H) + 28 * DPR); ctx.stroke();
          }
        }
      }
      w.requestAnimationFrame(loop2D);
    }
    function kick2D() { if (vis && !run && !d.hidden) { run = true; prevT = performance.now(); w.requestAnimationFrame(loop2D); } }
    if ("IntersectionObserver" in w) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (vis) track("demo_seen"); kick2D(); }, { threshold: 0.1 }).observe(frame);
    else { vis = true; kick2D(); }
    d.addEventListener("visibilitychange", kick2D);
  }

  var gl = canvas.getContext("webgl2", { antialias: false, premultipliedAlpha: false });
  if (!gl) { start2DFallback(); return; }

  var VS = "#version 300 es\nvoid main(){ vec2 p = vec2(float((gl_VertexID<<1)&2), float(gl_VertexID&2)); gl_Position = vec4(p*2.0-1.0, 0.0, 1.0); }";
  var FOG = `#version 300 es
precision highp float;
uniform sampler2D uPrev; uniform vec2 uFogRes; uniform vec2 uCss; uniform float uDt;
uniform vec4 uSeg[12]; uniform int uSegN; uniform float uBrush; uniform vec4 uWinRect; uniform float uHalo;
out vec4 o;
float h21(vec2 p){ vec3 p3 = fract(vec3(p.xyx)*0.1031); p3 += dot(p3, p3.yzx+33.33); return fract((p3.x+p3.y)*p3.z); }
void main(){
  vec2 uv = gl_FragCoord.xy/uFogRes;
  float v = texture(uPrev, uv).r;
  float n = h21(floor(gl_FragCoord.xy/2.0));
  v = max(v - uDt/(16.0+12.0*n)*(0.25+0.75*(1.0-v)), 0.0);
  vec2 pc = vec2(uv.x, 1.0-uv.y)*uCss;
  for(int i=0;i<12;i++){
    if(i>=uSegN) break;
    vec2 a = uSeg[i].xy, b = uSeg[i].zw, pa = pc-a, ba = b-a;
    float hh = clamp(dot(pa,ba)/max(dot(ba,ba),1e-4),0.0,1.0);
    float d = length(pa-ba*hh);
    v = max(v, 1.0 - smoothstep(uBrush*0.48, uBrush, d));
  }
  vec2 c = uWinRect.xy + uWinRect.zw*0.5;
  vec2 qd = abs(pc - c) - uWinRect.zw*0.5;
  float dw = length(max(qd, 0.0));
  float inside = 1.0 - smoothstep(-16.0, 2.0, max(qd.x, qd.y) + (n - 0.5)*6.0);
  v = max(v, max(inside, uHalo*exp(-dw/(14.0 + 8.0*n))));
  o = vec4(v,v,v,1.0);
}`;
  var FS = `#version 300 es
precision highp float;
uniform sampler2D uPlate; uniform sampler2D uFog;
uniform vec2 uRes; uniform float uDpr; uniform float uTime;
uniform vec4 uWin; uniform float uWinR; uniform vec4 uCover; uniform vec2 uPlateTexel;
uniform float uFlash; uniform float uFogLod; uniform float uDrawn;
out vec4 o;
vec2 cssRes;
float h11(float p){ p = fract(p*0.1031); p *= p+33.33; p *= p+p; return fract(p); }
float h21(vec2 p){ vec3 p3 = fract(vec3(p.xyx)*0.1031); p3 += dot(p3, p3.yzx+33.33); return fract((p3.x+p3.y)*p3.z); }
vec2 h22(vec2 p){ vec3 p3 = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); p3 += dot(p3, p3.yzx+33.33); return fract((p3.xx+p3.yz)*p3.zy); }
vec3 tap(vec2 pc, float lod){ vec2 uv = pc/cssRes*uCover.xy + uCover.zw; return textureLod(uPlate, uv, lod).rgb; }
vec3 plateBlur(vec2 pc, float lod){
  if(lod < 0.35) return tap(pc, lod);
  float k = uPlateTexel.x*cssRes.x/uCover.x;
  float r = exp2(lod)*k*0.8;
  vec3 c = tap(pc,lod)*0.36;
  c += tap(pc+vec2( r, r*0.35),lod)*0.16;
  c += tap(pc+vec2(-r*0.35, r),lod)*0.16;
  c += tap(pc+vec2(-r,-r*0.35),lod)*0.16;
  c += tap(pc+vec2( r*0.35,-r),lod)*0.16;
  return c;
}
float sdRR(vec2 p, vec4 r, float rad){
  vec2 c = r.xy + r.zw*0.5; vec2 q = abs(p-c) - r.zw*0.5 + rad;
  return length(max(q,0.0)) + min(max(q.x,q.y),0.0) - rad;
}
vec4 lensS(vec2 p, vec2 c, float R, float topS){
  vec2 v = (p-c)/R;
  v.y *= v.y < 0.0 ? topS : 1.12;
  float d = length(v);
  float m = clamp((1.0-d)*R*uDpr*0.9, 0.0, 1.0);
  if(m <= 0.0) return vec4(0.0);
  return vec4(v, m, R);
}
vec4 lens(vec2 p, vec2 c, float R){ return lensS(p, c, R, 0.78); }
vec3 dropShade(vec2 p, vec2 v, float R){
  float d = length(v);
  vec3 refr = plateBlur(p - v*R*3.0, 1.1)*1.45 + vec3(0.025,0.03,0.04);
  refr *= 1.0 - 0.62*smoothstep(0.74, 1.0, d);
  float spec = 1.0 - smoothstep(0.0, 0.17, length(v - vec2(-0.28,-0.42)));
  float spec2 = 1.0 - smoothstep(0.0, 0.1, length(v - vec2(0.3,-0.2)));
  float caus = 1.0 - smoothstep(0.0, 0.45, length(v - vec2(0.04, 0.58)));
  refr += spec*(0.5 + 0.3*clamp(R/14.0,0.0,1.0)) + spec2*0.12 + caus*(plateBlur(p, 3.5)*1.8 + 0.05);
  return refr;
}
vec4 moving(vec2 p, float t, float sc, float seed, out float trail){
  trail = 0.0;
  vec2 cell = vec2(92.0, 270.0)*sc;
  float col = floor(p.x/cell.x);
  float h = h11(col*1.13 + seed);
  float spd = (50.0 + 90.0*h)*sc;
  float w = 1.1 + 1.6*h11(col*2.71 + seed + 4.0);
  float yoff = spd*(t + 0.86*sin(w*t + h*6.283)/w) + h*900.0;
  float qy = p.y - yoff;
  float row = floor(qy/cell.y);
  float hr = h21(vec2(col, row) + seed);
  if(hr < 0.3) return vec4(0.0);
  float R = mix(6.5, 14.0, h21(vec2(row, col)*1.7 + seed))*sc;
  float cx0 = (col + 0.28 + 0.44*h21(vec2(col*2.3, row) + seed))*cell.x;
  float cx = cx0 + sin(p.y*0.03 + hr*20.0)*3.5*sc;
  float cy = (row + 0.8)*cell.y + yoff;
  vec4 L = lens(p, vec2(cx, cy), R);
  float above = cy - p.y;
  float tl = cell.y*(0.42 + 0.36*hr);
  float tw = R*0.6;
  trail = step(0.0, above)*(1.0 - smoothstep(tl*0.25, tl, above))*(1.0 - smoothstep(tw*0.35, tw, abs(p.x - cx)));
  vec2 g = vec2(7.0, 10.0)*sc;
  vec2 gid = floor(p/g);
  if(h21(gid + seed*3.0) > 0.45){
    vec2 dc = (gid + 0.3 + 0.4*h22(gid + seed))*g;
    float dcx = cx0 + sin(dc.y*0.03 + hr*20.0)*3.5*sc;
    float ab = cy - dc.y;
    if(ab > R*1.3 && ab < tl*0.92 && abs(dc.x - dcx) < R*0.5){
      float rr = mix(0.9, 2.3, h21(gid*1.9 + seed))*sc*(1.0 - 0.45*ab/tl);
      vec4 T = lens(p, dc, rr);
      if(T.z > L.z) L = T;
    }
  }
  return L;
}
vec4 stat(vec2 p, float t, float cs, float r0, float r1, float seed){
  vec2 id = floor(p/cs);
  float h = h21(id + seed);
  if(h < 0.22) return vec4(0.0);
  vec2 c = (id + 0.25 + 0.5*h22(id + seed*1.3))*cs;
  float life = fract(t*(0.04 + 0.06*h) + h*13.0);
  float fade = smoothstep(0.0, 0.03, life)*(1.0 - smoothstep(0.82, 1.0, life));
  float R = mix(r0, r1, pow(h21(id*1.31 + seed), 2.0))*(0.75 + 0.25*smoothstep(0.0, 0.25, life));
  vec4 L = lens(p, c, R); L.z *= fade;
  return L;
}
float rainLine(vec2 p, float t, float cw, float slant, float spdBase, float lenBase, float gap, float keep, float seed){
  vec2 q = vec2(p.x + p.y*slant, p.y);
  float col = floor(q.x/cw);
  float h = h11(col*2.17 + seed);
  if(h < keep) return 0.0;
  float spd = spdBase*(0.8 + 0.5*h);
  float len = lenBase*(0.7 + 0.6*h11(col*3.7 + seed));
  float y = q.y - t*spd - h*7000.0;
  float seg = fract(y/(len*gap));
  float a = (1.0 - smoothstep(0.0, 1.0/gap, seg))*smoothstep(0.0, 0.03, seg);
  float lx = abs(fract(q.x/cw) - (0.3 + 0.4*h))*cw;
  return a*(1.0 - smoothstep(0.25, 0.85, lx));
}
vec3 rainGlass(vec2 p, vec3 env){
  float t = uTime;
  vec4 best = vec4(0.0); float trail = 0.0, tr;
  vec4 L = moving(p, t, 1.0, 0.0, tr); trail = max(trail, tr); if(L.z > best.z) best = L;
  L = moving(p, t*0.9, 0.7, 31.0, tr); trail = max(trail, tr); if(L.z > best.z) best = L;
  float wiped = texture(uFog, vec2(p.x/cssRes.x, 1.0 - p.y/cssRes.y)).r;
  float dry = 1.0 - smoothstep(0.45, 0.9, wiped);
  L = stat(p, t, 24.0, 1.5, 4.4, 7.0); L.z *= (1.0 - trail)*dry; if(L.z > best.z) best = L;
  L = stat(p, t*1.3, 11.0, 0.6, 1.5, 3.0); L.z *= (1.0 - trail)*0.55*dry; if(L.z > best.z) best = L;
  float clear = max(wiped, trail*0.42);
  float lod = mix(uFogLod, 0.25, clear);
  vec3 bg = plateBlur(p, lod);
  float veil = 1.0 - clear;
  vec3 hal = plateBlur(p, lod + 1.3);
  bg += max(hal - 0.16, 0.0)*1.1*veil;
  bg = mix(bg, bg*0.92 + vec3(0.03,0.036,0.046), veil*0.6);
  if(clear > 0.02) bg += (env*1.8 + 0.05)*rainLine(p, t, 9.0, 0.10, 900.0, 70.0, 7.0, 0.45, 1.0)*0.22*clear;
  vec3 col = bg;
  if(best.z > 0.0) col = mix(col, dropShade(p, best.xy, best.w), best.z);
  float sky = 1.0 - smoothstep(0.0, 0.7, p.y/cssRes.y);
  float lum = dot(col, vec3(0.299,0.587,0.114));
  col += (vec3(0.55,0.60,0.78)*(0.25 + 0.55*sky))*uFlash*0.6*(1.0 - smoothstep(0.35, 0.85, lum));
  return col;
}
void main(){
  cssRes = uRes/uDpr;
  vec2 p = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y)/uDpr;
  vec3 env = plateBlur(p, 5.5);
  vec3 scene;
  if(uDrawn > 0.5){
    scene = plateBlur(p, 0.25);
    float t = uTime;
    scene += vec3(0.85)*rainLine(p, t, 9.0, 0.10, 900.0, 70.0, 7.0, 0.45, 1.0)*0.32;
    scene += vec3(0.85)*rainLine(p, t*1.1, 15.0, 0.10, 700.0, 50.0, 6.0, 0.55, 3.0)*0.22;
  } else {
    scene = rainGlass(p, env);
  }
  float shd = sdRR(p - vec2(0.0, 12.0), uWin, uWinR);
  scene *= 1.0 - 0.42*exp(-max(shd, 0.0)/24.0);
  vec2 uv = p/cssRes;
  scene *= 0.8 + 0.2*(1.0 - smoothstep(0.35, 1.15, length((uv - 0.5)*vec2(1.0, 1.15))));
  scene += (h21(gl_FragCoord.xy + fract(uTime*7.13)*400.0) - 0.5)*0.018;
  o = vec4(scene, 1.0);
}`;

  function prog(fs) {
    var mk = function (type, s) { var sh = gl.createShader(type); gl.shaderSource(sh, s); gl.compileShader(sh); if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh)); return sh; };
    var p = gl.createProgram(); gl.attachShader(p, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    var u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (var i = 0; i < n; i++) { var info = gl.getActiveUniform(p, i); u[info.name.replace("[0]", "")] = gl.getUniformLocation(p, info.name); }
    return { p: p, u: u };
  }
  var P, F;
  try { P = prog(FS); F = prog(FOG); } catch (e) { start2DFallback(); return; }
  gl.bindVertexArray(gl.createVertexArray());

  var DPR = Math.min(w.devicePixelRatio || 1, 1.5), fog = [], fogW = 0, fogH = 0, fogI = 0;
  var plate = { tex: gl.createTexture(), w: 1, h: 1, ok: false };
  function uploadPlate() {
    gl.bindTexture(gl.TEXTURE_2D, plate.tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    plate.w = img.naturalWidth; plate.h = img.naturalHeight; plate.ok = true;
  }
  img.onload = uploadPlate;
  if (img.complete && img.naturalWidth) uploadPlate();

  function makeFog() {
    fog.forEach(function (f) { gl.deleteTexture(f.t); gl.deleteFramebuffer(f.fb); });
    fogW = Math.max(8, Math.ceil(cw / 2)); fogH = Math.max(8, Math.ceil(ch / 2));
    var ok = true;
    fog = [0, 1].map(function () {
      var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, fogW, fogH, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(function (kv) { gl.texParameteri(gl.TEXTURE_2D, kv[0], kv[1]); });
      var fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) ok = false;
      gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
      return { t: t, fb: fb };
    });
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    return ok;
  }
  function resize() {
    var r = frame.getBoundingClientRect(); cw = Math.max(1, r.width); ch = Math.max(1, r.height);
    canvas.width = Math.round(cw * DPR); canvas.height = Math.round(ch * DPR);
    readWin();
    return makeFog();
  }
  if (!resize()) { start2DFallback(); return; }
  if ("ResizeObserver" in w) new ResizeObserver(function () { var r = frame.getBoundingClientRect(); if (Math.abs(r.width - cw) > 1 || Math.abs(r.height - ch) > 1) resize(); }).observe(frame);

  var visible = false, running = false, t0 = performance.now(), prev = t0, sim = 4, nextFlash = 7, flashT = -10;
  function flash(t) { var dd = t - flashT; if (dd < 0 || dd > 1.2) return 0; return 0.9 * Math.exp(-dd * 18) + (dd > 0.18 ? 0.6 * Math.exp(-(dd - 0.18) * 9) : 0); }
  var sa = new Float32Array(48);
  function frameLoop(now) {
    if (!visible || d.hidden) { running = false; return; }
    var dt = Math.min(0.05, (now - prev) / 1000); prev = now; sim += dt;
    if (sim > nextFlash) { flashT = sim; nextFlash = sim + 9 + Math.random() * 12; }
    if (plate.ok) {
      var a = fog[fogI], b = fog[1 - fogI];
      gl.bindFramebuffer(gl.FRAMEBUFFER, b.fb); gl.viewport(0, 0, fogW, fogH); gl.useProgram(F.p);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, a.t); gl.uniform1i(F.u.uPrev, 0);
      gl.uniform2f(F.u.uFogRes, fogW, fogH); gl.uniform2f(F.u.uCss, cw, ch); gl.uniform1f(F.u.uDt, dt);
      var n = Math.min(12, segs.length); sa.fill(0); for (var i = 0; i < n; i++) sa.set(segs[i], i * 4); segs.splice(0, n);
      gl.uniform4fv(F.u.uSeg, sa); gl.uniform1i(F.u.uSegN, n); gl.uniform1f(F.u.uBrush, phone ? 44 : 38); gl.uniform1f(F.u.uHalo, 0.55);
      gl.uniform4f(F.u.uWinRect, wr.x, wr.y, wr.w, wr.h);
      gl.drawArrays(gl.TRIANGLES, 0, 3); fogI = 1 - fogI;

      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, canvas.width, canvas.height); gl.useProgram(P.p);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, plate.tex); gl.uniform1i(P.u.uPlate, 0);
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, fog[fogI].t); gl.uniform1i(P.u.uFog, 1);
      var va = cw / ch, pa = plate.w / plate.h, sx = 1, sy = 1, ox = 0, oy = 0;
      if (va > pa) { sy = pa / va; oy = (1 - sy) * 0.5; } else { sx = va / pa; ox = (1 - sx) * 0.45; }
      gl.uniform4f(P.u.uCover, sx, sy, ox, oy); gl.uniform2f(P.u.uPlateTexel, 1 / plate.w, 1 / plate.h);
      gl.uniform2f(P.u.uRes, canvas.width, canvas.height); gl.uniform1f(P.u.uDpr, DPR); gl.uniform1f(P.u.uTime, sim);
      gl.uniform1f(P.u.uFlash, flash(sim)); gl.uniform4f(P.u.uWin, wr.x, wr.y, wr.w, wr.h); gl.uniform1f(P.u.uWinR, 10); gl.uniform1f(P.u.uFogLod, 3.5); gl.uniform1f(P.u.uDrawn, drawn);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    w.requestAnimationFrame(frameLoop);
  }
  function kick() { if (visible && !running && !d.hidden) { running = true; prev = performance.now(); w.requestAnimationFrame(frameLoop); } }
  if ("IntersectionObserver" in w) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) track("demo_seen"); kick(); }, { threshold: 0.1 }).observe(frame);
  else { visible = true; kick(); }
  d.addEventListener("visibilitychange", kick);
})();
