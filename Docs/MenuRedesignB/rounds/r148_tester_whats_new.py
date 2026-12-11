#!/usr/bin/env python3
"""Rev 148 boards: the tester What's New editor window, three layouts, a compare board and notes."""
import json, sys, pathlib

OUT = pathlib.Path(sys.argv[1])

# Real merges on bleeding-edge, 24-29 Nov 2026 (git log --merges --first-parent), times in IST as git prints them.
# k: feat / tune / fix / tool.  who: the merger, named through Docs/TEAM.json (branches are authored by Claude).
E = [
 dict(id="2430", d=0, t="03:45", who="Shombith", k="tool", ti="Frogma v2, the first design canvas archived", wh="Design board", pl="Tools", wt="", tr="", f=925),
 dict(id="2426", d=0, t="03:22", who="Shombith", k="tool", ti="Fleet Codex icons inlined to fit the artifact cap", wh="Fleet Codex", pl="Tools", wt="", tr="", f=2),
 dict(id="2425", d=0, t="03:21", who="Shombith", k="fix", ti="Sparrow's barrel roll keeps spinning while the right stick is held", wh="Sparrow", pl="Vessels", wt="The roll used to stop after one turn.", tr="Toy Box, Sparrow: hold the right stick sideways.", f=4),
 dict(id="2427", d=0, t="03:16", who="Shombith", k="fix", ti="Maelstrom refuses a one-team field; the splash stays up until the menu loads", wh="Maelstrom", pl="Games", wt="", tr="Arcade, Maelstrom: try to start with every seat on one team.", f=9),
 dict(id="2420", d=1, t="11:19", who="Caleb", k="tool", ti="Diagnostics overlay: Trail rows say no local vessel", wh="Diagnostics", pl="Tools", wt="", tr="", f=2),
 dict(id="2412", d=1, t="03:10", who="Shombith", k="fix", ti="Maelstrom seats the lobby the host built, not always four", wh="Maelstrom, Party lobby", pl="Games", wt="", tr="Host a Maelstrom with two friends.", f=7),
 dict(id="2403", d=1, t="03:08", who="Yash", k="feat", ti="Swordfish's arcade games, with learned AIs", wh="Swordfish, Spearline, Riposte, Palisade, Cleave", pl="Vessels",
      wt="The Swordfish's Time, Charge and Mass-Space games land together, each with an AI learned from play in that game, plus fixes from 24 to 26 Nov.",
      tr="Arcade, Spearline at I1 then I4 against the AI.", f=155),
 dict(id="2407", d=1, t="02:35", who="Shombith", k="feat", ti="The Hangar shows each vessel's role and archetypes", wh="Menu, Hangar", pl="Menu",
      wt="Every vessel's page in the Hangar now says its role and its archetypes, from the fleet's one archetype table.",
      tr="Hangar: open three vessels and read the role line.", f=19),
 dict(id="2417", d=2, t="15:30", who="Caleb", k="fix", ti="The freestyle trail no longer stops at 20,000 prisms on PC", wh="Toy Box", pl="Menu", wt="", tr="Toy Box: fly a long trail for two minutes.", f=10),
 dict(id="2332", d=2, t="14:08", who="Caleb", k="feat", ti="Learned Mass-Space AIs for Meerkat, Sparrow, Stoat and Urchin", wh="Meerkat, Sparrow, Stoat, Urchin", pl="Vessels",
      wt="Four vessels get AIs learned in their own Mass-Space games, so the AI opponents there fly like players.",
      tr="Play each vessel's Mass-Space game at I2 against the AI.", f=15),
 dict(id="2408", d=2, t="14:12", who="Caleb", k="tool", ti="Swim Lanes sync reads the element table again", wh="Swim Lanes", pl="Tools", wt="", tr="", f=9),
 dict(id="2398", d=2, t="03:50", who="Shombith", k="fix", ti="The menu follows the phone's turn; the Toy Box preview opens on a model", wh="Menu, Toy Box", pl="Menu", wt="", tr="", f=3),
 dict(id="2387", d=3, t="23:00", who="Shombith", k="feat", ti="Photic is the default colour set again", wh="Everywhere, Settings, Colour set", pl="Look",
      wt="A new player and a reset profile start on Photic, the colours the game was authored in.",
      tr="Reset the profile, open the menu and a race.", f=18),
 dict(id="2381", d=3, t="05:57", who="Yash", k="feat", ti="Garden ruins at I4 in every Time game; Breakwater's fun pass", wh="Every Time game at I4, Breakwater", pl="Games",
      wt="Intensity 4 of every Time game now has garden ruins to fly through, and Breakwater got its fun pass. Brittle Star's sound is fixed.",
      tr="Play two Time games at I4, then Breakwater at I2.", f=279),
 dict(id="2388", d=4, t="20:05", who="Garrett", k="tune", ti="Manta's trail scales with Mass, bringing it back into Brood Rush", wh="Manta, Brood Rush", pl="Vessels",
      wt="The Manta's trail grows with its Mass, so it holds space in Brood Rush again.",
      tr="Brood Rush with a Manta on each team.", f=5),
 dict(id="2329", d=4, t="20:00", who="Garrett", k="tune", ti="Rhino's plough rails are bigger, so it counts in Brood Rush", wh="Rhino, Brood Rush", pl="Vessels",
      wt="Bigger plough rails, and the Rhino is reseated on the Brood Rush card.",
      tr="Brood Rush as the Rhino.", f=19),
 dict(id="2385", d=4, t="19:12", who="Garrett", k="feat", ti="Grizzly v3 kit", wh="Grizzly, Toy Box Vessel Changer", pl="Vessels",
      wt="The Grizzly's third kit, with the bomb launched away from the bomb.",
      tr="Toy Box, Vessel Changer, Grizzly: use all four abilities.", f=50),
 dict(id="2333", d=4, t="18:31", who="Garrett", k="feat", ti="Shrike, Dolphin and Tiger Moth AIs trained in their own games", wh="Shrike, Dolphin, Tiger Moth", pl="Vessels",
      wt="Their AIs were trained in their own Mass and Space games.",
      tr="Play each one's Mass-Space game against the AI.", f=26),
]
LEAD = {"2403":"Swordfish","2407":"Hangar","2332":"Meerkat, Sparrow, Stoat, Urchin","2387":"Colour set","2381":"Time games at I4","2388":"Manta","2329":"Rhino","2385":"Grizzly","2333":"Shrike, Dolphin, Tiger Moth","2425":"Sparrow","2427":"Maelstrom","2412":"Maelstrom","2417":"Toy Box","2398":"Menu"}
for e in E: e["ld"] = LEAD.get(e["id"], e["wh"])
DAYS = ["Today, Sat 29 Nov", "Thu 27 Nov", "Wed 26 Nov", "Tue 25 Nov", "Mon 24 Nov"]
NEW_IDS = ["2430", "2426", "2425", "2427", "2420", "2412", "2403", "2407"]  # after "last opened Wed 26 Nov 16:00"
LAST = "Wed 26 Nov, 16:00"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">\n'
         '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Aldrich&amp;family=Chakra+Petch:wght@500;600;700&amp;display=swap" rel="stylesheet">')

# Unity dark skin + FrogletEditorPalette (Assets/_Scripts/Editor/FrogletTools/FrogletEditorPalette.cs)
CSS = r"""
body{margin:0;background:#191919}
*{box-sizing:border-box}
.num{font-variant-numeric:tabular-nums}
.ed{position:absolute;inset:0;background:#191919;font-family:Inter,sans-serif;color:#C4C4C4;font-size:13px}
.tb{position:absolute;left:0;right:0;top:0;height:34px;background:#191919;border-bottom:1px solid #0F0F0F;display:flex;align-items:center;padding:0 12px;gap:14px;color:#9A9A9A;font-size:12px}
.pnl{position:absolute;background:#383838;border:1px solid #0F0F0F}
.pnl .ph{height:24px;background:#282828;display:flex;align-items:flex-end;padding-left:4px}
.pnl .pt{height:22px;padding:0 12px;display:flex;align-items:center;background:#3C3C3C;color:#D2D2D2;font-size:12px;border-top:2px solid #3A79BB}
.pnl .pt.off{background:#282828;color:#8A8A8A;border-top-color:transparent}
.hrow{height:20px;display:flex;align-items:center;padding-left:18px;font-size:12px;color:#BDBDBD}
.scene{background-color:#2B2B2B;background-image:linear-gradient(#333 1px,transparent 1px),linear-gradient(90deg,#333 1px,transparent 1px);background-size:40px 40px}
.dim{position:absolute;inset:0;background:rgba(0,0,0,.42)}
.win{position:absolute;background:#30333A;border:1px solid #0F0F0F;box-shadow:0 18px 60px rgba(0,0,0,.6);overflow:hidden}
.wtab{height:28px;background:#232427;display:flex;align-items:flex-end;padding-left:6px;border-bottom:1px solid #0F0F0F}
.wtab .pt{height:25px;padding:0 14px;display:flex;align-items:center;gap:8px;background:#30333A;color:#EDF0F5;font-size:12px;font-weight:500;border-top:2px solid #3D99F2}
.ban{position:relative;height:60px;background:#3D4047;display:flex;align-items:center;padding:0 18px 0 22px;gap:14px;border-bottom:1px solid #26282D}
.ban::before{content:'';position:absolute;left:0;top:0;bottom:0;width:4px;background:#3D99F2}
.ban .t{font-size:17px;font-weight:700;color:#EDF0F5}
.ban .s{font-size:12px;color:#8C9198;margin-top:2px}
.bar{height:40px;display:flex;align-items:center;gap:8px;padding:0 14px;border-bottom:1px solid #26282D;background:#2B2E34}
.seg{display:flex;border:1px solid #1E2024;border-radius:3px;overflow:hidden}
.seg button{appearance:none;border:0;background:#3A3D44;color:#C2C7D1;font:500 12px Inter,sans-serif;height:24px;padding:0 12px;cursor:pointer}
.seg button.on{background:#3D99F2;color:#fff}
.eb{appearance:none;border:1px solid #1E2024;border-radius:3px;background:#3A3D44;color:#D6DAE2;font:500 12px Inter,sans-serif;height:24px;padding:0 10px;cursor:pointer;display:inline-flex;align-items:center;gap:6px;white-space:nowrap}
.eb:hover{background:#454951}
.eb.ok{background:rgba(41,199,143,.16);border-color:rgba(41,199,143,.55);color:#7FE3BF}
.eb.ghost{background:transparent;border-color:transparent;color:#8C9198}
.eb.ghost:hover{color:#EDF0F5;background:#3A3D44}
.eb:focus-visible,.seg button:focus-visible,.rowb:focus-visible{outline:2px solid #3D99F2;outline-offset:1px}
.search{height:24px;width:220px;background:#232427;border:1px solid #1E2024;border-radius:3px;display:flex;align-items:center;gap:6px;padding:0 8px;color:#6E737C;font-size:12px}
.pill{display:inline-flex;align-items:center;height:18px;padding:0 7px;border-radius:9px;font-size:10.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.k-feat{background:rgba(61,153,242,.18);color:#7DBBF7}
.k-tune{background:rgba(250,191,46,.16);color:#F5CC66}
.k-fix{background:rgba(140,145,152,.2);color:#AEB3BB}
.k-tool{background:rgba(140,145,152,.12);color:#7E838B}
.av{width:20px;height:20px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;color:#191919;flex:none}
.a-Shombith{background:#9E6BF0}.a-Caleb{background:#29C7D1}.a-Yash{background:#FA8250}.a-Garrett{background:#9ED43D}
.new{width:7px;height:7px;border-radius:50%;background:#3D99F2;flex:none}
.muted{color:#8C9198}
.hd{font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#8C9198}
.scroll{overflow-y:auto;scrollbar-width:thin;scrollbar-color:#4A4E57 transparent}
.where{display:inline-flex;align-items:center;gap:6px;color:#C2C7D1;font-size:12px}
.rowb{appearance:none;border:0;background:transparent;color:inherit;font:inherit;text-align:left;cursor:pointer;padding:0;width:100%}
.foot{position:absolute;left:0;right:0;bottom:0;height:30px;border-top:1px solid #26282D;background:#2B2E34;display:flex;align-items:center;gap:10px;padding:0 14px;font-size:12px;color:#8C9198}
.lab{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#747BAD}
"""

def ico(name, size=14, color="currentColor"):
    p = {
     "check": '<path d="M3 8.5l3.2 3L13 4.5"/>',
     "x": '<path d="M4 4l8 8M12 4l-8 8"/>',
     "pin": '<path d="M8 14s4.5-4.2 4.5-7.5a4.5 4.5 0 10-9 0C3.5 9.8 8 14 8 14z"/><circle cx="8" cy="6.5" r="1.6"/>',
     "merge": '<circle cx="4" cy="3.5" r="1.5"/><circle cx="4" cy="12.5" r="1.5"/><circle cx="12" cy="8" r="1.5"/><path d="M4 5v6M4 5c0 3 2 3 6.5 3"/>',
     "refresh": '<path d="M13 8a5 5 0 11-1.5-3.5M13 3v3h-3"/>',
     "search": '<circle cx="7" cy="7" r="4"/><path d="M10 10l3.5 3.5"/>',
     "chev": '<path d="M6 4l4 4-4 4"/>',
     "down": '<path d="M4 6l4 4 4-4"/>',
     "undo": '<path d="M5 6H10a3 3 0 010 6H7M5 6l2.5-2.5M5 6l2.5 2.5"/>',
     "play": '<path d="M5 3.5l7 4.5-7 4.5z"/>',
     "news": '<rect x="2.5" y="3" width="11" height="10" rx="1"/><path d="M5 6h6M5 8.5h6M5 11h3.5"/>',
     "ext": '<path d="M9 3h4v4M13 3L7.5 8.5M11 9.5V13H3V5h3.5"/>',
     "flask": '<path d="M6 2.5h4M6.8 2.5v4L3.5 12.5a1 1 0 00.9 1.5h7.2a1 1 0 00.9-1.5L9.2 6.5v-4"/>',
    }[name]
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>')

def editor_backdrop():
    """A plain Unity editor behind the window: toolbar, Hierarchy, Scene, Inspector, Project."""
    h = ['<div class="ed">',
         '<div class="tb"><span style="color:#D2D2D2;font-weight:600">Cosmic Shore</span><span>File</span><span>Edit</span><span>Assets</span>'
         '<span>GameObject</span><span>Component</span><span>FrogletTools</span><span>Window</span><span>Help</span>'
         '<span style="margin-left:auto;margin-right:auto;display:flex;gap:4px">'
         + ''.join(f'<span style="width:30px;height:22px;background:#3C3C3C;border-radius:3px;display:inline-flex;align-items:center;justify-content:center">{ico(n,12,"#BDBDBD")}</span>' for n in ("play","chev","merge")) +
         '</span><span>bleeding-edge</span></div>',
         '<div class="pnl" style="left:0;top:34px;width:300px;height:640px"><div class="ph"><div class="pt">Hierarchy</div></div>'
         + ''.join(f'<div class="hrow" style="padding-left:{14+ind*14}px">{n}</div>' for ind, n in
                   [(0,"Menu_Main"),(1,"AppManager"),(1,"MenuCamera"),(1,"Cell"),(1,"Canvas - Menu"),(2,"ScreenSwitcher"),(2,"NavBar"),(1,"EventSystem"),(1,"Audio")]) +
         '</div>',
         '<div class="pnl scene" style="left:300px;top:34px;width:1220px;height:640px"><div class="ph" style="background:#282828"><div class="pt off">Scene</div><div class="pt">Game</div></div></div>',
         '<div class="pnl" style="left:1520px;top:34px;width:400px;height:1046px"><div class="ph"><div class="pt">Inspector</div></div>'
         '<div class="hrow" style="padding-left:12px;color:#D2D2D2;font-weight:600;margin-top:8px">ScreenSwitcher</div>'
         + ''.join(f'<div class="hrow" style="padding-left:12px">{n}</div>' for n in ["Transform","Screen Switcher (Script)","Navigate Effects","Canvas Group"]) +
         '</div>',
         '<div class="pnl" style="left:0;top:674px;width:1520px;height:406px"><div class="ph"><div class="pt">Project</div><div class="pt off">Console</div></div>'
         + ''.join(f'<div class="hrow">{n}</div>' for n in ["Assets","  _Scenes","  _Scripts","  _SO_Assets","  _Prefabs","Packages"]) +
         '</div>',
         '<div class="dim"></div></div>']
    return "\n".join(h)

def window_open(x, y, w, h, sub):
    return (f'<div class="win" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<div class="wtab"><div class="pt">{ico("news",13,"#3D99F2")}What\'s New</div>'
            f'<span style="margin-left:auto;margin-right:10px;align-self:center;color:#6E737C;font-size:16px">&#8942;</span></div>'
            f'<div class="ban"><div><div class="t">What\'s new on bleeding-edge</div><div class="s">{sub}</div></div>'
            f'<span style="margin-left:auto" class="muted">{ico("refresh",13)}</span><span class="muted" style="font-size:12px">fetched 2 min ago</span></div>')

def toolbar(extra=""):
    return ('<div class="bar"><div class="seg"><button type="button" class="{{segEss}}" onClick="{{showEss}}">Essentials</button>'
            '<button type="button" class="{{segAll}}" onClick="{{showAll}}">Everything</button>'
            '<button type="button" class="{{segRem}}" onClick="{{showRem}}">Removed {{remCount}}</button></div>'
            f'<span class="muted" style="font-size:12px;margin-left:6px">{{{{countLine}}}}</span>{extra}'
            f'<span style="margin-left:auto" class="search">{ico("search",12)}Search changes</span>'
            '<button type="button" class="eb" onClick="{{markAll}}">'+ico("check",12)+'Mark all new</button></div>')

def page(title, body, logic, w=1920, h=1080):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>{CSS}</style>
</helmet>
<div style="width: {w}px; height: {h}px; position: relative; overflow: hidden; background: #191919; color: #C4C4C4; font-family: Inter, sans-serif">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
{logic}
</script>
</body>
</html>
"""

# ---------- shared logic ----------
LOGIC_HEAD = ("const E = " + json.dumps(E, ensure_ascii=False) + ";\n"
              "const DAYS = " + json.dumps(DAYS) + ";\n"
              "const NEW = " + json.dumps(NEW_IDS) + ";\n"
              "const LAST = " + json.dumps(LAST) + ";\n") + r"""
const KIND = { feat: 'Feature', tune: 'Tuning', fix: 'Fix', tool: 'Tools' };
function ini(n) { return n.slice(0, 1); }
"""
INIT = "  constructor(props) { super(props); this.state = { view: 'ess', marked: { '2387': 1, '2388': 1 }, removed: { '2329': 1 }, open: OPEN, sel: '2403', fixes: {}, place: 'Vessels' }; }\n"
METHODS = r"""
  isNew(e) { return NEW.indexOf(e.id) >= 0; }
  shown(e) {
    const st = this.state, rm = !!st.removed[e.id];
    if (st.view === 'rem') return rm;
    if (rm) return false;
    if (st.view === 'ess') return e.k === 'feat' || e.k === 'tune';
    return true;
  }
  toggle(id) { const m = Object.assign({}, this.state.marked); if (m[id]) delete m[id]; else m[id] = 1; this.setState({ marked: m }); }
  remove(id) { const r = Object.assign({}, this.state.removed); r[id] = 1; this.setState({ removed: r }); }
  restore(id) { const r = Object.assign({}, this.state.removed); delete r[id]; this.setState({ removed: r }); }
  item(e) {
    const st = this.state, mk = !!st.marked[e.id], rm = !!st.removed[e.id], nw = this.isNew(e) && !mk;
    return {
      id: e.id, t: e.t, day: DAYS[e.d], who: e.who, ini: ini(e.who), av: 'av a-' + e.who, title: e.ti, what: e.wt, where: e.wh, place: e.pl,
      tryit: e.tr, hasTry: !!e.tr, hasWhat: !!e.wt, files: e.f + ' files', pr: '#' + e.id,
      kind: KIND[e.k], kcls: 'pill k-' + e.k, isNew: nw, notNew: !nw,
      marked: mk, unmarked: !mk, removed: rm, live: !rm,
      markLabel: mk ? 'Marked' : 'Mark', markCls: mk ? 'eb ok' : 'eb',
      mark: () => this.toggle(e.id), remove: () => this.remove(e.id), restore: () => this.restore(e.id),
      fade: mk ? 'opacity:.62' : ''
    };
  }
  common() {
    const st = this.state;
    const live = E.filter((e) => !st.removed[e.id]);
    const ess = live.filter((e) => e.k === 'feat' || e.k === 'tune');
    const nE = ess.filter((e) => this.isNew(e) && !st.marked[e.id]).length;
    const nF = live.filter((e) => e.k === 'fix' && this.isNew(e) && !st.marked[e.id]).length;
    const nT = live.filter((e) => e.k === 'tool').length;
    const rem = E.filter((e) => st.removed[e.id]).length;
    const line = st.view === 'ess' ? ess.length + ' essentials this week, ' + nT + ' tool changes and the fixes hidden'
      : st.view === 'all' ? live.length + ' changes this week, tools included' : rem + ' removed by you; Restore brings one back';
    return {
      segEss: st.view === 'ess' ? 'on' : '', segAll: st.view === 'all' ? 'on' : '', segRem: st.view === 'rem' ? 'on' : '',
      showEss: () => this.setState({ view: 'ess' }), showAll: () => this.setState({ view: 'all' }), showRem: () => this.setState({ view: 'rem' }),
      remCount: rem ? '(' + rem + ')' : '', countLine: line,
      sub: (nE + nF) ? nE + ' new essentials and ' + nF + ' fixes since you last looked, ' + LAST : 'You are up to date. Last looked ' + LAST,
      markAll: () => { const m = Object.assign({}, st.marked); E.forEach((e) => { if (this.isNew(e)) m[e.id] = 1; }); this.setState({ marked: m }); },
      empty: st.view === 'rem' && rem === 0
    };
  }
"""

# ---------- A: Feed ----------
A_BODY = editor_backdrop() + window_open(250, 70, 1420, 960, "{{sub}}") + toolbar() + r"""
<div class="scroll" style="position:absolute;left:0;right:0;top:128px;bottom:30px;padding:6px 0 20px">
<div style="width:1040px;margin:0 auto">
<sc-for list="{{rows}}" as="r" hint-placeholder-count="12"><div style="display:contents">
<sc-if value="{{r.head}}" hint-placeholder-val="{{ false }}"><div style="display:flex;align-items:center;gap:10px;margin:18px 0 8px"><span class="hd">{{r.label}}</span><span style="flex:1;height:1px;background:#3D4047"></span><span class="muted num" style="font-size:12px">{{r.count}}</span></div></sc-if>
<sc-if value="{{r.card}}" hint-placeholder-val="{{ true }}"><div style="position:relative;background:#383B42;border:1px solid #26282D;border-radius:4px;margin-bottom:8px;padding:12px 14px 12px 18px;{{r.fade}}">
<div style="position:absolute;left:0;top:0;bottom:0;width:3px;background:{{r.stripe}};border-radius:4px 0 0 4px"></div>
<div style="display:flex;align-items:center;gap:8px;font-size:12px">
<sc-if value="{{r.isNew}}" hint-placeholder-val="{{ true }}"><span class="new"></span></sc-if>
<span class="{{r.kcls}}">{{r.kind}}</span><span class="num muted">{{r.t}}</span><span class="{{r.av}}">{{r.ini}}</span><span style="color:#C2C7D1">{{r.who}}</span>
<span style="margin-left:auto;display:flex;gap:6px">
<sc-if value="{{r.live}}" hint-placeholder-val="{{ true }}"><button type="button" class="{{r.markCls}}" onClick="{{r.mark}}">ICHECK{{r.markLabel}}</button><button type="button" class="eb ghost" onClick="{{r.remove}}" aria-label="Remove">IX</button></sc-if>
<sc-if value="{{r.removed}}" hint-placeholder-val="{{ false }}"><button type="button" class="eb" onClick="{{r.restore}}">IUNDORestore</button></sc-if>
</span></div>
<div style="font-size:15px;font-weight:600;color:#EDF0F5;margin-top:8px">{{r.title}}</div>
<sc-if value="{{r.hasWhat}}" hint-placeholder-val="{{ true }}"><div style="font-size:13px;line-height:1.5;color:#B4B9C2;margin-top:4px;max-width:900px">{{r.what}}</div></sc-if>
<div style="display:flex;align-items:center;gap:22px;margin-top:9px">
<span class="where">IPIN{{r.where}}</span>
<sc-if value="{{r.hasTry}}" hint-placeholder-val="{{ true }}"><span class="where" style="color:#8C9198">IFLASK{{r.tryit}}</span></sc-if>
<span class="muted" style="margin-left:auto;font-size:12px;display:inline-flex;gap:5px;align-items:center">IMERGE{{r.pr}} &#183; {{r.files}}</span>
</div></div></sc-if>
<sc-if value="{{r.fixrow}}" hint-placeholder-val="{{ false }}"><button type="button" class="rowb" onClick="{{r.tog}}"><div style="display:flex;align-items:center;gap:8px;height:30px;padding:0 14px;color:#8C9198;font-size:12px;border:1px dashed #44474F;border-radius:4px;margin-bottom:8px"><span style="display:inline-flex">{{r.chev}}</span>{{r.label}}</div></button></sc-if>
<sc-if value="{{r.fixline}}" hint-placeholder-val="{{ false }}"><div style="display:flex;align-items:center;gap:8px;height:32px;padding:0 10px 0 18px;margin:-4px 0 8px;font-size:12.5px;color:#B4B9C2;{{r.fade}}"><sc-if value="{{r.isNew}}" hint-placeholder-val="{{ false }}"><span class="new"></span></sc-if><span class="{{r.kcls}}">{{r.kind}}</span><span class="num muted">{{r.t}}</span><span class="{{r.av}}">{{r.ini}}</span><span>{{r.title}}</span><span class="muted">&#183; {{r.where}}</span><span style="margin-left:auto;display:flex;gap:6px"><button type="button" class="{{r.markCls}}" onClick="{{r.mark}}">{{r.markLabel}}</button><button type="button" class="eb ghost" onClick="{{r.remove}}" aria-label="Remove">IX</button></span></div></sc-if>
</div></sc-for>
<sc-if value="{{empty}}" hint-placeholder-val="{{ false }}"><div class="muted" style="text-align:center;margin-top:80px">Nothing removed.</div></sc-if>
</div></div>
<div class="foot"><span class="new"></span>new since you last looked<span style="margin-left:14px">Mark: you have tried it. Remove: hide it for you only.</span><span style="margin-left:auto">Opens on its own when bleeding-edge has something new &#183; FrogletTools &gt; Testing &gt; What's New</span></div>
</div>
""".replace("ICHECK", ico("check", 12)).replace("IX", ico("x", 12)).replace("IUNDO", ico("undo", 12)).replace("IPIN", ico("pin", 13, "#8C9198")).replace("IFLASK", ico("flask", 13)).replace("IMERGE", ico("merge", 12))

STRIPE = "{ feat: '#3D99F2', tune: '#FABF2E', fix: '#5B6069', tool: '#4A4E57' }"
A_LOGIC = LOGIC_HEAD + r"""
const STRIPE = """ + STRIPE + r""";
class Component extends DCLogic {
""" + INIT.replace('OPEN', '{}') + METHODS + r"""
  renderVals() {
    const st = this.state, c = this.common(), rows = [];
    DAYS.forEach((label, d) => {
      const day = E.filter((e) => e.d === d && this.shown(e));
      const big = day.filter((e) => st.view === 'rem' || e.k !== 'fix');
      const fixes = st.view === 'rem' ? [] : day.filter((e) => e.k === 'fix');
      const hiddenFix = st.view === 'ess' ? E.filter((e) => e.d === d && e.k === 'fix' && !st.removed[e.id]) : [];
      if (!big.length && !fixes.length && !hiddenFix.length) return;
      const fxn = (st.view === 'ess' ? hiddenFix : fixes).length;
      const parts = []; if (big.length) parts.push(big.length + (big.length === 1 ? ' change' : ' changes')); if (fxn) parts.push(fxn + (fxn === 1 ? ' fix' : ' fixes'));
      rows.push({ head: true, label, count: parts.join(', ') });
      big.forEach((e) => rows.push(Object.assign(this.item(e), { card: true, stripe: STRIPE[e.k] })));
      const fx = st.view === 'ess' ? hiddenFix : fixes;
      if (fx.length) {
        const open = !!st.fixes[d];
        rows.push({ fixrow: true, label: (open ? 'Hide ' : 'Show ') + fx.length + (fx.length === 1 ? ' fix' : ' fixes') + ' from this day', chev: open ? '-' : '+',
          tog: () => { const f = Object.assign({}, st.fixes); f[d] = !open; this.setState({ fixes: f }); } });
        if (open) fx.forEach((e) => rows.push(Object.assign(this.item(e), { fixline: true })));
      }
    });
    return Object.assign(c, { rows });
  }
}
"""

# ---------- B: Inbox ----------
B_BODY = editor_backdrop() + window_open(150, 60, 1620, 980, "{{sub}}") + toolbar() + r"""
<div class="scroll" style="position:absolute;left:0;top:128px;bottom:30px;width:560px;border-right:1px solid #26282D;background:#2E3137">
<sc-for list="{{rows}}" as="r" hint-placeholder-count="12"><div style="display:contents">
<sc-if value="{{r.head}}" hint-placeholder-val="{{ false }}"><div class="hd" style="padding:12px 16px 6px">{{r.label}}</div></sc-if>
<sc-if value="{{r.line}}" hint-placeholder-val="{{ true }}"><button type="button" class="rowb" onClick="{{r.pick}}"><div style="position:relative;display:flex;gap:10px;padding:9px 14px 9px 16px;border-bottom:1px solid #2A2D33;background:{{r.bg}};{{r.fade}}">
<div style="position:absolute;left:0;top:0;bottom:0;width:3px;background:{{r.selbar}}"></div>
<div style="width:8px;padding-top:6px"><sc-if value="{{r.isNew}}" hint-placeholder-val="{{ true }}"><span class="new" style="display:block"></span></sc-if></div>
<div style="flex:1;min-width:0">
<div style="display:flex;align-items:center;gap:7px;font-size:12px"><span class="{{r.kcls}}">{{r.kind}}</span><span class="{{r.av}}" style="width:16px;height:16px;font-size:9px">{{r.ini}}</span><span class="muted">{{r.who}} &#183; <span class="num">{{r.t}}</span></span>
<sc-if value="{{r.marked}}" hint-placeholder-val="{{ false }}"><span style="margin-left:auto;color:#29C78F;display:inline-flex">ICHECK</span></sc-if></div>
<div style="font-size:13px;color:{{r.tcol}};font-weight:{{r.tw}};margin-top:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{r.title}}</div>
<div class="muted" style="font-size:12px;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{r.where}}</div>
</div></div></button></sc-if>
</div></sc-for>
<sc-if value="{{empty}}" hint-placeholder-val="{{ false }}"><div class="muted" style="text-align:center;margin-top:60px">Nothing removed.</div></sc-if>
</div>
<div style="position:absolute;left:560px;right:0;top:128px;bottom:30px;padding:26px 34px">
<sc-if value="{{has}}" hint-placeholder-val="{{ true }}">
<div style="display:flex;align-items:center;gap:8px;font-size:12px"><sc-if value="{{d.isNew}}" hint-placeholder-val="{{ true }}"><span class="new"></span><span style="color:#7DBBF7">New</span></sc-if><span class="{{d.kcls}}">{{d.kind}}</span><span class="muted num">{{d.day}}, {{d.t}}</span></div>
<div style="font-size:24px;font-weight:700;color:#EDF0F5;margin-top:10px;line-height:1.25;max-width:900px">{{d.title}}</div>
<div style="display:flex;align-items:center;gap:8px;margin-top:12px;font-size:13px"><span class="{{d.av}}">{{d.ini}}</span><span style="color:#C2C7D1">Pushed by {{d.who}}</span><span class="muted">&#183; merged into bleeding-edge &#183; {{d.pr}} &#183; {{d.files}}</span></div>
<div style="display:flex;gap:8px;margin-top:18px">
<sc-if value="{{d.live}}" hint-placeholder-val="{{ true }}"><button type="button" class="{{d.markCls}}" onClick="{{d.mark}}" style="height:28px;padding:0 14px">ICHECK{{d.markLabel}}</button><button type="button" class="eb" onClick="{{d.remove}}" style="height:28px;padding:0 14px">IXRemove</button></sc-if>
<sc-if value="{{d.removed}}" hint-placeholder-val="{{ false }}"><button type="button" class="eb" onClick="{{d.restore}}" style="height:28px;padding:0 14px">IUNDORestore</button></sc-if>
<button type="button" class="eb ghost" style="height:28px;margin-left:auto">IEXTOpen the pull request</button></div>
<div style="height:1px;background:#3D4047;margin:22px 0"></div>
<div class="hd">What it changes</div>
<div style="font-size:15px;line-height:1.6;color:#C2C7D1;margin-top:8px;max-width:900px">{{d.whatOr}}</div>
<div class="hd" style="margin-top:26px">Where in the game</div>
<div style="display:flex;align-items:center;gap:10px;margin-top:10px;font-size:14px;color:#EDF0F5">IPIN{{d.where}}</div>
<div class="muted" style="font-size:12px;margin-top:4px;padding-left:22px">{{d.place}}</div>
<sc-if value="{{d.hasTry}}" hint-placeholder-val="{{ true }}"><div class="hd" style="margin-top:26px">Try it</div>
<div style="margin-top:10px;background:#383B42;border:1px solid #26282D;border-left:3px solid #3D99F2;border-radius:3px;padding:12px 14px;font-size:14px;color:#C2C7D1;max-width:900px;display:flex;gap:10px;align-items:center">IFLASK{{d.tryit}}</div></sc-if>
</sc-if>
</div>
<div class="foot"><span class="new"></span>new since you last looked<span style="margin-left:14px">Mark: you have tried it. Remove: hide it for you only.</span><span style="margin-left:auto">FrogletTools &gt; Testing &gt; What's New</span></div>
</div>
""".replace("ICHECK", ico("check", 13)).replace("IXRemove", ico("x", 13) + "Remove").replace("IUNDO", ico("undo", 13)).replace("IPIN", ico("pin", 15, "#8C9198")).replace("IFLASK", ico("flask", 15, "#7DBBF7")).replace("IEXT", ico("ext", 13))

B_LOGIC = LOGIC_HEAD + r"""
class Component extends DCLogic {
""" + INIT.replace('OPEN', '{}') + METHODS + r"""
  renderVals() {
    const st = this.state, c = this.common(), rows = [];
    let list = E.filter((e) => this.shown(e));
    if (st.view === 'ess') list = list; // fixes and tools are left out of Essentials
    DAYS.forEach((label, d) => {
      const day = list.filter((e) => e.d === d);
      if (!day.length) return;
      rows.push({ head: true, label });
      day.forEach((e) => {
        const it = this.item(e), on = st.sel === e.id;
        rows.push(Object.assign(it, { line: true, pick: () => this.setState({ sel: e.id }),
          bg: on ? '#3A4250' : 'transparent', selbar: on ? '#3D99F2' : 'transparent',
          tcol: it.isNew ? '#EDF0F5' : '#C2C7D1', tw: it.isNew ? '600' : '500' }));
      });
    });
    const cur = list.find((e) => e.id === st.sel) || list[0];
    const d = cur ? this.item(cur) : null;
    if (d) d.whatOr = cur.wt || cur.ti + '.';
    return Object.assign(c, { rows, has: !!d, d: d || { whatOr: '' } });
  }
}
"""

# ---------- C: By place ----------
PLACES = ["Vessels", "Games", "Menu", "Look", "Tools"]
C_BODY = editor_backdrop() + window_open(250, 70, 1420, 960, "{{sub}}") + toolbar() + r"""
<div style="position:absolute;left:0;top:128px;bottom:30px;width:230px;border-right:1px solid #26282D;background:#2E3137;padding-top:10px">
<sc-for list="{{places}}" as="p" hint-placeholder-count="5"><div style="display:contents"><button type="button" class="rowb" onClick="{{p.jump}}"><div style="display:flex;align-items:center;gap:8px;height:32px;padding:0 14px 0 16px;font-size:13px;background:{{p.bg}};color:{{p.col}};box-shadow:{{p.bar}}"><span>{{p.name}}</span><span style="margin-left:auto" class="num muted">{{p.count}}</span><sc-if value="{{p.hasNew}}" hint-placeholder-val="{{ false }}"><span class="new"></span></sc-if></div></button></div></sc-for>
<div class="muted" style="font-size:12px;line-height:1.5;padding:16px">A place is the swim lane the change touches: a vessel, a game, a menu section or the look.</div>
</div>
<div class="scroll" style="position:absolute;left:230px;right:0;top:128px;bottom:30px;padding:8px 28px 24px">
<sc-for list="{{rows}}" as="r" hint-placeholder-count="12"><div style="display:contents">
<sc-if value="{{r.head}}" hint-placeholder-val="{{ false }}"><div style="display:flex;align-items:baseline;gap:10px;margin:20px 0 8px"><span style="font-size:16px;font-weight:700;color:#EDF0F5">{{r.label}}</span><span class="muted" style="font-size:12px">{{r.count}}</span></div></sc-if>
<sc-if value="{{r.line}}" hint-placeholder-val="{{ true }}"><div style="background:{{r.bg}};border:1px solid #26282D;border-radius:4px;margin-bottom:6px;{{r.fade}}">
<div style="display:flex;align-items:center;gap:10px;height:40px;padding:0 10px 0 6px">
<button type="button" class="rowb" onClick="{{r.tog}}" style="display:flex;align-items:center;gap:10px;flex:1;min-width:0;height:40px">
<span class="muted" style="display:inline-flex;width:16px;justify-content:center">{{r.chev}}</span>
<sc-if value="{{r.isNew}}" hint-placeholder-val="{{ true }}"><span class="new"></span></sc-if>
<span style="font-size:13.5px;font-weight:600;color:#EDF0F5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{r.lead}}</span>
<span class="muted" style="font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{r.title}}</span></button>
<span class="{{r.kcls}}">{{r.kind}}</span><span class="{{r.av}}" title="{{r.who}}">{{r.ini}}</span><span class="num muted" style="font-size:12px;width:84px">{{r.short}}</span>
<sc-if value="{{r.live}}" hint-placeholder-val="{{ true }}"><button type="button" class="{{r.markCls}}" onClick="{{r.mark}}">ICHECK{{r.markLabel}}</button><button type="button" class="eb ghost" onClick="{{r.remove}}" aria-label="Remove">IX</button></sc-if>
<sc-if value="{{r.removed}}" hint-placeholder-val="{{ false }}"><button type="button" class="eb" onClick="{{r.restore}}">IUNDORestore</button></sc-if>
</div>
<sc-if value="{{r.open}}" hint-placeholder-val="{{ false }}"><div style="padding:2px 16px 14px 48px;border-top:1px solid #2A2D33">
<div style="font-size:13px;line-height:1.55;color:#B4B9C2;margin-top:10px;max-width:900px">{{r.whatOr}}</div>
<div style="display:flex;gap:24px;margin-top:10px;font-size:12px"><span class="where">IPIN{{r.where}}</span><sc-if value="{{r.hasTry}}" hint-placeholder-val="{{ true }}"><span class="where" style="color:#8C9198">IFLASK{{r.tryit}}</span></sc-if><span class="muted" style="margin-left:auto">Pushed by {{r.who}} &#183; {{r.day}} {{r.t}} &#183; {{r.pr}}</span></div>
</div></sc-if>
</div></sc-if>
</div></sc-for>
<sc-if value="{{empty}}" hint-placeholder-val="{{ false }}"><div class="muted" style="text-align:center;margin-top:80px">Nothing removed.</div></sc-if>
</div>
<div class="foot"><span class="new"></span>new since you last looked<span style="margin-left:14px">Click a change to open it. Mark: you have tried it. Remove: hide it for you only.</span><span style="margin-left:auto">FrogletTools &gt; Testing &gt; What's New</span></div>
</div>
""".replace("ICHECK", ico("check", 12)).replace("IX", ico("x", 12)).replace("IUNDO", ico("undo", 12)).replace("IPIN", ico("pin", 13, "#8C9198")).replace("IFLASK", ico("flask", 13))

C_LOGIC = LOGIC_HEAD + "const PLACES = " + json.dumps(PLACES) + ";\n" + r"""
const SHORTDAY = ['Today', 'Thu', 'Wed', 'Tue', 'Mon'];
class Component extends DCLogic {
""" + INIT.replace('OPEN', "{ '2403': 1 }") + METHODS + r"""
  renderVals() {
    const st = this.state, c = this.common(), rows = [];
    const list = E.filter((e) => this.shown(e));
    const places = PLACES.map((p) => {
      const n = list.filter((e) => e.pl === p);
      return { name: p, count: n.length ? String(n.length) : '', hasNew: n.some((e) => this.isNew(e) && !st.marked[e.id]),
        bg: st.place === p ? '#3A4250' : 'transparent', col: n.length ? '#EDF0F5' : '#6E737C', bar: st.place === p ? 'inset 3px 0 0 #3D99F2' : 'none',
        jump: () => this.setState({ place: p }) };
    });
    const order = PLACES.slice(PLACES.indexOf(st.place)).concat(PLACES.slice(0, PLACES.indexOf(st.place)));
    order.forEach((p) => {
      const n = list.filter((e) => e.pl === p);
      if (!n.length) return;
      rows.push({ head: true, label: p, count: n.length + (n.length === 1 ? ' change' : ' changes') });
      n.forEach((e) => {
        const it = this.item(e), op = !!st.open[e.id];
        const lead = e.ld;
        rows.push(Object.assign(it, { line: true, open: op, chev: op ? '▾' : '▸', lead, short: SHORTDAY[e.d] + ' ' + e.t,
          bg: op ? '#383B42' : '#33363D', whatOr: e.wt || e.ti + '.',
          tog: () => { const o = Object.assign({}, st.open); if (o[e.id]) delete o[e.id]; else o[e.id] = 1; this.setState({ open: o }); } }));
      });
    });
    return Object.assign(c, { rows, places });
  }
}
"""

# ---------- Compare ----------
def entry_card(variant, state):
    """One entry (Swordfish, #2403) drawn the way an option draws it, in a state: new / marked / removed."""
    mk = state == "marked"; rm = state == "removed"; nw = state == "new"
    dot = '<span class="new"></span>' if nw else ''
    btns = ('<span class="eb">' + ico("undo", 12) + 'Restore</span>') if rm else (
        f'<span class="eb{" ok" if mk else ""}">{ico("check",12)}{"Marked" if mk else "Mark"}</span><span class="eb ghost">{ico("x",12)}</span>')
    fade = "opacity:.62;" if mk else ""
    if variant == "A":
        return (f'<div style="position:relative;background:#383B42;border:1px solid #26282D;border-radius:4px;padding:12px 14px 12px 18px;{fade}">'
                '<div style="position:absolute;left:0;top:0;bottom:0;width:3px;background:#3D99F2;border-radius:4px 0 0 4px"></div>'
                f'<div style="display:flex;align-items:center;gap:8px;font-size:12px">{dot}<span class="pill k-feat">Feature</span><span class="muted">03:08</span><span class="av a-Yash">Y</span><span>Yash</span><span style="margin-left:auto;display:flex;gap:6px">{btns}</span></div>'
                '<div style="font-size:15px;font-weight:600;color:#EDF0F5;margin-top:8px">Swordfish\'s arcade games, with learned AIs</div>'
                '<div style="font-size:12.5px;line-height:1.5;color:#B4B9C2;margin-top:4px">The Time, Charge and Mass-Space games land together, each with an AI learned in that game.</div>'
                f'<div style="display:flex;gap:16px;margin-top:8px;font-size:12px"><span class="where">{ico("pin",12,"#8C9198")}Swordfish, Spearline</span><span class="where muted">{ico("flask",12)}Spearline at I1, then I4</span></div></div>')
    if variant == "B":
        bg = "#3A4250" if not rm else "#2E3137"
        return (f'<div style="position:relative;display:flex;gap:10px;padding:10px 14px 10px 16px;background:{bg};border:1px solid #26282D;border-radius:4px;{fade}">'
                '<div style="position:absolute;left:0;top:0;bottom:0;width:3px;background:#3D99F2"></div>'
                f'<div style="width:8px;padding-top:6px">{dot.replace("class=\"new\"", "class=\"new\" style=\"display:block\"")}</div><div style="flex:1">'
                f'<div style="display:flex;align-items:center;gap:7px;font-size:12px"><span class="pill k-feat">Feature</span><span class="av a-Yash" style="width:16px;height:16px;font-size:9px">Y</span><span class="muted">Yash &#183; 03:08</span>'
                + (f'<span style="margin-left:auto;color:#29C78F;display:inline-flex">{ico("check",13)}</span>' if mk else '') + '</div>'
                f'<div style="font-size:13px;color:#EDF0F5;font-weight:{600 if nw else 500};margin-top:5px">Swordfish\'s arcade games, with learned AIs</div>'
                '<div class="muted" style="font-size:12px;margin-top:2px">Swordfish, Spearline, Riposte, Palisade, Cleave</div>'
                f'<div style="display:flex;gap:6px;margin-top:10px;padding-top:8px;border-top:1px dashed #44474F"><span class="muted" style="font-size:11px;align-self:center">in the detail pane:</span><span style="margin-left:auto;display:flex;gap:6px">{btns}</span></div></div></div>')
    return (f'<div style="background:#383B42;border:1px solid #26282D;border-radius:4px;{fade}"><div style="display:flex;align-items:center;gap:10px;height:40px;padding:0 10px 0 6px">'
            f'<span class="muted" style="width:16px;text-align:center">&#9656;</span>{dot}<span style="font-size:13.5px;font-weight:600;color:#EDF0F5">Swordfish</span>'
            '<span class="muted" style="font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1;min-width:0">arcade games, with learned AIs</span>'
            f'<span class="pill k-feat">Feature</span><span class="av a-Yash">Y</span><span style="display:flex;gap:6px">{btns}</span></div>'
            '<div class="muted" style="font-size:11px;padding:0 0 10px 32px">under Vessels; click opens what, where and try it</div></div>')

def compare_body():
    cols = [("A", "Feed"), ("B", "Inbox (list row)"), ("C", "By place")]
    states = [("new", "New: the blue dot, the change unread"), ("marked", "Marked: tried, the dot gone, the row quieter"), ("removed", "Removed: only under the Removed tab, Restore brings it back")]
    h = ['<div style="position:absolute;inset:0;background:#202124"></div>',
         '<div style="position:absolute;left:60px;top:44px"><div class="lab" style="color:#8C9198">Rev 148 - compare</div><div style="font-size:30px;font-weight:700;color:#EDF0F5;margin-top:6px">The greeting, then one change drawn by each option</div></div>']
    # greeting
    h.append('<div style="position:absolute;left:60px;top:150px;width:560px"><div class="hd">1. Unity opens, bleeding-edge has something new</div>'
             '<div style="margin-top:14px;position:relative;height:390px;border:1px solid #0F0F0F;overflow:hidden" class="scene">'
             '<div style="position:absolute;left:0;right:0;top:0;height:26px;background:#191919;border-bottom:1px solid #0F0F0F"></div>'
             '<div style="position:absolute;inset:26px 0 0 0;background:rgba(0,0,0,.35)"></div>'
             '<div class="win" style="left:70px;top:110px;width:420px;height:186px;border-radius:4px">'
             '<div class="ban" style="height:54px"><div><div class="t" style="font-size:15px">What\'s new on bleeding-edge</div><div class="s">since you last looked, Wed 26 Nov, 16:00</div></div></div>'
             '<div style="padding:14px 18px;font-size:13px;line-height:1.7;color:#C2C7D1">'
             '<div style="display:flex;align-items:center;gap:8px"><span class="new"></span><b style="color:#EDF0F5">2 new essentials</b> Swordfish games, Hangar roles</div>'
             '<div style="display:flex;align-items:center;gap:8px"><span class="new" style="background:#5B6069"></span>3 fixes, 4 tool changes</div></div>'
             '<div style="position:absolute;left:18px;right:18px;bottom:16px;display:flex;gap:8px">'
             '<span class="eb" style="background:#3D99F2;border-color:#3D99F2;color:#fff;height:28px;padding:0 14px">Show me</span><span class="eb" style="height:28px">Later</span>'
             '<span class="muted" style="margin-left:auto;font-size:11px;align-self:center">only when something is new</span></div></div></div>'
             '<div style="font-size:13px;line-height:1.55;color:#B4B9C2;margin-top:14px">The same in all three options. It shows once per editor start, only when an essential or a fix landed since the tester last opened the window; tool-only pushes never greet. Show me opens the window; Later waits for the next start.</div></div>')
    # grid of entry states
    x0, cw = 680, 380
    for i, (k, n) in enumerate(cols):
        h.append(f'<div class="hd" style="position:absolute;left:{x0+i*(cw+20)}px;top:150px;color:#EDF0F5">{k} &#183; {n}</div>')
    for j, (s, sl) in enumerate(states):
        y = 190 + j * 290
        h.append(f'<div style="position:absolute;left:{x0}px;top:{y}px;font-size:12px;color:#8C9198">{sl}</div>')
        for i, (k, n) in enumerate(cols):
            h.append(f'<div style="position:absolute;left:{x0+i*(cw+20)}px;top:{y+24}px;width:{cw}px">{entry_card(k, s)}</div>')
    return "\n".join(h)

COMPARE_LOGIC = "class Component extends DCLogic {\nrenderVals() {\nreturn {};\n}\n}"

def notes_body():
    L = [("Asked (Shombith, 2026-11-28)",
          ['"I want to create a new tester whats new updated or added kind of a tool ... it should be unity editor tool only. When anyone comes the tool should prompt whats new has been added to bleeding edge."',
           '"The tester can mark unmark or remove a report as well. There is no version but time and pushed by whom and what this changes where this changes. Mainly should focus on essentials rather than small bug fixes."']),
         ("The reading drawn here",
          ["An editor window (FrogletTools &gt; Testing &gt; What's New, drawn through FrogletEditorPalette), never in a build. One entry is one merge into bleeding-edge, newest first, with its time, who pushed it, what it changes and where.",
           "Mark means the tester has tried it (the new dot goes). Remove hides the entry for that tester only; the Removed tab brings it back. Both are kept on the tester's own machine (EditorPrefs), nothing is pushed.",
           "Essentials (the default) shows features and tuning. Fixes fold into one line per day, and tool-only changes (skills, docs, Frogma, diagnostics) appear only under Everything."])]
    R = [("Where each field comes from",
          ["Time and who: the merge commit on bleeding-edge, named through Docs/TEAM.json (branches are authored by Claude sessions, so the merger is the person). Kind: the PR title's conventional type (feat, tune, fix; docs, chore, skills and tools scopes are Tools).",
           "What it changes: the PR's first summary line, in plain words. Where: the swim lane the changed paths fall in (lanes.json: a vessel, a game, a menu section). Try it: an optional line in the PR body; the field is left out when the PR has none."]),
         ("Decisions this needs",
          ["Who greets: every person who opens the project, or only those who switch the window on. The board draws every person, once per editor start, only when something is new.",
           "A Try it line in the PR template, so a tester knows where to go. Today no PR carries one; the boards show what the line would give.",
           "A recommends the Feed: everything a tester needs is on the card, and nothing needs a second click."])]
    def col(x, blocks):
        s = [f'<div style="position:absolute;left:{x}px;top:150px;width:860px;font-size:16px;line-height:1.55;color:#C2C7D1">']
        for i, (hd, ps) in enumerate(blocks):
            s.append(f'<div class="hd" style="color:#EDF0F5;font-size:13px;margin:{0 if i==0 else 26}px 0 10px">{hd}</div>')
            s += [f'<p style="margin:0 0 10px">{p}</p>' for p in ps]
        s.append('</div>'); return "".join(s)
    return ('<div style="position:absolute;inset:0;background:#202124"></div>'
            '<div style="position:absolute;left:60px;top:50px"><div class="lab" style="color:#8C9198">Rev 148 - notes</div><div style="font-size:30px;font-weight:700;color:#EDF0F5;margin-top:6px">Tester What\'s New: what was asked, the reading, and what it needs</div></div>'
            + col(60, L) + col(1000, R))

files = {
 "R148A.dc.html": page("Rev 148 A - Feed: one column by day, everything on the card (recommended) - interactive", A_BODY, A_LOGIC),
 "R148B.dc.html": page("Rev 148 B - Inbox: the list on the left, the change in full on the right - interactive", B_BODY, B_LOGIC),
 "R148C.dc.html": page("Rev 148 C - By place: grouped by where in the game it changes - interactive", C_BODY, C_LOGIC),
 "R148Compare.dc.html": page("Rev 148 - the greeting when Unity opens, and one entry drawn by each option: new, marked, removed", compare_body(), COMPARE_LOGIC),
 "R148Notes.dc.html": page("Rev 148 - notes: what was asked, how an entry is found and filtered, what stays local", notes_body(), COMPARE_LOGIC, 1920, 900),
}
for n, s in files.items():
    (OUT / n).write_text(s)
print("wrote", len(files))
