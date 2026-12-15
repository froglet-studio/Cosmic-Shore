"""The atlas's colour schemes: the game's colour sets, worn by every atlas page, in Deep Sea (dark) and Shore (light).

Garrett, 2026-12-11: "you can have the colors schemes working". A scheme is a colour set players pick in the game
(Assets/_SO_Assets/Color Palettes/ColorSetCatalog.asset: Photic, Nocturne, Dart Frog, the colour-vision sets, ...),
turned into UI tokens the way the analytics console already does it (Tools/Analytics/console/make_themes.py,
Shombith 2026-11-06, the game's ColorSetUITheme): the set's signature face re-hues the ground, panels, lines and text;
its rims, call to action and danger paint everything that means something. The atlas adds the Shore twin of each set
(Docs/UI_STYLE_GUIDE.md section 2) and its own meanings on top of the families:

    layer      Current = Jade, Planned = Gold, Proposed = Ruby (dashed), the same on every page
    status     good = the call to action, warn = Gold, bad = danger, info = Blue, idle = grey, special = Ruby
    kinds      each kind of a view takes a family; a generator's hex is snapped to its nearest family (page side)
    measures   a ramp that rises in lightness on Deep Sea and in depth on Shore, from the set's Blue to its Gold

One block, between `<!--atlas-schemes-->` and `<!--/atlas-schemes-->`, carries the tokens and the scheme picker into
every page (froglet, loops, vessels, tasks, flows, history): no page keeps colours of its own.

    python3 Tools/Build/froglet_atlas schemes            # report: schemes, contrast, which pages carry the block
    python3 Tools/Build/froglet_atlas schemes --write    # regenerate page/schemes.html from the game, sync every page
    python3 Tools/Build/froglet_atlas check              # fails when a page's block differs from page/schemes.html
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
from pathlib import Path

from . import ATLAS, REPO

PAGE = ATLAS / "page"
BLOCK_FILE = PAGE / "schemes.html"          # the generated block, as every page carries it
PAGES = ["froglet.template.html", "atlas.template.html", "vessels.template.html", "tasks.html",
         "flows.template.html", "history.html"]
BEGIN, END = "<!--atlas-schemes-->", "<!--/atlas-schemes-->"
BLOCK_RE = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
MAKE_THEMES = REPO / "Tools" / "Analytics" / "console" / "make_themes.py"

# The atlas's own lightness steps (Deep Sea and Shore as the atlas pages have drawn them since 2026-12-05).
STEPS = {
    "dark": {"bg": "#00041F", "deep": "#00010A", "surf": "#0D1236", "surf2": "#222645", "line": "#2C3466",
             "ink": "#E6E9FF", "soft": "#8C93C4", "off": "#5C5F70"},
    "light": {"bg": "#F4F5FF", "deep": "#E6E9FF", "surf": "#FFFFFF", "surf2": "#DDE1F7", "line": "#B8C0F0",
              "ink": "#00041F", "soft": "#434C89", "off": "#8A8FAE"},
}
# How much of the signature face's chroma each step may take (make_themes.TINTED, a little less on Shore).
CAPS = {"dark": {"bg": 0.05, "deep": 0.035, "surf": 0.06, "surf2": 0.08, "line": 0.08, "ink": 0.02, "soft": 0.05,
                 "off": 0.03},
        "light": {"bg": 0.014, "deep": 0.022, "surf": 0.0, "surf2": 0.035, "line": 0.05, "ink": 0.04, "soft": 0.06,
                  "off": 0.03}}
# The authored set's own UI tokens, as the style guide fixes them (Photic keeps them exactly).
AUTHORED = {"dark": {"cta": "#99FF80", "sel": "#00D4FF", "danger": "#FF4B3A", "commit": "#A600FF", "gold": "#FFA700",
                     "jade": "#0EC0B6"},
            "light": {"cta": "#487C1F", "sel": "#007D73", "danger": "#CD373A", "commit": "#893BFF", "gold": "#A35F00",
                      "jade": "#007D73"}}
# Family order for categories (kinds, people, ...): far-apart hues first.
CATEGORY = ["jade", "gold", "ruby", "blue", "lime", "fire", "amber", "violet", "teal", "grey"]
MARK, TEXT = 3.0, 4.5


def _mt():
    spec = importlib.util.spec_from_file_location("make_themes", MAKE_THEMES)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_block() -> tuple[str, dict]:
    """The block every page carries, and a report {scheme: {look: {token: contrast}}}."""
    mt = _mt()
    sets = mt.catalog()
    default = mt.live_set(sets)
    hx, to_hex, fit, mix, tint, contrast = mt.hx, mt.to_hex, mt.fit, mt.mix, mt.tint, mt.contrast
    to_oklab, from_oklab = mt.to_oklab, mt.from_oklab

    def lightness(rgb, L):
        _, a, b = to_oklab(rgb)
        return from_oklab(L, a, b)

    def chroma_at_most(rgb, c):
        L, a, b = to_oklab(rgb)
        k = math.hypot(a, b)
        return rgb if k <= c else from_oklab(L, a * c / k, b * c / k)

    schemes, css, report, taken = [], [], {}, []
    for s in sets:
        col = s["colours"]
        authored = s["id"] == mt.AUTHORED_SET
        _, face = mt.signature_face(col, taken)
        rims = dict(col["rim"])                  # jade ruby gold blue
        rims["lime"], rims["fire"] = col["cta"], col["danger"]
        rims["amber"] = mix(rims["gold"], rims["fire"], 0.5)
        rims["violet"] = mix(rims["blue"], rims["ruby"], 0.5)
        rims["teal"] = mix(rims["jade"], rims["blue"], 0.5)
        out = {}
        for look in ("dark", "light"):
            steps = {k: hx(v) for k, v in STEPS[look].items()}
            if not authored:
                steps = {k: (tint(v, face, CAPS[look][k]) if CAPS[look][k] else v) for k, v in steps.items()}
            surf, ground = steps["surf"], steps["bg"]
            if not authored:
                steps["soft"] = fit(steps["soft"], surf, TEXT)
                steps["off"] = fit(steps["off"], surf, 2.2)
            grey = steps["soft"]
            fam = {k: fit(fit(v, ground, MARK), surf, MARK) for k, v in rims.items()}
            fam["grey"] = fit(chroma_at_most(grey, 0.02), surf, MARK)
            if look == "light":   # Shore re-picks each family inside itself, deep enough to read on white
                fam = {k: fit(fit(v, ground, MARK), surf, MARK) for k, v in fam.items()}
            t = {k: to_hex(v) for k, v in steps.items()}
            if authored:
                a = AUTHORED[look]
                t.update(cta=a["cta"], sel=a["sel"], danger=a["danger"], commit=a["commit"], gold=a["gold"])
            else:
                t.update(cta=to_hex(fam["lime"]), sel=to_hex(fam["jade"]), danger=to_hex(fit(rims["fire"], surf, TEXT)),
                         commit=to_hex(fam["ruby"]), gold=to_hex(fam["gold"]))
            # behind game pictures (white icons, petals): the Deep Sea panel in both looks
            t["plate"] = to_hex(tint(hx(STEPS["dark"]["surf"]), face, CAPS["dark"]["surf"]) if not authored
                                else hx(STEPS["dark"]["surf"]))
            t["cta-fill"] = to_hex(rims["lime"]) if look == "dark" else t["cta"]
            t["on-cta"] = to_hex(steps["bg"]) if look == "dark" else "#FFFFFF"
            t["jade"] = AUTHORED[look]["jade"] if authored else t["sel"]
            t["violet"] = t["commit"]
            for k, v in fam.items():
                t["c-" + k] = to_hex(v)
            # meanings the atlas gives the families
            t.update({"now": t["c-jade"], "plan": t["c-gold"], "prop": t["c-ruby"],
                      "good": t["c-lime"], "warn": t["c-gold"], "bad": t["c-fire"], "info": t["c-blue"],
                      "idle": t["c-grey"], "special": t["c-ruby"]})
            # the measure ramp: Blue -> Jade -> Lime -> Gold -> Fire, its lightness made to rise away from the ground
            stops = [fam["blue"], fam["teal"], fam["jade"], fam["lime"], fam["gold"], fam["amber"], fam["fire"]]
            lo, hi = (0.42, 0.86) if look == "dark" else (0.80, 0.42)
            for i, c in enumerate(stops):
                L = lo + (hi - lo) * (i / (len(stops) - 1)) ** 0.8
                t["ramp-%d" % i] = to_hex(lightness(c, L))
            for i in range(8):   # the loop map's tier ladder: the Blue family, stepping toward the text colour
                t["tier-%d" % i] = to_hex(mix(fam["blue"], steps["ink"], i * 0.09))
            t["ramp-none"] = to_hex(mix(steps["surf2"], steps["line"], 0.5))
            out[look] = t
            report.setdefault(s["id"], {})[look] = {
                k: round(contrast(hx(t[k]), surf), 2) for k in ("ink", "soft", "cta", "sel", "danger", "c-jade",
                                                                 "c-gold", "c-ruby", "c-blue", "c-lime", "c-fire",
                                                                 "c-grey")}
        taken.append(mt.hue(tint(hx(STEPS["dark"]["surf"]), face, CAPS["dark"]["surf"])))
        schemes.append({"id": s["id"], "name": s["name"], "line": s["line"],
                        "sw": [out["dark"]["c-" + k] for k in ("jade", "ruby", "gold", "blue")],
                        "bg": [out["dark"]["bg"], out["light"]["bg"]], "tokens": out})
    order = sorted(schemes, key=lambda x: (x["id"] != default, x["id"] != mt.AUTHORED_SET))
    photic = next(x for x in schemes if x["id"] == mt.AUTHORED_SET)
    # the reference families: a generator's hex is snapped to the nearest of these (the set the game was authored in)
    ref = {k: photic["tokens"]["dark"]["c-" + k] for k in CATEGORY}
    return render(order, default, ref), report


ALIASES = {
    # history.html
    "sf": "surf", "sf2": "surf2", "ctl": "sel", "px": "off",
    "p1": "c-blue", "p2": "c-amber", "p3": "c-jade", "p4": "c-gold", "p5": "c-ruby", "p6": "c-lime", "p7": "c-violet",
    "p8": "c-fire", "m0": "c-blue", "m1": "c-jade", "m2": "c-violet", "m4": "c-gold",
    # the classic loop map (atlas.template.html)
    "ground": "bg", "ground-deep": "deep", "surface": "surf", "surface-raised": "surf2", "text": "ink",
    "text-soft": "soft", "text-off": "off", "selection": "sel", "on-selection": "on-cta", "proposed": "prop",
    "proposed-fill": "prop", "on-fill": "on-cta", "planned": "plan", "hole": "bad",
    # flows
    "wire": "soft",
}


def _decl(t: dict, look: str) -> str:
    return ";".join([f"--{k}:{v}" for k, v in t.items()] + ["color-scheme:" + look])


def _aliases() -> str:
    """Older token names some pages still use, declared once: each follows whichever scheme is worn."""
    rows = [f"--{a}:var(--{b})" for a, b in ALIASES.items()]
    return ":root{" + ";".join(rows) + "}"


def render(schemes: list, default: str, ref: dict) -> str:
    d = next(x for x in schemes if x["id"] == default)
    css = ["/* GENERATED by Tools/Build/froglet_atlas schemes --write from the game's colour sets; edit schemes.py, "
           "never this block. */",
           f":root{{{_decl(d['tokens']['dark'], 'dark')}}}",
           f"@media (prefers-color-scheme:light){{:root:not([data-look]):not([data-theme=dark]){{{_decl(d['tokens']['light'], 'light')}}}}}",
           f":root[data-theme=light]:not([data-look]){{{_decl(d['tokens']['light'], 'light')}}}"]
    css.append(_aliases())
    for s in schemes:
        css.append(f":root[data-scheme={s['id']}]{{{_decl(s['tokens']['dark'], 'dark')}}}")
        css.append(f":root[data-scheme={s['id']}][data-look=light]{{{_decl(s['tokens']['light'], 'light')}}}")
    css.append(PICKER_CSS)
    meta = {"default": default, "ref": ref, "order": CATEGORY,
            "schemes": [{"id": s["id"], "name": s["name"], "line": s["line"], "sw": s["sw"], "bg": s["bg"]}
                        for s in schemes]}
    js = PICKER_JS.replace("__META__", json.dumps(meta, ensure_ascii=False, separators=(",", ":")))
    return BEGIN + "<style id=atlas-schemes>" + "\n".join(css) + "</style><script>" + js + "</script>" + END


PICKER_CSS = r"""
.asx-btn{display:inline-flex;align-items:center;gap:6px;height:30px;padding:0 10px;border-radius:999px;border:1px solid var(--line);background:var(--surf);color:var(--ink);font:600 12px "Chakra Petch",system-ui,sans-serif;cursor:pointer;white-space:nowrap}
.asx-btn:hover{border-color:var(--sel)}.asx-btn:focus-visible{outline:2px solid var(--sel);outline-offset:2px}
.asx-sw{display:inline-flex;gap:2px}.asx-sw i{width:8px;height:8px;border-radius:50%;display:block}
.asx-pop{position:fixed;z-index:2147483000;width:min(360px,94vw);max-height:min(560px,80vh);overflow:auto;background:var(--surf);color:var(--ink);border:1px solid var(--line);border-radius:14px;box-shadow:0 18px 48px rgba(0,0,0,.35);padding:12px;font:13px Aldrich,system-ui,sans-serif}
.asx-pop h4{margin:2px 4px 8px;font:600 11px "Chakra Petch",system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--soft)}
.asx-seg{display:flex;gap:4px;margin:0 4px 12px;padding:3px;border:1px solid var(--line);border-radius:999px}
.asx-seg button{flex:1;border:0;background:none;color:var(--soft);font:600 12px "Chakra Petch",system-ui,sans-serif;padding:5px 0;border-radius:999px;cursor:pointer}
.asx-seg button[aria-pressed=true]{background:var(--sel);color:var(--on-cta)}
.asx-list{display:grid;gap:4px}
.asx-row{display:grid;grid-template-columns:44px 1fr;gap:10px;align-items:center;text-align:left;border:1px solid transparent;background:none;color:var(--ink);padding:7px 8px;border-radius:10px;cursor:pointer;font:inherit}
.asx-row:hover{background:var(--surf2)}.asx-row[aria-pressed=true]{border-color:var(--sel);background:color-mix(in srgb,var(--sel) 10%,transparent)}
.asx-chip{position:relative;width:44px;height:30px;border-radius:8px;overflow:hidden;display:grid;grid-template-columns:repeat(4,1fr);align-items:end;padding:5px 5px;gap:3px}
.asx-chip i{height:12px;border-radius:3px}
.asx-row b{display:block;font-weight:400}.asx-row small{display:block;color:var(--soft);font-size:11px;line-height:1.3;margin-top:2px}
.asx-note{margin:10px 4px 2px;color:var(--soft);font-size:11px;line-height:1.4}
"""

PICKER_JS = r"""
(function(){
var S=__META__,root=document.documentElement,K='froglet-atlas-scheme',M='froglet-atlas-look';
function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
function put(k,v){try{v==null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(e){}}
function has(id){for(var i=0;i<S.schemes.length;i++)if(S.schemes[i].id===id)return true;return false}
function parentLook(){try{if(window.parent!==window){var p=window.parent.document.documentElement.getAttribute('data-look');if(p)return p}}catch(e){}return null}
function look(){var m=get(M);if(m==='light'||m==='dark')return m;var t=root.getAttribute('data-theme');if(t==='light'||t==='dark')return t;var p=parentLook();if(p)return p;return window.matchMedia&&matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'}
function apply(){var s=get(K);if(!has(s))s=S.default;var l=look(),ch=false;
 if(root.getAttribute('data-scheme')!==s){root.setAttribute('data-scheme',s);ch=true}
 if(root.getAttribute('data-look')!==l){root.setAttribute('data-look',l);ch=true}
 if(ch){S.v++;try{window.dispatchEvent(new CustomEvent('atlas-scheme',{detail:{scheme:s,look:l}}))}catch(e){}
  try{var f=document.querySelectorAll('iframe');for(var i=0;i<f.length;i++){var w=f[i].contentWindow;if(w&&w.ATLAS_SCHEMES)w.ATLAS_SCHEMES.apply()}}catch(e){}}}
S.v=0;S.apply=apply;
S.scheme=function(){return root.getAttribute('data-scheme')||S.default};
S.look=function(){return root.getAttribute('data-look')||look()};
S.lookChoice=function(){var m=get(M);return m==='light'||m==='dark'?m:'auto'};
S.pick=function(id){if(!has(id))return;put(K,id===S.default?null:id);apply()};
S.setLook=function(m){put(M,m==='light'||m==='dark'?m:null);apply()};
var cache={},cv=-1;
S.token=function(n){if(cv!==S.v){cache={};cv=S.v}if(n in cache)return cache[n];return cache[n]=getComputedStyle(root).getPropertyValue('--'+n).trim()};
S.family=function(name){return S.token('c-'+(name||'grey'))};
// OKLab hue and chroma of a hex colour, to snap a generator's colour to the nearest family of the worn set
function lab(h){h=String(h||'').replace('#','');if(h.length===3)h=h.replace(/./g,'$&$&');var n=parseInt(h.slice(0,6),16);if(!(n>=0))return null;
 var c=[(n>>16)&255,(n>>8)&255,n&255].map(function(v){v/=255;return v<=0.04045?v/12.92:Math.pow((v+0.055)/1.055,2.4)});
 var l=Math.cbrt(0.4122214708*c[0]+0.5363325363*c[1]+0.0514459929*c[2]),m=Math.cbrt(0.2119034982*c[0]+0.6806995451*c[1]+0.1073969566*c[2]),s=Math.cbrt(0.0883024619*c[0]+0.2817188376*c[1]+0.6299787005*c[2]);
 return[0.2104542553*l+0.793617785*m-0.0040720468*s,1.9779984951*l-2.428592205*m+0.4505937099*s,0.0259040371*l+0.7827717662*m-0.808675766*s]}
var refLab=null;
S.snap=function(hex){var x=lab(hex);if(!x)return'grey';var k=Math.hypot(x[1],x[2]);if(k<0.045)return'grey';
 if(!refLab){refLab={};for(var f in S.ref)if(f!=='grey')refLab[f]=lab(S.ref[f])}
 var best='grey',bd=1e9,h=Math.atan2(x[2],x[1]);for(var f2 in refLab){var r=refLab[f2],d=Math.abs(Math.atan2(r[2],r[1])-h);if(d>Math.PI)d=2*Math.PI-d;if(d<bd){bd=d;best=f2}}return best};
S.colour=function(hex){return S.family(S.snap(hex))};
// a set of category names -> distinct families, keeping each one's own hue where it can
S.assign=function(names,hint){var out={},used={},k=0,order=S.order.filter(function(f){return f!=='grey'});
 names.forEach(function(n){var h=hint&&hint(n);if(h==='none'){out[n]='grey';return}var f=h?S.snap(h):null;if(f&&f!=='grey'&&!used[f]){out[n]=f;used[f]=1}});
 names.forEach(function(n){if(out[n])return;var h=hint&&hint(n);if(h&&S.snap(h)==='grey'){out[n]='grey';return}for(var i=0;i<order.length;i++)if(!used[order[i]]){out[n]=order[i];used[order[i]]=1;return}out[n]=order[(k++)%order.length]});
 return out};
// the picker: a button that opens the schemes, Deep Sea / Shore, and Auto (follow Claude)
S.mount=function(el,opts){if(!el)return;opts=opts||{};var b=document.createElement('button');b.type='button';b.className='asx-btn';b.title='Colour scheme: the game\'s colour sets, dark or light';
 function label(){var s=null;for(var i=0;i<S.schemes.length;i++)if(S.schemes[i].id===S.scheme())s=S.schemes[i];b.innerHTML='<span class=asx-sw>'+(s?s.sw:[]).map(function(c){return'<i style="background:'+c+'"></i>'}).join('')+'</span>'+(opts.compact?'':'<span>'+(s?s.name:'Scheme')+'</span>')}
 label();window.addEventListener('atlas-scheme',label);el.appendChild(b);
 var pop=null;function close(){if(pop){pop.remove();pop=null;b.setAttribute('aria-expanded','false');document.removeEventListener('pointerdown',away,true);document.removeEventListener('keydown',esc,true)}}
 function away(e){if(pop&&!pop.contains(e.target)&&e.target!==b&&!b.contains(e.target))close()}
 function esc(e){if(e.key==='Escape'){e.stopPropagation();close();b.focus()}}
 function draw(){var cur=S.scheme(),lk=S.lookChoice(),light=S.look()==='light';
  pop.innerHTML='<h4>Light</h4><div class=asx-seg role=group aria-label="Light or dark">'+[['auto','Auto'],['dark','Deep Sea'],['light','Shore']].map(function(o){return'<button type=button data-look="'+o[0]+'" aria-pressed="'+(lk===o[0])+'">'+o[1]+'</button>'}).join('')+'</div>'+
  '<h4>Colour set</h4><div class=asx-list>'+S.schemes.map(function(s){return'<button type=button class=asx-row data-scheme="'+s.id+'" aria-pressed="'+(s.id===cur)+'"><span class=asx-chip style="background:'+s.bg[light?1:0]+'">'+s.sw.map(function(c){return'<i style="background:'+c+'"></i>'}).join('')+'</span><span><b>'+s.name+(s.id===S.default?' <small style="display:inline">· the game\'s</small>':'')+'</b><small>'+s.line+'</small></span></button>'}).join('')+'</div>'+
  '<div class=asx-note>The colour sets players wear in Cosmic Shore. Every page of the atlas wears the one you pick; Auto follows Claude\'s light or dark.</div>';
  pop.querySelectorAll('[data-look]').forEach(function(x){x.onclick=function(){S.setLook(x.dataset.look);draw()}});
  pop.querySelectorAll('[data-scheme]').forEach(function(x){x.onclick=function(){S.pick(x.dataset.scheme);draw()}})}
 b.onclick=function(){if(pop){close();return}pop=document.createElement('div');pop.className='asx-pop';pop.setAttribute('role','dialog');pop.setAttribute('aria-label','Colour scheme');document.body.appendChild(pop);draw();
  var r=b.getBoundingClientRect(),w=pop.offsetWidth;pop.style.top=Math.min(innerHeight-pop.offsetHeight-8,r.bottom+6)+'px';pop.style.left=Math.max(8,Math.min(innerWidth-w-8,r.right-w))+'px';
  b.setAttribute('aria-expanded','true');document.addEventListener('pointerdown',away,true);document.addEventListener('keydown',esc,true);var f=pop.querySelector('[aria-pressed=true]');if(f)f.focus()};
 return b};
window.ATLAS_SCHEMES=S;apply();
try{new MutationObserver(apply).observe(root,{attributes:true,attributeFilter:['data-theme']})}catch(e){}
try{matchMedia('(prefers-color-scheme: light)').addEventListener('change',apply)}catch(e){}
window.addEventListener('storage',function(e){if(e.key===K||e.key===M)apply()});
})();
"""


def sync_pages(block: str, write: bool) -> list[str]:
    """Pages whose block differs from `block` (and, with write, rewrites them). A page with no block is reported."""
    bad = []
    for name in PAGES:
        p = PAGE / name
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        if BEGIN not in text:
            bad.append(f"page/{name}: carries no {BEGIN} block")
            continue
        new = BLOCK_RE.sub(lambda m: block, text, count=1)
        if new != text:
            bad.append(f"page/{name}: its colour scheme block differs from page/schemes.html")
            if write:
                p.write_text(new, encoding="utf-8")
    return bad


def check() -> list[str]:
    """For `froglet_atlas check`: every page carries the committed block unchanged."""
    if not BLOCK_FILE.exists():
        return ["page/schemes.html is missing: run `froglet_atlas schemes --write`"]
    return sync_pages(BLOCK_FILE.read_text(encoding="utf-8").strip(), write=False)


def main(write: bool) -> int:
    try:
        block, report = build_block()
    except (OSError, SystemExit) as e:   # a checkout without the game's assets can still check the pages
        print(f"schemes: the game's colour sets could not be read ({e}); checking the pages against page/schemes.html")
        bad = check()
        print("\n".join(bad) or "schemes: every page carries page/schemes.html")
        return 1 if bad else 0
    if write:
        BLOCK_FILE.write_text(block + "\n", encoding="utf-8")
    elif not BLOCK_FILE.exists() or BLOCK_FILE.read_text(encoding="utf-8").strip() != block:
        print("schemes: page/schemes.html is behind the game's colour sets: run `froglet_atlas schemes --write`")
        return 1
    bad = sync_pages(block, write)
    low = [f"{s}/{look}: {k} {v}:1" for s, looks in report.items() for look, r in looks.items() for k, v in r.items()
           if v < (TEXT if k in ("ink", "soft", "danger") else MARK) - 0.05]
    print(f"schemes: {len(report)} colour sets x Deep Sea + Shore; {len(PAGES)} pages")
    for line in low:
        print("  low contrast:", line)
    if write:
        print("\n".join("  synced " + b.split(':')[0] for b in bad) or "  every page already carried the block")
        return 0
    print("\n".join(bad) or "schemes: every page carries page/schemes.html")
    return 1 if bad else 0
