# Turn field trial: network vs single matrix, and each fix on its own

Garrett, 2026-12-20: "make something i can use to test and de-risk your suggestions ... compare both the advanced and
simplified versions to make sure we don't lose quality in the pursuit of simplicity."

**Decision 2026-12-20 (Garrett, on the comparison page): "the single matrix seems just as good. in the comparison page
the jitter is seen equally on both."** So the matrix is now the default bend; the network stays one switch away for
comparison until the in-game check agrees, then it goes. The fixes that passed their A/B (below) are on by default;
"Old game (network, no fixes)" in the window brings back the 2026-12-19 behaviour for comparison.

## Where
- **In Unity (Play mode):** FrogletTools ▸ Ecology ▸ Fauna ▸ Turn Field Trial (`FaunaTurnTrialWindow`, switches in
  `FaunaTurnTrial`). Grown fauna only (the 19 species with a baked turn basis). Every Play starts at the defaults unless
  "Keep these switches for the next Play" is on.
- **In a browser:** https://claude.ai/artifact/4XUdP9HKeHUioGMnJqsdEu (two panes, same creature, same path; a blind
  mode that hides which side is which; the same switches; live gap and wobble numbers).

## The two versions
- **Matrix** (default): A(z) = clip(z) Wz, one 48 x 48 matrix fitted to the network by least squares (`fit_matrix.py`, R² 0.995).
  Same per-vertex basis, so no mesh changes. Both ship in `FaunaTurnFields.bytes` (version 2); the networks keep their
  indices.
- **Network** (the old default): A(z) = tanh(z W1) W2, the trained field.
- **Split**: every other creature on the network, so both swim in one shot.

Bench (9 creatures it never trained on, 4 unseen paths each; slip = sideways vertex motion vs a rigid body, lower is better):

| swimming | balanced network | balanced matrix | smooth network | smooth matrix |
|---|---|---|---|---|
| calm | 0.260x | 0.273x | 0.444x | 0.453x |
| jostled | 0.386x | 0.395x | 0.555x | 0.559x |
| jostled + 0.2 s steering smoothing (the game today) | 0.333x | 0.336x | 0.514x | 0.518x |

Stretch, head drift and wobble differ by 3% or less, and slightly favour the matrix. The worst single creature is the
Shark swimming calm, where the matrix slips 7.6% more. On the comparison page the mean gap between the two bodies is
0.25% of body length. The worst vertex gap is 0.5% at the median and 3.5% at p99, reaching 10% only in extreme turns.

## The fixes (each its own switch), A/B against the game as shipped (2026-12-24)

Bench: `lab/fixes_ab.py`, matrix balanced field, 9 unseen bodies x 4 unseen paths, the game's 0.1 s history low-pass and
0.2 s steering smoothing. Slip is relative to rigid (lower is better). Jostled / calm / u-turns.

| switch | default | result | why |
|---|---|---|---|
| Keep the bend through fades | **on** | passes | without it, a body whose fade starts mid-turn snaps straight by its whole bend: median 10-21% of body length, p90 about 30% |
| Cap the bend at 0.4 body lengths | **on** | passes | triggers on 5.1% / 2.8% / 0% of frames. Largest offset 0.64 L becomes 0.36 L, inside the bounds margin. Slip costs +5% / +3% / 0%, stretch improves slightly |
| Sample after the body moves | **on** | passes | the history is half a sample fresher. Slip 0.426x to 0.396x jostled, 0.353x to 0.328x calm (-7%) |
| Smooth over hitches | **on** | passes, small | after a 0.25 s stall the shipped history is off the true path by 2.5% of body length for half a second; with the fix, by 0. The pop during the stall itself barely changes (11.2% to 10.7%): that is real motion |
| Blend between 30 Hz samples | off | **fails** | it delays the bend by a sample: slip 0.426x to 0.493x (+16%) to remove a judder of only 0.13% of body length |

**The jitter Garrett saw on both sides of the page** (`lab/jitter_cause.py`, ribbon vertices):
- The old page stepped the whole body every 30 Hz sample (about 5% of body length per step) while the camera moved
  smoothly, a mean judder of 1.2-1.3% of body length. Rigid was the same as either field. That was most of it. The
  page now moves bodies smoothly, as the game does.
- The rest is the path. Ribbon wobble is 0.55% calm, 1.0% jostled and 0.69% jostled with steering smoothing, for a
  rigid body too. The field adds about 0.03%.
- In the game the bend alone steps by 0.13% of body length, against ribbons 1-6% wide.

## What passes
- Matrix vs network: in Split, you cannot tell which creatures are on the matrix. The trial window's measured gap stays
  under about 2% of body length while turning. If you can tell, it fails: keep the network.
- A fix passes when the thing it targets is gone and nothing else looks worse: compare against "Old game (network, no
  fixes)". A fix that changes nothing visible is not worth keeping.
- Once you pick, the chosen switches become the defaults in a follow-up PR. The network and the matrix can't both stay
  for good: drop the one that loses.

## Retrain and re-check
The bench and trainer are in `lab/` (README there).

## Regenerate
`python3 fit_matrix.py && python3 export_fields.py && python3 field_ref.py && bash ../../shapeshifter_harness/run.sh` (bar B24
holds all four fields to numpy).
