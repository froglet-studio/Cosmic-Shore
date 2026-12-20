# Turn field trial: network vs single matrix, and each fix on its own

Garrett, 2026-12-20: "make something i can use to test and de-risk your suggestions ... compare both the advanced and
simplified versions to make sure we don't lose quality in the pursuit of simplicity."

**Decision 2026-12-20 (Garrett, on the comparison page): "the single matrix seems just as good. in the comparison page
the jitter is seen equally on both."** So the matrix is now the default bend; the network stays one switch away for
comparison until the in-game check agrees, then it goes. Every fix still defaults to off.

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

## The fixes (each its own switch)
| switch | what it fixes | what to watch |
|---|---|---|
| Blend between 30 Hz samples | the bend is held for 2-4 frames, then steps | thin ribbons: doubled edges or stepping at 60+ fps. Costs 33 ms of lag |
| Keep the bend through fades | a spindle fade clears the renderer's block and drops the bend | a turning creature that is hit or dies: does it snap straight? |
| Cap the bend at 0.4 body lengths | the bend can push vertices past the culling margin | creatures blinking out at the screen edge in hard turns |
| Sample after the body moves | the history is read one frame stale | subtle; mostly for completeness |
| Smooth over hitches | a long frame pushes up to 8 copies of one pose, and the bend pops | a pop right after a stall |

## What passes
- Matrix vs network: in Split, you cannot tell which creatures are on the matrix. The trial window's measured gap stays
  under about 2% of body length while turning. If you can tell, it fails: keep the network.
- A fix passes when the thing it targets is gone and nothing else looks worse. A fix that changes nothing visible is not
  worth shipping.
- Once you pick, the chosen switches become the defaults in a follow-up PR. The network and the matrix can't both stay
  for good: drop the one that loses.

## Regenerate
`python3 fit_matrix.py && python3 export_fields.py && python3 field_ref.py && bash ../../shapeshifter_harness/run.sh` (bar B24
holds all four fields to numpy).
