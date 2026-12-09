"""Pulsefloat family: jelly/salp/siphonophore-like pulsing collectives. Usage: python make_jelly.py [slug ...] [--nofit] [--budget=N]"""
import sys, time
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from school_sim import Genome, avg_metrics, score, fit, render_gif, save_species
OUT = os.environ.get("SCHOOL_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "jelly")) + "/"; os.makedirs(OUT, exist_ok=True)
D = dict(Genome().p)
def G(n, **kw):
    q = dict(D); q.update(kw); return Genome(q, n)
SP = {
 "moonbell-bloom": dict(name="Moonbell Bloom",
   g=G(120, pulse_amp=1.6, pulse_hz=0.1, pulse_sync=1.0, level=0.0, w_ali=0.3, w_coh=1.0, r_coh=10, r_sep=1.4, w_sep=1.8, v_min=0.1, v_max=1.6, noise=0.08, home=0.15, blind=0.0),
   target=dict(speed_cv=0.8, polar=0.3, flatness=0.3, groups=1, nnd=1.2),
   free=["pulse_amp","pulse_hz","w_ali","w_coh","r_sep","w_sep","noise"],
   style=dict(bg=(4,10,28), body=(190,210,255), accent=(255,200,255), glyph="jelly", scale=0.75, view=0.8, orbit=0.004),
   note="A loose 3D bloom of moon-jellies that contract in perfect unison, a slow heartbeat of pale light in calm nebula lagoons; synced pulses emit a shield-charging shockwave."),
 "salpline-chain": dict(name="Salpline Chain",
   g=G(100, leader_frac=0.05, leader_w=2.0, w_ali=4.0, r_ali=8.0, w_coh=0.5, r_coh=4.0, r_sep=0.6, w_sep=0.8, level=2.0, v_min=1.0, v_max=1.4, turn=0.15, pulse_amp=0.3, pulse_hz=0.2, pulse_sync=0.4, noise=0.0, home=0.0),
   target=dict(polar=0.95, flatness=0.7, speed_cv=0.1, extent=9.0),
   free=["leader_w","r_ali","w_coh","r_coh","w_sep","r_sep"],
   style=dict(bg=(2,14,20), body=(140,255,230), accent=(255,255,255), glyph="orb", scale=1.3, view=1.2, orbit=0.005),
   note="Leader-towed salp chain stretched into a long glassy column that cruises current lanes between crystal fields; ships can surf its wake like a rail."),
 "siphon-crown": dict(name="Siphon Crown Colony",
   g=G(160, mill=0.9, pulse_amp=0.9, pulse_hz=0.15, pulse_sync=0.7, w_coh=2.2, r_coh=10, w_ali=1.0, r_sep=1.0, w_sep=2.2, level=0.4, v_min=0.4, v_max=1.3, home=0.2, noise=0.05),
   target=dict(mill=0.7, polar=0.15, extent=4.0, speed_cv=0.4),
   free=["mill","pulse_amp","w_coh","r_coh","w_ali","w_sep","home"],
   style=dict(bg=(18,4,22), body=(255,110,170), accent=(255,220,120), glyph="jelly", scale=0.9, view=0.4, orbit=0.003),
   note="A siphonophore colony coiled into a pulsing crown around gravity wells; its stinging ring slows any ship crossing its centre."),
 "combdrift-veil": dict(name="Combdrift Veil",
   g=G(140, pulse_amp=1.2, pulse_hz=0.25, pulse_sync=0.0, level=0.0, w_ali=0.2, w_coh=0.4, r_coh=7, r_sep=1.8, w_sep=1.5, v_min=0.05, v_max=1.4, noise=0.25, home=0.12, blind=0.0),
   target=dict(speed_cv=0.7, polar=0.12, nnd=1.8, flatness=0.15, groups=2),
   free=["pulse_amp","pulse_hz","w_coh","r_coh","noise","w_sep","home"],
   style=dict(bg=(0,6,14), body=(120,255,255), accent=(255,120,255), glyph="orb", scale=0.8, view=1.0, orbit=0.006),
   note="Desynchronised comb-jellies drifting as a diffuse shimmering veil, each rippling on its own beat; drifts through dark voids as living rainbow fog."),
 "pyroswarm": dict(name="Pyrosome Ember Swarm",
   g=G(200, pulse_amp=0.8, pulse_hz=0.3, pulse_sync=0.5, w_ali=2.0, r_ali=4.0, w_coh=1.4, r_coh=8, r_sep=0.8, w_sep=2.0, level=0.2, v_min=0.7, v_max=2.0, noise=0.1, home=0.15, vert_osc=0.6),
   target=dict(polar=0.7, speed_cv=0.3, flatness=0.5, extent=5.0, groups=1),
   free=["pulse_amp","w_ali","r_ali","w_coh","r_coh","noise","home"],
   style=dict(bg=(20,4,2), body=(255,140,40), accent=(255,240,160), glyph="eel", scale=1.0, view=0.6, orbit=0.004),
   note="A pyrosome swarm of ember-glowing tubes that migrates vertically on a diel tide, flashing in rippling waves; touching it ignites a chain of light boosting nearby ships."),
}
if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nofit = "--nofit" in sys.argv
    budget = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--budget=")), 24)
    for slug in (args or SP):
        s = SP[slug]; t0 = time.time(); g = s["g"]
        m0 = avg_metrics(g, steps=200); s0 = score(m0, s["target"])
        print(slug, "seed", {k: round(v, 2) for k, v in m0.items()}, round(s0, 3), flush=True)
        fitted = False
        if not nofit:
            gb, sb, _ = fit(s["target"], g, budget=budget, steps=200, free=s["free"], log=lambda x: None)
            if sb > s0: g, fitted = gb, True
        m = avg_metrics(g, steps=200); sc = score(m, s["target"])
        print(slug, "final", round(sc, 3), "fitted" if fitted else "unfitted", f"{time.time()-t0:.0f}s", flush=True)
        render_gif(g, OUT + slug + ".gif", s["style"], steps=300, every=3, size=360, title=s["name"])
        save_species(OUT + slug + ".json", s["name"], g, s["target"], m, sc, s["style"],
                     s["note"] + ("" if fitted else " [unfitted seed]"))
