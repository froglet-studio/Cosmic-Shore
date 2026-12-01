using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Bloomrush's I3 rung: each team's own Mass and Space crystals, alternating so the per-team count splits evenly
    /// (4 = 2 + 2). The rung, the count, the places and the regrow delay are the platform ladder's; only the second
    /// element is this mode's.
    /// </summary>
    public sealed class BloomrushTeamCrystals
    {
        sealed class Slot
        {
            public Vector3 Position;
            public Domains Team;
            public Element Element;
            public Crystal Crystal;
            public ElementalCrystalImpactor Impactor;
            public float RegrowAt = -1f;
        }

        readonly List<Slot> _slots = new();
        readonly List<Vector3> _points = new();

        /// <summary>The element of a team's crystal number <paramref name="index"/>: Mass, Space, Mass, Space.</summary>
        public static Element ElementAt(int index) => index % 2 == 0 ? Element.Mass : Element.Space;

        public void Lay(MultiplayerMiniGameControllerBase owner, GameDataSO gameData)
        {
            Clear();
            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 1;
            int perTeam = owner.LadderCrystalsPerTeam;
            if (!ElementLadder.HasTeamCrystals(intensity) || perTeam <= 0) return;

            for (int d = 0; d < GameDataSO.ActiveDomains.Length; d++)
            {
                var team = GameDataSO.ActiveDomains[d];
                if (!IsFlown(gameData, team)) continue;
                _points.Clear();
                // One seeded stream per team, so a team's places do not move when another team joins.
                var rng = new System.Random(unchecked((int)GameModes.Bloomrush * 7919 + intensity * 31 + (int)team));
                owner.CollectLadderCrystalPoints(team, perTeam, rng, _points);
                for (int i = 0; i < _points.Count; i++)
                {
                    var slot = new Slot { Position = _points[i], Team = team, Element = ElementAt(i) };
                    _slots.Add(slot);
                    Mint(slot);
                }
            }
        }

        public void Clear()
        {
            for (int i = 0; i < _slots.Count; i++)
                if (_slots[i].Crystal) Object.Destroy(_slots[i].Crystal.gameObject);
            _slots.Clear();
        }

        public void Regrow(float regrowSeconds)
        {
            float now = Time.time;
            for (int i = 0; i < _slots.Count; i++)
            {
                var slot = _slots[i];
                if (slot.Crystal && slot.Impactor && !slot.Impactor.HasBeenCollected) continue;
                if (slot.RegrowAt < 0f) { slot.RegrowAt = now + regrowSeconds; continue; }
                // A collected crystal destroys itself at the end of its capture; one still flying is left to finish.
                if (now < slot.RegrowAt || slot.Crystal) continue;
                Mint(slot);
            }
        }

        static bool IsFlown(GameDataSO gameData, Domains team)
        {
            var players = gameData.Players;
            for (int i = 0; players != null && i < players.Count; i++)
                if (players[i] != null && players[i].Domain == team) return true;
            return false;
        }

        static void Mint(Slot slot)
        {
            var set = ElementalCrystalSetSO.Load();
            var prefab = set != null ? set.GetPrefab(slot.Element) : null;
            if (prefab == null) return;

            var crystal = Object.Instantiate(prefab, slot.Position, Quaternion.identity);
            // Sized BEFORE Start(): Crystal stamps its value from lossyScale.
            crystal.transform.localScale = Vector3.one * ElementalCrystalSetSO.CrystalWorldScale;
            crystal.enabled = true;
            crystal.gameObject.SetActive(true);
            crystal.ApplyDomainPreview(slot.Team);

            var impactor = crystal.gameObject.AddComponent<ElementalCrystalImpactor>();
            impactor.Crystal = crystal;
            impactor.RestrictTo(slot.Team);
            if (set.CollectionEffects is { Length: > 0 })
                impactor.SetCollectionEffects(set.CollectionEffects);
            crystal.gameObject.AddComponent<ImpactCollider>().SetImpactor(impactor);

            slot.Crystal = crystal;
            slot.Impactor = impactor;
            slot.RegrowAt = -1f;
        }
    }
}
