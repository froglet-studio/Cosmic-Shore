# Burrowing-grazer ecology lab

A flora-coupled simulation for ground fauna (grazers and burrowers), made 2026-12-05 for the NCA "learned ecology"
lab. It decides which grazing/burrowing behaviours are worth a body; the bodies themselves are made with
`/fauna-maker` (Round 12 of `Docs/Studios/FAUNA_LAB.md`: Rootvole, Glasscud, Plowsnout).

- `grazer_lab.py`: the world (a 48x48 torus: surface flora, roots, tunnels, soil fertility) and 12 species, each a
  small neural controller evolved with `pareto_complexity.ParetoSearch` (score up, parameters down).
  `python3 grazer_lab.py <species> <generations> <outdir>`.
- `designed_fauna.py`: the same world with interpretable rule controllers and body traits, filled by MAP-Elites over
  time underground x herd cohesion x ecological signature. `python3 designed_fauna.py <seed> <seconds> <out.json>`.
- `assemble.py`, `render.py`: merge both into `BESTIARY.md` / `bestiary.json` and render GIFs (run from this folder,
  after the two above have written `out/` and `dout/`).
- `pareto_complexity.py`: a copy of the lab's search engine (the original is in the nca_ecology_lab Drive folder).

Known limit: flora regrows too fast and fills the map, so the `sustain` and `spread` scores are nearly free. Lower the
growth in `step_world` before trusting them. Nothing here is in the game.
