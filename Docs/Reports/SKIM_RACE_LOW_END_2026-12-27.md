# Skim Race on a laptop with built-in graphics (2026-12-27)

Yash asked why Bidipta's laptop gives about 30 fps in Skim Race intensity 1 to 4 where his PC gives 75, and for at least
60 there with the same mechanics, smoothness and feel. Numbers are from the auto-uploaded play test records on
`bugledger/bidipta` and `bugledger/yash`. **The gains at the end are estimates until her next records.**

## The two machines

| | Bidipta | Yash |
|---|---|---|
| Processor | AMD Ryzen 5 7530U, 12 threads | Intel i7-8700K, 12 threads |
| Graphics | built into the processor (AMD Radeon Graphics) | NVIDIA RTX 4070 Ti; 2 to 5 ms a frame |
| Memory | 15.7 GB, shared with the graphics | 32 GB |
| Screen | **60 Hz**, so 60 fps is the most vsync can show | 75 Hz |
| Quality | High | Ultra |

## What was measured on Bidipta's laptop (Unity editor)

| When | Intensity | Picture | fps | GPU ms | Other programs, % of one core |
|---|---|---|---|---|---|
| Dec 24, 02:48 and 02:53 | 1 | 1080p, 4x MSAA | 29.5, 30.9 | 31.4 | |
| Dec 24, 15:20 to 17:03 | 1 | 1194x672 where captured | 58.5 to 59.9 | 9.5 | 64 |
| Dec 27, 18:49 | 2 | 1080p at 100% scale | 29.8 | 16.6 | 409 |
| Dec 27, 18:53 | 3 | 1080p at 100% scale | 27.5 | 24.8 | 531 |
| Dec 27, 18:57 | 4 | 1080p | 26.7 | | |

No intensity 1 race record from Dec 27 was uploaded. The GPU figures of Dec 27 are captures taken within minutes of
those races, not the same frames.

## Why

1. **The GPU draws full 1080p, and the sky is its largest cost per pixel.** The 79% scale that `e44d1386bb` gave
   built-in GPUs did not apply: the render targets in the Dec 27 captures are 1920x1080. Inferred reason: the scale was
   fitted once, to `Display.main`, and in the editor that is the Game view's size. On Dec 24 it was 1194x672, which needs
   no scaling, so 100% was saved for good. `HyperSeaSkybox.shader` is about 5,500 instructions as AMD's compiler sees it
   (Mesa RADV, same GPU family; the current file with the cell parts is about 30,700 with every branch counted). One
   cubemap sample is 24.
2. **Unity was importing in the background.** Three extra Unity processes used about 85% of a core each, with Windows
   Defender beside them and 1 GB of memory free. A crash log from Dec 26 shows the same three import workers walking
   every asset for Unity Search's index, which is rebuilt at each editor start and carries on into Play. That Dec 27 was
   the same work is inferred from the matching process count and load.
3. **A built copy of the game was open during the intensity 3 capture** and used 60% of a core.

Game code is not the limit: 5 to 13 ms of CPU, with the rest of the frame waiting for the GPU.

## What changed (all on `Ys-work`)

| Change | Where | Who gets it |
|---|---|---|
| The cell's own sky is drawn once into a cubemap, then read with one sample | `SkyCubeBake`, `BakedSkyCube.shader` | built-in GPU on High or lower |
| Render scale follows the size of the screen: 79% at 1080p | `DisplayGraphicsSettings`, `SettingsAutoDetector.RefitRenderScale` | built-in GPU whose scale nobody set by hand |
| Unity's search index build stops for the length of a Play session | `QuietImportsInPlay` (editor only) | built-in GPU, or under 20 GB of memory |
| Records now say render scale, anti-aliasing and how the sky was drawn | `RunEnvironment` | everyone |

**What looks different, on built-in graphics only:** the sky's slow drift and the stars' twinkle stand still, and the
picture is a little softer. Prisms, trails, creatures, effects, physics and AI are untouched, and so is a PC with a
graphics card.

## Expected (estimate)

GPU 6 to 10 ms at 1080p, which is inside the 16.7 ms that 60 fps allows.

## Frame budget for new work on Skim Race

What held 59 fps on her laptop (Dec 24, 16:43), as a ceiling for a capture there at any intensity: **1.9 million
triangles, 430 draw calls, 8 ms of CPU work, 10 ms of GPU.** A new look that is a full-screen procedural shader does not
fit; one that is geometry and textures inside those numbers does.

## Retest

`Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Skim Race at 60 fps on built-in graphics". To measure the sky by itself, in
the diagnostics console during a race: `ab "sky live" "sky once" 20 4`.
