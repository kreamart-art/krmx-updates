#!/usr/bin/env python3
"""Pictures of the plug-in pages, out of the renders each plug-in project makes itself.
usage: images.py <folder with the renders made for the site> <folder with the three FLUX screenshots>"""
import sys, os
from PIL import Image
W, F = sys.argv[1:3]
NL = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
OUT = os.path.join(NL, "krmx-updates/site/krmxaudio/img/p"); os.makedirs(OUT, exist_ok=True)
PU, OR, IN, MO = "krmx-pulse/renders/", "krmx-origin/", "inflection/renders/", "mouth/build/test-out/"
SM, FO, BD, ML = "KRMX/design/renders/", "forge/build/snapshots/", "backdraft/build/test-output/", "mic-lab/build/test-out/"
V = W + "/../velvet/"
JOBS = {
 "pulse-hero": (PU+"pulse-2x.png", None), "pulse-seq": (PU+"live-sequence-daw-2x.png", None),
 "pulse-design": (PU+"phase10/live-design.png", None), "pulse-mix": (PU+"phase10/live-mix-rack.png", None),
 "smplr-hero": (SM+"phase4b-4c/smplr-2x.png", None), "smplr-stem": (SM+"stem/smplr-stem-vocals.png", None),
 "smplr-64": (SM+"phase4b-4c/smplr-64-slices.png", None), "smplr-pitch": (SM+"stem/smplr-stem-vocals.png", (860,350,1672,941)),
 "origin-hero": (OR+"renders/origin-2x.png", None), "origin-gran": (OR+"renders/states/granular-playing.png", (0,0,1536,640)),
 "origin-lib": (OR+"docs/phase8/visual/sheet-library.png", None), "origin-sig": (OR+"renders/origin-2x.png", (0,1180,3072,1880)),
 "velvet-hero": (V+"editor-velvet.png", None), "velvet-layer": (V+"editor-layer-page.png", None),
 "velvet-char": (V+"editor-velvet.png", (560,100,1671,640)), "velvet-motion": (V+"editor-motion.png", None),
 "inflection-hero": (IN+"live.png", None), "inflection-knobs": (IN+"live.png", (0,600,1586,992)),
 "inflection-studio": (IN+"studio-note.png", None), "inflection-create": (IN+"create-0.png", None),
 "forge-hero": (FO+"forge-live-2x.png", None), "forge-macros": (FO+"forge-live-2x.png", (0,0,2080,650)),
 "forge-tape": (FO+"forge-stage-tape.png", (0,262,1040,556)), "forge-rack": (FO+"forge-live-2x.png", (0,800,2080,1320)),
 "mic-lab-hero": (ML+"miclab-1200@2x.png", None), "mic-lab-src": (ML+"detail-left.png", None), "mic-lab-vu": (ML+"detail-right.png", None),
 "mouth-hero": (MO+"main-play-expanded.png", None), "mouth-voice": (MO+"main-voice-expanded.png", None),
 "mouth-mouth": (MO+"page-mouth-expanded.png", None), "mouth-motion": (MO+"page-motion-expanded.png", None),
 "backdraft-hero": (BD+"editor-ready-2x.png", None), "backdraft-capture": (BD+"editor-ready-2x.png", (20,120,1240,618)),
 "backdraft-drag": (BD+"editor-ready-2x.png", (900,120,1910,618)),
 "root-hero": ("krmx-root/shots/root-2x.png", None), "root-wheel": ("krmx-root/shots/root-2x.png", (30,170,1900,970)),
 "root-chords": ("krmx-root/shots/root-2x.png", (30,985,2876,1550)), "root-trans": ("krmx-root/shots/root-2x.png", (30,1570,2876,2060)),
 "pocket-hero": ("krmx-pocket/docs/pocket-0.2.png", None), "pocket-an": ("krmx-pocket/docs/pocket-0.2.png", (20,690,1900,1065)),
 "pocket-grid": ("krmx-pocket/docs/pocket-0.2.png", (20,140,2674,680)),
 "flux-arrange": (F+"/3.webp", (0,26,1920,1080)), "flux-mixer": (F+"/2.webp", (0,26,1920,1080)),   # 26: without the menu bar of the Mac
 "flux-notes": (F+"/1.webp", (282,315,1910,1000)),
}
for c, y, crop in (("opto",696,(0,0,2100,1392)), ("fet",690,(0,0,2100,1380)), ("glue",718,(1100,0,3344,1436)), ("monarch",724,(1100,0,3344,1448))):
    JOBS[c+"-hero"] = (W+f"/{c}-2x.png", None); JOBS[c+"-plate"] = (W+f"/{c}-2x.png", crop); JOBS[c+"-open"] = (W+f"/{c}-open.png", (0,y,1672,9999))
for name, (src, box) in JOBS.items():
    im = Image.open(src if src.startswith("/") else os.path.join(NL, src))
    if im.mode == "RGBA":
        g = Image.new("RGB", im.size, (10,10,12)); g.paste(im, mask=im.split()[3]); im = g
    im = im.convert("RGB")
    if box: im = im.crop((box[0], box[1], min(box[2], im.width), min(box[3], im.height)))
    m = 1920 if name.startswith("flux") else 1800 if name.endswith("hero") else 1400
    if im.width > m: im = im.resize((m, round(im.height*m/im.width)), Image.LANCZOS)
    im.save(f"{OUT}/{name}.webp", quality=84, method=5)
a = Image.open(W+"/app/app-products.png").convert("RGB"); a.save(os.path.join(OUT, "../products.webp"), quality=84)
