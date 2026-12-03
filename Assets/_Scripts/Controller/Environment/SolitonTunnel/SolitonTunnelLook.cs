using System;
using UnityEngine;
using UnityEngine.Serialization;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// How a Soliton Tunnel LOOKS: a wormhole shown by bent space alone (Yash, 2026-12-03: "don't keep those glowy rings
    /// in the opening. Rather, the distortion itself should be an indication that there is a tunnel"). From outside its
    /// wall is clear bent space (the contour lens, breathing slowly) and each live mouth is a gravitational lens that
    /// shows the place round its other mouth (<see cref="FarView"/>); no ring of light is drawn. Riding it (Yash,
    /// 2026-12-03, after the first try: "It's too distorted inside the tunnel, we can make it more transparent ... like an
    /// underwater aquarium tunnel, just a refraction of tunnel's glass surface (can be little more jelly like)"): the
    /// camera looks out through clear glass (<see cref="InsideRefraction"/> and the fields beside it), the world shifted
    /// a little where you look along the wall, rippling slowly; the riders in the tube stay as they are. Leaving throws one ripple
    /// (<see cref="ExitPop"/>). One copy per <see cref="SolitonTunnelConfigSO"/>. Drawn by
    /// <see cref="SolitonTunnelLensPass"/> with <c>SolitonTunnel.shader</c> in one full-screen pass.
    /// Every field: <c>Docs/Shaders/WORMHOLE_SHADERS.md</c> §16, §17 and §19.
    /// </summary>
    [Serializable]
    public struct SolitonTunnelLook
    {
        [Tooltip("Space bent along the tube where you look through its wall (° per wall crossing). The main wormhole feel. " +
                 "0 = no bending.")]
        [Range(0f, 12f)] public float Bend;
        [Tooltip("The jelly lens at the wall's surface: how much the wall itself refracts (0 = none). Gives the liquid edge.")]
        [Range(0f, 1f)] public float Lens;
        [Tooltip("How far the bending reaches into the hollow, inward from the wall (× the local radius).")]
        [Range(0.02f, 0.5f)] public float WallInside;
        [Tooltip("How far the bending reaches out round the tube, outward from the wall (× the local radius).")]
        [Range(0.02f, 0.6f)] public float WallOutside;
        [Tooltip("The jelly breathing: how much the bend swells and eases along the tube (0 = still, 1 = from none to double).")]
        [Range(0f, 1f)] public float Wobble;
        [Tooltip("...swells along the tube's visible length (fewer = calmer, broader).")]
        [Range(0.5f, 6f)] public float WobbleWaves;
        [Tooltip("...breaths per second (capped by Comfort's Max wobble speed).")]
        [Range(0f, 1f)] public float WobbleSpeed;
        [Tooltip("A clear, faint edge light where your view grazes the wall, along the tube. It fades out toward each " +
                 "opening, so it never circles a mouth.")]
        [Range(0f, 0.5f)] public float Rim;
        [Tooltip("...how tight to the silhouette (higher = thinner).")]
        [Range(1f, 8f)] public float RimTightness;
        [Tooltip("The main light's glint off the jelly wall, along the tube (none at an opening).")]
        [Range(0f, 1f)] public float Glint;
        [Tooltip("A faint glow of the wall itself, by how much of it you look through (additive).")]
        [Range(0f, 0.2f)] public float Glow;

        [Header("Mouth: gravitational lens (from outside)")]
        [Tooltip("How hard each live mouth bends the world round it (0 = off). The bending is what shows a mouth is there: " +
                 "no ring of light is drawn.")]
        [Range(0f, 1f)] public float MouthLens;
        [Tooltip("The lens's reach (× the mouth's radius): the visible, flared size of the mouth. Wider = a bigger mouth.")]
        [Range(1f, 4f)] public float MouthFlare;
        [Tooltip("How dark the throat's core reads (0 = clear; a hint makes the mouth read as a hole).")]
        [Range(0f, 1f)] public float MouthShadow;
        [Tooltip("How much a mouth shows the place round its OTHER mouth inside its lens (0 = the local scene turned " +
                 "over; 1 = a clear way through). The far side is the same picture, sampled round the far mouth: no " +
                 "second camera.")]
        [Range(0f, 1f)] public float FarView;

        [Header("Throat: a clear glass tube, like an aquarium tunnel (from inside)")]
        [Tooltip("Riding: how far the tube's glass shifts the world behind it, where you look along the wall (× the " +
                 "tube's radius on screen; where the wall faces you it hardly shifts at all). 0 = no glass, the plain " +
                 "world. Scaled by Comfort.")]
        [Range(0f, 0.5f)] public float InsideRefraction;
        [Tooltip("Riding: the jelly - how deep the slow ripples in the glass are (× the tube's radius on screen; 0 = " +
                 "still glass). Scaled by Comfort.")]
        [Range(0f, 0.5f)] public float InsideStretch;
        [Tooltip("...the length of one ripple along the tube (u). They stand still in the tube, so they stream past as " +
                 "you ride: shorter reads as faster, and is harder on the eyes.")]
        [Range(10f, 200f)] public float InsideWaveLength;
        [Tooltip("...and they also drift along the tube at this many waves per second (capped by Comfort's Max flow speed).")]
        [Range(0f, 2f)] public float InsideFlow;
        [Tooltip("Riding: how far the glass turns the world round the tube half way down it (0 = straight). Scaled by Comfort.")]
        [Range(0f, 0.5f)] public float InsideSwirl;
        [Tooltip("Riding: over this distance ahead (u) the glass comes to look thick where you look along it, so the far " +
                 "wall dims a little and takes the tube's tint. Shorter is a thicker-looking tube.")]
        [Range(20f, 600f)] public float InsideFog;
        [Tooltip("Riding: a faint film of the tube's tint where the glass looks thick (0 = clear). It gives the tube a " +
                 "shape where the world behind it is empty.")]
        [Range(0f, 0.3f)] public float InsideFilm;
        [Tooltip("Riding: a rider in the tube stays in sight, as it is, inside a sphere of this radius round its hull " +
                 "(u). Too small clips the hull's tail; too large keeps a patch of plain world round it.")]
        [Range(2f, 20f)] public float InsideHullRadius;
        [Tooltip("Leaving a tube throws one ripple out from the middle of the screen (0 = none). Scaled by Comfort.")]
        [Range(0f, 0.3f)] public float ExitPop;

        /// <summary>Anything to draw at <paramref name="intensity"/> (the comfort master): bending, a far view, the
        /// throat, or light on the wall.</summary>
        public bool Visible(float intensity) =>
            intensity > 0f && (Bend > 0f || Lens > 0f || MouthLens > 0f) ||
            Rim > 0f || Glint > 0f || Glow > 0f || FarView > 0f || InsideRefraction > 0f || InsideFilm > 0f;

        /// <summary>A formed tunnel's look: the clear contour lens on its wall (bend 3°, glass 0.139), a strong
        /// gravitational lens at its flared mouths with the far side in it, and clear jelly glass to ride through.</summary>
        public static readonly SolitonTunnelLook TunnelDefault = new()
        {
            Bend = 3f, Lens = 0.139f, WallInside = 0.1f, WallOutside = 0.2f,
            Wobble = 0.15f, WobbleWaves = 1.5f, WobbleSpeed = 0.12f,
            Rim = 0.04f, RimTightness = 4f, Glint = 0.2f, Glow = 0.01f,
            MouthLens = 0.6f, MouthFlare = 2f, MouthShadow = 0.35f, FarView = 0.9f,
            InsideRefraction = 0.12f, InsideStretch = 0.04f, InsideWaveLength = 45f, InsideFlow = 0.4f, InsideSwirl = 0.02f,
            InsideFog = 300f, InsideFilm = 0.03f, InsideHullRadius = 8f, ExitPop = 0.08f,
        };

        /// <summary>A Soliton Network channel's look: the same wormhole, its many mouths a little softer.</summary>
        public static readonly SolitonTunnelLook NetworkDefault = new()
        {
            Bend = 3f, Lens = 0.139f, WallInside = 0.1f, WallOutside = 0.2f,
            Wobble = 0.15f, WobbleWaves = 1.5f, WobbleSpeed = 0.12f,
            Rim = 0.04f, RimTightness = 4f, Glint = 0.2f, Glow = 0.01f,
            MouthLens = 0.45f, MouthFlare = 1.8f, MouthShadow = 0.3f, FarView = 0.75f,
            InsideRefraction = 0.1f, InsideStretch = 0.035f, InsideWaveLength = 36f, InsideFlow = 0.4f, InsideSwirl = 0.015f,
            InsideFog = 240f, InsideFilm = 0.03f, InsideHullRadius = 8f, ExitPop = 0.06f,
        };
    }

    /// <summary>
    /// How a tube looks while you RIDE it (your camera inside it): the comfort side of the look. One copy per
    /// <see cref="SolitonTunnelConfigSO"/>.
    /// </summary>
    [Serializable]
    public struct SolitonTunnelRideView
    {
        [Tooltip("Inside: the bend and the jelly lens × this (1 = as seen from outside; lower is calmer to ride).")]
        [Range(0f, 1f)] public float InsideBend;
        [Tooltip("Inside: the breathing × this (lower is calmer to ride).")]
        [Range(0f, 1f)] public float InsideWobble;
        [Tooltip("Inside: the middle of the screen is kept still out to this radius (× the screen's height; 0 = off). " +
                 "Keeps where you are heading steady.")]
        [Range(0f, 0.5f)] public float SteadyCentre;

        public static readonly SolitonTunnelRideView Default = new() { InsideBend = 0.5f, InsideWobble = 0.5f, SteadyCentre = 0.2f };
    }

    /// <summary>The comfort master over a Soliton Tunnel's look, so nobody riding one feels sick.</summary>
    [Serializable]
    public struct SolitonTunnelComfort
    {
        [Tooltip("Distortion intensity: scales every bend, lens, breath and stretch. 0 = clear, nothing moves (the edge light " +
                 "and glint stay); 1 = the authored look.")]
        [Range(0f, 1f)] public float DistortionIntensity;
        [Tooltip("No tube breathes faster than this (breaths per second), whatever its look says.")]
        [Range(0f, 0.5f)] public float MaxWobbleSpeed;
        [Tooltip("The throat's warp never streams faster than this (per second), whatever its look says.")]
        [FormerlySerializedAs("MaxPulseSpeed")]
        [Range(0f, 2f)] public float MaxFlowSpeed;

        public static readonly SolitonTunnelComfort Default = new() { DistortionIntensity = 1f, MaxWobbleSpeed = 0.25f, MaxFlowSpeed = 1f };
    }
}
