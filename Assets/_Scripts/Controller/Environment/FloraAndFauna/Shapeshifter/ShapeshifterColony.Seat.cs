using System;
using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // A colony a CELL is made for: always the same giant (the Luna Moth of Moth Court, the Kraken of the Kraken cell),
    // and, when it is given a seat, one that lives inside its cell instead of circling outside it (the globes of Volvox).
    // Docs/ECOSYSTEM.md section 72. A puppet needs nothing here but the team it wears: its colony, circle and place all
    // arrive in the host's topology.
    public partial class ShapeshifterColony
    {
        [Header("A colony its cell is made for")]
        [Tooltip("The library's key of the colony it is always born as (great_volvox, luna_moth, kraken). Empty: one of its tier's, at random.")]
        [SerializeField] string bornAs = "";

        [Tooltip("The radius of the circle it swims INSIDE its cell, in units. Up to six share three crossing circles and never meet (ShapeshifterSeats). 0: it circles outside the membrane.")]
        [SerializeField, Min(0f)] float seatRadius;

        [Tooltip("A seated colony wears its seat's team: its recipe's leading colour becomes that team's, the others follow round. Off: it wears its recipe's own colours.")]
        [SerializeField] bool wearsItsTeam;

        static readonly List<ShapeshifterColony> s_seated = new();
        int _seat = -1, _leadDomain;

        /// <summary>The seat it holds inside its cell, or -1 when it circles outside.</summary>
        public int Seat => _seat;

        /// <summary>The colony it is born as when no swarm made it: the one it is named for, or one of its tier's.</summary>
        int ColonyToBeBornAs()
        {
            if (string.IsNullOrEmpty(bornAs)) return RandomColony();
            return Array.FindIndex(_lib.Colonies, c => c.Key == bornAs);
        }

        /// <summary>The host: take the lowest free seat of its cell, and its team. The dance has one phase, so it falls in
        /// with whoever is already seated. False when it has no seat (none authored, or all six held).</summary>
        bool TakeSeat(Vector3 centre)
        {
            if (seatRadius <= 0f) return false;
            float phase = UnityEngine.Random.Range(0f, Mathf.PI * 2f);
            int held = 0;
            for (int i = s_seated.Count - 1; i >= 0; i--)
            {
                var other = s_seated[i];
                if (!other) { s_seated.RemoveAt(i); continue; }
                if (other.HostCell != HostCell || !Mathf.Approximately(other.seatRadius, seatRadius)) continue;
                held |= 1 << other._seat;
                phase = other._theta - other._seatAngle;
            }
            for (int seat = 0; seat < ShapeshifterSeats.Count && _seat < 0; seat++)
                if ((held & (1 << seat)) == 0) _seat = seat;
            if (_seat < 0) return false;

            // the circle as a lean and a heading, which is what the topology carries (S4), and where its angle 0 is there
            _orbit = ShapeshifterSeats.Circle(_seat, centre.x, centre.y, centre.z, seatRadius).AsAround(out _tilt, out _heading, out float zero);
            _seatAngle = zero + ShapeshifterSeats.Phase(_seat);
            _theta = phase + _seatAngle;
            _wantRadius = seatRadius;
            if (wearsItsTeam) domain = (Domains)ShapeshifterSeats.TeamOf(_seat);
            s_seated.Add(this);
            return true;
        }

        float _seatAngle;

        /// <summary>The domain a member of this crystal wears: its recipe's, or its seat's team's turn of it.</summary>
        Domains WornDomain(int token)
        {
            int own = ShapeshifterRecipes.DomainOf(token);
            return wearsItsTeam ? (Domains)ShapeshifterSeats.Worn(own, LeadDomain(), (int)domain) : (Domains)own;
        }

        /// <summary>The domain most of its recipe's crystals are, at its full count: the colour of its body.</summary>
        int LeadDomain()
        {
            if (_leadDomain > 0) return _leadDomain;
            var recipe = _recipes.Recipe(_colony, _lib.Colonies[_colony].Hi);
            var counts = new int[5];
            for (int t = 0; t < recipe.Length; t++) counts[ShapeshifterRecipes.DomainOf(t)] += recipe[t];
            for (int d = 1; d < counts.Length; d++)
                if (counts[d] > counts[_leadDomain]) _leadDomain = d;
            return _leadDomain;
        }
    }
}
