using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Dustup's PETAL BANK (DUSTUP.md "The petal bank"): elemental crystals scattered through the Boneyard that grow
    /// back a while after they are taken. The dust takes only petals a rival HOLDS, and at I1 every hull starts with
    /// none, so without the bank there was nothing to shred and nothing to score. A crystal is a petal you carry, and
    /// a petal you carry is what a rival's dust is after: banking makes you stronger and worth dusting.
    ///
    /// <para>Peer-local and identical everywhere, Tapestry's recipe: the places and elements come from a seed, the
    /// count from the rung, and each peer regrows a slot a fixed time after it saw it taken. The Boneyard's own cell
    /// configs are not edited (Dog Fight and Salvo share them). Nothing here reads or writes a vessel.</para>
    /// </summary>
    public partial class DustupController
    {
        sealed class BankSlot
        {
            public Vector3 Position;
            public Element Element;
            public Crystal Crystal;
            public ElementalCrystalImpactor Impactor;
            public float RegrowAt = -1f;
        }

        static readonly Element[] PetalElements = { Element.Charge, Element.Mass, Element.Space, Element.Time };

        readonly List<BankSlot> _bank = new();
        Coroutine _bankRoutine;
        int _bankTaken, _bankRegrown;   // as this peer saw them, for the match-end line

        static bool IsLive(BankSlot slot) => slot.Crystal && slot.Impactor && !slot.Impactor.HasBeenCollected;

        /// <summary>Peer-local: called on every machine when the countdown ends (the intensity is synced by then).</summary>
        void LayBank()
        {
            ClearBank();
            _bankTaken = _bankRegrown = 0;
            int count = settings != null ? settings.CrystalCountFor(gameData.SelectedIntensity) : 0;
            if (count <= 0 || ElementalCrystalSetSO.Load() == null) return;

            Vector3 centre = arenaCell ? arenaCell.transform.position : Vector3.zero;
            var rng = new System.Random(settings.crystalScatterSeed);
            for (int i = 0; i < count; i++)
            {
                var element = ElementalCrystalSetSO.RandomElementFrom(rng);
                // Equal-volume scatter through the shell (cube root of a uniform draw).
                float r = settings.crystalScatterRadius * Mathf.Pow((float)rng.NextDouble(), 1f / 3f);
                float theta = (float)(rng.NextDouble() * Mathf.PI * 2f);
                float y = (float)(rng.NextDouble() * 2.0 - 1.0);
                float ring = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y));
                var slot = new BankSlot
                {
                    Position = centre + new Vector3(ring * Mathf.Cos(theta), y, ring * Mathf.Sin(theta)) * r,
                    Element = element,
                };
                _bank.Add(slot);
                Mint(slot);
            }

            if (settings.crystalRegrowSeconds > 0f) _bankRoutine = StartCoroutine(BankRoutine());
        }

        void ClearBank()
        {
            if (_bankRoutine != null) StopCoroutine(_bankRoutine);
            _bankRoutine = null;
            for (int i = 0; i < _bank.Count; i++)
                if (_bank[i].Crystal) Destroy(_bank[i].Crystal.gameObject);
            _bank.Clear();
        }

        /// <summary>A taken slot grows back <see cref="DustupSettingsSO.crystalRegrowSeconds"/> after this peer saw it go.</summary>
        IEnumerator BankRoutine()
        {
            var wait = new WaitForSeconds(0.5f);
            while (true)
            {
                yield return wait;
                float now = Time.time;
                for (int i = 0; i < _bank.Count; i++)
                {
                    var slot = _bank[i];
                    if (IsLive(slot)) continue;
                    if (slot.RegrowAt < 0f)
                    {
                        slot.RegrowAt = now + settings.crystalRegrowSeconds;
                        _bankTaken++;
                        continue;
                    }
                    // A collected crystal destroys itself at the end of its capture; one still flying is left to finish.
                    if (now < slot.RegrowAt || slot.Crystal) continue;
                    Mint(slot);
                    _bankRegrown++;
                }
            }
        }

        void Mint(BankSlot slot)
        {
            var set = ElementalCrystalSetSO.Load();
            var prefab = set != null ? set.GetPrefab(slot.Element) : null;
            if (prefab == null) return;

            var crystal = Instantiate(prefab, slot.Position, Quaternion.identity);
            // One size, one petal, like every elemental crystal. Sized before Start(): Crystal stamps its value
            // from lossyScale.
            crystal.transform.localScale = Vector3.one * ElementalCrystalSetSO.CrystalWorldScale;
            crystal.enabled = true;
            crystal.gameObject.SetActive(true);

            var impactor = crystal.gameObject.AddComponent<ElementalCrystalImpactor>();
            impactor.Crystal = crystal;
            if (set.CollectionEffects is { Length: > 0 })
                impactor.SetCollectionEffects(set.CollectionEffects);
            crystal.gameObject.AddComponent<ImpactCollider>().SetImpactor(impactor);

            slot.Crystal = crystal;
            slot.Impactor = impactor;
            slot.RegrowAt = -1f;
        }

        /// <summary>The nearest standing bank crystal within <paramref name="reach"/> of <paramref name="from"/>.</summary>
        bool TryNearestBankCrystal(Vector3 from, float reach, out Vector3 position)
        {
            position = default;
            float bestSqr = reach * reach;
            bool found = false;
            for (int i = 0; i < _bank.Count; i++)
            {
                var slot = _bank[i];
                if (!IsLive(slot)) continue;
                float d = (slot.Position - from).sqrMagnitude;
                if (d >= bestSqr) continue;
                bestSqr = d;
                position = slot.Position;
                found = true;
            }
            return found;
        }

        /// <summary>One line when the match ends, on the [Arcade] channel (off unless switched on in FrogletTools >
        /// Toolbox > Logging): the score, how much the bank was used, and the petals each pilot ended with.</summary>
        void LogMatchSummary(Domains winner, float seconds)
        {
            if (!CSDebug.IsVerbose(CSLogChannel.ArcadeMatch)) return;
            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 1;
            var scores = new System.Text.StringBuilder();
            int dc = Mathf.Clamp(gameData.RequestedDomainCount, 1, GameDataSO.ActiveDomains.Length);
            for (int i = 0; i < dc; i++)
            {
                var d = GameDataSO.ActiveDomains[i];
                scores.Append(i == 0 ? "" : ", ").Append(d).Append(' ').Append(rule.DomainValue(gameData, d));
            }
            var petals = new System.Text.StringBuilder();
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                if (players[i] == null) continue;
                petals.Append(petals.Length == 0 ? "" : ", ").Append(players[i].Domain).Append(' ').Append(PetalsHeld(players[i]));
            }
            int standing = 0;
            for (int i = 0; i < _bank.Count; i++) if (IsLive(_bank[i])) standing++;
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Dustup] I{intensity} ended at {seconds:F0} s, {winner} won: target {gameData.CombatPointTargetCount}, " +
                $"dustings {scores}; petal bank {_bank.Count} slots, {_bankTaken} taken, {_bankRegrown} regrown, " +
                $"{standing} standing; petals held at the end, by pilot's team: {petals}.");
        }

        /// <summary>Petals <paramref name="pilot"/> holds over the four elements, the number every peer agrees on:
        /// what a dust over them has to take.</summary>
        static int PetalsHeld(IPlayer pilot)
        {
            var abilities = pilot?.Vessel?.VesselStatus?.ElementalAbilityHandler;
            if (abilities == null) return 0;
            int n = 0;
            for (int i = 0; i < PetalElements.Length; i++) n += abilities.ReplicatedLevel(PetalElements[i]);
            return n;
        }
    }
}
