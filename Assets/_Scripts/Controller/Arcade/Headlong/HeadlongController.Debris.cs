using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Headlong's starting debris in the world (HEADLONG.md §0b): every peer lays <see cref="HeadlongDebris"/>' rubble
    /// from the broadcast course, in the hedges' prism, once a course. Lap 1 meets it whole and the plough's every block
    /// is ramp fuel; nothing stands it back up, so later laps meet what the plough threw aside. Returned to the pool with
    /// the stampede. Nothing here reads or writes a vessel.
    /// </summary>
    public partial class HeadlongController
    {
        const string DebrisOwnerId = "HeadlongDebris";

        [Header("Starting debris")]
        [Tooltip("Lay rubble on the line down every leg when the course is raised, so the plough has mass to hit (and the " +
                 "ramp's tank fills) from the first lap. Off = no debris.")]
        [SerializeField] bool layDebris = true;

        [Tooltip("The domain colour of the debris. Blue reads as the hedges' mass: ploughable and nobody's.")]
        [SerializeField] Domains debrisDomain = Domains.Blue;

        [Tooltip("An AI Rhino steers down the rubble: on a leg that still has a clump of debris lying ahead, it aims at " +
                 "the next one instead of its gate line (it flies 10-40 u off the line otherwise and ploughs almost none). " +
                 "A choice of the mode's AI, not of the vessel. Off = it flies its gate line.")]
        [SerializeField] bool aiPloughsDebris = true;

        [Tooltip("The nearest (u) a clump may lie ahead for the AI to aim at it: a lead point, never reached, so the AI " +
                 "holds the line through the clump it is in and looks to the next.")]
        [SerializeField, Min(10f)] float aiDebrisLeadMin = 60f;

        [Tooltip("The furthest (u) a clump may lie ahead for the AI to aim at it.")]
        [SerializeField, Min(50f)] float aiDebrisLeadMax = 260f;

        [Tooltip("How far out (u) along the bearing to the clump the AI's aim point is put: far enough that the corner " +
                 "brake reads a straight, not a tight turn onto a point 60 u away (which held it at cruise).")]
        [SerializeField, Min(50f)] float aiDebrisAimReach = 450f;

        [Tooltip("A clump with less than this share of its blocks still in place is ploughed: the AI looks past it.")]
        [SerializeField, Range(0f, 1f)] float aiDebrisLiveShare = 0.35f;

        readonly List<HeadlongDebris.Piece> _debrisPieces = new();
        // Per clump: its centre, its leg, its first piece and piece count (pieces are laid clump by clump).
        readonly List<(Vector3 Centre, int Leg, int First, int Count)> _debrisClumps = new();
        readonly HashSet<IPlayer> _aimingAtDebris = new();
        readonly List<Prism> _debrisPrisms = new();
        Transform _debrisRoot;

        /// <summary>Called once the hedges, the crystals and the ruins of the course are placed (the debris keeps off all three).</summary>
        void LayDebris(IReadOnlyList<HeadlongHedges.Hedge> hedges, IReadOnlyList<Vector3> crystals)
        {
            if (!layDebris || !hedgePrefab) return;
            HeadlongDebris.Lay(_course, Intensity, hedges, crystals, _ruinParts, _ruinLaid, _ruinWheels, _debrisPieces);
            if (_debrisPieces.Count == 0) return;
            _debrisRoot = new GameObject("HeadlongDebris").transform;
            var trail = new Trail();
            for (int i = 0; i < _debrisPieces.Count; i++)
            {
                var piece = _debrisPieces[i];
                if (_debrisClumps.Count == 0 || _debrisClumps[^1].Centre != piece.ClumpCentre)
                    _debrisClumps.Add((piece.ClumpCentre, piece.Leg, i, 0));
                var last = _debrisClumps[^1];
                _debrisClumps[^1] = (last.Centre, last.Leg, last.First, last.Count + 1);
                _debrisPrisms.Add(PrismTrailBuilder.LayOne(hedgePrefab,
                    new PrismLay(new SpawnPoint(piece.Position, piece.Rotation, piece.Scale), debrisDomain, PrismKind.Plain),
                    _debrisRoot, trail, DebrisOwnerId, admitAuthoredScale: true));
            }
        }

        /// <summary>Still lying where it was laid: alive, still debris, not thrown.</summary>
        bool InPlace(int i)
        {
            var prism = _debrisPrisms[i];
            return prism && !prism.destroyed && prism.ownerID == DebrisOwnerId &&
                   (prism.transform.position - _debrisPieces[i].Position).sqrMagnitude < 4f;
        }

        bool ClumpLive(int c)
        {
            var clump = _debrisClumps[c];
            int standing = 0;
            for (int i = clump.First; i < clump.First + clump.Count; i++)
                if (InPlace(i)) standing++;
            return standing >= aiDebrisLiveShare * clump.Count;
        }

        /// <summary>
        /// The AI's line down the rubble (server): on <paramref name="leg"/>, the nearest clump still lying between
        /// <see cref="aiDebrisLeadMin"/> and <see cref="aiDebrisLeadMax"/> ahead of the pilot along the leg, as a lead
        /// point. False when the leg has none left, and the gate steering flies the rest of the leg.
        /// </summary>
        bool TryDebrisAim(IPlayer pilot, Vector3 self, int leg, out Vector3 target)
        {
            target = default;
            _aimingAtDebris.Remove(pilot);
            if (!aiPloughsDebris || _debrisClumps.Count == 0) return false;
            int n = _course.Count;
            Vector3 legDir = (_course[(leg + 1) % n].Position - _course[leg].Position).normalized;
            float best = float.MaxValue;
            for (int c = 0; c < _debrisClumps.Count; c++)
            {
                var clump = _debrisClumps[c];
                if (clump.Leg != leg) continue;
                Vector3 to = clump.Centre - self;
                float ahead = Vector3.Dot(to, legDir);
                if (ahead < aiDebrisLeadMin || ahead > aiDebrisLeadMax || ahead >= best) continue;
                if (!ClumpLive(c)) continue;
                best = ahead;
                target = clump.Centre;
            }
            if (best == float.MaxValue) return false;
            Vector3 bearing = target - self;
            float range = bearing.magnitude;
            if (range > 1e-3f && range < aiDebrisAimReach) target = self + bearing * (aiDebrisAimReach / range);
            _aimingAtDebris.Add(pilot);
            return true;
        }

        protected override bool OverrideAimIsLead(IPlayer pilot) => _aimingAtDebris.Contains(pilot);

        void ClearDebris()
        {
            for (int i = 0; i < _debrisPrisms.Count; i++)
            {
                var prism = _debrisPrisms[i];
                if (prism && prism.ownerID == DebrisOwnerId && !EnvironmentPrismPool.TryRelease(prism))
                    Destroy(prism.gameObject);
            }
            _debrisPrisms.Clear();
            _debrisPieces.Clear();
            _debrisClumps.Clear();
            _aimingAtDebris.Clear();
            if (_debrisRoot && _debrisRoot.childCount == 0) Destroy(_debrisRoot.gameObject);
            _debrisRoot = null;
        }
    }
}
