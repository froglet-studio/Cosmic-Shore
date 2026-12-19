"""Evader family: prey schools defined by their reaction to a circling hunter (red marker = hunter / player ship).
Usage: python make_predator.py [slug ...] [--nofit]   """
import sys, time
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from school_sim import Genome, avg_metrics, score, fit, render_gif, save_species
OUT = os.environ.get("SCHOOL_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "predator")) + "/"; os.makedirs(OUT, exist_ok=True)
D = dict(Genome().p)
def G(n, **kw):
    q = dict(D); q.update(kw); return Genome(q, n)
SP = {
 "flashburst-sardine": dict(name="Flashburst Sardine",
   g=G(200, pred_w=6.0, pred_r=7.0, w_ali=2.0, r_ali=3.0, w_coh=1.4, r_coh=7, w_sep=2.0, r_sep=1.0, v_min=0.8, v_max=3.2, turn=0.8, level=1.2, home=0.25, noise=0.04),
   target=dict(polar=0.6, groups=1, speed_cv=0.35, nnd=1.0, flatness=0.7),
   free=["pred_w","pred_r","w_coh","r_coh","w_ali","v_max","turn","home"],
   style=dict(bg=(4,12,28), body=(190,215,255), accent=(255,255,255), glyph="fish", scale=0.7, view=1.4, orbit=0.0),
   note="Tight silver ball that bursts outward in a flash-expansion when a hunter (or the player's ship) dives in, then snaps back together; the burst briefly blinds sensors."),
 "fountain-herring": dict(name="Fountain Herring",
   g=G(180, pred_w=5.0, pred_r=10.0, split=1.0, w_ali=2.4, r_ali=4.0, w_coh=1.0, r_coh=7, r_sep=1.6, w_sep=2.5, v_min=1.0, v_max=2.2, turn=0.5, level=1.4, home=0.2, noise=0.03),
   target=dict(groups=2, polar=0.55, speed_cv=0.15, flatness=0.8),
   free=["pred_w","pred_r","split","w_coh","r_coh","w_ali","home"],
   style=dict(bg=(6,20,30), body=(120,230,210), accent=(230,255,250), glyph="fish", scale=0.9, view=1.45, orbit=0.0),
   note="Fountain-effect school: parts into two streams around the hunter and rejoins behind it; ships that chase it end up flanked by both halves."),
 "vacuole-drift": dict(name="Vacuole Driftling",
   g=G(220, pred_w=3.0, pred_r=5.0, w_ali=0.6, w_coh=1.2, r_coh=12, w_sep=1.8, r_sep=1.4, v_min=0.4, v_max=1.4, turn=0.4, level=1.6, home=0.35, noise=0.08),
   target=dict(polar=0.2, groups=1, extent=7.0, nnd=1.3, flatness=0.85),
   free=["pred_w","pred_r","w_coh","r_coh","w_sep","home","noise"],
   style=dict(bg=(16,6,26), body=(240,170,255), accent=(255,240,255), glyph="orb", scale=0.9, view=1.5, orbit=0.0),
   note="Broad, slow glowing sheet that never flees, just opens a clean hole that tracks the hunter; the player's ship carves a visible vacuole wherever it flies."),
 "krill-haze": dict(name="Krill Haze",
   g=G(260, pred_w=2.0, pred_r=4.0, w_ali=0.2, w_coh=2.2, r_coh=10, w_sep=1.0, r_sep=0.5, v_min=0.2, v_max=1.0, turn=0.9, level=0.0, home=0.4, noise=0.5, blind=0.0),
   target=dict(polar=0.1, nnd=0.5, speed_cv=0.5, flatness=0.25, groups=1),
   free=["w_coh","r_coh","w_sep","r_sep","noise","home","pred_w"],
   style=dict(bg=(20,8,6), body=(255,130,90), accent=(255,220,180), glyph="dart", scale=0.6, view=0.9, orbit=0.004),
   note="Dense, jittery, unpolarised 3D cloud that barely reacts to hunters, only shivering at the edge; a feeding ground — scooping it fuels boost."),
 "shimmer-mackerel": dict(name="Shimmer Mackerel Column",
   g=G(160, pred_w=3.5, pred_r=8.0, mill=0.9, w_ali=1.8, r_ali=4, w_coh=1.4, r_coh=8, level=0.4, vert_osc=1.2, v_min=1.2, v_max=2.4, turn=0.5, home=0.2, noise=0.03),
   target=dict(mill=0.6, polar=0.25, flatness=0.35, speed_cv=0.12, groups=1),
   free=["mill","pred_w","pred_r","w_coh","r_coh","vert_osc","level"],
   style=dict(bg=(4,10,22), body=(110,190,255), accent=(255,255,255), glyph="dart", scale=1.0, view=0.7, orbit=0.006),
   note="Tall spinning column that tightens its mill and shimmers when a hunter circles; a living vortex that slingshots ships flying through its axis."),
}
if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nofit = "--nofit" in sys.argv
    for slug in (args or SP):
        s = SP[slug]; t0 = time.time(); g = s["g"]
        m0 = avg_metrics(g, steps=200); s0 = score(m0, s["target"])
        print(slug, "seed", {k: round(v, 2) for k, v in m0.items()}, round(s0, 3), flush=True)
        fitted = False
        if not nofit:
            gb, sb, _ = fit(s["target"], g, budget=24, steps=200, free=s["free"], log=lambda x: None)
            if sb > s0: g, fitted = gb, True
        m = avg_metrics(g, steps=200); sc = score(m, s["target"])
        print(slug, "final", {k: round(v, 2) for k, v in m.items()}, round(sc, 3), "fitted" if fitted else "seed", f"{time.time()-t0:.0f}s", flush=True)
        render_gif(g, OUT + slug + ".gif", s["style"], steps=300, every=3, size=360, title=s["name"])
        save_species(OUT + slug + ".json", s["name"], g, s["target"], m, sc, s["style"],
                     s["note"] + ("" if fitted else " [unfitted seed]"))
