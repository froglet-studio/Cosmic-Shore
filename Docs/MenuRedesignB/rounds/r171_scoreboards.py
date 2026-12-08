"""Rev 171 boards: the arcade and arena scoreboards as a showcase, four ways (Shombith, 2026-12-08).

"Recreate the arcade, arena scoreboards. No more the tabular form lets do a proper showcase format where we show the
vessels in 3d with avatar animated and the scores show etc. Do something modern and better with this"

Each option is drawn twice, Arcade (Skim Race, four Squirrels) and Arena (Regatta, three Jade v three Ruby, mixed
hulls), with the same match data as the built ladder (section 49, Rev 159 After): rank, pilot, name, domain, the
pilot's own count, the score in full (no "k"), the match stats, Play again (Ruby) and the rematch count.

Hull art is Assets/_Graphics/CardImages/<Hull>_large.png, pilots are Docs/Pilots/art/sources/<pilot>.png keyed off
their green; both uploaded to the canvas as /_blob/ assets (ids below). The "3D" on a board is the hull render turning
on a slow yaw with a floor pool; in Unity it is the vessel prefab on a stage camera.

    python3 r171_scoreboards.py <out project dir> [rev]
"""
import html
import json
import os
import sys

OUT = sys.argv[1]
REV = int(sys.argv[2]) if len(sys.argv) > 2 else 171
P = f"R{REV}"

HULL = {
    "Squirrel": "/_blob/0cf5a57af3dbaad11165c49990bd0016",
    "Sparrow": "/_blob/b68ae240642441fc90eb53ca2e69a473",
    "Manta": "/_blob/cf7612420cdd319bba6f961079cfb655",
    "Dolphin": "/_blob/88b084d023faef3c2c5bccf27a7df1e2",
    "Rhino": "/_blob/9cda3488c8033d3f0e595104a12fdd15",
    "Serpent": "/_blob/b3e964d9fbf43ec8cdf2ded668d3d1be",
}
AVA = {
    "Delmira": "/_blob/bb576b81dd1d952c541bffd0352114e1",
    "Rosh": "/_blob/2a9a3446f14c383093a763b54ce05566",
    "Ilia": "/_blob/6ae4bccf388ea28bbfbc13f790939d16",
    "Obelo": "/_blob/428bb2876a193be109273d8e472b1ff9",
    "Fenlia": "/_blob/df2b080dc92d8acf152789b11408d52d",
    "Haradek": "/_blob/7b289adfe0ba4984739b4f7bd8bbf16f",
}
ART = {"Skim Race": "/_blob/928c728906e8d6e52f4b6f334c58c749", "Regatta": "/_blob/f80e5814d9109aa8b0c6fe15b0a6c6e8"}
DOM = {"Jade": "#00D4FF", "Ruby": "#A600FF"}
GLOW = {"Jade": "rgba(0,212,255,.55)", "Ruby": "rgba(166,0,255,.55)"}

# The match, as the built ladder shows it (Rev 159 After). Place order.
ARCADE = [
    dict(rank=1, name="Kestrel", dom="Jade", ava="Delmira", hull="Squirrel", score="2:41.07", sub="14 Crystals", gap="", you=True,
         st=[("Crystals", "14"), ("Longest drift", "6.4 s"), ("Best lap", "41.2 s")]),
    dict(rank=2, name="Marlo", dom="Ruby", ava="Rosh", hull="Squirrel", score="2:48.90", sub="11 Crystals", gap="+7.83",
         st=[("Crystals", "11"), ("Longest drift", "5.1 s"), ("Best lap", "42.9 s")]),
    dict(rank=3, name="Vey", dom="Jade", ava="Ilia", hull="Squirrel", score="2:55.13", sub="9 Crystals", gap="+14.06",
         st=[("Crystals", "9"), ("Longest drift", "4.8 s"), ("Best lap", "44.0 s")]),
    dict(rank=4, name="Orin", dom="Ruby", ava="Obelo", hull="Squirrel", score="3:04.62", sub="6 Crystals", gap="+23.55",
         st=[("Crystals", "6"), ("Longest drift", "3.9 s"), ("Best lap", "46.3 s")]),
]
ARCADE_STATS = [("Longest drift", "6.4 s"), ("Crystals collected", "37"), ("Best lap", "41.2 s")]
ARENA = [
    dict(rank=1, name="Kestrel", dom="Jade", ava="Delmira", hull="Sparrow", score="3:12.40", sub="1,284 boost", gap="", you=True,
         st=[("Boost", "1,284"), ("Overtakes", "5"), ("Best lap", "58.4 s")]),
    dict(rank=2, name="Marlo", dom="Ruby", ava="Rosh", hull="Rhino", score="3:15.66", sub="1,102 boost", gap="+3.26",
         st=[("Boost", "1,102"), ("Overtakes", "4"), ("Best lap", "59.1 s")]),
    dict(rank=3, name="Vey", dom="Jade", ava="Ilia", hull="Manta", score="3:18.02", sub="986 boost", gap="+5.62",
         st=[("Boost", "986"), ("Overtakes", "3"), ("Best lap", "59.8 s")]),
    dict(rank=4, name="Orin", dom="Ruby", ava="Obelo", hull="Serpent", score="3:21.30", sub="1,040 boost", gap="+8.90",
         st=[("Boost", "1,040"), ("Overtakes", "2"), ("Best lap", "60.6 s")]),
    dict(rank=5, name="Sable", dom="Jade", ava="Fenlia", hull="Dolphin", score="3:27.75", sub="871 boost", gap="+15.35",
         st=[("Boost", "871"), ("Overtakes", "2"), ("Best lap", "61.7 s")]),
    dict(rank=6, name="Tamsin", dom="Ruby", ava="Haradek", hull="Squirrel", score="3:33.91", sub="794 boost", gap="+21.51",
         st=[("Boost", "794"), ("Overtakes", "1"), ("Best lap", "63.2 s")]),
]
ARENA_STATS = [("Fastest lap", "58.4 s"), ("Boost spent", "6,077"), ("Overtakes", "17")]
ORD = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th"}

CSS = """
body{margin:0;background:#00010A}
.abs{position:absolute}
.lab{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#747BAD}
.num{font-variant-numeric:tabular-nums}
.sl{clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px)}
.oct{clip-path:polygon(29% 0,71% 0,100% 29%,100% 71%,71% 100%,29% 100%,0 71%,0 29%)}
.kc{display:inline-flex;align-items:center;justify-content:center;min-width:26px;height:22px;padding:0 5px;box-sizing:border-box;border:1px solid currentColor;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px}
.btn{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;gap:12px;height:58px;padding:0 28px;white-space:nowrap;border:0;cursor:pointer;font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:18px;letter-spacing:.14em;text-transform:uppercase;clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px)}
.commit{background:#A600FF;color:#FFFFFF}
.def{background:rgba(0,4,31,.78);color:#E6E9FF;box-shadow:inset 0 0 0 1px #747BAD}
.panel{background:rgba(0,4,31,.86);box-shadow:inset 0 0 0 1px #434C89}
.pick{appearance:none;border:0;padding:0;margin:0;background:transparent;cursor:pointer}
button:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
@keyframes turn{0%,100%{transform:perspective(1100px) rotateY(-20deg) rotateX(8deg) translateY(0)}50%{transform:perspective(1100px) rotateY(20deg) rotateX(-4deg) translateY(-12px)}}
.turn{animation:turn 11s ease-in-out infinite}
.hull{display:block;width:100%;height:auto;filter:brightness(1.9) saturate(1.1) drop-shadow(0 0 16px var(--g))}
@keyframes breathe{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-4px) rotate(.7deg)}}
.ava{display:block;height:100%;width:auto;transform-origin:50% 100%;animation:breathe 5.5s ease-in-out infinite;filter:drop-shadow(0 12px 18px rgba(0,0,0,.65))}
@keyframes rise{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
.rise{animation:rise .8s cubic-bezier(.2,.8,.2,1) both}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.grow{transform-origin:0 50%;animation:grow 1.4s cubic-bezier(.2,.8,.2,1) both}
@keyframes fly{from{opacity:0;transform:translateX(-520px)}to{opacity:1;transform:none}}
.fly{animation:fly 1.4s cubic-bezier(.2,.8,.2,1) both}
@keyframes flip{from{transform:perspective(1200px) rotateY(90deg)}to{transform:perspective(1200px) rotateY(0)}}
.flip{animation:flip .35s ease-out both}
@keyframes nod{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
.nod{animation:nod 6s ease-in-out infinite}
.pool{border-radius:50%;background:radial-gradient(ellipse at center,var(--g) 0%,rgba(0,0,0,0) 68%)}
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">
<link href="https://fonts.googleapis.com/css2?family=Aldrich&amp;family=Chakra+Petch:wght@500;600;700&amp;display=swap" rel="stylesheet">
<style>{css}</style>
</helmet>
<div style="width: 1920px; height: {h}px; box-sizing: border-box; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; font-family: 'Aldrich', 'Chakra Petch', sans-serif">
"""
TAIL = """</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1920,"height":{h}}}}}'>
{logic}
</script>
</body>
</html>
"""
STATIC = "class Component extends DCLogic {\nrenderVals() {\nreturn {};\n}\n}"


def e(s):
    return html.escape(str(s), quote=True)


def sea():
    import math
    out = []
    for k, (base, amp, col) in enumerate([(330, 18, "#758FFB"), (580, 18, "#96ACFC"), (800, 18, "#B9C9FA")]):
        pts = " ".join(f"{x},{base + amp * math.sin((x / 800.0 + k * .7) * math.pi * 2):.1f}" for x in range(0, 1921, 32))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-opacity="0.16" stroke-width="1.5"></polyline>')
    return '<svg aria-hidden="true" width="1920" height="1080" style="position:absolute;left:0;top:0">' + "".join(out) + "</svg>"


def backdrop(mode):
    return (f'<img src="{ART[mode]}" alt="" class="abs" style="left:0;top:0;width:1920px;height:1080px;object-fit:cover;opacity:.55">'
            '<div class="abs" style="inset:0;background:radial-gradient(ellipse 60% 50% at 50% 62%,rgba(117,143,251,.12),rgba(117,143,251,0) 70%),'
            'linear-gradient(180deg,rgba(0,4,31,.78) 0%,rgba(0,4,31,.86) 50%,rgba(0,1,10,.96) 100%)"></div>' + sea())


def header(kind, mode, line, dom, sub=""):
    s = (f'<div class="lab abs" style="left:72px;top:54px">{e(kind)} · {e(mode)}</div>'
         f'<div class="abs rise" style="left:72px;top:76px;font-size:56px;line-height:1;color:{DOM[dom]}">{e(line)}</div>')
    if sub:
        s += f'<div class="abs" style="left:74px;top:144px;font-size:18px;color:#B9C0EE">{e(sub)}</div>'
    return s


def stats_inline(stats, right=72, top=60):
    cells = "".join(f'<div><div class="lab">{e(l)}</div><div class="num" style="font-size:26px;margin-top:6px">{e(v)}</div></div>' for l, v in stats)
    return f'<div class="abs rise" style="right:{right}px;top:{top}px;display:flex;gap:48px;text-align:right;animation-delay:.6s">{cells}</div>'


def stats_row(stats, left, top):
    cells = "".join(f'<div style="display:flex;align-items:baseline;gap:12px"><span class="lab">{e(l)}</span><span class="num" style="font-size:22px">{e(v)}</span></div>' for l, v in stats)
    return f'<div class="abs rise" style="left:{left}px;top:{top}px;display:flex;gap:40px;animation-delay:.9s">{cells}</div>'


def buttons(n, want=2, top=968):
    faces = "".join(f'<span class="oct" style="width:26px;height:26px;overflow:hidden;background:#222645;margin-left:-6px;box-shadow:0 0 0 2px #00041F"><img src="{AVA[a]}" alt="" style="width:26px;height:64px;object-fit:cover;object-position:50% 0"></span>' for a in ["Delmira", "Rosh", "Ilia"][:want])
    return (f'<div class="abs rise" style="right:72px;top:{top}px;display:flex;align-items:center;gap:20px;animation-delay:1.1s">'
            f'<div style="display:flex;align-items:center;gap:12px;margin-right:8px"><span style="display:flex;padding-left:6px">{faces}</span>'
            f'<span style="font-size:16px;color:#B9C0EE">{want} of {n} want a rematch</span></div>'
            '<button class="btn def" type="button"><span class="kc">Y</span>Main menu</button>'
            '<button class="btn commit" type="button" style="width:300px"><span class="kc">A</span>Play again</button></div>')


def hull(p, left, top, w, delay=0.0):
    return (f'<div class="abs rise" style="left:{left}px;top:{top}px;width:{w}px;--g:{GLOW[p["dom"]]};animation-delay:{delay:.2f}s">'
            f'<div class="turn" style="animation-delay:-{delay * 3:.1f}s"><img class="hull" src="{HULL[p["hull"]]}" alt="{e(p["hull"])}"></div></div>')


def pool(p, cx, top, w, h=56, op=.55):
    return f'<div class="abs pool" style="left:{cx - w // 2}px;top:{top}px;width:{w}px;height:{h}px;--g:{GLOW[p["dom"]]};opacity:{op}"></div>'


def avatar(p, left, bottom_y, h, delay=0.0, op=1.0):
    return (f'<div class="abs rise" style="left:{left}px;top:{bottom_y - h}px;height:{h}px;animation-delay:{delay:.2f}s;opacity:{op}">'
            f'<img class="ava" src="{AVA[p["ava"]]}" alt="{e(p["ava"])}" style="animation-delay:-{delay * 4:.1f}s"></div>')


def bust(p, size, ring=True):
    edge = DOM[p["dom"]] if ring else "#434C89"
    return (f'<span class="oct" style="display:block;flex:none;width:{size}px;height:{size}px;padding:2px;background:{edge}">'
            f'<span class="oct" style="display:block;width:{size}px;height:{size}px;overflow:hidden;background:#0E1233">'
            f'<img src="{AVA[p["ava"]]}" alt="" style="width:{size}px;height:{int(size * 2.4)}px;object-fit:cover;object-position:50% 0;display:block" class="nod"></span></span>')


def you_tag(p):
    return '<span class="lab" style="margin-left:10px;color:#E6E9FF;box-shadow:inset 0 0 0 1px #E6E9FF;padding:2px 6px;font-size:11px">You</span>' if p.get("you") else ""


def board(name, title, body, logic=STATIC, h=1080):
    path = os.path.join(OUT, f"{P}{name}.dc.html")
    with open(path, "w") as f:
        f.write(HEAD.format(title=e(title), css=CSS, h=h) + body + "\n" + TAIL.format(h=h, logic=logic))


# ---------------------------------------------------------------- A: Podium stage
def plinth(p, cx, top, w, bottom=920, big=False, dim=False, delay=0.0):
    col = DOM[p["dom"]]
    rim = col if not dim else "#434C89"
    face = ("linear-gradient(180deg,rgba(14,18,51,.96) 0%,rgba(0,4,31,.92) 100%)")
    fs = 48 if big else 36
    return (f'<div class="abs rise" style="left:{cx - w // 2}px;top:{top}px;width:{w}px;height:{bottom - top}px;animation-delay:{delay:.2f}s">'
            f'<div class="abs" style="inset:0;clip-path:polygon(5% 0,95% 0,100% 100%,0 100%);background:{face}"></div>'
            f'<div class="abs" style="left:5%;right:5%;top:0;height:3px;background:{rim}"></div>'
            f'<div class="abs" style="left:0;right:0;top:22px;text-align:center">'
            f'<div class="lab" style="color:{col};font-size:15px">{ORD[p["rank"]]}</div>'
            f'<div style="font-size:{28 if big else 24}px;margin-top:8px">{e(p["name"])}{you_tag(p)}</div>'
            f'<div class="num" style="font-size:{fs}px;margin-top:10px;line-height:1">{e(p["score"])}</div>'
            f'<div class="num" style="font-size:16px;color:#8D95C8;margin-top:10px">{e(p["sub"])}</div></div></div>')


def podium_slot(p, cx, top, w, ava_h, hull_w, big=False, dim=False, delay=0.0):
    s = pool(p, cx, top - 34, int(w * 1.05), 70, .6 if not dim else .35)
    s += avatar(p, cx - w // 2 + 4, top + 10, ava_h, delay, .92 if dim else 1)
    s += hull(p, cx + w // 2 - hull_w - 2, top - int(ava_h * .62), hull_w, delay + .15)
    s += plinth(p, cx, top, w, big=big, dim=dim, delay=delay)
    return s


def option_a():
    a = ARCADE
    body = backdrop("Skim Race") + header("Arcade", "Skim Race", "Kestrel wins", "Jade") + stats_inline(ARCADE_STATS)
    body += podium_slot(a[1], 560, 700, 360, 330, 210, delay=.25)
    body += podium_slot(a[2], 1360, 730, 360, 320, 210, delay=.4)
    body += podium_slot(a[0], 960, 640, 400, 390, 240, big=True, delay=.1)
    f = a[3]
    body += (f'<div class="abs rise sl panel" style="left:72px;top:964px;width:640px;height:68px;animation-delay:.7s"></div>'
             f'<div class="abs rise" style="left:96px;top:972px;width:600px;height:52px;display:flex;align-items:center;gap:18px;animation-delay:.7s">'
             f'<span class="num" style="font-size:24px;color:#747BAD;width:22px">4</span>{bust(f, 46)}'
             f'<span style="font-size:22px;width:120px">{e(f["name"])}</span><span class="lab" style="color:{DOM[f["dom"]]};width:60px">{f["dom"]}</span>'
             f'<span class="num" style="font-size:16px;color:#8D95C8;width:120px">{e(f["sub"])}</span>'
             f'<span class="num" style="font-size:24px;margin-left:auto">{e(f["score"])}</span></div>')
    body += buttons(4)
    board("AArcade", f"Rev {REV} A Arcade - Podium stage: the top three on plinths, hulls turning above them, pilots beside (recommended)", body)

    r = {p["rank"]: p for p in ARENA}
    body = backdrop("Regatta") + header("Arena", "Regatta", "Jade wins", "Jade") + stats_inline(ARENA_STATS)
    # team titles
    for x, dom, line in [(110, "Jade", "Won · 1st, 3rd, 5th"), (990, "Ruby", "2nd, 4th, 6th")]:
        body += (f'<div class="abs rise" style="left:{x}px;top:236px;width:820px;display:flex;align-items:center;gap:14px;animation-delay:.2s">'
                 f'<span style="width:12px;height:12px;background:{DOM[dom]}"></span><span style="font-size:26px">{dom}</span>'
                 f'<span class="num" style="font-size:18px;color:#B9C0EE">{line}</span>'
                 f'<span style="flex:1;height:1px;background:linear-gradient(90deg,{DOM[dom]},rgba(0,0,0,0))"></span></div>')
    body += '<div class="abs" style="left:959px;top:236px;width:1px;height:690px;background:linear-gradient(180deg,rgba(67,76,137,0),#434C89 30%,#434C89 80%,rgba(67,76,137,0))"></div>'
    for cx, p, top, big, d in [(240, r[3], 730, False, .3), (820, r[5], 760, False, .45), (530, r[1], 680, True, .1),
                                (1100, r[4], 730, False, .35), (1680, r[6], 760, False, .5), (1390, r[2], 680, True, .15)]:
        dim = p["dom"] == "Ruby"
        body += podium_slot(p, cx, top, 270, 330 if big else 290, 170, big=False, dim=dim, delay=d)
    body += buttons(6, 3)
    board("AArena", f"Rev {REV} A Arena - Podium stage: each team on its own three steps, best finisher in the middle (recommended)", body)


# ---------------------------------------------------------------- B: Spotlight
def ladder_row(p, left, top, w, h, small_hull=130, delay=0.0, lead=False):
    col = DOM[p["dom"]]
    edge = "#E6E9FF" if lead else "#434C89"
    bs = h - 34
    return (f'<div class="abs rise" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;animation-delay:{delay:.2f}s">'
            f'<div class="abs sl" style="inset:0;background:{edge};padding:1px;box-sizing:border-box"><div class="sl" style="width:100%;height:100%;background:rgba(0,4,31,.9)"></div></div>'
            f'<div class="abs" style="left:0;top:14px;width:4px;height:{h - 28}px;background:{col}"></div>'
            f'<div class="abs num" style="left:24px;top:0;height:{h}px;display:flex;align-items:center;font-size:30px;color:{"#E6E9FF" if lead else "#747BAD"}">{p["rank"]}</div>'
            f'<div class="abs" style="left:66px;top:15px">{bust(p, bs)}</div>'
            f'<div class="abs" style="left:{86 + bs}px;top:{h // 2 - 30}px"><div style="font-size:24px">{e(p["name"])}{you_tag(p)}</div>'
            f'<div style="margin-top:6px;display:flex;gap:14px"><span class="lab" style="color:{col}">{p["dom"]}</span><span class="lab">{e(p["hull"])}</span></div></div>'
            f'<div class="abs" style="left:{w - 190 - small_hull}px;top:{h // 2 - small_hull * 0.32:.0f}px;width:{small_hull}px;--g:{GLOW[p["dom"]]}"><div class="turn" style="animation-delay:-{delay * 6:.1f}s"><img class="hull" src="{HULL[p["hull"]]}" alt=""></div></div>'
            f'<div class="abs" style="right:28px;top:{h // 2 - 28}px;text-align:right"><div class="num" style="font-size:30px">{e(p["score"])}</div>'
            f'<div class="num" style="font-size:14px;color:#8D95C8;margin-top:4px">{e(p["sub"])}</div></div></div>')


def option_b():
    a = ARCADE
    w = a[0]
    body = backdrop("Skim Race") + header("Arcade", "Skim Race", "Kestrel wins", "Jade")
    body += '<div class="abs" style="left:0;top:0;width:1120px;height:1080px;background:radial-gradient(ellipse 50% 55% at 42% 58%,rgba(0,212,255,.16),rgba(0,212,255,0) 70%)"></div>'
    body += pool(w, 560, 880, 820, 120, .55)
    body += avatar(w, 110, 960, 760, .05)
    body += hull(w, 430, 560, 520, .2)
    body += (f'<div class="abs rise" style="left:560px;top:206px;animation-delay:.35s"><div class="lab">Time</div>'
             f'<div class="num" style="font-size:104px;line-height:1;margin-top:8px">{w["score"]}</div>'
             f'<div class="num" style="font-size:24px;color:#B9C0EE;margin-top:14px">{w["sub"]} · {w["hull"]} · <span style="color:{DOM["Jade"]}">Jade</span></div></div>')
    body += '<div class="lab abs" style="left:1150px;top:196px">Results</div>'
    for i, p in enumerate(a):
        body += ladder_row(p, 1150, 228 + i * 164, 698, 148, 140, .3 + i * .12, lead=(i == 0))
    body += stats_row(ARCADE_STATS, 1150, 898) + buttons(4)
    board("BArcade", f"Rev {REV} B Arcade - Spotlight: the winner as the hero, every pilot as a ladder card with a turning hull", body)

    r = {p["rank"]: p for p in ARENA}
    body = backdrop("Regatta") + header("Arena", "Regatta", "Jade wins", "Jade", "Won · 1st, 3rd, 5th")
    body += '<div class="abs" style="left:0;top:0;width:1120px;height:1080px;background:radial-gradient(ellipse 50% 55% at 45% 60%,rgba(0,212,255,.16),rgba(0,212,255,0) 70%)"></div>'
    body += pool(r[1], 540, 880, 960, 130, .5)
    body += avatar(r[3], 110, 930, 600, .15, .95)
    body += avatar(r[5], 690, 930, 600, .25, .95)
    body += avatar(r[1], 380, 960, 700, .05)
    body += hull(r[3], 90, 730, 260, .35) + hull(r[5], 730, 730, 260, .45) + hull(r[1], 390, 790, 320, .3)
    body += '<div class="lab abs" style="left:1150px;top:196px">Results</div>'
    for i in range(6):
        body += ladder_row(ARENA[i], 1150, 228 + i * 110, 698, 98, 110, .3 + i * .08, lead=(i == 0))
    body += stats_row(ARENA_STATS, 1150, 906) + buttons(6, 3)
    board("BArena", f"Rev {REV} B Arena - Spotlight: the winning team's photo with their hulls in formation, every place beside it", body)


# ---------------------------------------------------------------- C: Trail lanes
def lane(p, top, h, x_end, bust_size, delay, track_l=430, track_r=1640, big=True):
    col = DOM[p["dom"]]
    mid = top + h // 2
    hw = 190 if big else 130
    s = (f'<div class="abs" style="left:72px;top:{top}px;width:1776px;height:{h}px;background:linear-gradient(90deg,rgba(0,4,31,.85),rgba(0,4,31,.35));box-shadow:inset 0 -1px 0 #222645"></div>'
         f'<div class="abs" style="left:72px;top:{top + 12}px;width:4px;height:{h - 24}px;background:{col}"></div>'
         f'<div class="abs num" style="left:96px;top:{mid - 20}px;font-size:32px;width:36px;color:{"#E6E9FF" if p["rank"] == 1 else "#747BAD"}">{p["rank"]}</div>'
         f'<div class="abs" style="left:140px;top:{mid - bust_size // 2 - 2}px">{bust(p, bust_size)}</div>'
         f'<div class="abs" style="left:{156 + bust_size}px;top:{mid - 26}px"><div style="font-size:{24 if big else 21}px">{e(p["name"])}{you_tag(p)}</div>'
         f'<div style="margin-top:6px;display:flex;gap:12px"><span class="lab" style="color:{col}">{p["dom"]}</span><span class="lab">{e(p["hull"])}</span></div></div>'
         f'<div class="abs" style="left:{track_l}px;top:{mid}px;width:{track_r - track_l}px;height:1px;background:#262E66"></div>'
         f'<div class="abs grow" style="left:{track_l}px;top:{mid - 2}px;width:{x_end - track_l}px;height:4px;background:linear-gradient(90deg,rgba(0,0,0,0),{col});box-shadow:0 0 12px {GLOW[p["dom"]]};animation-delay:{delay:.2f}s"></div>'
         f'<div class="abs fly" style="left:{x_end - hw // 2}px;top:{mid - int(hw * .36)}px;width:{hw}px;--g:{GLOW[p["dom"]]};animation-delay:{delay:.2f}s"><div class="turn" style="animation-delay:-{delay * 5:.1f}s"><img class="hull" src="{HULL[p["hull"]]}" alt="{e(p["hull"])}"></div></div>'
         f'<div class="abs" style="right:96px;top:{mid - (28 if big else 22)}px;text-align:right"><div class="num" style="font-size:{32 if big else 26}px">{e(p["score"])}</div>'
         f'<div class="num" style="font-size:14px;color:#8D95C8;margin-top:4px">{e(p["gap"] or p["sub"])}</div></div>')
    return s


def finish(top, bottom, x=1640):
    return (f'<div class="abs" style="left:{x}px;top:{top}px;width:2px;height:{bottom - top}px;background:repeating-linear-gradient(180deg,#E6E9FF 0 10px,rgba(0,0,0,0) 10px 20px);opacity:.5"></div>'
            f'<div class="lab abs" style="left:{x - 40}px;top:{top - 26}px;width:84px;text-align:center">Finish</div>')


def option_c():
    a = ARCADE
    body = backdrop("Skim Race") + header("Arcade", "Skim Race", "Kestrel wins", "Jade") + stats_inline(ARCADE_STATS)
    xs = [1560, 1390, 1250, 1050]
    body += finish(214, 930)
    for i, p in enumerate(a):
        body += lane(p, 240 + i * 172, 160, xs[i], 104, .2 + i * .18)
    body += buttons(4)
    board("CArcade", f"Rev {REV} C Arcade - Trail lanes: each pilot's hull parked along its own trail, the farthest the fastest", body)

    body = backdrop("Regatta") + header("Arena", "Regatta", "Jade wins", "Jade", "Won · 1st, 3rd, 5th")
    body += stats_inline(ARENA_STATS)
    xs = [1560, 1470, 1400, 1300, 1120, 960]
    body += finish(214, 920)
    for i, p in enumerate(ARENA):
        body += lane(p, 240 + i * 112, 102, xs[i], 70, .2 + i * .12, big=False)
    body += buttons(6, 3)
    board("CArena", f"Rev {REV} C Arena - Trail lanes: six trails in the team's colour, place by place", body)


# ---------------------------------------------------------------- D: Pilot cards (interactive)
CARD_HTML = """<sc-for list="{{cards}}" as="c" hint-placeholder-count="4"><div class="abs rise" style="left:{{c.x}};top:{{c.y}};width:{{c.w}};height:{{c.h}};animation-delay:{{c.delay}};z-index:{{c.z}}"><div class="abs" style="inset:0;transform:{{c.tf}}">
<button class="pick abs" type="button" onClick="{{c.press}}" aria-label="{{c.name}}" style="inset:0;z-index:3"></button>
<div class="abs sl" style="inset:0;background:{{c.edge}};padding:1px;box-sizing:border-box;pointer-events:none"><div class="sl" style="width:100%;height:100%;background:{{c.fill}}"></div></div>
<sc-if value="{{c.front}}" hint-placeholder-val="{{ true }}"><div class="abs" style="inset:0;pointer-events:none">
<div class="abs" style="left:18px;top:16px;display:flex;align-items:center;gap:10px"><span class="lab" style="font-size:15px;color:{{c.col}}">{{c.place}}</span><span class="lab">{{c.dom}}</span></div>
<div class="abs pool" style="left:8%;width:84%;bottom:{{c.poolB}};height:70px;--g:{{c.glow}};opacity:.6"></div>
<div class="abs" style="left:0;right:0;bottom:{{c.avaB}};height:{{c.avaH}};display:flex;justify-content:center"><img class="ava" src="{{c.ava}}" alt="{{c.avaName}}" style="animation-delay:{{c.adelay}}"></div>
<div class="abs" style="right:6px;bottom:{{c.hullB}};width:{{c.hullW}};--g:{{c.glow}}"><div class="turn" style="animation-delay:{{c.adelay}}"><img class="hull" src="{{c.hull}}" alt="{{c.hullName}}"></div></div>
<div class="abs" style="left:0;right:0;bottom:0;height:128px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.95) 40%)"></div>
<div class="abs" style="left:20px;right:20px;bottom:18px"><div style="font-size:{{c.nameFs}}">{{c.name}}</div><div class="num" style="font-size:{{c.scoreFs}};line-height:1;margin-top:6px">{{c.score}}</div><div class="num" style="font-size:14px;color:#8D95C8;margin-top:6px">{{c.sub}}</div></div>
</div></sc-if>
<sc-if value="{{c.back}}" hint-placeholder-val="{{ true }}"><div class="abs flip" style="inset:0;pointer-events:none">
<div class="abs" style="left:22px;top:20px;display:flex;align-items:center;gap:10px"><span class="lab" style="font-size:15px;color:{{c.col}}">{{c.place}}</span><span class="lab">{{c.dom}}</span></div>
<div class="abs" style="left:22px;top:56px;font-size:28px">{{c.name}}</div>
<div class="abs" style="left:22px;top:100px;width:{{c.innerW}};--g:{{c.glow}}"><div class="turn"><img class="hull" src="{{c.hull}}" alt=""></div></div>
<div class="abs" style="left:22px;right:22px;bottom:96px">
<div style="display:flex;justify-content:space-between;align-items:baseline;padding:12px 0;box-shadow:inset 0 -1px 0 #262E66"><span class="lab">{{c.s1l}}</span><span class="num" style="font-size:24px">{{c.s1v}}</span></div>
<div style="display:flex;justify-content:space-between;align-items:baseline;padding:12px 0;box-shadow:inset 0 -1px 0 #262E66"><span class="lab">{{c.s2l}}</span><span class="num" style="font-size:24px">{{c.s2v}}</span></div>
<div style="display:flex;justify-content:space-between;align-items:baseline;padding:12px 0;box-shadow:inset 0 -1px 0 #262E66"><span class="lab">{{c.s3l}}</span><span class="num" style="font-size:24px">{{c.s3v}}</span></div>
</div>
<div class="abs" style="left:22px;right:22px;bottom:24px;display:flex;justify-content:space-between;align-items:baseline"><span class="lab">{{c.hullName}}</span><span class="num" style="font-size:30px">{{c.score}}</span></div>
</div></sc-if>
</div></div></sc-for>"""

LOGIC_D = """const D = %s;

class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.state = { flip: -1 };
  }
  turn(i) { this.setState({ flip: this.state.flip === i ? -1 : i }); }
  renderVals() {
    const f = this.state.flip;
    return {
      cards: D.cards.map((c, i) => Object.assign({}, c, { front: f !== i, back: f === i, press: () => this.turn(i) }))
    };
  }
}"""


def card(p, x, y, w, h, rot, z, delay, big=False):
    col = DOM[p["dom"]]
    tint = "rgba(0,212,255,.16)" if p["dom"] == "Jade" else "rgba(166,0,255,.16)"
    return {
        "x": f"{x}px", "y": f"{y}px", "w": f"{w}px", "h": f"{h}px", "z": str(z),
        "tf": f"perspective(1400px) rotateY({rot}deg)", "delay": f"{delay:.2f}s", "adelay": f"-{delay * 5:.1f}s",
        "edge": "#E6E9FF" if big else ("#434C89" if p["dom"] == "Ruby" else "#2E5F8F"),
        "fill": f"linear-gradient(180deg,{tint} 0%,rgba(0,4,31,0) 60%),linear-gradient(180deg,#0B0F2E,#00041F 60%,#00010A)",
        "col": col, "glow": GLOW[p["dom"]], "place": ORD[p["rank"]], "dom": p["dom"], "name": p["name"],
        "ava": AVA[p["ava"]], "avaName": p["ava"], "hull": HULL[p["hull"]], "hullName": p["hull"],
        "avaH": f"{int(h * .62)}px", "avaB": "128px", "poolB": "112px",
        "hullW": f"{int(w * .52)}px", "hullB": "150px", "innerW": f"{w - 44}px",
        "nameFs": "28px" if big else "22px", "scoreFs": "46px" if big else "34px",
        "score": p["score"], "sub": p["sub"],
        "s1l": p["st"][0][0], "s1v": p["st"][0][1], "s2l": p["st"][1][0], "s2v": p["st"][1][1],
        "s3l": p["st"][2][0], "s3v": p["st"][2][1],
    }


def option_d():
    a = ARCADE
    cards = [card(a[1], 170, 260, 340, 600, 8, 1, .25), card(a[0], 560, 210, 400, 680, 0, 2, .1, big=True),
             card(a[2], 1010, 260, 340, 600, -4, 1, .4), card(a[3], 1400, 280, 330, 580, -9, 1, .55)]
    body = backdrop("Skim Race") + header("Arcade", "Skim Race", "Kestrel wins", "Jade") + stats_inline(ARCADE_STATS)
    body += CARD_HTML
    body += '<div class="abs" style="left:72px;top:984px;font-size:16px;color:#747BAD">Press a card to turn it over</div>' + buttons(4)
    board("DArcade", f"Rev {REV} D Arcade - Pilot cards: one tall card per pilot, the winner forward; press a card to turn it over - interactive",
          body, LOGIC_D % json.dumps({"cards": cards}, ensure_ascii=False))

    r = {p["rank"]: p for p in ARENA}
    cards = [card(r[3], 92, 300, 270, 560, 10, 1, .3), card(r[1], 362, 260, 300, 630, 0, 2, .1, big=True), card(r[5], 662, 300, 270, 560, -10, 1, .45),
             card(r[4], 988, 300, 270, 560, 10, 1, .35), card(r[2], 1258, 270, 290, 610, 0, 2, .2), card(r[6], 1548, 300, 270, 560, -10, 1, .5)]
    body = backdrop("Regatta") + header("Arena", "Regatta", "Jade wins", "Jade") + stats_inline(ARENA_STATS)
    for x, dom, line in [(92, "Jade", "Won · 1st, 3rd, 5th"), (988, "Ruby", "2nd, 4th, 6th")]:
        body += (f'<div class="abs rise" style="left:{x}px;top:204px;width:840px;display:flex;align-items:center;gap:14px;animation-delay:.2s">'
                 f'<span style="width:12px;height:12px;background:{DOM[dom]}"></span><span style="font-size:24px">{dom}</span>'
                 f'<span class="num" style="font-size:17px;color:#B9C0EE">{line}</span>'
                 f'<span style="flex:1;height:1px;background:linear-gradient(90deg,{DOM[dom]},rgba(0,0,0,0))"></span></div>')
    body += CARD_HTML.replace('hint-placeholder-count="4"', 'hint-placeholder-count="6"')
    body += '<div class="abs" style="left:72px;top:984px;font-size:16px;color:#747BAD">Press a card to turn it over</div>' + buttons(6, 3)
    board("DArena", f"Rev {REV} D Arena - Pilot cards: two fans of three, the team's best finisher forward - interactive",
          body, LOGIC_D % json.dumps({"cards": cards}, ensure_ascii=False))


# ---------------------------------------------------------------- Notes
def notes():
    rows = [
        ("A Podium stage (recommended)", "The top three stand on plinths, best in the middle and highest; each pilot stands beside a hull that turns slowly over a pool of its domain's colour. Fourth and below are one slim row. Arena: each team gets its own three steps, the losing team's rims go grey."),
        ("B Spotlight", "The winner (or the winning team) takes the left half: the pilot life size, the hull large in front, the score at 104 px. Every pilot is a ladder card on the right with a small turning hull. Closest to the built ladder, so the cheapest to build."),
        ("C Trail lanes", "Each pilot's hull is parked along its own trail; the farther it flew, the better the place. The trail grows in, the hull flies in along it, then idles. Reads the gap at a glance. Arena: six lanes, trails in the team colour."),
        ("D Pilot cards", "One tall card per pilot, standing in a gentle fan, the winner forward. Press a card to turn it over for that pilot's own match (count, best lap, hull). Arena: two fans of three under each team's line."),
    ]
    body = ('<div class="abs" style="inset:0;background:linear-gradient(180deg,#0A1040,#00041F)"></div>'
            f'<div class="lab abs" style="left:72px;top:56px">Rev {REV} · notes</div>'
            '<div class="abs" style="left:72px;top:82px;font-size:44px">Scoreboards as a showcase</div>'
            '<div class="abs" style="left:72px;top:146px;width:1700px;font-size:18px;line-height:1.5;color:#B9C0EE">Asked: "No more the tabular form, lets do a proper showcase format where we show the vessels in 3d with avatar animated and the scores show." Every option keeps what the built ladder shows (section 49, Rev 159): rank, pilot, name, domain, the pilot\'s own count, the score in full (no k), the team line, the match stats, Play again in Ruby and the rematch count. No currency anywhere.</div>')
    y = 260
    for t, d in rows:
        body += (f'<div class="abs" style="left:72px;top:{y}px;width:360px;font-size:24px">{e(t)}</div>'
                 f'<div class="abs" style="left:460px;top:{y + 2}px;width:1380px;font-size:17px;line-height:1.5;color:#B9C0EE">{e(d)}</div>')
        y += 104
    extra = [
        "Why A: it reads in one second from across the room, every pilot and hull is seen at size, and it fits both two and six pilots without a scroll.",
        "In the game: the hull is the vessel prefab on a small stage camera (one RenderTexture), the pilot is the avatar's idle loop; everything moves once on arrival, then only the hull's slow turn and the pilot's breathing.",
        "Buttons: Main menu moves from B to Y, so a quick B press after the match no longer throws a player out (Shombith's note on the Maelstrom end screen). Play again stays on A.",
    ]
    for line in extra:
        body += f'<div class="abs" style="left:72px;top:{y}px;width:1776px;font-size:17px;line-height:1.5;color:#E6E9FF">{e(line)}</div>'
        y += 56
    board("Notes", f"Rev {REV} - notes: what each option shows, what it keeps from the built ladder, the recommendation", body, h=900)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    option_a(); option_b(); option_c(); option_d(); notes()
    print("wrote", sorted(f for f in os.listdir(OUT) if f.startswith(P)))
