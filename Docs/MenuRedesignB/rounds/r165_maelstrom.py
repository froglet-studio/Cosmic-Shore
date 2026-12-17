#!/usr/bin/env python3
"""Rev 165 - Maelstrom: the menu window with something to watch (three ways) and the in-game hub briefing the next
game - its description, the vessel that is coming, its element as petals - with no timer (three ways).
Usage: python3 r165_maelstrom.py <root> [REV]; writes R<REV>*.dc.html into <root>/project.
The short lines under each game are drafts written for the boards: the game has no short description field on
bleeding-edge yet (SO_Game.ShortDescription is on the unmerged PR 2356)."""
import pathlib, sys

ROOT = pathlib.Path(sys.argv[1]) / "project"
REV = sys.argv[2] if len(sys.argv) > 2 else "165"
B = "/_blob/"
SEA = B + "ff044b93110ad560f6cbc6c65fb5a63c"
FACES = [B + x for x in ("007219ab8d278783aacbaa4a1f8091cd", "04071fca45eeace7799b543acf6a5739", "7ccb4ec2e43d983f0e69748c33c433cd")]
HULL = dict(Serpent=B + "5a081b7074ac982e143c2d886799bffe", Squirrel=B + "b8868314fc70bd5a6e3398c18f7c99b9",
            Sparrow=B + "7d07a20dbdea69a1bd511cd86b115c49")
FLOWER = dict(Time=B + "11a4574f367151766e63f127ca8d08ca", Mass=B + "e6f637e18578266c07c6623b8afaae58",
              Charge=B + "4a872ad85d97d439b5d7d2c7bdec7b2c")
# name, hull, element, short line (draft), how it is won, card art
GAMES = [
    ("Hedgerow", "Serpent", "Mass", "Grow walls that eat the hedges and turn their bricks your colour.", "Most bricks when time runs out", B + "28cf5bd4248f6490eb566076c6421ba8"),
    ("Skim Race", "Squirrel", "Time", "Skim trails for speed and find the fastest line to the crystals.", "Lowest time", B + "9848eacefb549b6f2e425c373d6f0a79"),
    ("Dog Fight", "Sparrow", "Charge", "Guns score one, rockets score fifty, and the Boneyard hides you.", "First domain to the target", B + "453c644e68d8bca90284bffd0acc02ab"),
    ("Joust", "Squirrel", "Charge", "Meet a rival head on and be the one still flying.", "Most hits", B + "1ad93954a8f257cb0f1fbf55a140ed96"),
    ("Breakwater", "Sparrow", "Time", "Fourteen walls: blow a door, saw one open or thread the eye.", "Lowest time", B + "b09f6950126434d9fb0bf0e97c4a1245"),
    ("Longshot", "Serpent", "Mass", "One sniper round every twelve seconds. Line up a whole lance.", "Most prisms broken", B + "96e828f8d630c3f20db453f300067c09"),
]
NEXT = GAMES[1]
JADE, RUBY, GOLD = "#00D4FF", "#A600FF", "#FFAE00"

HELMET = """<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">
<link href="https://fonts.googleapis.com/css2?family=Aldrich&amp;family=Chakra+Petch:wght@500;600;700&amp;display=swap" rel="stylesheet">
<style>
body{margin:0;background:#00010A}
.abs{position:absolute}
.lab{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#747BAD}
.lab.w{color:#E6E9FF}
.h1{font-size:52px;line-height:1;color:#E6E9FF}
.h2{font-size:30px;line-height:1.1;color:#E6E9FF}
.bd{font-size:17px;line-height:1.45;color:#B9C0EE}
.sm{font-size:14px;line-height:1.4;color:#8D95C8}
.num{font-variant-numeric:tabular-nums}
.sl{clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,14px 100%,0 calc(100% - 14px))}
.panel{background:rgba(0,4,31,.86);box-shadow:inset 0 0 0 1px #434C89}
.pic{overflow:hidden;background:#00010A;box-shadow:inset 0 0 0 1px #434C89}
.pic img{width:100%;height:100%;object-fit:cover;display:block}
.shade{background:linear-gradient(180deg,rgba(0,1,10,0) 40%,rgba(0,1,10,.92) 100%)}
.chip{display:inline-flex;align-items:center;gap:8px;height:34px;padding:0 14px;border-radius:17px;box-shadow:inset 0 0 0 1px #434C89;background:rgba(0,1,10,.5);font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#B9C0EE;box-sizing:border-box}
.chip.on{box-shadow:inset 0 0 0 1px #00D4FF;background:rgba(0,212,255,.18);color:#E6E9FF}
.btn{display:flex;align-items:center;justify-content:center;gap:12px;border:0;cursor:pointer;font-family:'Chakra Petch',sans-serif;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:#fff}
.commit{background:#A600FF;font-size:24px}
.key{display:inline-flex;align-items:center;justify-content:center;min-width:26px;height:24px;padding:0 4px;box-shadow:inset 0 0 0 1px currentColor;font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:13px;letter-spacing:.04em;box-sizing:border-box}
.ghost{background:rgba(0,1,10,.6);box-shadow:inset 0 0 0 1px #747BAD;font-size:14px;color:#E6E9FF}
.oct{clip-path:polygon(30% 0,70% 0,100% 30%,100% 70%,70% 100%,30% 100%,0 70%,0 30%)}
.row{display:flex;align-items:center}
.rule{height:1px;background:#262E66}
.dot{width:10px;height:10px;border-radius:50%;flex:none}
.hull{object-fit:contain;filter:drop-shadow(0 0 10px rgba(0,212,255,.25))}
.live{display:inline-flex;align-items:center;gap:8px}
.live i{width:8px;height:8px;border-radius:50%;background:#00D4FF;display:block}
@keyframes reel{0%,14%{opacity:1}17%,97%{opacity:0}100%{opacity:1}}
.reel>img{position:absolute;inset:0;opacity:0;animation:reel 24s linear infinite}
@keyframes seg{0%{width:0}16.6%,100%{width:100%}}
.seg{flex:1;height:3px;background:#262E66;overflow:hidden}
.seg b{display:block;height:100%;width:0;background:#E6E9FF;animation:seg 24s linear infinite}
@keyframes cap{0%,14%{opacity:1}17%,97%{opacity:0}100%{opacity:1}}
.cap{position:absolute;left:28px;right:28px;bottom:46px;opacity:0;animation:cap 24s linear infinite}
button:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
</style>
</helmet>"""


def doc(title, body, h=1080):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
{HELMET}
<div style="width: 1920px; height: {h}px; box-sizing: border-box; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; font-family: 'Aldrich', 'Chakra Petch', sans-serif">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1920,"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
"""


def at(x, y, w=None, h=None, extra=""):
    s = f"left:{x}px;top:{y}px;"
    if w is not None: s += f"width:{w}px;"
    if h is not None: s += f"height:{h}px;"
    return s + extra


def vessel_line(g, size=56, big=False):
    """The vessel that is coming and the game's element as the HUD's flower of petals."""
    cls = "h2" if big else "bd"
    return (f'<div class="row" style="gap:14px"><img class="hull" src="{HULL[g[1]]}" alt="" style="width:{size}px;height:{size}px">'
            f'<div><div class="lab">You fly</div><div class="{cls}" style="color:#E6E9FF">{g[1]}</div></div>'
            f'<div style="width:1px;height:{size - 12}px;background:#262E66;margin:0 6px"></div>'
            f'<img src="{FLOWER[g[2]]}" alt="" style="width:{size - 10}px;height:{size - 10}px">'
            f'<div><div class="lab">Element</div><div class="{cls}" style="color:#E6E9FF">{g[2]}</div></div></div>')


# ------------------------------------------------------------------ the menu window (app shell)
NAV = "".join(f'<span class="lab{" w" if n == "HOME" else ""}" style="font-size:17px;letter-spacing:.16em">{n}</span>'
              for n in ("CODEX", "HANGAR", "HOME", "ARK", "PORT"))


def menu_frame(left):
    chips = "".join(f'<span class="chip{" on" if on else ""}">{n} <span class="num" style="opacity:.7">{c}</span></span>'
                    for n, c, on in (("All", 85, True), ("Time", 23, False), ("Mass-Space", 36, False), ("Charge", 22, False)))
    inten = "".join(f'<div style="width:52px;text-align:center"><div class="num" style="font-size:22px;color:{"#E6E9FF" if on else "#747BAD"}">{i}</div>'
                    f'<div style="height:3px;margin-top:6px;background:{"#E6E9FF" if on else "#262E66"}"></div></div>'
                    for i, on in ((1, True), (2, False), (3, False), (4, False)))
    return f"""
<img src="{SEA}" alt="" class="abs" style="left:0;top:0;width:1920px;height:1080px;object-fit:cover;opacity:.55">
<div class="abs row" style="left:0;top:0;width:1920px;height:84px;background:rgba(0,1,10,.7);justify-content:center;gap:64px">{NAV}</div>
<div class="abs lab" style="{at(70, 112)}">Arena</div>
<div class="abs h1" style="{at(70, 134)}">Maelstrom</div>
<div class="abs btn ghost sl" style="{at(1746, 128, 104, 40)}"><span class="key">B</span>Back</div>
{left}
<div class="abs" style="{at(1230, 200, 620, 690)}">
  <div class="abs sl panel" style="inset:0"></div>
  <div class="abs" style="left:32px;top:28px;right:32px">
    <div class="lab">Games</div>
    <div class="row" style="gap:8px;margin-top:12px;flex-wrap:wrap">{chips}</div>
    <div class="row" style="gap:8px;margin-top:8px"><span class="chip" style="width:100%;justify-content:space-between">Test: curated squad <span class="num" style="opacity:.7">21</span></span></div>
    <div class="rule" style="margin:24px 0"></div>
    <div class="row" style="justify-content:space-between"><div class="lab">Intensity</div><div class="sm">deals 6 games</div></div>
    <div class="row" style="gap:10px;margin-top:10px"><span class="key" style="color:#747BAD">LB</span>{inten}<span class="key" style="color:#747BAD">RB</span></div>
    <div class="rule" style="margin:24px 0"></div>
    <div class="lab">Format</div>
    <div class="row" style="justify-content:space-between;margin-top:12px"><span class="bd">Wins the Maelstrom</span><span class="bd" style="color:#E6E9FF">First domain to 6 points</span></div>
    <div class="row" style="justify-content:space-between;margin-top:8px"><span class="bd">Each round</span><span class="bd" style="color:#E6E9FF">A game drawn from the dealt set</span></div>
    <div class="row" style="justify-content:space-between;margin-top:8px"><span class="bd">Pilots</span><span class="bd" style="color:#E6E9FF">3 of 6, AI fill the rest</span></div>
    <div class="rule" style="margin:24px 0"></div>
    <div class="lab">Pilots</div>
    <div class="row" style="gap:18px;margin-top:14px">{"".join(f'<div class="row" style="gap:10px"><img class="oct" src="{f}" alt="" style="width:44px;height:44px;object-fit:cover"><span class="bd" style="color:#E6E9FF">{n}</span></div>' for f, n in zip(FACES, ("Lion", "Redshirt", "medium child")))}</div>
  </div>
</div>
<div class="abs btn commit sl" style="{at(1230, 916, 620, 64)}"><span class="key">A</span>Start</div>
"""


def menu_a():
    imgs = "".join(f'<img src="{g[5]}" alt="" style="animation-delay:{i * 4}s">' for i, g in enumerate(GAMES))
    caps = "".join(f'<div class="cap" style="animation-delay:{i * 4}s"><div class="lab w">Game {i + 1} of 6</div>'
                   f'<div class="h1" style="margin:6px 0 14px">{g[0]}</div>{vessel_line(g, 52)}'
                   f'<div class="bd" style="margin-top:12px;max-width:760px">{g[3]}</div></div>' for i, g in enumerate(GAMES))
    segs = "".join(f'<div class="seg"><b style="animation-delay:{i * 4}s"></b></div>' for i in range(6))
    left = f"""
<div class="abs pic sl reel" style="{at(70, 200, 1100, 620)}">{imgs}
  <div class="abs shade" style="inset:0"></div>
  <div class="abs lab w live" style="right:24px;top:20px"><i></i>Clips from this Maelstrom's games</div>
  {caps}
  <div class="abs row" style="left:28px;right:28px;bottom:22px;gap:6px">{segs}</div>
</div>
<div class="abs h2" style="{at(70, 848)}">A different game every round.</div>
<div class="abs bd" style="{at(70, 890)}">Six games are dealt · win rounds for your domain · first domain to 6 points</div>
"""
    return menu_frame(left)


def poster(g, x, y, w, h, on=False):
    ring = f"box-shadow:inset 0 0 0 2px {JADE}" if on else "box-shadow:inset 0 0 0 1px #434C89"
    return f"""<div class="abs" style="{at(x, y, w, h)}">
  <div class="abs pic sl" style="inset:0"><img src="{g[5]}" alt=""><div class="abs shade" style="inset:0"></div></div>
  <div class="abs sl" style="inset:0;{ring}"></div>
  <img class="abs" src="{FLOWER[g[2]]}" alt="" style="left:12px;top:12px;width:34px;height:34px">
  <img class="abs hull" src="{HULL[g[1]]}" alt="" style="right:10px;top:8px;width:64px;height:64px">
  <div class="abs" style="left:16px;right:16px;bottom:14px">
    <div class="h2" style="font-size:26px">{g[0]}</div>
    <div class="lab" style="margin-top:4px">{g[1]} · {g[2]}</div>
    <div class="sm" style="margin-top:6px;color:#B9C0EE">{g[3]}</div>
  </div>
</div>"""


def menu_b():
    cells = "".join(poster(g, 70 + (i % 3) * 372, 250 + (i // 3) * 296, 356, 280, on=(i == 1)) for i, g in enumerate(GAMES))
    left = f"""
<div class="abs row" style="{at(70, 204, 1100, 34)};justify-content:space-between">
  <div class="row" style="gap:14px"><span class="lab w">This Maelstrom deals</span><span class="sm">6 of 85 games, drawn at random</span></div>
  <div class="btn ghost sl" style="width:180px;height:34px"><span class="key">Y</span>Deal again</div>
</div>
{cells}
<div class="abs h2" style="{at(70, 848)}">A different game every round.</div>
<div class="abs bd" style="{at(70, 890)}">Each card names its vessel and its element · first domain to 6 points</div>
"""
    return menu_frame(left)


def menu_c():
    steps = (("1", "A game is drawn", "Every round plays one of the six dealt games, on its own vessel."),
             ("2", "Win it for your domain", "The round's winner scores for Jade, Ruby or Gold."),
             ("3", "First to 6 points", "The domain that gets there takes the Maelstrom."))
    cols = "".join(f'<div style="flex:1"><div class="num" style="font-size:64px;line-height:1;color:{c}">{n}</div>'
                   f'<div class="h2" style="margin-top:14px">{t}</div><div class="bd" style="margin-top:8px">{d}</div></div>'
                   for (n, t, d), c in zip(steps, (JADE, RUBY, GOLD)))
    tiles = "".join(f"""<div style="flex:1;position:relative;height:150px">
  <div class="abs pic sl" style="inset:0"><img src="{g[5]}" alt=""><div class="abs shade" style="inset:0"></div></div>
  <img class="abs" src="{FLOWER[g[2]]}" alt="" style="left:8px;top:8px;width:26px;height:26px">
  <img class="abs hull" src="{HULL[g[1]]}" alt="" style="right:6px;top:4px;width:44px;height:44px">
  <div class="abs" style="left:10px;right:10px;bottom:8px"><div class="bd" style="color:#E6E9FF;font-size:16px">{g[0]}</div><div class="lab" style="font-size:11px">{g[1]}</div></div>
</div>""" for g in GAMES)
    left = f"""
<div class="abs" style="{at(70, 200, 1100, 620)}">
  <div class="abs sl panel" style="inset:0;background:rgba(0,4,31,.6)"></div>
  <div class="abs lab w" style="left:40px;top:36px">How a Maelstrom plays</div>
  <div class="abs row" style="left:40px;right:40px;top:84px;gap:40px;align-items:flex-start">{cols}</div>
  <div class="abs rule" style="left:40px;right:40px;top:372px"></div>
  <div class="abs row" style="left:40px;right:40px;top:392px;justify-content:space-between">
    <div class="row" style="gap:14px"><span class="lab w">This Maelstrom deals</span><span class="sm">6 of 85 games</span></div>
    <div class="btn ghost sl" style="width:180px;height:34px"><span class="key">Y</span>Deal again</div>
  </div>
  <div class="abs row" style="left:40px;right:40px;top:442px;gap:10px">{tiles}</div>
</div>
<div class="abs h2" style="{at(70, 848)}">A different game every round.</div>
<div class="abs bd" style="{at(70, 890)}">No picture to watch: the rules, then the games you were dealt</div>
"""
    return menu_frame(left)


def menu_b2():
    """Rev 166: B picked. The right column is the Arcade window's card (Rev 164 E: intensity, the lineup large, the
    picked seat's Difficulty and Domain); the Games filter sits over the dealt games; no test set."""
    cells = "".join(poster(g, 70 + (i % 3) * 372, 262 + (i // 3) * 290, 356, 274, on=(i == 1)) for i, g in enumerate(GAMES))
    chips = "".join(f'<span class="chip{" on" if on else ""}">{n} <span class="num" style="opacity:.7">{c}</span></span>'
                    for n, c, on in (("All", 85, True), ("Time", 23, False), ("Mass-Space", 36, False), ("Charge", 22, False)))
    inten = "".join(f'<div style="width:52px;text-align:center"><div class="num" style="font-size:22px;color:{"#E6E9FF" if on else "#747BAD"}">{i}</div>'
                    f'<div style="height:3px;margin-top:6px;background:{"#E6E9FF" if on else "#262E66"}"></div></div>'
                    for i, on in ((1, True), (2, False), (3, False), (4, False)))
    seats = (("Lion", "You · host", JADE, FACES[0], False), ("Redshirt", "Ready", RUBY, FACES[1], False),
             ("AI pilot", "AI · medium", GOLD, None, True))

    def seat(n, s, c, f, on):
        face = (f'<img class="oct" src="{f}" alt="" style="width:92px;height:92px;object-fit:cover;display:block">' if f else
                f'<div class="oct" style="width:92px;height:92px;background:{c if on else "#0B1140"};display:flex;align-items:center;justify-content:center"><span class="h2" style="color:#00041F">AI</span></div>')
        x = '' if f else '<div class="abs" style="right:14px;top:-6px;width:22px;height:22px;border-radius:7px;background:#00041F;box-shadow:inset 0 0 0 1px #747BAD;display:flex;align-items:center;justify-content:center;font-size:13px;color:#B9C0EE">x</div>'
        return (f'<div style="flex:1;text-align:center;position:relative">{x}<div class="oct" style="width:100px;height:100px;margin:0 auto;background:{c};display:flex;align-items:center;justify-content:center">{face}</div>'
                f'<div style="width:110px;height:16px;margin:8px auto 0;border-radius:50%;box-shadow:inset 0 0 0 2px {c}"></div>'
                f'<div class="bd" style="color:#E6E9FF;margin-top:10px;font-size:19px">{n}</div><div class="lab" style="font-size:11px;margin-top:4px">{s}</div></div>')
    lineup = "".join(seat(*s) for s in seats)
    diff = "".join(f'<span style="height:34px;padding:0 14px;display:inline-flex;align-items:center;border-radius:7px;font-family:\'Chakra Petch\',sans-serif;font-weight:600;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:{"#E6E9FF" if on else "#B9C0EE"};{"background:rgba(0,212,255,.2);box-shadow:inset 0 0 0 1px #00D4FF" if on else ""}">{n}</span>'
                   for n, on in (("Easy", False), ("Medium", True), ("Hard", False), ("Legendary", False)))
    doms = "".join(f'<span class="row" style="flex:1;height:46px;padding:0 14px;box-sizing:border-box;border-radius:9px;justify-content:space-between;font-family:\'Chakra Petch\',sans-serif;font-weight:600;font-size:14px;letter-spacing:.08em;text-transform:uppercase;color:#E6E9FF;{"box-shadow:inset 0 0 0 2px " + c + ";background:" + c + "2E" if on else "box-shadow:inset 0 0 0 1px #434C89;background:rgba(0,1,10,.45)"}"><span class="row" style="gap:10px"><span class="dot" style="background:{c};border-radius:3px"></span>{n}</span><span class="num" style="opacity:.7">{k}</span></span>'
                   for n, c, k, on in (("Jade", JADE, 1, False), ("Ruby", RUBY, 1, False), ("Gold", GOLD, 1, True)))
    left = f"""
<div class="abs row" style="{at(70, 204, 1100, 40)};justify-content:space-between">
  <div class="row" style="gap:8px"><span class="lab" style="margin-right:8px">Games</span>{chips}</div>
  <div class="row" style="gap:16px"><span class="sm">deals 6 at random</span><div class="btn ghost sl" style="width:170px;height:34px"><span class="key">Y</span>Deal again</div></div>
</div>
{cells}
<div class="abs h2" style="{at(70, 852)}">A different game every round.</div>
<div class="abs bd" style="{at(70, 894)}">Win rounds for your domain · first domain to 6 points · AI fill the open seats</div>
"""
    frame = menu_frame(left)
    i, j = frame.index(f'<div class="abs" style="{at(1230, 200, 620, 690)}">'), frame.index('<div class="abs btn commit sl"')
    col = f"""<div class="abs" style="{at(1230, 200, 620, 690)}">
  <div class="abs sl panel" style="inset:0"></div>
  <div class="abs" style="left:32px;top:30px;right:32px">
    <div class="row" style="gap:28px"><div class="lab">Intensity</div><div class="row" style="gap:10px"><span class="key" style="color:#747BAD">LB</span>{inten}<span class="key" style="color:#747BAD">RB</span></div></div>
    <div class="rule" style="margin:26px 0 34px"></div>
    <div class="row" style="align-items:flex-start">{lineup}
      <div style="flex:1;text-align:center"><div class="oct" style="width:100px;height:100px;margin:0 auto;box-shadow:inset 0 0 0 2px #434C89;background:rgba(0,1,10,.5);display:flex;align-items:center;justify-content:center;font-size:34px;color:#E6E9FF">+</div>
      <div style="width:110px;height:16px;margin:8px auto 0;border-radius:50%;box-shadow:inset 0 0 0 2px #434C89;opacity:.6"></div>
      <div class="bd" style="color:#E6E9FF;margin-top:10px;font-size:19px">Open</div><div class="lab" style="font-size:11px;margin-top:4px">Add an AI</div></div>
    </div>
    <div class="rule" style="margin:34px 0 24px"></div>
    <div class="row" style="gap:12px"><span class="dot" style="background:{GOLD};border-radius:3px"></span><span class="lab w">Seat 3</span><span class="bd" style="color:#E6E9FF;font-size:19px">AI pilot</span><span class="lab" style="margin-left:auto">AI · medium</span></div>
    <div class="row" style="margin-top:26px"><span class="lab" style="width:104px">Difficulty</span><div class="row" style="padding:3px;border:1px solid #434C89;border-radius:10px;background:rgba(0,1,10,.5)">{diff}</div></div>
    <div class="row" style="margin-top:18px"><span class="lab" style="width:104px">Domain</span><div class="row" style="gap:8px;flex:1">{doms}</div></div>
  </div>
</div>
"""
    return frame[:i] + col + frame[j:]


# ------------------------------------------------------------------ the hub between rounds (in game)
def hub_top():
    return f"""
<img src="{SEA}" alt="" class="abs" style="left:0;top:0;width:1920px;height:1080px;object-fit:cover">
<div class="abs" style="inset:0;background:rgba(0,1,10,.25)"></div>
<div class="abs lab" style="{at(70, 60)}">Maelstrom</div>
<div class="abs h1" style="{at(70, 84)}">Round 2</div>
<div class="abs bd" style="{at(70, 146)}">First domain to 6 points wins</div>
<div class="abs row" style="right:70px;top:66px;gap:10px">
  <span class="chip">Game pool <span style="color:#E6E9FF">6 of 85, intensity 1</span></span>
  <span class="chip">Round 2</span>
  <span class="chip">Leading <span class="dot" style="background:{JADE}"></span><span style="color:#E6E9FF">Jade</span></span>
</div>"""


def ready_seats(gap=28, size=50):
    people = (("Redshirt", RUBY, True), ("medium child", GOLD, True), ("Lion", JADE, False))
    return "".join(f'<div style="text-align:center;width:120px"><div class="oct" style="width:{size + 6}px;height:{size + 6}px;margin:0 auto;background:{c};display:flex;align-items:center;justify-content:center">'
                   f'<img class="oct" src="{f}" alt="" style="width:{size}px;height:{size}px;object-fit:cover;display:block"></div>'
                   f'<div class="sm" style="color:#E6E9FF;margin-top:6px">{n}</div><div class="lab" style="font-size:11px;color:{"#B6F03C" if r else "#747BAD"}">{"Ready" if r else "Not ready"}</div></div>'
                   for f, (n, c, r) in zip(FACES, people))


def ready_button(x, y, w, h=72):
    return (f'<div class="abs btn commit sl" style="{at(x, y, w, h)}"><span class="key">A</span>Ready 2 / 3</div>'
            f'<div class="abs sm" style="{at(x, y + h + 10, w)}">The round starts as soon as every pilot is ready. No timer.</div>')


def round_card(x, y, w=380, h=430):
    g = GAMES[0]
    rows = "".join(f'<div class="row" style="justify-content:space-between;height:40px"><div class="row" style="gap:10px"><img class="oct" src="{f}" alt="" style="width:26px;height:26px;object-fit:cover"><span class="bd" style="font-size:15px;color:#E6E9FF">{n}</span></div><span class="num bd" style="color:#E6E9FF">{s}</span></div>'
                   for f, n, s in zip(FACES, ("Lion", "Redshirt", "medium child"), (3, 1, 0)))
    return f"""<div class="abs" style="{at(x, y, w, h)}">
  <div class="abs sl panel" style="inset:0"></div>
  <div class="abs pic" style="left:1px;top:1px;right:1px;height:170px"><img src="{g[5]}" alt=""><div class="abs shade" style="inset:0"></div></div>
  <div class="abs" style="left:20px;top:110px"><div class="lab w">Round 1</div><div class="h2">{g[0]}</div></div>
  <div class="abs row" style="left:20px;right:20px;top:186px;justify-content:space-between"><span class="lab">Winner</span><span class="chip on" style="height:26px">Jade</span></div>
  <div class="abs" style="left:20px;right:20px;top:228px">{rows}</div>
</div>"""


def preview(x, y, w, h, g=NEXT, tap=True):
    return f"""<div class="abs" style="{at(x, y, w, h)}">
  <div class="abs pic sl" style="inset:0"><img src="{g[5]}" alt=""><div class="abs shade" style="inset:0"></div></div>
  <div class="abs lab w live" style="right:20px;top:16px"><i></i>Live preview</div>
  {f'<div class="abs btn ghost sl" style="right:20px;bottom:18px;width:210px;height:44px"><span class="key">Y</span>Fly it now</div>' if tap else ''}
</div>"""


def hub_d():
    g = NEXT
    return hub_top() + round_card(70, 210) + preview(1210, 190, 640, 300) + f"""
<div class="abs" style="{at(1210, 506, 640, 232)}">
  <div class="abs sl panel" style="inset:0"></div>
  <div class="abs" style="left:24px;right:24px;top:20px">
    <div class="lab">Next round</div>
    <div class="h2" style="margin:4px 0 10px">{g[0]}</div>
    <div class="bd">{g[3]}</div>
    <div class="rule" style="margin:14px 0"></div>
    {vessel_line(g, 52)}
  </div>
</div>
<div class="abs lab" style="{at(1210, 760)}">Pilots ready</div>
<div class="abs row" style="{at(1210, 788, 640)};gap:20px">{ready_seats()}</div>
""" + ready_button(1210, 900, 640)


def hub_e():
    g = NEXT
    hist = (f'<div class="abs row" style="{at(70, 878, 1180)};gap:10px"><span class="lab">Rounds</span>'
            f'<span class="chip"><span class="dot" style="background:{JADE}"></span>1 · Hedgerow · Jade</span>'
            f'<span class="chip on">2 · {g[0]} · up next</span>'
            f'<span class="chip" style="opacity:.5">3 · drawn after this round</span>'
            f'<span class="lab" style="margin-left:auto">Jade 1 · Ruby 0 · Gold 0</span></div>')
    return hub_top() + preview(70, 200, 1180, 660) + hist + f"""
<div class="abs" style="{at(1290, 200, 560, 660)}">
  <div class="abs sl panel" style="inset:0"></div>
  <div class="abs" style="left:32px;right:32px;top:28px">
    <div class="lab">Next round</div>
    <div class="h1" style="margin:6px 0 14px">{g[0]}</div>
    <div class="bd">{g[3]}</div>
    <div class="rule" style="margin:22px 0"></div>
    {vessel_line(g, 72, big=True)}
    <div class="rule" style="margin:22px 0"></div>
    <div class="row" style="justify-content:space-between"><span class="lab">Wins the round</span><span class="bd" style="color:#E6E9FF">{g[4]}</span></div>
    <div class="row" style="justify-content:space-between;margin-top:10px"><span class="lab">Worth</span><span class="bd" style="color:#E6E9FF">1 point to the winner's domain</span></div>
    <div class="rule" style="margin:22px 0"></div>
    <div class="lab">Pilots ready</div>
    <div class="row" style="gap:20px;margin-top:14px">{ready_seats()}</div>
  </div>
</div>
""" + ready_button(1290, 878, 560)


def hub_f():
    g = NEXT
    return hub_top() + f"""
<div class="abs" style="{at(70, 210, 300, 150)}">
  <div class="abs sl panel" style="inset:0"></div>
  <div class="abs" style="left:20px;right:20px;top:16px">
    <div class="lab">Race to 6</div>
    {"".join(f'<div class="row" style="gap:10px;margin-top:10px"><span class="dot" style="background:{c}"></span><span class="bd" style="width:60px;color:#E6E9FF">{n}</span><div style="flex:1;height:4px;background:#262E66"><div style="width:{p}%;height:100%;background:{c}"></div></div><span class="num bd" style="color:#E6E9FF">{s}</span></div>' for n, c, p, s in (("Jade", JADE, 17, 1), ("Ruby", RUBY, 0, 0), ("Gold", GOLD, 0, 0)))}
  </div>
</div>
<div class="abs lab w" style="{at(70, 700)}">You are in the next arena. Fly around while the others ready up.</div>
<div class="abs" style="{at(70, 740, 1780, 190)}">
  <div class="abs sl panel" style="inset:0"></div>
  <div class="abs pic" style="left:1px;top:1px;width:300px;bottom:1px"><img src="{g[5]}" alt=""></div>
  <div class="abs" style="left:330px;top:22px;width:520px">
    <div class="lab">Next round</div>
    <div class="h2" style="margin:4px 0 8px;font-size:36px">{g[0]}</div>
    <div class="bd">{g[3]}</div>
  </div>
  <div class="abs" style="left:880px;top:54px">{vessel_line(g, 64, big=True)}</div>
  <div class="abs row" style="right:24px;top:30px;gap:0">{ready_seats(size=44)}</div>
</div>
""" + ready_button(1410, 950, 440, 60).replace("The round starts as soon as every pilot is ready. No timer.", "") + \
        f'<div class="abs sm" style="{at(70, 968)}">The round starts as soon as every pilot is ready. No timer.</div>'


def notes():
    rows = (("A Menu, the reel", "The picture frame plays a short clip of each dealt game, four seconds each, with its name, vessel, element and one line. Needs one clip per game (86), recorded once."),
            ("B Menu, the dealt wall", "No picture frame. The dealt games are posters: art, name, vessel, element petals, one line. Uses only art the game already has."),
            ("C Menu, how it plays", "No picture frame. The rules in three steps, then the dealt games as a strip. The lightest to build."),
            ("D Hub, briefing card", "Today's layout. Under the live preview: the next game's name, one line, the vessel that is coming and its element."),
            ("E Hub, big preview (recommended)", "The arena large, a briefing column beside it: name, one line, vessel, element, what wins the round, who is ready. Round history becomes one row."),
            ("F Hub, ticket", "The world stays open; one strip along the bottom carries the briefing and the ready seats."))
    body = "".join(f'<div style="margin-top:22px"><div class="h2" style="font-size:24px">{t}</div><div class="bd" style="margin-top:6px;max-width:1500px">{d}</div></div>' for t, d in rows)
    return f"""
<div class="abs lab w" style="{at(70, 56)}">Rev {REV} - notes</div>
<div class="abs" style="{at(70, 90, 1780)}">{body}
<div class="rule" style="margin:28px 0"></div>
<div class="bd" style="max-width:1500px">On every hub board: no countdown. The round starts when every pilot is ready. Elements are the HUD's flower of petals. The one-line descriptions are drafts for these boards; the game needs a short line per game (86).</div>
<div class="bd" style="max-width:1500px;margin-top:10px">Why E: the next game is the only news on this screen, so it gets the room; D adds the briefing without moving anything; F suits a hub you fly in.</div>
</div>"""


BOARDS = {
    "A": ("Menu, the reel: the picture plays a clip of each dealt game", menu_a, 1080),
    "B": ("Menu, the dealt wall: the dealt games as posters with vessel and element", menu_b, 1080),
    "C": ("Menu, how it plays: the rules in three steps over the dealt set", menu_c, 1080),
    "D": ("Hub, briefing card: description, vessel and element under the live preview", hub_d, 1080),
    "E": ("Hub, big preview: the arena large, a briefing column beside it (recommended)", hub_e, 1080),
    "F": ("Hub, ticket: a slim strip along the bottom, the world behind", hub_f, 1080),
    "Notes": ("notes: what each option changes, what is shared, what differs from the build", notes, 900),
}

# Rev 166: menu B picked (Shombith, 2026-12-02), drawn once more with the pilots, domains and AI difficulty.
def notes_166():
    return f"""
<div class="abs lab w" style="{at(70, 56)}">Rev {REV} - notes</div>
<div class="abs" style="{at(70, 96, 1500)}">
<div class="h2">Picked: menu B (the dealt wall) and hub D (the briefing card).</div>
<div class="bd" style="margin-top:18px">This board is B with what it lacked. The right column is the Arcade window's card: intensity, the pilot lineup (press a seat to pick it, the open seat adds an AI, x removes one), and the picked seat's Difficulty and Domain. Games moved over the dealt games; the test set (curated squad) is gone.</div>
<div class="bd" style="margin-top:12px">Format moved under the title line: first domain to 6 points, 6 pilots, AI fill the open seats.</div>
<div class="bd" style="margin-top:12px">The one-line descriptions are drafts; the game needs a short line per game.</div>
</div>"""


BOARDS_166 = {"B": ("Maelstrom menu B with the pilot lineup, domains and AI difficulty; no test set", menu_b2, 1080),
              "Notes": ("notes: what each option changes, what is shared, what differs from the build", notes_166, 900)}

if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    for key, (title, fn, h) in (BOARDS_166 if REV == "166" else BOARDS).items():
        name = f"Rev {REV} - {title}" if key == "Notes" else f"Rev {REV} {key} - {title}"
        (ROOT / f"R{REV}{key}.dc.html").write_text(doc(name, fn(), h), encoding="utf-8")
    print(f"wrote {len(BOARDS)} boards to {ROOT}")
