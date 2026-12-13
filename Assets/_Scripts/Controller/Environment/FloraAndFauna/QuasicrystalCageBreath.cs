using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One breathing colony's books: which strut stands on which lattice edge, the cages those edges complete,
    /// the hops that are out, and the struts whose state is waiting to be looked at. Made when the colony's
    /// first strut settles and dropped when its last is gone. Written only by <see cref="QuasicrystalCageBreath"/>.
    /// </summary>
    public sealed class QuasicrystalCageColony
    {
        internal struct Due
        {
            public float At;
            public QuasicrystalEdge Edge;
        }

        /// <summary>Four struts carried across a dodecahedron, and when their plant wants them home.</summary>
        internal struct HopOut
        {
            public QuasicrystalVertex Corner;
            public int Hop;
            public int AwaySeat;
            public float BackAt;
            public QuasicrystalAssembler A0, A1, A2, A3;

            public QuasicrystalAssembler Strut(int i) => i == 0 ? A0 : i == 1 ? A1 : i == 2 ? A2 : A3;
        }

        internal readonly QuasicrystalLatticeFrame Frame;
        internal readonly Element Element;
        internal readonly QuasicrystalCageBook Book;
        internal readonly Dictionary<QuasicrystalEdge, QuasicrystalAssembler> Standing = new();
        internal readonly List<QuasicrystalAssembler> Residents = new();
        internal readonly Dictionary<QuasicrystalVertex, int> Hearts = new();
        internal readonly List<HopOut> Out = new();
        internal readonly HashSet<(QuasicrystalVertex, int)> Sites = new();
        internal readonly Queue<Due> Soon = new(), Later = new();
        internal readonly HashSet<QuasicrystalEdge> SoonSet = new(), LaterSet = new();
        internal float NextHopAt;
        internal int SweepCursor;

        internal QuasicrystalCageColony(QuasicrystalLatticeFrame frame)
        {
            Frame = frame;
            Element = frame.CageElement;
            Book = new QuasicrystalCageBook(QuasicrystalCages.FamilyFor(Element));
        }

        public int StrutCount => Residents.Count;
        public int PlantCount => Hearts.Count;
        public int CompleteCages => Book.Complete;
        public int CagedStruts => Book.CagedEdges;
        public int HopsOut => Out.Count;
        public int Pending => Soon.Count + Later.Count;
    }

    /// <summary>
    /// CAGE BREATH for the quasicrystal flora (Docs/ECOSYSTEM.md 37.17). Garrett, 2026-12-12: the shipped
    /// colony, still one growing crystal on one lattice, "gets random moves on each lifeform in the colony and
    /// obeys the same color rules as the breathing" crystal.
    ///
    /// <para><b>Opt-in.</b> Only a colony whose founder's config sets
    /// <c>FloraVariantTuning.QuasicrystalCageBreath</c> is here. Every other quasicrystal colony, its lattice
    /// and its growth are untouched, and with no breathing colony the per-frame cost is one empty-list check.</para>
    ///
    /// <para><b>States.</b> Each strut is an edge. A strut wears its element's state while every edge of a cage
    /// it is on has a strut (Mass: thin rhombohedra, shield; Charge: rhombic icosahedra, danger; Space: rhombic
    /// dodecahedra, shield; Time: rhombic triacontahedra, danger). The count is kept by event, when a strut
    /// settles, moves or is found gone; nothing is recomputed per frame.</para>
    ///
    /// <para><b>Hops.</b> Each plant, on its own clock, takes four struts that meet at the inside point of a
    /// rhombic dodecahedron the crystal holds and carries them to the mirror seat, without turning them, then
    /// brings them home a few seconds later. A strut moves first and the states change once it has landed. The
    /// transform and spatial index are at the far seat from the first frame, so projectiles and fauna meet it
    /// there; the picture travels (the flight stamp) and the box and shell a vessel touches travel with it
    /// (<see cref="PrismContactGlide"/>, Docs/ECOSYSTEM.md 37.18). The hearts never move, and no strut touching a
    /// heart hops. The place a strut left
    /// is held for it: growth does not fill it.</para>
    ///
    /// <para><b>Budget.</b> Hops, state changes and the sweep for destroyed struts are each rationed per frame
    /// for all colonies together; what does not fit waits. No per-frame allocation once the books have grown.</para>
    /// </summary>
    public static class QuasicrystalCageBreath
    {
        public const string ConfigResourcePath = "QuasicrystalCageBreathConfig";

        static readonly List<QuasicrystalCageColony> s_colonies = new();
        static readonly List<QuasicrystalEdge> s_touched = new(512);
        static readonly QuasicrystalAssembler[] s_four = new QuasicrystalAssembler[4];
        static int s_first;
        static int s_hops, s_homings, s_givenUp, s_changes;

        static QuasicrystalCageBreathConfigSO _config;
        static bool _configResolved;

        /// <summary>Overrides the config's hop switch for this session (the <c>quasicages</c> console command, a
        /// test). False stops new hops and lets those out come home. Null follows the config.</summary>
        public static bool? HopsOverride { get; set; }

        public static int ColonyCount => s_colonies.Count;
        public static int HopCount => s_hops;
        public static int HomingCount => s_homings;
        public static int GivenUpCount => s_givenUp;
        public static int StateChangeCount => s_changes;

        public static IReadOnlyList<QuasicrystalCageColony> Colonies => s_colonies;

        public static QuasicrystalCageBreathConfigSO Config
        {
            get
            {
                if (!_configResolved)
                {
                    _config = Resources.Load<QuasicrystalCageBreathConfigSO>(ConfigResourcePath);
                    if (_config == null)
                        _config = ScriptableObject.CreateInstance<QuasicrystalCageBreathConfigSO>();
                    _configResolved = true;
                }
                return _config;
            }
        }

        public static void InvalidateConfig() => _configResolved = false;

        // ── A strut settles ──────────────────────────────────────────────────────────

        /// <summary>A strut of a breathing colony has been given its edge (QuasicrystalAssembler.Program and the
        /// founder's seed). A pooled prism's assembler arrives here again for its next life.</summary>
        internal static void OnSettled(QuasicrystalAssembler assembler)
        {
            if (!assembler) return;
            var frame = assembler.Frame;
            if (frame == null || !frame.CageBreath) return;
            if (!(assembler.Prism is HealthPrism prism) || !prism) return;

            // The same component, a new life (a recycled prism): its last colony lets the old edge go first.
            if (assembler.CageColony != null) Remove(assembler.CageColony, assembler, Time.time);

            var colony = frame.Cages;
            if (colony == null)
            {
                colony = frame.Cages = new QuasicrystalCageColony(frame);
                colony.NextHopAt = Time.time + Config.DwellMin;
                s_colonies.Add(colony);
            }

            var edge = assembler.Edge;
            if (colony.Standing.TryGetValue(edge, out var squatter) && !ReferenceEquals(squatter, assembler))
                Remove(colony, squatter, Time.time);

            assembler.CageColony = colony;
            assembler.CageEdge = edge;
            assembler.CageHeart = assembler.Heart;
            assembler.CageBusyUntil = 0f;
            assembler.CageSlot = colony.Residents.Count;
            colony.Residents.Add(assembler);
            prism.TryGetComponent(out assembler.CageStateManager);
            if (assembler.CageStateManager) assembler.CageStateManager.AmbientDropsFold = true;

            colony.Standing[edge] = assembler;
            colony.Hearts.TryGetValue(assembler.CageHeart, out int struts);
            colony.Hearts[assembler.CageHeart] = struts + 1;

            s_touched.Clear();
            colony.Book.Edge(edge, 1, s_touched);
            s_touched.Add(edge);
            QueueSoon(colony, Time.time);
        }

        static void Remove(QuasicrystalCageColony colony, QuasicrystalAssembler assembler, float now)
        {
            int slot = assembler.CageSlot;
            if (slot < 0 || slot >= colony.Residents.Count || !ReferenceEquals(colony.Residents[slot], assembler)) return;

            int last = colony.Residents.Count - 1;
            if (slot != last)
            {
                var moved = colony.Residents[last];
                colony.Residents[slot] = moved;
                moved.CageSlot = slot;
            }
            colony.Residents.RemoveAt(last);
            assembler.CageSlot = -1;
            assembler.CageColony = null;

            if (colony.Hearts.TryGetValue(assembler.CageHeart, out int struts))
            {
                if (struts > 1) colony.Hearts[assembler.CageHeart] = struts - 1;
                else colony.Hearts.Remove(assembler.CageHeart);
            }

            var edge = assembler.CageEdge;
            if (colony.Standing.TryGetValue(edge, out var who) && ReferenceEquals(who, assembler))
            {
                colony.Standing.Remove(edge);
                s_touched.Clear();
                colony.Book.Edge(edge, -1, s_touched);
                QueueSoon(colony, now);
            }
        }

        /// <summary>Still this colony's strut, standing where the books say, in a living plant.</summary>
        static bool Alive(QuasicrystalCageColony colony, QuasicrystalAssembler a)
        {
            if (!a || !ReferenceEquals(a.CageColony, colony) || !ReferenceEquals(a.Frame, colony.Frame)) return false;
            if (!a.Edge.Equals(a.CageEdge)) return false;
            var prism = a.Prism as HealthPrism;
            return prism && !prism.destroyed && prism.LifeForm && prism.gameObject.activeInHierarchy;
        }

        static bool Movable(QuasicrystalCageColony colony, QuasicrystalAssembler a, float now, bool mayBeBusy = false)
        {
            if (!Alive(colony, a)) return false;
            if (!mayBeBusy && now < a.CageBusyUntil) return false;
            var prism = a.Prism;
            if (!prism.IsCreationComplete || prism.IsCarried || prism.IsSealed) return false;
            return !(prism.prismProperties is { IsSuperShielded: true });
        }

        // ── The driver's frame ───────────────────────────────────────────────────────

        public static void Tick(float deltaTime)
        {
            int count = s_colonies.Count;
            if (count == 0) return;

            var config = Config;
            float now = Time.time;
            bool hopsOn = HopsOverride ?? config.HopsEnabled;
            int stateBudget = config.MaxStateChangesPerFrame;
            int hopBudget = config.MaxHopsPerFrame;
            int sweep = Mathf.Max(8, config.SweepPerFrame / count);

            // A different colony goes first each frame, so a starved budget starves none of them for long.
            s_first = (s_first + 1) % count;
            for (int n = 0; n < count; n++)
            {
                int index = (s_first + n) % count;
                if (index >= s_colonies.Count) continue;
                var colony = s_colonies[index];

                Sweep(colony, sweep, now);
                if (colony.Residents.Count == 0)
                {
                    Close(colony);
                    s_colonies.RemoveAt(index);
                    continue;
                }
                if (stateBudget > 0) stateBudget -= Settle(colony, stateBudget, now, config);
                if (hopBudget > 0) hopBudget -= Breathe(colony, hopBudget, now, config, hopsOn);
            }
        }

        /// <summary>Looks at a few struts for one that was destroyed, eaten, pooled or whose plant died.</summary>
        static void Sweep(QuasicrystalCageColony colony, int budget, float now)
        {
            for (int n = Mathf.Min(budget, colony.Residents.Count); n > 0 && colony.Residents.Count > 0; n--)
            {
                colony.SweepCursor = (colony.SweepCursor + 1) % colony.Residents.Count;
                var a = colony.Residents[colony.SweepCursor];
                if (!Alive(colony, a)) Remove(colony, a, now);
            }
        }

        static void Close(QuasicrystalCageColony colony)
        {
            var hops = QuasicrystalCages.Hops;
            for (int i = 0; i < colony.Out.Count; i++)
            {
                var h = colony.Out[i];
                var hop = hops[h.Hop];
                var home = hop.Seats[1 - h.AwaySeat];
                for (int s = 0; s < 4; s++)
                    colony.Frame.Release(new QuasicrystalEdge(QuasicrystalCages.Add(h.Corner, home.SpokeMinus[s]), hop.Axes[s]));
            }
            colony.Out.Clear();
            colony.Sites.Clear();
            if (ReferenceEquals(colony.Frame.Cages, colony)) colony.Frame.Cages = null;
        }

        // ── States ───────────────────────────────────────────────────────────────────

        static void QueueSoon(QuasicrystalCageColony colony, float now)
        {
            for (int i = 0; i < s_touched.Count; i++)
                if (colony.SoonSet.Add(s_touched[i]))
                    colony.Soon.Enqueue(new QuasicrystalCageColony.Due { At = now, Edge = s_touched[i] });
        }

        static void QueueLater(QuasicrystalCageColony colony, QuasicrystalEdge edge, float at)
        {
            if (colony.LaterSet.Add(edge))
                colony.Later.Enqueue(new QuasicrystalCageColony.Due { At = at, Edge = edge });
        }

        static int Settle(QuasicrystalCageColony colony, int budget, float now, QuasicrystalCageBreathConfigSO config)
        {
            var caged = config.StateFor(colony.Element);
            float retryAt = now + config.GlideSeconds;
            int changed = Drain(colony, colony.Soon, colony.SoonSet, budget, now, retryAt, caged);
            if (changed < budget)
                changed += Drain(colony, colony.Later, colony.LaterSet, budget - changed, now, retryAt, caged);
            s_changes += changed;
            return changed;
        }

        static int Drain(QuasicrystalCageColony colony, Queue<QuasicrystalCageColony.Due> queue,
                         HashSet<QuasicrystalEdge> queued, int budget, float now, float retryAt,
                         BreathingCrystalStrutState caged)
        {
            int changed = 0;
            // Every entry is looked at once a frame at most: one that must wait goes to the back of the later queue.
            for (int n = queue.Count; n > 0 && changed < budget; n--)
            {
                if (queue.Peek().At > now) break;
                var edge = queue.Dequeue().Edge;
                queued.Remove(edge);

                if (!colony.Standing.TryGetValue(edge, out var a) || !Alive(colony, a)) continue;
                // A strut moves first and changes state once it has landed.
                if (now < a.CageBusyUntil)
                {
                    QueueLater(colony, edge, Mathf.Max(retryAt, a.CageBusyUntil));
                    continue;
                }

                var prism = a.Prism;
                var props = prism.prismProperties;
                if (props == null) continue;
                var want = colony.Book.IsCaged(edge) ? caged : BreathingCrystalStrutState.Bare;
                var shows = props.IsDangerous ? BreathingCrystalStrutState.Danger
                    : props.IsShielded ? BreathingCrystalStrutState.Shield
                    : BreathingCrystalStrutState.Bare;
                if (shows == want) continue;

                // Forming, carried, sealed or under a super shield: not ours to change yet.
                if (!BreathingCrystalFlora.TryShow(prism, a.CageStateManager, want))
                {
                    QueueLater(colony, edge, retryAt);
                    continue;
                }
                changed++;
            }
            return changed;
        }

        // ── Hops ─────────────────────────────────────────────────────────────────────

        static int Breathe(QuasicrystalCageColony colony, int budget, float now,
                           QuasicrystalCageBreathConfigSO config, bool hopsOn)
        {
            int done = 0;

            // Home first: a hop that has been out long enough.
            for (int i = colony.Out.Count - 1; i >= 0 && done < budget; i--)
            {
                var h = colony.Out[i];
                if (now < h.BackAt) continue;
                bool late = now >= h.BackAt + config.GiveUpSeconds;
                if (!late && !CanComeHome(colony, h, now)) continue;

                ComeHome(colony, h, now, config.GlideSeconds, late);
                colony.Sites.Remove((h.Corner, h.Hop));
                colony.Out[i] = colony.Out[colony.Out.Count - 1];
                colony.Out.RemoveAt(colony.Out.Count - 1);
                if (late) s_givenUp++;
                else s_homings++;
                done++;
            }
            if (!hopsOn || done >= budget) return done;

            int plants = colony.Hearts.Count;
            if (plants == 0 || now < colony.NextHopAt) return done;
            // Each plant hops once in SecondsPerHop, give or take a third; the colony's clock is all of theirs.
            colony.NextHopAt = Mathf.Max(colony.NextHopAt, now - 1f) +
                               config.SecondsPerHop / plants * Random.Range(2f / 3f, 4f / 3f);
            if (colony.Out.Count >= plants * config.HopsOutPerPlant) return done;

            for (int n = config.Tries; n > 0; n--)
            {
                var a = colony.Residents[Random.Range(0, colony.Residents.Count)];
                if (!Alive(colony, a)) continue;
                var edge = a.CageEdge;
                if (TryHopAt(colony, edge.MinusEnd, now, config) || TryHopAt(colony, edge.PlusEnd, now, config))
                {
                    s_hops++;
                    return done + 1;
                }
            }
            return done;
        }

        /// <summary>If four struts meet at this point the way they do at a dodecahedron's inside seat, and the hop
        /// is allowed, carries them to the other seat.</summary>
        static bool TryHopAt(QuasicrystalCageColony colony, QuasicrystalVertex point, float now,
                             QuasicrystalCageBreathConfigSO config)
        {
            int mask = 0, back = 0, meeting = 0;
            for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
            {
                bool fore = colony.Standing.ContainsKey(new QuasicrystalEdge(point, axis));
                bool aft = colony.Standing.ContainsKey(new QuasicrystalEdge(point.Step(axis, -1), axis));
                if (fore && aft) return false;
                if (!fore && !aft) continue;
                mask |= 1 << axis;
                if (aft) back |= 1 << axis;
                meeting++;
            }
            if (meeting != 4) return false;

            var hop = QuasicrystalCages.HopForAxes(mask);
            if (hop == null) return false;
            int from = hop.Seats[0].BackMask == back ? 0 : hop.Seats[1].BackMask == back ? 1 : -1;
            if (from < 0) return false;

            var corner = QuasicrystalCages.Subtract(point, hop.Seats[from].At);
            if (colony.Sites.Contains((corner, hop.Index))) return false;
            if (!CanHop(colony, hop, from, corner, now)) return false;

            var here = hop.Seats[from];
            var there = hop.Seats[1 - from];
            for (int i = 0; i < 4; i++)
                s_four[i] = colony.Standing[new QuasicrystalEdge(QuasicrystalCages.Add(corner, here.SpokeMinus[i]), hop.Axes[i])];

            s_touched.Clear();
            for (int i = 0; i < 4; i++)
            {
                var leaving = s_four[i].CageEdge;
                // Its own place is kept for it: growth must not fill a place whose strut is coming back.
                if (IsLatticeEdge(leaving)) colony.Frame.Hold(leaving);
                Move(colony, s_four[i],
                     new QuasicrystalEdge(QuasicrystalCages.Add(corner, there.SpokeMinus[i]), hop.Axes[i]),
                     now, config.GlideSeconds);
            }
            float landed = now + config.GlideSeconds;
            for (int i = 0; i < s_touched.Count; i++) QueueLater(colony, s_touched[i], landed);

            colony.Out.Add(new QuasicrystalCageColony.HopOut
            {
                Corner = corner,
                Hop = hop.Index,
                AwaySeat = 1 - from,
                BackAt = now + Random.Range(config.DwellMin, config.DwellMax),
                A0 = s_four[0], A1 = s_four[1], A2 = s_four[2], A3 = s_four[3],
            });
            colony.Sites.Add((corner, hop.Index));
            System.Array.Clear(s_four, 0, 4);
            return true;
        }

        static bool IsLatticeEdge(QuasicrystalEdge edge) =>
            QuasicrystalLatticeData.IsAccepted(edge.MinusEnd) && QuasicrystalLatticeData.IsAccepted(edge.PlusEnd);

        /// <summary>Whether the crystal has a strut on this edge, standing or still to be grown by a plant not yet
        /// born. The colony is one crystal even where its plants have not yet filled it in.</summary>
        static bool Holds(QuasicrystalCageColony colony, QuasicrystalEdge edge)
        {
            if (colony.Standing.ContainsKey(edge)) return true;
            if (colony.Frame.IsHeld(edge)) return false;
            return IsLatticeEdge(edge);
        }

        /// <summary>A hop is allowed when the crystal holds the whole dodecahedron and none of it is in flight, the
        /// four struts are standing and free to move, none of them touches a heart, and the other seat is empty.</summary>
        static bool CanHop(QuasicrystalCageColony colony, QuasicrystalCages.Hop hop, int from,
                           QuasicrystalVertex corner, float now)
        {
            for (int e = 0; e < hop.Hull.Length; e++)
            {
                var edge = new QuasicrystalEdge(QuasicrystalCages.Add(corner, hop.Hull[e].Offset), hop.Hull[e].Axis);
                // The cage is the lattice's own: a strut that is itself away from home makes no hull, and no spoke.
                if (!IsLatticeEdge(edge)) return false;
                if (colony.Standing.TryGetValue(edge, out var onHull))
                {
                    if (now < onHull.CageBusyUntil) return false;
                }
                else if (!Holds(colony, edge)) return false;
            }

            var here = hop.Seats[from];
            for (int i = 0; i < 4; i++)
            {
                var edge = new QuasicrystalEdge(QuasicrystalCages.Add(corner, here.SpokeMinus[i]), hop.Axes[i]);
                if (!IsLatticeEdge(edge)) return false;
                if (!colony.Standing.TryGetValue(edge, out var spoke) || !Movable(colony, spoke, now)) return false;
                if (QuasicrystalLatticeData.IsHeart(QuasicrystalCages.Add(corner, here.Ends[i]))) return false;
                // Nor may it arrive at one: a strut at a heart is shortened to clear the crystal, and a hop keeps its length.
                if (QuasicrystalLatticeData.IsHeart(QuasicrystalCages.Add(corner, hop.Seats[1 - from].Ends[i]))) return false;
            }

            var there = QuasicrystalCages.Add(corner, hop.Seats[1 - from].At);
            for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
            {
                if (Holds(colony, new QuasicrystalEdge(there, axis))) return false;
                if (Holds(colony, new QuasicrystalEdge(there.Step(axis, -1), axis))) return false;
            }
            return true;
        }

        static bool CanComeHome(QuasicrystalCageColony colony, in QuasicrystalCageColony.HopOut h, float now)
        {
            var hop = QuasicrystalCages.Hops[h.Hop];
            var away = hop.Seats[h.AwaySeat];
            for (int i = 0; i < 4; i++)
            {
                var a = h.Strut(i);
                var awayEdge = new QuasicrystalEdge(QuasicrystalCages.Add(h.Corner, away.SpokeMinus[i]), hop.Axes[i]);
                // A strut that was destroyed out there has nothing to bring home.
                if (!Alive(colony, a) || !a.CageEdge.Equals(awayEdge)) continue;
                if (!Movable(colony, a, now)) return false;
            }
            return true;
        }

        static void ComeHome(QuasicrystalCageColony colony, in QuasicrystalCageColony.HopOut h, float now,
                             float glide, bool late)
        {
            var hop = QuasicrystalCages.Hops[h.Hop];
            var away = hop.Seats[h.AwaySeat];
            var home = hop.Seats[1 - h.AwaySeat];
            s_touched.Clear();
            for (int i = 0; i < 4; i++)
            {
                var awayEdge = new QuasicrystalEdge(QuasicrystalCages.Add(h.Corner, away.SpokeMinus[i]), hop.Axes[i]);
                var homeEdge = new QuasicrystalEdge(QuasicrystalCages.Add(h.Corner, home.SpokeMinus[i]), hop.Axes[i]);
                // The place is the lattice's again either way: its strut returns to it, or its plant regrows it.
                colony.Frame.Release(homeEdge);

                var a = h.Strut(i);
                if (!Alive(colony, a) || !a.CageEdge.Equals(awayEdge)) continue;
                if (colony.Standing.ContainsKey(homeEdge)) continue;
                // Given up on: whatever can move goes home; a strut a pilot holds is theirs.
                if (!Movable(colony, a, now, mayBeBusy: late)) continue;
                Move(colony, a, homeEdge, now, glide);
            }
            float landed = now + glide;
            for (int i = 0; i < s_touched.Count; i++) QueueLater(colony, s_touched[i], landed);
        }

        /// <summary>Carries one strut to another edge of the same direction. Gameplay moves at once; the picture glides.</summary>
        static void Move(QuasicrystalCageColony colony, QuasicrystalAssembler a, QuasicrystalEdge to, float now, float glide)
        {
            var from = a.CageEdge;
            var prism = a.Prism;
            colony.Standing.Remove(from);
            colony.Book.Edge(from, -1, s_touched);

            Vector3 start = prism.transform.position;
            a.Rehome(to, out Vector3 center);
            prism.transform.position = center;
            prism.NotifyPositionChanged();
            BreathingCrystalFlora.StampGlide(prism, center - start, glide);

            colony.Standing[to] = a;
            a.CageEdge = to;
            a.CageBusyUntil = now + glide;
            colony.Book.Edge(to, 1, s_touched);
            s_touched.Add(to);
        }

        // ── Reading it ───────────────────────────────────────────────────────────────

        public static string Describe()
        {
            int struts = 0, plants = 0, cages = 0, caged = 0, hopsOut = 0, pending = 0;
            for (int i = 0; i < s_colonies.Count; i++)
            {
                var c = s_colonies[i];
                struts += c.StrutCount;
                plants += c.PlantCount;
                cages += c.CompleteCages;
                caged += c.CagedStruts;
                hopsOut += c.HopsOut;
                pending += c.Pending;
            }
            string hops = HopsOverride.HasValue ? (HopsOverride.Value ? "on (forced)" : "off (forced)")
                : Config.HopsEnabled ? "on" : "off";
            return $"quasicages: {s_colonies.Count} breathing colonies, {plants} plants, {struts} struts | " +
                   $"{cages} complete cages on {caged} struts | hops {hops}: {hopsOut} out, {s_hops} made, " +
                   $"{s_homings} home, {s_givenUp} given up | {s_changes} state changes, {pending} waiting";
        }

        // ── Lifecycle ────────────────────────────────────────────────────────────────

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ResetOnLoad()
        {
            ResetState();

            // HideInHierarchy (NOT HideAndDontSave - that exempts the object from play-mode-exit cleanup), the
            // same pattern the star shields' and the phason drift's drivers use.
            var go = new GameObject("[QuasicrystalCageBreath]") { hideFlags = HideFlags.HideInHierarchy };
            Object.DontDestroyOnLoad(go);
            go.AddComponent<Driver>();
        }

        public static void ResetState()
        {
            for (int i = 0; i < s_colonies.Count; i++) Close(s_colonies[i]);
            s_colonies.Clear();
            s_touched.Clear();
            s_first = 0;
            s_hops = s_homings = s_givenUp = s_changes = 0;
            _configResolved = false;
            HopsOverride = null;
        }

        sealed class Driver : MonoBehaviour
        {
            static readonly Unity.Profiling.ProfilerMarker s_tick = new("QuasicrystalCageBreath.Tick");

            void Update()
            {
                using (s_tick.Auto()) Tick(Time.deltaTime);
            }
        }
    }
}
