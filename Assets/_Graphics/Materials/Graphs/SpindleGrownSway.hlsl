#ifndef SPINDLE_GROWN_SWAY_INCLUDED
#define SPINDLE_GROWN_SWAY_INCLUDED

// Grown sway: the per-vertex wave of a GROWN creature (Tools/Build/fauna_kit: the Ray and its kin), and how
// that body answers its own turning.
//
// THE WAVE. SpindleSway.hlsl bends a spindle as ONE shear along its own z. That is right for a branch, a fin, a
// fish. A grown body is many limbs that each wave their own way (a wing ripples from shoulder to tip, its hind
// edge a beat behind its leading edge; a sleeve hangs from that wing and drifts with it), and the kit already
// knows, for every vertex, the wave it rides: an offset that is
//
//     SwaySin * sin(t) + SwayCos * cos(t)          t = Clock * Frequency + Phase
//
// (a sine part and a cosine part, so a limb's own wave ADDS to the wave of the limb it grows from and every
// vertex keeps its own amplitude, direction and lag with no per-vertex phase to evaluate). The kit bakes the two
// vectors into the mesh (fauna_kit/unity_port.py: TEXCOORD1.xyz and TEXCOORD2.xyz, in the body's own space and
// units), and this adds them. Zero per-frame CPU.
//
// THE TURN (Garrett, 2026-11-18: "its rotations just happen ... i want the wings to take on chiral movements
// that match their rotations"). A body that only rotates is a model on a stick. Three terms make the two sides
// of the body do DIFFERENT, mirrored things in a turn, each driven by the body's own angular velocity, which
// GrownLimbDriver measures, springs and hands to the renderer (per creature, a MaterialPropertyBlock):
//
//   Stroke   the OUTSIDE of a turn beats harder and the inside quieter: the wave is scaled by
//            1 + dot(Stroke, position.xy). The body rows itself round.
//   Twist    in a roll the hind edges deflect like ailerons, one side up and the other down:
//            a rotation about the body's x by Twist * position.x.
//   Bend     everything far from the heart LAGS the rotation and springs back: a rotation by Bend, scaled by
//            the distance from the heart (a wingtip by the full angle, a long tail by more, the heart not at all).
//
// The driver premultiplies all three by the body's size, so nothing here needs to know it. The position is the
// BODY's own space: unity_port.py keeps every cut piece's mesh in it.
//
// THE LEARNED TURN (Garrett, 2026-12-17: "the learned field balanced is perfect for the fauna"). A field trained on
// the fauna corpus (Tools/Build/fauna_kit/turn_field, FaunaTurnField.cs) bends the body so the head leads a turn and
// the rest follows its path. Every vertex carries eight basis numbers (TEXCOORD3, TEXCOORD4, baked by unity_port.py
// from the vertex's place on the body); GrownLimbDriver reads the body's turn history each frame and hands over the
// field's 6 x 8 weights A as twelve vectors. Row r of A dotted with the basis gives component r: the first three are a
// rotation vector, the last three a shift, both in body lengths about the body's centre:
//
//     q = (p - Centre) / Length       Out += Length * (rotate(q, w) - q + d)
//
// Length = 0 (the graph default, and every material unity_port.py does not write) switches it off exactly.
//
// Strength = 0 (the graph default) makes this an exact no-op: the whole offset is multiplied by it. That is
// what keeps every other mesh on SpindleGraph unchanged, whatever its TEXCOORD1 and TEXCOORD2 hold. And with the
// six turn inputs at 0 (their defaults, and what every renderer without a driver has) it is the wave alone.

void SpindleGrownSway_float(
    float3 PositionOS,   // object-space vertex position, after SpindleSway
    float3 SwaySin,      // TEXCOORD1.xyz - the sine part of this vertex's wave, object units
    float3 SwayCos,      // TEXCOORD2.xyz - the cosine part
    float  Clock,        // _PrismClock - the platform clock (PrismClock.Now)
    float  Phase,        // _Phase - Spindle.cs's per-spindle desync, 0..2pi
    float  Strength,     // _GrownSway - 0 = no grown sway at all, 1 = as authored
    float  Frequency,    // _GrownFrequency - radians per second
    float  BendX,        // _GrownBendX/Y/Z - the lag rotation (radians at the wingtip), over the body's reach
    float  BendY,
    float  BendZ,
    float  StrokeX,      // _GrownStrokeX/Y - how much harder the outside of the turn beats, over the body's reach
    float  StrokeY,
    float  Twist,        // _GrownTwist - the aileron deflection (radians at the wingtip), over the body's reach
    float4 TurnPhiA,     // TEXCOORD3 - the vertex's turn basis, numbers 0..3
    float4 TurnPhiB,     // TEXCOORD4 - numbers 4..7
    float  TurnLength,   // _GrownTurnLength - the body's length in object units; 0 = no learned turn
    float4 TurnCentre,   // _GrownTurnCentre - the body's centre in object units (xyz)
    float4 TurnA0, float4 TurnA1, float4 TurnA2, float4 TurnA3, float4 TurnA4, float4 TurnA5,     // _GrownTurnA0..11 -
    float4 TurnA6, float4 TurnA7, float4 TurnA8, float4 TurnA9, float4 TurnA10, float4 TurnA11,   // row r = A(2r), A(2r+1)
    out float3 Out)
{
    float t = Clock * Frequency + Phase;
    float3 p = PositionOS;

    float3 wave = (SwaySin * sin(t) + SwayCos * cos(t)) * max(0.0, 1.0 + StrokeX * p.x + StrokeY * p.y);
    float3 lag = cross(float3(BendX, BendY, BendZ), p) * length(p);
    float3 aileron = cross(float3(Twist * p.x, 0.0, 0.0), p);

    Out = p + Strength * (wave + lag + aileron);

    if (TurnLength > 0.0)
    {
        float3 q = (p - TurnCentre.xyz) / TurnLength;
        float3 w = float3(dot(TurnA0, TurnPhiA) + dot(TurnA1, TurnPhiB),
                          dot(TurnA2, TurnPhiA) + dot(TurnA3, TurnPhiB),
                          dot(TurnA4, TurnPhiA) + dot(TurnA5, TurnPhiB));
        float3 d = float3(dot(TurnA6, TurnPhiA) + dot(TurnA7, TurnPhiB),
                          dot(TurnA8, TurnPhiA) + dot(TurnA9, TurnPhiB),
                          dot(TurnA10, TurnPhiA) + dot(TurnA11, TurnPhiB));
        float th = sqrt(dot(w, w) + 1e-12);
        float3 k = w / th;
        float co = cos(th), si = sin(th);
        float3 r = q * co + cross(k, q) * si + k * (dot(k, q) * (1.0 - co));
        Out += TurnLength * (r - q + d);
    }
}

#endif
