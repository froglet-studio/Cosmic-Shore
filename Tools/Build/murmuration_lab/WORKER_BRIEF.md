# Worker brief: murmuration flyer fauna (Cosmic Shore learned ecology)

Goal: invent and tune NEW flying-flock species (bird/insect-like murmurations) with clearly
distinct, game-readable behaviors. Each species = parameters + optional custom force hook
on top of the shared simulator.

Shared lib: /mnt/project-files/murmuration_fauna/flocklab.py (read it first; ~150 lines).
`simulate(params, extra_force)`, `metrics(sim)`, `random_search(base, space, score_fn)`,
`render_gif(sim, path, colors=..., color=..., bg=..., title=...)`.
extra_force(state, t, rng) gets state dict with pos (N,3), vel, idx (kNN indices), p, mem (persistent dict) and returns (N,3) acceleration.
Do NOT edit flocklab.py (other workers share it). Copy/extend inside your own species file if needed.
numpy, pillow, matplotlib are installed. 4 CPUs shared by 6 workers: keep N<=400, steps<=500, searches <=30 sims.
Baseline note: default k=7 tends to fragment into small clumps; raise w_coh / k or roost pull for one coherent cloud.

For EACH species, write to /mnt/project-files/murmuration_fauna/species/<slug>/ :
- species.py : self-contained (imports flocklab via sys.path.insert(0,'/mnt/project-files/murmuration_fauna')), defines PARAMS, extra_force (or None), and `if __name__=='__main__':` that re-simulates and writes the gif.
- <slug>.gif : rendered with render_gif(every=2, size=360), a distinct species colour palette, title=species name. Keep each under ~3 MB.
- metrics.json : flocklab.metrics output + your own behavior-specific metric(s) + search stats (n sims, best score).
- card.md : name, 1-line flavor text for the game, behavior rule (what's new vs baseline boids), target signature + score function, measured result, honest notes on what did/didn't work, and a Unity port hint (which params map to a Cosmic Shore flock controller).
Process per species: design rule -> quick random_search (or hand-tune) against a score that measures the intended signature -> render the best -> LOOK at 1-2 frames (extract with PIL, Read the PNG) and iterate once if it doesn't look like the intent.
Hard time limit: finish all files within 14 minutes of starting, even if a species is rough (say so in its card). Final reply: a compact table of slug | one-line behavior | key metric | did it work (yes/partly/no).
Do not touch any other folder in /mnt/project-files/ and use trailing slashes on paths there.
