#!/usr/bin/env python3
"""Rev 169 - The reward popup (2026-12-08): one popup that can open anywhere in the app shell, four ways.

Usage: python3 r169_reward_popup.py <root> <rev>
Writes R<rev>Compare, A, B, C, D and Notes into <root>/project. The kit (helmet, the Home backdrop, the sea
lines, the hub band, page()) is Rev 101's, lifted as Rev 121 does, so the look matches the menu boards picked.

Shombith (2026-12-08): no real rewards are shown until he says so, so every reward is a PLACEHOLDER: one per
rarity (Common, Rare, Epic, Legendary), each with a drawn emblem that grows richer with its rarity. Rarity has no
colour token, so it is told by pips, halo rings, the emblem and the size of the reveal, never by colour. Rewards
are granted when the popup closes (Continue); there is no Claim step.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
root, REV = sys.argv[1], sys.argv[2]
_src = open(os.path.join(HERE, 'r101_quests.py')).read()
_src = _src[:_src.index('# ---------- A: the star chart')]
_src = _src.replace("'..', 'board')", "'..', 'board-v1')")  # R90Quests lives in the archive copy since v2
sys.argv = [sys.argv[0], root]
exec(_src)  # STYLE, BACKDROP, HUB, page, SOFT_LINE, out

STYLE += (
    '.win{background:rgba(0,4,31,.96)}\n'
    '.edge{background:#434C89;padding:1px;box-sizing:border-box}\n'
    '.body{font-size:18px;line-height:1.5;color:#B8C0F0}\n'
    '@keyframes rise{from{transform:translateY(18px);opacity:0}to{transform:none;opacity:1}}\n'
    '@keyframes slideL{from{transform:translateX(90px);opacity:0}to{transform:none;opacity:1}}\n'
    '@keyframes drop{from{transform:translateY(-24px);opacity:0}to{transform:none;opacity:1}}\n'
    '.rise{animation:rise .45s cubic-bezier(.22,1,.36,1) both}\n'
    '.drop{animation:drop .5s cubic-bezier(.22,1,.36,1) both}\n'
    '.tileIn{animation:slideL .6s cubic-bezier(.22,1,.36,1) both}\n'
    '.ease{transition:opacity .5s cubic-bezier(.22,1,.36,1),transform .5s cubic-bezier(.22,1,.36,1)}\n'
    '.flipbox{perspective:1400px}\n'
    '.flip{position:absolute;inset:0;transform-style:preserve-3d;transition:transform .8s cubic-bezier(.34,1.3,.64,1)}\n'
    '.face{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden}\n'
    '.back{transform:rotateY(180deg)}\n'
)

HOME = BACKDROP + HUB
NOLOGIC = '\nclass Component extends DCLogic {\nrenderVals() {\nreturn {};\n}\n}\n'

# ---------- the placeholder rewards: one per rarity (no real reward is named until Shombith says so) ----------
RARITY = ['Common', 'Rare', 'Epic', 'Legendary']
REW = [{'r': k, 'rarity': RARITY[k], 'name': RARITY[k] + ' reward', 'kind': 'Placeholder', 'amt': ['x 200', 'x 1', 'x 1', 'x 1'][k]}
       for k in range(4)]
SOURCE = {'kicker': 'Skim Race', 'result': 'First place'}


def emblem(r, size):
    """The placeholder art: a cut diamond that gains facets, a second ring and rays as its rarity rises (static SVG)."""
    c, s = size / 2, size / 2 * 0.78
    top, bot, l, rgt = (c, c - s), (c, c + s), (c - s * 0.72, c - s * 0.18), (c + s * 0.72, c - s * 0.18)
    p = lambda *pts: ' '.join('%.1f,%.1f' % q for q in pts)
    g = ['<polygon points="%s" fill="rgba(230,233,255,.06)" stroke="#E6E9FF" stroke-width="2"></polygon>' % p(top, rgt, bot, l),
         '<polyline points="%s" fill="none" stroke="#E6E9FF" stroke-opacity=".7" stroke-width="1.5"></polyline>' % p(l, rgt)]
    if r >= 1:
        g.append('<polyline points="%s" fill="none" stroke="#E6E9FF" stroke-opacity=".55" stroke-width="1.2"></polyline>'
                 % p(l, (c - s * 0.26, c - s * 0.18), top, (c + s * 0.26, c - s * 0.18), rgt))
    if r >= 2:
        g.append('<polyline points="%s" fill="none" stroke="#E6E9FF" stroke-opacity=".45" stroke-width="1.2"></polyline>'
                 % p((c - s * 0.26, c - s * 0.18), bot, (c + s * 0.26, c - s * 0.18)))
        k = s * 1.12
        g.append('<polygon points="%s" fill="none" stroke="#E6E9FF" stroke-opacity=".35" stroke-width="1"></polygon>'
                 % p((c, c - k), (c + k * .78, c - k * .12), (c, c + k), (c - k * .78, c - k * .12)))
    if r >= 3:
        for a in range(8):
            import math
            t = a * math.pi / 4
            x0, y0 = c + math.cos(t) * s * 1.22, c + math.sin(t) * s * 1.22
            x1, y1 = c + math.cos(t) * s * (1.42 if a % 2 == 0 else 1.32), c + math.sin(t) * s * (1.42 if a % 2 == 0 else 1.32)
            g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#E6E9FF" stroke-opacity=".6" stroke-width="1.5"></line>' % (x0, y0, x1, y1))
    return ('<svg width="%d" height="%d" viewBox="0 0 %d %d" aria-hidden="true" style="overflow:visible">' % (size, size, size, size)
            + ''.join(g) + '</svg>')


def pips(r, size=10, gap=8):
    return ('<span style="display:inline-flex;gap:%dpx;align-items:center">' % gap
            + ''.join('<span class="dia" style="width:%dpx;height:%dpx;%s"></span>'
                      % (size, size, 'background:#E6E9FF' if k <= r else 'border:1.5px solid #434C89') for k in range(4))
            + '</span>')


# each reward's emblem at the sizes the boards use, carried as static markup chosen by sc-if (no innerHTML)
def emblem_switch(field, size):
    return ''.join('<sc-if value="{{%s.e%d}}" hint-placeholder-val="{{ %s }}">%s</sc-if>'
                   % (field, k, 'true' if k == 2 else 'false', emblem(k, size)) for k in range(4))


def pips_switch(field, size=10, gap=8):
    return ''.join('<sc-if value="{{%s.e%d}}" hint-placeholder-val="{{ %s }}">%s</sc-if>'
                   % (field, k, 'true' if k == 2 else 'false', pips(k, size, gap)) for k in range(4))


COMMON_JS = '''
const REW = %s;
const SRC = %s;
const flags = (r) => ({ e0: r === 0, e1: r === 1, e2: r === 2, e3: r === 3 });
''' % (json.dumps(REW), json.dumps(SOURCE))

SCRIM = ('<div class="abs" aria-hidden="true" style="left:0;top:84px;width:1920px;height:996px;'
         'background:radial-gradient(ellipse 50%% 60%% at 50%% 45%%,rgba(34,38,69,.80),rgba(0,1,10,.94) 70%%);opacity:{{%s}};'
         'transition:opacity .5s ease;pointer-events:none"></div>')

TOAST = ('<sc-if value="{{done.show}}" hint-placeholder-val="{{ false }}">'
         '<div class="abs drop" role="status" style="left:610px;top:112px;width:700px;height:60px;display:flex;align-items:center;justify-content:center;gap:22px">'
         '<div class="abs soft" style="inset:0"></div><span style="position:relative;font-size:18px">4 rewards added</span>'
         '<button class="pick cap" type="button" onClick="{{done.again}}" style="position:relative;font-size:14px;color:#747BAD">Show again (board)</button></div></sc-if>')
TOAST_JS = '''
  const done = { show: !!st.closed, again: () => this.setState(Object.assign({}, INIT)) };'''

HEADER = ('<div class="abs" style="left:0;right:0;top:%dpx;display:flex;flex-direction:column;align-items:center;gap:8px;pointer-events:none">'
          '<span class="lab">%s &#160;&#183;&#160; %s</span><span style="font-size:40px">Rewards</span></div>')


# ---------- A: Halo - one reward at a time on a stage of light rings ----------
def board_a():
    rings = ''.join('<circle cx="320" cy="320" r="%d" fill="none" stroke="#E6E9FF" stroke-width="1.2" style="opacity:{{ring.o%d}};transition:opacity .8s ease"></circle>'
                    % (190 + 34 * k, k) for k in range(4))
    stage = ('<sc-for list="{{stage}}" as="s" hint-placeholder-count="4">'
             '<div class="abs" style="left:0;top:0;width:1920px;height:1080px;pointer-events:none;opacity:{{s.op}};transform:{{s.tf}};'
             'transition:opacity {{s.dur}} cubic-bezier(.22,1,.36,1),transform {{s.dur}} cubic-bezier(.34,1.4,.64,1)">'
             # the burst: a ring thrown outward on Epic and Legendary
             '<div class="abs" style="left:660px;top:170px;width:600px;height:600px;border-radius:50%;box-shadow:inset 0 0 0 2px #E6E9FF;'
             'opacity:{{s.bo}};transform:scale({{s.bs}});transition:{{s.bt}}"></div>'
             '<div class="abs" style="left:780px;top:290px;width:360px;height:360px;display:flex;align-items:center;justify-content:center">'
             + emblem_switch('s', 300) +
             '</div>'
             '<div class="abs" style="left:560px;width:800px;top:790px;display:flex;flex-direction:column;align-items:center;gap:10px">'
             '<span class="lab">{{s.kind}} &#160;&#183;&#160; {{s.amt}}</span><span style="font-size:{{s.nameSize}}">{{s.name}}</span>'
             '<span style="display:flex;gap:14px;align-items:center;margin-top:4px">' + pips_switch('s') +
             '<span class="lab" style="color:#E6E9FF">{{s.rarity}}</span></span></div></div></sc-for>')
    queue = ('<div class="abs" style="left:64px;bottom:40px;display:flex;gap:14px;align-items:center">'
             '<sc-for list="{{queue}}" as="q" hint-placeholder-count="4">'
             '<button class="pick" type="button" aria-label="{{q.label}}" onClick="{{q.pick}}" style="position:relative;width:72px;height:72px;'
             'display:flex;align-items:center;justify-content:center;box-shadow:inset 0 0 0 1px #434C89;opacity:{{q.op}};transition:opacity .4s ease">'
             + emblem_switch('q', 44) +
             '<span class="abs" style="left:0;right:0;bottom:-10px;height:2px;background:{{q.under}}"></span></button></sc-for>'
             '<span class="lab num" style="margin-left:10px">{{count}}</span></div>')
    buttons = ('<div class="abs" style="right:64px;bottom:40px;display:flex;gap:18px">'
               '<sc-if value="{{more}}" hint-placeholder-val="{{ true }}">'
               '<button class="btn soft" type="button" onClick="{{skip}}" style="width:220px"><span class="kc">X</span>Show all</button>'
               '<button class="btn soft" type="button" onClick="{{next}}" style="width:220px"><span class="kc">A</span>Next</button></sc-if>'
               '<sc-if value="{{last}}" hint-placeholder-val="{{ false }}">'
               '<button class="btn softcta" type="button" onClick="{{close}}" style="width:260px"><span class="kc">A</span>Continue</button></sc-if></div>')
    all_row = ('<sc-if value="{{showAll}}" hint-placeholder-val="{{ false }}"><div class="abs rise" style="left:0;right:0;top:300px;display:flex;justify-content:center;gap:56px">'
               '<sc-for list="{{all}}" as="a" hint-placeholder-count="4"><div style="width:260px;display:flex;flex-direction:column;align-items:center;gap:14px">'
               '<div style="width:220px;height:220px;display:flex;align-items:center;justify-content:center">' + emblem_switch('a', 180) + '</div>'
               '<span class="lab">{{a.kind}} &#160;&#183;&#160; {{a.amt}}</span><span style="font-size:24px">{{a.name}}</span>'
               + pips_switch('a') + '</div></sc-for></div></sc-if>')
    body = (HOME + (SCRIM % 'scrimOp')
            + '<sc-if value="{{open}}" hint-placeholder-val="{{ true }}"><section role="dialog" aria-label="Rewards" class="abs rise" style="left:0;top:0;width:1920px;height:1080px">'
            + (HEADER % (118, '{{src.kicker}}', '{{src.result}}'))
            + '<sc-if value="{{one}}" hint-placeholder-val="{{ true }}">'
            '<svg class="abs" width="640" height="640" aria-hidden="true" style="left:640px;top:150px">' + rings + '</svg>'
            + stage + '</sc-if>' + all_row + queue + buttons + '</section></sc-if>' + TOAST)
    logic = COMMON_JS + '''
const INIT = { i: 0, all: false, closed: false };
class Component extends DCLogic {
constructor(p) { super(p); this.state = Object.assign({}, INIT); }
renderVals() {
  const st = this.state, i = st.i, n = REW.length, cur = REW[i];
  const big = (r) => r >= 2;
  const stage = REW.map((w, k) => { const on = k === i && !st.all;
    return Object.assign({ kind: w.kind, amt: w.amt, name: w.name, rarity: w.rarity,
      nameSize: w.r === 3 ? '56px' : w.r === 2 ? '48px' : '40px',
      op: on ? 1 : 0, dur: big(w.r) ? '.9s' : '.45s',
      tf: on ? 'none' : k < i ? 'translateX(-140px) scale(.9)' : (big(w.r) ? 'scale(.55)' : 'translateX(140px) scale(.9)'),
      bo: on && big(w.r) ? 0 : (big(w.r) ? 0.9 : 0), bs: on && big(w.r) ? (w.r === 3 ? 2.1 : 1.6) : 0.5,
      bt: on && big(w.r) ? 'transform 1.4s cubic-bezier(.22,1,.36,1),opacity 1.4s ease' : 'none' }, flags(w.r)); });
  const ring = { o0: 0.5, o1: cur.r >= 1 ? 0.38 : 0.06, o2: cur.r >= 2 ? 0.26 : 0.06, o3: cur.r >= 3 ? 0.16 : 0.06 };
  const queue = REW.map((w, k) => Object.assign({ label: w.name, op: st.all || k <= i ? 1 : 0.3,
    under: !st.all && k === i ? '#00D4FF' : 'rgba(0,0,0,0)', pick: () => { if (k <= i || st.all) this.setState({ i: k, all: false }); } }, flags(w.r)));
  const all = REW.map((w) => Object.assign({ kind: w.kind, amt: w.amt, name: w.name }, flags(w.r)));
  const last = st.all || i === n - 1;
  return { src: SRC, stage, ring, queue, all, open: !st.closed, one: !st.all, showAll: st.all,
    scrimOp: st.closed ? 0 : 1, count: st.all ? n + ' rewards' : (i + 1) + ' of ' + n, more: !last, last,
    next: () => this.setState({ i: Math.min(i + 1, n - 1) }), skip: () => this.setState({ all: true, i: n - 1 }),
    close: () => this.setState({ closed: true }), done: { show: !!st.closed, again: () => this.setState(Object.assign({}, INIT)) } };
}
}
'''
    return page('Rev %s A - Halo: one reward at a time on a stage of light rings, bigger reveals for Epic and Legendary (recommended) - interactive' % REV,
                body, logic)


# ---------- B: Drawer - every reward in one side drawer, each row slides open ----------
def board_b():
    rows = ('<sc-for list="{{rows}}" as="w" hint-placeholder-count="4">'
            '<div style="position:relative;height:{{w.h}};overflow:hidden;transition:height .32s cubic-bezier(.22,1,.36,1);'
            'background:{{w.bg}};box-shadow:{{w.edge}}">'
            '<button class="pick" type="button" aria-expanded="{{w.exp}}" onClick="{{w.pick}}" style="position:absolute;inset:0"></button>'
            '<div style="position:relative;pointer-events:none;height:96px;display:flex;align-items:center;gap:22px;padding:0 24px">'
            '<span style="width:64px;height:64px;display:flex;align-items:center;justify-content:center;flex:none">' + emblem_switch('w', 52) + '</span>'
            '<span style="display:flex;flex-direction:column;gap:6px;flex:1"><span style="font-size:22px">{{w.name}}</span>'
            '<span class="lab">{{w.kind}} &#160;&#183;&#160; {{w.amt}}</span></span>'
            '<span style="display:flex;flex-direction:column;align-items:flex-end;gap:8px">' + pips_switch('w', 9, 6)
            + '<span class="lab">{{w.rarity}}</span></span></div>'
            '<div style="position:relative;pointer-events:none;height:220px;display:flex;align-items:center;justify-content:center;opacity:{{w.dop}};transition:opacity .4s ease">'
            '<div class="abs" style="inset:0 24px 20px;background:radial-gradient(ellipse 50% 60% at 50% 50%,rgba(117,143,251,.16),rgba(117,143,251,0) 70%)"></div>'
            + emblem_switch('w', 170) + '</div></div></sc-for>')
    drawer = ('<aside aria-label="Rewards" class="abs" style="left:1300px;top:84px;width:620px;height:996px;transform:{{drawer}};'
              'transition:transform .32s cubic-bezier(.22,1,.36,1)">'
              '<div class="abs win" style="inset:0;box-shadow:inset 1px 0 0 #434C89"></div>'
              '<div class="abs" style="left:40px;right:40px;top:36px;display:flex;justify-content:space-between;align-items:flex-end">'
              '<span style="display:flex;flex-direction:column;gap:8px"><span class="lab">{{src.kicker}} &#160;&#183;&#160; {{src.result}}</span>'
              '<span style="font-size:34px">Rewards</span></span><span class="lab num" style="color:#E6E9FF">4 new</span></div>'
              '<div class="abs" style="left:40px;right:40px;top:150px;display:flex;flex-direction:column;gap:12px">' + rows + '</div>'
              '<div class="abs" style="left:40px;right:40px;bottom:40px;display:flex;flex-direction:column;gap:14px">'
              '<span style="font-size:15px;color:#747BAD;text-align:center">Added to your account when you continue.</span>'
              '<button class="btn softcta" type="button" onClick="{{close}}" style="width:100%"><span class="kc">A</span>Continue</button></div></aside>')
    body = (HOME + '<div class="abs" aria-hidden="true" style="left:0;top:84px;width:1300px;height:996px;background:rgba(0,1,10,.45);opacity:{{scrimOp}};transition:opacity .32s ease"></div>'
            + drawer + TOAST)
    logic = COMMON_JS + '''
const INIT = { sel: 3, closed: false };
class Component extends DCLogic {
constructor(p) { super(p); this.state = Object.assign({}, INIT); }
renderVals() {
  const st = this.state;
  const rows = REW.map((w, k) => { const on = k === st.sel;
    return Object.assign({ name: w.name, kind: w.kind, amt: w.amt, rarity: w.rarity, h: on ? '336px' : '96px',
      dop: on ? 1 : 0, exp: on ? 'true' : 'false', bg: on ? 'rgba(34,38,69,.55)' : 'rgba(0,4,31,.4)',
      edge: on ? 'inset 2px 0 0 #00D4FF' : 'inset 0 0 0 1px #222645', pick: () => this.setState({ sel: on ? -1 : k }) }, flags(w.r)); });
  return { src: SRC, rows, drawer: st.closed ? 'translateX(640px)' : 'none', scrimOp: st.closed ? 0 : 1,
    close: () => this.setState({ closed: true }), done: { show: !!st.closed, again: () => this.setState(Object.assign({}, INIT)) } };
}
}
'''
    return page('Rev %s B - Drawer: every reward in one side drawer over Home, each row slides open - interactive' % REV, body, logic)


# ---------- C: Cards - the rewards dealt face down, rarity on the back, turned over one by one ----------
def board_c():
    card = ('<sc-for list="{{cards}}" as="c" hint-placeholder-count="4">'
            '<div class="flipbox" style="position:relative;width:320px;height:{{c.h}};align-self:flex-end">'
            '<div class="flip" style="transform:{{c.rot}}">'
            # front (the reward)
            '<div class="face" style="display:flex;flex-direction:column">'
            '<div class="abs sl edge" style="inset:0"><div class="sl win" style="width:100%;height:100%"></div></div>'
            '<div style="position:relative;flex:1;display:flex;align-items:center;justify-content:center;'
            'background:radial-gradient(ellipse 60% 55% at 50% 50%,rgba(117,143,251,.18),rgba(117,143,251,0) 70%)">' + emblem_switch('c', 190) + '</div>'
            '<div style="position:relative;padding:0 26px 28px;display:flex;flex-direction:column;gap:8px">'
            '<span class="lab">{{c.kind}} &#160;&#183;&#160; {{c.amt}}</span><span style="font-size:26px">{{c.name}}</span>'
            '<span style="display:flex;gap:12px;align-items:center">' + pips_switch('c', 9, 6) + '<span class="lab" style="color:#E6E9FF">{{c.rarity}}</span></span></div></div>'
            # back (face down: the rarity is known before the turn)
            '<div class="face back"><div class="abs sl edge" style="inset:0"><div class="sl" style="width:100%;height:100%;background:linear-gradient(180deg,#14183A,#00041F)"></div></div>'
            '<div class="abs" style="inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px">'
            '<span class="dia" style="width:64px;height:64px;border:1.5px solid #747BAD"></span>'
            '<span style="display:flex;flex-direction:column;align-items:center;gap:10px">' + pips_switch('c', 9, 6)
            + '<span class="lab">{{c.rarity}}</span></span></div></div>'
            '</div><button class="pick" type="button" aria-label="Turn over" onClick="{{c.turn}}" style="position:absolute;inset:0"></button></div></sc-for>')
    body = (HOME + (SCRIM % 'scrimOp')
            + '<sc-if value="{{open}}" hint-placeholder-val="{{ true }}"><section role="dialog" aria-label="Rewards" class="abs rise" style="left:0;top:0;width:1920px;height:1080px">'
            + (HEADER % (118, '{{src.kicker}}', '{{src.result}}'))
            + '<div class="abs" style="left:0;right:0;top:250px;height:520px;display:flex;justify-content:center;align-items:flex-end;gap:40px">' + card + '</div>'
            '<span class="abs lab num" style="left:0;right:0;top:810px;text-align:center">{{count}}</span>'
            '<div class="abs" style="right:64px;bottom:40px;display:flex;gap:18px">'
            '<sc-if value="{{more}}" hint-placeholder-val="{{ true }}">'
            '<button class="btn soft" type="button" onClick="{{all}}" style="width:240px"><span class="kc">X</span>Turn all</button>'
            '<button class="btn soft" type="button" onClick="{{next}}" style="width:220px"><span class="kc">A</span>Turn</button></sc-if>'
            '<sc-if value="{{last}}" hint-placeholder-val="{{ false }}">'
            '<button class="btn softcta" type="button" onClick="{{close}}" style="width:260px"><span class="kc">A</span>Continue</button></sc-if></div>'
            '</section></sc-if>' + TOAST)
    logic = COMMON_JS + '''
const INIT = { up: [false, false, false, false], closed: false };
class Component extends DCLogic {
constructor(p) { super(p); this.state = { up: INIT.up.slice(), closed: false }; }
renderVals() {
  const st = this.state, up = st.up, n = REW.length, shown = up.filter((x) => x).length;
  const turn = (k) => { const u = up.slice(); u[k] = true; this.setState({ up: u }); };
  const cards = REW.map((w, k) => Object.assign({ name: w.name, kind: w.kind, amt: w.amt, rarity: w.rarity,
    h: (420 + 30 * w.r) + 'px', rot: up[k] ? 'none' : 'rotateY(180deg)', turn: () => turn(k) }, flags(w.r)));
  const nextK = up.indexOf(false);
  return { src: SRC, cards, open: !st.closed, scrimOp: st.closed ? 0 : 1, count: shown + ' of ' + n + ' turned',
    more: shown < n, last: shown === n, next: () => { if (nextK >= 0) turn(nextK); },
    all: () => this.setState({ up: [true, true, true, true] }), close: () => this.setState({ closed: true }),
    done: { show: !!st.closed, again: () => this.setState({ up: [false, false, false, false], closed: false }) } };
}
}
'''
    return page('Rev %s C - Cards: the rewards dealt face down, rarity on the back, turned over one by one - interactive' % REV, body, logic)


# ---------- D: Band - a toast that opens into a band across the screen, the rewards sliding in ----------
def board_d():
    toast = ('<sc-if value="{{toast}}" hint-placeholder-val="{{ true }}">'
             '<div class="abs drop" role="status" style="left:600px;top:116px;width:720px;height:72px;display:flex;align-items:center;gap:22px;padding:0 14px 0 28px;box-sizing:border-box">'
             '<div class="abs soft" style="inset:0"></div>'
             '<span style="position:relative;width:34px;height:34px;display:flex;align-items:center;justify-content:center">' + emblem(0, 30) + '</span>'
             '<span style="position:relative;flex:1;font-size:19px">4 rewards from {{src.kicker}}</span>'
             '<button class="btn sm soft" type="button" onClick="{{later}}" style="position:relative;width:140px"><span class="kc">B</span>Later</button>'
             '<button class="btn sm softcta" type="button" onClick="{{openIt}}" style="position:relative;width:140px"><span class="kc">A</span>Open</button></div></sc-if>')
    badge = ('<sc-if value="{{badge}}" hint-placeholder-val="{{ false }}">'
             '<button class="pick abs rise" type="button" onClick="{{openIt}}" style="right:40px;top:104px;height:44px;display:flex;align-items:center;gap:12px;padding:0 18px;box-shadow:inset 0 0 0 1px #747BAD;background:rgba(0,4,31,.78)">'
             + emblem(0, 22) + '<span class="cap" style="font-size:14px">Rewards</span><span class="num" style="font-size:16px">4</span></button></sc-if>')
    tiles = ('<sc-for list="{{tiles}}" as="t" hint-placeholder-count="4">'
             '<div class="tileIn" style="position:relative;width:312px;height:400px;animation-delay:{{t.delay}};animation-duration:{{t.dur}}">'
             '<div class="abs sl edge" style="inset:0"><div class="sl" style="width:100%;height:100%;background:linear-gradient(180deg,rgba(34,38,69,.9),rgba(0,4,31,.96))"></div></div>'
             '<div class="abs" style="left:0;right:0;top:20px;height:250px;display:flex;align-items:center;justify-content:center">' + emblem_switch('t', 170) + '</div>'
             '<div class="abs" style="left:24px;right:24px;bottom:24px;display:flex;flex-direction:column;gap:8px">'
             '<span class="lab">{{t.kind}} &#160;&#183;&#160; {{t.amt}}</span><span style="font-size:24px">{{t.name}}</span>'
             '<span style="display:flex;gap:12px;align-items:center">' + pips_switch('t', 9, 6) + '<span class="lab" style="color:#E6E9FF">{{t.rarity}}</span></span></div></div></sc-for>')
    band = ('<sc-if value="{{band}}" hint-placeholder-val="{{ false }}">'
            '<div class="abs" aria-hidden="true" style="left:0;top:84px;width:1920px;height:996px;background:rgba(0,1,10,.55)"></div>'
            '<section role="dialog" aria-label="Rewards" class="abs rise" style="left:0;top:300px;width:1920px;height:520px">'
            '<div class="abs win" style="inset:0"></div>'
            '<div class="abs" style="left:0;right:0;top:0;height:1px;background:' + SOFT_LINE + '"></div>'
            '<div class="abs" style="left:0;right:0;bottom:0;height:1px;background:' + SOFT_LINE + '"></div>'
            '<div class="abs" style="left:64px;top:60px;bottom:60px;width:400px;display:flex;flex-direction:column;gap:10px">'
            '<span class="lab">{{src.kicker}} &#160;&#183;&#160; {{src.result}}</span><span style="font-size:40px">Rewards</span>'
            '<span class="body" style="color:#747BAD">4 rewards, added when you continue.</span>'
            '<button class="btn softcta" type="button" onClick="{{close}}" style="width:280px;margin-top:auto"><span class="kc">A</span>Continue</button></div>'
            '<div class="abs" style="left:520px;right:64px;top:60px;display:flex;gap:24px">' + tiles + '</div></section></sc-if>')
    body = HOME + band + toast + badge + TOAST
    logic = COMMON_JS + '''
const INIT = { s: 'toast', closed: false };
class Component extends DCLogic {
constructor(p) { super(p); this.state = Object.assign({}, INIT); }
renderVals() {
  const st = this.state;
  const tiles = REW.map((w, k) => Object.assign({ name: w.name, kind: w.kind, amt: w.amt, rarity: w.rarity,
    delay: (0.25 + k * 0.22 + (w.r === 3 ? 0.3 : 0)) + 's', dur: w.r >= 2 ? '.9s' : '.6s' }, flags(w.r)));
  return { src: SRC, tiles, toast: st.s === 'toast' && !st.closed, band: st.s === 'band' && !st.closed, badge: st.s === 'later' && !st.closed,
    openIt: () => this.setState({ s: 'band' }), later: () => this.setState({ s: 'later' }), close: () => this.setState({ closed: true }),
    done: { show: !!st.closed, again: () => this.setState(Object.assign({}, INIT)) } };
}
}
'''
    return page('Rev %s D - Band: a toast that waits, then opens into a band across the screen as the rewards slide in - interactive' % REV, body, logic)


# ---------- Compare: one Epic reward in each option, and the four headers (where it opens) ----------
def compare():
    def panel(x, y, w, h, label, inner):
        return ('<figure class="abs" style="margin:0;left:%dpx;top:%dpx;width:%dpx;height:%dpx">'
                '<div class="abs" style="inset:0;box-shadow:inset 0 0 0 1px #222645;background:rgba(0,4,31,.6);overflow:hidden">%s</div>'
                '<figcaption class="lab" style="position:absolute;left:0;top:-30px;color:#E6E9FF">%s</figcaption></figure>') % (x, y, w, h, inner, label)
    ring = ''.join('<circle cx="210" cy="150" r="%d" fill="none" stroke="#E6E9FF" stroke-opacity="%.2f" stroke-width="1"></circle>' % (78 + 14 * k, [.5, .38, .26, .06][k]) for k in range(4))
    a = ('<svg class="abs" width="420" height="300" style="left:0;top:20px" aria-hidden="true">' + ring + '</svg>'
         '<div class="abs" style="left:150px;top:110px">' + emblem(2, 120) + '</div>'
         '<div class="abs" style="left:0;right:0;top:318px;display:flex;flex-direction:column;align-items:center;gap:6px">'
         '<span style="font-size:26px">Epic reward</span><span style="display:flex;gap:10px;align-items:center">' + pips(2, 8, 6) + '<span class="lab" style="color:#E6E9FF">Epic</span></span></div>')
    b = ('<div class="abs" style="left:24px;right:24px;top:40px;height:300px;background:rgba(34,38,69,.55);box-shadow:inset 2px 0 0 #00D4FF">'
         '<div style="height:84px;display:flex;align-items:center;gap:16px;padding:0 18px"><span>' + emblem(2, 46) + '</span>'
         '<span style="flex:1;display:flex;flex-direction:column;gap:4px"><span style="font-size:20px">Epic reward</span><span class="lab">Placeholder</span></span>' + pips(2, 8, 5) + '</div>'
         '<div style="display:flex;justify-content:center;padding-top:20px">' + emblem(2, 150) + '</div></div>')
    c = ('<div class="abs sl edge" style="left:30px;top:30px;width:170px;height:330px"><div class="sl win" style="width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px">'
         + emblem(2, 110) + '<span style="font-size:18px">Epic reward</span>' + pips(2, 7, 5) + '</div></div>'
         '<div class="abs sl edge" style="left:220px;top:30px;width:170px;height:330px"><div class="sl" style="width:100%;height:100%;background:linear-gradient(180deg,#14183A,#00041F);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px">'
         '<span class="dia" style="width:40px;height:40px;border:1.5px solid #747BAD"></span>' + pips(2, 7, 5) + '<span class="lab">Epic</span></div></div>')
    d = ('<div class="abs" style="left:0;right:0;top:60px;height:280px;background:rgba(0,4,31,.96);box-shadow:inset 0 1px 0 #434C89,inset 0 -1px 0 #434C89"></div>'
         '<div class="abs sl edge" style="left:120px;top:80px;width:180px;height:240px"><div class="sl" style="width:100%;height:100%;background:linear-gradient(180deg,rgba(34,38,69,.9),rgba(0,4,31,.96));display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">'
         + emblem(2, 110) + '<span style="font-size:18px">Epic reward</span>' + pips(2, 7, 5) + '</div></div>')
    heads = [
        ('After a game', 'Skim Race &#160;&#183;&#160; First place', 'The result drops in first, then the rewards rise.', ''),
        ('After sign-in', 'Welcome back &#160;&#183;&#160; Day 4 of 7', 'The day&#8217;s mark fills, then the reward rises.',
         '<div style="display:flex;gap:10px;margin-top:6px">' + ''.join('<span class="dia" style="width:12px;height:12px;%s"></span>' % ('background:#E6E9FF' if k < 4 else 'border:1.5px solid #434C89') for k in range(7)) + '</div>'),
        ('After a quest', 'Quest complete &#160;&#183;&#160; 03 of 05', 'The quest&#8217;s line draws in, then the reward rises.',
         '<div style="width:220px;height:2px;margin-top:10px;background:linear-gradient(90deg,#E6E9FF 60%,#434C89 60%)"></div>'),
        ('After an action', 'First painting of the day', 'No header animation: the reward rises alone.', ''),
    ]
    hp = ''.join(panel(64 + k * 460, 640, 420, 340, t,
                       '<div class="abs" style="left:0;right:0;top:34px;display:flex;flex-direction:column;align-items:center;gap:6px">'
                       '<span class="lab">%s</span><span style="font-size:30px">Rewards</span>%s</div>'
                       '<div class="abs" style="left:150px;top:150px">%s</div>'
                       '<span class="abs" style="left:24px;right:24px;bottom:22px;font-size:15px;line-height:1.4;color:#747BAD;text-align:center">%s</span>'
                       % (h, extra, emblem([0, 1, 1, 0][k], 120), line)) for k, (t, h, line, extra) in enumerate(heads))
    body = ('<div class="abs" style="left:64px;top:44px;display:flex;flex-direction:column;gap:8px"><span class="lab">Rev %s compare</span>'
            '<span style="font-size:30px">One Epic reward, four ways; and the same frame with four headers</span></div>' % REV
            + panel(64, 160, 420, 400, 'A Halo (recommended)', a) + panel(524, 160, 420, 400, 'B Drawer', b)
            + panel(984, 160, 420, 400, 'C Cards: turned, and face down', c) + panel(1444, 160, 420, 400, 'D Band', d) + hp)
    return page('Rev %s Compare - one Epic reward in each option, and the four headers: after a game, sign-in, a quest, an action' % REV, body, NOLOGIC)


def notes():
    def block(head, lines):
        return ('<div style="display:flex;flex-direction:column;gap:14px"><span class="lab" style="color:#E6E9FF">%s</span>' % head
                + ''.join('<span style="font-size:18px;line-height:1.55;color:#B8C0F0">%s</span>' % l for l in lines) + '</div>')
    cols = [
        block('Asked (Shombith, 2026-12-08)', [
            '&#8220;Reward System, first up i need a reward system popup UI which can come at anytime in the app shell after a game, after a login or certain actions so create variations of this.&#8221;',
            'His answers: no real rewards shown yet; bigger reveals for higher rarity; several rewards in one popup; granted on close or Continue; no ad or spend step; one frame, different headers.']),
        block('The four', [
            '<b>A Halo (recommended).</b> One reward at a time on a stage of light rings; Epic and Legendary throw a ring outward and arrive slower and bigger. The clearest place for a big reveal.',
            '<b>B Drawer.</b> All rewards in one drawer at the right, Home still in view; each row slides open. The quietest.',
            '<b>C Cards.</b> Dealt face down with the rarity on the back, turned one by one. The most anticipation.',
            '<b>D Band.</b> A toast that can wait (Later leaves a Rewards mark on the hub), then a band across the screen.']),
        block('Rarity and the frame', [
            'Rarity has no colour in the style guide, so it is told without colour: pips, how many halo rings light, how rich the emblem is, and how big and slow the reveal is.',
            'Every reward here is a placeholder emblem, one per rarity, until the real rewards are chosen.',
            'The frame is the same for every trigger; only the header and its one animation change (Compare, bottom row).']),
        block('For the build', [
            'Opens only on a calm screen: never over a match, the start flow or a hand-off; rewards that arrive meanwhile wait and stack into one popup.',
            'Every word is an authored field (header, kicker, reward name, rarity word). Lime only on Continue; the selection line only on the current reward.',
            'Nothing is built yet; the build waits on a pick.']),
    ]
    body = ('<div class="abs" style="left:64px;top:56px;display:flex;flex-direction:column;gap:10px"><span class="lab">Rev %s notes</span>'
            '<span style="font-size:36px">The reward popup: anywhere in the app shell, four ways</span></div>'
            '<div class="abs" style="left:64px;right:64px;top:170px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));column-gap:56px">' % REV
            + ''.join(cols) + '</div>')
    return page('Rev %s - notes: what each option does, how rarity reads, when it opens' % REV, body, NOLOGIC, 1920, 900)


for name, fn in [('Compare', compare), ('A', board_a), ('B', board_b), ('C', board_c), ('D', board_d), ('Notes', notes)]:
    with open(os.path.join(out, 'R%s%s.dc.html' % (REV, name)), 'w') as f:
        f.write(fn())
print('written', out)
