using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Spearline's intro rung (SPEARLINE.md section 3b, 2026-12-21): on I1 the rivals fuel their ramp only at the seals
    /// (the sword hand rests off them and the refuel detour stands down), while the fuel hedges stay laid for the pilot
    /// who finds the swing. From I2 the AI's hand and refuel detour are its own again.
    /// </summary>
    public class SpearlineIntroRungTests
    {
        [Test]
        public void Only_the_intro_rung_keeps_the_rivals_off_the_hedges()
        {
            Assert.IsTrue(SpearlineController.RivalsFuelOnlyAtSeals(1), "I1: rivals fuel only at the seals");
            for (int rung = 2; rung <= 4; rung++)
                Assert.IsFalse(SpearlineController.RivalsFuelOnlyAtSeals(rung), $"I{rung}: the hand is the AI's own");
        }

        [Test]
        public void Out_of_range_rungs_clamp_like_the_rest_of_the_mode()
        {
            Assert.IsTrue(SpearlineController.RivalsFuelOnlyAtSeals(0), "below I1 reads as I1");
            Assert.IsFalse(SpearlineController.RivalsFuelOnlyAtSeals(9), "above I4 reads as I4");
        }

        [Test]
        public void The_intro_rung_still_lays_fuel_hedges_for_the_pilot()
        {
            var settings = HeadlongCircuitSettings.ForIntensity(1);
            settings.RingRadius = SpearlineSeals.ForIntensity(1).MouthRadius;
            settings.InnerRadius = 480f;
            settings.OuterRadius = 1080f;
            settings.FirstGateDirection = Vector3.up;
            foreach (int seed in new[] { 1, 2, 3, 101 })
            {
                var lap = HeadlongCircuit.Generate(seed, settings);
                var sealedRings = SpearlineSeals.SealedRings(lap, SpearlineSeals.ForIntensity(1));
                var parts = new List<SpearlineGardenPart>();
                SpearlineGarden.Lay(lap, sealedRings, SpearlineGarden.ForIntensity(1), parts);
                Assert.IsTrue(parts.Exists(p => !p.Pillar), $"seed {seed}: I1 lays no fuel hedge");
            }
        }
    }
}
