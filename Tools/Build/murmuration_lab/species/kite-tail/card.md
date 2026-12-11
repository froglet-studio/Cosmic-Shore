# Kite-Tail
*"A blazing head and a ribbon of a tail that writes its own past across the sky."*

**Behavior rule (new vs baseline boids).** Every bird has a fixed rank u in [0,1]. The **head** (u < 0.15) chases a wandering Lissajous lure and packs together with extra head cohesion. **Tail** birds steer toward the head's *past path* (head-centroid history sampled at lag = u * max_lag steps) and are pulled toward the 8 birds just ahead of them in rank (**chain cohesion**). Alignment weight falls off linearly with u (`w_align_head*(1-u)`), and per-bird cruise speed has a gradient (`speed_drop`).

**Target signature / score.** Dense head plus a long, smooth, sinuous tail.
v1 score: `min(elongation,8) + min(tail/head spread ratio,4) + 2*min(sinuosity,1.6) - 0.05*max(0,spread-25)`. I found this rewarded tangled tails; the final pick was by eye plus these new metrics: `tail_arc_over_head_radius` (tail length in head radii) and `max_chain_gap`.

**Measured (500 steps).** tail arc **64 head radii**, tail/head spread ratio **5.9**, sinuosity 2.0 (curvy, not tangled), PCA elongation 2.2 (low because the tail curls into S/J shapes), max chain gap 6.7 (one short break visible occasionally).

**Honest notes.** v1 (path-following only) gave a gappy head and a tail that knotted up. Its random search (10 sims, best 10.9) optimized the wrong thing. v2 adds chain cohesion and a linear path spring and looks clearly comet-like: a red-orange head and a yellow-green-teal tail tracing S-curves. That one was hand-tuned (2 sims, no search). The intended speed gradient did *not* show up as measured: speed_rank_corr = +0.29, so tail birds actually fly faster because they cut corners chasing the path. The look comes from lag and alignment falloff, not from speed.

**Unity port hint.** Keep a ring buffer of head-centroid positions (about 140 entries at the sim tick). Agent i gets `rank u = i/N`. Tail steer: `wPath*(history[t - u*maxLag] - p) + wChain*(mean(p[i-8..i-1]) - p)`; the head steers to a lure transform. Index-ordered agents mean the chain term is a sliding-window sum with no neighbour search. Key params: head_frac 0.15, max_lag 140, w_path 1.5, w_chain 0.8, chain_w 8, w_lure 3, head_coh 1.5, v0 2.4. Gameplay: the tail replays the head's path, so it can work as a readable "tracer" that shows the player where the flock has been.
