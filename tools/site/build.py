#!/usr/bin/env python3
"""Builds the pages of krmxaudio.artnomad.nl that have a page per product.
   content.py and flux.py hold the words, images.py makes the pictures, css/ and js/ are written by hand.
   Writes site/krmxaudio/<id>/index.html and flux/, fills the cards of index.html, and the sitemap."""
import html, json, os, re, struct
from content import PLUGINS
import flux as F
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
SITE = os.path.join(ROOT, "site/krmxaudio"); BASE = "https://krmxaudio.artnomad.nl/"
REL = {r["productId"]: r for r in json.load(open(os.path.join(ROOT, "site/connect/manifest-2.json")))["releases"]}
V = REL["connect"]["version"]
DMG = f"https://github.com/kreamart-art/krmx-updates/releases/download/connect-{V}/KRMX-CONNECT-{V}-Installer.dmg"
BY = {p["id"]: p for p in PLUGINS}
e = lambda s: html.escape(s, quote=True)
ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M8 2v9M4 7l4 4 4-4M2 14h12"/></svg>'
CSSV = "2"

def size(name):
    d = open(os.path.join(SITE, "img", name), "rb").read(32)
    if d[12:16] == b"VP8 ": w, h = struct.unpack("<HH", d[26:30]); return w & 0x3fff, h & 0x3fff
    if d[12:16] == b"VP8X": return int.from_bytes(d[24:27], "little") + 1, int.from_bytes(d[27:30], "little") + 1
    b = int.from_bytes(d[21:25], "little"); return (b & 0x3fff) + 1, (b >> 14 & 0x3fff) + 1

def img(name, alt, up="../", lazy=True):
    w, h = size(name + ".webp")
    return f'<img src="{up}img/{name}.webp" alt="{e(alt)}" width="{w}" height="{h}"' + (' loading="lazy"' if lazy else ' fetchpriority="high"') + '>'

def formats(p): return "AU · VST3" + ("" if p.get("app") is False else " · App")
def macos(p): return REL[p["id"]]["minimumSystem"] + " of nieuwer"

def head(title, desc, path, pic, colour):
    return f'''<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#050506">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}img/{pic}.webp">
<link rel="icon" href="../img/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Michroma&family=Barlow:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../css/site.css?v={CSSV}">
<link rel="stylesheet" href="../css/product.css?v={CSSV}">
<noscript><style>.reveal {{ opacity: 1; transform: none; }}</style></noscript>
</head>
<body class="product" style="--c: {colour}">

<header id="top">
  <div class="wrap">
    <a class="brand" href="../" aria-label="KRMX Audio, naar de voorpagina">
      <img src="../img/icon.png" alt="" width="34" height="34">
      <span>KRMX AUDIO</span>
    </a>
    <nav>
      <a href="../#plugins">Plugins</a>
      <a href="../flux/">FLUX</a>
      <a href="../#installeren">Installeren</a>
      <a class="btn dl" href="{DMG}">Download</a>
    </nav>
  </div>
</header>

<main>
'''

FOOT = f'''</main>

<footer>
  <div class="wrap">
    <span><a href="../">KRMX Audio</a></span>
    <span><a href="../#plugins">Alle plugins</a></span>
    <span><a href="#top">Terug naar boven</a></span>
  </div>
</footer>
<script src="../js/site.js?v={CSSV}"></script>
</body>
</html>
'''

def feature(i, eyebrow, h, text, points, pic, alt):
    li = "".join(f"<li>{e(x)}</li>" for x in points)
    w, hh = size(f"p/{pic}.webp")
    cls = " tall" if hh > w else ""
    return f'''  <section class="block">
    <div class="wrap feature{" flip" if i % 2 else ""}">
      <div class="copy reveal">
        <p class="eyebrow">{e(eyebrow)}</p>
        <h2>{e(h)}</h2>
        <p class="lead">{e(text)}</p>
        <ul class="ticks">{li}</ul>
      </div>
      <div class="shot{cls} reveal">{img("p/" + pic, alt)}</div>
    </div>
  </section>
'''

def facts(rows):
    return "".join(f"<div><dt>{e(k)}</dt><dd{x}>{e(v)}</dd></div>" for k, v, x in rows)

def card(p, up=""):
    w, h = size(p["id"] + ".webp")
    new = '<span class="new">Nieuw</span>' if p.get("isNew") else ""
    return (f'<a class="card reveal" href="{up}{p["id"]}/" data-kind="{p["kind"]}" style="--c:{p["c"]}">'
            f'<div class="pic"><img src="{up}img/{p["id"]}.webp" alt="{e(p["name"])}, {e(p["label"])}" loading="lazy" width="{w}" height="{h}">{new}</div>'
            f'<div class="body"><div class="kind">{e(p["label"])}</div><h3>{e(p["name"])}</h3><p>{e(p["card"])}</p>'
            f'<div class="foot"><span>{formats(p)}</span><span class="more">Ontdek {e(p["name"])}</span></div></div></a>')

def plugin(p):
    n = p["name"]; out = head(f'{n}: {p["label"].lower()} · KRMX Audio', p["lead"], p["id"] + "/", "p/" + p["id"] + "-hero", p["c"])
    out += f'''  <div class="hero">
    <div class="wrap">
      <p class="eyebrow"><a href="../#plugins">Plugins</a> / {e(p["label"])}</p>
      <p class="name">{e(n)}</p>
      <h1>{e(p["title"])}</h1>
      <p class="lead">{e(p["lead"])}</p>
      <div class="cta">
        <a class="btn dl" href="{DMG}">{ARROW} Download via CONNECT</a>
        <a class="btn ghost" href="#ontdek">Ontdek wat hij doet</a>
      </div>
      <p class="meta">{formats(p)} · Apple Silicon en Intel · {e(macos(p))}</p>
    </div>
    <div class="stage" id="stage"><div class="screen">{img("p/" + p["id"] + "-hero", n + ", het hele venster", lazy=False)}</div></div>
  </div>

  <section class="story" id="ontdek"><div class="wrap"><p class="reveal">{e(p["story"])}</p></div></section>

'''
    for i, (ey, h, t, pts, pic) in enumerate(p["blocks"]): out += feature(i, ey, h, t, pts, pic, f"{n}: {ey}")
    use = "".join(f'<div class="reveal"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in p["use"])
    rows = [(k, v, "") for k, v in p["facts"]] + [("Formaten", formats(p), ""), ("Mac", "Apple Silicon en Intel, " + macos(p), ""), ("Versie", REL[p["id"]]["version"], f' data-v="{p["id"]}"')]
    know = ('<div class="know"><h3>Goed om te weten</h3><ul>' + "".join(f"<li>{e(k)}</li>" for k in p["know"]) + "</ul></div>") if p["know"] else ""
    out += f'''
  <section class="twist"><div class="wrap reveal">
    <h2>{e(p["twist"][0])}</h2>
    <p>{e(p["twist"][1])}</p>
  </div></section>

  <section><div class="wrap">
    <div class="reveal"><p class="eyebrow">In je track</p><h2>Zo gebruik je {e(n)}.</h2></div>
    <div class="uses">{use}</div>
  </div></section>

  <section><div class="wrap">
    <div class="reveal"><p class="eyebrow">Specificaties</p><h2>Alles op een rij.</h2></div>
    <dl class="facts reveal">{facts(rows)}</dl>
    {know}
  </div></section>

  <section><div class="wrap">
    <div class="reveal"><p class="eyebrow">Past goed bij</p><h2>Zet hem naast deze.</h2></div>
    <div class="grid">{"".join(card(BY[m], "../") for m in p["mates"])}</div>
  </div></section>

  <div class="final"><div class="wrap reveal">
    <h2>Speel vandaag nog met {e(n)}.</h2>
    <p class="lead">Download KRMX CONNECT, kies {e(n)} en klik op Install. CONNECT houdt hem daarna vanzelf bij.</p>
    <div class="cta"><a class="btn dl" href="{DMG}">{ARROW} Download voor macOS</a><a class="btn ghost" href="../#installeren">Zo installeer je</a></div>
  </div></div>
'''
    return out + FOOT

def flux():
    out = head("FLUX: een studio die meeluistert · KRMX Audio", F.LEAD, "flux/", "p/flux-arrange", "#ff2d45")
    out += f'''  <div class="hero flux">
    <div class="wrap">
      <p class="eyebrow">De studio</p>
      <p class="name">FLUX</p>
      <h1>{e(F.TITLE)}</h1>
      <p class="lead">{e(F.LEAD)}</p>
      <p class="soon">Nog niet online</p>
    </div>
    <div class="stage" id="stage"><div class="screen">{img("p/flux-arrange", "FLUX met een project op de arrangeerpagina", lazy=False)}</div></div>
  </div>

  <section class="story"><div class="wrap"><p class="reveal">{e(F.STORY)}</p></div></section>

'''
    for i, (ey, h, t, pts, pic, alt) in enumerate(F.SHOTS): out += feature(i, ey, h, t, pts, pic, alt).replace('class="block"', 'class="block wide"')
    ideas = "".join(f'<div class="reveal"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in F.IDEAS)
    out += f'''
  <section><div class="wrap">
    <div class="reveal"><p class="eyebrow">Anders gedacht</p><h2>Dingen die een studio nooit voor je deed.</h2></div>
    <div class="uses ideas">{ideas}</div>
  </div></section>

  <section><div class="wrap">
    <div class="reveal"><p class="eyebrow">Wat erin zit</p><h2>Een complete studio.</h2></div>
    <dl class="facts reveal">{facts([(k, v, "") for k, v in F.FACTS])}</dl>
    <div class="know"><h3>Waar FLUX nu staat</h3><ul><li>FLUX is in ontwikkeling en nog niet te downloaden. Alles op deze pagina zit in de huidige bouw. Er kan nog iets veranderen voordat hij uitkomt.</li><li>Zodra FLUX uitkomt, installeer je hem vanuit KRMX CONNECT.</li></ul></div>
  </div></section>

  <div class="final"><div class="wrap reveal">
    <h2>Begin vast met de plugins.</h2>
    <p class="lead">Ze werken in de studio die je nu hebt, en straks in FLUX.</p>
    <div class="cta"><a class="btn" href="../#plugins">Bekijk de plugins</a><a class="btn ghost dl" href="{DMG}">Download CONNECT</a></div>
  </div></div>
'''
    return out + FOOT

def write(path, text):
    f = os.path.join(SITE, path); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w").write(text)

for p in PLUGINS: write(p["id"] + "/index.html", plugin(p))
write("flux/index.html", flux())
home = open(os.path.join(SITE, "index.html")).read()
home, n = re.subn(r"(<!-- cards -->).*?(<!-- /cards -->)", lambda m: m[1] + "\n" + "\n".join("        " + card(p) for p in PLUGINS) + "\n      " + m[2], home, flags=re.S)
assert n == 1, "index.html has no place for the cards"
write("index.html", home)
urls = [""] + [p["id"] + "/" for p in PLUGINS] + ["flux/"]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{BASE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print(len(PLUGINS), "plug-ins and FLUX")
