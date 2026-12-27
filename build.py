import html, json, pathlib, re, urllib.parse

SITE = "سينما"
BASE = "https://akramdr549-cmd.github.io/cinima-data/"
OUT = pathlib.Path("public")
e = lambda s: html.escape(s, quote=True)

def parse(text):
    videos, used = [], set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = [x.strip() for x in line.split("|")] + [""] * 4
        title, kind, duration, link = p[:4]
        desc = " | ".join(x for x in p[4:] if x)
        if not title:
            continue
        m = re.search(r"(?:youtu\.be/|[?&]v=|/(?:embed|shorts|live)/)([\w-]{11})(?![\w-])", link)
        base = re.sub(r"[^\w]+", "-", title).strip("-")[:60] or "video"
        slug, n = base, 2
        while slug in used:
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        videos.append(dict(title=title, type="مسلسل" if "مسلسل" in kind else "فيلم",
                           duration=duration, id=m[1] if m else "", desc=desc, slug=slug))
    return videos

CSS = """body{margin:0 auto;max-width:900px;background:#14111F;color:#f4f1fa;font-family:sans-serif;padding:16px}
a{color:inherit;text-decoration:none}h1{color:#FFB020}small{color:#aaa3bd}
input{box-sizing:border-box;width:100%;padding:12px;border:0;border-radius:10px;background:#241f36;color:#fff;margin-bottom:12px}
.list{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.poster{aspect-ratio:16/9;border-radius:10px;background:#2d2645 center/cover}
iframe{width:100%;aspect-ratio:16/9;border:0;border-radius:10px}[hidden]{display:none}"""

def page(title, desc, url, body, extra=""):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
{extra}<style>{CSS}</style></head><body>{body}</body></html>"""

videos = parse(pathlib.Path("videos.txt").read_text(encoding="utf-8"))
OUT.mkdir(exist_ok=True)
urls, cards = [BASE], []
for v in videos:
    url = BASE + urllib.parse.quote(v["slug"]) + "/"
    urls.append(url)
    img = f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg" if v["id"] else ""
    full = v["title"] if v["type"] in v["title"] else f"{v['type']} {v['title']}"
    desc = v["desc"] or f"شاهد {full} على {SITE}"
    player = (f'<iframe src="https://www.youtube.com/embed/{v["id"]}" title="{e(full)}" allow="encrypted-media; fullscreen" allowfullscreen></iframe>'
              if v["id"] else "<p>الفيديو قريبا.</p>")
    body = f'<p><a href="../">→ {SITE}</a></p><h1>{e(full)}</h1>{player}<p><small>{e(v["type"])} • {e(v["duration"])}</small></p><p>{e(desc)}</p>'
    d = OUT / v["slug"]
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page(f"{full} | {SITE}", desc, url, body,
        f'<meta property="og:image" content="{img}">' if img else ""), encoding="utf-8")
    style = f' style="background-image:url({img})"' if img else ""
    cards.append(f'<a href="{urllib.parse.quote(v["slug"])}/"><div class="poster"{style}></div><b>{e(full)}</b><br><small>{e(v["duration"])}</small></a>')

body = f"""<h1>{SITE}</h1><input id="q" placeholder="ابحث...">
<div class="list">{''.join(cards)}</div>{'' if cards else '<p>قريبا.</p>'}
<script>q.oninput=()=>document.querySelectorAll('.list a').forEach(a=>a.hidden=!a.textContent.includes(q.value.trim()))</script>"""
(OUT / "index.html").write_text(page(f"{SITE} - أفلام ومسلسلات", "أفلام ومسلسلات من تصميمي", BASE, body), encoding="utf-8")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>", encoding="utf-8")
print(len(videos), "videos")
