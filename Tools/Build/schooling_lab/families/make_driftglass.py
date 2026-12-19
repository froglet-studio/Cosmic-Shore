"""Driftglass family: luminous schooling swimmers of nebula currents. Usage: python make_driftglass.py [slug ...] [--nofit]"""
import sys, json, time
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from school_sim import Genome, avg_metrics, score, fit, render_gif, save_species
OUT = os.environ.get("SCHOOL_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "driftglass")) + "/"; os.makedirs(OUT, exist_ok=True)
D = dict(Genome().p)
def G(n, **kw):
    q = dict(D); q.update(kw); return Genome(q, n)
SP = {
 "prism-ribbon": dict(name="Prism Ribbon Dart",
   g=G(140, w_ali=3.2, r_ali=5.0, w_sep=1.2, level=1.8, v_min=1.4, v_max=2.4, noise=0.02, turn=0.3, home=0.2, r_coh=10, w_coh=1.5),
   target=dict(polar=0.9, flatness=0.85, speed_cv=0.05, groups=1, extent=9.0),
   free=["w_ali","r_ali","w_coh","r_coh","level","w_sep","noise"],
   style=dict(bg=(10,4,30), body=(255,120,230), accent=(255,255,200), glyph="dart", scale=1.6, view=1.25, orbit=0.006),
   note="Ultra-polarised flat sheet that streaks along crystal trails like a thrown ribbon; players drafting behind it gain a speed boost."),
 "halo-mill": dict(name="Halo Mill Wheelfin",
   g=G(200, mill=1.1, w_ali=1.4, w_coh=1.2, r_coh=8, r_sep=1.8, w_sep=3.0, level=1.2, v_min=0.9, v_max=1.5, home=0.15),
   target=dict(mill=0.8, polar=0.1, extent=5.0, flatness=0.75),
   free=["mill","w_ali","w_coh","r_coh","home","level","w_sep"],
   style=dict(bg=(2,16,26), body=(90,255,200), accent=(255,255,255), glyph="fish", scale=0.8, view=0.35, orbit=0.003),
   note="Spins in a slow glowing torus around gravity wells, marking wormhole mouths; ships passing through the hole are spun outward."),
 "lantern-bloom": dict(name="Lantern Bloom",
   g=G(110, pulse_amp=1.4, pulse_hz=0.12, pulse_sync=0.9, level=0.0, w_ali=0.4, w_coh=0.8, r_coh=9, r_sep=1.6, w_sep=2.0, v_max=1.8, noise=0.1, vert_osc=0.4),
   target=dict(speed_cv=0.7, polar=0.35, nnd=1.3, flatness=0.35),
   free=["pulse_amp","pulse_hz","pulse_sync","w_ali","w_coh","r_sep","w_sep","noise"],
   style=dict(bg=(20,6,12), body=(255,170,60), accent=(255,230,160), glyph="jelly", scale=1.3, view=0.6, orbit=0.004),
   note="Loose 3D bloom of jellies that pulse in near-unison, a heartbeat of light drifting in warm nebula shallows; synced pulses charge nearby ship shields."),
 "twin-wraith": dict(name="Twin Wraith Eel",
   g=G(160, split=1.0, w_ali=2.2, w_coh=1.0, r_coh=6, level=1.0, v_min=1.0, v_max=1.8, home=0.25, w_sep=2.0, r_ali=5),
   target=dict(groups=2, polar=0.6, speed_cv=0.08),
   free=["w_ali","w_coh","r_coh","home","r_ali","w_sep","noise"],
   style=dict(bg=(4,4,18), body=(170,140,255), accent=(255,255,255), glyph="eel", scale=1.7, view=0.9, orbit=0.005),
   note="Two rival eel-schools braid past each other but never merge, twisting through debris fields; flying between them makes them close like a pincer."),
 "scatterglint": dict(name="Scatterglint Minnow",
   g=G(220, pred_w=5.0, pred_r=9.0, w_ali=1.2, w_coh=0.5, r_coh=4, v_min=0.6, v_max=2.6, turn=0.5, noise=0.15, home=0.1),
   target=dict(groups=5, speed_cv=0.3, polar=0.45),
   free=["pred_w","pred_r","w_coh","r_coh","w_ali","noise","home","v_min"],
   style=dict(bg=(0,10,8), body=(200,255,90), accent=(255,255,255), glyph="fish", scale=0.6, view=1.45, orbit=0.002),
   note="Skittish glitter-shoal constantly shattered by a circling hunter into fleeing fragments; prey bait for predator fauna on the outer reefs."),
 "tidevault": dict(name="Tidevault Pearl",
   g=G(180, w_coh=3.0, r_coh=12, r_sep=0.5, w_sep=1.0, w_ali=0.3, level=0.0, vert_osc=1.2, v_min=0.3, v_max=0.9, noise=0.2, home=0.3),
   target=dict(nnd=0.45, extent=1.5, polar=0.25, flatness=0.15),
   free=["w_coh","r_coh","r_sep","w_sep","w_ali","noise","home","vert_osc"],
   style=dict(bg=(8,8,24), body=(200,220,255), accent=(120,200,255), glyph="orb", scale=1.1, view=0.15, orbit=0.008),
   note="A tight churning pearl-ball that rises and sinks on a diel tide through deep vents; harvesting it crystallises Prisms."),
}
if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nofit = "--nofit" in sys.argv
    budget = int(dict(a.split("=") for a in sys.argv[1:] if a.startswith("--budget=")).get("--budget", 24)) if any(a.startswith("--budget=") for a in sys.argv) else 24
    for slug in (args or SP):
        s = SP[slug]; t0 = time.time()
        g = s["g"]
        m0 = avg_metrics(g, steps=200); s0 = score(m0, s["target"])
        print(slug, "seed", {k: round(v, 2) for k, v in m0.items()}, round(s0, 3), flush=True)
        fitted = False
        if not nofit:
            gb, sb, _ = fit(s["target"], g, budget=budget, steps=200, free=s["free"], log=lambda x: None)
            if sb > s0: g, fitted = gb, True
        m = avg_metrics(g, steps=200); sc = score(m, s["target"])
        print(slug, "final", {k: round(v, 2) for k, v in m.items()}, round(sc, 3), f"{time.time()-t0:.0f}s", flush=True)
        render_gif(g, OUT + slug + ".gif", s["style"], steps=300, every=3, size=360, title=s["name"])
        save_species(OUT + slug + ".json", s["name"], g, s["target"], m, sc, s["style"],
                     s["note"] + ("" if fitted else " [unfitted seed]"))
