"""Rev 152 boards: The Voyage briefing, three ways (Docs/MENU_REDESIGN_B.md, Rev 152 section).

Writes R152A/B/C and R152Notes into <root>/project. The chrome (helmet, menu band, Voyages header) is copied from
R151D so the boards match the built shell; the maps are the cell-foam pictures uploaded for this round.
Usage: python3 r152_voyage_brief.py <root>
"""
import re, sys, pathlib

BOARD = pathlib.Path(__file__).resolve().parent.parent / "board"
src = (BOARD / "R151D.dc.html").read_text()
HELMET = src[src.index("<helmet>"):src.index("</helmet>") + len("</helmet>")]
body = src.splitlines()[111]
CHROME = body[:body.index("</header>") + len("</header>")]
# Step 02 lit instead of 03.
CHROME = re.sub(r'<button class="btn sm soft" type="button" style="width:180px"><span class="kc">B</span>Back</button>', '', CHROME)
CHROME = CHROME.replace("color:#E6E9FF;padding-bottom:6px;border-bottom:2px solid #E6E9FF;white-space:nowrap\"><span class=\"num\" style=\"margin-right:10px\">03",
                        "color:#747BAD;padding-bottom:6px;border-bottom:2px solid rgba(0,0,0,0);white-space:nowrap\"><span class=\"num\" style=\"margin-right:10px\">03")
CHROME = CHROME.replace("color:#747BAD;padding-bottom:6px;border-bottom:2px solid rgba(0,0,0,0);white-space:nowrap\"><span class=\"num\" style=\"margin-right:10px\">02",
                        "color:#E6E9FF;padding-bottom:6px;border-bottom:2px solid #E6E9FF;white-space:nowrap\"><span class=\"num\" style=\"margin-right:10px\">02")
assert CHROME.count("border-bottom:2px solid #E6E9FF") == 1

SEA = "/_blob/22636d5010183b4d2c69c92e99c3ecfe"      # the HyperSea at region scale (Rev 138 Full)
NEAR = "/_blob/24cf8cddec05fc2a02e416db688b9c54"     # cell foam, neighbourhood scale
FAR = "/_blob/a21ead51dfc1c1b1ae5e99b300859920"      # cell foam, wider
CELL = "/_blob/1187399d4acd504870a879541cb5d57c"     # cell foam, one cell across
FACE = "/_blob/f43d0ca0190f2cb4f38091ba87ee14fe"     # Haradek Anchorkeel, keyed onto the dark

EXTRA = """<style>
.zin{animation:zin 1.8s .2s cubic-bezier(.4,0,.2,1) both}
.zout{animation:zout 1.8s .2s cubic-bezier(.4,0,.2,1) both}
@keyframes zin{from{transform:scale(.45);opacity:.2}to{transform:scale(1);opacity:1}}
@keyframes zout{from{transform:scale(1);opacity:1}to{transform:scale(3.2);opacity:0}}
.route{fill:none;stroke:#C8FF5A;stroke-width:3.5;stroke-linecap:round;stroke-dasharray:1400;stroke-dashoffset:1400;animation:draw 2.4s 1.6s cubic-bezier(.4,0,.2,1) forwards}
.route2{fill:none;stroke:rgba(200,255,90,.25);stroke-width:12;stroke-linecap:round;stroke-dasharray:1400;stroke-dashoffset:1400;animation:draw 2.4s 1.6s cubic-bezier(.4,0,.2,1) forwards}
.ringc{fill:rgba(0,1,10,.0);stroke:rgba(230,233,255,.55);stroke-width:1.5;stroke-dasharray:4 6}
.ark{position:absolute;left:0;top:0;width:14px;height:14px;margin:-7px 0 0 -7px;background:#FFC740;transform:rotate(45deg);box-shadow:0 0 14px rgba(255,199,64,.8);offset-rotate:0deg;animation:sail 6s 4s cubic-bezier(.4,0,.2,1) infinite}
.late{animation:fade .5s both}
.mapframe{position:absolute;overflow:hidden;background:#0B0F22;box-shadow:inset 0 0 0 1px rgba(116,123,173,.45)}
.mapframe img{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover}
.stopname{position:absolute;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#E6E9FF;white-space:nowrap;text-shadow:0 1px 6px #00010A}
.chip{display:flex;flex-direction:column;gap:6px;padding:14px 16px;text-align:left;box-sizing:border-box;background:rgba(0,4,31,.62);box-shadow:inset 0 0 0 1px rgba(67,76,137,.7);transition:box-shadow .25s,background .25s}
.chip.on{box-shadow:inset 0 0 0 1px #00D4FF;background:rgba(0,4,31,.82)}
.cam{transition:transform 1.1s cubic-bezier(.4,0,.2,1)}
.dif{width:44px;height:44px;border:0;cursor:pointer;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:17px;background:rgba(0,4,31,.62);color:#B8C0F0;box-shadow:inset 0 0 0 1px rgba(67,76,137,.9)}
.dif.on{background:#E6E9FF;color:#00041F;box-shadow:none}
</style>
</helmet>"""
HEAD = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{title}</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n'


def page(title, inner, logic):
    root = ('<div style="width: 1920px; height: 1080px; position: relative; overflow: hidden; background: #00041F; '
            'color: #E6E9FF; font-family: \'Aldrich\', \'Chakra Petch\', sans-serif">')
    helmet = HELMET.replace("</style>\n</helmet>", "</style>\n" + EXTRA)
    return (HEAD.format(title=title) + helmet + "\n" + root + CHROME + inner + "</div>\n</x-dc>\n"
            '<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":1920,"height":1080}}\'>\n'
            + logic + "\n</script>\n</body>\n</html>\n")


def pilot(x=40, y=176, w=440, h=748, story=True):
    s = ('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;overflow:hidden;background:#00010A">'
         '<img src="%s" alt="Haradek Anchorkeel" style="position:absolute;left:0;top:0;width:100%%;height:78%%;object-fit:cover;object-position:50%% 10%%">'
         '<div class="abs" style="left:0;right:0;top:30%%;bottom:0;background:linear-gradient(180deg,rgba(0,1,10,0),rgba(0,1,10,.92) 45%%,#00010A 70%%)"></div>'
         '<div class="abs" style="left:28px;right:28px;bottom:28px;display:flex;flex-direction:column;gap:8px">'
         '<span class="lab" style="color:#B8C0F0">Pirate · Hollowfen Trackers</span>'
         '<span style="font-size:28px">Haradek Anchorkeel</span>') % (x, y, w, h, FACE)
    if story:
        s += ('<p style="margin:10px 0 0;font-size:17px;line-height:1.55;color:#D2D7F5">A salvage run at the far end of Aurum Banks: '
              'the shallows still shine where a merchant Ark broke up last season. Calm water, slow drift, the first run anyone should sail.</p>')
    return s + '</div></div>'


# Rev 152 B (Shombith, 2026-11-29): the difficulty in three sections, each saying what the HyperSea holds at it; the map
# shows it and the pilot warns of it.
SECTIONS = ('<div class="row" style="gap:5px"><sc-for list="{{secs}}" as="g" hint-placeholder-count="3">'
            '<span style="width:{{g.w}}px;display:flex;flex-direction:column;gap:4px">'
            '<span style="height:2px;background:{{g.c}}"></span>'
            '<span class="lab" style="font-size:12px;color:{{g.c}}">{{g.name}}</span></span></sc-for></div>'
            '<div style="display:flex;flex-direction:column;gap:8px;padding:12px 14px;background:rgba(0,4,31,.62);box-shadow:inset 0 0 0 1px rgba(67,76,137,.7)">'
            '<span class="lab" style="font-size:12px">In the HyperSea at {{dname}}</span>'
            '<sc-for list="{{meets}}" as="m" hint-placeholder-count="3"><span class="row" style="gap:10px;font-size:15px;color:{{m.c}}">'
            '<span style="width:9px;height:9px;flex:none;transform:rotate(45deg);background:{{m.c}}"></span>{{m.t}}</span></sc-for></div>')


def right_column(x=1440, y=176, sections=False):
    head = ('<div class="abs" style="left:%dpx;top:%dpx;width:440px;display:flex;flex-direction:column;gap:14px">'
            '<div class="row" style="justify-content:space-between"><span class="lab">Difficulty</span>'
            '<span style="font-size:14px;color:#747BAD">Haradek recommends 2</span></div>'
            '<div class="row" style="gap:5px"><sc-for list="{{difs}}" as="d" hint-placeholder-count="9">'
            '<button type="button" class="{{d.cls}}" onClick="{{d.pick}}" aria-label="Difficulty {{d.n}}">{{d.n}}</button></sc-for></div>') % (x, y)
    mid = SECTIONS if sections else '<span style="font-size:15px;color:#B8C0F0">{{danger}}</span>'
    tail = ('<span class="lab" style="margin-top:%dpx">Rewards</span>'
            '<div class="rise" style="animation-delay:.6s;display:flex;flex-direction:column;gap:4px;padding:14px 0;border-top:1px solid rgba(67,76,137,.6)">'
            '<span style="font-size:20px">{{crystals}} crystals</span><span style="font-size:14px;color:#747BAD">More at a higher difficulty</span></div>'
            '<div class="rise" style="animation-delay:.95s;display:flex;flex-direction:column;gap:4px;padding:14px 0;border-top:1px solid rgba(67,76,137,.6)">'
            '<span style="font-size:20px">Standing with Hollowfen Trackers</span><span style="font-size:14px;color:#747BAD">They trust you more</span></div>'
            '</div>'
            '<div class="abs row" style="left:%dpx;top:860px;gap:16px"><button class="btn def" type="button" style="width:150px"><span class="kc">B</span>Back</button>'
            '<button class="btn commit" type="button" style="width:274px"><span class="kc">A</span>Ready your Ark</button></div>') % (8 if sections else 26, x)
    return head + mid + tail


def heading(x=520, y=176):
    return ('<div class="abs" style="left:%dpx;top:%dpx;width:880px;display:flex;flex-direction:column;gap:6px">'
            '<span class="lab">Salvage · offered by Haradek Anchorkeel</span>'
            '<span style="font-size:36px">Spindrift’s Last Glitter</span>'
            '<span class="num" style="font-size:15px;color:#B8C0F0">1,060 ly · 53 min · 3 cells · 2 stops</span></div>') % (x, y)


DIF_JS = """
const DANGER = ['Calm sea', 'Calm sea', 'Light swell', 'Rough sea', 'Rough sea', 'Hostile', 'Hostile', 'Deadly', 'Deadly'];
function difs(self) {
  const out = [];
  for (let n = 1; n <= 9; n++) out.push({ n: String(n), cls: n === self.state.d ? 'dif on' : 'dif', pick: () => self.setState({ d: n }) });
  return out;
}
"""

ROUTE = "M120,420 C210,400 250,330 330,300 S480,250 560,230 S700,170 760,120"
STOPS = [
    dict(n='01', name='Deepreed Quay', x=120, y=420, say='We slip out of Deepreed on the slow current. Nothing out here bites at this depth.', what='Home port · the Ark docks here'),
    dict(n='02', name='Glimmer Reach', x=470, y=258, say='The Reach is herd water. Let them feed and they let us pass.', what='Cell 2 of 3 · herds feed on the drift'),
    dict(n='03', name='Spindrift Shallows', x=760, y=120, say='There. The wreck still glitters. Fill the hold before the herds come up to feed.', what='The wreck’s crystal bloom, high above the midplane'),
]
CELLS = [(230, 380, 92), (470, 258, 104), (735, 140, 96)]


def map_svg(w, h, route=ROUTE, stops=STOPS, cells=CELLS, sx=1.0, sy=1.0, cls_route=True):
    svg = '<svg class="abs" style="left:0;top:0" width="%d" height="%d" viewBox="0 0 880 520" aria-hidden="true" preserveAspectRatio="none">' % (w, h)
    for i, (cx, cy, r) in enumerate(cells):
        svg += '<circle class="ringc late" style="animation-delay:%.2fs" cx="%d" cy="%d" r="%d"></circle>' % (1.8 + 0.6 * i, cx, cy, r)
    svg += '<path class="route2" d="%s"></path><path class="route" d="%s"></path>' % (route, route)
    for i, s in enumerate(stops):
        if i == 0:
            svg += '<rect x="%d" y="%d" width="16" height="16" transform="rotate(45 %d %d)" fill="#FFC740"></rect>' % (s['x'] - 8, s['y'] - 8, s['x'], s['y'])
        else:
            svg += ('<circle class="late" style="animation-delay:%.2fs" cx="%d" cy="%d" r="12" fill="rgba(0,1,10,.75)" stroke="#E6E9FF" stroke-width="2"></circle>'
                    % (2.2 + 0.9 * i, s['x'], s['y']))
    return svg + '</svg>'


def stop_names(stops=STOPS, dx=0, dy=0, W=880):
    out = ''
    for i, s in enumerate(stops):
        last = i == len(stops) - 1
        side = 'right:%dpx' % (W - s['x'] + 22 - dx) if last else 'left:%dpx' % (s['x'] + 22 + dx)
        out += '<span class="stopname late" style="%s;top:%dpx;animation-delay:%.2fs">%s</span>' % (
            side, s['y'] - 9 + dy, 1.6 + 0.9 * i, s['name'])
    return out


def board_a():
    mx, my, mw, mh = 520, 290, 880, 520
    inner = pilot() + heading() + right_column()
    inner += '<div class="mapframe" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx">' % (mx, my, mw, mh)
    inner += '<div class="abs cam" style="left:0;top:0;width:880px;height:520px;transform-origin:760px 120px;transform:{{cam}}">'
    inner += '<img class="zin" src="%s" alt="">' % NEAR
    inner += map_svg(880, 520) + stop_names()
    inner += '<span class="ark" style="offset-path:path(\'%s\')"></span>' % ROUTE
    inner += '</div>'
    inner += '<img class="zout" src="%s" alt="" style="transform-origin:62%% 40%%">' % SEA
    inner += ('<div class="abs row" style="left:16px;top:14px;gap:10px"><span class="lab" style="color:#E6E9FF">{{tier}}</span>'
              '<span class="num" style="font-size:13px;color:#B8C0F0">{{tierLy}}</span></div>')
    inner += ('<div class="abs row" style="right:14px;top:12px;gap:8px">'
              '<button class="btn sm {{routeCls}}" type="button" onClick="{{showRoute}}">Whole route</button>'
              '<button class="btn sm {{cellCls}}" type="button" onClick="{{showCell}}">Destination cell</button></div>')
    inner += '</div>'
    # The way, under the map.
    inner += '<div class="abs" style="left:%dpx;top:828px;width:880px;display:grid;grid-template-columns:repeat(3,1fr);gap:12px">' % mx
    inner += ('<sc-for list="{{stops}}" as="s" hint-placeholder-count="3"><button type="button" class="{{s.cls}}" onClick="{{s.pick}}">'
              '<span class="lab" style="font-size:12px">{{s.n}} · {{s.kind}}</span><span style="font-size:17px">{{s.name}}</span>'
              '<span style="font-size:13px;color:#B8C0F0;line-height:1.4">{{s.what}}</span></button></sc-for></div>')
    logic = DIF_JS + """
const STOPS = %s;
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { d: 2, cell: false, stop: 2 }; }
  renderVals() {
    const st = this.state;
    return {
      difs: difs(this), danger: DANGER[st.d - 1], crystals: String(6 * st.d),
      cam: st.cell ? 'scale(2.6)' : 'scale(1)',
      tier: st.cell ? 'Cell' : 'Neighbourhood', tierLy: st.cell ? '50 ly' : '260 ly',
      routeCls: st.cell ? 'def' : 'soft', cellCls: st.cell ? 'soft' : 'def',
      showRoute: () => this.setState({ cell: false }), showCell: () => this.setState({ cell: true, stop: 2 }),
      stops: STOPS.map((s, i) => ({ n: s.n, name: s.name, what: s.what, kind: i === 0 ? 'From' : (i === STOPS.length - 1 ? 'Destination' : 'Crossing'),
        cls: i === st.stop ? 'pick chip on' : 'pick chip', pick: () => this.setState({ stop: i, cell: i === STOPS.length - 1 }) })),
    };
  }
}""" % repr_js(STOPS)
    return page("Rev 152 A - Into the cells: the map zooms from the HyperSea down to the cells the route crosses (recommended)", inner, logic)


def repr_js(stops):
    import json
    return json.dumps([{k: v for k, v in s.items() if k in ('n', 'name', 'what', 'say', 'x', 'y')} for s in stops], ensure_ascii=False)


def board_b():
    mx, my, mw, mh = 520, 290, 880, 560
    inner = pilot(story=False) + heading() + right_column(sections=True)
    inner += '<div class="mapframe" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx">' % (mx, my, mw, mh)
    inner += '<div class="abs cam" style="left:0;top:0;width:880px;height:560px;transform-origin:0 0;transform:{{cam}}">'
    inner += '<img src="%s" alt="">' % NEAR
    inner += map_svg(880, 560) + stop_names()
    # What the HyperSea holds at the picked difficulty, on the map (Shombith, 2026-11-29).
    inner += ('<sc-if value="{{packs}}" hint-placeholder-val="{{ true }}">'
              '<span class="abs fade" style="left:536px;top:318px;width:0;height:0;border-left:9px solid transparent;border-right:9px solid transparent;border-bottom:16px solid #FFAE00"></span>'
              '<span class="abs fade" style="left:410px;top:330px;width:0;height:0;border-left:9px solid transparent;border-right:9px solid transparent;border-bottom:16px solid #FFAE00"></span>'
              '<span class="stopname fade" style="left:560px;top:322px;color:#FFD27A">Hunting pack</span></sc-if>')
    inner += ('<sc-if value="{{rival}}" hint-placeholder-val="{{ true }}">'
              '<svg class="abs fade" style="left:0;top:0" width="880" height="560" viewBox="0 0 880 560" aria-hidden="true">'
              '<path d="M880,20 C840,40 810,80 782,118" fill="none" stroke="#FF8A7C" stroke-width="3" stroke-dasharray="3 7" stroke-linecap="round"></path>'
              '<rect x="836" y="18" width="18" height="18" transform="rotate(45 845 27)" fill="#FF4B3A"></rect></svg>'
              '<span class="stopname fade" style="right:48px;top:44px;color:#FF8A7C">Black Tide \u00b7 rival Ark</span></sc-if>')
    inner += '</div>'
    inner += ('<div class="abs row" style="left:12px;top:10px;gap:10px;padding:6px 12px;background:rgba(0,4,31,.82)"><span class="lab" style="color:#E6E9FF">Stop {{n}} of 3</span>'
              '<span class="num" style="font-size:13px;color:#B8C0F0">{{where}}</span></div>')
    # The pilot speaks, at the map's foot.
    inner += ('<div class="abs row fade" style="left:16px;right:16px;bottom:16px;gap:16px;padding:14px 18px;background:rgba(0,4,31,.86);box-shadow:inset 2px 0 0 #E6E9FF">'
              '<img src="%s" alt="" style="position:static;width:64px;height:64px;flex:none;object-fit:cover;object-position:50%% 8%%">'
              '<div style="display:flex;flex-direction:column;gap:6px;flex:1"><span class="lab" style="font-size:12px">Haradek · {{name}}</span>'
              '<span style="font-size:19px;line-height:1.4">“{{say}}”</span>'
              '<sc-if value="{{warn}}" hint-placeholder-val="{{ true }}"><span class="row fade" style="gap:10px;font-size:16px;line-height:1.4;color:{{warnC}}">'
              '<span style="width:9px;height:9px;flex:none;transform:rotate(45deg);background:{{warnC}}"></span>“{{warnT}}”</span></sc-if>'
              '</div></div>') % FACE
    inner += '</div>'
    inner += ('<div class="abs row" style="left:%dpx;top:868px;width:880px;justify-content:space-between">'
              '<button class="btn sm def" type="button" onClick="{{prev}}"><span class="kc">LB</span>Previous stop</button>'
              '<div class="row" style="gap:8px"><sc-for list="{{dots}}" as="t" hint-placeholder-count="3"><span style="width:36px;height:3px;background:{{t.c}}"></span></sc-for></div>'
              '<button class="btn sm def" type="button" onClick="{{next}}">Next stop<span class="kc">RB</span></button></div>') % mx
    # Left card: the pilot's line under the face shows what this stop holds.
    inner += ('<div class="abs" style="left:68px;top:790px;width:384px;font-size:15px;line-height:1.5;color:#B8C0F0">{{what}}</div>')
    logic = DIF_JS + """
const STOPS = %s;
const K = 1.7;
// The camera never leaves the map: its move is held so the scaled map always covers the frame (880 x 560).
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const CAMS = STOPS.map(s => 'translate(' + Math.round(clamp(440 - K * s.x, 880 - 880 * K, 0)) + 'px,' + Math.round(clamp(230 - K * s.y * 560 / 520, 560 - 560 * K, 0)) + 'px) scale(' + K + ')');
const SECS = [{ name: 'Calm', w: 142 }, { name: 'Rough', w: 142 }, { name: 'Deadly', w: 142 }];
const MEETS = [
  { from: 0, t: 'Calm water, herds grazing', c: '#B8C0F0' },
  { from: 1, t: 'Hunting packs in Glimmer Reach', c: '#FFD27A' },
  { from: 2, t: 'A rival Ark, the Black Tide, bound for the same wreck', c: '#FF8A7C' },
];
const WARN = ['', 'Packs hunt the Reach at this depth. Keep the Ark moving.',
  'Beware: other businesses sail this sea. The Black Tide wants that wreck too.'];
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { d: 2, stop: 0 }; }
  renderVals() {
    const st = this.state, s = STOPS[st.stop], tier = st.d <= 3 ? 0 : st.d <= 6 ? 1 : 2;
    return {
      difs: difs(this), danger: DANGER[st.d - 1], crystals: String(6 * st.d),
      cam: CAMS[st.stop], packs: tier >= 1, rival: tier >= 2,
      secs: SECS.map((g, i) => ({ name: g.name, w: g.w, c: i === tier ? '#E6E9FF' : '#434C89' })),
      dname: String(st.d) + ' \u00b7 ' + SECS[tier].name, meets: MEETS.filter(m => m.from <= tier),
      warn: tier >= 1, warnT: WARN[tier], warnC: tier >= 2 ? '#FF8A7C' : '#FFD27A', n: String(st.stop + 1), where: s.name, name: s.name, say: s.say, what: s.what,
      dots: STOPS.map((x, i) => ({ c: i <= st.stop ? '#E6E9FF' : '#434C89' })),
      prev: () => this.setState({ stop: Math.max(0, st.stop - 1) }),
      next: () => this.setState({ stop: Math.min(STOPS.length - 1, st.stop + 1) }),
    };
  }
}""" % repr_js(STOPS)
    return page("Rev 152 B - Stop by stop: the pilot walks you along the route, the map flying to each stop", inner, logic)


def board_c():
    inner = pilot() + heading() + right_column()
    # The chart: the whole route, neighbourhood scale.
    inner += '<div class="mapframe" style="left:520px;top:290px;width:520px;height:440px">'
    inner += '<img src="%s" alt="">' % FAR
    inner += map_svg(520, 440)
    inner += stop_names([dict(s, x=int(s['x'] * 520 / 880), y=int(s['y'] * 440 / 520)) for s in STOPS], W=520)
    inner += '<span class="lab abs" style="left:14px;top:12px;color:#E6E9FF">The route · 260 ly</span>'
    inner += ('<svg class="abs" style="left:434px;top:52px" width="72" height="72" viewBox="0 0 72 72" aria-hidden="true">'
              '<rect x="1" y="1" width="70" height="70" fill="none" stroke="#00D4FF" stroke-width="1.5"></rect></svg>')
    inner += '</div>'
    # The close-up of the destination's cell.
    inner += '<div class="mapframe" style="left:1056px;top:290px;width:344px;height:440px;box-shadow:inset 0 0 0 1px #00D4FF">'
    inner += '<img src="%s" alt="" style="transform:scale(1.25);transform-origin:40%% 40%%">' % CELL
    inner += '<span class="lab abs" style="left:14px;top:12px;color:#E6E9FF">Spindrift Shallows · 50 ly</span>'
    inner += ('<sc-for list="{{marks}}" as="m" hint-placeholder-count="4"><button type="button" class="pick abs" onClick="{{m.pick}}" '
              'style="left:{{m.x}}px;top:{{m.y}}px;display:flex;align-items:center;gap:8px">'
              '<span style="width:12px;height:12px;transform:rotate(45deg);background:{{m.c}};box-shadow:0 0 0 4px rgba(0,1,10,.6)"></span>'
              '<span class="stopname" style="position:static;font-size:12px">{{m.name}}</span></button></sc-for>')
    inner += '</div>'
    # What you will meet.
    inner += ('<div class="abs" style="left:520px;top:752px;width:880px;display:grid;grid-template-columns:repeat(4,1fr);gap:12px">'
              '<sc-for list="{{meet}}" as="m" hint-placeholder-count="4"><div class="{{m.cls}}">'
              '<span class="lab" style="font-size:12px">{{m.k}}</span><span style="font-size:17px">{{m.v}}</span>'
              '<span style="font-size:13px;color:#B8C0F0;line-height:1.4">{{m.s}}</span></div></sc-for></div>')
    logic = DIF_JS + """
const MARKS = [
  { name: 'The wreck', x: 120, y: 150, c: '#FFC740', k: 'The job', v: 'The wreck', s: 'Salvage her crystals into the hold.' },
  { name: 'Crystal bloom', x: 160, y: 230, c: '#E6E9FF', k: 'Crystals', v: 'A shallow bloom', s: 'Herds come up to feed on it.' },
  { name: 'Herds', x: 60, y: 320, c: '#B8C0F0', k: 'Fauna', v: 'Grazing herds', s: 'Calm unless you crowd them.' },
  { name: 'Membrane', x: 200, y: 390, c: '#747BAD', k: 'The way in', v: 'One membrane', s: 'The Ark slows as she crosses.' },
];
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { d: 2, mark: 0 }; }
  renderVals() {
    const st = this.state;
    return {
      difs: difs(this), danger: DANGER[st.d - 1], crystals: String(6 * st.d),
      marks: MARKS.map((m, i) => ({ name: m.name, x: m.x, y: m.y, c: m.c, pick: () => this.setState({ mark: i }) })),
      meet: MARKS.map((m, i) => ({ k: m.k, v: m.v, s: m.s, cls: i === st.mark ? 'chip on' : 'chip' })),
    };
  }
}"""
    return page("Rev 152 C - Chart and close-up: the route on the neighbourhood chart beside the destination's own cell", inner, logic)


def notes():
    rows = [
        ("Asked", "Shombith, 2026-11-29: “the hypersea map is blurry it should show the actual location where we are travelling and this is where we brief the player and show the details”."),
        ("Why it is blurry today", "The page paints its own water from the HyperSea's density at about 320 texels across, and at a 1,060 ly route that density is one smooth wash. The detail the player knows from the full-screen map (cells, membranes, the cell foam) is drawn by the live map's deep zoom, which the briefing does not use."),
        ("A, Into the cells (recommended)", "The page opens on the HyperSea and zooms in to Neighbourhood, so the player sees where on the sea this is, then the route draws through the cells it crosses, each ringed, and the Ark sails it. Whole route / Destination cell zooms the same map to Cell. The three stops under the map say what each holds. Build: the briefing shows the live map (the same one as the HyperSea tab) framed on the course instead of VoyageRoutePoster's painted wash."),
        ("B, Stop by stop", "The pilot walks the route: Next stop flies the map to each stop at cell scale and Haradek says one line about it. Most story, but the player presses three times before seeing the whole route."),
        ("C, Chart and close-up", "The whole route on a small chart beside a close-up of the destination's cell, with what is in it (the wreck, the bloom, herds, the membrane) and a row of what you will meet. Most information; the two maps are each smaller."),
        ("Same in all three", "The pilot card on the left, difficulty 1 to 9, rewards, Back and Ready your Ark keep their places. The maps on these boards are drawn to look like the game's cell foam; the build uses the real map."),
    ]
    inner = '<div class="abs" style="left:80px;top:60px;width:1760px;display:flex;flex-direction:column;gap:22px">'
    inner += '<span style="font-size:36px">Rev 152 - The Voyage briefing, three ways</span>'
    for k, v in rows:
        inner += ('<div style="display:grid;grid-template-columns:360px 1fr;gap:24px;padding-top:16px;border-top:1px solid rgba(67,76,137,.6)">'
                  '<span class="lab" style="color:#E6E9FF">%s</span><span class="note">%s</span></div>') % (k, v)
    inner += '</div>'
    html = page("Rev 152 - notes: what each shows and what it changes in the build", inner, "class Component extends DCLogic {\n  renderVals() { return {}; }\n}")
    html = html.replace(CHROME, '').replace('width: 1920px; height: 1080px', 'width: 1920px; height: 900px').replace('"height":1080', '"height":900')
    return html


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]) / "project"
    for name, html in (("R152A", board_a()), ("R152B", board_b()), ("R152C", board_c()), ("R152Notes", notes())):
        (out / f"{name}.dc.html").write_text(html)
        print("wrote", name, len(html))
