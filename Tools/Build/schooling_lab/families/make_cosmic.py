"""Omnicrystal family: Cosmic Shore space-ocean swimmers tied to crystals. Usage: python make_cosmic.py [slug ...] [--nofit]"""
import sys, time
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from school_sim import Genome, avg_metrics, score, fit, render_gif, save_species
OUT = os.environ.get("SCHOOL_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "cosmic")) + "/"; os.makedirs(OUT, exist_ok=True)
D = dict(Genome().p)
def G(n, **kw):
    q = dict(D); q.update(kw); return Genome(q, n)
SP = {
 "omnicrystal-orbiter": dict(name="Omnicrystal Orbiter",
   g=G(200, mill=1.3, w_ali=1.2, w_coh=1.6, r_coh=9, r_sep=1.6, w_sep=3.0, level=1.4, v_min=1.0, v_max=1.6, home=0.3),
   target=dict(mill=0.85, polar=0.08, extent=4.5, flatness=0.8),
   free=["mill","w_ali","w_coh","r_coh","home","level","w_sep"],
   style=dict(bg=(6,4,22), body=(140,220,255), accent=(255,255,255), glyph="orb", scale=0.9, view=0.35, orbit=0.004),
   note="A bright shell of crystal motes milling around an Omnicrystal nucleus; its rotation speed telegraphs how charged the crystal is, and breaking the ring scatters free Prisms."),
 "prism-minnow": dict(name="Prism Minnow",
   g=G(180, w_ali=3.5, r_ali=5.5, w_sep=2.0, r_sep=0.8, w_coh=1.2, r_coh=8, level=1.6, v_min=1.6, v_max=2.2, noise=0.01, turn=0.4, home=0.15),
   target=dict(polar=0.95, nnd=0.9, speed_cv=0.04, groups=1, flatness=0.6),
   free=["w_ali","r_ali","w_coh","r_coh","w_sep","r_sep","noise"],
   style=dict(bg=(4,10,24), body=(120,255,240), accent=(255,140,255), glyph="dart", scale=1.4, view=0.15, orbit=0.003),
   note="Crisp, lockstep shard-school that flashes in unison like a thrown handful of crystal; follow it to find fresh crystal spawns."),
 "gyroid-eel": dict(name="Gyroid Eel",
   g=G(150, w_ali=2.0, r_ali=4.0, w_coh=0.8, r_coh=7, level=0.2, vert_osc=1.2, v_min=0.9, v_max=1.6, noise=0.06, home=0.2, w_sep=1.8),
   target=dict(polar=0.6, flatness=0.3, extent=6.0, speed_cv=0.12),
   free=["w_ali","r_ali","w_coh","r_coh","vert_osc","level","noise"],
   style=dict(bg=(10,2,20), body=(200,120,255), accent=(120,255,200), glyph="eel", scale=1.5, view=0.8, orbit=0.006),
   note="Eels that drape into an undulating minimal-surface sheet, folding through crystal lattices; ships that skim the sheet ride its wave crests."),
 "quasicrystal-dart": dict(name="Quasicrystal Dart",
   g=G(180, split=1.0, mill=1.0, w_ali=1.5, w_coh=1.2, r_coh=6, level=1.4, v_min=1.0, v_max=1.8, home=0.35, w_sep=2.4),
   target=dict(groups=2, mill=0.6, polar=0.15, flatness=0.75),
   free=["mill","w_ali","w_coh","r_coh","home","w_sep"],
   style=dict(bg=(16,6,4), body=(255,190,90), accent=(255,255,220), glyph="dart", scale=0.9, view=0.7, orbit=0.004),
   note="Two interleaved dart-rings that refuse to merge, wheeling past each other in a never-repeating quasicrystal pattern; threading the gap between rings charges boost."),
 "aurora-ribbon": dict(name="Aurora Ribbon",
   g=G(160, w_ali=3.0, r_ali=6.0, w_coh=0.7, r_coh=10, level=2.0, v_min=1.2, v_max=2.6, noise=0.02, turn=0.2, home=0.1, w_sep=1.0, leader_frac=0.1),
   target=dict(polar=0.85, flatness=0.92, extent=10.0, speed_cv=0.15),
   free=["w_ali","r_ali","w_coh","r_coh","level","noise","leader_frac"],
   style=dict(bg=(2,8,14), body=(100,255,150), accent=(255,120,220), glyph="eel", scale=1.2, view=1.4, orbit=0.003),
   note="Long, paper-flat streamers that curtain across crystal fields like aurora; they glow brighter near high-value crystals."),
}
if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nofit = "--nofit" in sys.argv
    budget = 14
    for slug in (args or SP):
        s = SP[slug]; t0 = time.time(); g = s["g"]
        m0 = avg_metrics(g, steps=200); s0 = score(m0, s["target"])
        print(slug, "seed", {k: round(v, 2) for k, v in m0.items()}, round(s0, 3), flush=True)
        fitted = False
        if not nofit:
            gb, sb, _ = fit(s["target"], g, budget=budget, steps=200, free=s["free"], log=lambda x: None)
            if sb > s0: g, fitted = gb, True
        m = avg_metrics(g, steps=200); sc = score(m, s["target"])
        print(slug, "final", {k: round(v, 2) for k, v in m.items()}, round(sc, 3), "fitted" if fitted else "seed", f"{time.time()-t0:.0f}s", flush=True)
        render_gif(g, OUT + slug + ".gif", s["style"], steps=300, every=3, size=360, title=s["name"])
        save_species(OUT + slug + ".json", s["name"], g, s["target"], m, sc, s["style"],
                     s["note"] + ("" if fitted else " [unfitted seed]"))
