# Ribbon Starlings
*"A silk scarf of birds, rippling flat across the sky."*

**Behavior rule (new vs boids):** each bird gets a damped vertical spring toward a travelling folded surface
`y = A sin(k x - w t) cos(k2 z + w t/2)` (flock-centred world frame). A wide separation radius (sep_r ~2.7, k=12)
spreads birds in-plane, so the flock becomes a thin sheet that undulates as the fold wave travels through it.

**Target signature / score:** low 3rd PCA eigenvalue ratio (thin sheet) + fold motion (best-fit-plane normal swings
over time, fold depth varies) + polarization. `score = (1-6*r3) + 0.15*min(normal_swing_deg/frame,4) + min(fold_depth_cv,0.5) + 0.8*pol - 0.05*max(spread-25,0)`.

**Measured (best of 22 sims, score 1.83):** pca_ratio3 = **0.013** (sheet; a blob is ~0.33), pca_ratio2 = 0.44 (broad, not a line),
normal swing 0.55 deg/frame, swing range 10 deg, fold depth ~1.0 units, polarization 0.91.

**Honest notes:** the sheet is clearly thin and undulates (visible sine ribbon in frames). Fold motion is gentle:
search preferred long-wavelength slow folds (k=0.13, w=0.42) because steeper folds raise r3. Fold-depth CV is low (0.10),
i.e. it rolls rather than dramatically folds/unfolds. For more drama, raise fold_A / fold_w and accept a thicker sheet.
The fold is in world frame, not heading-aligned, so it reads as the ribbon flying through a standing-ish wave.

**Unity port hint:** standard boid controller + per-bird vertical spring `accY += w_flat*(targetY - localY) - damp*relVelY`
with targetY from the sine product above (A=fold_A, k=fold_k, k2=fold_k2, w=fold_w). Map sep_r -> separation radius, k -> neighbour count 12.
Final tuned params: `best_params.json` (loaded by species.py main).
