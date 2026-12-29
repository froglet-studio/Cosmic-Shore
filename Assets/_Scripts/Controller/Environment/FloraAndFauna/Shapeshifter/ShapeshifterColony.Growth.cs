using UnityEngine;

namespace CosmicShore.Gameplay
{
    // A colony a swarm merged into grows into its size by eating (Garrett, 2026-12-19: "new forms can grow into their
    // size by eating"): born the size its swarm's mass pays for, a Big or Giant grazes until it is its own size.
    // Docs/Studios/SHAPESHIFTERS.md, the colony table.
    public partial class ShapeshifterColony
    {
        /// <summary>Its size now, as a share of its own: 1 except while a merged colony grows into its size.</summary>
        float Grown => _shown;

        /// <summary>True while a merged colony is not yet its own size, or still owes for it (a swarm whose mimic was
        /// already its own size is weighed and may still owe).</summary>
        bool Growing => _shown != 1f || _growTo != 1f || _brought >= 0f;

        /// <summary>The share of its own size its mass has paid for (1 once it has).</summary>
        public float PaidShare => ShapeshifterGrowth.PaidShare(_brought, _eaten, _fullVolume);

        /// <summary>
        /// A merged colony's growth, every frame while it is growing: once its members are born, weigh the body at its
        /// own size; the size its mass pays for is the cube root of what it has over that (a body's volume goes as its
        /// size cubed); while that is short of its own size a Big or Giant grazes; the size it shows eases there.
        /// </summary>
        void GrowIntoSize(float dt)
        {
            if (_brought >= 0f && _born)
            {
                if (_fullVolume <= 0f) _fullVolume = WeighAtOwnSize();
                if (_fullVolume > 0f)
                {
                    float paid = PaidShare;
                    if (paid < 1f && _inside && !_departing && IsSimAuthority) Graze();
                    _growTo = ShapeshifterGrowth.SizeFor(PaidShare);
                    if (_growTo >= 0.9999f) { _growTo = 1f; _brought = -1f; }
                }
            }
            _shown = ShapeshifterGrowth.Step(_shown, _growTo, _growFrom, growSeconds, dt);
            if (_shown == 1f && _growTo == 1f) _growFrom = 1f;
        }

        /// <summary>What its members weigh (world volume) at its own size: each member's body at its station's size.</summary>
        float WeighAtOwnSize()
        {
            float v = 0f;
            for (int i = 0; i < _slots.Count; i++)
            {
                var m = _slots[i].Member;
                if (m && !m.IsDead) v += m.VolumeAt(_slots[i].Scale);
            }
            return v;
        }

        /// <summary>
        /// One mouthful (every <see cref="biteSeconds"/>): the next member in turn takes the nearest flora prism within
        /// <see cref="biteReach"/> that its diet allows. It eats only while it owes, and what it eats is counted by the
        /// cell's ecology like any free shapeshifter's meal.
        /// </summary>
        void Graze()
        {
            if (Time.time < _nextBite || _slots.Count == 0) return;
            _nextBite = Time.time + biteSeconds;
            var index = PrismSpatialIndex.EnsureInstance();
            if (index == null || !index.IsAvailable) return;
            _biteMember = (_biteMember + 1) % _slots.Count;
            var member = _slots[_biteMember].Member;
            if (!member || member.IsDead) return;
            var mouth = member.transform;
            var at = mouth.position;
            int found = index.QuerySphere(at, biteReach, FeedScratch);
            Prism meal = null;
            float bestSq = float.MaxValue;
            for (int i = 0; i < found; i++)
            {
                var p = FeedScratch[i];
                if (!IsFloraFood(p)) continue;
                float sq = (p.transform.position - at).sqrMagnitude;
                if (sq < bestSq) { bestSq = sq; meal = p; }
            }
            if (!meal) return;
            float volume = Mathf.Max(0f, meal.Volume);     // read before the consume
            if (BiteMass(meal, mouth, domain, name, true) != BiteResult.Ate) return;
            _eaten += volume;
            ShapeshifterFauna.ReportEaten(HostCell, volume);
        }

        /// <summary>A flora prism its diet allows: a plant's, not armoured past eating, prey where it lies.</summary>
        bool IsFloraFood(Prism p) =>
            p && !p.destroyed && !IsInedibleShield(p) && p is HealthPrism { LifeForm: Flora plant } && plant &&
            IsPreyForMe(p.transform.position, plant.domain);
    }
}
