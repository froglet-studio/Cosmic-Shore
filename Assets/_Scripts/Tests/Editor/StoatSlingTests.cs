using System.IO;
using System.Text.RegularExpressions;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Stoat's slingshot, the SWING (<c>R_VesselActions/STOAT.md</c>, <c>STOAT_DIPOLE.md</c> §1b): the pure arithmetic of
    /// a squeeze and a swing, and the shipped registration set read as text — the prefab, its bindings, the map and the two
    /// spawn lists — so a drift in any of them fails here rather than as a hull that spawns nothing. The catch orbit, the
    /// aimed exit, the trampoline, the skim sling, the crystal style and the field dipole were deleted on 2026-11-21; the
    /// tests at the end fail if any of them comes back. The offline twin is <c>Tools/Build/author_stoat_assets.py --check</c>.
    /// </summary>
    [TestFixture]
    public class StoatSlingTests
    {
        const string Prefab = "Assets/_Prefabs/Spacevessels/Stoat.prefab";
        const string Map = "Assets/Resources/ElementalAbilityMaps/Stoat.asset";
        const string Container = "Assets/_SO_Assets/Vessel Prefab Container.asset";
        const string NetworkPrefabs = "Assets/DefaultNetworkPrefabs.asset";
        const string PrefabGuid = "599b396ff054448db5bccc9307dfb4c9";
        const string RootTransform = "5928382658856804067";
        static string StoatClass => ((int)VesselClassType.Stoat).ToString();

        static string Read(string path)
        {
            Assert.IsTrue(File.Exists(path), $"{path} is missing.");
            return File.ReadAllText(path).Replace("\r\n", "\n");
        }

        // ------------------------------------------------------------------ the squeeze

        [Test]
        public void Hold01_IsTheTriggersTravelOnAGamepad()
        {
            Assert.AreEqual(0.35f, StoatSlingMath.Hold01(0.35f, 10f, hasAnalogTriggers: true, rampSeconds: 1f, autopilot: false, autopilotHold01: 0.5f), 1e-6f);
            Assert.AreEqual(1f, StoatSlingMath.Hold01(7f, 0f, true, 1f, false, 0.5f), 1e-6f, "clamped to 1");
        }

        [Test]
        public void Hold01_RampsWithHoldTimeWithoutAnalogTriggers()
        {
            // A keyboard writes a binary 1 into the analog field; the ramp must ignore it.
            Assert.AreEqual(0.5f, StoatSlingMath.Hold01(1f, 0.6f, false, 1.2f, false, 0.5f), 1e-6f);
            Assert.AreEqual(1f, StoatSlingMath.Hold01(1f, 5f, false, 1.2f, false, 0.5f), 1e-6f, "clamped at the ramp");
            Assert.AreEqual(1f, StoatSlingMath.Hold01(0f, 0f, false, 0f, false, 0.5f), 1e-6f, "no ramp = full squeeze");
        }

        [Test]
        public void Slingshot_TheDeeperSqueezeThrowsHarder()
        {
            Assert.AreEqual(15f, StoatSlingMath.SlingBoost(60f, 0f, 0.25f, 0.9f), 1e-4f);
            Assert.AreEqual(54f, StoatSlingMath.SlingBoost(60f, 1f, 0.25f, 0.9f), 1e-4f);
        }

        [Test]
        public void Peak_KeepsTheDeepestSqueezeThroughTheLetGo()
        {
            // A real trigger let go from full travel: the samples sweep back down before the release
            // edge (deadzone 0.05). The pair must be slung at the full squeeze, not the last sample.
            float peak = 0f;
            foreach (float sample in new[] { 0.2f, 0.7f, 1f, 1f, 0.8f, 0.45f, 0.15f, 0.06f })
                peak = StoatSlingMath.Peak(peak, sample);
            Assert.AreEqual(1f, peak, 1e-6f);
            Assert.AreEqual(0.4f, StoatSlingMath.Peak(0.4f, 0.1f), 1e-6f, "a lighter sample never shrinks the hold");
            Assert.AreEqual(1f, StoatSlingMath.Peak(0f, 3f), 1e-6f, "clamped to 1");
        }

        [Test]
        public void Hold01_AutopilotTakesItsFixedSqueeze()
        {
            Assert.AreEqual(0.5f, StoatSlingMath.Hold01(1f, 99f, true, 1f, autopilot: true, autopilotHold01: 0.5f), 1e-6f);
        }

        // ------------------------------------------------------------------ the registration set

        [Test]
        public void Enum_StoatIsFifteenAndOnTheToyRoster()
        {
            Assert.AreEqual(15, (int)VesselClassType.Stoat);
            CollectionAssert.Contains(ToyVesselRoster.Default, VesselClassType.Stoat);
        }

        [Test]
        public void Prefab_ClaimsTheStoatClassWithItsOwnNetcodeIdentity()
        {
            string text = Read(Prefab);
            var types = Regex.Matches(text, @"  vesselType: (-?\d+)\n");
            Assert.AreEqual(1, types.Count, "exactly one VesselStatus");
            Assert.AreEqual(StoatClass, types[0].Groups[1].Value, "vesselType is the prefab's ADDRESS (CONTRACT.md §1)");
            StringAssert.Contains("  m_Name: Stoat\n", text);
            StringAssert.DoesNotContain("  _name: Squirrel\n", text);

            string squirrel = Read("Assets/_Prefabs/Spacevessels/Squirrel.prefab");
            string Hash(string t) => Regex.Match(t, @"  GlobalObjectIdHash: (\d+)\n").Groups[1].Value;
            Assert.AreNotEqual(Hash(squirrel), Hash(text), "a disk copy keeps the donor's GlobalObjectIdHash and Netcode keys both prefabs on one entry");
            StringAssert.Contains("  InScenePlacedSourceGlobalObjectIdHash: 0\n", text);
        }

        [Test]
        public void Prefab_BindsRTToTheHole_XToTheHold_AndNothingOfTheSlingToLTOrB()
        {
            string text = Read(Prefab);
            string block = Regex.Match(text, @"  _gamepadActionOverrides:\n(?:.*\n)*?(?=  _onButtonPressed:)").Value;
            Assert.IsNotEmpty(block, "gamepad override block");
            // Yash, 2026-12-10 (Docs/Stoat/CONTROLS_PLAN.md): ONE trigger. RT places the hole at the reticle; LT carries
            // nothing of the sling (the neck latch binds it, Docs/Stoat/CHARGE_PLAN.md).
            StringAssert.Contains("  - InputEvent: 1\n    ShipActions:\n    - {fileID: 11400000, guid: 012d65baf31c49c496d38975eba8c0be, type: 2}\n" +
                                  "  - InputEvent: 6\n", block, "RT → the hole alone");
            StringAssert.Contains("  - InputEvent: 6\n    ShipActions:\n    - {fileID: 11400000, guid: 9b50ea11259b4b1aa750eea7f1d7f781, type: 2}\n", block, "X → StoatHoldAction");
            StringAssert.DoesNotContain("guid: 5c382e0def5b45d7b1230d75e8be082b", text, "StoatSlingLeftAction is bound again: the sling has one trigger");
            foreach (var guid in new[] { "9eacf723b796418caecfe237336b9985", "62ce60a32bef4c70b42fd1f7cd9896ff", "f05e7ded817a4670bb78832c9c879566" })
                StringAssert.DoesNotContain($"guid: {guid}, type: 2}}\n", block, $"{guid} (a dipole or the mode switch) is still bound");
            StringAssert.DoesNotContain("  - InputEvent: 7\n", block, "B is bound");
            // On a phone the same entries (the owner, 2026-10-21: "the stoat should join the mobile fleet"; STOAT.md "On a phone").
            string touch = Regex.Match(text, @"  _touchActionOverrides:\n(?:.*\n)*?(?=  _gamepadActionOverrides:)").Value;
            Assert.AreEqual(block.Substring(block.IndexOf('\n') + 1), touch.Substring(touch.IndexOf('\n') + 1),
                "the touch overrides carry exactly the gamepad's entries");
            // No DriftActionSO is bound, so the trigger analog the transformer still reads never drifts.
            StringAssert.DoesNotContain("guid: aa095c07c8cd0374698884d1a44dbdec", text, "the Squirrel's drift action must not ride the Stoat's triggers");
            // One-thumb flight on the Stoat's own clock: its own transformer, not the scalar single-stick one.
            StringAssert.Contains("  m_Script: {fileID: 11500000, guid: 56e62e87a26d4cdfa61577cc8346fdef, type: 3}\n", text, "StoatVesselTransformer");
        }

        [Test]
        public void Prefab_CarriesBothExecutorsInTheRegistry()
        {
            string text = Read(Prefab);
            StringAssert.Contains("m_Script: {fileID: 11500000, guid: cf82f131a8df416cb205ab8055108b82, type: 3}", text, "StoatSlingExecutor");
            StringAssert.Contains("  config: {fileID: 11400000, guid: e79a09360967428cb727002bd123383a, type: 2}\n", text, "the executor's config");
            string registry = Regex.Match(text, @"--- !u!114 &9105512684531825410\n(?:.*\n)*?  _executors:\n((?:  - \{fileID: -?\d+\}\n)+)").Groups[1].Value;
            StringAssert.Contains("  - {fileID: 5137264980012345601}\n", registry, "sling executor registered");
            StringAssert.Contains("  - {fileID: 5137264980012345602}\n", registry, "stop executor registered");
            // The stop is the Sparrow's: its own prism controller, the fleet's shared channels.
            StringAssert.Contains("  stationaryModeChanged: {fileID: 11400000, guid: 0b48e834efdbe654ca3c7df60370ea3f, type: 2}\n", text);
            StringAssert.Contains("  OnMiniGameTurnEnd: {fileID: 11400000, guid: 498a06d44bde9184f985c938c803b2a1, type: 2}\n", text);
            // Stage 6: the mode switch and the ripple.
            StringAssert.Contains("  - {fileID: 5137264980012345605}\n", registry, "mode executor registered");
            StringAssert.Contains("  - {fileID: 5137264980012345606}\n", registry, "the neck latch's executor registered (the retired ripple's slot, 2026-12-10)");
            StringAssert.Contains("  config: {fileID: 11400000, guid: f05e7ded817a4670bb78832c9c879566, type: 2}\n", text, "the mode executor's config");
            StringAssert.Contains("  config: {fileID: 11400000, guid: c3b3cbe7f99e4823a2ffde27b3f5926e, type: 2}\n", text, "the latch executor's config");
            StringAssert.DoesNotContain("guid: 1712753ee2d34c6294526e3c58d4b197", text, "the retired StoatRippleExecutor is back on the prefab");
            // The field dipole's executor was deleted on 2026-11-21: nothing on the prefab names it.
            StringAssert.DoesNotContain("guid: 6eee000b02734120a5138fb645997915", text, "StoatDipoleExecutor is back on the prefab");
            StringAssert.DoesNotContain("5137264980012345603", text, "the dipole executor's component is still referenced");
        }

        [Test]
        public void Prefab_IsItsOwnVessel_NothingOfTheSquirrelLeft()
        {
            string text = Read(Prefab);
            StringAssert.DoesNotContain("Squirrel", text, "a Squirrel name survives in the prefab");
            foreach (var (guid, what) in new[]
                     {
                         ("5db69771d02b4c24ca00998adf318137", "the Squirrel model"),
                         ("c1572db06ad4244469ad3f25d86940b8", "SquirrelHUDVariant"),
                         ("002a4e51f3b840e3b397dac7b84f1a9a", "SquirrelHUDController"),
                         ("2b0d487de1554acfad93a158ddac3874", "SquirrelVesselTelemetry"),
                         ("3c3fc507fffc4f5e86ab043ee7543cd2", "the Squirrel's camera settings"),
                         ("769c65db9958c064485be49a2183f263", "the Squirrel's vessel container"),
                         ("643af834f1bcd9946903ac2c71d6d8ff", "the Squirrel's skimmer container"),
                     })
                StringAssert.DoesNotContain(guid, text, $"still references {what}");
            StringAssert.Contains("guid: 1f9b41e6fa58494599674753191b495b", text, "the HUD is StoatHUDVariant");
            StringAssert.Contains("  settings: {fileID: 11400000, guid: 2fb2a0bb0eaf4bd1863fdf55490fa869, type: 2}\n", text, "StoatCameraSettingsSO");
            StringAssert.Contains("  m_Name: StoatBody\n", text, "the Stoat's own hit box");
            StringAssert.Contains("  m_Name: StoatHitbox\n", text, "the Stoat's own trigger volume");
        }

        [Test]
        public void Map_DeclaresAllFourAbilitiesAndTheirLevelFives()
        {
            string text = Read(Map);
            StringAssert.Contains($"  vesselClass: {StoatClass}\n", text);
            string Entry(int element) => Regex.Match(text, $@"  - Element: {element}\n(?:    .*\n)*?    UpgradeDescription: .*\n").Value;
            string charge = Entry(1), mass = Entry(2), space = Entry(3), time = Entry(4);
            StringAssert.StartsWith("  - Element: 3\n    AbilityLabel: Catch Orbit\n", space);
            StringAssert.Contains("    Input: 1\n", space, "the hole is on RT (one trigger since 2026-12-10)");
            StringAssert.Contains("    UpgradeLabel: Accretion\n", space);
            StringAssert.StartsWith("  - Element: 4\n    AbilityLabel: Timed Slingshot\n", time);
            StringAssert.Contains("    Input: 0\n", time, "the warp is passive; X's hold sits outside the four abilities");
            StringAssert.Contains("    UpgradeLabel: Chain\n", time, "Time 5 is Chain (Yash, 2026-12-04); Foresight was deleted 2026-11-21");
            StringAssert.StartsWith("  - Element: 1\n    AbilityLabel: Neck Bite\n", charge, "Charge is the neck latch (2026-12-10)");
            StringAssert.Contains("    Input: 2\n", charge, "the latch is on LT");
            StringAssert.Contains("    UpgradeLabel: Big Game\n", charge);
            StringAssert.StartsWith("  - Element: 2\n    AbilityLabel: Heavy Hole\n", mass, "Mass is the swing hole's weight (2026-12-04)");
            StringAssert.Contains("    Input: 0\n", mass, "passive: nothing on B since Mass mode was removed");
            StringAssert.Contains("    UpgradeLabel: Neutron Star\n", mass, "Mass 5 is the super-shielded stone (Yash, 2026-12-10)");
            Assert.AreEqual(4, Regex.Matches(text, @"  - Element: \d\n").Count, "one entry per element");
            StringAssert.DoesNotContain("open design slot", text, "every ability is designed");
        }

        [Test]
        public void Prefab_IsOnBothSpawnLists()
        {
            // _shipPrefabs is a Transform[]: it names the root TRANSFORM, as every hull's entry does.
            StringAssert.Contains($"  - {{fileID: {RootTransform}, guid: {PrefabGuid}, type: 3}}\n", Read(Container), "Vessel Prefab Container");
            StringAssert.Contains($"    Prefab: {{fileID: 6417075533431866457, guid: {PrefabGuid}, type: 3}}\n", Read(NetworkPrefabs), "DefaultNetworkPrefabs");
            StringAssert.Contains($"guid: {PrefabGuid}", Read(Prefab + ".meta"));
        }

        // ------------------------------------------------------------------ the swing's warp (studio dpWarp, 2026-10-14)

        [Test]
        public void CatchWarp_IsTheFieldsBoostScaledByTheShare()
        {
            var config = ScriptableObject.CreateInstance<StoatSlingConfigSO>();
            try
            {
                // the shipped share, 1.15 (the studio's dpWarp): the field's ×3 becomes 1 + 2 × 1.15 = 3.3
                Assert.AreEqual(3.3f, config.CatchWarpTarget(3f), 1e-4f);
                Assert.AreEqual(1f, config.CatchWarpTarget(1f), 1e-6f, "no field boost, no swing warp");
                Assert.AreEqual(1f, config.CatchWarpTarget(0.5f), 1e-6f, "a boost below 1 never slows the clock");
                Assert.IsTrue(config.CatchWarpFromPress, "the warp starts at the press (studio dpWarpHeld 1)");
            }
            finally { Object.DestroyImmediate(config); }
        }

        [Test]
        public void CatchWarp_RisesWhileHeldAndFadesAfter_TheFieldsOwnStep()
        {
            // StoatDipoleMath.StepBoost is the one rule both modes run: rise toward the target while warped, fade after.
            float b = 1f;
            for (int i = 0; i < 120; i++) b = StoatDipoleMath.StepBoost(b, true, 3.3f, 20f, 0.6f, 1f / 60f);
            Assert.AreEqual(3.3f, b, 0.01f, "two seconds held reaches the swing's target");
            for (int i = 0; i < 36; i++) b = StoatDipoleMath.StepBoost(b, false, 3.3f, 20f, 0.6f, 1f / 60f);
            Assert.AreEqual(1f + 2.3f * Mathf.Exp(-1f), b, 0.02f, "one fade time after the release, 1/e of the warp is left");
        }

        [Test]
        public void Asset_ShipsTheStudiosPace()
        {
            var text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            // 0.8 since 2026-12-10 (Yash: "slow down ... vessel overall speed"); 1.15 before.
            StringAssert.Contains("  catchWarpShare: 0.8\n", text, "the feel pass");
            StringAssert.Contains("  catchWarpFromPress: 1\n", text, "studio dpWarpHeld");
        }

        [Test]
        public void Keyboard_BIsT_TheStudiosKeyToo()
        {
            // R is the Vessel Studio's reset; the Stoat's mode switch (Button2Action, pad B) is T in both (2026-10-14).
            foreach (var path in new[] { "Assets/_Scripts/Controller/IO/KeyboardInputStrategy.cs", "Assets/_Scripts/Controller/IO/SingleStickMouseInputStrategy.cs" })
            {
                var src = Read(path);
                StringAssert.DoesNotContain("rKey", src, $"{path}: Button2 left R");
                StringAssert.Contains("tKey", src, $"{path}: Button2 is T");
            }
            StringAssert.Contains("  - binding: 3\n    padGlyph: {fileID: 21300000, guid: b611b9e51b8b5f14b9d9dc8dd392fc60, type: 3}\n    padGlyphHeld: {fileID: 0}\n    padLabel: B\n    keyboardLabel: T\n",
                Read("Assets/Resources/ControlGlyphSet.asset"), "the B chip reads T");
        }

        // ------------------------------------------------------------------ one mode (2026-11-02: Mass and Gate removed)

        [Test]
        public void TheStoatFliesTimeModeOnly()
        {
            var go = new GameObject("StoatModeProbe");
            try
            {
                var mode = go.AddComponent<StoatModeExecutor>();
                Assert.AreEqual(StoatModeExecutor.Mode.Time, mode.Current);
                Assert.IsTrue(mode.UsesOrbit);
                Assert.IsFalse(mode.IsMassMode);
                Assert.AreEqual(1, (int)StoatModeExecutor.Mode.Time, "recorded in flights: never renumber");
            }
            finally { Object.DestroyImmediate(go); }
        }

        [Test]
        public void Hud_TheModeCardShowsAnIconPerMode()
        {
            var text = Read("Assets/_Prefabs/UI Elements/VesselHUD/StoatHUDVariant.prefab");
            foreach (var (field, guid) in new[]
                     {
                         ("massModeIcon", "707ac0afea37451ef31b5be8eb09cdb2"),
                         ("timeModeIcon", "fb6ff66c748d7560d236e89894823447"),
                     })
            {
                StringAssert.Contains($"  {field}: {{fileID: 21300000, guid: {guid}, type: 3}}\n", text, field);
                Assert.IsTrue(File.Exists(AssetDatabasePathOf(guid)), $"{field}'s sprite is missing");
            }
        }

        static string AssetDatabasePathOf(string guid)
        {
            foreach (var meta in Directory.GetFiles("Assets/_Graphics/Icons/AbilityIcons/Stoat", "*.png.meta"))
                if (File.ReadAllText(meta).Contains($"guid: {guid}")) return meta.Substring(0, meta.Length - ".meta".Length);
            return "";
        }

        [Test]
        public void Mass_IsTheLaunchsPower_AndArmouredWakeIsGone()
        {
            var text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            var power = Regex.Match(text, @"  launchPower:\n(?:    .*\n)+").Value;
            StringAssert.Contains("    Min: 1\n", power);
            StringAssert.Contains("    Max: 2.5\n", power);
            StringAssert.Contains("    element: 2\n", power, "Mass");
            // Armoured Wake (the trail shielded after a swing) was Mass 5 until 2026-12-10; Neutron Star replaced it.
            StringAssert.DoesNotContain("massUpgradeShieldsLaunchTrail", text);
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.DoesNotContain("ForceShielded", exec, "the Stoat no longer shields its trail");
            StringAssert.DoesNotContain("_launchShieldUntil", exec);
        }

        // ------------------------------------------------------------------ the stone (Yash, 2026-12-10, Docs/Stoat/MASS_PLAN.md)

        [Test]
        public void ASuperShieldedStone_Is45PercentOfTheRule_AndAShieldedOneIsNot()
        {
            // Yash, 2026-12-12: "those super shielded prisms are so big, they need to be reduced by 60%"; then the
            // 2026-12-19 rebalance (Yash and Caleb's Brood Rush playtests; Yash chose the measured middle point) cut the
            // stones to about 1/11 of their volume.
            const float zero = 1f, per = 0.1f, min = 0.5f, max = 2.5f, super = 0.45f;
            Assert.AreEqual(1.4f, StoatSlingMath.StoneScale(4, zero, per, min, max), 1e-4f, "Mass 4, the largest shielded stone: untouched by the super scale");
            Assert.AreEqual(0.675f, StoatSlingMath.StoneScale(5, zero, per, min, max) * super, 1e-4f, "Mass 5, the smallest Neutron Star stone (1.21 before)");
            Assert.AreEqual(0.9f, StoatSlingMath.StoneScale(10, zero, per, min, max) * super, 1e-4f, "Mass 10 (1.82 before)");
            Assert.AreEqual(1.125f, StoatSlingMath.StoneScale(15, zero, per, min, max) * super, 1e-4f, "the most (2.24 before)");
            Assert.AreEqual(0.45f, StoatSlingMath.StoneScale(0, zero, per, min, max) * super, 1e-4f, "the omni crystal's super prism at Mass 0 (0.6 before)");

            StringAssert.Contains("  superStoneScale: 0.45\n", Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset"));
            StringAssert.Contains("if (config.StoneShield(_status) == SeedWallActionSO.ShieldMode.SuperShield) scale *= config.SuperStoneScale;",
                Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs"), "only the super-shielded stone is scaled");
            StringAssert.Contains("if (_config.PrismUsesStoneScale && slingConfig) scale *= slingConfig.SuperStoneScale;",
                Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/StoatOmniHunt.cs"), "the omni crystal's super prism follows the same number");
        }

        [Test]
        public void Stone_IsLinearInMassPetals_AndClamped()
        {
            // 2026-12-19 (Yash and Caleb, Brood Rush playtests): "far too big; make them about 100x smaller". 1/100 of the
            // volume (0.6 + 0.04 a petal, most 1.2) measured the Stoat the weakest builder, so Yash chose the measured
            // middle point. The stone's scale is uniform on three axes, so its VOLUME (what the books score) goes with
            // the cube: the most went 5.6 -> 2.5 (x175.6 -> x15.6 of the base slab, 1/11), Mass 10 4.55 -> 2.0 (1/12).
            const float zero = 1f, per = 0.1f, min = 0.5f, max = 2.5f;
            Assert.AreEqual(1f, StoatSlingMath.StoneScale(0, zero, per, min, max), 1e-5f, "Mass 0: the base slab itself (1.5 before)");
            Assert.AreEqual(1.5f, StoatSlingMath.StoneScale(5, zero, per, min, max), 1e-5f, "Mass 5 (3.025 before)");
            Assert.AreEqual(2f, StoatSlingMath.StoneScale(10, zero, per, min, max), 1e-5f, "Mass 10 (4.55 before)");
            Assert.AreEqual(2.5f, StoatSlingMath.StoneScale(15, zero, per, min, max), 1e-5f, "Mass 15 is the most");
            Assert.AreEqual(2.5f, StoatSlingMath.StoneScale(40, zero, per, min, max), 1e-5f, "and nothing passes it");
            float was = 5.6f * 5.6f * 5.6f, now = 2.5f * 2.5f * 2.5f;
            Assert.AreEqual(11.2f, was / now, 0.1f, "the largest stone holds about 1/11 of the volume it did");
            Assert.AreEqual(0.5f, StoatSlingMath.StoneScale(0, 0.2f, per, min, max), 1e-5f, "never under the least");
            Assert.AreEqual(1f, StoatSlingMath.StoneScale(-3, zero, per, min, max), 1e-5f, "no negative petals");
            // Each petal adds the same.
            for (int petals = 0; petals < 10; petals++)
                Assert.AreEqual(per, StoatSlingMath.StoneScale(petals + 1, zero, per, min, max) - StoatSlingMath.StoneScale(petals, zero, per, min, max), 1e-5f);
        }

        [Test]
        public void Stone_OnlyAHoleThatFedLeavesOne()
        {
            Assert.IsFalse(StoatSlingMath.LeavesStone(0, 3), "an empty swing leaves no litter");
            Assert.IsFalse(StoatSlingMath.LeavesStone(2, 3));
            Assert.IsTrue(StoatSlingMath.LeavesStone(3, 3), "at the least");
            Assert.IsTrue(StoatSlingMath.LeavesStone(40, 3));
            Assert.IsFalse(StoatSlingMath.LeavesStone(0, 0), "a least of 0 still needs one swallowed prism");
            Assert.IsTrue(StoatSlingMath.LeavesStone(1, 0));
        }

        [Test]
        public void Stone_IsSuperShieldedOnlyAtMassFive_WithTheSwitchOn()
        {
            Assert.AreEqual(SeedWallActionSO.ShieldMode.Shield, StoatSlingConfigSO.StoneShield(true, false), "below Mass 5");
            Assert.AreEqual(SeedWallActionSO.ShieldMode.Shield, StoatSlingConfigSO.StoneShield(false, true), "the switch off");
            Assert.AreEqual(SeedWallActionSO.ShieldMode.SuperShield, StoatSlingConfigSO.StoneShield(true, true), "Neutron Star");
            string config = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Data Containers/StoatSlingConfigSO.cs");
            StringAssert.Contains("return StoneShield(massUpgradeSuperStone, abilities && abilities.IsUpgradeActive(Element.Mass));", config,
                "the replicated unlock bit, so every peer lays the same tier");
        }

        [Test]
        public void Stone_ShipsYashsNumbers_AndIsLaidWhenTheFadeEnds_NeverOnADrop()
        {
            string asset = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            foreach (var row in new[] { "feedOwnDomain: 0\n", "stoneEnabled: 1\n", "stoneMinSwallowed: 3\n", "stoneScaleAtZero: 1\n",
                         "stoneScalePerPetal: 0.1\n", "stoneScaleMin: 0.5\n", "stoneScaleMax: 2.5\n", "stoneLifetime: 0\n",
                         "massUpgradeSuperStone: 1\n" })
                StringAssert.Contains("  " + row, asset);
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("Until = Time.time + HoleFadeSeconds,", exec, "the stone waits for the hole's fade");
            StringAssert.Contains("if (!config.StoneEnabled || !StoatSlingMath.LeavesStone(fading.Swallowed, config.StoneMinSwallowed)) return;", exec);
            StringAssert.Contains("StoatSlingMath.StoneScale(config.MassPetals(_status), config.StoneScaleAtZero, config.StoneScalePerPetal,", exec,
                "the Stoat's own Mass petals, the replicated count");
            StringAssert.Contains("StoatStone.Lay(_status, fading.Pos, fading.Rot, config.StoneBaseScale, scale, config.StoneShield(_status));", exec);
            StringAssert.Contains("// A hole dropped this way leaves no stone, and neither does one still fading.\n            _fading.Clear();", exec,
                "a vessel swap or a reset leaves nothing");
            string stone = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/StoatStone.cs");
            StringAssert.Contains("ownDomain = status.Domain,", stone, "the stone is the Stoat's own");
            StringAssert.Contains("prism.AdmitTargetScale(scale);", stone, "its size survives the trail's scale clamp");
            StringAssert.Contains("prism.ActivateShield();", stone);
            StringAssert.Contains("prism.ActivateSuperShield();", stone);
            // The Mass card's gauge is how near a hole is to its stone; the feed toward the next petal only while the feed
            // is on (it ships off, so a gauge on the feed alone never moved).
            StringAssert.Contains("view.SetMode(sling ? sling.MassGauge01 : 0f);", Read("Assets/_Scripts/UI/Controller/StoatHUDController.cs"));
            StringAssert.Contains("public float MassGauge01 => config != null && config.PrismsPerFeedLevel > 0 ? FeedProgress01 : StoneProgress01;",
                Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs"));
        }

        // ------------------------------------------------------------------ Mass and Time 5 (Yash, 2026-12-04: "Use the proposals")

        [Test]
        public void Mass_IsTheHolesWeight_X1AtRestToX3AtTen_FlooredAtHalf()
        {
            var text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            var pull = Regex.Match(text, @"  holePull:\n(?:    .*\n)+").Value;
            StringAssert.Contains("    Enabled: 1\n", pull);
            StringAssert.Contains("    Min: 1\n", pull);
            StringAssert.Contains("    Max: 3\n", pull);
            StringAssert.Contains("    element: 2\n", pull, "Mass");
            StringAssert.Contains("    Floor: 0.5\n", pull, "the fleet floor rule: half of Min");
            StringAssert.Contains("  poleGM: 20000\n", text);
            var shipped = ElementalFloat.Multiplier(1f, 3f, Element.Mass, 0.5f);
            Assert.AreEqual(1f, shipped.EvaluateAtNormalizedLevel(0f), 1e-6f, "at rest, today's hole");
            Assert.AreEqual(3f, shipped.EvaluateAtNormalizedLevel(1f), 1e-6f, "level 10");
            Assert.AreEqual(0.5f, shipped.EvaluateAtNormalizedLevel(-0.5f), 1e-6f, "the deficit band keeps half");
            // The strength handed to BlackHoleRegistry.Spawn: GM / GM-per-strength, times the pull.
            Assert.AreEqual(10f, StoatSlingMath.HoleStrength(20000f, 1f, 2000f), 1e-4f, "today's swing hole");
            Assert.AreEqual(30f, StoatSlingMath.HoleStrength(20000f, 3f, 2000f), 1e-4f, "Mass 10: three times the GM");
            Assert.AreEqual(0f, StoatSlingMath.HoleStrength(20000f, -1f, 2000f), 1e-6f, "never a white hole");
        }

        [Test]
        public void Mass_NeverMovesAVessel_TheSwingsTurnHasNoGM()
        {
            // The turn is omega = v / d (SwingRate): it takes no GM, so the hole's weight changes no swing.
            Assert.AreEqual(180f / 35f * Mathf.Rad2Deg, StoatSlingMath.SwingRate(180f, 35f, 720f), 1e-3f);
            // The swing hole is laid owned (OwnerVessel), and an owned non-smooth hole pulls no vessel (BlackHoleVesselPull).
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("hole.OwnerVessel = OwnerTransform();", exec);
            StringAssert.Contains("StoatSlingMath.HoleStrength(config.PoleGM, config.HolePull.EvaluateReplicated(_status), bh.GmPerStrength)", exec,
                "the hole's weight is read from the REPLICATED level, so every peer lays the same hole");
            string pull = Read("Assets/_Scripts/Controller/Environment/BlackHole/BlackHoleVesselPull.cs");
            StringAssert.Contains("if (_wellOwners[w] != null && (_wellOwners[w] != vessel.transform || hole == null || !hole.IsSmooth)) continue;", pull);
        }

        [Test]
        public void Chain_AStartedSwingGetsTheFadingThrowBack_OnlyWhileItFades()
        {
            Assert.IsTrue(StoatSlingMath.ChainKeeps(0f, 6f), "just thrown");
            Assert.IsTrue(StoatSlingMath.ChainKeeps(5.9f, 6f), "still fading");
            Assert.IsFalse(StoatSlingMath.ChainKeeps(6f, 6f), "faded out: nothing to keep");
            Assert.IsFalse(StoatSlingMath.ChainKeeps(float.PositiveInfinity, 6f), "never thrown");
            Assert.IsFalse(StoatSlingMath.ChainKeeps(1f, 0f), "no momentum at all");
        }

        [Test]
        public void Chain_NeverStacks_ARunIsNeverFasterThanItsFastestSwing()
        {
            // The shipped numbers: field boost 2.5 at rest, catchWarpShare 1.15, orbitSpeedBonus 0.15, pairSpeedBonus 0.25,
            // pairFlingShare 0.3, speedCapShare 1.6.
            float swingTop = 1f + (2.5f - 1f) * 1.15f;
            float single = swingTop * 1.15f;                          // the swing's clock while it turns you
            float pairClock = swingTop * (1.15f + 0.25f);             // a full pair pass's
            float pairThrow = StoatSlingMath.PairFlingClock(pairClock, 1f, 0.3f, 1.6f);
            float singleThrow = StoatSlingMath.PairFlingClock(single, 0f, 0.3f, 1.6f);
            Assert.Greater(pairThrow, singleThrow, "a pair throws faster than one hole");

            // A single swing chained after the pair: the clock is still at the kept pair speed, its own swing is slower.
            float own = StoatSlingMath.PairFlingClock(StoatSlingMath.ChainOwnClock(pairThrow, single), 0f, 0.3f, 1.6f);
            Assert.AreEqual(singleThrow, own, 1e-5f, "its own throw is read without the kept speed");
            Assert.AreEqual(pairThrow, StoatSlingMath.ChainFlingClock(own, pairThrow), 1e-5f, "it keeps the pair's speed");

            // A second pair chained on the first: without the own-clock rule it would multiply the kept speed again.
            float again = StoatSlingMath.PairFlingClock(StoatSlingMath.ChainOwnClock(pairThrow, pairClock), 1f, 0.3f, 1.6f);
            Assert.AreEqual(pairThrow, StoatSlingMath.ChainFlingClock(again, pairThrow), 1e-5f, "pair on pair: the same speed, never more");
            Assert.Greater(StoatSlingMath.PairFlingClock(pairThrow, 1f, 0.3f, 1.6f), pairThrow + 1f, "what stacking would have been");

            // A faster swing after a slower one throws at its own speed.
            Assert.AreEqual(pairThrow, StoatSlingMath.ChainFlingClock(pairThrow, singleThrow), 1e-5f);
            // No pathfinder (no swing clock): the flight clock is the own clock.
            Assert.AreEqual(2.2f, StoatSlingMath.ChainOwnClock(2.2f, 0f), 1e-6f);
        }

        [Test]
        public void Chain_IsTimeFive_GatedOnTheUnlockBit_AndWiredInTheSwing()
        {
            var text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            StringAssert.Contains("  timeUpgradeChains: 1\n", text);
            string cfg = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Data Containers/StoatSlingConfigSO.cs");
            StringAssert.Contains("abilities.IsUpgradeActive(Element.Time)", cfg, "Time 5 through the element map's level-5 gate");
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("_chained = config.ChainsSwings(_status) && StoatSlingMath.ChainKeeps(_momentumAge, config.MomentumSeconds);", exec,
                "the chain is decided when the swing starts");
            StringAssert.Contains("_momentumClock = StoatSlingMath.ChainFlingClock(own, MomentumWarp);", exec);
            StringAssert.Contains("if (!(_swinging && _chained)) _momentumAge += Time.deltaTime;", exec, "a chained swing holds the kept speed");
            StringAssert.Contains("_swingClock = held;", Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs"));
        }

        [Test]
        public void Feed_PaysOneLevelPerTenRivalPrisms_AndCarriesTheRest()
        {
            int banked = 0;
            Assert.AreEqual(0, StoatSlingMath.FeedLevels(ref banked, 7, 10), "seven swallowed: nothing yet");
            Assert.AreEqual(7, banked);
            Assert.AreEqual(1, StoatSlingMath.FeedLevels(ref banked, 6, 10), "the next hole carries the seven: 13 is one level");
            Assert.AreEqual(3, banked, "three carried to the next level");
            Assert.AreEqual(3, StoatSlingMath.FeedLevels(ref banked, 34, 10), "a hole in a crowd: 37 is three levels");
            Assert.AreEqual(7, banked);
            Assert.AreEqual(0, StoatSlingMath.FeedLevels(ref banked, -5, 10), "a negative count pays nothing");
            Assert.AreEqual(7, banked);
            Assert.AreEqual(0, StoatSlingMath.FeedLevels(ref banked, 50, 0), "0 per level is off");
            Assert.AreEqual(0, banked, "off banks nothing");
        }

        [Test]
        public void Feed_ShipsOff_MassComesFromCrystals_AndTheRuleStillCountsRivalsOnly()
        {
            string asset = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            // 2026-12-19 (Yash and Caleb): a hole dropped in a dense patch must not level Mass up. The feed ships OFF;
            // Mass comes from Mass crystals, as on every other hull. The rule stays for whoever turns it back on.
            StringAssert.Contains("  prismsPerFeedLevel: 0\n", asset);
            StringAssert.Contains("  feedElement: 2\n", asset, "Mass");
            string field = Read("Assets/_Scripts/Controller/Environment/BlackHole/BlackHoleGravityField.cs");
            StringAssert.Contains("  feedOwnDomain: 0\n", asset, "only rival and neutral prisms feed (Yash, 2026-12-10)");
            StringAssert.Contains("bool rival = hole != null && p.Domain != hole.OwnerDomain;", field,
                "read before a steal recolours the prism");
            Assert.AreEqual(3, field.Split(new[] { "hole.RivalCapturedCount++;" }, System.StringSplitOptions.None).Length - 1,
                "every capture path (vanish, throat, consume) counts a rival's prism");
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("hole.OwnerDomain = _status.Domain;", exec, "your own trail pays nothing");
            StringAssert.Contains("if (!MantaStingActionExecutor.IsSimAuthority(_status) || VesselSilence.IsSilenced(_status)) return;", exec,
                "only the machine that owns the levels grants, and a silenced Stoat takes nothing");
            StringAssert.Contains("resources.GrantPetals(config.FeedElement, levels);", exec);
            StringAssert.Contains("StepFeed();", exec);
        }

        [Test]
        public void SecondPush_NeverPassesTheCap()
        {
            Assert.AreEqual(50f, StoatSlingMath.CappedKick(50f, 160f, 1.6f), 1e-4f, "under the cap: all of it");
            Assert.AreEqual(96f, StoatSlingMath.CappedKick(500f, 160f, 1.6f), 1e-3f, "never past 1.6 x the speed at the fling");
            Assert.AreEqual(0f, StoatSlingMath.CappedKick(-5f, 160f, 1.6f), 1e-6f, "never a pull back");
        }

        [Test]
        public void ShippedConfig_CarriesAccretionAndTheWarpKickCap()
        {
            string cfg = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            StringAssert.Contains("  accretionPerPrism: 0.04\n", cfg);
            StringAssert.Contains("  accretionMax: 0.4\n", cfg);
            StringAssert.Contains("  warpKickCapCruise: 3\n", cfg);
            var config = ScriptableObject.CreateInstance<StoatSlingConfigSO>();
            try
            {
                Assert.AreEqual(0.04f, config.AccretionPerPrism, 1e-6f);
                Assert.AreEqual(0.4f, config.AccretionMax, 1e-6f);
                Assert.AreEqual(3f, config.WarpKickCapCruise, 1e-6f);
            }
            finally { Object.DestroyImmediate(config); }
        }

        [Test]
        public void Map_OmniIsTheLookout_AndTheHudSpaceCardIsTheOrbit()
        {
            string map = Read(Map);
            StringAssert.Contains("  omniAbilityLabel: Lookout\n", map);
            StringAssert.DoesNotContain("a launch's kick", map, "an apostrophe in a single-quoted YAML string must be doubled");
            string hud = Read("Assets/_Prefabs/UI Elements/VesselHUD/StoatHUDVariant.prefab");
            StringAssert.DoesNotContain("guid: 586d56db81bb568c940094830cd59abb", hud, "the Space card no longer shows the field dipole");
            StringAssert.Contains("  omniAbilityLabel: Lookout\n", map);
        }

        [Test]
        public void WarpTimesKick_NeverPastThreeTimesCruise()
        {
            Assert.AreEqual(50f, StoatSlingMath.WarpCappedKick(50f, 1f, 60f, 3f), 1e-4f, "unwarped and under: all of it");
            Assert.AreEqual(180f, StoatSlingMath.WarpCappedKick(500f, 1f, 60f, 3f), 1e-3f, "3 x cruise");
            Assert.AreEqual(180f / 5.6f, StoatSlingMath.WarpCappedKick(500f, 5.6f, 60f, 3f), 1e-3f, "Time 10: warp x kick still 3 x cruise");
            Assert.LessOrEqual(5.6f * StoatSlingMath.WarpCappedKick(1e4f, 5.6f, 60f, 3f), 3f * 60f + 1e-3f);
            Assert.AreEqual(180f, StoatSlingMath.WarpCappedKick(500f, 0.5f, 60f, 3f), 1e-3f, "a slow clock does not raise it");
        }

        [Test]
        public void Accretion_FourPercentAPrism_CappedAtForty()
        {
            Assert.AreEqual(0f, StoatSlingMath.AccretionBonus(0, 0.04f, 0.4f), 1e-6f);
            Assert.AreEqual(0.12f, StoatSlingMath.AccretionBonus(3, 0.04f, 0.4f), 1e-5f);
            Assert.AreEqual(0.4f, StoatSlingMath.AccretionBonus(10, 0.04f, 0.4f), 1e-5f);
            Assert.AreEqual(0.4f, StoatSlingMath.AccretionBonus(50, 0.04f, 0.4f), 1e-5f, "never past +40%");
            Assert.AreEqual(0f, StoatSlingMath.AccretionBonus(-3, 0.04f, 0.4f), 1e-6f);
        }

        [Test]
        public void Momentum_IsTheSwingsWarp_FadingToNothing()
        {
            Assert.AreEqual(3f, StoatSlingMath.MomentumWarp(3f, 1f, 0f, 2.5f), 1e-5f, "a fling keeps the swing's warp");
            Assert.AreEqual(1f, StoatSlingMath.MomentumWarp(3f, 0f, 0f, 2.5f), 1e-5f, "an untimed one keeps none");
            Assert.AreEqual(2f, StoatSlingMath.MomentumWarp(3f, 1f, 1.25f, 2.5f), 1e-5f, "half way through the fade, half of it");
            Assert.AreEqual(1f, StoatSlingMath.MomentumWarp(3f, 1f, 2.5f, 2.5f), 1e-5f, "gone");
        }

        [Test]
        public void SlingConfig_ShipsTheEarnedSpeed_AndAOneSecondPhoneRamp()
        {
            var text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            foreach (var row in new[] { "pressWarpShare: 0.5\n", "momentumSeconds: 6\n", "speedCapShare: 1.6\n", "holdRampSeconds: 1\n" })
                StringAssert.Contains("  " + row, text);
        }

        // ------------------------------------------------------------------ the swing (Yash, 2026-11-11: "change it to a black hole
        // only as before, then make the slingshot angle dynamic based on our controller's axis like before... try a better approach
        // this time")

        [Test]
        public void SwingHole_LaidAheadOnThePressedSide()
        {
            var right = StoatSlingMath.SwingHole(Vector3.zero, Vector3.forward, Vector3.right, true, 150f, 35f);
            Assert.AreEqual(new Vector3(35f, 0f, 150f), right);
            var left = StoatSlingMath.SwingHole(Vector3.zero, Vector3.forward, Vector3.right, false, 150f, 35f);
            Assert.AreEqual(new Vector3(-35f, 0f, 150f), left);
        }

        [Test]
        public void SwingStarts_PassingBesideTheHole_NeverFlyingIntoIt()
        {
            var hole = new Vector3(35f, 0f, 0f);
            Assert.IsTrue(StoatSlingMath.SwingStarts(Vector3.zero, Vector3.forward, hole, 55f, 40f), "beside it, close: it starts");
            Assert.IsFalse(StoatSlingMath.SwingStarts(Vector3.zero, Vector3.forward, new Vector3(35f, 0f, 150f), 55f, 40f), "still far");
            Assert.IsFalse(StoatSlingMath.SwingStarts(Vector3.zero, Vector3.forward, new Vector3(5f, 0f, 40f), 55f, 40f),
                "dead ahead: flying into it is not a swing");
        }

        [Test]
        public void SwingAxis_TurnsTheNoseTowardTheHole_InAnyPlane()
        {
            var axis = StoatSlingMath.SwingAxis(Vector3.forward, Vector3.right * 35f, Vector3.up);
            var turned = Quaternion.AngleAxis(45f, axis) * Vector3.forward;   // the swing turns the nose about it
            Assert.Greater(turned.x, 0f, "a hole on the right swings you right");
            Assert.AreEqual(45f, Vector3.Angle(Vector3.forward, turned), 0.01f);
            var up = Quaternion.AngleAxis(30f, StoatSlingMath.SwingAxis(Vector3.forward, Vector3.up * 35f, Vector3.up)) * Vector3.forward;
            Assert.Greater(up.y, 0f, "a hole above swings you up");
            Assert.AreEqual(Vector3.up, StoatSlingMath.SwingAxis(Vector3.forward, Vector3.forward * 10f, Vector3.up), "dead ahead: the hull's up");
        }

        [Test]
        public void SwingTriggerDegrees_TheSqueezePicksTheAngle()
        {
            // Yash, 2026-12-03: "left trigger press amount proportional to turn degree".
            Assert.AreEqual(15f, StoatSlingMath.SwingTriggerDegrees(0f, 15f, 180f), 1e-4f, "a touch: the least");
            Assert.AreEqual(97.5f, StoatSlingMath.SwingTriggerDegrees(0.5f, 15f, 180f), 1e-4f, "half way: the middle");
            Assert.AreEqual(180f, StoatSlingMath.SwingTriggerDegrees(1f, 15f, 180f), 1e-4f, "all the way: the full turn");
            Assert.AreEqual(180f, StoatSlingMath.SwingTriggerDegrees(3f, 15f, 180f), 1e-4f, "past full is full");
            // The stick no longer picks it: the executor reads the one trigger's squeeze for both holes (a hole not held
            // turns placedSqueeze), nothing of the stick. (Since 2026-12-12 the LEFT stick corrects a swing in flight,
            // CONTROLS_PLAN decision 16; the angle a hole is laid with is still the trigger's alone.)
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("StoatSlingMath.SwingTriggers(ref _swing[0].Pull, ref _swing[1].Pull, squeeze, squeeze,", exec);
            StringAssert.Contains("  placedSqueeze: 0.3\n", Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset"));
            StringAssert.DoesNotContain("XSum", exec, "the stick picks no angle");
        }

        [Test]
        public void PairLean_EvenInsideTheMargin_ThenTheHarderTriggerBends_TheSofterDampens()
        {
            // "Pressing both trigger equally (assisted with larger margin of error ...)".
            Assert.AreEqual(0f, StoatSlingMath.PairLean(0.6f, 0.45f, 0.2f), 1e-6f, "inside the margin: even");
            Assert.AreEqual(0f, StoatSlingMath.PairLean(1f, 1f, 0.2f), 1e-6f);
            Assert.AreEqual(1f, StoatSlingMath.PairLean(1f, 0f, 0.2f), 1e-6f, "one all the way, the other let go: all lean");
            Assert.AreEqual(-1f, StoatSlingMath.PairLean(0f, 1f, 0.2f), 1e-6f, "mirrored");
            Assert.AreEqual(0.5f, StoatSlingMath.PairLean(1f, 0.4f, 0.2f), 1e-6f, "(0.6 - 0.2) / 0.8");
            Assert.AreEqual(0f, StoatSlingMath.PairLean(0.2f, 0f, 0.2f), 1e-6f, "continuous at the margin's edge");

            // "... but also gets dampened by the other trigger's black hole": the softer hole's pull is dampened.
            var a = new StoatSlingMath.SwingPull { Up = true };
            var b = new StoatSlingMath.SwingPull { Up = true };
            StoatSlingMath.SwingTriggers(ref a, ref b, 1f, 0.4f, 15f, 180f, 0.2f);
            Assert.AreEqual(180f, a.AloneDegrees, 1e-4f);
            Assert.AreEqual(81f, b.AloneDegrees, 1e-4f);
            Assert.AreEqual(0f, a.Dampen, 1e-6f, "the harder trigger's hole pulls in full");
            Assert.AreEqual(0.5f, b.Dampen, 1e-6f, "the softer one by half");
            // One hole up: nothing to dampen it, and the hole stays the centre of the turn.
            b.Up = false;
            StoatSlingMath.SwingTriggers(ref a, ref b, 0.2f, 0f, 15f, 180f, 0.2f);
            Assert.AreEqual(0f, a.Dampen, 1e-6f);
            Assert.AreEqual(0f, b.Dampen, 1e-6f);
            // A dampened hole only eases the bend: it never ends the pass while the harder one still pulls.
            var hard = new StoatSlingMath.SwingPull { Up = true, Pulling = true, Want = 180f, Turned = 50f };
            var soft = new StoatSlingMath.SwingPull { Up = true, Pulling = true, Want = 40f, Turned = 45f, Dampen = 0.5f };
            Assert.IsFalse(StoatSlingMath.PassEnds(hard, soft));
            soft.Dampen = 0f;
            Assert.IsTrue(StoatSlingMath.PassEnds(hard, soft), "negative control: undampened, it ends the pass");
            soft.Dampen = 0.5f;
            hard.Pulling = false;
            Assert.IsTrue(StoatSlingMath.PassEnds(hard, soft), "alone it ends its own pass");
        }

        [Test]
        public void SwingRate_IsSpeedOverDistance_CappedForAiming()
        {
            Assert.AreEqual(60f / 35f * Mathf.Rad2Deg, StoatSlingMath.SwingRate(60f, 35f, 720f), 1e-3f, "omega = v / d");
            Assert.AreEqual(150f, StoatSlingMath.SwingRate(188f, 35f, 150f), 1e-4f, "never faster than the cap");
        }

        [Test]
        public void SwingAi_LetsGoFacingItsTarget_OrWhenTheTargetIsNoLongerOnItsSide()
        {
            Assert.IsFalse(StoatSlingMath.SwingAiLetsGo(10f, 2f, 15f, 90f, 8f, true), "under the least turn: never");
            Assert.IsTrue(StoatSlingMath.SwingAiLetsGo(30f, 5f, 15f, 90f, 8f, true), "facing its target");
            Assert.IsFalse(StoatSlingMath.SwingAiLetsGo(30f, 40f, 15f, 90f, 8f, true), "still turning toward it");
            Assert.IsTrue(StoatSlingMath.SwingAiLetsGo(30f, 40f, 15f, 90f, 8f, false), "turning on would turn it away (a warp press)");
            Assert.IsTrue(StoatSlingMath.SwingAiLetsGo(90f, 60f, 15f, 90f, 8f, true), "the most it turns");
            var axis = StoatSlingMath.SwingAxis(Vector3.forward, Vector3.right, Vector3.up);
            Assert.IsTrue(StoatSlingMath.OnSwingSide(Vector3.forward, new Vector3(1f, 0f, 1f), axis), "a target to the right of a right swing");
            Assert.IsFalse(StoatSlingMath.OnSwingSide(Vector3.forward, new Vector3(-1f, 0f, 1f), axis));
        }

        [Test]
        public void SlingConfig_ShipsTheSwing()
        {
            var text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            foreach (var row in new[] { "swingHorizon: 0.8\n", "swingReach: 100\n",
                         // Yash, 2026-12-03: "the black hole need to be the epicenter" and "180° turn": the swing starts
                         // level with the hole and circles it; a full squeeze turns you round. 2026-12-04, "I don't want super
                         // fast movement ... gradual slurping": wider and slower (75 u aside turns ~145 deg/s under a 180 cap),
                         // the turn eased, the drifting hull held on the circle.
                         "swingCatchDegrees: 90\n", "swingMinDegrees: 15\n", "swingMaxDegrees: 180\n", "swingDegreesPerSecond: 180\n",
                         "swingEaseSeconds: 0.2\n", "swingHoldGain: 3\n",
                         // Swimming strokes (Yash, 2026-12-04): mirrored beside you, a little forward; Both pull ships
                         // since 2026-12-05 (the rule he picked on the lone-turn page).
                         "swimRule: 1\n", "swimLeanDegrees: 20\n", "swimMirrorReachShare: 0.9\n",
                         "swingSeconds: 4\n", "aiSwingFaceDegrees: 8\n",
                         // ONE slingshot (Yash, 2026-11-19): the swing's own speed-up; no second push at the exit.
                         "swingKickShare: 0\n" })
                StringAssert.Contains("  " + row, text);
            // The hull's own AI swings for a turn of 20 deg or more (stoat_orbit_sim.py --swing).
            StringAssert.Contains("  aiSlingMinTurnDegrees: 20\n", text);
            // The ripple a collapsing hole throws reads the separation the catch pair used to have (2 x its 45 u side).
            StringAssert.Contains("  rippleSeparation: 90\n", text);
        }

        [Test]
        public void WantsWarp_ALongLegAtAnyBearing_NeverAShortOneOrWithTheRuleOff()
        {
            Assert.IsTrue(StoatSlingMath.WantsWarp(new Vector3(0f, 0f, 280f), 280f), "dead ahead, far enough");
            Assert.IsFalse(StoatSlingMath.WantsWarp(new Vector3(0f, 0f, 279f), 280f), "too near the ring");
            Assert.IsFalse(StoatSlingMath.WantsWarp(new Vector3(0f, 0f, 9000f), 0f), "0 turns the rule off");
            Assert.IsFalse(StoatSlingMath.TryAutopilotSide(new Vector3(0f, 0f, 9000f), 7.84f, 120f, out _),
                "dead ahead the turn press never fires: the hole the warp press closes");
        }

        [Test]
        public void AutopilotPress_ToTurn_AndForTheWarpOnlyWhenTheRuleIsOn()
        {
            // The hull's own config carries aiWarpMinDistance 0: the AI presses to turn only.
            Assert.IsFalse(StoatSlingMath.AutopilotPress(new Vector3(0f, 0f, 900f), 50f, 123f, 0f, out _), "dead ahead, rule off");
            Assert.IsTrue(StoatSlingMath.AutopilotPress(new Vector3(-400f, 0f, 100f), 50f, 123f, 0f, out bool left), "a turn of 76 deg");
            Assert.IsTrue(left, "the target on the left: the left trigger, the hole on the left");
            Assert.IsFalse(StoatSlingMath.AutopilotPress(new Vector3(-40f, 0f, 10f), 50f, 123f, 0f, out _), "too near to press");
            // With the rule on, a long leg dead ahead is a press; a short one is not.
            Assert.IsTrue(StoatSlingMath.AutopilotPress(new Vector3(0f, 0f, 420f), 50f, 123f, 400f, out bool ahead), "a long leg");
            Assert.IsFalse(ahead, "dead ahead presses right (TryAutopilotSide's side for x >= 0)");
            Assert.IsFalse(StoatSlingMath.AutopilotPress(new Vector3(0f, 0f, 399f), 50f, 123f, 400f, out _), "under the warp distance");
            // The executor's swing autopilot reads it (the source, as the asset tests read the configs).
            StringAssert.Contains("StoatSlingMath.AutopilotPress(local, AIConfig.AiSlingMinTurnDegrees, AIConfig.AiSlingMinDistance,",
                Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs"));
        }

        [Test]
        public void Autopilot_OnARaceLine_JudgesTheRingsRange_WithTheLinesBearing()
        {
            // A race line keeps the steering point one look-ahead (60 u at cruise) ahead: judged alone it is inside the
            // swing's 120 u "far enough to press" test, so the AI would never press; the ring it is after is 500 u away.
            var steer = new Vector3(20f, 0f, 57f);   // 60 u ahead, a little right
            Assert.IsFalse(StoatSlingMath.TryAutopilotSide(steer, 15f, 120f, out _),
                "negative control: the steering point alone never presses");
            var gauge = StoatDipoleMath.AutopilotGauge(steer, 500f);
            Assert.AreEqual(500f, gauge.magnitude, 1e-3f);
            Assert.AreEqual(0f, Vector3.Angle(steer, gauge), 1e-3f, "the bearing stays the line's");
            Assert.IsTrue(StoatSlingMath.TryAutopilotSide(gauge, 15f, 120f, out bool left));
            Assert.IsFalse(left, "the line bends right: the right trigger");
            Assert.AreEqual(Vector3.zero, StoatDipoleMath.AutopilotGauge(Vector3.zero, 500f), "no bearing: no target");
        }

        [Test]
        public void TheSink_StripsARival_NeverItsOwnerOrATeammate()
        {
            Assert.IsTrue(BlackHoleCrystalStrip.OwesStrip(1f, false, true, CosmicShore.Data.Domains.Ruby, CosmicShore.Data.Domains.Jade));
            Assert.IsFalse(BlackHoleCrystalStrip.OwesStrip(1f, true, true, CosmicShore.Data.Domains.Ruby, CosmicShore.Data.Domains.Jade), "the owner");
            Assert.IsFalse(BlackHoleCrystalStrip.OwesStrip(1f, false, true, CosmicShore.Data.Domains.Jade, CosmicShore.Data.Domains.Jade), "a teammate");
            Assert.IsFalse(BlackHoleCrystalStrip.OwesStrip(1f, false, false, CosmicShore.Data.Domains.Ruby, CosmicShore.Data.Domains.Jade), "domain unknown");
            Assert.IsFalse(BlackHoleCrystalStrip.OwesStrip(0f, false, true, CosmicShore.Data.Domains.Ruby, CosmicShore.Data.Domains.Jade), "share 0");
        }

        [Test]
        public void EveryAIStoat_PressesToTurn_SlingshotsAlsoForTheWarp()
        {
            // The hull's own AI presses to turn only.
            StringAssert.Contains("  aiWarpMinDistance: 0\n", Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset"));
            // Slingshot's own AI (Stoat run1, raced in the real game, 2026-11-17, promote_trained_drives.py): a warp press on
            // almost any leg (11.5 u or more), hardly a turn press (154 deg) - every rung 18-40% faster than the 2026-11-08 rows.
            var slingshot = Read("Assets/Resources/AIBoostPolicies/StoatSlingConfig_Slingshot.asset");
            StringAssert.Contains("  aiWarpMinDistance: 11.523\n", slingshot);
            StringAssert.Contains("  aiSlingMinTurnDegrees: 154.471\n", slingshot);
            Assert.IsNotNull(Resources.Load<StoatSlingConfigSO>("AIBoostPolicies/StoatSlingConfig_Slingshot"),
                "Slingshot's Stoat AI copy is missing");
        }

        // ------------------------------------------------------------------ the pair (Yash, 2026-12-03: "if we press both LT and RT,
        // then spawn two black holes ... maneuver towards the middle of those two black holes, and that will pull us faster and
        // then shoot us forward more faster"; later the same day: "passing through them from an approximate middle position
        // should always slingshot straight ... using one black hole should give a more bending effect")

        struct Pass
        {
            public float Yaw;       // the hull's heading change, degrees: + right, - left
            public float Cancel;    // StoatSlingMath.PairCancel01 over the pass
            public float Push;      // StoatSlingMath.PairPush01 at the throw
            public float Clock;     // StoatSlingMath.PairFlingClock from a swing clock of 2
            public bool Flung;
        }

        /// <summary>The executor's loop (StepSwing / StepPull) on a hull flying +z at 150 u/s from x = <paramref name="offset"/>:
        /// LT's hole at (-35, 150), RT's at (+35, 150 + <paramref name="rightLag"/>) - laid that much later - with LT / RT
        /// squeezed <paramref name="squeezeA"/> / <paramref name="squeezeB"/>. The pair's numbers as they were measured
        /// (catch 40, 15..90 deg, 150 deg/s; half a squeeze is the old stick-at-rest middle, 52.5 deg); the shipped swing is
        /// <see cref="ShippedRules"/>.</summary>
        static Pass Fly(float offset, float rightLag = 0f, bool left = true, bool right = true, float straighten = 0.9f,
            float squeezeA = 0.5f, float squeezeB = 0.5f)
        {
            const float speed = 150f, reach = 55f, catchDeg = 40f, min = 15f, max = 90f, rate = 150f, margin = 0.2f, dt = 1f / 240f;
            var holes = new[] { new Vector3(-35f, 0f, 150f), new Vector3(35f, 0f, 150f + rightLag) };
            var up = new[] { left, right };
            var pulls = new StoatSlingMath.SwingPull[2];
            var pos = new Vector3(offset, 0f, 0f);
            var fwd = Vector3.forward;
            var net = Vector3.zero;
            float pulled = 0f, seconds = 0f;
            var pass = new Pass();
            for (int frame = 0; frame < 2400; frame++)
            {
                for (int i = 0; i < 2; i++)
                {
                    if (!up[i]) continue;
                    var toHole = holes[i] - pos;
                    pulls[i].Up = true;
                    pulls[i].Reach = reach;
                    pulls[i].Distance = toHole.magnitude;
                    if (!pulls[i].Pulling && StoatSlingMath.SwingStarts(pos, fwd, holes[i], reach, catchDeg))
                    {
                        pulls[i].Pulling = true;
                        pulls[i].Axis = StoatSlingMath.SwingAxis(fwd, toHole, Vector3.up);
                    }
                }
                StoatSlingMath.SwingTriggers(ref pulls[0], ref pulls[1], squeezeA, squeezeB, min, max, margin);
                if (pulls[0].Pulling || pulls[1].Pulling)
                {
                    StoatSlingMath.SwingWants(ref pulls[0], ref pulls[1], speed, min, max);
                    bool far = (pulls[0].Pulling && pulls[0].Distance > 2f * reach) || (pulls[1].Pulling && pulls[1].Distance > 2f * reach);
                    if (StoatSlingMath.PassEnds(pulls[0], pulls[1]) || far) { pass.Flung = true; break; }
                    var step = StoatSlingMath.SwingStep(ref pulls[0], ref pulls[1], speed, rate, straighten, 0.5f, 2f, dt,
                        out float spent, out var raw);
                    if (step.sqrMagnitude > 1e-12f) fwd = Quaternion.AngleAxis(step.magnitude, step.normalized) * fwd;
                    net += raw;
                    pulled += spent;
                    seconds += dt;
                }
                // A hole flown past untouched collapses (StepSwing's "passed").
                for (int i = 0; i < 2; i++)
                    if (up[i] && !pulls[i].Pulling && Vector3.Dot(fwd, holes[i] - pos) < 0f && pulls[i].Distance > reach)
                        up[i] = pulls[i].Up = false;
                pos += fwd * (speed * dt);
            }
            pass.Yaw = Mathf.Atan2(fwd.x, fwd.z) * Mathf.Rad2Deg;
            pass.Cancel = StoatSlingMath.PairCancel01(net.magnitude, pulled);
            pass.Push = StoatSlingMath.PairPush01(pass.Cancel, StoatSlingMath.PairClose01(pulled, seconds, rate));
            pass.Clock = StoatSlingMath.PairFlingClock(2f, pass.Push, 0.3f, 1.6f);
            return pass;
        }

        [Test]
        public void OneHole_SwingsExactlyAsBefore()
        {
            // One hole pulling: the step is the single swing's (SwingRate x dt about its axis, up to the stick's angle).
            var hole = new StoatSlingMath.SwingPull { Up = true, Reach = 55f, Pulling = true, Axis = Vector3.up, Distance = 35f, AloneDegrees = 52.5f };
            var none = new StoatSlingMath.SwingPull();
            StoatSlingMath.SwingWants(ref hole, ref none, 60f, 15f, 90f);
            Assert.AreEqual(52.5f, hole.Want, 1e-4f, "alone, its trigger's angle");
            var step = StoatSlingMath.SwingStep(ref hole, ref none, 60f, 150f, 0.9f, 0.5f, 2f, 0.02f, out float pulled, out _);
            float single = StoatSlingMath.SwingRate(60f, 35f, 150f) * 0.02f;
            Assert.AreEqual(single, step.magnitude, 1e-4f);
            Assert.AreEqual(single, pulled, 1e-4f);
            Assert.Less(Vector3.Angle(step, Vector3.up), 0.01f, "about its own axis");
            hole.Turned = 0f;
            Assert.AreEqual(150f * 0.02f, StoatSlingMath.SwingStep(ref hole, ref none, 188f, 150f, 0.9f, 0.5f, 2f, 0.02f, out _, out _).magnitude, 1e-4f, "capped");
            hole.Turned = 52f;
            Assert.AreEqual(0.5f, StoatSlingMath.SwingStep(ref hole, ref none, 188f, 150f, 0.9f, 0.5f, 2f, 0.02f, out _, out _).magnitude, 1e-3f, "never past its angle");
            Assert.IsTrue(StoatSlingMath.PulledOut(hole));

            // LT alone turns you left, RT alone right, by its trigger's angle; no forward push, the swing's own clock.
            var lt = Fly(0f, right: false);
            var rt = Fly(0f, left: false);
            Assert.IsTrue(lt.Flung && rt.Flung);
            Assert.AreEqual(-52.5f, lt.Yaw, 1f, "LT half way: left, the middle angle");
            Assert.AreEqual(52.5f, rt.Yaw, 1f, "RT: right");
            Assert.AreEqual(0f, lt.Push, 1e-3f);
            Assert.AreEqual(2f, lt.Clock, 1e-3f, "one hole: the swing's clock, nothing added");
            Assert.AreEqual(-90f, Fly(0f, right: false, squeezeA: 1f).Yaw, 1f, "LT all the way: the most");
            Assert.AreEqual(-15f, Fly(0f, right: false, squeezeA: 0f).Yaw, 1f, "LT a touch: the least");
        }

        [Test]
        public void Pair_ThroughTheMiddle_NoTurn_TheFullForwardPush()
        {
            var mid = Fly(0f);
            Assert.IsTrue(mid.Flung);
            Assert.AreEqual(0f, mid.Yaw, 0.05f, "the two pulls cancel");
            Assert.AreEqual(1f, mid.Cancel, 0.01f);
            Assert.AreEqual(1f, mid.Push, 0.02f);
            Assert.AreEqual(2.6f, mid.Clock, 0.02f, "thrown 30% faster than a single swing's clock");
            Assert.Greater(mid.Clock, Fly(0f, right: false).Clock);
            // Both triggers all the way, or about even: still straight, the full push.
            Assert.AreEqual(0f, Fly(0f, squeezeA: 1f, squeezeB: 1f).Yaw, 0.05f);
            Assert.AreEqual(1f, Fly(0f, squeezeA: 1f, squeezeB: 1f).Push, 0.02f);
            Assert.AreEqual(0f, Fly(0f, squeezeA: 0.65f, squeezeB: 0.5f).Yaw, 0.05f, "inside the margin: still even");
        }

        [Test]
        public void Pair_TheHarderTriggerBendsSpaceItsWay_TheSofterDampensTheBend()
        {
            // Yash, 2026-12-03: "if one trigger is pressed more than other, then the space time bends in that direction, but
            // also gets dampened by the other trigger's black hole".
            var lean = Fly(0f, squeezeA: 1f, squeezeB: 0.4f);
            Assert.IsTrue(lean.Flung);
            Assert.Less(lean.Yaw, -10f, "LT harder: it bends left");
            Assert.Greater(lean.Yaw, Fly(0f, right: false, squeezeA: 1f).Yaw, "dampened: less than LT alone");
            Assert.AreEqual(lean.Yaw, -Fly(0f, squeezeA: 0.4f, squeezeB: 1f).Yaw, 0.05f, "mirrored");
            // The harder the lean, the more it bends: the triggers bend space, the stick only flies the hull.
            float last = 0f;
            foreach (var soft in new[] { 0.8f, 0.6f, 0.4f, 0.2f, 0f })
            {
                float yaw = Fly(0f, squeezeA: 1f, squeezeB: soft).Yaw;
                Assert.LessOrEqual(yaw, last + 0.05f, $"RT eased to {soft}: bends at least as much");
                last = yaw;
            }
            Assert.Less(last, -30f, "RT let go: close to LT's own swing");
        }

        // ------------------------------------------------------------------ the shipped swing and its forecast (the reticle)

        /// <summary>The shipped swing (StoatSlingConfig.asset, read by <see cref="SlingConfig_ShipsTheSwing"/>).</summary>
        static StoatSlingMath.SwingRules ShippedRules => new()
        {
            CatchDegrees = 90f, MinDegrees = 15f, MaxDegrees = 180f, DegreesPerSecond = 180f,
            Straighten = 0.9f, FullBalance = 0.5f, PresenceReach = 2f, PairMargin = 0.2f,
            EaseSeconds = 0.2f, HoldGain = 3f, Rule = StoatSlingMath.SwimRule.HandOver,
        };

        /// <summary>The swing with no ease (the turn starts and stops in one frame), as it shipped on 2026-12-03: the math
        /// with EaseSeconds 0 is exactly that swing.</summary>
        static StoatSlingMath.SwingRules InstantRules => new()
        {
            CatchDegrees = 90f, MinDegrees = 15f, MaxDegrees = 180f, DegreesPerSecond = 360f,
            Straighten = 0.9f, FullBalance = 0.5f, PresenceReach = 2f, PairMargin = 0.2f,
        };

        [Test]
        public void InstantSwing_CirclesTheHole_AndAFullSqueezeTurnsYouRound()
        {
            // Yash, 2026-12-03: "the black hole need to be the epicenter of the elipse" and "Build it, 180° turn". One hole
            // 35 u to the left, flown at a swing's ~188 u/s with no ease: the hole is exactly the centre of the turn.
            var hole = new Vector3(-35f, 0f, 150f);
            var pull = new StoatSlingMath.SwingPull { Up = true, Reach = 55f };
            var none = new StoatSlingMath.SwingPull();
            var points = new Vector3[400];
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, hole, pull, Vector3.zero, none, 1f, 0f,
                188f, InstantRules, 1f / 240f, 1.5f, 0f, points, out var f);
            Assert.GreaterOrEqual(f.CatchIndex, 0, "the swing starts");
            Assert.GreaterOrEqual(f.ReleaseIndex, 0, "and lets go");
            Assert.AreEqual(-1f, f.ReleaseForward.z, 0.02f, "all the way: turned round, 180 deg");
            for (int i = f.CatchIndex + 1; i <= f.ReleaseIndex; i++)
                Assert.AreEqual(35f, Vector3.Distance(points[i], hole), 1f, $"point {i}: the hole is the centre of the turn");
            // Half a squeeze: half way between the least and the most.
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, hole, pull, Vector3.zero, none, 0.5f,
                0f, 188f, InstantRules, 1f / 240f, 1.5f, 0f, points, out var half);
            Assert.AreEqual(97.5f, Vector3.Angle(Vector3.forward, half.ReleaseForward), 2f);
            Assert.Less(half.ReleaseForward.x, 0f, "toward the hole's side");
        }

        [Test]
        public void TheForecast_FliesTheExecutorsOwnLoop()
        {
            // The reticle's path is the swing the hull will fly: PredictSwing against the executor's loop (Fly), alone and in
            // pairs, even and leaning, on the numbers Fly measures with.
            var rules = new StoatSlingMath.SwingRules
            {
                CatchDegrees = 40f, MinDegrees = 15f, MaxDegrees = 90f, DegreesPerSecond = 150f,
                Straighten = 0.9f, FullBalance = 0.5f, PresenceReach = 2f, PairMargin = 0.2f,
            };
            var points = new Vector3[2400];
            foreach (var (offset, left, right, sa, sb) in new[] { (0f, true, false, 0.5f, 0.5f), (0f, true, false, 1f, 0.5f),
                         (-20f, true, true, 0.5f, 0.5f), (0f, true, true, 1f, 0.4f), (6f, true, true, 0.3f, 0.9f) })
            {
                var a = new StoatSlingMath.SwingPull { Up = left, Reach = 55f };
                var b = new StoatSlingMath.SwingPull { Up = right, Reach = 55f };
                StoatSlingMath.PredictSwing(new Vector3(offset, 0f, 0f), Vector3.forward, Vector3.up, Vector3.zero, new Vector3(-35f, 0f, 150f), a,
                    new Vector3(35f, 0f, 150f), b, sa, sb, 150f, rules, 1f / 240f, 9f, 0f, points, out var f);
                float yaw = Mathf.Atan2(f.ReleaseForward.x, f.ReleaseForward.z) * Mathf.Rad2Deg;
                var pass = Fly(offset, left: left, right: right, squeezeA: sa, squeezeB: sb);
                Assert.AreEqual(pass.Yaw, yaw, 0.5f, $"offset {offset}, LT {left} {sa}, RT {right} {sb}");
            }
        }

        // ------------------------------------------------------------------ swimming strokes and the smooth feel (Yash, 2026-12-04)

        [Test]
        public void SwimmingStrokes_TheStrokeHoleIsTheOtherMirrored_LeanedForward_AtTheSameDistance()
        {
            // "mirrored from ... the plane of the up axis and the forward axis ... a little bit forward ... equidistant".
            var pos = new Vector3(10f, 5f, -3f);
            var other = pos + new Vector3(75f, 0f, 0f);   // level with the hull on its right
            var flat = StoatSlingMath.StrokeHole(pos, Vector3.forward, Vector3.right, other, 0f, 90f);
            Assert.AreEqual(0f, Vector3.Distance(pos + new Vector3(-75f, 0f, 0f), flat), 1e-3f, "no lean: the exact mirror, on the left");
            var leaned = StoatSlingMath.StrokeHole(pos, Vector3.forward, Vector3.right, other, 20f, 90f);
            Assert.AreEqual(75f, Vector3.Distance(pos, leaned), 1e-3f, "equidistant");
            Assert.AreEqual(70f, Vector3.Angle(Vector3.forward, leaned - pos), 1e-2f, "20 deg toward the nose");
            Assert.Less(leaned.x, pos.x, "on the other side");
            // Up and forward are kept; only the right flips.
            var high = StoatSlingMath.StrokeHole(pos, Vector3.forward, Vector3.right, pos + new Vector3(30f, 20f, -10f), 0f, 90f);
            Assert.AreEqual(0f, Vector3.Distance(pos + new Vector3(-30f, 20f, -10f), high), 1e-3f);
            // Never further than the cap (the swing drifts out; inside its reach a stroke always catches), never past the nose.
            Assert.AreEqual(50f, Vector3.Distance(pos, StoatSlingMath.StrokeHole(pos, Vector3.forward, Vector3.right, other, 20f, 50f)), 1e-3f);
            var ahead = StoatSlingMath.StrokeHole(pos, Vector3.forward, Vector3.right, pos + new Vector3(10f, 0f, 60f), 60f, 90f);
            Assert.Less(Vector3.Angle(Vector3.forward, ahead - pos), 0.01f, "a lean larger than the angle stops on the nose");
            // The hull's frame, not the world's: the same stroke on a hull flying +x.
            var turned = StoatSlingMath.StrokeHole(Vector3.zero, Vector3.right, Vector3.back, new Vector3(0f, 0f, -75f), 0f, 90f);
            Assert.AreEqual(0f, Vector3.Distance(new Vector3(0f, 0f, 75f), turned), 1e-3f);
        }

        [Test]
        public void SwimmingStrokes_APressIsAStrokeOnlyWhileTheOtherHoleIsNear()
        {
            Assert.IsTrue(StoatSlingMath.Strokes(true, true, 150f, 100f));
            Assert.IsTrue(StoatSlingMath.Strokes(true, true, 200f, 100f), "up to 2 x its reach");
            Assert.IsFalse(StoatSlingMath.Strokes(true, true, 201f, 100f), "left behind");
            Assert.IsFalse(StoatSlingMath.Strokes(true, false, 40f, 100f), "never reached yet: the press is laid ahead");
            Assert.IsFalse(StoatSlingMath.Strokes(false, true, 40f, 100f), "no other hole");
        }

        [Test]
        public void ThePair_IsASecondHolePlacedOnTheOtherSideOfTheNose()
        {
            // Yash, 2026-12-10 (CONTROLS_PLAN Q3): the straight warp stays, made by placing a second hole on the other side
            // while the first is alive; no new button, no timing window. Offsets are in the hull's frame (x right, y up).
            Assert.IsTrue(StoatSlingMath.OppositeSides(new Vector3(-20f, 0f, 100f), new Vector3(30f, 0f, 80f)), "left and right");
            Assert.IsTrue(StoatSlingMath.OppositeSides(new Vector3(0f, 25f, 100f), new Vector3(0f, -25f, 100f)), "above and below");
            Assert.IsFalse(StoatSlingMath.OppositeSides(new Vector3(20f, 0f, 100f), new Vector3(60f, 10f, 40f)), "the same side");
            Assert.IsFalse(StoatSlingMath.OppositeSides(new Vector3(20f, 0f, 100f), new Vector3(0f, 30f, 100f)), "a right angle is no pair");
            Assert.IsFalse(StoatSlingMath.OppositeSides(Vector3.forward * 100f, new Vector3(30f, 0f, 80f)), "a hole on the nose has no side");
        }

        [Test]
        public void LoneTurnPairedWarp_TheSpawnRateCountsFromTheLastHole()
        {
            Assert.IsTrue(StoatSlingMath.LayReady(float.PositiveInfinity, 0.3f), "the first hole");
            Assert.IsTrue(StoatSlingMath.LayReady(0.3f, 0.3f));
            Assert.IsFalse(StoatSlingMath.LayReady(0.29f, 0.3f), "inside the cooldown: no hole");
            Assert.IsTrue(StoatSlingMath.LayReady(0f, 0f), "no cooldown");
            // Charge is the spawn rate: 0.3 s at rest, 0.1 s at level 10, floored at 0.05 s past it.
            var config = ScriptableObject.CreateInstance<StoatSlingConfigSO>();
            var cooldown = config.SwingLayCooldown;
            Assert.AreEqual(0.3f, cooldown.EvaluateAtNormalizedLevel(0f), 1e-5f);
            Assert.AreEqual(0.1f, cooldown.EvaluateAtNormalizedLevel(1f), 1e-5f);
            Assert.AreEqual(0.05f, cooldown.EvaluateAtNormalizedLevel(1.5f), 1e-5f);
            Object.DestroyImmediate(config);
        }

        [Test]
        public void PlacedHole_ShipsYashsNumbers_AndTheExecutorUsesThem()
        {
            var text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            // The reticle's plane (Yash, 2026-12-10): 100 ahead, out to 60 aside, at rest on the nose line (aimMinSide 20
            // is the autopilot's least now), the stick's position its place; the spawn rate is still Charge's.
            foreach (var row in new[] { "aimAhead: 85\n", "aimSideMax: 35\n", "aimMinSide: 20\n", "aimScalesWithReach: 1\n",
                         "aimEaseSeconds: 0.12\n", "aimReturnSeconds: 0.15\n", "aimDeadZone: 0.2\n", "aimCurve: 1.5\n", "aimBendFullTilt: 1\n", "aimFrame: 1\n", "placedSqueeze: 0.3\n", "touchPlacesOnLift: 1\n",
                         "aiAimSharpDegrees: 0\n",
                         "swingLayCooldown:\n    Enabled: 1\n    Value: 0.3\n    Min: 0.3\n    Max: 0.1\n    element: 1\n" })
                StringAssert.Contains("  " + row, text);
            // The two-trigger rows are gone: no fixed place, no pair window, no release delay.
            foreach (var gone in new[] { "swingAhead:", "swingSide:", "loneAhead:", "loneSide:", "pairWindowSeconds:", "pairTriggerMargin:",
                         "swingReleaseSeconds:", "aiWarpPressesPair:" })
                StringAssert.DoesNotContain("  " + gone, text, $"the retired row {gone} is back");
            StringAssert.Contains("  pairMergeSeconds: 0.4\n", Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSwingReticleConfig.asset"));
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("var at = StoatSlingMath.AimWorld(hull.position, hull.rotation, _aimLocal);", exec, "a press lays the hole at the reticle");
            StringAssert.Contains("StoatSlingMath.OppositeSides(_aimLocal, StoatSlingMath.AimLocal(hull.position, hull.rotation, other.Pos));", exec,
                "the pair is a second hole across the nose from a live one");
            StringAssert.Contains("StoatSlingMath.LayReady(Time.time - _lastLayAt, config.LayCooldownSeconds(_status))", exec);
            StringAssert.Contains("handler.NetStoatDipoleSink.Value = now;", exec, "the owner publishes the aim; every peer lays the same hole");
        }

        [Test]
        public void AimHelp_AFastThumbTurnsMore_ASlowOneThePlainRate_AndASwingSteersHarder()
        {
            // Yash, 2026-12-05: "swifting my thumbstick ... should rotate more ... moving my thumbstick slowly ... slow down".
            Assert.AreEqual(1f, StoatSlingMath.AimGain(0f, 2f, 5f, false, 2f), 1e-5f, "a still thumb: the plain rate");
            Assert.AreEqual(1f + 0.5f * 0.5f * 2f, StoatSlingMath.AimGain(2.5f, 2f, 5f, false, 2f), 1e-5f, "half way: smoothstep");
            Assert.AreEqual(2f, StoatSlingMath.AimGain(5f, 2f, 5f, false, 2f), 1e-5f, "a flick: all of flickMax");
            Assert.AreEqual(2f, StoatSlingMath.AimGain(50f, 2f, 5f, false, 2f), 1e-5f, "and no more");
            Assert.AreEqual(4f, StoatSlingMath.AimGain(5f, 2f, 5f, true, 2f), 1e-5f, "a hole swings you: x swingSteer on top");
            Assert.AreEqual(1f, StoatSlingMath.AimGain(5f, 1f, 5f, true, 1f), 1e-5f, "1 and 1 turn it off");
            Assert.Less(StoatSlingMath.AimGain(0.5f, 2f, 5f, false, 2f), 1.03f, "a slow correction stays small");

            // Travel: both sticks, a second; eased so one frame is not a flick.
            Assert.AreEqual(30f, StoatSlingMath.StickTravel(new Vector2(0.5f, 0f), Vector2.zero, Vector2.zero, Vector2.zero, 1f / 60f), 1e-3f);
            Assert.AreEqual(0f, StoatSlingMath.StickTravel(Vector2.one, Vector2.one, Vector2.one, Vector2.one, 1f / 60f), 1e-6f);
            float flick = StoatSlingMath.EaseFlick(0f, 30f, 1f / 60f, 0.15f);
            Assert.Less(flick, 4f, "one jittery frame is not a full flick");
            for (int i = 0; i < 30; i++) flick = StoatSlingMath.EaseFlick(flick, 30f, 1f / 60f, 0.15f);
            Assert.Greater(flick, 29f, "a held flick is felt within half a second");
        }

        [Test]
        public void AimHelp_TheForecastFliesTheSticks()
        {
            // No hole up: the forecast is the tail alone. Held still it flies straight on (the old overload, unchanged).
            var none = new StoatSlingMath.SwingPull();
            var points = new Vector3[600];
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, Vector3.zero, none, Vector3.zero, none,
                0f, 0f, 150f, InstantRules, 1f / 240f, 2f, 1f, points, out var still);
            Assert.AreEqual(1f, still.ReleaseForward.z, 1e-4f, "sticks still: straight on");
            // Yaw held at 90 deg/s for the 1 s tail: the arrow ends up a quarter turn round, the way VesselTransformer.Yaw turns.
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, new Vector3(0f, 90f, 0f), Vector3.zero,
                none, Vector3.zero, none, 0f, 0f, 150f, InstantRules, 1f / 240f, 2f, 1f, points, out var yaw);
            Assert.AreEqual(90f, Vector3.Angle(Vector3.forward, yaw.ReleaseForward), 2f, "yaw: a quarter turn");
            Assert.AreEqual((Quaternion.AngleAxis(90f, Vector3.up) * Vector3.forward).x, yaw.ReleaseForward.x, 0.05f, "to the yaw's side");
            // Pitch: about the hull's right, the sign VesselTransformer.Pitch uses (YSum about transform.right).
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, new Vector3(45f, 0f, 0f), Vector3.zero,
                none, Vector3.zero, none, 0f, 0f, 150f, InstantRules, 1f / 240f, 2f, 1f, points, out var pitch);
            var expect = Quaternion.AngleAxis(45f, Vector3.right) * Vector3.forward;
            Assert.AreEqual(45f, Vector3.Angle(Vector3.forward, pitch.ReleaseForward), 1.5f, "pitch: an eighth");
            Assert.AreEqual(Mathf.Sign(expect.y), Mathf.Sign(pitch.ReleaseForward.y), "the pitch's own way");

            // A swing with the sticks pitching: the exit leaves the swing's plane, so the pilot can aim it up or down.
            var hole = new Vector3(-35f, 0f, 150f);
            var pull = new StoatSlingMath.SwingPull { Up = true, Reach = 55f };
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, hole, pull, Vector3.zero, none, 0.5f, 0f,
                150f, InstantRules, 1f / 240f, 1.5f, 0f, points, out var flat);
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, new Vector3(-60f, 0f, 0f), hole, pull,
                Vector3.zero, none, 0.5f, 0f, 150f, InstantRules, 1f / 240f, 1.5f, 0f, points, out var lifted);
            Assert.AreEqual(0f, flat.ReleaseForward.y, 0.02f, "sticks still: the exit is in the swing's plane");
            Assert.Greater(Mathf.Abs(lifted.ReleaseForward.y), 0.1f, "pitching: the exit leaves it");
        }

        [Test]
        public void AimHelp_ShipsYashsNumbers_EverySpeedIs20PercentSlower_AndThePathfinderUsesThem()
        {
            var text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            foreach (var row in new[] { "flickTurnMax: 1.5\n", "flickTravelRate: 5\n", "flickEaseSeconds: 0.15\n", "swingSteerGain: 1.25\n" })
                StringAssert.Contains("  " + row, text);
            // Yash, 2026-12-05: "reduce the overall speed of the vessel by 20%". The warp, the pair and the kicks are all
            // multiples of the engine's speed, and the swing turns at v / d, so the one cruise carries every speed with it.
            var prefab = Read(Prefab);
            // ...and slower again on 2026-12-10 (Yash, after flying the aimed hole: "slow down ... vessel overall speed"): 48 -> 42.
            StringAssert.Contains("  DefaultThrottleScaler: 42\n", prefab, "60 x 0.8, then the feel pass");
            StringAssert.Contains("  cruiseSpeed: 42\n", prefab, "the lope reads the same at the new cruise");
            string path = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs");
            StringAssert.Contains("StoatSlingMath.SteerScale(_boost, sc.SteerSteadiness, sc.SteerFloor) * AimGain(sc) : 1f;", path,
                "a person's thumb only, folded into the one turn writer");
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("SteerRate = _pathfinder ? _pathfinder.StickSteerRate() : Vector3.zero,", exec,
                "the reticle's forecast flies the sticks");
            StringAssert.Contains("public Vector3 StickSteerRate()", path, "read where the turn is written");
        }

        [Test]
        public void SwimmingStrokes_HandOverLetsTheOldHoleGo_BothPullKeepsItAndCountsFromTheCatch()
        {
            var old = new StoatSlingMath.SwingPull { Up = true, Pulling = true, Turned = 70f, Reach = 100f, Distance = 75f };
            var kept = old;
            Assert.IsTrue(StoatSlingMath.StrokeCatch(ref kept, StoatSlingMath.SwimRule.HandOver), "Hand-over: it collapses");
            Assert.AreEqual(70f, kept.Turned);
            Assert.IsFalse(StoatSlingMath.StrokeCatch(ref kept, StoatSlingMath.SwimRule.BothPull), "Both pull: it stays");
            Assert.AreEqual(0f, kept.Turned, "and the pair's turn counts from the stroke");
            var idle = new StoatSlingMath.SwingPull { Up = true, Turned = 5f };
            Assert.IsFalse(StoatSlingMath.StrokeCatch(ref idle, StoatSlingMath.SwimRule.HandOver), "a hole not pulling is left alone");
            Assert.AreEqual(5f, idle.Turned);

            // Both pull: a stroke's hole left 2 x reach behind while the other still pulls collapses alone.
            var far = new StoatSlingMath.SwingPull { Up = true, Pulling = true, Reach = 100f, Distance = 210f };
            var near = new StoatSlingMath.SwingPull { Up = true, Pulling = true, Reach = 100f, Distance = 80f, Stroke = true };
            Assert.IsTrue(StoatSlingMath.StrokeDropsFar(far, near, StoatSlingMath.SwimRule.BothPull));
            Assert.IsFalse(StoatSlingMath.StrokeDropsFar(far, near, StoatSlingMath.SwimRule.HandOver));
            Assert.IsFalse(StoatSlingMath.StrokeDropsFar(near, far, StoatSlingMath.SwimRule.BothPull), "the near one stays");
            near.Stroke = false;
            Assert.IsFalse(StoatSlingMath.StrokeDropsFar(far, near, StoatSlingMath.SwimRule.BothPull), "a pair pass is untouched");
        }

        [Test]
        public void SwimmingStrokes_HandOverSwimsYouTheOtherWay_BothPullIsAPairTheHarderTriggerWins()
        {
            // Circling LT's hole (75 u to the left, pulling), RT is pressed: its hole is LT's mirror, a little forward.
            var lt = new Vector3(-75f, 0f, 0f);
            var a = new StoatSlingMath.SwingPull { Up = true, Pulling = true, Reach = 100f, Distance = 75f, Turned = 30f,
                Axis = StoatSlingMath.SwingAxis(Vector3.forward, lt, Vector3.up) };
            var rt = StoatSlingMath.StrokeHole(Vector3.zero, Vector3.forward, Vector3.right, lt, 20f, 90f);
            var b = new StoatSlingMath.SwingPull { Up = true, Reach = 100f, Stroke = true };
            var turning = a.Axis * 140f;   // the eased turn already swinging round LT

            // Turned from the heading at the stroke's catch to the heading the throw settles on (+ is to the right).
            float Swum(StoatSlingMath.SwimRule rule, float squeezeA, float squeezeB)
            {
                var rules = ShippedRules;
                rules.Rule = rule;
                var points = new Vector3[2000];
                StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, turning, lt, a, rt, b, squeezeA, squeezeB, 188f,
                    rules, 1f / 240f, 6f, 1f, points, out var f);
                Assert.GreaterOrEqual(f.CatchIndex, 0, $"{rule}: the stroke catches");
                Assert.GreaterOrEqual(f.ReleaseIndex, 0, $"{rule}: and lets go");
                var atCatch = (points[f.CatchIndex + 1] - points[f.CatchIndex]).normalized;
                return Vector3.SignedAngle(atCatch, f.ReleaseForward, Vector3.up);
            }

            // Hand-over: the old hole lets go at the catch, and the stroke swims you round to the right.
            Assert.Greater(Swum(StoatSlingMath.SwimRule.HandOver, 0.3f, 0.6f), 60f, "Hand-over: swum round to the right");
            // Both pull, both still held: a pair, and the harder trigger bends space its way ...
            Assert.Greater(Swum(StoatSlingMath.SwimRule.BothPull, 0.3f, 1f), 30f, "Both pull: the harder stroke wins");
            // ... while an even squeeze flies on between them, near straight: fast left-right strokes swim straighter.
            Assert.Less(Mathf.Abs(Swum(StoatSlingMath.SwimRule.BothPull, 0.6f, 0.6f)), 30f, "Both pull: an even pair flies on");
        }

        [Test]
        public void SmoothFeel_TheTurnEasesIn_AndOut_NeverJumping_AtAnyFrameRate()
        {
            // "I don't want super fast movement. I want gradual slurping."
            var target = Vector3.up * 150f;
            var first = StoatSlingMath.EaseTurn(Vector3.zero, target, 1f / 60f, 0.2f);
            Assert.Less(first.magnitude, 0.1f * 150f, "one frame in: a slurp, not a snap");
            Assert.Greater(first.magnitude, 0f);
            // Exponential: 0.2 s at 30 fps and at 240 fps end in the same place.
            Vector3 slow = Vector3.zero, fast = Vector3.zero;
            for (int i = 0; i < 6; i++) slow = StoatSlingMath.EaseTurn(slow, target, 1f / 30f, 0.2f);
            for (int i = 0; i < 48; i++) fast = StoatSlingMath.EaseTurn(fast, target, 1f / 240f, 0.2f);
            Assert.AreEqual(slow.magnitude, fast.magnitude, 1e-2f);
            Assert.AreEqual(150f * (1f - Mathf.Exp(-1f)), fast.magnitude, 0.05f, "63 % of the way at one ease");
            // No ease: the target at once (the swing before 2026-12-04).
            Assert.AreEqual(target, StoatSlingMath.EaseTurn(Vector3.zero, target, 1f / 60f, 0f));
            // After the throw the turn dies away over rate x ease degrees: the heading you settle on.
            Assert.AreEqual(30f, StoatSlingMath.EaseTail(target, 0.2f), 1e-4f);
            float tail = 0f;
            var r = target;
            for (int i = 0; i < 2400; i++) { r = StoatSlingMath.EaseTurn(r, Vector3.zero, 1f / 240f, 0.2f); tail += r.magnitude / 240f; }
            Assert.AreEqual(30f, tail, 0.5f, "the tail the forecast and the autopilot allow for");
            var settled = StoatSlingMath.Settled(Vector3.forward, target, 0.2f);
            Assert.AreEqual(30f, Vector3.Angle(Vector3.forward, settled), 1e-2f);
        }

        [Test]
        public void SmoothFeel_TheHullIsHeldOnTheCircle()
        {
            Assert.AreEqual(1f, StoatSlingMath.HoldCircle(Vector3.forward, Vector3.left, 90f, 3f), 1e-4f, "level: on the circle");
            Assert.Greater(StoatSlingMath.HoldCircle(Vector3.forward, new Vector3(-1f, 0f, -0.3f), 90f, 3f), 1f, "behind: pulled harder");
            Assert.Less(StoatSlingMath.HoldCircle(Vector3.forward, new Vector3(-1f, 0f, 0.3f), 90f, 3f), 1f, "ahead: softer");
            Assert.AreEqual(1f, StoatSlingMath.HoldCircle(Vector3.forward, Vector3.back, 90f, 0f), "no gain: untouched");
            Assert.AreEqual(3f, StoatSlingMath.HoldCircle(Vector3.forward, Vector3.back, 90f, 6f), 1e-4f, "within 0.25..3");
        }

        [Test]
        public void SmoothFeel_ShippedSwing_KeepsTheHoleNearTheCentre_AndAFullSqueezeStillTurnsYouRound()
        {
            // The shipped hole, 75 u to the left at a swing's ~188 u/s, eased: the hull stays near its circle round the hole,
            // turns slower than the 360 deg/s it could before, and still settles turned round.
            var hole = new Vector3(-75f, 0f, 150f);
            var pull = new StoatSlingMath.SwingPull { Up = true, Reach = 100f };
            var none = new StoatSlingMath.SwingPull();
            var points = new Vector3[1200];
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, hole, pull, Vector3.zero, none, 1f, 0f,
                188f, ShippedRules, 1f / 240f, 4f, 0f, points, out var f);
            Assert.GreaterOrEqual(f.CatchIndex, 0);
            Assert.GreaterOrEqual(f.ReleaseIndex, 0);
            Assert.Less(f.ReleaseForward.z, -0.97f, $"settled turned round ({f.ReleaseForward})");
            float maxTurn = 0f;
            for (int i = f.CatchIndex + 1; i <= f.ReleaseIndex; i++)
            {
                float d = Vector3.Distance(points[i], hole);
                Assert.That(d, Is.InRange(0.85f * 75f, 1.35f * 75f), $"point {i}: near the circle round the hole");
                if (i > f.CatchIndex + 1)
                {
                    var t0 = points[i - 1] - points[i - 2];
                    var t1 = points[i] - points[i - 1];
                    maxTurn = Mathf.Max(maxTurn, Vector3.Angle(t0, t1) * 240f);
                }
            }
            Assert.Less(maxTurn, 185f, "never faster than the 180 deg/s cap");
        }

        [Test]
        public void Pair_AboutTheMiddleFliesStraight_NearAHoleItBends_AndItIsContinuous()
        {
            // About the middle: straight (the raw pulls would bend it 11.5 deg at 5 u off).
            Assert.AreEqual(11.5f, Mathf.Abs(Fly(-5f, straighten: 0f).Yaw), 0.5f, "raw, for comparison");
            Assert.Less(Mathf.Abs(Fly(-5f).Yaw), 1.5f, "5 u off the middle: near straight");
            Assert.Less(Mathf.Abs(Fly(12f).Yaw), 3f, "12 u off (of 35): still near straight");
            Assert.Less(Fly(-5f).Yaw, 0f, "still a touch left of the middle turns left");
            Assert.Greater(Fly(5f).Yaw, 0f, "and right, right");
            Assert.AreEqual(Fly(-5f).Yaw, -Fly(5f).Yaw, 0.05f, "mirrored");
            // Close by one hole the bend comes back; a lone hole bends in full.
            Assert.Less(Fly(-20f).Yaw, -10f, "15 u from LT's hole: it bends left");
            Assert.AreEqual(-52.5f, Fly(-20f, right: false).Yaw, 1f, "LT alone: the full swing");
            // No jump across the middle: the turn rises steadily, the push changes gently.
            float last = Fly(-16f).Yaw, lastPush = Fly(-16f).Push;
            for (float x = -15f; x <= 15f; x += 1f)
            {
                var pass = Fly(x);
                Assert.Greater(pass.Yaw, last, $"the turn rises steadily across the middle (x = {x})");
                Assert.Less(pass.Yaw - last, 3f, $"no jump at x = {x}");
                Assert.Less(Mathf.Abs(pass.Push - lastPush), 0.1f, $"the push has no jump at x = {x}");
                last = pass.Yaw;
                lastPush = pass.Push;
            }
            // The push still pays the clean line: further off the middle, less of it.
            Assert.Greater(Fly(0f).Push, Fly(4f).Push);
            Assert.Greater(Fly(4f).Push, Fly(10f).Push);
        }

        [Test]
        public void Pair_HolesLaidAtDifferentMoments_StillNearStraight_ButAWeakerThrow()
        {
            var level = Fly(0f);
            var late = Fly(0f, rightLag: 20f);      // RT pressed ~0.13 s after LT
            var later = Fly(0f, rightLag: 40f);
            Assert.Less(Mathf.Abs(late.Yaw), 4f, "straightened: the raw pulls would bend it 40 deg");
            Assert.Greater(Mathf.Abs(Fly(0f, rightLag: 20f, straighten: 0f).Yaw), 35f, "raw, for comparison");
            Assert.Less(Mathf.Abs(later.Yaw), 6f);
            Assert.Less(late.Yaw, 0f, "what is left leans toward the hole reached first (LT's)");
            Assert.Greater(Fly(0f, rightLag: -20f).Yaw, 0f);
            Assert.Less(late.Push, level.Push - 0.2f, "not on one line: a weaker forward push");
            Assert.Less(later.Push, late.Push);
        }

        [Test]
        public void PairMaths_CancelPushClockAndStraighten()
        {
            Assert.AreEqual(0f, StoatSlingMath.PairBalance01(100f, 0f), 1e-6f, "one hole");
            Assert.AreEqual(0.5f, StoatSlingMath.PairBalance01(100f, 50f), 1e-6f);
            Assert.AreEqual(1f, StoatSlingMath.PairBalance01(80f, 80f), 1e-6f);
            Assert.AreEqual(90f, StoatSlingMath.PairPullDegrees(90f, 15f, 90f, 0f), 1e-4f, "alone: the stick's angle");
            Assert.AreEqual(52.5f, StoatSlingMath.PairPullDegrees(90f, 15f, 90f, 1f), 1e-4f, "matched: the middle angle");
            Assert.AreEqual(1f, StoatSlingMath.PullScale(100f, 150f), 1e-6f);
            Assert.AreEqual(0.5f, StoatSlingMath.PullScale(300f, 150f), 1e-6f, "the strongest is held at the cap, the other shrinks with it");
            Assert.AreEqual(0f, StoatSlingMath.PairCancel01(50f, 50f), 1e-6f, "one hole: nothing cancelled");
            Assert.AreEqual(1f, StoatSlingMath.PairCancel01(0f, 100f), 1e-6f);
            Assert.AreEqual(0.75f, StoatSlingMath.PairCancel01(25f, 100f), 1e-6f);
            Assert.AreEqual(0f, StoatSlingMath.PairCancel01(0f, 0f), 1e-6f, "no pass, no push");
            Assert.AreEqual(1f, StoatSlingMath.PairClose01(105f, 0.35f, 150f), 1e-4f, "both holes at the cap all the way");
            Assert.AreEqual(0.5f, StoatSlingMath.PairClose01(52.5f, 0.35f, 150f), 1e-4f, "a slow or wide pass");
            Assert.AreEqual(2f, StoatSlingMath.PairFlingClock(2f, 0f, 0.3f, 1.6f), 1e-5f);
            Assert.AreEqual(2.6f, StoatSlingMath.PairFlingClock(2f, 1f, 0.3f, 1.6f), 1e-5f);
            Assert.AreEqual(3.2f, StoatSlingMath.PairFlingClock(2f, 1f, 1f, 1.6f), 1e-5f, "never past speedCapShare x the swing's clock");

            // Straighten: nothing for one hole, all of its share between two even pulls, a smooth fade between.
            Assert.AreEqual(0f, StoatSlingMath.PairStraighten(0f, 0.9f, 0.5f), 1e-6f, "one hole");
            Assert.AreEqual(0.9f, StoatSlingMath.PairStraighten(0.5f, 0.9f, 0.5f), 1e-6f);
            Assert.AreEqual(0.9f, StoatSlingMath.PairStraighten(1f, 0.9f, 0.5f), 1e-6f);
            Assert.AreEqual(0.45f, StoatSlingMath.PairStraighten(0.25f, 0.9f, 0.5f), 1e-6f, "smoothstep's middle");
            Assert.AreEqual(0f, StoatSlingMath.PairStraighten(1f, 0f, 0.5f), 1e-6f, "0 = the raw sum");
            // A hole counts on the approach, pulling or not, inside its presence reach only.
            var near = new StoatSlingMath.SwingPull { Up = true, Reach = 55f, Distance = 60f };
            var other = new StoatSlingMath.SwingPull { Up = true, Reach = 55f, Distance = 60f, Pulling = true };
            Assert.AreEqual(1f, StoatSlingMath.PresenceBalance01(near, other, 150f, 2f), 1e-5f);
            near.Distance = 120f;
            Assert.AreEqual(0f, StoatSlingMath.PresenceBalance01(near, other, 150f, 2f), 1e-6f, "out of its presence reach");
            near.Up = false;
            near.Distance = 30f;
            Assert.AreEqual(0f, StoatSlingMath.PresenceBalance01(near, other, 150f, 2f), 1e-6f, "a collapsed hole is not there");
        }

        [Test]
        public void AHole_LivesItsFullTime_HeldOrNot_AndNeverCollapsesMidSwing()
        {
            // Yash, 2026-12-10 (CONTROLS_PLAN Q6): a placed hole lives its full swingSeconds whether or not RT is held.
            Assert.IsFalse(StoatSlingMath.HoleCollapses(0f, 4f, false), "just placed");
            Assert.IsFalse(StoatSlingMath.HoleCollapses(3.99f, 4f, false), "a tapped hole is still there at 3.99 s");
            Assert.IsTrue(StoatSlingMath.HoleCollapses(4f, 4f, false), "its time is up");
            Assert.IsFalse(StoatSlingMath.HoleCollapses(9f, 4f, true), "swinging you: it stays until it lets you go");
            // Flown past without a swing it lives on (to eat prisms) but is no longer a hole ahead.
            Assert.IsTrue(StoatSlingMath.HolePassed(Vector3.forward, new Vector3(0f, 0f, -120f), 100f, false));
            Assert.IsFalse(StoatSlingMath.HolePassed(Vector3.forward, new Vector3(0f, 0f, -80f), 100f, false), "still inside its reach");
            Assert.IsFalse(StoatSlingMath.HolePassed(Vector3.forward, new Vector3(20f, 0f, 120f), 100f, false), "ahead");
            Assert.IsFalse(StoatSlingMath.HolePassed(Vector3.forward, new Vector3(0f, 0f, -120f), 100f, true), "swinging you");
        }

        [Test]
        public void OneHolePerTrigger_BothCanBeUp_NothingSnaps()
        {
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("readonly SwingHoleState[] _swing = new SwingHoleState[2];", exec, "two holes at most");
            StringAssert.Contains("if (_swing[i].Up) EndSwing(i, flung: false);", exec, "a third press replaces the older hole only");
            StringAssert.DoesNotContain("One per Stoat", exec);
            // The AI's presses and releases go through the replicated path, as a person's do.
            StringAssert.Contains("handler.PerformShipControllerActionsReplicated(ie);", exec);
            StringAssert.Contains("handler.StopShipControllerActionsReplicated(ie);", exec);
            string text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            foreach (var row in new[] { "pairSpeedBonus: 0.25\n", "pairFlingShare: 0.3\n",
                         // "from an approximate middle position should always slingshot straight".
                         "pairStraighten: 0.9\n", "pairFullBalance: 0.5\n", "pairPresenceReach: 2\n" })
                StringAssert.Contains("  " + row, text);
            // The pass's forward push is paid on the flight clock, by its one writer.
            string path = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs");
            StringAssert.Contains("sc.OrbitSpeedBonus + _sling.PairSpeedBonus", path);
        }


        // ------------------------------------------------------------------ steering at speed (Yash, 2026-12-03: "the faster the
        // vessels move, the more controlled its orientation should be on the thumbsticks")

        [Test]
        public void SteerScale_HoldsTheSticksTurnSteadyAsTheWarpRunsItFaster()
        {
            Assert.AreEqual(1f, StoatSlingMath.SteerScale(1f, 1f, 0.3f), 1e-6f, "at cruise: untouched");
            Assert.AreEqual(1f, StoatSlingMath.SteerScale(0.5f, 1f, 0.3f), 1e-6f, "a slow clock never speeds the stick up");
            Assert.AreEqual(1f, StoatSlingMath.SteerScale(2.6f, 0f, 0.3f), 1e-6f, "steadiness 0: the old feel");
            // Steadiness 1: the transformer's turn is stick x rate x scale x (dt x clock), so clock x scale = 1 - the stick
            // turns you as many degrees a second at any warp as at cruise.
            foreach (var clock in new[] { 1.5f, 2f, 2.6f })
                Assert.AreEqual(1f, clock * StoatSlingMath.SteerScale(clock, 1f, 0.3f), 1e-5f, $"clock {clock}");
            Assert.Less(StoatSlingMath.SteerScale(2f, 1.5f, 0.1f), StoatSlingMath.SteerScale(2f, 1f, 0.1f), "more steadiness, steadier");
            Assert.AreEqual(0.3f, StoatSlingMath.SteerScale(9f, 2f, 0.3f), 1e-6f, "never under the floor");
            // Continuous: no step as the clock rises through cruise.
            Assert.AreEqual(1f, StoatSlingMath.SteerScale(1.001f, 1f, 0.3f), 1e-3f);
        }

        [Test]
        public void ThePathfinder_WritesTheSteadyTurnWithTheClock_AndHandsBothBack()
        {
            string path = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs");
            StringAssert.Contains("transformer.ExternalTurnRateMultiplier = sc && IsHumanPilot", path, "a person's thumb only");
            StringAssert.Contains("StoatSlingMath.SteerScale(_boost, sc.SteerSteadiness, sc.SteerFloor) * AimGain(sc) : 1f;", path);
            StringAssert.Contains("bool IsHumanPilot => _status != null && !_status.IsInitializedAsAI && !_status.AutoPilotEnabled;", path);
            StringAssert.Contains("transformer.ExternalTurnRateMultiplier = 1f;", path, "handed back at 1 with the clock");
            string text = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            StringAssert.Contains("  steerSteadiness: 1\n", text);
            StringAssert.Contains("  steerFloor: 0.3\n", text);
        }

        // ------------------------------------------------------------------ every AI flies the swing; the old kit is gone (2026-11-21)

        [Test]
        public void EveryStoatAI_FliesTheSwing_NoOtherSlingshotPathIsLeft()
        {
            // Yash, 2026-11-21: "make sure all AI uses our latest slingshot mechanics, and delete all other old pathfinding and
            // other mechanics". The executor has one press, the swing, and one autopilot, the swing's; no switch picks another.
            string exec = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            StringAssert.Contains("void LaySwing(float squeeze)", exec);
            StringAssert.Contains("void AutopilotSwing()", exec);
            foreach (var gone in new[] { "Trampoline", "StoatSkim", "Skimshell", "CatchPair", "SpawnPair", "SpawnCrystalPair", "AimedExit",
                                         "StepOrbit", "UsesSwing", "UsesSkim", "UsesTrampoline", "StoatDipoleExecutor" })
                StringAssert.DoesNotContain(gone, exec, $"the retired {gone} is back in the sling executor");
            // Every AI copy of the sling config carries no retired row.
            foreach (var path in new[] { "Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset",
                                         "Assets/Resources/AIBoostPolicies/StoatSlingConfig_Slingshot.asset",
                                         "Assets/Resources/AIBoostPolicies/StoatSlingConfig_Regatta.asset" })
            {
                string text = Read(path);
                foreach (var row in new[] { "  trampoline", "  skim:", "  aimedExit:", "  catchAhead:", "  orbitRadiusWide:",
                                            "  aiHoldForWindowDegrees:", "  aiReleaseConeDegrees:", "  halfGapHorizons:" })
                    StringAssert.DoesNotContain(row, text, $"{path}: a retired row ({row.Trim()}) is back");
            }
            // The field dipole's AI copies are gone with it.
            Assert.IsFalse(File.Exists("Assets/Resources/AIBoostPolicies/StoatDipoleConfig_Slingshot.asset"));
            Assert.IsFalse(File.Exists("Assets/Resources/AIBoostPolicies/StoatDipoleConfig_Warpline.asset"));
            // Warpline seats the Meerkat only (2026-10-27), so the Stoat's sling copy for it went too (2026-11-23).
            Assert.IsFalse(File.Exists("Assets/Resources/AIBoostPolicies/StoatSlingConfig_Warpline.asset"));
        }

        [Test]
        public void TheOldDrawingsStayGone_TheSwingReticleIsTheLocalPilotsOnly()
        {
            // Yash, 2026-11-21: "I see the pathfinding dotted line in Stoat AIs while playing slingshot"; 2026-11-22: "I dont need
            // to see the drawing line either". The pathfinder is the flight clock's warp alone: no reach ring, no exit line, no
            // fling ring, no Foresight, for any pilot. 2026-12-03 the swing reticle came back as ONE thing, drawn for "the
            // controlling player, not to others": the sling executor ticks it for its local human pilot only.
            string path = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs");
            StringAssert.Contains("transformer.FlightTimeScale = _boost;", path, "the warp (the swing's speed-up) stays");
            foreach (var gone in new[] { "WorldDots", "DrawRings", "AddSwingRings", "Foresight(", "PredictPath", "StoatPathfinderDots",
                                         "Camera", "Ring(" })
                StringAssert.DoesNotContain(gone, path, $"{gone} is back in the pathfinder");
            string sling = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs");
            foreach (var gone in new[] { "SwingExitHeading", "SwingFxAge", "SwingReachRadius" })
                StringAssert.DoesNotContain(gone, sling, $"{gone} (a drawing input) is back on the sling executor");
            foreach (var file in new[] { "StoatPathfinderDots.cs", "StoatPathfinderWorldDots.cs" })
                Assert.IsFalse(File.Exists("Assets/_Scripts/Controller/Vessel/R_VesselActions/" + file), $"{file} is back");
            foreach (var row in new[] { "  ringDotSpacing:", "  openColor:", "  worldDotMinPixels:" })
            {
                StringAssert.DoesNotContain(row, Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset"));
                StringAssert.DoesNotContain(row, Read("Assets/_SO_Assets/VesselActions/Stoat/StoatDipoleConfig.asset"));
            }
            StringAssert.Contains("if (!hull || !IsLocalHumanPilot || (_mode && !_mode.UsesOrbit))", sling, "the local pilot only");
            StringAssert.Contains("bool IsLocalHumanPilot => _status != null && _status.Player != null && _status.IsLocalUser &&", sling);
            StringAssert.Contains("GetDomainSignalColor(_status.Domain)", sling, "in the pilot's domain colour from the worn set");
            // The shipped config carries it, wired to its look and its material.
            StringAssert.Contains("  reticle: {fileID: 11400000, guid: b2dc375d981c413b8f3db47f1b00ce3f, type: 2}\n",
                Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset"));
            StringAssert.Contains("  material: {fileID: 2100000, guid: 485eb91e1a5e494bbcdd9433c9b75872, type: 2}\n",
                Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSwingReticleConfig.asset"));
            // Drawn after the black-hole lens, so the lens never bends or doubles it.
            StringAssert.Contains("renderPassEvent = RenderPassEvent.AfterRenderingTransparents + 1;",
                Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/StoatSwingReticlePass.cs"));
        }
    }
}
