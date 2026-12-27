using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// THE HOLDERS (play test, 2026-12-24). A hostile world was hostile in name only: its nucleus held nothing (flora is
    /// planted outside a control-zone nucleus, so only vessels lay mass there), so the squad's first trail made the squad
    /// the core's dominant domain, the world's creatures spawned in the squad's own colour from then on (the escort AI
    /// does not hunt them, the threat count does not see them, Scarab Reef's latchers ate 178 plates with "threats 0"),
    /// the cultivator took the world unopposed and the destroyer had nothing to destroy.
    ///
    /// <para>Now a rival crew holds each hostile world's core: when the Ark sets course for the world, the host releases
    /// <see cref="ArkEscortSO.HoldersFor"/> AI hulls of the world's opposing domain at its core, the way Hold the Core's
    /// retake crew is released (<c>VoyageRun.SendRetake</c>): ordinary AI players that build and fight by the rules every
    /// AI plays (a vessel never changes, PvP is petals only). By the time the squad arrives the core is theirs, so:
    /// the cultivator must out-grow them (<see cref="TryPacify"/> reads the squad's share of the core), the destroyer has
    /// their mass to tear down, and the creatures spawn in the holders' colour and come at the Ark as real threats.
    /// They leave when the squad takes the world, and when the Ark leaves it.</para>
    /// </summary>
    public sealed partial class ArkEscortRun
    {
        readonly List<IVessel> _holders = new();
        // Every holder's name this run, kept after it leaves: a plate it shot can fall after it is gone.
        readonly HashSet<string> _holderNames = new();
        int _holdersLeg = -1;

        /// <summary>The leg changed (<see cref="TrackLeg"/>): the last world's holders go home, the next world's take its core.</summary>
        void OpenHolders(int leg)
        {
            CloseHolders();
            _holdersLeg = leg;
            if (!_escort || _report == null || leg < 0 || leg >= _report.LegReports.Count || leg >= _cellOfLeg.Length) return;
            var r = _report.LegReports[leg];
            var cell = _cellOfLeg[leg];
            if (!cell || !r.Hostile || r.Pacified) return;
            int count = _escort.HoldersFor(_difficulty);
            var swapper = _context?.VesselInitializer;
            if (count <= 0 || !swapper || NetworkManager.Singleton == null || !NetworkManager.Singleton.IsServer) return;

            var rival = CellControlRules.Opposing(SquadDomain);
            var prefabs = swapper.VesselPrefabContainer;
            var core = cell.transform.position;
            float ring = HolderRing(cell) * 0.5f;
            int sent = 0;
            var hulls = _escort.HolderHulls;
            for (int i = 0; i < hulls.Count && sent < count; i++)
            {
                var hull = hulls[i];
                if (!VesselRequirement.IsConcrete(hull)) continue;
                if (prefabs && !prefabs.TryGetShipPrefab(hull, out _, reportMissing: false)) continue;
                var at = core + Quaternion.AngleAxis(120f * sent, Vector3.up) * Vector3.forward * ring + Vector3.up * (25f * sent);
                var pose = new Pose(at, Quaternion.LookRotation(Vector3.Cross(Vector3.up, at - core).normalized, Vector3.up));
                int forLeg = leg;
                swapper.RequestSpawnAiCompanion(hull, rival, pose, vessel =>
                {
                    if (!_active || _holdersLeg != forLeg) { swapper.DespawnAiCompanion(vessel); return; }
                    _holders.Add(vessel);
                    if (vessel?.VesselStatus is { } st && !string.IsNullOrEmpty(st.PlayerName)) _holderNames.Add(st.PlayerName);
                });
                sent++;
            }
            r.Holders = sent;
            if (sent > 0 && !string.IsNullOrEmpty(_escort.HoldersLine))
                Banner(ArkwayVoyageHud.Mood.Threat, TemplateText.Fill(_escort.HoldersLine, "name", r.Name, "count", sent.ToString()));
            CSDebug.LogVerbose(CSLogChannel.ToyBox, $"[ArkEscort] {r.Name}: {sent} {rival} holders take its core.");
        }

        /// <summary>The squad took the world (<see cref="TryPacify"/>): its holders leave.</summary>
        void HoldersFlee(int leg)
        {
            if (leg != _holdersLeg || _holders.Count == 0) return;
            CloseHolders();
            if (_escort && !string.IsNullOrEmpty(_escort.HoldersFledLine) && _report != null && leg < _report.LegReports.Count)
                Banner(ArkwayVoyageHud.Mood.Good, TemplateText.Fill(_escort.HoldersFledLine, "name", _report.LegReports[leg].Name));
        }

        /// <summary>Every holder goes home (leg change, pacify, the end of the escort).</summary>
        void CloseHolders()
        {
            var swapper = _context?.VesselInitializer;
            foreach (var h in _holders)
                if (swapper && Alive(h) != null) swapper.DespawnAiCompanion(h);
            _holders.Clear();
            _holdersLeg = -1;
        }

        bool IsHolderName(string name) => !string.IsNullOrEmpty(name) && _holderNames.Contains(name);

        /// <summary>A holder that strayed from its core is set back on it (the leash check, every couple of seconds).</summary>
        void LeashHolders()
        {
            if (_holders.Count == 0 || _holdersLeg < 0 || _holdersLeg >= _cellOfLeg.Length || !_escort) return;
            var cell = _cellOfLeg[_holdersLeg];
            if (!cell) return;
            var core = cell.transform.position;
            float leash = HolderRing(cell) * _escort.HolderLeash;
            for (int i = _holders.Count - 1; i >= 0; i--)
            {
                var status = Alive(_holders[i]);
                if (status == null || !status.Transform) { _holders.RemoveAt(i); continue; }
                var p = status.Transform.position;
                if ((p - core).sqrMagnitude <= leash * leash) continue;
                var at = core + Random.onUnitSphere * (HolderRing(cell) * 0.5f);
                _holders[i].SetPose(new Pose(at, Quaternion.LookRotation(core - at, Vector3.up)));
            }
        }

        /// <summary>The radius a world's holders work in: its nucleus, or a quarter of its membrane without one.</summary>
        static float HolderRing(Cell cell)
        {
            float membrane = cell.MembraneRadius > 1f ? cell.MembraneRadius : 1200f;
            float nucleus = cell.HasNucleusControlZone ? cell.NucleusWorldRadius : 0f;
            return nucleus > 1f ? nucleus : membrane * CoreShareWithoutNucleus;
        }
    }
}
