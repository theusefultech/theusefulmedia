import json, html, sys  # 3 Dec 2026: builds the iOS 27 checklist PDF page from free/tools/ios27-settings.json. Run from the repo root, then print with headless Chrome so SF Pro is embedded.
d = json.load(open('free/tools/ios27-settings.json'))
S = {s['n']: s for s in d['settings']}
keep = [s for s in d['settings'] if not (s.get('ok') is False and not s.get('img'))]
secs = [("Look and feel", range(1, 6)), ("Sound", range(6, 9)), ("Siri", range(9, 17)), ("Photos and Camera", range(17, 22)),
        ("Safari", range(22, 26)), ("Messages and Mail", range(26, 29)), ("Shortcuts", range(29, 31)), ("Storage", range(31, 33)),
        ("AirPods", range(33, 34)), ("Privacy and security", range(34, 40))]
e = html.escape
checked = sum(1 for s in keep if s.get('ok') is not None)
rows_html = ""
num = 0
for name, rng in secs:
    items = [S[n] for n in rng if S[n] in keep]
    if not items: continue
    rows_html += f'<section><h2>{e(name)}<span>{len(items)}</span></h2>'
    for s in items:
        num += 1
        st = "Checked" if s.get('ok') is not None else "Check on your iPhone"
        cls = "ok" if s.get('ok') is not None else "un"
        rows_html += f'''<div class="row"><span class="box"></span><div class="b">
<p class="t">{'<b class="star">★</b> ' if s.get('star') else ''}{e(s['t'])}<span class="def">Now: {e(s['d'])}</span><span class="st {cls}">{st}</span></p>
<p class="p">{' › '.join(e(x) for x in s['p'])}</p><p class="v">{e(s['v'])}</p></div></div>'''
    rows_html += '</section>'
N = len(keep)
page = f'''<!doctype html><html><head><meta charset="utf-8"><title>The iOS 27 Settings Checklist</title><style>
@page {{ size: A4; margin: 14mm 13mm 14mm; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", system-ui, sans-serif; color: #17171f; font-size: 9.2pt; line-height: 1.32; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.hero {{ background: #17171f; color: #fff; border-radius: 14px; padding: 18px 20px 16px; margin-bottom: 12px; }}
.hero h1 {{ margin: 0 0 6px; font-size: 24pt; line-height: 1.05; font-weight: 700; }}
.hero p {{ margin: 0; color: #d6d4e6; max-width: 120mm; font-size: 10pt; }}
.stamp {{ display: flex; gap: 14px; margin-top: 12px; font-size: 9pt; color: #fff; }}
.stamp b {{ color: #b8a7ff; font-weight: 700; }}
.how {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-bottom: 10px; font-size: 8.8pt; color: #4a4858; }}
.how div {{ background: #f3f2f8; border-radius: 10px; padding: 9px 11px; }}
.how b {{ color: #17171f; }}
h2 {{ font-size: 11.5pt; margin: 10px 0 3px; padding-bottom: 3px; display: flex; justify-content: space-between; font-weight: 700; }}
h2 span {{ font-weight: 400; color: #6b6b80; font-size: 9pt; }}
section {{ break-inside: auto; }}
.row {{ display: grid; grid-template-columns: 16px 1fr; gap: 8px; padding: 4.5px 0; break-inside: avoid; }}
.row + .row {{ box-shadow: inset 0 1px 0 #e6e4ee; }}
.box {{ width: 11px; height: 11px; border: 1.3px solid #8a86a0; border-radius: 3px; margin-top: 2px; }}
.t {{ margin: 0; font-weight: 700; display: flex; flex-wrap: wrap; gap: 2px 8px; align-items: baseline; }}
.star {{ color: #6b4ef6; }}
.def {{ font-weight: 400; color: #6b6b80; font-size: 8.6pt; }}
.st {{ font-weight: 400; font-size: 8pt; margin-left: auto; }}
.st.ok {{ color: #1f7a4a; }} .st.un {{ color: #8a6a00; }}
.p {{ margin: 1px 0 0; color: #5b45d6; font-size: 8.8pt; }}
.v {{ margin: 2px 0 0; }}
.foot {{ margin-top: 14px; background: #f3f2f8; border-radius: 12px; padding: 12px 14px; font-size: 9pt; }}
.foot a {{ color: #5b45d6; font-weight: 700; text-decoration: none; }}
</style></head><body>
<div class="hero"><h1>The iOS 27 Settings Checklist</h1>
<p>{N} settings worth a look in iOS 27, with the exact path, what each one is set to now, and our call on whether to change it.</p>
<div class="stamp"><span><b>{checked}</b> paths checked on {e(d['checked']['os'])} on {d['checked']['date']}</span><span><b>{N-checked}</b> to check on your iPhone</span></div></div>
<div class="how"><div><b>Tick as you go.</b> Print it, or open it on a second screen.</div><div><b>Now:</b> is what the setting is set to out of the box.</div><div><b>★</b> marks the ones worth doing first if you only have 5 minutes.</div></div>
{rows_html}
<div class="foot">Version 3, updated {d['checked']['date']}. Each path is checked on iOS 27.2: in the Simulator, in iOS 27.2's own system text or in Apple's iPhone User Guide. {N-checked} still need a real iPhone and are marked. Want only the settings for what bugs you? <a href="https://theusefulmedia.com/free/the-ios-27-settings-checklist/">Pick your problems in our tool</a>. 1-tap Shortcuts, tested before they go up: <a href="https://theusefulmedia.com/shortcuts/">theusefulmedia.com/shortcuts</a>.</div>
</body></html>'''
open(sys.argv[1] if len(sys.argv) > 1 else 'checklist-v2.html', 'w').write(page)
print(N, checked, N - checked)
