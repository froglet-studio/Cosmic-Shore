using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One converging swarm's MIMIC (Garrett, 2026-12-17): before it merges, the swarm schools in the shape of the colony
    /// it will become, every member reading that colony's murmuration field (<see cref="ShapeshifterMurmuration"/>)
    /// blurred at its own size. Owned by the swarm's lead (<see cref="ShapeshifterFauna"/>), which ticks it; every
    /// member swims to its place in it.
    ///
    /// <para>The mimic's frame is the circle the colony will swim once it is born (<see cref="ShapeshifterOrbit.Through"/>
    /// the meeting point): the field's long axis is the colony's way of travel there, its side axis points into the
    /// cell, its up axis is the circle's normal. So the colony the swarm becomes faces the way its mimic did. The frame
    /// stands still while the mimic animates through its swim cycle and its members stream along its body.</para>
    ///
    /// <para>Steps run at a fixed rate (<see cref="ShapeshifterLibraryAsset.MimicStepsPerSecond"/>); a member's place
    /// is drawn between the last two steps, so the motion is as smooth as the frame rate.</para>
    /// </summary>
    public sealed class ShapeshifterMimic
    {
        public readonly string ColonyKey;
        readonly ShapeshifterLibraryAsset _shapes;
        readonly Vector3 _ax, _ay, _az;             // world: the field's x (long), y (side), z (up)
        readonly Vector3 _centre;
        readonly float _membrane;
        Vector3 _meet;
        ShapeshifterMurmuration _sim;
        float[] _lx, _ly, _lz;                      // the step before the last, for drawing between steps
        float _clock;

        /// <summary>Started: the field was ready and the swarm is schooling in its shape.</summary>
        public bool Running => _sim != null;

        /// <summary>Members, in the order the swarm gave them at <see cref="TryStart"/>.</summary>
        public int Count => _sim?.Count ?? 0;

        /// <param name="membraneRadius">The cell's: once the mimic's size is known (<see cref="TryStart"/>) it stands far
        /// enough in from the membrane to fit inside it, on the line from the cell's centre through
        /// <paramref name="meet"/>.</param>
        public ShapeshifterMimic(ShapeshifterLibraryAsset shapes, string colonyKey, Vector3 cellCentre, Vector3 meet, float membraneRadius)
        {
            _shapes = shapes;
            ColonyKey = colonyKey;
            _meet = meet;
            _centre = cellCentre;
            _membrane = membraneRadius;
            var o = ShapeshifterOrbit.Through(cellCentre.x, cellCentre.y, cellCentre.z, meet.x, meet.y, meet.z);
            _ax = new Vector3(o.Vx, o.Vy, o.Vz);        // travel
            _ay = -new Vector3(o.Ux, o.Uy, o.Uz);       // inward (the station x of ShapeshifterOrbit.Place)
            _az = new Vector3(o.Nx, o.Ny, o.Nz);        // the circle's normal
        }

        /// <summary>The colony's field is still building on a worker thread, or failed (the swarm then merges without it).</summary>
        public bool Failed => _shapes.MimicFailed(ColonyKey);

        /// <summary>
        /// Start schooling once the field is built: every member enters the mimic where it swims now, with its velocity
        /// and heading. False while the field is still building (ask again next frame).
        /// </summary>
        public bool TryStart(System.Collections.Generic.IReadOnlyList<ShapeshifterFauna> swarm)
        {
            if (_sim != null) return true;
            if (swarm.Count == 0 || !_shapes.TryMimicField(ColonyKey, out var field, out var settings, swarm.Count)) return false;
            int n = swarm.Count;
            var hl = new float[n]; var hw = new float[n]; var pr = new int[n];
            for (int i = 0; i < n; i++)
            {
                var m = swarm[i];
                if (m) m.MimicSize(out hl[i], out hw[i], out pr[i]);
                else { hl[i] = hw[i] = 1f; pr[i] = 1; }
            }
            var sim = new ShapeshifterMurmuration(field, settings, hl, hw, pr);
            float u = sim.UnitsPerVoxel, perStep = 1f / (_shapes.MimicStepsPerSecond * u);
            // drawn in from the membrane so the shape AT ITS SIZE fits the cell (a Kaiju's mimic is a seventh of the
            // Kaiju, so it need not stand at the centre the way the Kaiju itself would)
            float room = Mathf.Max(0f, _membrane - 0.5f * field.W * u);
            var off = _meet - _centre;
            if (off.magnitude > room) _meet = _centre + off.normalized * room;
            for (int i = 0; i < n; i++)
            {
                var m = swarm[i];
                if (!m) continue;
                var d = (m.transform.position - _meet) / u;
                sim.Px[i] = field.Cx + Vector3.Dot(d, _ax); sim.Py[i] = field.Cy + Vector3.Dot(d, _ay); sim.Pz[i] = field.Cz + Vector3.Dot(d, _az);
                var v = m.SwimVelocity * perStep;
                sim.Vx[i] = Vector3.Dot(v, _ax); sim.Vy[i] = Vector3.Dot(v, _ay); sim.Vz[i] = Vector3.Dot(v, _az);
                var f = m.transform.forward;
                sim.Hx[i] = Vector3.Dot(f, _ax); sim.Hy[i] = Vector3.Dot(f, _ay); sim.Hz[i] = Vector3.Dot(f, _az);
                sim.ThinUp[i] = m.MimicThinUp;
            }
            _sim = sim;
            _lx = (float[])sim.Px.Clone(); _ly = (float[])sim.Py.Clone(); _lz = (float[])sim.Pz.Clone();
            _clock = 0f;
            return true;
        }

        /// <summary>Run the steps <paramref name="dt"/> owes (at most four a frame: a long frame slows the mimic, never jumps it).</summary>
        public void Tick(float dt)
        {
            if (_sim == null) return;
            float step = 1f / _shapes.MimicStepsPerSecond;
            _clock += dt;
            int steps = 0;
            while (_clock >= step && steps < 4)
            {
                System.Array.Copy(_sim.Px, _lx, _lx.Length); System.Array.Copy(_sim.Py, _ly, _ly.Length); System.Array.Copy(_sim.Pz, _lz, _lz.Length);
                _sim.Step();
                _clock -= step;
                steps++;
            }
            if (steps == 4) _clock = Mathf.Min(_clock, step);
        }

        /// <summary>Member <paramref name="i"/>'s place in the world now (between the last two steps).</summary>
        public Vector3 Place(int i)
        {
            float f = Mathf.Clamp01(_clock * _shapes.MimicStepsPerSecond), F = 1f - f;
            float x = _lx[i] * F + _sim.Px[i] * f, y = _ly[i] * F + _sim.Py[i] * f, z = _lz[i] * F + _sim.Pz[i] * f;
            var fld = _sim.F;
            return _meet + _sim.UnitsPerVoxel * ((x - fld.Cx) * _ax + (y - fld.Cy) * _ay + (z - fld.Cz) * _az);
        }

        /// <summary>Member <paramref name="i"/>'s up in the world: the mimic's grid up about its heading, rolled to lie
        /// along the shape's surface when the recipe rolls (thin-spined forms); the world's up when it does not.</summary>
        public Vector3 Up(int i)
        {
            if (_sim == null || _sim.P.Roll <= 0f) return Vector3.up;
            _sim.DrawnHeading(i, out float hx, out float hy, out float hz);
            ShapeshifterMurmuration.Basis(hx, hy, hz, _sim.Roll[i], out _, out _, out _, out float ux, out float uy, out float uz);
            return ux * _ax + uy * _ay + uz * _az;
        }

        /// <summary>True when the recipe draws member <paramref name="i"/> along its own heading (folds and leans): the
        /// body then faces <see cref="Forward"/> instead of its swim.</summary>
        public bool Leans(int i) => _sim != null && _sim.Folds && _sim.P.GAlign > 0f && _sim.Patrol(i) >= 0;

        /// <summary>Member <paramref name="i"/>'s drawn heading in the world (leaned along the spine it patrols).</summary>
        public Vector3 Forward(int i)
        {
            _sim.DrawnHeading(i, out float hx, out float hy, out float hz);
            return hx * _ax + hy * _ay + hz * _az;
        }

        /// <summary>The fold level member <paramref name="i"/> is drawn at (0 its form, up to
        /// <see cref="ShapeshifterLibraryAsset.FoldLevels"/> its needle).</summary>
        public int FoldLevel(int i) => _sim == null ? 0 : _sim.FoldLevel(i);

        /// <summary>The mimic's size as a share of the colony's own (the murmuration's M); 0 before it runs.</summary>
        public float Scale => _sim?.M ?? 0f;

        /// <summary>The largest speed a member of the mimic swims, world units a second (its own cap in the field).</summary>
        public float TopSpeed => _sim == null ? 0f : _sim.P.V0 * 1.2f * _sim.UnitsPerVoxel * _shapes.MimicStepsPerSecond;
    }
}
