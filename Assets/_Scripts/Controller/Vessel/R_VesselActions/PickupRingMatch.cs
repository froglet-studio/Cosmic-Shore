using System.Text;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>What <see cref="PickupRingMatch"/> made of one laid ring.</summary>
    public enum PickupRingVerdict
    {
        /// <summary>The ring this pickup laid.</summary>
        Mine = 0,
        /// <summary>Another pickup laid it, or no pickup did (a joust, the tube ability).</summary>
        OtherPickup = 1,
        /// <summary>This pickup's ring, in another domain.</summary>
        WrongDomain = 2,
        /// <summary>This pickup's ring, but not shielded, so it has no octahedra to land on.</summary>
        WrongKind = 3,
    }

    /// <summary>
    /// Which laid ring belongs to a waiting <see cref="SquirrelCrystalMorph"/>, and a record of every
    /// ring it turned down, for the warning it gives up with.
    ///
    /// The ring is laid synchronously inside the pickup's own dispatch, so the test is IDENTITY
    /// (<see cref="CrystalPickupDispatch"/>). It used to be distance from the collect, which a guest
    /// fails by flying: its ring is laid a round trip later, wherever the ship has got to.
    /// </summary>
    public sealed class PickupRingMatch
    {
        readonly int _pickup;
        readonly Domains _domain;
        readonly StringBuilder _refusals = new();

        public PickupRingMatch(int pickup, Domains domain)
        {
            _pickup = pickup;
            _domain = domain;
        }

        /// <summary>Rings judged so far.</summary>
        public int Seen { get; private set; }

        /// <summary>Every refusal so far, in order, or "none".</summary>
        public string Refusals => _refusals.Length == 0 ? "none" : _refusals.ToString();

        /// <summary>Judges one ring; a refusal is recorded with its reason.
        /// <paramref name="distance"/> (ring to collect) is reported, never judged.</summary>
        public PickupRingVerdict Judge(int ringPickup, Domains ringDomain, PrismKind ringKind, float distance)
        {
            Seen++;
            if (_pickup == CrystalPickupDispatch.None || ringPickup != _pickup)
            {
                Refuse(ringPickup == CrystalPickupDispatch.None
                    ? "not laid by a crystal pickup"
                    : "laid by another pickup", distance);
                return PickupRingVerdict.OtherPickup;
            }
            if (ringDomain != _domain)
            {
                Refuse($"domain {ringDomain}, expected {_domain}", distance);
                return PickupRingVerdict.WrongDomain;
            }
            if (ringKind != PrismKind.Shielded)
            {
                Refuse($"kind {ringKind}, expected {PrismKind.Shielded}", distance);
                return PickupRingVerdict.WrongKind;
            }
            return PickupRingVerdict.Mine;
        }

        /// <summary>Records why the ring judged last could not be used after all.</summary>
        public void Refuse(string reason, float distance)
        {
            if (_refusals.Length > 0) _refusals.Append("; ");
            _refusals.Append("ring ").Append(Seen).Append(": ").Append(reason)
                     .Append(" (").Append(Mathf.RoundToInt(distance)).Append("u from the collect)");
        }
    }
}
