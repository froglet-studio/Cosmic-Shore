#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Mass-Space standard's wildlife (Garrett, 2026-12-09: "give them more reasonable and diverse ecology"): every
    /// Mass-Space arcade game flies a varied roster of the Mass and Space forms instead of its arena's tadpole and shark
    /// pair (<see cref="MassSpaceWildlifeSO"/>). The table's own checks are
    /// <c>Tools/Build/author_mass_space_wildlife.py --check</c> and <c>--self-test</c>.
    /// </summary>
    [TestFixture]
    public class MassSpaceWildlifeStandardTests
    {
        [Test]
        public void TheShippedRoster_IsVaried_MassAndSpaceForms_AndLightOnQuadFish()
        {
            var wildlife = Resources.Load<MassSpaceWildlifeSO>(MassSpaceWildlifeSO.ResourcePath);
            Assert.IsNotNull(wildlife, "Assets/Resources/MassSpaceWildlife.asset is missing");
            int caps = 0, quad = 0;
            var kinds = new HashSet<GameObject>();
            foreach (var species in wildlife.Species)
            {
                Assert.IsNotNull(species, "a null species slot");
                Assert.IsNotNull(species.FaunaPrefab, $"{species.name} has no prefab");
                Assert.That(species.Element, Is.EqualTo(Element.Mass).Or.EqualTo(Element.Space),
                    $"{species.name}: a Mass-Space game flies the Mass and Space forms");
                caps += species.MaxLivePopulation;
                if (species.FaunaPrefab.name.StartsWith("QuadFish")) quad += species.MaxLivePopulation;
                kinds.Add(species.FaunaPrefab.gameObject);
            }
            Assert.GreaterOrEqual(kinds.Count, 6, "Garrett asked for variety");
            Assert.LessOrEqual(caps, 30, "the wildlife must not crowd out the pilots");
            Assert.LessOrEqual(quad * 5, caps, "QuadFish toned way down");
        }

        [Test]
        public void ItCoversTheMassSpaceGames_AndNoGameFliesBothStandards()
        {
            var mass = Resources.Load<MassSpaceWildlifeSO>(MassSpaceWildlifeSO.ResourcePath);
            var charge = Resources.Load<ChargeWildlifeSO>(ChargeWildlifeSO.ResourcePath);
            Assert.IsNotNull(mass);
            Assert.IsTrue(mass.AppliesTo(GameModes.Rampage));
            Assert.IsTrue(mass.AppliesTo(GameModes.Haul));
            Assert.IsFalse(mass.AppliesTo(GameModes.WildlifeLiberation), "its creatures are the quarry");
            Assert.IsFalse(mass.AppliesTo(GameModes.BroodRush), "the arena keeps its broods");
            if (!charge) return;
            foreach (var mode in mass.Modes)
                Assert.IsFalse(charge.AppliesTo(mode), $"{mode} is in both standards");
        }
    }
}
#endif
