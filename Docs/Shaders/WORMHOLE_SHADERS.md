# Wormhole shaders: every look, step by step, so any of them can be rebuilt

Yash, 2026-10-29: *"docs every procedure to all shaders, so that we can recreate when needed ... then we make one shader,
the good PC running a nice subtle wormhole and its networked holes."*

This page records every shader that has drawn a Meerkat wormhole tunnel, or a channel of the omnicrystal's wormhole
network. For each one it gives:
- what it looks like
- how it draws, pass by pass and in maths
- every number and its shipped value
- the C# that drives it
- the commit it came from
- how to bring it back

It ends with the other wormhole and lens shaders in the project, which share the same plumbing. The general recipe for
the "watery glass" family is in `WATERY_GLASS.md`.

**What ships since 2026-11-20: §17, a real wormhole** (on top of §16's plain wormhole, the same one pass): a mouth
shows the place round its other mouth, and the tube you ride is no longer marched. §17 has what fell short, every new
field, the measured cost and what was traded away. **The ride changed again on 2026-11-22 (§18):** a camera inside a
tube sees only the tube's inner wall, never the outer world. **And again on 2026-12-03 (§19, §20, §21):** the rings of light at
the mouths are gone, and riding you see the universe clear through gently bent space-time (§21; §19's wound universe and
§20's aquarium glass came first the same day). The aim reticle is drawn at half alpha (§22).

**What ships today (`feat/wormhole-pc-unified`, PR #1624, from the calm-jelly round, 2026-10-29):** ONE look, the
same for the trunk (a formed tunnel) and the root (an omnicrystal network's channel), each with its own numbers: a clear,
calm, slightly jelly-like hollow in space, with no water and no tint, and comfort settings for riding inside. **§14 is
the current look**: every field, default, range and comfort tip. §13 lists what that round removed (restore
`0c8c5218c`). §1 and §11 describe the lens and layer it grew from. A formed tunnel draws no tube geometry; only the
reticle (your aiming wireframe, §2's additive spindles) is drawn as a mesh.

Yash, 2026-10-29: *"just keep one high quality look, the one there is now, then document other shaders, so we can
recreate later if needed, delete the shaders."* **Every other wormhole/tunnel shader was deleted** with its material,
its C# view and its lab button. §2-§7 still describe them in full, and **§12 says exactly how to bring each one back
from git**.

Paths below are relative to the repository root. The two folders used most often are shortened:
- `Graphs/` means `Assets/_Graphics/Materials/Graphs/`.
- `RVA/` means `Assets/_Scripts/Controller/Vessel/R_VesselActions/`.

---

## 0. The map

| # | Look | Shader | Driver (C#) | Material (`Assets/Resources/`) | Status |
|---|---|---|---|---|---|
| 17 + 18 | **THE look**: a real wormhole (§16 + the far view, the forming flare, the exit ripple; riding, only the tube's inner wall, §18) | `Graphs/SolitonTunnel.shader` (`_MW_STANDIN`: `Graphs/SolitonTunnelStandin.hlsl`) | `Controller/Environment/SolitonTunnel/SolitonTunnelLensPass.cs`, `SolitonTunnelLook.cs` | `SolitonTunnel.mat` | **Ships**, always on |
| 14 | The clear jelly hollow, trunk and root (§1 + §11 simplified); §16 and §17 grew from it | `Graphs/SolitonTunnel.shader` (no keywords) | `RVA/SolitonTunnelLensPass.cs`, `RVA/SolitonTunnelLook.cs` | `SolitonTunnel.mat` | **Ships**, always on |
| 1 + 11 | The contour-field lens, its tinted outer layer, YASH'S / GARRETT'S presets | the same shader at 0c8c5218c | `MeerkatWormholeHQ.cs` at 0c8c5218c | the same | **Replaced** by §14 (§13) |
| 2 (reticle) | The reticle: your aiming spindles | `Graphs/SolitonTunnelAdditive.shader` | `RVA/SolitonTunnelView.cs` (`DrawReticle`, `BridgeFrame`, `Spindle`) | `SolitonTunnelAdditive.mat` | **Ships** |
| 2 | YASH'S LOOK: the spindle bridge on formed tunnels, and its glass skin | `SolitonTunnelAdditive.shader`, `MeerkatWormholeGlass.shader` | `SolitonTunnelView.DrawBridge` | `MeerkatWormholeGlass.mat` | **Removed** (§12) |
| 3 | The warp tube, the mouth dents, the collapse ripple | `MeerkatWormholeWarp.shader` + the lens's wells/ripple code | `SolitonTunnelLensPass` warp pass, `SolitonTunnelView.AddWarpTube` | `MeerkatWormholeWarp.mat` | **Removed** (§12) |
| 4 | The calm inner wall (the "blue tube") | `MeerkatTubeWall.shader` | `MeerkatTubeWallView.cs` | `MeerkatTubeWall.mat` | **Removed** (§12) |
| 5a | The cheap mobile water pipe | `MeerkatWaterTube.shader` | `MeerkatWaterTubeView.cs` | `MeerkatWaterTube.mat` | **Removed** (§12) |
| 5b | The watery-glass "aquarium" tube (PR #1620) | `MeerkatWaterTube.shader` at cdc1837a6 | `MeerkatWaterTubeView.cs` at cdc1837a6 | `MeerkatWaterTube.mat`, `MeerkatWaterTubeNetwork.mat` | Reverted earlier (c2d3d6be1); §5b |
| 6 | The tree (the outer layer, rounds 13-15) and the roots' bark | `MeerkatTree.shader` | `MeerkatTreeView.cs`, `MeerkatTreeMesh.cs` | `MeerkatTree.mat` | **Removed** (§12) |
| 7 | The roots from inside | `MeerkatRootInside.shader` | `MeerkatTreeView.cs` | `MeerkatRootInside.mat` | **Removed** (§12) |
| 8 | The Butterfly fold and crystal wormhole mouths (a different wormhole) | `Graphs/Wormhole.shader` | `Assets/_Scripts/Controller/Environment/Wormhole/WormholeView.cs`, `WormholeMouth.cs` | `Assets/_Graphics/Materials/Wormhole.mat`, `WormholeSeamless.mat` | Ships, untouched |
| 9 | Sibling lenses: black hole, vortex ring | `Graphs/BlackHoleLens.shader` and `.hlsl`, `Graphs/VortexRingLens.shader` and `.hlsl` | `BlackHoleLensPass.cs`, `VortexRingLensPass.cs` | `BlackHoleLens.mat`, `VortexRingLens.mat` | Ship, untouched |

**There are no switches any more.** The `formedLook` field, the YASH'S LOOK / GARRETT'S LOOK Inspector buttons
(`MeerkatSolitonConfigSOEditor.cs`), the `MeerkatTubeLook` test switch, its `_MW_HQ` keyword and the lab's look buttons
were removed with the looks they chose between. Before removal the switches were:

| `MeerkatTubeLook.Mode` (removed) | Lens (§1) | Calm wall (§4) | Water tube (§5a) |
|---|---|---|---|
| Original (0) | yes | yes (if `tubeInner` > 0) | no |
| WaterOnly (1) | no | no | yes |
| LensOnly (2) | yes | no | no |
| WallOnly (3) | no | yes | no |
| None (4) | no | no | no |
| WaterAndLens (5) | yes | no | yes |
| HighQuality (6, the branch default) | yes, with `_MW_HQ` (§11) | no | no |

The bridge (§2) drew whenever `formedLook` was Bridge. Sections §1.4-§7 below describe the code **as it was before
the removal** (commit 435ce058c); where they name a field, switch or pass that is gone, §12 says how to bring it back.

---

## 1. The water pipe: the contour-field lens (GARRETT'S LOOK; simplified into §14 on 2026-10-29)

> Since the calm-jelly round, this lens survives only as §14's bend and lens; its field knobs are gone (§13).

### 1.1 What it looks like

A formed tunnel has no surface. Where its wall would be, the world behind it is bent through a thin invisible shell.
- From outside, the tunnel reads as a clear glass pipe. Its outline is traced by the world sliding sideways, and faint
  ripples (the ribs) travel toward the way out.
- From inside, the ride looks out through gently bent water.
- Nothing is tinted and nothing is added. Every pixel shows a pixel of the real scene, taken from another place.

Yash, round 11: *"a pleasant water ride experience through a water pipe. Transparent pipe ... I should not feel too much
of warping ... performant"*. Garrett, from the Tube Lens Lab: *"lets the lensing alone sell the effect."*

### 1.2 History

| Commit | What |
|---|---|
| d2380c883 | Garrett's **Tube Lens Lab** (`Docs/Studios/StoatTubeLensLab.html`, https://claude.ai/artifact/PEScFn528pACfFq2KVNJRF). The GLSL `tube`, `prof`, `ribF`, `fieldDir`, `trace` is the source the shader ports. |
| a959070e2, 587a7eb39 | Garrett's before/after: the contour field ported into `SolitonTunnel.shader`, behind `formedLook` ContourField |
| 746797834 | Round 8: Yash's tuned look ships |
| **53b34e076** | **Round 11, the clear water pipe, the numbers Yash chose** (rendered against round 10 in the lab first) |
| 6a78dfa7a | Round 22: the tube bends round its middle (one oval arc); the shader measures it from 25 centreline points joined by circle arcs, within 0.07 u |
| b61e575a2, 466eb497f | Rounds 23-26: the network's channels join the same bank as 3D polylines (`_MWTubeShape.y` 1) |
| 767f849e2 | Yash in Unity: `fieldGlass` 1 → **0.139**, `tubeInner` 0.1 → 0 (calm wall off), `bridgeGlass` 0.15 → 0 |
| 7dc78c4bc | Yash in Unity: throat 7.1, mouth 35.6 |
| c2d3d6be1 | 2026-10-29: the watery-glass replacement (#1620) reverted. This look is the default again. |
| f7780c44f | The code defaults of the 16 `field*` numbers set to what the asset ships (they were Garrett's pick) |

### 1.3 The numbers (Yash's choice, as shipped)

From `MeerkatSolitonConfig.asset`, which now equals the code defaults. The `fieldGlass` value is the artifact's
round-11 number lowered by Yash in Unity. The last three columns compare it with Garrett's lab pick, Yash's round-8 tune
and round 10.

| Field | Shipped | Meaning | Garrett's pick | Yash round 8 | Round 10 |
|---|---|---|---|---|---|
| `formedLook` | ContourField (1) | A formed tunnel is only bent space | ContourField | Bridge | — |
| `fieldStrength` | **6** | The bend of a head-on wall crossing, in degrees (×Deg2Rad in C#) | 18 | 18 | 18 |
| `fieldPitch` | **0** | 0° = the field runs along the tube; 90° = round its rings | 90 | 90 | 90 |
| `fieldDrag` | **0.5** | Pulls rays along the field's lines | 1 | 1 | 1 |
| `fieldTwist` | **0** | Turns rays round the lines | 0 | 0 | 0 |
| `fieldGlass` | **0.139** (artifact: 1) | Refraction through the shell's density gradient | 0.4 | 1.579 | 1.579 |
| `fieldGlassIndex` | **0.05** | Δn of that refraction | 0.04 | 0.078 | 0.078 |
| `fieldGrazing` | **0.9** | 1 = a ray skimming the wall bends as little as it crosses it (no swirl) | 0.6 | 0.883 | 0.883 |
| `fieldFlow` | **Even (0)** | Even / InThenOut (cos πu) / Throat (sin πu) along the way | InThenOut | InThenOut | InThenOut |
| `fieldInner` | **0.1** | Shell thickness inside the wall, × r | 0.1 | 0.1 | 0.1 |
| `fieldOuter` | **0.15** | Shell thickness outside the wall, × r | 0.12 | 0.12 | 0.12 |
| `fieldProfile` | **Smoother (1)** | The shell's grade: Smooth (smoothstep), Smoother (smootherstep), Linear, Bell | Smooth | Smoother | Smoother |
| `fieldRibs` | **0.25** | How much the field gathers on the rib grid | 0.9 | 0.155 | 0.155 |
| `fieldRibSharpness` | **3** | The grid lines' power | 8 | 11.12 | 11.12 |
| `fieldRibTravel` | **1.2** | Rings per second toward the way out | 1.5 | 1.95 | 1.95 |
| `fieldRibRings` | **16** | Rings along the live window | 22 | 9 | 9 |
| `fieldRibLines` | **12** | Lines round the tube | 12 | 12 | 12 |
| `throatDiameter` | 7.1 | The tube's waist | | | |
| `mouthDiameter` | 35.6 | Its ends | | | |

Sources:
- `RVA/MEERKAT.md` §2.1 ("Numbers, round 11").
- `Docs/Studios/MEERKAT.md` (round 11, round 8).
- Commits 53b34e076 and 767f849e2.

The Round 10 column is round 8's numbers with Garrett's strength. Cells left blank were not recorded.

### 1.4 The procedure (how it draws)

**Plumbing (`SolitonTunnelLensPass.cs`, URP RenderGraph):**
1. On `RenderPipelineManager.beginCameraRendering` it enqueues itself on every base game camera (and the Scene view)
   while `MeerkatTubeLook.LensOn` and something is live: a tunnel, a ripple or a network. Event:
   `AfterRenderingTransparents`, with `requiresIntermediateTexture`. A scene with nothing live pays nothing.
2. While live, it holds the camera depth texture on through `BlackHoleLens.CameraSupport`.
3. **Pass "Meerkat tube warp".** It clears a half-resolution RGBA16F target, `_MeerkatWarpTex`, and draws
   `SolitonTunnelView.WarpMesh` into it (§3). The mesh is empty while `warpStrength` is 0.
4. **Pass "Meerkat scene copy".** A Blitter copy of the camera colour into `_MeerkatSceneColor`, single sample, bilinear,
   clamped.
5. **Pass "Meerkat wormhole lens".** One `DrawProcedural` full-screen triangle with `SolitonTunnel.shader`
   (`ZTest Always`, `ZWrite Off`, `Blend Off`), writing to the camera colour. The uniforms come from a
   MaterialPropertyBlock:
   - `_MWWellC[8]`, `_MWWellP[8]`: the mouth dents (§3)
   - `_MWRipple`: the collapse ripple (§3)
   - `_MWView`: aspect, warp on, wells, tubes
   - the tube bank, built by `ContourTubesFor` from the **4 tubes nearest the camera**, tunnels and channels alike:
     - `_MWTubeW2L[4]`: world to the tube's own frame. Way in at the origin, first heading +z, bend toward +x.
     - `_MWTubeShape[4]`: L, kind (0 a tunnel, 1 a network channel), θ, throat radius.
     - `_MWTubeWin[4]`: live window s0, s1, fade, mouth radius.
     - `_MWTubeBound[4]`: a bounding sphere (centre, radius).
     - `_MWTubePath[4×25]`: the centreline. For a tunnel, each point is (across, ahead, s, turned); for a channel,
       (x, y, z, radius).
     - `_MWTubeNorm[4×25]`: a channel's carried normal.
   - `_MWField0..3`: the field numbers. They come from the **nearest** tube's config.
     - `F0` = (strength°→rad, pitch°→rad, drag, twist)
     - `F1` = (glass, glassIndex, grazing, flow)
     - `F2` = (inner, outer, profile, ribs)
     - `F3` = (sharpness, `Time.time × ribTravel`, max(2, rings), max(1, lines))
   - `_MWCamPos` (xyz eye, w tan(fov/2)), `_MWCamR`, `_MWCamU`, `_MWCamF`: the camera basis, so the shader builds each
     pixel's world ray itself.

**The fragment (`MeerkatLensFrag`), per pixel.** Here `p` is the screen point in screen heights from the centre, y up.
1. `sceneZ` = the linear eye depth.
2. `disp` = 0.
3. Add the mouth dents and the warp texture (both 0 when switched off, §3).
4. **`disp += MWContour(p, sceneZ)`, the contour field:**
   1. Build the ray: `rd = normalize(F + R·p.x·2tan + U·p.y·2tan)`.
   2. Intersect every tube's bounding sphere. Start at the nearest entry `tStart`. If the ray hits none, return 0.
   3. **March, at most 256 steps.** At each step, for each of the up to 4 tubes:
      1. Query the wall with `MWTube` (or `MWChannel` for a network channel), in the tube's own frame:
         - Find the nearest point on the 25-point centreline. Past either end, s continues along the end's heading.
         - Clamp s to the live window, and reconstruct the centre on the **circle arc** between the two points, plus its
           heading T, its normal N and its curvature `invR`.
         - Radius: a hyperboloid over the live window, `r = sqrt(b² + (M² − b²)·w²)` with `w = 2(s − s0)/span − 1`. Both
           b (throat) and M (mouth) shrink while the window is short. A channel uses its stored per-point radius
           instead.
         - Signed distance `d = ρ − r`, measured to the lip past a live mouth.
         - Also `u` (the share of the way along the window), the angle `φ` round the tube, `drds`, and
           `scale = 1 − r·cos·invR` (the inside of a bend is shorter).
      2. **Shell thickness:** `th = (d > 0 ? outer : inner) · r`. If `|d| < th`, the ray is inside the shell:
         1. **Step:** `across = max(|dir·n|, 0.12)`, `step = clamp(th/(7·across), 0.02, 1.2·th)`. With ribs on, the step
            is also capped at `span/(rings−1)/(2·sharpness+4)`, so a rib is never skipped.
         2. **Weight:** `w = prof(1 − |d|/th) · rib · flow(u) · fade`.
            - `prof`: smoothstep, smootherstep, linear, or a bell `(e^{−9(1−t)²} − e^{−9})/(1 − e^{−9})`.
            - `rib = lerp(1, max(lineP(u·(rings−1) − phase), lineP(φ/2π·lines)), ribs)`, where
              `lineP(x) = (0.5 + 0.5·cos 2πx)^sharpness`.
            - `flow` = 1, cos πu or sin πu.
         3. **Field direction on the wall:**
            - `ts = normalize(T·scale + drds·n)`, the long grid line tilted by the flare and the bend.
            - `ph = normalize(ts × n)`, the ring direction.
            - `F = cos(pitch)·ts + sin(pitch)·ph`.
         4. **Coupling:** `k = strength / (0.5·(inner + outer)·r) · lerp(1, across, grazing)`.
         5. **Turn:** `dd += (drag·(F − (F·dir)dir) + twist·(dir × F)) · k · w`.
         6. **Glass:** with `glass·Δn > 0`, take the gradient of the weight field `MWN` by a 4-tap tetrahedral finite
            difference (step `max(0.15·th, 0.02)`). Add `glass·Δn·lerp(1, across, grazing)·(g − (g·dir)dir)`: refraction
            through the shell's density.
      3. Outside the shell, the step is `max(0.85·(|d| − th), hmin)`: a sphere-trace toward the shell.
   4. Inside any shell, `dir = normalize(dir + dd·step)`. Remember the first shell entry depth.
   5. Stop when the ray is outside every bounding sphere and heading away from each.
   6. If no shell was met, or the opaque scene is in front of the first shell (`sceneZ < entry − 0.5`), return 0.
      **A vessel in front of the tube is never bent.**
   7. Project the final `dir` back to the screen. `landed − p` is the offset, clamped to a length of 2.
5. Add the ripple (§3).
6. If `disp ≈ 0`, **discard**: the pixel keeps the camera colour, so unbent pixels cost nothing more.
7. Sample `_MeerkatSceneColor` at `p + disp`. A ray bent off-screen is mirrored back
   (`suv = 1 − |1 − |suv||`).

**Cost.** Up to 256 steps × 4 tubes × a 24-segment centreline search per covered pixel, at full resolution, plus 4 more
field taps per in-shell step for glass. While you ride inside a tunnel, every pixel is covered. On a good PC this is fine;
on mobile it is not, which is why §5 was tried.

### 1.5 How to recreate it

1. Check out any commit at or after 53b34e076. The shader and the pass are unchanged in meaning since round 26
   (466eb497f).
2. In the config: `formedLook` ContourField, the §1.3 numbers, `tubeInner` 0, `trunkVisibility` 0, `rootBarkVisibility`
   0, warp/dent/ripple 0. `MeerkatTubeLook.Mode` Original (the default) or LensOnly.
3. Make sure `Assets/Resources/SolitonTunnel.mat` (shader guid `33370c7c15ca4b54b2d25421e8cd65f9`) exists.
   `Resolve()` warns once if it is missing. (Before 2026-10-29 the pass also needed `MeerkatWormholeWarp.mat`, §12.)
4. To port it elsewhere, copy the lab's GLSL from `Docs/Studios/StoatTubeLensLab.html`. The HLSL is a line-for-line
   port; the traps are listed in `WATERY_GLASS.md` §3.

---

## 2. YASH'S LOOK: the spindle bridge and its glass (removed 2026-10-29, the reticle stays; §12)

### 2.1 What it looks like

A formed tunnel draws as a lattice of glowing six-sided spindles:
- They run along `bridgeRings` rings × `bridgeSpindlesPerRing` long lines, plus `bridgeRibs` ribs, in the pilot's domain
  colour, whitened toward `bridgeWhite`.
- A shimmer runs from the way in to the way out.
- Spindles fade within 4-30 u of the camera.
- The whole lattice condenses out of the centre as the tunnel forms.
- An optional glass skin is lit at its silhouette (Fresnel only).

Since round 9, **your reticle is always this wireframe** (`DrawReticle` → `BridgeFrame`), in both looks.

### 2.2 The numbers (shipped asset)

| Field | Value | Meaning |
|---|---|---|
| `bridgeVisibility` | 0.163 | Brightness (0 hides it) |
| `bridgeGlass` | 0 (was 0.15; 0.6 code default) | The glass skin's brightness |
| `bridgeRings` | 36 | Rings along |
| `bridgeSpindlesPerRing` | 21 | Spindles round each ring |
| `bridgeRibs` | 5 | Long ribs |
| `bridgeSpindleThickness` | 0.25 | Spindle width (u) |
| `bridgeShimmer` | 0.5 | Shimmer running in → out |
| `bridgeWhite` | 0.45 | Whitening of the domain colour |
| `reticleWhite`, `reticleIdleAlpha`, `reticleNearLight` | 0.45, 0.053, 0.25 | The reticle's version |

### 2.3 The procedure

1. `SolitonTunnelView.DrawOncePerFrame()` is called from every Meerkat's LateUpdate and runs once a frame. For each
   live tunnel with `formedLook` Bridge (and each network channel, round 26), it calls `DrawBridge` → `BridgeFrame`.
2. `BridgeFrame` walks the tube (`Tube.Conic` for a tunnel, `Tube.Channel` for a channel). For each ring × spindle it
   appends a **six-sided bipyramid** (`Spindle`: 2 tips plus 6 side vertices, facing the camera) to one shared triangle
   list.
   - Vertex colour = domain colour × brightness × `SolitonTunnelShapeMath.BridgeGlow(u, shimmer, t)` × the near fade.
   - The brightness is pre-multiplied.
3. The glass skin, if `bridgeGlass` > 0, is appended to a second mesh: positions, normals, colour, with rgb the in → out
   shade and a = brightness × glass.
4. Both meshes are uploaded once a frame and drawn with `Graphics.RenderMesh` at identity:
   - **`SolitonTunnelAdditive.shader`**: `Blend One One`, `ZWrite Off`, `ZTest LEqual`, `Cull Off`. The fragment returns
     the vertex colour.
   - **`MeerkatWormholeGlass.shader`**: the same states. The fragment returns `rgb·a·(0.05 + 0.55·rim³)`, with
     `rim = 1 − |n·v|`.
5. Commits:
   - round 3: the bridge
   - b8d6ef57a: the first Unity port of the vessel
   - f8248cb80: round 9, the reticle as the wireframe

### 2.4 How to recreate it

Press **YASH'S LOOK** on the config. The lens pass then skips formed tunnels (`ContourFieldOn` is false), and the
spindles draw.

---

## 3. The warp tube, the mouth dents, the collapse ripple (removed 2026-10-29; §12)

All three are drawn by the same lens pass and shader as §1. They ship at 0, so the pass never draws them.

- **The warp tube** (`warpStrength`, 0; round 4 set it to 0):
  - `SolitonTunnelView.AddWarpTube` builds every live tube's wall as a mesh, `WarpMesh`:
    - positions and normals
    - uv.x = `cos(π·u)·fade` (bend in at the way in, out at the way out)
    - uv.y = `0.05·warpStrength`
  - `MeerkatWormholeWarp.shader` draws it additively into the half-resolution RG16F target:
    `n_view.xy · sin(π·rim) · uv.x · uv.y`.
  - `sin(π·rim)` is zero at the centre line **and** at the silhouette, so there is no seam.
  - The lens adds the target's value to `disp`.
- **The mouth dents** (`dentStrength`, 0):
  - `ScreenWells` puts each mouth on screen: c = (screen x, y, depth, 1), p = (3 in / 4 out, angular radius,
    strength × fade × nearness, foreground margin).
  - The fragment adds `±dir · strength · rc · u · e^{−u²/2}` with `u = θ/rc`: a Gaussian-derivative dent as wide as the
    mouth.
  - It skips a pixel whose scene depth is in front of the mouth.
  - Nearness = `smooth(0.6·rM, DentNear·rM, distance)`.
- **The collapse ripple** (`rippleStrength`, 0; `rippleEdge` 0.154; `rippleSeconds` 1.2):
  - A ring at `r = |p|/half-diagonal` moving from `rippleEdge` outward.
  - `disp += p̂ · A · smoothstep(edge, edge + 0.25, r) · e^{−x²} · sin(πx)`, with `x = (r − front)/0.07`.
  - It only touches the screen's edges (Yash: no distortion in the player's eyesight).

To recreate any of them, set its strength above 0.

---

## 4. The calm inner wall (the "blue tube", removed 2026-10-29; §12)

Added in round 26 (b61e575a2). The Vessel Studio's round-21 bore, drawn on its own once the tree shipped off.

- **Look:** a smooth additive sheen on every tube's wall, with no lines. It runs from the maker's **domain colour** at the
  way in (default cyan `(0.3, 0.85, 1)`) to white at the way out, flowing slowly. This is what made tunnels read blue
  (Yash, 2026-10-28). He switched it off in 767f849e2 (`tubeInner` 0).
- **Procedure:**
  1. `MeerkatTubeWallView.Draw` builds `MeerkatTreeMesh.BuildTubeWall` per tube (uv0.x = aS, the share along).
  2. It draws each with `Graphics.RenderMesh` and its own MaterialPropertyBlock (`_CIn`, `_COut`, `_Alpha` = fade,
     `_Inner` = `tubeInner`, `_F0`/`_F1` = the window, `_T`).
  3. The shader uses `Blend One One`, `ZWrite Off`, `Cull Off`, and computes:
     - discard outside `[_F0, _F1]`
     - `w = smoothstep(0, _Edge, min(s − F0, F1 − s))`
     - `flow = 0.75 + 0.25·sin(23s − 2.4t)`
     - `fr = (1 − |n·v|)^_Power`
     - `a = _Inner·(0.55 + 0.45·fr^1.4)`
     - `rgb = lerp(CIn, COut, s)·a·Alpha·w·flow`
- **Defaults:** `_Inner` 0.1, `_Power` 3, `_Edge` 0.06.
- **To recreate:** set `tubeInner` > 0 (0.1 was the original) with `MeerkatTubeLook` Original or WallOnly.

---

## 5. The water-tube experiments (mesh skins, no ray-march)

### 5a. The cheap mobile water pipe (d42f0d97d, removed 2026-10-29; §12)

- **Ask:** Yash, 2026-10-28: "a transparent watery tube, mobile friendly, an illusion of a wormhole rather than real
  lensing".
- **Look:** a near-white, mostly clear alpha skin with:
  - a Fresnel rim
  - slow flow bands
  - a two-sine caustic shimmer
  - an optional twist
  - a fade near the camera and at the window's fronts
- **Bends nothing:** no screen copy, no grab pass.
- **Cost:** one draw per tube, about 30 ALU per pixel.
- **Procedure:** `MeerkatWaterTubeView.Draw` draws the calm wall's mesh (uv0.x = share along, uv1.y = share round) per
  tube with an MPB (`_Domain`, `_Alpha`, `_F0`/`_F1`, `_L`, `_T`). The shader is alpha blend, `ZWrite Off`,
  `Cull [_Cull]`:
  - `nv = |n·v|`
  - `fr = (1 − nv)^RimPower`
  - `ang = 2π·round + along·Twist·0.0628 + 0.35t`
  - `band = 0.5 + 0.5·sin(2π(along/FlowScale − t·FlowSpeed))`
  - `caustic = sat(sin(7ang + along·k − 1.3t)·sin(5ang − 0.73·along·k + 0.9t))`
  - `col = lerp(Tint, lerp(Tint, Domain, DomainMix), fr) + 0.6·caustic·Caustic + 0.3·band·Flow`
  - `a = sat(Clarity + Rim·fr + 0.5·band·Flow + 0.35·caustic·Caustic) · window · nearFade · Alpha`
- **Numbers (material defaults):**

  | Property | Value |
  |---|---|
  | `_Tint` | (0.92, 0.97, 1) |
  | `_DomainMix` | 0.15 |
  | `_Clarity` | 0.04 |
  | `_Rim` | 0.45 at power 3 |
  | `_Flow` | 0.12 at speed 0.6, spacing 24 |
  | `_Caustic` | 0.25, size 9 |
  | `_Twist` | 0.15 turns per 100 u |
  | `_NearFade` | (2, 14) |
  | `_Edge` | 0.06 |

- The lab can tune these live ("Tune the water pipe").

### 5b. The watery-glass "aquarium" tube and its network variant (PR #1620, reverted)

- **Ask:** Yash, 2026-10-29: "watery-glassy tunnel, like looking from an underwater aquarium ... tunnels won't have
  domains ... the networked tunnel a little upgraded look".
- **Commits:** cdc1837a6, merged as aec04d0eb, **reverted in c2d3d6be1**.
- **Why it was reverted:** Yash: "this doesn't have an outer layer, no light bending / warping mimic, doesn't feel like a
  wormhole at all". A mesh skin that samples `_CameraOpaqueTexture` can only push the picture sideways at the tube's own
  pixels. It cannot bend rays round the tube, and it has no shell to read as a layer.
- **Procedure:**
  1. It was made the default look (`MeerkatTubeLook` default WaterOnly; the lab started there).
  2. **The aquarium pane:** sample URP's `_CameraOpaqueTexture` at `screenUV + n_view.xy·Refract·rim^1.5/(1 + dist·RefractFalloff)`,
     plus a per-vertex two-sine wobble. `MeerkatWaterTubeView` holds the opaque texture on for game cameras while a tube
     draws, and sets the global `_MeerkatTubeSceneOn`.
  3. Tint the result faintly toward `_Tint`. The domain colour was removed.
  4. Add the Fresnel rim, flow bands and caustic, as §5a. Premultiplied alpha.
  5. `MEERKAT_TUBE_NETWORK` keyword (on `MeerkatWaterTubeNetwork.mat`, used for network channels), adding:
     - an iridescent thin-film rim: a cosine palette on the Fresnel term, `_Iri` 0.7, `_IriScale` 1.6
     - energy streaks racing along the tube in `_StreakLanes` 6 lanes, spacing 36 u, speed 0.9
     - HDR `_Glow` 1.6 for bloom
- **Numbers:**

  | Property | Value |
  |---|---|
  | `_Tint` | (0.84, 0.95, 1) |
  | `_Transmit` | 0.9 |
  | `_Refract` | 0.04 |
  | `_RefractFalloff` | 0.004 |
  | `_Wobble` | 0.006, size 16, speed 0.8 |
  | `_Clarity` | 0.03 |
  | `_Rim` | 0.4 at power 3, `_RimColor` (0.9, 0.98, 1) |
  | `_Flow` | 0.1 |
  | `_Caustic` | 0.22 |
  | `_Twist` | 0.15 |
  | `_NearFade` | (2, 14) |

- **To recreate:** `git show cdc1837a6:Assets/_Graphics/Materials/Graphs/MeerkatWaterTube.shader`. Bring back with it:
  - `Assets/Resources/MeerkatWaterTubeNetwork.mat` and its `.meta`
  - `RVA/MeerkatWaterTubeView.cs`
  - `RVA/MeerkatTubeLook.cs`
  - `Tools/Shaders/verify_meerkat_water_tube.py`

  `git revert c2d3d6be1` re-applies all of it at once.

---

## 6. The tree: the tunnel's outer layer (rounds 13-15, off since round 23, removed 2026-10-29; §12)

- **Look:** a dead tree's trunk wrapped round every tunnel, with gnarled ridges, bark fissures, tree rings on the cut ends
  and branches. It is all watery glass: clear face-on and bright at the silhouette, with the bore (the tube you ride) a
  smooth sheen. The roots of an omnicrystal network wore the same bark. This was the tunnel's **outer layer**.
- **Commits:**
  - 77a203dd8: round 13, the trunk and branches (artifact)
  - c1a6274ed: round 14, the tree as the tunnel's outer layer, formed in the wall's glass and warp
  - d2d51211e, 8fab8f7cc: cloned to Unity
  - e2beadfee, b61e575a2: round 23, no tree and no bark (`trunkVisibility` 0)
- **Procedure:**
  1. `MeerkatTreeMesh` builds the trunk, branches and bore in world space. The vertex data is packed into UVs:
     uv0 = (aS, aBi, aCap, aR), uv1 = (aB, aPhi), uv2 = aBase.
  2. `MeerkatTreeView.Draw` draws it with `MeerkatTree.shader` (additive; one MPB per draw). Each branch's growth is in
     the global `float _Bg[16]`.
  3. The fragment computes:
     - `a = Glass + Rim·(1 − |n·v|)^Power`
     - bark fissures, `Grain` × `GrainN` lines round the wood, fading in over 15-90 u from the camera
     - rings on the caps (`Rings`)
     - the bore (aR = 2) as `Inner` sheen only
     - flow `0.75 + 0.25·sin(23s − 2.4t)`
     - the live window `[F0, F1]` condensing at `Edge`
     - colour from `CIn` (domain) to `COut` (white)
- **Numbers:**

  | Field | Value |
  |---|---|
  | `trunkVisibility` | 0 (was 1) |
  | `trunkTop` / `trunkBase` | 1.5 / 1.9 × r |
  | `trunkBark` | 0.22 |
  | `trunkRidges` | 16 |
  | `trunkGnarl` | 0.14 |
  | `trunkGlass` | 0.012 |
  | `trunkRim` | 0.28 |
  | `trunkFresnel` | 3 |
  | `trunkRings` | 7 |
  | `trunkGrain` | 0.22 × 22 lines |
  | `branchCount` | 6 |
  | `branchLength` | 2.4 |
  | `branchThickness` | 0.28 |
  | `branchUp` | 28° |
  | `branchZone` | 0.85 |
  | `branchSymmetry` | 0.45 |
  | `branchForks` | 3 |
  | `branchGrowSeconds` | 0.5 |
  | `rootBarkVisibility` | 0 |
  | `rootGlass` | 0.0232 |
  | `rootRim` | 1.573 |
  | `rootGrain` | 1.172 |

- **To recreate:** set `trunkVisibility` (for tunnels) and `rootBarkVisibility` (for the network) above 0. A wrapped tube
  skips the bridge and the lens (`TunnelWrapped` / `ChannelWrapped`).

## 7. The roots from inside (`MeerkatRootInside.shader`, removed 2026-10-29; §12)

- **Look:** a soft, smooth inner tube in one slow warm tone. It is slightly dense (`_Op`, from `rootOpacity`, which ships
  at 0), denser at its silhouette, and lit by the rider's lamp (`rootLamp` 0.352, falloff `_Fall`). It fades to **clear**
  (never to black) by `rootFog` 240 u, and its ends stay open.
- **When it draws:** only while the local pilot is inside a bark-wrapped network.
- **Procedure:** alpha blend; `_Lamp`, `_HullP`, `_Fog`, `_Lo0`/`_Lo1` (the openings over `_EndW`). Same mesh layout as
  §6. Commit d2d51211e.

---

## 8. The other wormhole: the Butterfly fold and crystal wormhole mouths (`Wormhole.shader`)

This is a different object: two spheres that are one place. The sphere shows what lies beyond the partner mouth.

- **EXACT VIEW:** `WormholeView` renders the gameplay camera's pose moved through the pair into `_WormholeExactTex`,
  sampled at the sphere's own screen position.
- **PANORAMA:** the partner's six-face capture (`_WormholePanorama`, a 2D array), parallax-corrected to a proxy sphere
  (`_ProxyRadius` 600).
- The two are crossfaded by `_WormholeExactBlend`.
- **Rim:** a Fresnel rim in the domain hue (`_RimPower` 6, `_RimIntensity` 0.35, `_DomainRimBoost` 2, `_RimDarken` 0.25),
  plus a transit flare (2.5) and a sealed shell for rivals.
- **Seamless variant:** `WormholeSeamless.mat` (`_SoftEdge` > 0) is alpha-blended and dissolves into the world with no
  rim. It is used by the crystal wormhole.
- **Commits:** d36cb8850, c2a35c2ff, bb45bb424, 16b41b045.
- **Docs:** `Docs/WORMHOLES.md`, `Docs/CRYSTAL_WORMHOLE.md`.
- **Port:** `Port/src/CosmicShore.Content/Shaders/Hand/Wormhole.glsl`, a hand translation without the panorama.

## 9. Sibling lenses (same plumbing as §1)

`BlackHoleLens.shader` and `.hlsl` (black and white holes), and `VortexRingLens.shader` and `.hlsl` (a toroidal doughnut
of bent light), are documented in `Docs/BLACK_HOLE.md` §5. Each follows the same pattern:
- a script-injected `ScriptableRenderPass` after the transparents
- a copy of the camera colour
- one full-screen triangle that displaces the lookup

Each has a CPU verifier: `Tools/Shaders/verify_black_hole_lens.py` and `verify_vortex_ring_lens.py`. The first also
holds the shared glslang URP mock.

---

## 10. Checking a shader before you commit

1. **HLSL compile:** run `glslangValidator -D -S frag -e <entry>` (and `-S vert`) against the small URP mock in
   `Tools/Shaders/verify_black_hole_lens.py`. On the box it lives at `/home/box/tools/bin/glslangValidator`.
2. **C# compile:** `Tools/Build/unity_refcompile/run.sh` should print `RESULT: OK - no errors in project code`. Four
   Cinemachine "unverified missing-type" lines are environmental.
3. **In Unity:** the Lavalamp lab is gone (§15). Fly the Meerkat in the Toybox (RT forms a tunnel, an omnicrystal grows a
   network), or drop a `SolitonTunnelPlacer` into any scene, and tune the look live in **FrogletTools > Environment >
   Environmental Fundamentals** (it edits the SolitonTunnelConfigSO assets in Play mode).

---

## 11. The PC look: one shader, YASH'S and GARRETT'S presets, the networked holes (`_MW_HQ`; replaced by §14)

> Replaced on 2026-10-29 by §14: the presets, tint, absorption and dispersion are gone (§13, restore `0c8c5218c`). The
> rim, glint, glow, network shimmer and pulses live on as `SolitonTunnelLook` fields.

Yash, 2026-10-29: *"Make the shader good for a good quality PC. Keep the final one shader ... a nice subtle wormhole and
its networked holes."*

**One shader.** `SolitonTunnel.shader` gets a local keyword, `_MW_HQ`. Without it, the pass is byte for byte the
§1 lens: `MeerkatTubeLook` Original is the A/B fallback.

With it, **the same march runs on the same numbers** (§1.3, the artifact's water pipe, glass 0.139), and three things are
added on top.

1. **The outer layer.** While the bent ray is inside a shell, it accumulates optical depth: the shell profile × (0.6 + 0.4
   × rib) × fade / thickness × step. This is graded like the field, and the ribs show only faintly. Then, with
   `layer = 1 − e^{−depth}`:
   - The world behind is tinted toward `Tint` by `layer·Absorb`. This is the water's faint absorption.
   - The layer glows `Tint·Outer·layer`.
   - A Fresnel rim, `Tint·Rim·(1 − e^{−Σ grazeᴾ})` with `graze = 1 − |dir·n|`, brightens the silhouette where the ray
     skims the layer.
   - A glint of the scene's sun (`RenderSettings.sun`, otherwise a soft key from above) adds Blinn `|n·h|^48` off the
     shell.
   - Only shell that the ray crosses in front of the opaque scene counts, so a vessel in front of the tube stays clean.
2. **Real light bending, dispersed.** Red is read at `p + disp·(1 + k)`, green at `p + disp` and blue at
   `p + disp·(1 − k)`, so the bent world splits faintly into colour, as through glass.
3. **The networked holes** (a channel of an omnicrystal's network, `_MWTubeShape.y` 1). The layer's share that came from a
   channel (`net`) blends in:
   - a thin-film iridescence round the channel: a cosine palette on `φ/2π·IriScale + u + 0.05t`, weighted by `Iridescence`
   - pulses of light running along it: `(0.5 + 0.5cos 2π(u·count − t·speed))^12`, weighted by `Pulse`
   - glow × `NetGlow`
   - dispersion `NetDispersion` instead of `Dispersion`

**Presets** (`MeerkatWormholeHQ.YashPreset` / `GarrettPreset`). The pass takes the preset of the **nearest** tube's look.

| Value | YASH'S LOOK (`formedLook` Bridge) | GARRETT'S LOOK (ContourField) |
|---|---|---|
| Outer (layer glow) | 0.10 | 0.02 |
| Rim / rim power | 0.22 / 3 | 0.05 / 4 |
| Absorb | 0.35 | 0.12 |
| Tint | (0.82, 0.94, 1) | (0.86, 0.95, 1) |
| Glint | 0.5 | 0.25 |
| Dispersion / network | 0.035 / 0.08 | 0.02 / 0.06 |
| Network iridescence / pulses | 0.65 / 0.18 | 0.5 / 0.12 |
| Iri scale, pulses along, pulse speed | 1.5, 3, 0.6 | 1.5, 3, 0.6 |
| Network glow (× Outer) | 1.6 | 2 |
| Bridge spindles | drawn (`bridgeVisibility` 0.163) | not drawn |

In the PC look the contour field runs in **both** looks (`MeerkatTubeLook.FieldOn`). In Original, it runs only in
Garrett's, as before.

**Uniforms (MaterialPropertyBlock):**
- `_MWHQ0` = (Outer, Rim, RimPower, Absorb)
- `_MWHQ1` = (Tint.rgb, Glint)
- `_MWHQ2` = (Dispersion, NetDispersion, NetIridescence, NetPulse)
- `_MWHQ3` = (NetIriScale, NetPulseCount, NetPulseSpeed, NetGlow)
- `_MWLightDir` = (toward the light, strength)

**Selecting it:**
- `MeerkatTubeLook.Mode` defaults to HighQuality on this branch. The Lavalamp lab's "PC high quality (lens + layer)"
  button selects it; "Original (lens + wall)" is the fallback.
- The lab's "Formed look" row (Config's / YASH'S / GARRETT'S) sets `MeerkatTubeLook.FormedOverride` without touching the
  config asset. The Inspector buttons still set the asset.
- "Tune the PC look (live)" puts every number above on sliders. This is `MeerkatWormholeHQ.Tuning`, starting from the
  preset on screen.
- The networked look needs no switch: ride or watch an omnicrystal network (the lab's RideNetwork).

**Cost over §1.** The march and its taps are unchanged. Inside a shell, each step adds one `pow` and one normalize. The
pixel does two more scene reads (dispersion), and a pixel the layer covers no longer discards.

**Since 2026-10-29 this IS the shipped look**, with no keyword: the `_MW_HQ` guards were removed and the layer always
runs. GARRETT'S column is baked as `MeerkatWormholeHQ.Shipped` (`MeerkatWormholeHQ.Current` returns the lab's live
tuning while "Tune the look" is on, otherwise `Shipped`). The field runs on every formed tunnel and channel
(`MeerkatSolitonConfigSO.ContourFieldBends`). YASH'S column and the keyword version (with the §1 fallback) are kept
in git: §12.

---

## 12. Removed in 2ad588211 (2026-10-29): what was deleted and how to bring each one back

Yash, 2026-10-29: *"just keep one high quality look, the one there is now, then document other shaders, so we can
recreate later if needed, delete the shaders."*

**Kept:** THE look (§1 + §11: `SolitonTunnel.shader`, now with no keyword, plus `MeerkatWormholeHQ.Shipped` =
GARRETT'S preset), the reticle (`SolitonTunnelAdditive.shader`/`.mat`), `Wormhole.shader` (§8), the sibling lenses
(§9), and `SolitonTunnelShapeMath` (pure maths, tested, including `RippleAmplitude`, `RippleFront` and `DentNear`).

**Why GARRETT'S preset was baked:** the shipped config had `formedLook` ContourField (GARRETT'S LOOK), and the branch
default was `MeerkatTubeLook` HighQuality. So what was on screen was the HQ lens with GARRETT'S layer numbers and no
bridge. That is exactly what ships now.

### 12.1 The restore commit

**435ce058c** (the first commit of PR #1624, branch `feat/wormhole-pc-unified`) holds every removed file **byte for
byte as it was deleted**, and the pre-removal versions of every file this removal edited. Restore from it with
`git show` (one file) or `git checkout 435ce058c -- <path>` (several at once). The same commit stays reachable as
`refs/pull/1624/head` on GitHub after the branch is gone.

The non-HQ versions (before the PC look: no `MeerkatWormholeHQ`, no `_MW_HQ`, `MeerkatTubeLook` default Original) are on
`Ys-bleeding-edge` at **ae47984c3**. The six shaders, six materials, `MeerkatTreeView.cs`, `MeerkatTreeMesh.cs`,
`MeerkatTubeWallView.cs` and `MeerkatWaterTubeView.cs` are identical there.

**Always restore the `.meta` with its file.** It carries the GUID below, and the `.mat` files find their shader by that
GUID.

### 12.2 Deleted files

Shaders are in `Assets/_Graphics/Materials/Graphs/`, materials in `Assets/Resources/` (loaded by name with
`Resources.Load`), and scripts in `RVA/` unless a path is given.

| File | GUID (`.meta`) | Lines | Blob | Section | What it was |
|---|---|---|---|---|---|
| `MeerkatWormholeGlass.shader` | 7029c5f2afe0411e9f8f6f70aae88ebc | 69 | db025545 | §2 | YASH'S LOOK: the bridge's Fresnel glass skin |
| `MeerkatWormholeWarp.shader` | c3a6ae601dc34c14bf01fdbab3ff4f04 | 68 | 8fda930c | §3 | The warp tube into `_MeerkatWarpTex` |
| `MeerkatTubeWall.shader` | d44739cf8d4a42dc85d9c93fc4a58b97 | 90 | 446bb932 | §4 | The calm inner wall |
| `MeerkatWaterTube.shader` | 9afb482b928e45ebbafd69cb4b24934c | 130 | 039dc536 | §5a | The cheap mobile water pipe |
| `MeerkatTree.shader` | 412bcd318c0a4b368b031aeffd1818f0 | 115 | 0037dd6c | §6 | The tree / the roots' bark |
| `MeerkatRootInside.shader` | 2afcdf6c151a4a05aee2487cda0357d1 | 110 | 184796b6 | §7 | The roots from inside |
| `MeerkatWormholeGlass.mat` | d6f7018a4e4343199dd9d646cdc4eeea | 30 | 7d9f7929 | §2 | |
| `MeerkatWormholeWarp.mat` | a74684ffcb40435f90b20c6622f57fe6 | 30 | 797185bf | §3 | |
| `MeerkatTubeWall.mat` | 6aa4ba7b9fef44f1bc2facb5282eb7be | 30 | 1e0f01ef | §4 | |
| `MeerkatWaterTube.mat` | 14f7aac5c58642ba83f43718955d9fff | 30 | 080c8ac9 | §5a | |
| `MeerkatTree.mat` | f631b1e04b5640b8aff255e16bae1f7c | 30 | 54f6e373 | §6 | |
| `MeerkatRootInside.mat` | dbd903e084f743b98bde1b64f6eff0e2 | 30 | 78577ecb | §7 | |
| `MeerkatTubeWallView.cs` | 5bc175e132b84907b70b7cf53afc2e7f | 172 | 42d12104 | §4 | Draws the calm wall; `Release(net)` frees `net.Walls` |
| `MeerkatWaterTubeView.cs` | f88bb59c166e4f2493701da0eec336af | 210 | 42dde5b3 | §5a | Draws the water pipe; `Tuning` (lab sliders) |
| `MeerkatTreeView.cs` | 7310ed076cb644b2a49fbfc082d9b583 | 303 | 2a11a2e3 | §6, §7 | Draws the tree, the bark, the root inside; `PrepareSkins`, `Release` |
| `MeerkatTreeMesh.cs` | b66fc30aeef847d2b8647f17275373f1 | 311 | a98b8211 | §4, §6 | Builds the trunk, branches, bore, `BuildTubeWall`; `TreeSettings` |
| `MeerkatTubeLook.cs` | 5bcb6ea9c7974347b879c010fa8c565f | 73 | e8b16732 | §0, §11 | The look switch (`Mode`, `FormedOverride`, `FieldOn`, `LensOn`, `HighQuality`, `OldWallOn`, `WaterOn`) |
| `Assets/_Scripts/Editor/Studios/MeerkatSolitonConfigSOEditor.cs` | 2a9f1883fc8c4393ab24d06107519b98 | 68 | 454a2286 | §0 | The YASH'S LOOK / GARRETT'S LOOK Inspector buttons, `LookName` |

**GUID check before deleting:** each shader GUID was referenced only by its own (also deleted) `.mat`. No scene, prefab,
asset or ProjectSettings file referenced any of the material or script GUIDs, and none named them. **No other object in
the game lost a shader.**

### 12.3 Code changed by the removal (take the 435ce058c version to undo)

| File | What was removed |
|---|---|
| `Graphs/SolitonTunnel.shader` | `#pragma multi_compile_local _ _MW_HQ` and every `#if defined(_MW_HQ)` guard (the layer is now unconditional); `MEERKAT_LENS_MAX_WELLS`, `_MWWellC[8]`, `_MWWellP[8]` and the mouth-dent loop (§3); `_MWRipple` and the ripple term (§3); `TEXTURE2D(_MeerkatWarpTex)` and its sample (§3). `_MWView` is now (aspect, unused, unused, tubes); it was (aspect, warp on, wells, tubes). The fragment discards when no tube is bound, then returns `MWHighQuality(p, MWContour(p, sceneZ), aspect)`. |
| `RVA/SolitonTunnelLensPass.cs` | The "Meerkat tube warp" render pass and `WarpData`; `WarpMaterialPath`, `MaxWells` and the warp/well/ripple shader IDs; `ScreenWells`, `RippleFor`; `HighQualityKeyword`, `s_lensHQ` (the runtime lens clone with the keyword on), `s_warp`, `s_nearLook`. The `MeerkatTubeLook.LensOn` / `FieldOn` checks became `cfg.ContourFieldBends`; the `ChannelWrapped` skip went. `AnythingLive` no longer counts ripples. |
| `RVA/SolitonTunnelView.cs` | `GlassMaterialPath`; the glass and warp meshes and `WarpMesh`; `TunnelWrapped`, `ChannelWrapped`; `DrawBridge`, `Fill`, `AddWarpTube`, `Grid`; the per-tunnel and per-channel loops in `DrawOncePerFrame` that drew the bridge and the warp; the calls `MeerkatTreeView.Draw()`, `MeerkatTubeWallView.Draw()`, `MeerkatWaterTubeView.Draw()`. `BridgeFrame` lost its glass arguments; `Upload` lost normals and uv. Only the reticle draws now. |
| `RVA/MeerkatWormholeHQ.cs` | `YashPreset`, `GarrettPreset`, `For(MeerkatFormedLook)`. Replaced by `Shipped` (= GARRETT'S) and `Current`. |
| `RVA/Data Containers/MeerkatSolitonConfigSO.cs` | `enum MeerkatFormedLook { Bridge, ContourField }`, the `formedLook` field (it was not in the artifact mapping), `FormedLook`, `ContourFieldOn`, `Tree()`. The other fields (`warpStrength`, `bridgeGlass`, `trunk*`, `root*`, `tubeInner`, ...) **were kept**, because `Tools/Build/studio_to_unity/meerkat.json` maps them to the artifact and the drift check needs them. Several of them now drive nothing (the tree group's header says so). |
| `RVA/SolitonNetwork.cs` | `internal Mesh[] Skins`, `internal Mesh[] Walls`; `MeerkatTreeView.PrepareSkins(net, cfg)` in `Grow`; `MeerkatTreeView.Release` / `MeerkatTubeWallView.Release` in `Remove`. |
| `RVA/Executors/MeerkatSolitonExecutor.cs` | `MeerkatTreeView.PrepareSkins(net, config)` in `StepRootNetworks`. |
| `Assets/_Scenes/Game_TestDesign/LavalampWormholeLab.cs` / `.unity` | `startMode`; the seven look buttons (`s_modes`, `s_modeNames`); "Bench every look" (now "Measure", one look); the Formed look row (Config's / YASH'S / GARRETT'S); "Tune the water pipe". "Tune the look" stays and starts from `Shipped`. |
| `Assets/_Scripts/Tests/Editor/VesselStudioWindowTests.cs` | `MeerkatLook_NamesYashsAndGarrettsLooks` |

### 12.4 The numbers at removal

**The config asset** (`Assets/_SO_Assets/VesselActions/Meerkat/MeerkatSolitonConfig.asset`, unchanged by the removal
except `formedLook`):

| Group | Values |
|---|---|
| Look | `formedLook` ContourField (1) |
| Field (still used) | strength 6, pitch 0, drag 0.5, twist 0, glass 0.139, glassIndex 0.05, grazing 0.9, flow Even, inner 0.1, outer 0.15, profile Smoother, ribs 0.25, ribSharpness 3, ribTravel 1.2, ribRings 16, ribLines 12 (§1.3) |
| Warp / dent / ripple (§3) | warpStrength 0, dentStrength 0, rippleStrength 0, rippleEdge 0.154, rippleSeconds 1.2 |
| Bridge (§2) | bridgeVisibility 0.163, bridgeGlass 0, bridgeRings 36, bridgeSpindlesPerRing 21, bridgeRibs 5, bridgeSpindleThickness 0.25, bridgeShimmer 0.5, bridgeWhite 0.45 |
| Reticle (still used) | reticleIdleAlpha 0.053, reticleWhite 0.45, reticleNearLight 0.25 |
| Trunk (§6) | trunkVisibility 0, trunkTop 1.5, trunkBase 1.9, trunkBark 0.22, trunkRidges 16, trunkGnarl 0.14, trunkGlass 0.012, trunkRim 0.28, trunkFresnel 3, trunkRings 7, trunkGrain 0.22, trunkGrainLines 22; branches as §6 |
| Roots (§6, §7) | rootBarkVisibility 0, rootTip 0.309, rootGnarl 0.779, rootGlass 0.0232, rootRim 1.573, rootGrain 1.172, rootOpacity 0, rootLamp 0.352, rootFog 240 |
| Calm wall (§4) | tubeInner 0 (0.1 before 767f849e2) |

**The material defaults** are in each `.mat` at 435ce058c and are listed in §4 (calm wall), §5a (water pipe) and §6
(tree).

**The two PC presets** (`MeerkatWormholeHQ`, `_MWHQ0-3` order):

| Look | Outer | Rim | RimPower | Absorb | Tint | Glint | Disp | NetDisp | NetIri | NetPulse | IriScale | PulseCount | PulseSpeed | NetGlow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| YASH'S (removed) | 0.10 | 0.22 | 3 | 0.35 | (0.82, 0.94, 1) | 0.5 | 0.035 | 0.08 | 0.65 | 0.18 | 1.5 | 3 | 0.6 | 1.6 |
| GARRETT'S = `Shipped` | 0.02 | 0.05 | 4 | 0.12 | (0.86, 0.95, 1) | 0.25 | 0.02 | 0.06 | 0.5 | 0.12 | 1.5 | 3 | 0.6 | 2 |

### 12.5 How to bring a look back, step by step

**Everything at once (the branch exactly as it was before the removal):**
1. `git checkout 435ce058c -- <every path in 12.2, with its .meta> <every path in 12.3>`
2. Check `git diff --staged` for later edits in the 12.3 files that you want to keep, and re-apply them.
3. Run the checks in §10.

**One look (keep THE look and add one back).** First, for every file the look needs, run:
`git show 435ce058c:<path> > <path>` and `git show 435ce058c:<path>.meta > <path>.meta`. Then:

- **YASH'S LOOK, the bridge (§2):**
  - Files: `MeerkatWormholeGlass.shader`, `MeerkatWormholeGlass.mat` (+ `.meta`).
  - In `SolitonTunnelView`: restore `GlassMaterialPath`, the glass mesh lists, `DrawBridge`, `Fill`, the glass
    arguments of `BridgeFrame`, and the tunnel/channel loop in `DrawOncePerFrame` that calls `DrawBridge`. Copy them
    from the file at 435ce058c.
  - Add a switch back (the `formedLook` field and enum in the config, or a bool) so formed tunnels draw the bridge.
  - For YASH'S layer, use the 12.4 numbers as `MeerkatWormholeHQ.Shipped`, or bring back `YashPreset` and `For()`.
- **The warp tube, dents, ripple (§3):**
  - Files: `MeerkatWormholeWarp.shader`, `MeerkatWormholeWarp.mat`.
  - Lens shader: restore `MEERKAT_LENS_MAX_WELLS`, `_MWWellC/P`, `_MWRipple`, `_MeerkatWarpTex` and their three
    `disp +=` terms, plus `_MWView.y/z`.
  - Lens pass: restore `WarpMaterialPath`, `s_warp`, `WarpData`, the "Meerkat tube warp" pass, the well/ripple IDs,
    `ScreenWells`, `RippleFor`, and ripples in `AnythingLive`.
  - View: restore the `WarpMesh` lists, `AddWarpTube`, `Grid`, and the calls to them in `DrawOncePerFrame`.
  - Then set `warpStrength` / `dentStrength` / `rippleStrength` above 0.
- **The calm inner wall (§4):**
  - Files: `MeerkatTubeWall.shader`/`.mat`, `MeerkatTubeWallView.cs`, `MeerkatTreeMesh.cs` (for `BuildTubeWall`).
  - In `SolitonNetwork`: `internal Mesh[] Walls;` and `MeerkatTubeWallView.Release(this);` in `Remove`.
  - Call `MeerkatTubeWallView.Draw();` from `SolitonTunnelView.DrawOncePerFrame`.
  - The view reads `MeerkatTubeLook.OldWallOn`: remove that check, or bring back `MeerkatTubeLook.cs`.
  - Set `tubeInner` 0.1.
- **The cheap water pipe (§5a):**
  - Files: `MeerkatWaterTube.shader`/`.mat`, `MeerkatWaterTubeView.cs`, `MeerkatTreeMesh.cs`.
  - Call `MeerkatWaterTubeView.Draw();` from `DrawOncePerFrame`.
  - It is gated on `MeerkatTubeLook.WaterOn`: bring back `MeerkatTubeLook.cs` or remove the gate.
  - The lab's "Tune the water pipe" panel is in `LavalampWormholeLab.cs` at 435ce058c.
- **The aquarium tube (§5b):** as §5b, from cdc1837a6.
- **The tree, bark and roots inside (§6, §7):**
  - Files: `MeerkatTree.shader`/`.mat`, `MeerkatRootInside.shader`/`.mat`, `MeerkatTreeView.cs`, `MeerkatTreeMesh.cs`.
  - Config: `Tree()`.
  - `SolitonNetwork`: `internal Mesh[] Skins;`, `MeerkatTreeView.PrepareSkins(net, cfg);` in `Grow`, and
    `MeerkatTreeView.Release(this);` in `Remove`.
  - Executor `StepRootNetworks`: `MeerkatTreeView.PrepareSkins(net, config);` when `Step` returns true.
  - View: `MeerkatTreeView.Draw();` in `DrawOncePerFrame`, plus `TunnelWrapped` / `ChannelWrapped`. A wrapped tube
    skips the lens: put those checks back in the lens pass's `ContourTubesFor`.
  - Set `trunkVisibility` / `rootBarkVisibility` above 0.
- **The A/B switch and the `_MW_HQ` keyword (§11):**
  - Files: `MeerkatTubeLook.cs`, and the 435ce058c lens shader, lens pass, `MeerkatWormholeHQ.cs` and lab.
  - Optionally `MeerkatSolitonConfigSOEditor.cs`, which needs `formedLook`.

Check each one with §10: glslang on the lens, `Tools/Build/unity_refcompile/run.sh` (and `--config editor`), then the
Lavalamp lab in Unity.

---

## 13. Removed in the calm-jelly round (2026-10-29): the water, the presets, the leftovers

Yash, 2026-10-29: *"I dont want any water shader, or underwater look, I want to feel Im inside the wormhole, but the
distortion of space time should be configurable, so that users travelling inside the warmhole won't feel dizzy or puke.
... remove Yash's look, Garret's look and other etc parameters that are not necessary."*

This section replaces the old "more underwater from inside a tunnel" notes. That idea is dropped: there is no water
term, no tint and no fog. **Restore point: `0c8c5218c`.** That is the branch tip just before this round, with §1 + §11
exactly as described above. To bring anything below back, take that commit's version of the named files.

| Removed | Was | Where it lived at 0c8c5218c |
|---|---|---|
| The contour field's 16 knobs: `fieldStrength`, `fieldPitch`, `fieldDrag`, `fieldTwist`, `fieldGlass`, `fieldGlassIndex`, `fieldGrazing`, `fieldFlow`, `fieldInner`, `fieldOuter`, `fieldProfile`, `fieldRibs`, `fieldRibSharpness`, `fieldRibTravel`, `fieldRibRings`, `fieldRibLines`, plus the `ContourFieldBends` gate and its enums | §1's lens | `MeerkatSolitonConfigSO.cs`, the config asset, `_MWField0..3` in the shader |
| The layer presets: `MeerkatWormholeHQ` (`Shipped`, `YashPreset`, `GarrettPreset`, `Tuning`), i.e. YASH'S LOOK and GARRETT'S LOOK | §11 | `RVA/MeerkatWormholeHQ.cs` (now renamed `SolitonTunnelLook.cs`), `_MWHQ0..3` |
| The water tint and absorption (`Tint`, `Absorb`), the dispersion (`Dispersion`, `NetDispersion`: 3 scene reads), the iridescence scale | §11 | shader `MWShade` |
| The moving ribs (`fieldRibs*`), the flow (`fieldFlow`), the profile switch (`fieldProfile`: now always the smooth quintic) | §1 | shader `MWContour` |
| The numeric wall-glass gradient (4 extra tube evaluations per step) | §1 | shader; now analytic (`MWProfD`) |
| Studio keys with no Unity user left: `warpStrength`, `dentStrength`, `ripple*`, `bridgeVisibility`, `bridgeGlass`, `bridgeWhite`, every `trunk*` and `branch*` (the tree), `rootBarkVisibility`, `rootGlass`, `rootRim`, `rootGrain`, `rootOpacity`, `tubeInner`, `rootLamp`, `rootFog` | §2-§7 (already deleted in §12) | the config + asset; now listed as `RETIRED` in `Tools/Build/author_meerkat_assets.py` and cut from `Tools/Build/studio_to_unity/meerkat.json` (108 → 72 rows) |
| The executor's dead collapse-ripple bookkeeping | §3 | `RVA/Executors/MeerkatSolitonExecutor.cs` |

`SolitonTunnelShapeMath` (`RippleAmplitude`, `RippleFront`, `DentNear`) is kept: it is pure, tested maths.

**How to bring the old look back exactly:** check out `0c8c5218c`'s `SolitonTunnel.shader`,
`SolitonTunnelLensPass.cs`, `MeerkatWormholeHQ.cs` (+ `.meta`), `MeerkatSolitonConfigSO.cs`, the config asset,
`LavalampWormholeLab.cs`, `meerkat.json` and `author_meerkat_assets.py`, and delete `SolitonTunnelLook.cs`. Then do §10.

---

## 14. THE look now: a clear, calm jelly hollow, trunk and root alike (from 2026-10-29)

Yash, 2026-10-29: *"pleasant calm distortion, little jelly like clear liquidy hollow from inside tree trunk, same will
be for the root. The trunk and the root of the wormhole tree will be same look, same parameters just for separate trunk
/ root look."*

**Trunk = a formed tunnel** (`_MWTubeShape.y` 0). **Root = a channel of an omnicrystal's network** (`.y` 1). Both are
drawn by the same full-screen pass (`SolitonTunnelLensPass`, AfterRenderingTransparents) and the same shader
(`Graphs/SolitonTunnel.shader`, no keywords), from the same struct (`SolitonTunnelLook`, in
`RVA/SolitonTunnelLook.cs`). Each kind has its own copy on `MeerkatSolitonConfigSO`.

### 14.1 What you see

- **From outside:** the world behind the wall bends along the tube (*Bend*). The wall's surface refracts a little more,
  like a jelly lens (*Lens*). There is a faint white edge light (*Rim*), a glint of the sun (*Glint*) and a whisper of
  glow (*Glow*). Nothing is tinted: it is clear.
- **The breath (*Wobble*):** the bend slowly swells and eases in a few broad waves along the tube. It is one smooth sine
  with a slight twist round the tube, never a ripple train, which is what makes it read as jelly rather than water.
- **Roots only (defaults):** a faint thin-film *Shimmer* on the edge light and slow soft *Pulses* running along the
  channel. This is the "network" upgrade.
- **From inside (the ride):** the pass knows where your camera is (`_MWTubeShape.z` per tube, `_MWView.y` overall).
  Inside, the bend and lens are multiplied by *Inside bend*, and the breath by *Inside wobble*. The middle of the screen,
  out to *Steady centre*, is held still, so where you are heading never swims. You feel the wall bending round you at
  the edges of the view: you are inside the wormhole, not underwater.

### 14.2 The Inspector groups (`MeerkatSolitonConfig.asset`)

| Header | Fields |
|---|---|
| **Comfort** | `comfort` (`SolitonTunnelComfort`): over both kinds |
| **Trunk Look** | `trunkLook` (`SolitonTunnelLook`) |
| **Trunk Shape** | `reticleAhead`, `bendMaxDegrees`, `shaftMin/Max`, `bendRadius`, `oval*`, `throatDiameter`, `mouthDiameter`, `keyRampSeconds`, `formSeconds`, `staySeconds`, `collapseSeconds` |
| **Trunk Ride** | `trunkRide` (`SolitonTunnelRideView`), `rideExitMultiplier`, `rideSpeedTunnelScale` |
| **Root Look** | `rootLook` (`SolitonTunnelLook`) |
| **Root Shape** | `omniOn`, `omniCount`, `network`, `labyrinth*`, `rootTip`, `rootGnarl`, `labyrinthFormSeconds` |
| **Root Ride** | `rootRide` (`SolitonTunnelRideView`), `rootCruise`, `rootThrust`, `rootMove`, `rootDrag`, `rootMaxSpeed`, `rootBounce`, `rootGravity` (a tunnel's slide uses this flight too) |
| **Kit · Space / Time / Charge / Mass / Audio** | Garrett's soliton kit, unchanged (headers renamed from "Garrett's kit ·") |
| **Miscellaneous · audio** | form, collapse, roots events |
| **Miscellaneous · the reticle** | `reticle*`, `reticleDelaySeconds`, `reticleGrowSeconds`, `bridgeRings`, `bridgeSpindlesPerRing`, `bridgeRibs`, `bridgeSpindleThickness`, `bridgeShimmer` (the aiming wireframe) |
| **Miscellaneous · AI** | `ai*` |

The look fields are Unity-side only: the Vessel Studio artifact has no keys for them, so `studio_to_unity.py` never
touches them.

### 14.3 Every look field

`SolitonTunnelLook` (Trunk Look / Root Look):

| Field | Range | Trunk | Root | What it does |
|---|---|---|---|---|
| Bend | 0-12° | 3 | 3 | Space bent along the tube per wall crossing (Yash's 6° × drag 0.5). The main wormhole feel |
| Lens | 0-1 | 0.139 | 0.139 | Jelly refraction at the wall surface (× 0.05, the old glass index) |
| WallInside | 0.02-0.5 | 0.1 | 0.1 | How far the bend reaches into the hollow (× radius) |
| WallOutside | 0.02-0.6 | 0.15 | 0.15 | How far it reaches out round the tube (× radius) |
| Wobble | 0-1 | 0.2 | 0.2 | The breath: bend × (1 ± Wobble) |
| WobbleWaves | 0.5-6 | 1.5 | 1.5 | Swells along the tube (fewer = calmer) |
| WobbleSpeed | 0-1 /s | 0.12 | 0.12 | Breaths per second (capped by Comfort) |
| Rim | 0-0.5 | 0.05 | 0.05 | White edge light where your view grazes the wall |
| RimTightness | 1-8 | 4 | 4 | Higher = thinner edge |
| Glint | 0-1 | 0.25 | 0.25 | The main light's glint off the wall |
| Glow | 0-0.2 | 0.02 | 0.04 | Faint white glow by how much wall you look through |
| Shimmer | 0-1 | 0 | 0.5 | Thin-film colour on the rim and glow |
| Pulse | 0-0.5 | 0 | 0.12 | Soft pulses of light running along |
| PulseCount | 1-8 | 3 | 3 | Pulses along the visible length |
| PulseSpeed | 0-2 /s | 0.6 | 0.6 | Pulse speed (capped by Comfort) |

`SolitonTunnelRideView` (Trunk Ride / Root Ride), defaults the same for both:

| Field | Range | Default | What it does |
|---|---|---|---|
| InsideBend | 0-1 | 0.5 | Bend and lens × this while your camera is inside |
| InsideWobble | 0-1 | 0.5 | Breath × this while inside |
| SteadyCentre | 0-0.5 | 0.2 | Radius (× screen height) of the still middle of the screen while inside |

`SolitonTunnelComfort` (one for both kinds):

| Field | Range | Default | What it does |
|---|---|---|---|
| DistortionIntensity | 0-1 | 1 | Scales every bend, lens, breath and pulse. 0 = perfectly clear and still (rim and glint stay) |
| MaxWobbleSpeed | 0-0.5 /s | 0.25 | No tube breathes faster than this |
| MaxPulseSpeed | 0-2 /s | 1 | No pulse runs faster than this |

### 14.4 Comfort guidance

- **To make it calmer to ride,** lower Trunk/Root Ride's *InsideBend* first (0.3), then *InsideWobble* (0.25), and
  widen *SteadyCentre* (0.3). The outside look does not change.
- **A player-facing "reduce motion" setting** should write `Comfort.DistortionIntensity` (for example 1 / 0.5 / 0). It
  is a struct on the config, so a settings script can set it at runtime.
- **Rules of thumb for motion sickness:** keep the breath below about 0.25 per second (the cap), keep *WobbleWaves* at 3 or
  fewer, keep *Bend* at 6° or less for anything you ride, and never let the centre of the screen move (*SteadyCentre* > 0).
- **Speeds are capped in C#, not the shader.** Phases advance once a frame on the CPU, so changing a speed never makes
  the pattern jump.

### 14.5 How it draws (`SolitonTunnel.shader`)

1. **CPU (`SolitonTunnelLensPass.ContourTubesFor`):** the 4 nearest visible tubes (`SolitonTunnelLook.Visible`),
   25 path points each. Per tube `_MWTubeShape` = (length, kind, eyeInside, throat). Per kind 5 `float4` in
   `_MWLook[10]` (trunk 0-4, root 5-9):
   - +0 (bend rad, lens, wallIn, wallOut)
   - +1 (wobble, waves, wobble phase, shimmer)
   - +2 (rim, rimTight, glint, glow)
   - +3 (pulse, count, pulse phase, shimmer phase)
   - +4 (insideBend, insideWobble, steady, 0)

   Comfort is already folded in. `_MWView` = (aspect, inside amount, steady centre, tube count). `_MWLightDir` is the sun.
   No tube with a visible look means no pass at all.
2. **GPU, the march:** 256 steps along the view ray to the scene depth, as in §1. Where the ray is within
   `WallInside`/`WallOutside` of a wall, it turns along the tube by `Bend × profile × MWWobble × bendK`, and the analytic
   gradient of the quintic profile (`MWProfD`) gives the jelly lens. `bendK` = lerp(1, InsideBend, eyeInside). The
   grazing factor is fixed at 0.9. While the breath is on, the step is capped at span / waves / 16 so it stays smooth.
3. **GPU, the shade (`MWShade`):** one scene sample at the bent position (damped toward the screen centre while inside),
   then the white or shimmering rim, glow and pulses, plus the glint. No tint, absorption or dispersion.

**Cost against §11:**
- The 4 extra tube evaluations per step for the glass gradient are gone.
- 3 scene reads are now 1.
- The ribs, flow and profile switch are gone.
- `_Time` is no longer read.
- The pass is skipped when nothing is visible.
- The march (256 steps) is unchanged, so the quality is the same.

### 14.6 Tuning live

Open `Assets/_Scenes/Game_TestDesign/LavalampWormholeLab.unity` and press Play. In the panel (it now scrolls), go to
"Tune the look":
- Comfort sliders.
- A Trunk / Root toolbar, then that kind's Look and Ride sliders.
- "Log numbers" prints the JSON (`MeerkatWormholeLookTuning.Dump`) to copy into the asset.
- "Reset to config".

The asset is never written in Play mode.

---

## 15. Soliton Tunnels (2026-10-29): the renames, and what was removed

Yash, 2026-10-29: the Meerkat's wormhole is now a **Soliton Tunnel**, an environmental fundamental any vessel or scene
can use (`Assets/_Scripts/Controller/Environment/SolitonTunnel/`, its config `SolitonTunnelConfigSO`, the assets in
`Assets/_SO_Assets/Environment/SolitonTunnel/`). The look is §14's clear jelly lens plus the additive spindle bridge, with
a configurable domain tint (`SolitonTunnelConfigSO` > Look: Domain Tint, sent to the lens as `_MWTubeTint`). The
Butterfly / crystal `Wormhole.shader` (§8) and its materials are untouched.

**Renamed (git mv, same .meta guid, so every material, prefab and scene reference survives):**

| Before (at 2d1e8726c) | Now |
|---|---|
| `Assets/_Graphics/Materials/Graphs/MeerkatWormholeLens.shader` | `Assets/_Graphics/Materials/Graphs/SolitonTunnel.shader` (`CosmicShore/SolitonTunnel`) |
| `Assets/_Graphics/Materials/Graphs/MeerkatWormholeAdditive.shader` | `Assets/_Graphics/Materials/Graphs/SolitonTunnelAdditive.shader` (`CosmicShore/SolitonTunnelAdditive`) |
| `Assets/Resources/MeerkatWormholeLens.mat` | `Assets/Resources/SolitonTunnel.mat` |
| `Assets/Resources/MeerkatWormholeAdditive.mat` | `Assets/Resources/SolitonTunnelAdditive.mat` |
| `MeerkatWormholeLensPass.cs`, `MeerkatWormholeLook.cs`, `MeerkatWormholeView.cs` | `SolitonTunnelLensPass.cs`, `SolitonTunnelLook.cs`, `SolitonTunnelView.cs` |
| `MeerkatWormholeMath.cs`, `MeerkatRootMath.cs` | `SolitonTunnelShapeMath.cs`, `SolitonTunnelMath.cs` |

**Removed in this round (each restorable from 2d1e8726c, the commit before it):**

| Removed | What it was | Restore |
|---|---|---|
| `Assets/_Scenes/Game_TestDesign/LavalampWormholeLab.unity` (+ .meta) | the Lavalamp lab scene (§10, §11) | `git checkout 2d1e8726c -- Assets/_Scenes/Game_TestDesign/LavalampWormholeLab.unity Assets/_Scenes/Game_TestDesign/LavalampWormholeLab.unity.meta` |
| `Assets/_Scenes/Game_TestDesign/LavalampWormholeLab.cs` (+ .meta) | its IMGUI panel: look buttons, live sliders, the 4 s measurement | `git checkout 2d1e8726c -- Assets/_Scenes/Game_TestDesign/LavalampWormholeLab.cs Assets/_Scenes/Game_TestDesign/LavalampWormholeLab.cs.meta` |
| `Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/MeerkatWormholeExecutor.Lab.cs` (+ .meta) | the executor's lab hooks (ride a tunnel / the network on demand) | `git checkout 2d1e8726c -- "Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/MeerkatWormholeExecutor.Lab.cs" "Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/MeerkatWormholeExecutor.Lab.cs.meta"` |
| `Assets/_Scripts/Controller/Vessel/R_VesselActions/MeerkatRootNetwork.cs` | the Meerkat's root network; replaced by `SolitonNetwork.cs`, which keeps its .meta guid | `git checkout 2d1e8726c -- Assets/_Scripts/Controller/Vessel/R_VesselActions/MeerkatRootNetwork.cs` |
| the root / trunk look and the root flight (`rootCruise`, `rootThrust`, `rootMove`, `rootDrag`, `rootGravity`, the left stick in the tube, the nose lock) | the old ride | in `MeerkatWormholeConfigSO.cs` / `MeerkatRootMath.cs` at 2d1e8726c: `git show 2d1e8726c:Assets/_Scripts/Controller/Vessel/R_VesselActions/MeerkatRootMath.cs` |

A restored lab file names the old types (`MeerkatWormhole*`, `MeerkatRoot*`); rename them to the Soliton ones, or
restore the matching old scripts too. The earlier removals are §12 (2ad588211) and §13 (0c8c5218c).


## 16. THE look now: a plain wormhole (from 2026-11-01)

Yash: "I want the wormhole effect back, that looks realistic, remove trunk and bark, root related shader parts, its gonna be
plain worm hole with wider mouth looking cool from outside and inside, bending and warping of space time."

Reference: the contour lens of 53b34e076 / 435ce058c (wall bend + glass) and 435ce058c's mouth wells (`ScreenWells`), here
reworked as a point-mass lens. Still one full-screen pass (`SolitonTunnel.shader`, `SolitonTunnelLensPass`), no
allocations, no new textures.

| Part | What it does | Fields (`SolitonTunnelLook`, per config) |
|---|---|---|
| Wall bend | the contour lens on the tube's wall, breathing slowly | `Bend`, `Lens`, `WallInside`, `WallOutside`, `Wobble*`, `Rim*`, `Glint`, `Glow` |
| Mouth lens (outside) | each live mouth bends the scene like a gravitational lens: the image at angle θ shows the scene at θ − θE²/θ, so the world round the mouth curls into an Einstein ring and, straight in, turns over and magnifies; fades out by 3 θE | `MouthLens` (strength), `MouthFlare` (θE = the mouth's angular radius × this: the visible, flared size) |
| Einstein ring **REMOVED 2026-12-03 (§19)** | a thin bright ring at θE in the tube's tint | `EinsteinRing` |
| Throat shadow | a hint of darkness in the core so the mouth reads as a hole | `MouthShadow` |
| Throat stretch (inside) | riding: the view stretches out from where you are heading, streaming toward the way out (log-polar waves), slightly twisted; the steady centre still holds | `InsideStretch`, `InsideFlow` (capped by Comfort `MaxFlowSpeed`), `InsideSwirl` |

The physical mouth is wider too: `mouthDiameter` 35.6 → 44, `networkMouthDiameter` 13.9 → 18 (these drive the ride as well).
Network channels lens only at their true openings (`MouthIn` / `MouthOut`), not at junctions. Up to 8 mouths (both ends of
the 4 banked tubes).

Removed (restore from this section's commit's parent): the network ("root") shimmer and pulses (`Shimmer`, `Pulse`,
`PulseCount`, `PulseSpeed`, Comfort `MaxPulseSpeed` → now `MaxFlowSpeed`), and the spindle bridge over formed tubes
(`bridgeOn`, `bridgeBrightness`, `bridgeWhite`, `bridgeMaxChannels`, `SolitonTunnelView.DrawBridges`). The reticle keeps its
frame (`bridgeRings`, `bridgeSpindlesPerRing`, `bridgeRibs`, `bridgeSpindleThickness`, `bridgeShimmer`).

Tuning: too much swirl round a mouth → lower `MouthLens`; mouth looks small → raise `MouthFlare`; queasy inside → lower
`InsideStretch` / `InsideFlow` or Comfort `DistortionIntensity`.


## 17. THE look now: a real wormhole (from 2026-11-20)

Yash, 2026-11-20: *"Let's revisit the Meerkat's wormhole tunnel, the visual will be like a wormhole, if that's too much
render cost, then we can mimic to the best we can to make players feel the enjoyment of creating a real wormhole and
travelling through it without hitting any outside objects."*

### 17.1 What fell short in §16

| Moment | §16 | Why it did not read as a wormhole |
|---|---|---|
| Forming it | the lens faded in as the window grew out of the middle | nothing marked the moment space opened |
| Seeing it from outside | the jelly wall and two lensing mouths | fine; kept as it is |
| The mouth | a point-mass lens: the LOCAL scene turned over inside an Einstein ring, with a grey shadow in the core | that is what a black hole without a horizon looks like. A wormhole's mouth is a window: it shows the place at its other end |
| The ride inside | the whole world stayed in plain sight, stretched by 12 % in slow log-polar waves about the middle of the screen | you did not look like you were anywhere else. The rule "nothing inside touches anything outside" had no picture |
| The exit | the far mouth was one more lens ahead; leaving changed nothing | the way out never grew to meet you, and nothing closed behind you |

### 17.2 What it does now

Still ONE full-screen pass (`SolitonTunnel.shader`, `SolitonTunnelLensPass`), no second camera, no new texture, no
allocation after a camera's first ride.

| Part | What it does | Fields (`SolitonTunnelLook`) | Shader |
|---|---|---|---|
| Far view | Inside its Einstein ring a mouth shows the place round its tube's OTHER mouth: the same scene copy, sampled round the far mouth's place on screen (`_MWWellF`). The pixel's place in the disk is squared out to a wide field, so the middle is magnified and the far side's whole surroundings crowd the rim, as a wormhole's do. The rim darkens like a sphere's limb (`MouthShadow`). A far mouth behind the camera is carried to the opposite edge. Outside the ring the §16 lens is unchanged | `FarView` (0 = §16's mouth) | `MWWells`, `MWShade` |
| Forming flare **REMOVED 2026-12-03 (§19)** | While the tube opens its rings flare, settling as it finishes | `FormFlare` | folded into `_MWWellP.z` in C# |
| The throat (riding) **REPLACED 2026-11-22 by §18** | The way ahead (the centreline 60 u on, then the way out) is a CLEAR disk: it shows where you are going, unbent. It is as wide as the tube is there, so it grows as the way out nears until it swallows the view. Outside it the world smears into streaks running to it, dimmed in moving lines and washed in the tube's tint, with a bright ring round the way ahead | `InsideStreak`, `InsideDim`; the ring is `EinsteinRing`; `InsideStretch` / `InsideFlow` / `InsideSwirl` now turn about the way ahead, not the middle of the screen | `MWThroatScene`, `MWStretch`, `MWShade` (`_MWThroat`, `_MWThroat2`, `_MWThroat3`, `_MWThroatTint`) |
| Exit ripple | Leaving throws one ripple out from the middle of the screen for 0.45 s | `ExitPop` | `MWPop` |
| The ridden tube's wall | Not drawn. A tube the eye is inside (past half way to its wall) is skipped by the march and by the march-free stand-in; the throat draws it. Its mouths are not lensed either: the way ahead is the clear disk | none | `MW_RIDE_SKIP` |

**Shipped numbers** (`SolitonTunnel.asset` / `SolitonNetwork.asset`): `FarView` 0.9 / 0.75, `FormFlare` 1.5 / 1,
`ExitPop` 0.08 / 0.06 (`InsideStreak` and `InsideDim` were 0.55 / 0.5 and 0.35 / 0.3 until §18 removed them). They are Unity-side, like the rest of the
look: the Vessel Studio page does not carry them yet.

**Comfort.** `DistortionIntensity` scales the streaks and the ripple as it scales every bend. The clear disk is never
smaller than 0.4 x `SteadyCentre`, so where you are heading stays still. The ride eases in and out over 0.25 s
(`RideEaseSeconds`), so crossing a mouth does not pop.

### 17.3 The cost, measured

Measured in the Unity editor (6000.3.17f1, Direct3D 12, RTX 4070 Ti, Play mode in Menu_Main): one standing tunnel
(220 u long, throat 6, mouth 22) and four bench cameras each rendering 1920x1080 at it, far from the menu's own scene.
The lens was switched on and off (the same tunnel faded out, so the pass draws nothing) three times per view, and the
editor's own GPU frame time read each time (`FrameTimingManager`, about 28 frames a reading). The number is
(on - off) / 4: the pass's GPU cost per 1080p frame. A phone's GPU is many times slower than this card; the ratios are
what carry over, not the milliseconds.

| View (camera to the tunnel) | Variant | §16, before (ms) | §17, now (ms) |
|---|---|---|---|
| From the side, the tube across the view | march (PC) | 2.25 | 2.21 |
| | march-free (phones) | 0.50 | 0.46 |
| Facing a mouth from 75 u | march | 1.96 | 1.48 |
| | march-free | 0.72 | 0.61 |
| Close to a mouth, oblique | march | 2.28 | 2.78 |
| | march-free | 1.22 | 0.36 |
| **Riding inside** | march | **5.85** | **0.50** |
| | march-free | **5.90** (it fell back to the march while riding) | **0.66** |

- **Riding is about ten times cheaper.** Before, every pixel marched the tube it was inside; now none does, and the
  throat costs 6 taps of the scene copy (4 on the march-free path) outside the clear disk.
- **From outside nothing moved** beyond the noise. The far view replaces the mouth's one scene sample; only the thin
  blend band at the ring takes two.
- **How far to trust it.** Three on/off pairs a row; the spread between pairs was 0.2 to 0.6 ms on most rows and up to
  2.3 ms on the noisiest ("facing a mouth, march, now"), so read the outside rows as "unchanged", not as gains. The null
  control (off against off) read 0.07 to 0.09 ms. A longer second run was cut short when another session's compile took
  the editor. One GPU, one tunnel, no phone: the phone number that matters, riding on the march-free path, is the
  5.90 to 0.66 row, and it should be measured on the M36 bench before anyone quotes a frame rate.
- The compiled fragment grew from 672 to 868 instruction slots (march) and 552 to 741 (march-free), by `fxc` at
  `ps_5_0`. That is program size, not cost: the march's loop dominated and is what the ride no longer runs.

### 17.4 What was traded away

- **A true far view** needs the scene drawn again from the far mouth, once per visible mouth. That is a whole extra
  scene render each (the lava lamp's scene costs about 3 ms per 1080p frame on this card, far more on a phone). The far
  view here re-uses the frame already drawn: it shows what is round the far mouth as THIS camera sees it, not as you
  would see it standing there. When the far mouth is off screen it shows the mirrored edge of the frame.
- **The wall from inside.** The ridden tube's jelly wall (its rim, glint and bend at half strength) is gone; the streaks
  stand in for it. Its shape is told by the way ahead moving as the tube bends.
- **The streaks are a radial smear of the frame**, 6 taps (4 on the march-free path), dithered. They are not the true
  image of the outside through a curved throat.

### 17.5 Tuning

- The mouth looks like a lens, not a way through: raise `FarView`. Too busy: lower it (0 is §16's mouth).
- The ride feels like flying in the open: raise `InsideStreak` and `InsideDim`. Queasy: lower `InsideStreak`, or
  Comfort `DistortionIntensity`, or raise `SteadyCentre` (a bigger clear disk).
- The exit jolt is too much: lower `ExitPop` (0 is none).

### 17.6 Restore §16

`git show c7d104e5a1^:Assets/_Graphics/Materials/Graphs/SolitonTunnel.shader` (and `SolitonTunnelStandin.hlsl`,
`SolitonTunnelLensPass.cs`, `SolitonTunnelLook.cs` from the same parent). Or, without touching code: set `FarView`,
`FormFlare`, `InsideStreak`, `InsideDim` and `ExitPop` to 0 on both assets. That keeps the ridden tube unmarched (the
ride then shows the plain stretch about the way ahead).


## 18. Riding: only the tube's inner wall (from 2026-11-22; REPLACED 2026-12-03 by §19)

**History.** Yash flew it on 2026-12-03 and it read as an opaque tunnel. §19 replaced the grid wall and the light at the
way out; `InsideGrid`, `InsideGridSpacing`, `InsideGridSpokes` and `InsideGlow` no longer exist.

Yash, 2026-11-22: *"While travelling through wormhole, the view camera should give view of inside the worm hole path,
players should not be able to see outer world that time, it's like gliding through the inner surface of the space-time
hole, and exiting to the universe again."*

§17's ride was a smear of the OUTSIDE world into streaks, with a clear disk of it ahead. You could still see the world
the whole way through. This replaces it. Everything else in §17 (the far view at a mouth, the forming flare, the exit
ripple, the unmarched ridden tube) stays.

### 18.1 What a camera inside a tube sees

| Part | What it is | Fields (`SolitonTunnelLook`) |
|---|---|---|
| The inner wall | The tube's own wall, in its tint, dark, fading into the depth ahead. On it a grid, as bent space is drawn: rings round the tube every `InsideGridSpacing` u and `InsideGridSpokes` lines along it. The rings stand still in the tube, so they rush past as you ride. The wall follows the tube's real path and width: a bend shows as a bend, the throat as a narrowing, the mouth as a flare | `InsideGrid` (brightness), `InsideGridSpacing`, `InsideGridSpokes`, `InsideFog` (how far ahead the wall fades out) |
| Its motion | Ripples of light run along the wall; the grid twists a little as it runs ahead | `InsideStretch` (the ripples' depth), `InsideFlow` (ripples per second), `InsideSwirl` (the twist). These three fields used to warp the scene; they now move the wall |
| The way out | A disk of light at the tube's end, with its light spilling on the wall near it. As the way out nears and the disk grows, the light clears onto the world: you come out into the universe | `InsideGlow` |
| Riders | A rider in the same tube stays in sight: your own hull, and anyone riding with you | `InsideHullRadius` (the sphere round a hull that is kept) |
| The outer world | Not drawn. No prism, crystal, hull, sky or effect outside the tube | none: it cannot be switched on |

Shipped (`SolitonTunnel.asset` / `SolitonNetwork.asset`): `InsideGrid` 0.6 / 0.6, `InsideGridSpacing` 10 / 8,
`InsideGridSpokes` 16 / 12, `InsideGlow` 0.6 / 0.6, `InsideFog` 160 / 120, `InsideHullRadius` 8 / 8. `InsideStreak` and
`InsideDim` are removed.

### 18.2 How it draws (`MWInside` in `SolitonTunnel.shader`, `SolitonTunnelLensPass.Throat`)

Fragment stage of the same full-screen pass (after transparents); no Shader Graph. No march, no extra camera.

1. **C#, once a frame per camera inside a tube.** 16 rings of the tube's centreline ahead of the eye, from just ahead
   (0.3 x the radius, so the first ring holds the whole view) to the tube's end, spaced geometrically (`RingAhead`).
   Each is sent as its centre and radius on screen (`_MWRingC`, `RingOnScreen`), how far along the tube and how far
   ahead it is, and the tube's frame normal there on screen (`_MWRingS`). Rings shrink with distance and slide
   sideways where the tube bends.
2. **Shader, per pixel.** Walk the rings: the pixel's ray meets the wall between the last ring it is inside and the
   first it is outside. That gives where along the tube (s), how far ahead (d) and the angle round the tube (measured
   from the tube's frame, so the grid does not turn when the camera rolls). The grid, the fog and the ripples are drawn
   from s, d and the angle. Far lines are widened and dimmed so they melt into an even glow, not into moire.
3. **A pixel inside every ring** looks straight out of the tube's end: the disk of light, mixed toward the scene copy
   as the last ring grows on screen (0.08 to 0.5 screen heights). If the end ahead is a junction of a network, not a
   mouth, it is dark.
4. **Riders.** Up to 4 hulls whose `SolitonIsolation` place is this tube are sent as a disc on screen and a depth
   (`_MWHull`, `HullOnScreen`). A scene pixel inside a disc AND within the sphere's depths is shown; every other scene
   pixel is the outer world and is covered by the wall.
5. **Crossing a mouth** the world eases into the tube over 0.25 s (`RideEaseSeconds`). Fully inside, the pass returns
   the wall at once and works out nothing else: no wall of other tubes, no mouths.

### 18.3 The cost

**Not measured yet.** On 2026-11-22 the machine was saturated by other sessions' Unity work (six Unity processes, CPU at
100 %), and a bench that overlaps another run is not a number. What can be said from the code:

- Fully inside, a pixel runs one loop over 16 rings (a distance and a compare each), two `atan2`, two exponentials and
  the grid arithmetic. The wall reads no texture. A rider's pixel or the way out's pixel reads the scene copy once.
- Nothing else is worked out for a camera fully inside: the pass returns before the walls of other tubes and the mouths.
- §17's ride, which this replaces, measured 0.50 ms (march variant) and 0.66 ms (march-free) per 1080p frame on the RTX
  4070 Ti, with 6 and 4 dependent reads of the scene copy per pixel. This has none on the wall, so it should cost the
  same or less; that is an expectation, not a measurement. Measure it with §17.3's method when the machine is free.

### 18.4 What it does not do

- **The wall is drawn from screen-space rings, not traced.** Between two rings the wall is interpolated, so a sharp bend
  is drawn as 16 straight pieces; close to the eye that is smooth, far ahead it can show as a slight kink in a grid line.
- **A rider is kept by a sphere, not by its shape.** A prism of the outer world that sits inside that sphere at that
  moment is drawn with the hull for the frames it takes to pass (the tube runs through world prisms; the hull passes
  through them). The hull's own transparent effects that write no depth (a flame, a glow) are not kept.
- **What a tunnel carries** (swallowed prisms and crystals) is not drawn while you ride, unless it is beside a hull.
- **Comfort.** `DistortionIntensity` scales the ripples and the twist. It does not bring the outer world back.

### 18.5 Tuning

- Too dark or empty: raise `InsideGrid`, or `InsideFog` (you see further down the tube).
- No sense of speed: lower `InsideGridSpacing` (more rings pass per second).
- The way out's light is too strong: lower `InsideGlow`.
- The hull's tail or wings are cut off: raise `InsideHullRadius`. The world shows round the hull: lower it.

### 18.6 Restore §17's streaks

`git show 7a009af64b^:Assets/_Graphics/Materials/Graphs/SolitonTunnel.shader`, with `SolitonTunnelLensPass.cs` and
`SolitonTunnelLook.cs` from the same parent, and `InsideStreak` / `InsideDim` back on the two assets.

## 19. Bent space only: the universe wound onto the tube, no rings of light (from 2026-12-03; the inside REPLACED the same day by §20)

**The inside of this section is history**: Yash found it too distorted and §20 made the ride a clear glass tube. The
mouths without rings, the camera kept inside the tube and the tunnel's life (19.6) still hold.


Yash, 2026-12-03, after flying it: *"I saw that from inside. It's just like an opaque tunnel. That's not good. We should
have a realistic or space-time warping effect ... we should only watch the entire universe from inside the tunnel. We
should not be able to see outside the tunnel. Like our camera should not go out of the tunnel itself ... the yellow rings
on the tunnels, those are really not good. So don't keep those glowy rings in the opening. Rather, the distortion itself
should be an indication that there is a tunnel."*

This replaces §18's ride (the dark wall with a grid and a light at the way out) and removes the light drawn round a
mouth (§16's Einstein ring, §17's forming flare). The far view at a mouth, the exit ripple and the unmarched ridden tube
stay. It is still the one full-screen pass, and the stand-in path (`SolitonTunnelStandin.hlsl`) is kept in step.

### 19.1 What you see

| Where | What | Fields |
|---|---|---|
| Riding: the wall | The universe, wound onto the tube's inner surface. Each pixel's place on the wall (which ring, where round it) picks a point of the scene copy further out from the tube's line on screen, so the whole picture, and its mirror beyond the screen's edge, is squeezed onto the wall and crowds toward the way ahead. It is never the plain world. | `InsideWarp` |
| Riding: the waves | Waves of bending that stand still in the tube, so they stream past as you ride, and drift slowly on their own. | `InsideStretch` (depth), `InsideWaveLength` (u), `InsideFlow` |
| Riding: the twist | The wall's picture turns round the tube, most at the middle of its length, none at either end. | `InsideSwirl` |
| Riding: depth | The far wall loses its light, and a faint film of the tube's tint gives the hollow a shape where the world behind it is empty. | `InsideFog`, `InsideFilm` |
| Riding: the way out | A window at the tube's end showing the world there, crowded at its rim. It grows as you near it until it is the whole view, so leaving has no cut. No light is drawn on it. | none |
| Riding: riders | You and anyone else in the tube stay as you are, inside a sphere round each hull. The wall never samples a rider, so no hull is smeared along it. | `InsideHullRadius` |
| Outside: a mouth | The gravitational lens, its far view and its throat shadow. No ring of light and no flare while it forms: the bending is what shows the mouth. | `MouthLens`, `MouthFlare`, `MouthShadow`, `FarView` |
| Outside: the wall | The clear bend, with the faint edge light, glint and glow of §16 ALONG the tube. All three now fade to nothing over the last 18% of the tube at each end (`MW_LIP_CLEAR`), so none of them circles an opening. | `Rim`, `Glint`, `Glow` |

Shipped (`SolitonTunnel.asset` / `SolitonNetwork.asset`): `InsideWarp` 1 / 1, `InsideWaveLength` 45 / 36,
`InsideFilm` 0.08 / 0.08, `InsideStretch` 0.12 / 0.1, `InsideSwirl` 0.08 / 0.06, `InsideFlow` 0.6 / 0.6,
`InsideFog` 160 / 120, `InsideHullRadius` 8 / 8. Comfort scales the waves and the twist, and caps the drift; it does
not undo the wrap (at Comfort 0 the wall is still the wound universe, standing still).

### 19.2 How it draws (`MWInside` in `SolitonTunnel.shader`, `SolitonTunnelLensPass.Throat`)

No march for the ridden tube, as before. The pass sends 16 rings of the tube ahead of the camera (`_MWRingC`: screen
centre and radius; `_MWRingS`: distance along the tube and ahead). A pixel finds the two rings it lies between, which
gives `lam` (0 at the eye, 1 at the way out), the ring's centre `c`, its radius, and the direction `e` from the centre.
- The source point is `c + e' * lerp(rho, g, InsideWarp) * (1 + wave)`, where `e'` is `e` turned by
  `InsideSwirl * sin(pi * lam)`, `rho` is the pixel's own distance from `c`, and `g` runs from `MW_WRAP` (1.6 screen
  heights, past the edge, so the mirror shows) at the eye down to the way-out disk's radius times
  `1 + MW_RIM_CROWD` (0.6) at the rim. `wave = InsideStretch * sin(2 pi * s / InsideWaveLength + phase)`, `s` the
  distance along the tube, so the waves are fixed to the tube.
- A source that falls on a rider's disc is pushed out of it.
- Shade: the sample times `lerp(1, MW_DEEP, depth)` (0.3 at full depth), `depth` from `InsideFog`; then the film,
  `tint * InsideFilm`, strongest in the middle distance.
- The way-out disk samples the world, crowded toward its rim by `MW_RIM_CROWD`.
- Riders are kept by the disc-and-depth test of §18.

**Getting in and out.** The amount of the ride view (`_MWThroat.w`) is no longer a timer alone:
`SolitonTunnelLensPass.RideAmount` is the larger of the eased inside flag and `MouthApproach`, which rises from 0 to 1
over the last `ApproachLead` (2) mouth radii in front of a way in the camera faces. So the tube's view takes the screen
as the camera dives at the mouth, and the camera is never shown the plain world from inside.

**The camera stays in the tube** (`MeerkatSolitonExecutor`, the Meerkat's own camera code):
- the ride camera sits on the tube's centreline behind the hull (`MeerkatSolitonMath.RideCameraAlong`), clamped to
  the tube's length, so it cannot hang out of the way in behind a hull that has just entered, or out of the far end
  when riding backward;
- in a network channel the camera's offset from the centreline is held within `CameraWallShare` (0.6) of the
  channel's radius (`KeepInsideWall`);
- on the way in the camera still trails the hull by its follow distance, so it crosses the mouth a moment after the
  hull does. The approach term above covers that moment.

### 19.3 The cost

**Not measured.** The inside is one bilinear tap of the scene copy per wall pixel plus the ring search §18 already
did; the grid's per-pixel `fwidth` lines and the exit light are gone, and the outside lost the ring term. `fxc`
(ps_5_0) compiles the two variants to 919 and 792 instruction slots. Expect it near §18's 0.5 ms ride. Measure it by
§17.3's method before quoting a number. The wall is minified about two times toward the way out, so some shimmer on
thin bright things is possible; a mip of the scene copy would fix it and has a cost, so it is not added unmeasured.

### 19.4 What was removed, and how to bring it back

| Removed | Was | Shipped value (tunnel / network) |
|---|---|---|
| `EinsteinRing` | the thin bright ring at a mouth's lens radius, in the tube's tint | 0.25 / 0.2 |
| `FormFlare` | the ring flaring while the tube forms | 1.5 / 1 |
| `InsideGrid` | the grid on the ridden wall | 0.6 / 0.6 |
| `InsideGridSpacing` | the grid's ring spacing (u) | 10 / 8 |
| `InsideGridSpokes` | the grid's lines along the tube | 16 / 12 |
| `InsideGlow` | the light at the way out and its spill on the wall | 0.6 / 0.6 |
| `_MWWellT`, `MWGridLine`, the ring frame normals in `SampleTube` | their plumbing | |

Bring any of it back from the commit before this section: `git show 856691f927:<path>` for
`Assets/_Graphics/Materials/Graphs/SolitonTunnel.shader`, `SolitonTunnelStandin.hlsl`,
`Assets/_Scripts/Controller/Environment/SolitonTunnel/SolitonTunnelLensPass.cs` and `SolitonTunnelLook.cs`, and put
the values above back on the two assets.

### 19.5 Tuning

- Too busy or hard on the eyes: lower `InsideStretch`, raise `InsideWaveLength`, lower `InsideSwirl`. Comfort does the
  first and last together.
- The wall reads as a flat picture: raise `InsideStretch` or `InsideSwirl`; lower `InsideFog` for a deeper tube.
- The hollow has no shape over empty space: raise `InsideFilm`.
- A mouth is hard to find from outside: raise `MouthLens` or `MouthShadow`. Do not add a light back to it.

### 19.6 A tunnel's life after its maker comes out

Yash, 2026-12-03: *"once created a tunnel and once we have traveled it and once we came out of it, then it should be
destroyed after um, probably 10 seconds."* That rule was already in the game: `SolitonTunnelConfigSO.staySeconds` is 10,
and the clock starts when the maker comes out (`MeerkatSolitonExecutor.StepRide` calls `SolitonTunnel.RiderOut`). Then
the tube collapses (`collapseSeconds`) and is gone. Now held by `SolitonTunnelShapeMathTests`.

- **New: a tunnel nobody finished riding.** If the maker never comes out of it (never entered it, or left the game
  inside it), an open, empty tunnel starts the same clock after `unriddenSeconds` (20), so it cannot stand for ever
  (`SolitonTunnelShapeMath.LeftUnridden`). 0 switches this off.
- **Sentinel Mode is unchanged.** A tunnel a sentinel holds (`Held`, Garrett's kit, `MEERKAT.md` §10) stands for as
  long as its sentinel does. That is his ability, so the 10 seconds do not apply to it.
- Riding a tunnel a second time does not restart the clock.

### 19.7 The Meerkat studio page

`Docs/Studios/VesselStudio/meerkat.html` no longer has the Einstein ring (its two sliders, its drawing on the stage
and in the look card, its field names). Its riding preview is still round 27's stretch toward the way out: the far view
(§17), and the wound universe of this section (`InsideWarp`, `InsideWaveLength`, `InsideFilm`) are not drawn in the page
and have no sliders there. Until a studio round adds them, tune those three in the Inspector. The published artifact was
not rebuilt in this change.

## 20. Riding: a clear glass tube, like an aquarium tunnel (from 2026-12-03, replaces §19's inside; REPLACED the same day by §21)

**History.** Yash flew it the same day: *"the effect of looking outside from inside the tunnel is still awful"*. §21
replaced it. Seen over a real game frame, its tint wash and dimming greyed the whole view except the rider's disc,
which read as a dark circle in a grey fog.

Yash flew §19 the same day: *"It's too distorted inside the tunnel, we can make it more transparent, so it dont feel
that different, it should be like an underwater aquarium tunnel like, just a refraction of tunnel's glass surface (can
be little more jelly like to create a aesthetic if thats better)"*. This takes back §19's wound universe and the "never
the plain world" rule of §18 and §19: riding, you see the world through the tube's glass. Everything else in §19 stays
(no rings of light at the mouths, the camera kept inside the tube, the tunnel's life).

### 20.1 What you see

| What | How | Fields (tunnel / network) |
|---|---|---|
| The world through the glass | Each pixel sees the world just behind where it meets the wall, shifted outward by the glass: hardly at all where the wall faces you, most where you look along it (the far wall). | `InsideRefraction` 0.12 / 0.1 (× the tube's radius on screen) |
| Jelly | Slow ripples in the glass that stand in the tube, so they stream past, and drift a little on their own. Each brightens and dims the glass slightly, as a lens does. | `InsideStretch` 0.04 / 0.035 (depth, × the radius), `InsideWaveLength` 45 / 36 u, `InsideFlow` 0.4 / 0.4 |
| A slight turn | The world through the glass turns a little round the tube, most half way down it. | `InsideSwirl` 0.02 / 0.015 |
| Thick glass | Where you look along the wall the glass looks thick: it keeps 75% of the light (`MW_DEEP`) and takes the tube's tint, reached over `InsideFog`. Where the wall faces you, 30% of the tint shows (`MW_TINT_NEAR`). Both fade out over the tube's last fifth, so the way out has no edge. | `InsideFog` 300 / 240 u, `InsideFilm` 0.03 / 0.03, the config's `tintStrength` |
| The way out | The world as it is, its rim drawn out a touch by the glass's edge (`InsideRefraction`). | |
| Riders | As they are. Where the glass would read inside a rider's disc it reads the world unbent, so no hull is copied or smeared and nothing is dragged toward it. | `InsideHullRadius` |

Comfort scales the refraction, the jelly and the turn; at 0 the glass is perfectly clear (only its tint and dimming).

### 20.2 How it draws

The ring search of §18 and §19 is unchanged (16 rings, no march). For the place found (ring centre `c`, its radius on
screen `r`, `lam`, `s`, `d`), with `graze = 1 / sqrt(1 + (r / focal)^2)`:

`src = c + e' * (rho + r * (InsideRefraction * graze^2 + amp * sin(phase)))`

where `e'` is the direction from `c` turned by the swirl and `amp` is the jelly's depth, calmer with distance and toward
the way out. `thick = (1 - exp(-d / InsideFog)) * graze * edge` (edge fades over `lam` 0.8 to 1) dims the sample to
`lerp(1, 0.75, thick)` and adds the film `tint * InsideFilm * thick`. `InsideWarp` is gone; `_MWThroat2.x` is now the
refraction. `fxc` (ps_5_0): 912 and 792 instruction slots. Cost not measured (one scene tap, as §19).

### 20.3 Tuning

- More jelly: raise `InsideStretch` (0.08 is clearly wobbly), lower `InsideWaveLength` for quicker ripples.
- More glass: raise `InsideRefraction`. 0 is no glass at all.
- Greener or clearer: `InsideFilm`, and the config's `tintStrength`. Darker far wall: lower `InsideFog`.

### 20.4 Restore §19's wound universe

`git show 55b63f70e5:Assets/_Graphics/Materials/Graphs/SolitonTunnel.shader`, with `SolitonTunnelLensPass.cs` and
`SolitonTunnelLook.cs` from the same commit, and on the assets `InsideWarp: 1`, `InsideStretch` 0.12 / 0.1, `InsideFlow`
0.6, `InsideSwirl` 0.08 / 0.06, `InsideFog` 160 / 120, `InsideFilm` 0.08.

## 21. Riding: the universe through gently bent space-time (from 2026-12-03, replaces §20)

Yash, 2026-12-03: *"the effect of looking outside from inside the tunnel is still awful, check our old effects, we had
created before some cool transparent like space-time deformation, try something good looking, subtle effect, but looks
nice"*.

**What it draws on.** Of the looks Yash liked, two were transparent space-time bends: §14's calm jelly hollow (the world
clear, nothing tinted, a slow breath, the middle of the screen held still) and §16's throat stretch (the view drawn out
from where you head in slow log-polar waves, a slight twist). This is §16's stretch rebuilt on §18-§20's rings, so it
follows the tube's real bends, made calmer by §14's rules: no tint, no dimming, a still middle, slow motion. The rings of
light (§19), the camera kept inside the tube (§19.2) and the tunnel's life (§19.6) are unchanged.

### 21.1 What you see

| What | How | Fields (tunnel / network) |
|---|---|---|
| The universe | Clear. Never tinted, dimmed, covered or ringed. | none |
| A still middle | The middle of the view does not move, out to the Ride's `SteadyCentre` (0.2 screen heights), and neither does the way ahead when a bend moves it aside. | `ride.SteadyCentre` |
| The throat's lens | Toward the edges of the view, space is drawn a little toward the tube's line, so the world there stretches out toward you. Where the tube bends, the line bends with it. | `InsideLens` 0.07 / 0.06 (share of the way to the line, at the edges) |
| Swells | Slow swells of bent space run out from the way ahead: prisms at the edges bow and straighten as one passes. Light gathers a few per cent where a swell squeezes space. Their speed does not follow your speed, so a fast ride is no busier. | `InsideStretch` 0.03 / 0.025 (depth), `InsideWaves` 1.2 (per e-fold of distance from the way ahead), `InsideFlow` 0.15 / s (capped by Comfort's `MaxFlowSpeed`) |
| A slight turn | Space at the edges is turned a little round the tube's line, signed by the way you ride. | `InsideSwirl` 0.05 / 0.04 rad |
| A colour sheen | The bent light splits a touch by colour, red bent more, blue less: a thin prismatic edge on bright things near the edges of the view. | `InsideDispersion` 0.15 / 0.12 (× the bend) |
| The way out | As it grows on screen (its radius from 0.15 to 0.9 screen heights), space unbends, so you come out into the plain world with no edge. | none |
| Riders | You and anyone riding with you are never bent: space is calm out to 1.6 times each rider's disc, and the rider is kept by §18's disc-and-depth test. | `InsideHullRadius` 8 |
| Film (off) | A faint film of the tube's tint where you look along its wall far ahead, for a tube that needs a shape over empty space. | `InsideFilm` 0 (shipped), `InsideFog` 300 / 240 |

Comfort's `DistortionIntensity` scales the lens, the swells, the turn and the colour split together; at 0 the ride is the
plain world.

### 21.2 How it draws (`MWInside` in `SolitonTunnel.shader`, `SolitonTunnelLensPass.Throat`)

Fragment stage of the one full-screen pass, after transparents; no Shader Graph, no march, no second camera. The ring
search of §18 is unchanged and gives, for the place the pixel's ray meets the wall, the tube's line on screen `c`, its
radius on screen `r` and the distance ahead `d`. A pixel inside every ring takes the last ring (the way out). With
`q = p - c`, `rho = |q|`:

- `reach = smoothstep(0.5 * steady, steady + 0.45, min(rho, |p|)) * unbend * free` (`|p|` the distance from the middle of
  the screen: still round the way ahead AND round the middle, so on a bend where the way ahead slides aside the middle
  still does not swell; 2026-12-03 polish), where `unbend = 1 - smoothstep(0.15, 0.9, R_out)`
  (`R_out` the way out's radius on screen: one number a frame, so no edge can show where a flaring mouth makes far rings
  look larger than near ones, which an earlier per-pixel fade did) and `free` is 1 except within 1.6 of a rider's disc;
- `phase = 2 pi (ln(rho) * InsideWaves - flow)`, `pull = reach * (InsideLens + InsideStretch * sin(phase))`,
  `turn = InsideSwirl * reach`;
- the pixel reads the scene copy at `c + rotate(q, turn) * (1 - pull)`, red at `1 + InsideDispersion` times that shift
  and blue at `1 - InsideDispersion`, then `× (1 + 2 * InsideStretch * reach * cos(phase))`.

Every read is pulled inward, toward the view's middle, so the scene copy is never read past the screen's edge. Packing:
`_MWThroat` = (fog, waves, film, ride amount), `_MWThroat2` = (lens, colour split, pop, pop radius), `_MWThroat3` =
(swell depth, turn, steady centre, focal length). Constants: `MW_BEND_REACH` 0.45, `MW_EXIT_FROM` 0.15, `MW_EXIT_TO` 0.9,
`MW_HULL_CALM` 1.6. `SwirlTurn` (the ×6 on the old twist) is gone: `InsideSwirl` is in radians.

### 21.3 The cost

**Not measured.** Per pixel, fully inside: the 16-ring search §18-§20 already did, one `log`, one `sin`/`cos` pair for
the swell and one for the turn, and three bilinear reads of the scene copy (one with `InsideDispersion` 0), against §20's
one. No march. `fxc` (ps_5_0): 898 and 771 instruction slots for the two variants (§20: 912 and 792). Expect it near
§17's measured 0.5 ms ride (RTX 4070 Ti, 1080p); measure it by §17.3's method before quoting a number. If the two extra
reads matter on a phone, `InsideDispersion` 0 removes them; that is a look change and needs Yash's yes (CLAUDE.md,
performance never changes the design).

### 21.4 How it was judged

A software render of these maths (the ring search, `RingOnScreen`, `HullOnScreen` and `MWInside`, line for line in
numpy) over two real game frames from `README-images/` (cropped from their slanted panels), along a 220 u tunnel with
a 3.55 u throat and 22 u mouths, side by side with §20 and the plain frame, plus a 3 s clip of a ride. It is not the
Unity renderer: the final look, the feel in motion at speed and the comfort need a flight.

### 21.5 Tuning

- Too subtle: raise `InsideStretch` (0.05 is clearly wavy) or `InsideLens`. Too much: lower them, or Comfort.
- The swells feel busy: lower `InsideFlow` or `InsideWaves`.
- The colour edges distract: lower `InsideDispersion` (0 is none, and two fewer reads).
- The middle moves: raise the Ride's `SteadyCentre`.

### 21.6 Restore §20's aquarium glass

`git show 45bc6a36cf:Assets/_Graphics/Materials/Graphs/SolitonTunnel.shader`, with
`Assets/_Scripts/Controller/Environment/SolitonTunnel/SolitonTunnelLensPass.cs` and `SolitonTunnelLook.cs` from the same
commit, and on the two assets `InsideRefraction` 0.12 / 0.1, `InsideStretch` 0.04 / 0.035, `InsideWaveLength` 45 / 36,
`InsideFlow` 0.4, `InsideSwirl` 0.02 / 0.015, `InsideFilm` 0.03 (remove `InsideLens`, `InsideWaves`,
`InsideDispersion`).

## 22. The aim reticle at half alpha (2026-12-03)

Yash: *"make the wireframe tunnel making marker less visible, decrease it's alpha by 50percent, it should not obstruct
our view that much"*. A new key, `reticleAlpha` (`MeerkatSolitonConfigSO`, Miscellaneous · the reticle), multiplies
every brightness the reticle is drawn with: at rest (`reticleIdleAlpha`), while the right stick or LT shapes it (full
before), as it emerges, and the ghost fading while its tunnel forms (`MeerkatSolitonExecutor.TryGetReticle`). Shipped
0.5. It is on the Vessel Studio page (`meerkat.html`: the slider, the page's own reticle and its preview) and mapped in
`Tools/Build/studio_to_unity/meerkat.json`; `author_meerkat_assets.py` carries it. 1 restores the old brightness.
