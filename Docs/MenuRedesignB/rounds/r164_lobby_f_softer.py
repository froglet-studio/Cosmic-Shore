#!/usr/bin/env python3
"""Rev 164 - the lobby on Rev 163 F (teams in one press), six softer ways to draw its choices, arcade and arena.
No pilot picker, no Remove button (an x on the AI's seat), Gold on every card that allows three domains.
Usage: python3 r164_lobby_f_softer.py <root> [REV]; writes R<REV>*.dc.html into <root>/project."""
import importlib.util, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("r163", HERE / "r163_lobby_seats_on_a.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

ROOT = pathlib.Path(sys.argv[1]) / "project"
REV = sys.argv[2] if len(sys.argv) > 2 else "164"
IX, IW = m.IX, m.IW

# ---- facts: Skim Race allows three domains and 12 pilots (ArcadeGameSkimRace.asset), so Gold is there ----
A = m.MODES["arcade"]
A["domains"] = ["Jade", "Ruby", "Gold"]
A["max"] = 12
A["sub"] = "Squirrel · lowest time wins · up to 12 pilots · up to three teams"
A["seats"][3]["dom"] = "Gold"


def swap(s, a, b):
    assert a in s, a[:80]
    return s.replace(a, b)


L = m.LOGIC
L = swap(L, "text: on ? '#E6E9FF' : '#747BAD' });\n    const pilots", "text: on ? '#E6E9FF' : '#747BAD', on: on ? '1' : '0' });\n    const pilots")
i, j = L.index("  preset(k) {"), L.index("  inten(n)")
L = L[:i] + r"""  dealt(k, seats) {
    const ds = D.M.domains;
    let n = 0;
    return seats.map(s => {
      if (s.k === 'friend' && k !== 1) return s;
      let dom = s.dom;
      if (k === 0) dom = ds[(n++) % ds.length];
      if (k === 1) dom = s.k === 'ai' || s.k === 'open' ? ds[1] : ds[0];
      if (k === 2) dom = s.k === 'you' ? ds[0] : ds[(n++) % ds.length];
      return Object.assign({}, s, { dom: dom });
    });
  }
  preset(k) { this.put(this.dealt(k, this.state.seats), { preset: k }); }
""" + L[j:]
L = swap(L, "const presets = D.PRESETS.map((n, j) => Object.assign({ name: n, press: () => this.preset(j) }, plate(st.preset === j)));",
         """const presets = D.PRESETS.map((n, j) => {
      const dots = [];
      M.domains.forEach(t => this.dealt(j, st.seats).filter(s => s.dom === t && s.k !== 'open').forEach((s, q) => dots.push({ col: D.DOM[t], ml: q === 0 && dots.length ? '8px' : '0px' })));
      return Object.assign({ name: n, dots: dots, press: () => this.preset(j) }, plate(st.preset === j));
    });""")
L = swap(L, "bx: b[0] + 'px',", "grow: Math.max(filled, 1), onv: on ? '1' : '0', soft: D.DOM[t] + '2E', bx: b[0] + 'px',")
m.LOGIC = L
m.PRESETS[:] = ["Even teams", "Friends vs AI", "Me and the AI vs friends"]

m.HELMET = m.HELMET.replace("</style>", """
.grp{display:flex;flex-wrap:wrap}
.ch{position:relative;box-sizing:border-box;height:34px;padding:0 14px;display:inline-flex;align-items:center;justify-content:center;gap:8px;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--tx);background:none;border:0;margin:0;cursor:pointer;transition:color .2s}
.ch::before,.dt::before,.pc::before{content:"";position:absolute;inset:0;opacity:var(--on);pointer-events:none;transition:opacity .2s}
.ch>*,.dt>*,.pc>*{position:relative}
.ch:focus-visible,.dt:focus-visible,.pc:focus-visible,.rm:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.vb{width:40px;padding:0}
.st-tab .vg,.st-pill .vg,.st-soft .vg{gap:6px;flex-wrap:nowrap}
.st-seg .vg{flex-wrap:nowrap}
.dt{position:relative;box-sizing:border-box;height:46px;padding:0 14px;display:flex;align-items:center;gap:10px;border:0;margin:0;cursor:pointer;background:rgba(0,1,10,.45);color:var(--tx);font:inherit;text-align:left}
.dt::before{background:var(--tint);box-shadow:inset 0 0 0 2px var(--c)}
.dot{width:10px;height:10px;border-radius:3px;background:var(--c);flex:none}
.rm{position:absolute;width:22px;height:22px;border-radius:7px;background:#00041F;box-shadow:inset 0 0 0 1px #747BAD;display:flex;align-items:center;justify-content:center;border:0;padding:0;cursor:pointer}
.pc{position:relative;box-sizing:border-box;flex:1;height:64px;padding:8px 10px;display:flex;flex-direction:column;justify-content:space-between;border:0;margin:0;cursor:pointer;background:rgba(0,1,10,.45);box-shadow:inset 0 0 0 1px #434C89;border-radius:9px;color:var(--tx);font:inherit;text-align:left}
.pc::before{border-radius:9px;background:rgba(0,212,255,.16);box-shadow:inset 0 0 0 1px #00D4FF}
.st-seg .grp{gap:0;padding:3px;border:1px solid #434C89;border-radius:10px;background:rgba(0,1,10,.5);width:max-content;max-width:100%;box-sizing:border-box}
.st-seg .ch{border-radius:7px}.st-seg .ch::before{border-radius:7px;background:rgba(0,212,255,.2);box-shadow:inset 0 0 0 1px #00D4FF}
.st-seg .dt{border-radius:9px;box-shadow:inset 0 0 0 1px #434C89}.st-seg .dt::before{border-radius:9px}
.st-tab .grp{gap:22px}.st-tab .ch{padding:0 2px}.st-tab .ch::before{inset:auto 0 0 0;height:2px;background:#00D4FF}
.st-tab .vb{padding:0}
.st-tab .dt{background:none;padding:0 6px}.st-tab .dt::before{inset:auto 0 0 0;height:3px;background:var(--c);box-shadow:none}
.st-pill .grp{gap:8px}.st-pill .ch{border-radius:17px;box-shadow:inset 0 0 0 1px #434C89}
.st-pill .ch::before{border-radius:17px;background:rgba(0,212,255,.2);box-shadow:inset 0 0 0 1px #00D4FF}
.st-pill .dt{border-radius:23px;box-shadow:inset 0 0 0 1px #434C89;padding:0 18px}.st-pill .dt::before{border-radius:23px}
.st-pill .dot{border-radius:50%}
.st-soft .grp{gap:6px}
.st-soft .ch,.st-soft .dt{background:rgba(34,38,69,.7);clip-path:polygon(5px 0,100% 0,100% calc(100% - 5px),calc(100% - 5px) 100%,0 100%,0 5px)}
.st-soft .ch::before{background:rgba(0,212,255,.26)}
.st-soft .dt::before{box-shadow:none;background:linear-gradient(var(--c),var(--c)) left/4px 100% no-repeat,var(--tint)}
</style>""")


def choices(lst, var):
    return (f'<div class="grp"><sc-for list="{{{{{lst}}}}}" as="{var}" hint-placeholder-count="4">'
            f'<button class="ch" type="button" onClick="{{{{{var}.press}}}}" style="--on:{{{{{var}.on}}}};--tx:{{{{{var}.text}}}}"><span>{{{{{var}.name}}}}</span></button></sc-for></div>')


def domain_tiles():
    return ('<div style="display:flex;gap:8px;flex:1"><sc-for list="{{domains}}" as="t" hint-placeholder-count="3">'
            '<button class="dt" type="button" onClick="{{t.press}}" style="flex:1;--c:{{t.col}};--tint:{{t.soft}};--on:{{t.onv}};--tx:{{t.text}}">'
            '<span class="dot"></span><span class="cap" style="font-size:14px">{{t.name}}</span><span class="num" style="margin-left:auto;font-size:13px;color:#747BAD">{{t.count}}</span></button></sc-for></div>')


def split_bar():
    return ('<div style="display:flex;gap:4px;flex:1"><sc-for list="{{domains}}" as="t" hint-placeholder-count="3">'
            '<button class="dt" type="button" onClick="{{t.press}}" style="flex:{{t.grow}} 1 0;min-width:96px;border-radius:8px;background:{{t.soft}};--c:{{t.col}};--tint:{{t.soft}};--on:{{t.onv}};--tx:{{t.text}}">'
            '<span class="cap" style="font-size:14px">{{t.name}}</span><span class="num" style="margin-left:auto;font-size:13px">{{t.count}}</span></button></sc-for></div>')


def vessel_row():
    return ('<sc-if value="{{card.pickVessel}}" hint-yes>' + m.row("Vessel",
            '<div class="grp vg" style="align-items:center"><sc-for list="{{vessels}}" as="v" hint-placeholder-count="7">'
            '<button class="ch vb" type="button" onClick="{{v.press}}" aria-label="{{v.name}}" style="--on:{{v.on}};--tx:{{v.text}}"><img src="{{v.src}}" alt="" style="width:28px;height:28px;object-fit:contain"></button></sc-for>'
            '<span class="ell" style="margin-left:10px;font-size:14px;width:80px">{{card.vName}}</span></div>') + '</sc-if>')


def card(y, domain_html):
    dom = m.row("Domain", domain_html)
    return (f'<div class="abs" style="left:{IX}px;top:{y}px;width:{IW}px;display:flex;align-items:center;gap:12px">'
            '<span style="width:10px;height:10px;border-radius:3px;background:{{card.col}}"></span><span class="lab" style="color:#E6E9FF">{{card.seatNo}}</span>'
            '<span class="ell" style="font-size:15px;color:#C9CDEA">{{card.name}}</span><span class="cap" style="font-size:11px;color:#747BAD">{{card.role}}</span></div>'
            f'<sc-if value="{{{{card.isAi}}}}" hint-yes><div class="abs rise" style="left:{IX}px;top:{y + 30}px;width:{IW}px">{vessel_row()}{m.row("Difficulty", choices("diffs", "d"))}{dom}</div></sc-if>'
            f'<sc-if value="{{{{card.isYou}}}}" hint-yes><div class="abs rise" style="left:{IX}px;top:{y + 30}px;width:{IW}px">{vessel_row()}{dom}</div></sc-if>'
            f'<sc-if value="{{{{card.isFriend}}}}" hint-yes><div class="abs rise" style="left:{IX}px;top:{y + 44}px;width:{IW}px;font-size:16px;color:#C9CDEA">{{{{card.name}}}} picks their own vessel and team.</div></sc-if>')


def lineup(mode, top):
    """Rev 163's pedestals, with a small x on each AI's seat in place of a Remove button."""
    lu, sw, h = m.lineup(mode, top)
    n = len(m.MODES[mode]["seats"])
    face = 88 if n <= 4 else 62
    fx = (sw - face) // 2
    x = ('<sc-if value="{{s.removable}}" hint-yes><button class="rm" type="button" onClick="{{s.remove}}" aria-label="Take this AI out" '
         f'style="left:{fx + face - 14}px;top:0"><svg width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="M1 1l8 8M9 1L1 9" stroke="#E6E9FF" stroke-width="1.6"/></svg></button></sc-if>')
    return swap(lu, "</div></sc-for>", x + "</div></sc-for>"), sw, h


def option(mode, style, presets_html, ph, domain_html):
    """F's order: team set-ups, the lineup, the picked seat's card."""
    top = 322 + ph + 14
    lu, sw, h = lineup(mode, top)
    y = top + h + 6
    inner = (m.pilots_head() + f'<div class="abs" style="left:{IX}px;top:322px;width:{IW}px">{presets_html}</div>' + lu
             + f'<div class="abs" style="left:{IX}px;top:{y}px;width:{IW}px;height:1px;background:#222645"></div>' + card(y + 14, domain_html))
    body = f'<div class="abs st-{style}" style="inset:0">{m.shell(mode, inner)}</div>'
    return body, {"pos": [[i * sw, 0] for i in range(len(m.MODES[mode]["seats"]))]}


PRESET_CARDS = ('<div style="display:flex;gap:8px"><sc-for list="{{presets}}" as="q" hint-placeholder-count="3">'
                '<button class="pc" type="button" onClick="{{q.press}}" style="--on:{{q.on}};--tx:{{q.text}}">'
                '<span style="display:flex;gap:3px;height:12px"><sc-for list="{{q.dots}}" as="o" hint-placeholder-count="4"><span style="width:12px;height:12px;border-radius:4px;background:{{o.col}};margin-left:{{o.ml}}"></span></sc-for></span>'
                '<span class="cap" style="font-size:11px;letter-spacing:.06em">{{q.name}}</span></button></sc-for></div>')

OPTIONS = [
    ("A", "Segmented: each choice is one soft bar, the picked part lit (recommended)", lambda mo: option(mo, "seg", choices("presets", "q"), 42, domain_tiles())),
    ("B", "Underline: no boxes at all, the picked word underlined like the top nav", lambda mo: option(mo, "tab", choices("presets", "q"), 34, domain_tiles())),
    ("C", "Pills: fully rounded capsules", lambda mo: option(mo, "pill", choices("presets", "q"), 34, domain_tiles())),
    ("D", "Soft chips: a small cut corner, filled, no outline", lambda mo: option(mo, "soft", choices("presets", "q"), 34, domain_tiles())),
    ("E", "Team cards: each set-up is a small card that shows its teams as coloured dots", lambda mo: option(mo, "seg", PRESET_CARDS, 64, domain_tiles())),
    ("F", "Split bar: the domain is one bar split by team size, press a part to move the seat", lambda mo: option(mo, "tab", choices("presets", "q"), 34, split_bar())),
]


def notes():
    def col(x, title, items):
        return (f'<div class="abs" style="left:{x}px;top:140px;width:560px"><div class="lab" style="color:#E6E9FF">{title}</div>'
                + ''.join(f'<div style="margin-top:12px;font-size:17px;line-height:1.5;color:#C9CDEA">{t}</div>' for t in items) + '</div>')
    body = ('<div class="abs" style="left:0;top:0;width:1920px;height:900px;background:radial-gradient(1200px 700px at 50% 30%,#0A1040 0%,#00041F 60%,#00010A 100%)"></div>'
            f'<div class="abs" style="left:70px;top:50px;font-size:36px">Rev {REV} notes - F kept, its choices drawn softer, six ways</div>' +
            col(70, "Asked", [
                "Shombith, 2026-12-02, on Rev 163: \"I like F but not the pilots part and the remove button thats weird and why is there no gold tab? I still dont know its too hard edges the buttons its too weird.\" and \"Create 6 more\".",
                "Read as: keep F (team set-ups, the lineup, the seat's card); drop the row that picks an AI's pilot; drop the Remove button; show Gold; soften the choice buttons.",
                "Gold was missing by mistake: Skim Race allows three domains and 12 pilots. Every arcade board now has Jade, Ruby and Gold."]) +
            col(680, "What changed on every board", [
                "No pilot picker: the match deals the AI's pilot, as the game does today.",
                "No Remove button: a small x sits on each AI's seat.",
                "The seat card is Vessel (arena), Difficulty and Domain, nothing else.",
                "The six differ only in how a choice is drawn: A segmented, B underline, C pills, D soft chips, E team cards with dots, F a split bar for the domain."]) +
            col(1290, "Against the style guide", [
                "The style guide says nothing is rounded (the corner sliver everywhere). A, C and E round their corners, so picking one changes that rule for choice controls. B, D and F keep it.",
                "START and Back stay the kit's buttons on every board.",
                "Awaiting a pick."]))
    return m.page(f"Rev {REV} - notes: what was asked, what changed, the style guide", body, None, None, 1920, 900, logic=False)


if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    for key, title, fn in OPTIONS:
        for mode in ("arcade", "arena"):
            body, lay = fn(mode)
            tag = "Arcade" if mode == "arcade" else "Arena"
            (ROOT / f"R{REV}{key}{tag}.dc.html").write_text(m.page(f"Rev {REV} {key} {tag} - {title} - interactive", body, mode, lay))
    (ROOT / f"R{REV}Notes.dc.html").write_text(notes())
    print("wrote", len(OPTIONS) * 2 + 1, "boards for Rev", REV)
