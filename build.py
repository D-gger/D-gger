#!/usr/bin/env python3
"""Generates the README's SVG (light + dark) from HTML/CSS inside <foreignObject>.

Usage:  python3 build.py            (set GITHUB_TOKEN for higher API limits)
- Fetches your public GitHub stats and embeds them (falls back to stats.json if offline).
- Embeds your GitHub avatar if reachable (or use assets/avatar.png); else a "D" monogram.
"""
import base64, datetime, json, os, urllib.request
from xml.sax.saxutils import escape

W = 830
# Section heights (px). Re-measure if you change content or fonts a lot.
USER = "D-gger"
H = {"profile": 1846}

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")


def data_uri(path, mime="image/png"):
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def load_avatar():
    p = os.path.join(ASSETS, "avatar.png")
    if not os.path.exists(p):
        try:
            url = "https://avatars.githubusercontent.com/u/147891287?s=96&v=4"
            with urllib.request.urlopen(url, timeout=10) as r, open(p, "wb") as f:
                f.write(r.read())
        except Exception:
            return None
    try:
        return data_uri(p, "image/png")
    except Exception:
        return None


AVATAR = load_avatar()

# ---- GitHub stats (live when reachable, otherwise the cached snapshot in stats.json) -----
STATS_FILE = os.path.join(HERE, "stats.json")


def gh(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-build"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request("https://api.github.com/" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def load_stats():
    cache = {}
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, encoding="utf-8") as f:
            cache = json.load(f)
    got = False

    def fresh(key, fn):
        nonlocal got
        try:
            cache[key] = fn()
            got = True
        except Exception:
            pass

    def repos():
        r = gh(f"users/{USER}/repos?per_page=100&type=owner")
        own = [x for x in r if not x["fork"]]
        cache["stars"] = sum(x["stargazers_count"] for x in own)
        langs = {}
        for x in own:
            if x["language"]:
                langs[x["language"]] = langs.get(x["language"], 0) + 1
        cache["langs"] = dict(sorted(langs.items(), key=lambda kv: -kv[1]))
        return len(r)

    fresh("repos", repos)
    fresh("commits", lambda: gh(f"search/commits?q=author:{USER}&per_page=1")["total_count"])
    fresh("prs", lambda: gh(f"search/issues?q=author:{USER}+type:pr&per_page=1")["total_count"])
    fresh("issues", lambda: gh(f"search/issues?q=author:{USER}+type:issue&per_page=1")["total_count"])
    fresh("followers", lambda: gh(f"users/{USER}")["followers"])
    if got:
        cache["updated"] = datetime.date.today().isoformat()
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2)
    return cache


STATS = load_stats()
ATHWINUI = data_uri(os.path.join(ASSETS, "athwinui.png"))

THEMES = {
    "light": dict(
        base="#eef2ff", text="#0f172a", muted="#475569", sub="#64748b", sky="#0369a1",
        tint="rgba(255,255,255,.58)", border="rgba(15,23,42,.09)", hi="rgba(255,255,255,.9)",
        shadow="0 10px 30px -8px rgba(15,23,42,.14)", chip="rgba(15,23,42,.05)",
        hair="rgba(15,23,42,.1)", bar="rgba(255,255,255,.72)", barline="rgba(15,23,42,.08)",
        active="rgba(255,255,255,.9)", activetxt="#0f172a", tinted="rgba(14,165,233,.16)",
        tintedb="rgba(14,165,233,.34)", track="#cbd5e1", thumb="#ffffff", badgeb="transparent",
        blobs=("56,189,248,.38", "99,102,241,.30", "14,165,233,.26", "139,92,246,.28"),
    ),
    "dark": dict(
        base="#050811", text="#f8fafc", muted="#cbd5e1", sub="#94a3b8", sky="#7dd3fc",
        tint="rgba(15,23,42,.52)", border="rgba(255,255,255,.12)", hi="rgba(255,255,255,.16)",
        shadow="0 12px 32px -8px rgba(0,0,0,.55)", chip="rgba(255,255,255,.07)",
        hair="rgba(255,255,255,.12)", bar="rgba(5,8,17,.68)", barline="rgba(255,255,255,.09)",
        active="rgba(56,189,248,.22)", activetxt="#ffffff", tinted="rgba(56,189,248,.18)",
        tintedb="rgba(56,189,248,.36)", track="#0ea5e9", thumb="#ffffff", badgeb="rgba(255,255,255,.18)",
        blobs=("14,165,233,.28", "79,70,229,.26", "2,132,199,.22", "109,40,217,.24"),
    ),
}

FONT = '-apple-system,BlinkMacSystemFont,"Segoe UI","Plus Jakarta Sans",Roboto,"Helvetica Neue",Arial,sans-serif'

# ---- icons (Lucide-style paths, same as the site) --------------------------------------
def svg(inner, size=16, sw=2, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}>{inner}</svg>')

ARROW = '<path d="M7 17L17 7M7 7h10v10"/>'
I = {
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "hand": '<path d="M18 11V6a2 2 0 0 0-2-2a2 2 0 0 0-2 2"/><path d="M14 10V4a2 2 0 0 0-2-2a2 2 0 0 0-2 2v2"/><path d="M10 10.5V6a2 2 0 0 0-2-2a2 2 0 0 0-2 2v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/>',
    "rocket": '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    "phone": '<rect width="14" height="20" x="5" y="2" rx="3" ry="3"/><path d="M12 18h.01"/>',
    "bot": '<path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="3"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/>',
    "cpu": '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "chart": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    "send": '<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>',
    "chat": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><circle cx="9" cy="10" r="1" fill="currentColor"/><circle cx="15" cy="10" r="1" fill="currentColor"/>',
    "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "commit": '<circle cx="12" cy="12" r="3"/><line x1="3" x2="9" y1="12" y2="12"/><line x1="15" x2="21" y1="12" y2="12"/>',
    "pr": '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7"/><line x1="6" x2="6" y1="9" y2="21"/>',
    "issue": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1"/>',
    "book": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H19a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H6.5a1 1 0 0 1 0-5H20"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "moon": '<path d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>',
}
GITHUB = ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/></svg>')


def css(t, HH=0):
    b = t["blobs"]
    return f"""
.root{{width:{W}px;height:{HH}px;box-sizing:border-box;position:relative;overflow:hidden;font-family:{FONT};color:{t['text']};
  -webkit-font-smoothing:antialiased;line-height:1.4;border-radius:24px;background-color:{t['base']}}}
.root *{{box-sizing:border-box;margin:0;padding:0}}
.blob{{position:absolute;border-radius:50%;pointer-events:none;width:560px;height:560px}}
.b1{{left:-140px;top:1%;background:radial-gradient(circle,rgba({b[0]}) 0,transparent 65%);animation:d1 18s ease-in-out infinite}}
.b2{{right:-160px;top:17%;background:radial-gradient(circle,rgba({b[1]}) 0,transparent 65%);animation:d2 22s ease-in-out infinite}}
.b3{{left:-170px;top:42%;background:radial-gradient(circle,rgba({b[2]}) 0,transparent 65%);animation:d2 20s ease-in-out infinite}}
.b4{{right:-170px;top:64%;background:radial-gradient(circle,rgba({b[3]}) 0,transparent 65%);animation:d1 24s ease-in-out infinite}}
.b5{{left:-120px;top:84%;background:radial-gradient(circle,rgba({b[0]}) 0,transparent 65%);animation:d2 26s ease-in-out infinite}}
.page{{position:relative}}
.glass{{background:{t['tint']};border:1px solid {t['border']};box-shadow:inset 0 1px 0 0 {t['hi']},{t['shadow']};
  -webkit-backdrop-filter:blur(18px) saturate(165%);backdrop-filter:blur(18px) saturate(165%)}}
.main{{padding:32px 24px 44px;display:flex;flex-direction:column;gap:44px}}
.hero{{border-radius:32px;padding:44px;display:flex;align-items:center;justify-content:space-between;gap:28px}}
.hero-text{{flex:1;min-width:0}}
.avatar{{width:128px;height:128px;border-radius:50%;flex:none;box-shadow:0 0 0 4px #0ea5e9,0 14px 34px -8px rgba(14,165,233,.5);display:flex;align-items:center;justify-content:center;
  background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;font-size:54px;font-weight:800;overflow:hidden;animation:fl 6s ease-in-out infinite}}
.avatar img{{width:128px;height:128px;object-fit:cover;display:block}}
.badge{{display:inline-flex;align-items:center;gap:8px;padding:6px 14px;border-radius:999px;border:1px solid {t['hair']};background:{t['chip']};
  font-size:12px;font-weight:600;color:{t['sky']};margin-bottom:24px}}
.badge .dot{{opacity:.4}}
.star{{color:#0ea5e9;animation:tw 3.2s ease-in-out infinite;display:inline-flex}}
.root h1{{font-size:34px;line-height:1.12;font-weight:800;letter-spacing:-.025em;display:flex;flex-wrap:wrap;align-items:center;gap:10px 12px;margin-bottom:22px}}
.hand{{width:48px;height:48px;border-radius:16px;background:rgba(14,165,233,.15);border:1px solid rgba(14,165,233,.28);color:{t['sky']};
  display:inline-flex;align-items:center;justify-content:center;flex:none}}
.grad{{background:linear-gradient(90deg,#0ea5e9,#3b82f6,#6366f1,#0ea5e9);background-size:200% 100%;-webkit-background-clip:text;background-clip:text;
  -webkit-text-fill-color:transparent;color:transparent;animation:sh 7s linear infinite}}
.lead{{font-size:18px;line-height:1.6;color:{t['muted']};max-width:560px}}
.lead b{{color:{t['text']};font-weight:700}}
.lead u{{text-decoration-color:rgba(14,165,233,.6);text-decoration-thickness:2px;text-underline-offset:4px;font-weight:700;color:{t['text']}}}
.sec{{display:flex;flex-direction:column;gap:20px}}
.sh{{display:flex;align-items:center;gap:12px;padding-left:4px}}
.sh .ic{{width:38px;height:38px;border-radius:12px;display:flex;align-items:center;justify-content:center}}
.sh h2{{font-size:24px;font-weight:700;letter-spacing:-.01em}}
.sh .upd{{margin-left:auto;padding-right:6px;font-size:12px;font-weight:600;color:{t['sub']}}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.card{{border-radius:24px;padding:24px}}
.tile{{width:44px;height:44px;border-radius:16px;display:flex;align-items:center;justify-content:center;margin-bottom:16px;border:1px solid}}
.card h3{{font-size:16px;font-weight:700;margin-bottom:4px}}
.card p{{font-size:14px;color:{t['muted']};line-height:1.55}}
.proj{{height:176px;display:flex;flex-direction:column;justify-content:space-between}}
.pt{{display:flex;align-items:center;gap:10px;font-size:18px;font-weight:700;margin-bottom:10px}}
.pf{{padding-top:14px;border-top:1px solid {t['hair']};font-size:12px;font-weight:600;color:{t['sky']}}}
.stack{{display:flex;flex-wrap:wrap;gap:10px;padding:24px}}
.tag{{height:28px;display:inline-flex;align-items:center;padding:0 14px;border-radius:5px;font-size:11px;font-weight:700;letter-spacing:.07em;
  text-transform:uppercase;color:#fff;border:1px solid {t['badgeb']};box-shadow:0 1px 2px rgba(0,0,0,.18)}}
.stats{{padding:24px;display:flex;flex-direction:column;gap:22px}}
.sgrid{{display:grid;gap:12px}}
.st{{border-radius:18px;padding:16px;background:{t['chip']};border:1px solid {t['hair']}}}
.st .si{{width:30px;height:30px;border-radius:10px;display:flex;align-items:center;justify-content:center;margin-bottom:12px}}
.st strong{{display:block;font-size:26px;font-weight:800;letter-spacing:-.02em;line-height:1.1}}
.st small{{display:block;margin-top:2px;font-size:12px;font-weight:600;color:{t['sub']}}}
.lh{{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:{t['sub']};margin-bottom:10px}}
.lbar{{display:flex;height:10px;border-radius:999px;overflow:hidden;background:{t['hair']}}}
.lbar i{{display:block;height:10px}}
.leg{{display:flex;flex-wrap:wrap;gap:8px 20px;margin-top:12px;font-size:13px;font-weight:600;color:{t['muted']}}}
.leg span{{display:inline-flex;align-items:center;gap:7px}}
.leg i{{width:10px;height:10px;border-radius:50%;display:inline-block}}
.cgrid{{display:grid;grid-template-columns:1fr 1fr 1.4fr;gap:16px}}
.cc{{border-radius:24px;padding:20px;display:flex;align-items:center;gap:12px;height:80px}}
.ci{{width:38px;height:38px;border-radius:12px;flex:none;display:flex;align-items:center;justify-content:center}}
.cc small{{display:block;font-size:12px;font-weight:600;color:{t['sub']}}}
.cc strong{{display:block;font-size:14px;font-weight:700;white-space:nowrap}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes sh{{to{{background-position:200% 0}}}}
@keyframes tw{{0%,100%{{transform:scale(1) rotate(0)}}50%{{transform:scale(1.25) rotate(18deg)}}}}
@keyframes fl{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-8px)}}}}
@keyframes d1{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(70px,40px)}}}}
@keyframes d2{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(-60px,50px)}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.rise{{animation:rise .9s cubic-bezier(.2,.8,.2,1) both;animation-delay:var(--d,0s)}}
.lbar{{transform-origin:left;animation:grow 1.2s cubic-bezier(.2,.8,.2,1) both .3s}}
@media (prefers-reduced-motion:reduce){{.rise,.blob,.grad,.star,.avatar,.lbar{{animation:none}}}}
"""


def wrap(name, title, body, t):
    h = H[name]
    title = escape(title)
    blobs = "".join(f'<div class="blob b{i}"></div>' for i in range(1, 6))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{title}">
<title>{title}</title>
<foreignObject x="0" y="0" width="{W}" height="{h}">
<div xmlns="http://www.w3.org/1999/xhtml" class="root">
<style>{css(t, h)}</style>
{blobs}
<div class="page">{body}</div>
</div>
</foreignObject>
</svg>
"""


def sec_head(icon, color, title, right=""):
    r = f'<span class="upd">{right}</span>' if right else ""
    return f'<div class="sh"><span class="ic glass" style="color:{color}">{svg(I[icon], 17)}</span><h2>{title}</h2>{r}</div>'


def tile(icon, rgb, color):
    return (f'<div class="tile" style="background:rgba({rgb},.15);border-color:rgba({rgb},.32);color:{color}">{svg(I[icon], 20)}</div>')


LANG_COLORS = {"HTML": "#e34c26", "JavaScript": "#f1e05a", "Rust": "#dea584", "Java": "#b07219", "Python": "#3572A5",
               "CSS": "#563d7c", "TypeScript": "#3178c6", "Shell": "#89e051", "Kotlin": "#A97BFF", "Dart": "#00B4AB"}
FALLBACK = ["#38bdf8", "#818cf8", "#a78bfa", "#34d399", "#fbbf24"]


def stats_section(t, dark):
    c = lambda l, d: d if dark else l
    items = [("commit", "Total commits", STATS.get("commits"), "14,165,233", c("#0284c7", "#38bdf8")),
             ("pr", "Pull requests", STATS.get("prs"), "99,102,241", c("#4f46e5", "#818cf8")),
             ("issue", "Issues", STATS.get("issues"), "139,92,246", c("#7c3aed", "#a78bfa")),
             ("star", "Stars earned", STATS.get("stars"), "245,158,11", c("#d97706", "#fbbf24")),
             ("book", "Repositories", STATS.get("repos"), "16,185,129", c("#059669", "#34d399")),
             ("users", "Followers", STATS.get("followers"), "6,182,212", c("#0891b2", "#22d3ee"))]
    items = [x for x in items if x[2] is not None]
    tiles = "".join(
        f'<div class="st rise" style="--d:{.07 * i:.2f}s"><span class="si" style="background:rgba({rgb},.16);color:{col}">{svg(I[ic], 16)}</span>'
        f'<strong>{val:,}</strong><small>{lab}</small></div>' for i, (ic, lab, val, rgb, col) in enumerate(items))
    langs = STATS.get("langs") or {}
    total = sum(langs.values()) or 1
    bar = leg = ""
    for i, (name, n) in enumerate(langs.items()):
        col = LANG_COLORS.get(name, FALLBACK[i % len(FALLBACK)])
        bar += f'<i style="width:{n / total * 100:.1f}%;background:{col}"></i>'
        leg += f'<span><i style="background:{col}"></i>{escape(name)} {n / total * 100:.0f}%</span>'
    lang_html = f'<div><div class="lh">Top languages</div><div class="lbar">{bar}</div><div class="leg">{leg}</div></div>' if langs else ""
    upd = ""
    if STATS.get("updated"):
        d = datetime.date.fromisoformat(STATS["updated"])
        upd = f"Updated {d.strftime('%b')} {d.day}, {d.year}"
    return (f'<div class="sec">{sec_head("chart", c("#059669", "#34d399"), "GitHub Stats", upd)}'
            f'<div class="card glass stats"><div class="sgrid" style="grid-template-columns:repeat({len(items)},1fr)">{tiles}</div>{lang_html}</div></div>')


def body(t, dark):
    c = lambda l, d: d if dark else l
    avatar = f'<img src="{AVATAR}" alt=""/>' if AVATAR else "D"
    hero = f"""<div class="hero glass rise"><div class="hero-text">
  <div class="badge"><span class="star">{svg(I['star'], 14)}</span><span>Founder of Atherix</span><span class="dot">•</span><span>Node.js · Rust · Java</span></div>
  <h1><span class="hand">{svg(I['hand'], 26, 1.9)}</span><span>Hey, I’m <span class="grad">Dagger</span>, a developer</span></h1>
  <p class="lead"><b>Full-stack &amp; app developer</b> building things with Node.js, Rust, and Java. Founder of <u>Atherix</u>.</p>
</div><div class="avatar">{avatar}</div></div>"""

    sky, ind, vio, amb = c("#0284c7", "#38bdf8"), c("#4f46e5", "#818cf8"), c("#7c3aed", "#a78bfa"), c("#d97706", "#fbbf24")
    cards = [
        ("globe", "14,165,233", sky, "Full-stack development", "backends, APIs, and frontends"),
        ("phone", "99,102,241", ind, "App development", "shipping real, usable products"),
        ("bot", "139,92,246", vio, "Discord bots", "custom bots and integrations with discord.js"),
        ("cpu", "245,158,11", amb, "Systems &amp; performance", "fast, safe tooling in Rust"),
    ]
    what = '<div class="sec">' + sec_head("rocket", sky, "What I do") + '<div class="grid2">' + "".join(
        f'<div class="card glass rise" style="--d:{.1 * (i + 1):.1f}s">{tile(ic, rgb, col)}<h3>{h}</h3><p>{p}</p></div>'
        for i, (ic, rgb, col, h, p) in enumerate(cards)) + "</div></div>"

    projects = f"""<div class="sec">{sec_head('layers', ind, 'Projects')}<div class="grid2">
  <div class="card glass proj rise"><div><div class="pt">Atherix</div>
    <p>My main project and organization. Visit the site to see what I’m building.</p></div><div class="pf">atherix.org</div></div>
  <div class="card glass proj rise" style="--d:.1s"><div><div class="pt"><img src="{ATHWINUI}" width="20" height="20" alt="" style="border-radius:4px"/>AthwinUI</div>
    <p>A lightweight, framework-free CSS component library.</p></div><div class="pf">atherix.org/athwinui</div></div>
</div></div>"""

    tags = [("Node.js", "#339933"), ("Rust", "#000000"), ("Java", "#ED8B00"), ("Python", "#3776AB"), ("HTML5", "#E34F26"),
            ("CSS3", "#1572B6"), ("React", "#20232A;color:#61DAFB"), ("discord.js", "#5865F2"), ("Linux", "#FCC624;color:#000"),
            ("JSON", "#000000"), ("XML", "#0060AC")]
    stack = f"""<div class="sec">{sec_head('code', c('#0891b2', '#22d3ee'), 'Tech Stack')}<div class="card glass stack rise">""" + "".join(
        f'<span class="tag" style="background:{bgc}">{n}</span>' for n, bgc in tags) + "</div></div>"

    cc = [("globe", "14,165,233", sky, "Website", "atherix.org"),
          ("chat", "99,102,241", ind, "Discord", "@d4gg3r"),
          ("mail", "6,182,212", c("#0891b2", "#22d3ee"), "Email", "abood.qibii@gmail.com")]
    connect = f'<div class="sec">{sec_head("send", sky, "Let’s connect")}<div class="cgrid">' + "".join(
        f'<div class="cc glass rise" style="--d:{.1 * i:.1f}s"><span class="ci" style="background:rgba({rgb},.15);color:{col}">{svg(I[ic], 17)}</span>'
        f'<div><small>{lab}</small><strong>{val}</strong></div></div>' for i, (ic, rgb, col, lab, val) in enumerate(cc)) + "</div></div>"

    return f'<div class="main">{hero}{what}{projects}{stack}{stats_section(t, dark)}{connect}</div>'


def main():
    os.makedirs(ASSETS, exist_ok=True)
    for name, t in THEMES.items():
        out = os.path.join(ASSETS, f"profile-{name}.svg")
        with open(out, "w", encoding="utf-8") as f:
            f.write(wrap("profile", "Dagger: full-stack and app developer, founder of Atherix", body(t, name == "dark"), t))
        print("wrote", os.path.relpath(out, HERE))


if __name__ == "__main__":
    main()
