using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One shapeshifting body: a skin (a mesh on the body's spindle) and the prisms that ride it, held at one form of
    /// the library or changing from one to another along the turning line (Docs/Studios/SHAPESHIFTERS.md).
    ///
    /// <para>Not a component: the free shapeshifter (<see cref="ShapeshifterFauna"/>) and a colony's member
    /// (<see cref="ShapeshifterMember"/>) each own one and decide when it changes. This class only knows HOW a body
    /// changes:</para>
    /// <list type="bullet">
    /// <item><b>At rest</b> the skin is the form's shared mesh and nothing is computed.</item>
    /// <item><b>Changing</b>, the body owns a mesh and decodes the state a smoothstep share along the line into it,
    /// one decode a frame it is granted (<see cref="ShapeshifterLibraryAsset.TakeDecode"/>): when more bodies change
    /// than the frame affords, a change takes longer, it never skips. A change runs to its end; the caller queues the
    /// next.</item>
    /// <item><b>Prisms</b> ride the skin: each sits at a skin vertex of its seat plus an offset, and during a change
    /// goes from its old seat to its new one with the skin under it. A prism is a collider and conserved mass, so it is
    /// moved here on the CPU; its sway is stamped again when the change ends (it is a constant of where it sits).</item>
    /// </list>
    /// </summary>
    public sealed class ShapeshifterBody
    {
        /// <summary>The most time one decoded frame may cover: a hitch slows a change, it never jumps it.</summary>
        const float MostStep = 1f / 15f;

        readonly ShapeshifterLibraryAsset _asset;
        readonly ShapeshifterLibrary _lib;
        readonly MeshFilter _filter;
        readonly Spindle _limb;
        readonly Transform _parent;
        readonly float[] _state;

        Mesh _own;
        int _form = -1, _to = -1;
        float _t, _seconds, _owed;

        // parallel lists, one row a live prism
        readonly List<HealthPrism> _prisms = new();
        readonly List<int> _seat = new();              // its seat in the form it rests at or is going to (-1: none yet)
        readonly List<Vector3> _fromAt = new();        // where it was when the change began (body space)
        readonly List<Quaternion> _fromFacing = new();
        readonly List<Vector3> _fromOffset = new();    // its old seat's offset from the skin vertex it rode
        readonly List<int> _fromVertex = new();        // the skin vertex it rode (-1: it rode none, it comes from _fromAt)
        readonly List<Vector3> _toOffset = new();

        public ShapeshifterBody(ShapeshifterLibraryAsset asset, MeshFilter filter, Spindle limb)
        {
            _asset = asset;
            _lib = asset.Library;
            _filter = filter;
            _limb = limb;
            _parent = limb.transform;
            _state = new float[_lib.Dim];
        }

        /// <summary>The form the body rests at, or is leaving.</summary>
        public int Form => _form;

        /// <summary>The form the body rests at, or is going to.</summary>
        public int Target => _to >= 0 ? _to : _form;

        public bool Changing => _to >= 0;

        /// <summary>The share of the current change that is done (1 at rest).</summary>
        public float Progress => _to >= 0 ? _t : 1f;

        public int PrismCount => _prisms.Count;

        public HealthPrism PrismAt(int i) => _prisms[i];

        /// <summary>How near the body's state is to <paramref name="form"/>: 1 at the form, 0 a typical step between
        /// neighbouring bodies away (the lab's match, 1 - distance / D).</summary>
        public float Match(int form)
        {
            if (_to < 0) return form == _form ? 1f : 1f - _lib.Distance(_lib.Genomes, _form * _lib.Dim, form) / _lib.StateD;
            return 1f - _lib.Distance(_state, 0, form) / _lib.StateD;
        }

        /// <summary>Hold <paramref name="form"/> at rest, at once (birth). Prisms are seated by <see cref="SeatAtRest"/>.</summary>
        public void Rest(int form)
        {
            _form = form;
            _to = -1;
            _filter.sharedMesh = _asset.FormMesh(form, _width);
        }

        float _width = 1f;

        /// <summary>How wide its strands are (<see cref="ShapeshifterLibraryAsset.StrandWidth"/>: thinner in Space). Set
        /// every frame by the owner, because the element is rolled after birth; a body at rest takes it at once, a
        /// changing one from its next decode.</summary>
        public float StrandWidth
        {
            get => _width;
            set
            {
                if (Mathf.Abs(value - _width) < 1e-4f) return;
                _width = value;
                if (_to < 0 && _form >= 0) _filter.sharedMesh = _asset.FormMesh(_form, _width);
            }
        }

        /// <summary>
        /// A new prism of the body, under its spindle at <paramref name="at"/> (body space), not yet initialised: the
        /// owner colours, initialises and sizes it as its class does every body prism.
        /// </summary>
        public HealthPrism AddPrism(Vector3 at)
        {
            var hp = Object.Instantiate(_asset.Prism, _parent);
            hp.transform.localPosition = at;
            hp.transform.localRotation = Quaternion.identity;
            _prisms.Add(hp);
            _seat.Add(-1);
            _fromAt.Add(at);
            _fromFacing.Add(Quaternion.identity);
            _fromOffset.Add(Vector3.zero);
            _fromVertex.Add(-1);
            _toOffset.Add(Vector3.zero);
            return hp;
        }

        /// <summary>
        /// A prism that was another body's joins this one where it is (a split: the parent's prisms are the child's), on
        /// no seat until the next change seats it. The owner initialises it as it does every body prism.
        /// </summary>
        public void Adopt(HealthPrism hp)
        {
            var tr = hp.transform;
            tr.SetParent(_parent, true);
            _prisms.Add(hp);
            _seat.Add(-1);
            _fromAt.Add(tr.localPosition);
            _fromFacing.Add(tr.localRotation);
            _fromOffset.Add(Vector3.zero);
            _fromVertex.Add(-1);
            _toOffset.Add(Vector3.zero);
        }

        /// <summary>
        /// The volume its live prisms hold once every one has grown to its size (each prism's target size against what
        /// it hangs from), measured against <paramref name="root"/>'s own scale: what this body weighs when
        /// <paramref name="root"/> is scaled by <paramref name="rootScale"/> instead. Pass the root's current scale to
        /// read what it weighs now; pass null and 1 for its world volume as it stands.
        /// </summary>
        public float VolumeAt(Transform root, float rootScale)
        {
            float rootNow = root ? Mathf.Abs(root.lossyScale.x * root.lossyScale.y * root.lossyScale.z) : 1f;
            if (rootNow < 1e-9f) return 0f;
            float v = 0f;
            for (int i = 0; i < _prisms.Count; i++)
            {
                var hp = _prisms[i];
                if (!hp || hp.destroyed) continue;
                var s = hp.TargetScale;
                var parent = hp.transform.parent;
                var l = parent ? parent.lossyScale : Vector3.one;
                v += Mathf.Abs(s.x * s.y * s.z * l.x * l.y * l.z);
            }
            return v / rootNow * rootScale * rootScale * rootScale;
        }

        /// <summary>A prism has left the body (destroyed, or freed): it rides no seat from now on.</summary>
        public void Remove(HealthPrism hp)
        {
            int i = _prisms.IndexOf(hp);
            if (i < 0) return;
            _prisms.RemoveAt(i); _seat.RemoveAt(i); _fromAt.RemoveAt(i); _fromFacing.RemoveAt(i);
            _fromOffset.RemoveAt(i); _fromVertex.RemoveAt(i); _toOffset.RemoveAt(i);
        }

        /// <summary>Put every prism on a seat of the form at rest, at once (birth: the body's prisms were just made,
        /// one for each seat, in seat order).</summary>
        public void SeatAtRest()
        {
            var seats = _lib.Forms[_form].Prisms;
            for (int i = 0; i < _prisms.Count; i++)
            {
                int s = i < seats.Length ? i : -1;
                _seat[i] = s;
                if (s < 0) continue;
                var tr = _prisms[i].transform;
                tr.localPosition = At(seats[s]);
                tr.localRotation = Facing(seats[s]);
            }
        }

        /// <summary>The size a prism takes on its seat (zero when it has none).</summary>
        public Vector3 SeatSize(int prism)
        {
            int s = _seat[prism];
            if (s < 0) return Vector3.zero;
            var seat = _lib.Forms[Target].Prisms[s];
            return new Vector3(seat.Sx, seat.Sy, seat.Sz);
        }

        /// <summary>True when the prism's seat is a sting (a danger prism).</summary>
        public bool SeatIsSting(int prism)
        {
            int s = _seat[prism];
            return s >= 0 && _lib.Forms[Target].Prisms[s].Danger;
        }

        /// <summary>The body-space place of seat <paramref name="seat"/> of <paramref name="form"/> at rest.</summary>
        public Vector3 SeatAt(int form, int seat) => At(_lib.Forms[form].Prisms[seat]);

        static Vector3 At(in ShapeshifterLibrary.PrismSeat s) => new(s.X, s.Y, s.Z);

        static Quaternion Facing(in ShapeshifterLibrary.PrismSeat s) => new(s.Qx, s.Qy, s.Qz, s.Qw);

        /// <summary>
        /// Start the change to <paramref name="to"/> over <paramref name="seconds"/>. Only from rest: a change runs to
        /// its end. Every prism takes the nearest free seat of the new form (a dangerous prism takes a sting seat
        /// first); a prism the new form has no seat for is added to <paramref name="freed"/> and rides nothing from
        /// now on (the caller frees it: "the prisms that body has no place for are freed"). Each seated prism's new
        /// size is in <see cref="SeatSize"/>.
        /// </summary>
        public bool Begin(int to, float seconds, List<HealthPrism> freed = null)
        {
            if (_to >= 0 || to < 0 || to == _form) return false;
            if (_bentShown) Unbend();
            var from = _lib.Forms[_form];
            var next = _lib.Forms[to];

            // the offsets a prism keeps from the skin it rides, at both ends of the line
            _own ??= _asset.NewChangingSkin();
            System.Array.Copy(_lib.Genomes, _form * _lib.Dim, _state, 0, _lib.Dim);
            _asset.DecodeInto(_own, _state, from.Cx, from.Cy, from.Cz, from.Scale, _width);
            for (int i = 0; i < _prisms.Count; i++)
            {
                var tr = _prisms[i].transform;
                _fromAt[i] = tr.localPosition;
                _fromFacing[i] = tr.localRotation;
                int s = _seat[i];
                _fromVertex[i] = s >= 0 ? from.Prisms[s].Vertex : -1;
                _fromOffset[i] = s >= 0 ? _fromAt[i] - _asset.LastVertex(from.Prisms[s].Vertex) : Vector3.zero;
            }

            Assign(next, freed);

            System.Array.Copy(_lib.Genomes, to * _lib.Dim, _state, 0, _lib.Dim);
            _asset.DecodeInto(_own, _state, next.Cx, next.Cy, next.Cz, next.Scale, _width);
            for (int i = 0; i < _prisms.Count; i++)
                _toOffset[i] = At(next.Prisms[_seat[i]]) - _asset.LastVertex(next.Prisms[_seat[i]].Vertex);

            // back to the start of the line: the body's own mesh shows the form it is leaving, exactly
            System.Array.Copy(_lib.Genomes, _form * _lib.Dim, _state, 0, _lib.Dim);
            _asset.DecodeInto(_own, _state, from.Cx, from.Cy, from.Cz, from.Scale, _width);
            _filter.sharedMesh = _own;
            _to = to;
            _t = 0f;
            _owed = 0f;
            _seconds = Mathf.Max(0.05f, seconds);
            return true;
        }

        /// <summary>
        /// Join a change already under way (a guest that joined mid-change, or an event that reached it late): the
        /// change is <paramref name="share"/> done. The next <see cref="Tick"/> decodes from there; the end stays
        /// <see cref="Tick"/>'s, so a joined change finishes exactly as a watched one does.
        /// </summary>
        public void Advance(float share)
        {
            if (_to < 0) return;
            _t = Mathf.Clamp(share, _t, 0.999f);
        }

        readonly List<int> _order = new();
        readonly List<bool> _taken = new();

        void Assign(ShapeshifterLibrary.Form next, List<HealthPrism> freed)
        {
            var seats = next.Prisms;
            _taken.Clear();
            for (int s = 0; s < seats.Length; s++) _taken.Add(false);
            for (int i = 0; i < _prisms.Count; i++) _seat[i] = -1;

            // stings first: a prism that is already dangerous goes to a sting seat, so a body keeps one sting
            for (int pass = 0; pass < 2; pass++)
            {
                for (int i = 0; i < _prisms.Count; i++)
                {
                    if (_seat[i] >= 0) continue;
                    bool dangerous = _prisms[i].prismProperties is { IsDangerous: true };
                    if (pass == 0 && !dangerous) continue;
                    int best = -1;
                    float bestSq = float.MaxValue;
                    for (int s = 0; s < seats.Length; s++)
                    {
                        if (_taken[s] || (pass == 0 && !seats[s].Danger)) continue;
                        float sq = (At(seats[s]) - _fromAt[i]).sqrMagnitude;
                        if (sq < bestSq) { bestSq = sq; best = s; }
                    }
                    if (best < 0) continue;
                    _seat[i] = best;
                    _taken[best] = true;
                }
            }

            // the prisms the new form has no place for leave the body
            for (int i = _prisms.Count - 1; i >= 0; i--)
            {
                if (_seat[i] >= 0) continue;
                freed?.Add(_prisms[i]);
                Remove(_prisms[i]);
            }
        }

        /// <summary>
        /// Advance a change by <paramref name="dt"/>. True on the frame it ends (the body is at rest at its new form,
        /// its prisms on their seats). Call every frame; it does nothing at rest.
        /// </summary>
        public bool Tick(float dt)
        {
            if (_to < 0) return false;
            _owed += dt;
            if (!_asset.TakeDecode()) return false;
            _t = Mathf.Min(1f, _t + Mathf.Min(_owed, MostStep) / _seconds);
            _owed = 0f;
            if (_t >= 1f)
            {
                Finish();
                return true;
            }

            var from = _lib.Forms[_form];
            var next = _lib.Forms[_to];
            float e = _t * _t * (3f - 2f * _t);
            _asset.Genome.Shift(_lib.Genomes, _form * _lib.Dim, _lib.Genomes, _to * _lib.Dim, e, _state);
            float scale = Mathf.Exp(Mathf.Lerp(Mathf.Log(from.Scale), Mathf.Log(next.Scale), e));
            _asset.DecodeInto(_own, _state, Mathf.Lerp(from.Cx, next.Cx, e), Mathf.Lerp(from.Cy, next.Cy, e), Mathf.Lerp(from.Cz, next.Cz, e), scale, _width);

            for (int i = 0; i < _prisms.Count; i++)
            {
                var hp = _prisms[i];
                if (!hp) continue;
                Vector3 a = _fromVertex[i] >= 0 ? _asset.LastVertex(_fromVertex[i]) + _fromOffset[i] : _fromAt[i];
                Vector3 b = _asset.LastVertex(next.Prisms[_seat[i]].Vertex) + _toOffset[i];
                var tr = hp.transform;
                tr.localPosition = Vector3.Lerp(a, b, e);
                tr.localRotation = Quaternion.Slerp(_fromFacing[i], Facing(next.Prisms[_seat[i]]), e);
            }
            return false;
        }

        void Finish()
        {
            var next = _lib.Forms[_to];
            _form = _to;
            _to = -1;
            _filter.sharedMesh = _asset.FormMesh(_form, _width);
            for (int i = 0; i < _prisms.Count; i++)
            {
                var hp = _prisms[i];
                if (!hp) continue;
                var tr = hp.transform;
                tr.localPosition = At(next.Prisms[_seat[i]]);
                tr.localRotation = Facing(next.Prisms[_seat[i]]);
                // the sway a prism rides is a constant of where it sits on its limb: it sits somewhere new
                if (hp.IsCreationComplete) PrismSway.TryStamp(hp, _limb);
            }
        }

        // ---------------------------------------------------------------- turns: the ragdoll chain
        ShapeshifterRagdoll _chain;
        float[] _rest, _centres, _bent;
        int _restForm = -1;
        float _restWidth = -1f, _bendOwed;
        bool _bentShown;

        /// <summary>
        /// Answer the body's own turning with the ragdoll chain (<see cref="ShapeshifterRagdoll"/>), at rest only: a
        /// change shows its own decode and the chain starts straight after it. <paramref name="skin"/> is the transform
        /// the skin is drawn in (scaled uniformly). Within the frame's budget and the camera's reach; otherwise the body
        /// keeps what it showed. Prisms ride their seat vertex's bend.
        /// </summary>
        public void Turn(Transform skin, float dt, Vector3 camera)
        {
            if (!_asset.RagdollTurns || _form < 0 || _foldShown > 0) return;
            if (_to >= 0)
            {
                _chain?.Straighten();
                _bentShown = false;
                return;
            }
            _bendOwed += dt;
            float scale = skin.lossyScale.x;
            if (scale <= 1e-6f) return;
            if ((skin.position - camera).sqrMagnitude > _asset.BendReach * _asset.BendReach)
            {
                if (_bentShown) Unbend();
                _chain?.Straighten();
                return;
            }
            if (!_asset.TakeBend()) return;

            if (_chain == null)
            {
                _chain = new ShapeshifterRagdoll(_lib);
                _rest = new float[_lib.VertexCount * 3];
                _bent = new float[_lib.VertexCount * 3];
                _centres = new float[_lib.Strands * _lib.Rings * 3];
            }
            _chain.Stiffness = _asset.RagdollStiffness;
            if (_restForm != _form || Mathf.Abs(_restWidth - _width) > 1e-4f)
            {
                _asset.RestSkin(_form, _width, _rest, _centres);
                _chain.SetRest(_rest, _centres, _lib.Genomes, _form * _lib.Dim, _lib);
                _restForm = _form;
                _restWidth = _width;
                _bentShown = false;
            }

            var p = skin.position / scale;
            var q = skin.rotation;
            _x[0] = p.x; _x[1] = p.y; _x[2] = p.z;
            var c0 = q * Vector3.right; var c1 = q * Vector3.up; var c2 = q * Vector3.forward;
            _rot[0] = c0.x; _rot[1] = c1.x; _rot[2] = c2.x;
            _rot[3] = c0.y; _rot[4] = c1.y; _rot[5] = c2.y;
            _rot[6] = c0.z; _rot[7] = c1.z; _rot[8] = c2.z;
            _chain.Step(Mathf.Min(_bendOwed, MostStep), _x, _rot, _bent);
            _bendOwed = 0f;

            // a body swimming straight shows its form's shared skin again
            float body = _lib.Forms[_form].Scale;
            if (_chain.LastPeak < 0.004f * body)
            {
                if (_bentShown) Unbend();
                return;
            }
            _own ??= _asset.NewChangingSkin();
            if (!_bentShown) _asset.ShowRest(_own, _form, _width);
            _asset.UploadVertices(_own, _bent);
            _filter.sharedMesh = _own;
            _bentShown = true;
            var seats = _lib.Forms[_form].Prisms;
            for (int i = 0; i < _prisms.Count; i++)
            {
                var hp = _prisms[i];
                int s = _seat[i];
                if (!hp || s < 0) continue;
                int v = seats[s].Vertex * 3;
                hp.transform.localPosition = At(seats[s]) + new Vector3(_bent[v] - _rest[v], _bent[v + 1] - _rest[v + 1], _bent[v + 2] - _rest[v + 2]);
            }
        }

        readonly float[] _x = new float[3], _rot = new float[9];

        // ---------------------------------------------------------------- the fold (a folding mimic's patrol bodies)
        int _foldShown;
        float[] _foldRest, _foldCentres;
        int _foldRestForm = -1;
        float _foldRestWidth = -1f;

        /// <summary>
        /// Show the body <paramref name="level"/> of <see cref="ShapeshifterLibraryAsset.FoldLevels"/> along the turning line
        /// toward its form folded into a needle (0: its form). At rest only; the ragdoll bend waits while it is folded.
        /// Prisms ride their seat vertex. Call every frame; a level whose skin is not built yet keeps what was shown.
        /// </summary>
        public void Fold(int level)
        {
            if (_to >= 0 || _form < 0) { _foldShown = 0; return; }   // a change shows its own decode
            if (level <= 0)
            {
                if (_foldShown > 0) { _foldShown = 0; Unbend(); }
                return;
            }
            if (level == _foldShown) return;
            if (!_asset.TryFoldSkin(_form, level, _width, out var mesh, out var folded)) return;
            if (_foldRestForm != _form || Mathf.Abs(_foldRestWidth - _width) > 1e-4f)
            {
                _foldRest ??= new float[_lib.VertexCount * 3];
                _foldCentres ??= new float[_lib.Strands * _lib.Rings * 3];
                _asset.RestSkin(_form, _width, _foldRest, _foldCentres);
                _foldRestForm = _form;
                _foldRestWidth = _width;
            }
            _chain?.Straighten();
            _bentShown = false;
            _filter.sharedMesh = mesh;
            _foldShown = level;
            var seats = _lib.Forms[_form].Prisms;
            for (int i = 0; i < _prisms.Count; i++)
            {
                var hp = _prisms[i];
                int s = _seat[i];
                if (!hp || s < 0) continue;
                int v = seats[s].Vertex * 3;
                hp.transform.localPosition = At(seats[s]) + new Vector3(folded[v] - _foldRest[v], folded[v + 1] - _foldRest[v + 1], folded[v + 2] - _foldRest[v + 2]);
            }
        }

        void Unbend()
        {
            _bentShown = false;
            if (_form < 0) return;
            _filter.sharedMesh = _asset.FormMesh(_form, _width);
            var seats = _lib.Forms[_form].Prisms;
            for (int i = 0; i < _prisms.Count; i++)
            {
                var hp = _prisms[i];
                int s = _seat[i];
                if (hp && s >= 0) hp.transform.localPosition = At(seats[s]);
            }
        }

        /// <summary>The body's own mesh goes with it (the shared form meshes are the asset's).</summary>
        public void Dispose()
        {
            if (_own) Object.Destroy(_own);
            _own = null;
        }
    }
}
