#!/usr/bin/env python3
"""Rev 173 - Reward popup C picked: the Cards for omni crystals, pilots and artifacts, four rarities, four reveals.

Usage: python3 r173_reward_cards.py <root> <rev>
Writes R<rev>Omni, Pilot, Artifact (interactive: deal, turn, deal again), Sheet (every card face up, 1920 x 2160)
and Notes into <root>/project. The screen is Rev 169 C's; the kit is Rev 101's (lifted as Rev 121 and 169 do).

Shombith (2026-12-08): "Lets do C and show me rewards in frogma for omni crystal reward, pilots or artifacts reward with
different card variations of common rare epic and legendary with different reveal animations".
Rarity has no colour token, so the card ladder climbs the neutral blue ramp (blue-28 .. grey-96) and gains a frame
detail per tier: Rare an inner line and corner ticks, Epic rings behind the art, Legendary rays, a crest and a second
frame. Quantities and which pilot or artifact sits at which rarity are placeholders for the board, not a decision.
"""
import json
import math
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
    '@keyframes rise{from{transform:translateY(18px);opacity:0}to{transform:none;opacity:1}}\n'
    '@keyframes drop{from{transform:translateY(-24px);opacity:0}to{transform:none;opacity:1}}\n'
    '.rise{animation:rise .45s cubic-bezier(.22,1,.36,1) both}\n'
    '.drop{animation:drop .5s cubic-bezier(.22,1,.36,1) both}\n'
    '.flipbox{perspective:1400px}\n'
    '.face{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden}\n'
    # the reveal kit: one keyframe set per beat; each rarity strings beats together with its own delays
    '@keyframes backOut{from{transform:rotateY(0)}to{transform:rotateY(90deg)}}\n'
    '@keyframes frontIn{from{transform:rotateY(-90deg)}to{transform:rotateY(0)}}\n'
    '@keyframes lift{0%{transform:none}30%{transform:translateY(-26px)}70%{transform:translateY(-26px)}100%{transform:none}}\n'
    '@keyframes shake{0%,100%{transform:none}12%{transform:translateX(-6px) rotate(-.8deg)}24%{transform:translateX(6px) rotate(.8deg)}'
    '36%{transform:translateX(-5px) rotate(-.6deg)}48%{transform:translateX(5px) rotate(.6deg)}60%{transform:translateX(-3px)}72%{transform:translateX(3px)}84%{transform:translateX(-1px)}}\n'
    '@keyframes crown{0%{transform:none}22%{transform:translateY(-46px) scale(1.12)}82%{transform:translateY(-46px) scale(1.12)}100%{transform:none}}\n'
    '@keyframes burst{0%{transform:scale(.55);opacity:0}10%{opacity:.9}100%{transform:scale(1.9);opacity:0}}\n'
    '@keyframes sheen{from{transform:translateX(-160%) skewX(-18deg)}to{transform:translateX(260%) skewX(-18deg)}}\n'
    '@keyframes trace{from{stroke-dashoffset:2200}to{stroke-dashoffset:0}}\n'
    '@keyframes traceFade{0%,70%{opacity:1}100%{opacity:0}}\n'
    '@keyframes raysIn{0%{transform:rotate(-40deg) scale(.5);opacity:0}35%{opacity:1}70%{opacity:.8}100%{transform:rotate(0) scale(1);opacity:0}}\n'
    '@keyframes pipIn{from{opacity:.1;transform:rotate(45deg) scale(.3)}to{opacity:1;transform:rotate(45deg) scale(1)}}\n'
    '@keyframes dimPulse{0%{opacity:1}14%{opacity:.28}80%{opacity:.28}100%{opacity:1}}\n'
    '@keyframes charge{0%{box-shadow:inset 0 0 0 1px rgba(230,233,255,0)}100%{box-shadow:inset 0 0 0 2px rgba(230,233,255,.9)}}\n'
    '.anim .pipL{animation:pipIn .35s cubic-bezier(.34,1.56,.64,1) both}\n'
)

HOME = BACKDROP + HUB
NOLOGIC = '\nclass Component extends DCLogic {\nrenderVals() {\nreturn {};\n}\n}\n'
B = lambda i: '/_blob/' + i

RARITY = ['Common', 'Rare', 'Epic', 'Legendary']
REVEAL = ['Flip', 'Lift and sheen', 'Charge and burst', 'Rise and crown']
W = 300
H = [420 + 30 * r for r in range(4)]
# the neutral blue ramp, one step per rarity (style guide blue family; no colour of its own)
EDGE = ['#434C89', '#758FFB', '#B9C9FA', '#E6E9FF']
EDGE_W = [1, 1, 2, 2]
INNER = ['', '#434C89', '#566DFE', '#96ACFC']
GROUND = ['linear-gradient(180deg,#0E1438,#00041F)', 'linear-gradient(180deg,#141B4A,#00041F)',
          'linear-gradient(180deg,#16017F 0%,#0A0F3A 45%,#00041F 100%)', 'linear-gradient(180deg,#230BB0 0%,#16017F 30%,#00041F 100%)']
GLOW = ['rgba(117,143,251,0)', 'rgba(117,143,251,.16)', 'rgba(150,172,252,.24)', 'rgba(185,201,250,.32)']

OMNI = B('7850440a6efe08dd09a6f63c7810dd29')
ART = {'Javelin': B('9f5f603eb3a6474e91f8edaee8bad078'), 'Aegis': B('41e2a4dac4af09d745f498615add0177'),
       'Hydra': B('be42aaf99e250e696c65bc361fef47c6'), 'Aftershock': B('7f0958db2920059306630b728f16d97b')}
KINDS = {
    'Omni': {'kind': 'Omni crystal', 'head': ('Skim Race', 'First place'), 'cards': [
        {'name': 'Omni crystal', 'sub': 'Feeds any element', 'amt': 'x 1', 'img': OMNI, 'fit': 'omni'},
        {'name': 'Omni crystals', 'sub': 'Feeds any element', 'amt': 'x 3', 'img': OMNI, 'fit': 'omni'},
        {'name': 'Omni crystals', 'sub': 'Feeds any element', 'amt': 'x 5', 'img': OMNI, 'fit': 'omni'},
        {'name': 'Omni crystals', 'sub': 'Feeds any element', 'amt': 'x 10', 'img': OMNI, 'fit': 'omni'}]},
    'Pilot': {'kind': 'Pilot', 'head': ('Welcome back', 'Day 4 of 7'), 'cards': [
        {'name': 'Wingman', 'sub': 'Jorin Gullwing', 'amt': 'joins your crew', 'img': B('3be3d634a40f7a66b1b69294ccd7c5a2'), 'fit': 'pilot'},
        {'name': 'Doe', 'sub': 'Fenlia Moonbell', 'amt': 'joins your crew', 'img': B('a83bbd5e859ebbd4c9995d5075c8f8bb'), 'fit': 'pilot'},
        {'name': 'Volt', 'sub': 'Karenth Amberweaver', 'amt': 'joins your crew', 'img': B('6e4a16e2ce420ab9f8ee4e0e890b20ec'), 'fit': 'pilot'},
        {'name': 'Galleon', 'sub': 'Haradek Anchorkeel', 'amt': 'joins your crew', 'img': B('7fc79bc910948c5e923afae037aa97f6'), 'fit': 'pilot'}]},
    'Artifact': {'kind': 'Artifact', 'head': ('Quest complete', '03 of 05'), 'cards': [
        {'name': 'Javelin', 'sub': 'Throws the payload ahead', 'amt': 'for your Ark', 'img': ART['Javelin'], 'fit': 'artifact'},
        {'name': 'Hydra', 'sub': 'Splits into seeking heads', 'amt': 'for your Ark', 'img': ART['Hydra'], 'fit': 'artifact'},
        {'name': 'Aftershock', 'sub': 'Cracks twice in one place', 'amt': 'for your Ark', 'img': ART['Aftershock'], 'fit': 'artifact'},
        {'name': 'Aegis', 'sub': 'Shields your Ark’s hull', 'amt': 'for your Ark', 'img': ART['Aegis'], 'fit': 'artifact'}]},
}


def art_area(r):
    return H[r] - 168


def img_style(fit, r):
    a = art_area(r)
    if fit == 'pilot':
        return ('position:absolute;left:0;top:0;width:%dpx;height:%dpx;object-fit:cover;object-position:50%% 12%%;'
                '-webkit-mask-image:linear-gradient(180deg,#000 62%%,transparent 100%%);mask-image:linear-gradient(180deg,#000 62%%,transparent 100%%)' % (W, a))
    s = [150, 170, 190, 210][r] if fit == 'omni' else [120, 136, 150, 164][r]
    return ('position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;object-fit:contain' % ((W - s) // 2, (a - s) // 2 + 8, s, s))


def pips(r, size=9, gap=6, cls=''):
    return ('<span style="display:inline-flex;gap:%dpx;align-items:center">' % gap
            + ''.join('<span class="dia %s" style="width:%dpx;height:%dpx;%s;animation-delay:%s"></span>'
                      % (cls, size, size, 'background:#E6E9FF' if k <= r else 'border:1.5px solid #434C89', '%.2fs' % (2.05 + 0.15 * k)) for k in range(4))
            + '</span>')


def rays(cx, cy, r_in, r_out, n=16, op=.35):
    return ''.join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#E6E9FF" stroke-opacity="%.2f" stroke-width="%s"></line>'
                   % (cx + math.cos(t) * r_in, cy + math.sin(t) * r_in, cx + math.cos(t) * (r_out if k % 2 == 0 else r_out * .7),
                      cy + math.sin(t) * (r_out if k % 2 == 0 else r_out * .7), op, '1.5' if k % 2 == 0 else '1')
                   for k, t in ((k, k * 2 * math.pi / n) for k in range(n)))


def shell(r, inner, ground):
    """The card's cut-corner frame for rarity r: the edge, its inner line, and its ground."""
    e = EDGE_W[r]
    s = ('<div class="abs sl" style="inset:0;background:%s"></div>' % EDGE[r]
         + '<div class="abs sl" style="inset:%dpx;background:%s"></div>' % (e, ground))
    if INNER[r]:
        s += '<div class="abs sl" style="inset:7px;box-shadow:inset 0 0 0 1px %s;pointer-events:none"></div>' % INNER[r]
    if r == 1:  # corner ticks
        s += ''.join('<span class="abs" style="%s:14px;%s:14px;width:12px;height:12px;border-%s:1.5px solid #758FFB;border-%s:1.5px solid #758FFB"></span>'
                     % (v, hh, v, hh) for v, hh in [('top', 'right'), ('bottom', 'left')])
    return s + inner


def front(r, field='c', anim_pips=False):
    """The face of a card of rarity r; its words and picture are holes into <field>."""
    h, a = H[r], art_area(r)
    back_art = ''
    if r >= 2:  # Epic: rings behind the art; Legendary: rays too
        cy = a // 2 + 8
        rings = ''.join('<circle cx="150" cy="%d" r="%d" fill="none" stroke="#E6E9FF" stroke-opacity="%.2f" stroke-width="1"></circle>'
                        % (cy, rr, op) for rr, op in [(96, .32), (118, .2)])
        back_art = ('<svg class="abs" width="300" height="%d" style="left:0;top:0" aria-hidden="true">%s%s</svg>'
                    % (a, rays(150, cy, 128, 176 if r == 3 else 0, 16, .4) if r == 3 else '', rings))
    crest = ''
    if r == 3:
        crest = ('<div class="abs" style="left:0;right:0;top:16px;display:flex;justify-content:center">'
                 + pips(3, 12, 10, 'pipL' if anim_pips else '') + '</div>')
    inner = ('<div class="abs" style="left:0;top:0;width:300px;height:%dpx;overflow:hidden;'
             'background:radial-gradient(ellipse 55%% 50%% at 50%% 48%%,%s,rgba(117,143,251,0) 72%%)">' % (a, GLOW[r])
             + back_art + '<img src="{{%s.img}}" alt="{{%s.name}}" style="{{%s.imgStyle}}">' % (field, field, field) + crest + '</div>'
             '<div class="abs" style="left:26px;right:26px;bottom:24px;display:flex;flex-direction:column;gap:7px">'
             '<span class="lab" style="font-size:12px">{{%s.kind}} &#160;&#183;&#160; {{%s.amt}}</span>'
             '<span style="font-size:%dpx;line-height:1.1">{{%s.name}}</span>'
             '<span style="font-size:14px;color:#747BAD" class="ell">{{%s.sub}}</span>'
             '<span style="display:flex;gap:12px;align-items:center;margin-top:4px">%s<span class="lab" style="font-size:12px;color:%s">%s</span></span></div>'
             % (field, field, [24, 25, 27, 30][r], field, field, pips(r), '#E6E9FF' if r else '#B9C9FA', RARITY[r]))
    s = shell(r, inner, GROUND[r])
    if r == 3:  # the second frame, outside the card
        s = '<div class="abs sl" style="inset:-9px;box-shadow:inset 0 0 0 1px rgba(150,172,252,.6);pointer-events:none"></div>' + s
    return s


def back(r):
    inner = ('<div class="abs" style="inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px">'
             '<span class="dia" style="width:%dpx;height:%dpx;border:1.5px solid %s"></span>'
             '<span style="display:flex;flex-direction:column;align-items:center;gap:10px">%s<span class="lab">%s</span></span></div>'
             % (56 + 6 * r, 56 + 6 * r, EDGE[r], pips(r), RARITY[r]))
    s = shell(r, inner, 'linear-gradient(180deg,#14183A,#00041F)')
    if r == 3:
        s = '<div class="abs sl" style="inset:-9px;box-shadow:inset 0 0 0 1px rgba(150,172,252,.6);pointer-events:none"></div>' + s
    return s


def switch(field, fn):
    return ''.join('<sc-if value="{{%s.e%d}}" hint-placeholder-val="{{ %s }}">%s</sc-if>'
                   % (field, r, 'true' if r == 2 else 'false', fn(r)) for r in range(4))


# ---------- each rarity's reveal: beats and their timing ----------
# wrapper: the whole card's motion; out/in: the back turning away and the face turning in
TIMING = [
    {'wrap': 'none', 'pre': 0.0, 'f': 0.28},
    {'wrap': 'lift 1.1s cubic-bezier(.22,1,.36,1) both', 'pre': 0.25, 'f': 0.3},
    {'wrap': 'shake .62s linear both', 'pre': 0.62, 'f': 0.2},
    {'wrap': 'crown 3.3s cubic-bezier(.22,1,.36,1) both', 'pre': 1.05, 'f': 0.45},
]


def reveal(r):
    t = TIMING[r]
    h = H[r]
    s = ''
    # behind the card: Legendary rays, Epic and Legendary bursts
    if r == 3:
        s += ('<svg class="abs" width="900" height="900" aria-hidden="true" style="left:-300px;top:%dpx;pointer-events:none;'
              'transform-origin:450px 450px;animation:raysIn 3.1s cubic-bezier(.22,1,.36,1) .25s both">%s</svg>'
              % (h // 2 - 450, rays(450, 450, 200, 440, 24, .45)))
    if r >= 2:
        for k, d in enumerate([1.0] if r == 2 else [1.95, 2.25]):
            s += ('<div class="abs" aria-hidden="true" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;border-radius:50%%;'
                  'box-shadow:inset 0 0 0 2px #E6E9FF;pointer-events:none;animation:burst 1.1s cubic-bezier(.22,1,.36,1) %.2fs both"></div>'
                  % (W // 2 - 260, h // 2 - 260, 520, 520, d))
    # the back, turning away (Epic charges its edge first)
    charge = ('<div class="abs sl" style="inset:0;animation:charge .6s ease-in both"></div>' if r == 2 else '')
    s += ('<div class="face" style="transform-origin:50%% 50%%;animation:backOut %.2fs cubic-bezier(.5,0,.75,0) %.2fs both">%s%s</div>'
          % (t['f'], t['pre'], back(r), charge))
    # the face, turning in
    s += ('<div class="face anim" style="transform-origin:50%% 50%%;animation:frontIn %.2fs cubic-bezier(.25,1,.5,1) %.2fs both">%s'
          % (t['f'] * (2.0 if r == 3 else 1.0), t['pre'] + t['f'], front(r, 'c', anim_pips=True)))
    if r == 1:  # one sheen across the face
        s += ('<div class="abs sl" aria-hidden="true" style="inset:0;overflow:hidden;pointer-events:none">'
              '<div class="abs" style="top:-20%;bottom:-20%;left:0;width:90px;background:linear-gradient(90deg,rgba(230,233,255,0),rgba(230,233,255,.35),rgba(230,233,255,0));'
              'animation:sheen .8s ease-in-out .95s both"></div></div>')
    s += '</div>'
    if r >= 2:  # the edge traced in light, then gone
        d = 1.0 if r == 2 else 1.95
        s += ('<svg class="abs" width="%d" height="%d" aria-hidden="true" style="left:-3px;top:-3px;pointer-events:none;overflow:visible;'
              'animation:traceFade %.1fs ease %.2fs both"><polygon points="17,3 303,3 303,%d 289,%d 3,%d 3,17" fill="none" stroke="#E6E9FF" stroke-width="2.5" '
              'stroke-dasharray="2200" style="animation:trace 1.1s cubic-bezier(.65,0,.35,1) %.2fs both"></polygon></svg>'
              % (W + 6, h + 6, 2.2, d, h - 11, h + 3, h + 3, d))
    return ('<div style="position:absolute;inset:0;transform-style:preserve-3d;animation:%s">' % t['wrap']) + s + '</div>'


def cards_logic(kind):
    k = KINDS[kind]
    cards = [dict(c, kind=k['kind'], r=r, imgStyle=img_style(c['fit'], r)) for r, c in enumerate(k['cards'])]
    return '''
const CARDS = %s;
const SRC = %s;
const fresh = () => ({ up: [false, false, false, false], deal: 1 });
class Component extends DCLogic {
constructor(p) { super(p); this.state = Object.assign(fresh(), { closed: false }); }
renderVals() {
  const st = this.state, up = st.up, n = CARDS.length, shown = up.filter((x) => x).length;
  const turn = (i) => { if (up[i]) return; const u = up.slice(); u[i] = true; this.setState({ up: u }); };
  const crowned = up[3];
  const cards = CARDS.map((c, i) => ({ name: c.name, sub: c.sub, amt: c.amt, kind: c.kind, img: c.img, imgStyle: c.imgStyle,
    e0: c.r === 0, e1: c.r === 1, e2: c.r === 2, e3: c.r === 3, h: (420 + 30 * c.r) + 'px',
    down: !up[i], up: up[i], turn: () => turn(i), label: 'Turn over the ' + ['Common', 'Rare', 'Epic', 'Legendary'][c.r] + ' card',
    dim: crowned && i !== 3 ? 'dimPulse 3.3s ease both' : 'none' }));
  const nextK = up.indexOf(false);
  return { src: SRC, cards, open: !st.closed, scrimOp: st.closed ? 0 : 1, count: shown + ' of ' + n + ' turned',
    more: shown < n, last: shown === n, next: () => { if (nextK >= 0) turn(nextK); },
    all: () => this.setState({ up: [true, true, true, true] }), close: () => this.setState({ closed: true }),
    done: !!st.closed, again: () => this.setState(Object.assign(fresh(), { closed: false })) };
}
}
''' % (json.dumps(cards), json.dumps({'kicker': k['head'][0], 'result': k['head'][1]}))


SCRIM = ('<div class="abs" aria-hidden="true" style="left:0;top:84px;width:1920px;height:996px;'
         'background:radial-gradient(ellipse 50% 60% at 50% 45%,rgba(34,38,69,.80),rgba(0,1,10,.94) 70%);opacity:{{scrimOp}};'
         'transition:opacity .5s ease;pointer-events:none"></div>')


def board(kind, letter_title):
    card = ('<sc-for list="{{cards}}" as="c" hint-placeholder-count="4">'
            '<div class="flipbox" style="position:relative;width:300px;height:{{c.h}};align-self:flex-end;animation:{{c.dim}}">'
            '<sc-if value="{{c.down}}" hint-placeholder-val="{{ true }}"><div class="abs" style="inset:0">' + switch('c', back) + '</div>'
            '<button class="pick" type="button" aria-label="{{c.label}}" onClick="{{c.turn}}" style="position:absolute;inset:0"></button></sc-if>'
            '<sc-if value="{{c.up}}" hint-placeholder-val="{{ false }}">' + switch('c', reveal) + '</sc-if>'
            '</div></sc-for>')
    body = (HOME + SCRIM
            + '<sc-if value="{{open}}" hint-placeholder-val="{{ true }}"><section role="dialog" aria-label="Rewards" class="abs rise" style="left:0;top:0;width:1920px;height:1080px">'
            '<div class="abs" style="left:0;right:0;top:118px;display:flex;flex-direction:column;align-items:center;gap:8px;pointer-events:none">'
            '<span class="lab">{{src.kicker}} &#160;&#183;&#160; {{src.result}}</span><span style="font-size:40px">Rewards</span></div>'
            '<div class="abs" style="left:0;right:0;top:250px;height:530px;display:flex;justify-content:center;align-items:flex-end;gap:48px">' + card + '</div>'
            '<span class="abs lab num" style="left:0;right:0;top:820px;text-align:center">{{count}}</span>'
            '<button class="pick lab" type="button" onClick="{{again}}" style="position:absolute;left:64px;bottom:56px;color:#747BAD">Deal again (board)</button>'
            '<div class="abs" style="right:64px;bottom:40px;display:flex;gap:18px">'
            '<sc-if value="{{more}}" hint-placeholder-val="{{ true }}">'
            '<button class="btn soft" type="button" onClick="{{all}}" style="width:240px"><span class="kc">X</span>Turn all</button>'
            '<button class="btn soft" type="button" onClick="{{next}}" style="width:220px"><span class="kc">A</span>Turn</button></sc-if>'
            '<sc-if value="{{last}}" hint-placeholder-val="{{ false }}">'
            '<button class="btn softcta" type="button" onClick="{{close}}" style="width:260px"><span class="kc">A</span>Continue</button></sc-if></div>'
            '</section></sc-if>')
    # after Continue: the toast that says it landed, and the board's own way back
    body += ('<sc-if value="{{done}}" hint-placeholder-val="{{ false }}"><div class="abs drop" role="status" style="left:610px;top:112px;width:700px;height:60px;display:flex;align-items:center;justify-content:center;gap:22px">'
             '<div class="abs soft" style="inset:0"></div><span style="position:relative;font-size:18px">4 rewards added</span>'
             '<button class="pick cap" type="button" onClick="{{again}}" style="position:relative;font-size:14px;color:#747BAD">Deal again (board)</button></div></sc-if>')
    logic = cards_logic(kind)
    return page('Rev %s %s - %s' % (REV, kind, letter_title), body, logic)


def sheet():
    cols = ['Omni', 'Pilot', 'Artifact']
    X = [80 + 380 + k * 460 for k in range(3)]
    Y, y = [], 250
    for r in range(4):
        Y.append(y)
        y += H[r] + 90
    s = ('<div class="abs" style="left:64px;top:56px;display:flex;flex-direction:column;gap:10px"><span class="lab">Rev %s sheet</span>'
         '<span style="font-size:36px">Every card face up: three kinds, four rarities</span></div>' % REV)
    s += ''.join('<span class="abs lab" style="left:%dpx;top:200px;width:300px;text-align:center;color:#E6E9FF">%s</span>'
                 % (X[k], KINDS[c]['kind']) for k, c in enumerate(cols))
    vals = {}
    for r in range(4):
        s += ('<div class="abs" style="left:64px;top:%dpx;width:340px;display:flex;flex-direction:column;gap:10px">'
              '<span style="display:flex;gap:12px;align-items:center">%s<span style="font-size:28px">%s</span></span>'
              '<span class="lab">Reveal: %s</span>'
              '<span style="font-size:16px;line-height:1.5;color:#747BAD">%s</span></div>'
              % (Y[r] + 20, pips(r), RARITY[r], REVEAL[r], [
                  'A plain edge. Turns over in half a second.',
                  'A brighter edge, an inner line and corner ticks. Lifts, turns, and one sheen crosses the face.',
                  'A light edge and rings behind the art. Shakes as its edge charges, turns fast, a ring bursts and the edge is traced in light.',
                  'The brightest edge, a second frame, rays and a crest. The other cards dim, it rises as the rays turn in, turns slowly, two rings burst and the crest lights one by one.'][r]))
        for k, c in enumerate(cols):
            key = 'k%d%d' % (r, k)
            cd = KINDS[c]['cards'][r]
            vals[key] = {'name': cd['name'], 'sub': cd['sub'], 'amt': cd['amt'], 'kind': KINDS[c]['kind'], 'img': cd['img'],
                         'imgStyle': img_style(cd['fit'], r)}
            s += ('<div class="abs" style="left:%dpx;top:%dpx;width:300px;height:%dpx">%s</div>'
                  % (X[k], Y[r], H[r], front(r, key)))
    logic = '\nconst V = %s;\nclass Component extends DCLogic {\nrenderVals() {\nreturn V;\n}\n}\n' % json.dumps(vals)
    return page('Rev %s Sheet - every card face up: omni crystal, pilot and artifact at Common, Rare, Epic and Legendary' % REV, s, logic, 1920, 2160)


def notes():
    def block(head, lines):
        return ('<div style="display:flex;flex-direction:column;gap:14px"><span class="lab" style="color:#E6E9FF">%s</span>' % head
                + ''.join('<span style="font-size:18px;line-height:1.55;color:#B8C0F0">%s</span>' % l for l in lines) + '</div>')
    cols = [
        block('Asked (Shombith, 2026-12-08)', [
            '&#8220;Lets do C and show me rewards in frogma for omni crystal reward, pilots or artifacts reward with different card variations of common rare epic and legendary with different reveal animations&#8221;',
            'Rev 169 C picked. Three boards, one per kind, each dealing one card of every rarity, plus the Sheet with every card face up.']),
        block('The ladder', [
            'Rarity climbs the neutral blue ramp, never a domain colour: the edge brightens from blue-28 to white, the ground deepens, and each tier adds one frame detail.',
            'Common plain; Rare an inner line and corner ticks; Epic rings behind the art; Legendary rays, a crest of four pips and a second frame.',
            'Higher rarity is a taller card, so a Legendary stands out face down too.']),
        block('The four reveals', [
            '<b>Common, Flip</b> (0.6 s). <b>Rare, Lift and sheen</b> (1.8 s). <b>Epic, Charge and burst</b> (2 s): it shakes as the edge charges, turns, a ring bursts, the edge is traced.',
            '<b>Legendary, Rise and crown</b> (3.3 s): the others dim, it rises as rays turn in, turns slowly, two rings burst, the crest lights pip by pip.',
            'Turn all plays each card&#8217;s own reveal at once; a player can still tap the Legendary alone to see its crown.']),
        block('For the build', [
            'Placeholders on the board: the amounts (1, 3, 5, 10 omni crystals) and which pilot or artifact sits at which rarity are not decisions.',
            'Each reveal is one authored timeline per rarity, so a new reward kind only brings its picture and words.',
            'Nothing is built yet; the build waits on the board&#8217;s approval.']),
    ]
    body = ('<div class="abs" style="left:64px;top:56px;display:flex;flex-direction:column;gap:10px"><span class="lab">Rev %s notes</span>'
            '<span style="font-size:36px">Reward cards: omni crystals, pilots and artifacts, four rarities, four reveals</span></div>'
            '<div class="abs" style="left:64px;right:64px;top:170px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));column-gap:56px">' % REV
            + ''.join(cols) + '</div>')
    return page('Rev %s - notes: the rarity ladder, the four reveals, what is a placeholder' % REV, body, NOLOGIC, 1920, 900)


for name, fn in [('Omni', lambda: board('Omni', 'Omni crystals: four cards, Common to Legendary, each with its own reveal (after a game) - interactive')),
                 ('Pilot', lambda: board('Pilot', 'Pilots: four cards, Common to Legendary, each with its own reveal (after sign-in) - interactive')),
                 ('Artifact', lambda: board('Artifact', 'Artifacts: four cards, Common to Legendary, each with its own reveal (after a quest) - interactive')),
                 ('Sheet', sheet), ('Notes', notes)]:
    with open(os.path.join(out, 'R%s%s.dc.html' % (REV, name)), 'w') as f:
        f.write(fn())
print('written', out)
