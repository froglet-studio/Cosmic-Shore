# Turn field lab: bench, trainer and A/B scripts

The bench and trainer behind the learned turn field (`../field_*.json`). They were copied into the repo on 2026-12-24
from the lab session's working folder (`/mnt/project-files/vertex-turns/`, REPORT.md parts 1 to 5) so the field can be
retrained and every number re-checked from here. Run everything from `Tools/Build/fauna_kit/turn_field/`.

| file | what |
|---|---|
| `decode.py`, `forms.py`, `data.py` | the 22 corpus bodies (`../../shapeshifter/corpus`), with forward along +z; train on 14 and score on 9 held out (`TRAIN`, `TEST`). Cached under `$TURN_LAB_CACHE` (default `$TMPDIR/turn_lab_cache`) |
| `sim.py` | game-style swimming at 30 Hz: LightFauna steering, jostle, u-turns, the 0.2 s steering smoothing (`tau`, `head_smooth`), and the baselines (rigid, game lag, path follow, ragdoll) |
| `feats.py` | the turn history z (48 numbers), the same as `FaunaTurnField.History.Compute` (bar B24) |
| `metrics.py`, `evaluate.py` | scores (slip, stretch, head drift, wobble `hf`) and running a field on a body |
| `train.py` | trains a field (jax + optax, CPU, about 25 min for 2,000 steps). The balanced field is `param=rot M=8 w_st=0.05 steps=2000 out=runs/r1m8` |
| `train_jitter.py` | fine-tunes against wobble on a calm + jostled mix (REPORT part 3) |
| `steer_ab.py` | the steering-smoothing A/B (part 5) |
| `shipped.py` | loads the shipped fields and their matrices in the bench's format |
| `eval_matrix.py` | network vs single matrix, both fields, three kinds of swimming |
| `fixes_ab.py` | the audit's fixes against the game as shipped (2026-12-24) |
| `jitter_cause.py` | splits visible ribbon jitter into 30 Hz stepping and path wobble |

Needs numpy. `train.py` also needs `pip install jax optax` (not installed in every sandbox; the copy was not re-run
here). After retraining: export the run's weights to `../field_<name>.json` (the lab's `export_model.py` format: `W`,
`M`, `param`, `zmax`), then run `../fit_matrix.py`, `../export_fields.py`, `../field_ref.py` and
`bash ../../../shapeshifter_harness/run.sh`. A new basis means a re-bake of the meshes (`unity_port.py`).
