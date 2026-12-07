### membrane-frustum-cull: CapsuleMembrane draws each camera only the capsules its frustum can touch (order kept, conservative spheres) -> **PASS**

| API | GPU (FrameTimingManager) A ms | B ms | B lower in | Screen px different |
|---|---|---|---|---|
| editor | 1.2698 | 1.0701 | 96 % of frames | 0 |
| editor state_centre | 1.2314 | 1.0557 | 93 % of frames | 0 |

Reasons:
