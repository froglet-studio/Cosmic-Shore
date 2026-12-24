using System;
using System.Collections.Generic;
using System.Globalization;
using Amoebius;
using CosmicShore.Engine;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;

namespace CosmicShore.Player
{
    /// <summary>
    /// A film camera for trailers: <c>--film-camera MODE[:key=value,...]</c>, or <c>--do FRAME:camera MODE[:...]</c> to
    /// change it mid-run. It frames the local pilot's vessel (the seat the Hub's Trailer Studio films) and leaves the
    /// game's own camera alone: it moves the main camera just before the frame is drawn and puts it back before the next
    /// tick, so the game's follow camera, its smoothing and everything that reads the camera behave exactly as they would.
    ///
    ///   follow   behind and above the vessel, smoothed, horizon kept level (the shot most of a short is made of)
    ///   side     beside the vessel, a little ahead, moving with it: prisms that stand still slide past behind it
    ///   orbit    circles the vessel slowly; with <c>timescale</c> it is the slow-motion shot of an ability firing
    ///   wide     high above and far behind: the whole race and its trails, the vessel small in the middle
    ///   front    ahead of the vessel looking back at it as it flies at the camera
    ///   rise     a vessel's entrance: starts low and close beside its nose and swings up over it to a top shot, then stays
    ///   arena    the whole level: stands off from where its prisms are and turns slowly round them, no vessel needed
    ///   cell     a fixed place in the cell, no vessel needed: from x,y,z towards tx,ty,tz, both measured from the cell's middle
    ///   game     the game's own camera, untouched (the default; <c>off</c> is the same)
    ///
    /// Keys (distances in world units, angles in degrees): <c>back</c>, <c>up</c>, <c>side</c> (the offset from the
    /// vessel), <c>fov</c> (the frame's side-to-side view; the game's own lens when it is not given), <c>smooth</c> (seconds
    /// the camera lags behind), <c>speed</c>
    /// (orbit, degrees a second of real time, so it keeps turning at film speed in slow motion), <c>at</c> (orbit's
    /// starting angle), <c>hud</c> (1 keeps the HUD, which a film camera hides), <c>scale</c> (every distance at once: the
    /// defaults frame the Squirrel about a fifth of the frame wide; a hull twice its size takes scale=2, the Rhino 8),
    /// <c>fit</c> (1 takes the scale from how far behind this hull its own camera is authored to follow, so one spec frames
    /// any vessel). For <c>rise</c>, <c>back</c> is how far off the top shot stands, <c>at</c> the angle round the vessel it
    /// starts from (180 is straight ahead of the nose) and <c>over</c> the seconds of film it takes; it starts when it is
    /// set, so set it on its first frame (<c>--do FRAME:camera rise</c>). For <c>arena</c>, <c>back</c> is the distance (1 fills the frame), <c>up</c> the angle above the level and
    /// <c>at</c> the angle round it; without <c>at</c> it stands where the level shows most of itself.
    ///
    /// The lens is the game's (Docs/SPEED_TUNNEL.md): its wide home view, where the Panini projection bends the edges of
    /// the frame, narrowed by the law's push-in as the vessel speeds up. A narrow lens of its own hides both: at 70
    /// degrees side to side Panini moves almost nothing. On a tall frame (9:16) the game's view is a thin slice side to
    /// side, so the lens is never narrower than <see cref="MinSideways"/> before the push-in.
    /// </summary>
    public static class FilmCamera
    {
        public enum Mode { Game, Follow, Side, Orbit, Wide, Front, Arena, Rise, Cell }

        public sealed class Shot
        {
            public Mode Mode = Mode.Game;
            /// <summary>1 keeps the HUD, 0 hides it; unset (-1), a film camera hides it and the game's camera keeps it.</summary>
            public float Back, Up, Side, Fov, Smooth = 0.35f, Speed = 12f, At, Hud = -1f, Scale = 1f, Fit, Over;
            /// <summary>Cell's place and what it looks at, from the middle of the cell.</summary>
            public Vector3 From, To;
        }

        /// <summary>The narrowest side-to-side view of a shot that names no <c>fov</c> (a tall frame), in degrees.</summary>
        public const float MinSideways = 70f;

        static Shot s_shot = new();
        static Camera s_cam;
        static Vector3 s_savedPos;
        static Quaternion s_savedRot;
        static float s_savedFov;
        static bool s_applied, s_placed;
        static Vector3 s_off, s_vel, s_up = Vector3.up;
        static float s_angle, s_fit = 1f, s_risen;
        static Vector3 s_centre;
        static float s_away;
        static Transform s_target;
        static int s_nextFind;

        public static bool Active => s_shot.Mode != Mode.Game;

        /// <summary>
        /// A film camera draws the game without its HUD (scores, chips, feed) unless the shot asks for it (hud=1); the
        /// game's own camera keeps it unless the shot asks to hide it (<c>game:hud=0</c>: the menu's Toy Box, filmed
        /// through the game's camera with no menu over it).
        /// </summary>
        public static bool HidesHud => s_shot.Hud == 0f || (s_shot.Hud < 0f && Active);

        /// <summary>Reads <c>MODE[:key=value,...]</c>; false (and the camera unchanged) when the spec is not one.</summary>
        public static bool TryParse(string spec, out Shot shot)
        {
            shot = null;
            if (string.IsNullOrWhiteSpace(spec)) return false;
            var parts = spec.Trim().Split(':', 2);
            string name = parts[0].Trim().ToLowerInvariant();
            var s = new Shot();
            switch (name)
            {
                case "game": case "off": s.Mode = Mode.Game; break;
                case "follow": s.Mode = Mode.Follow; s.Back = 6f; s.Up = 1.8f; break;
                case "side": s.Mode = Mode.Side; s.Back = -1.5f; s.Up = 1f; s.Side = 7f; break;
                case "orbit": s.Mode = Mode.Orbit; s.Back = 7f; s.Up = 2f; s.Speed = 20f; break;
                case "wide": s.Mode = Mode.Wide; s.Back = 20f; s.Up = 9f; s.Smooth = 0.8f; break;
                case "front": s.Mode = Mode.Front; s.Back = -9f; s.Up = 1.5f; break;
                case "rise": s.Mode = Mode.Rise; s.Back = 8f; s.At = 150f; s.Over = 9f; break;
                case "arena": s.Mode = Mode.Arena; s.Back = 1.08f; s.Up = 24f; s.At = float.NaN; s.Speed = 3f; break;
                case "cell": s.Mode = Mode.Cell; break;
                default: return false;
            }
            if (parts.Length > 1)
                foreach (var kv in parts[1].Split(',', StringSplitOptions.RemoveEmptyEntries))
                {
                    var p = kv.Split('=', 2);
                    if (p.Length != 2 || !float.TryParse(p[1], NumberStyles.Float, CultureInfo.InvariantCulture, out float v)) return false;
                    switch (p[0].Trim().ToLowerInvariant())
                    {
                        case "back": s.Back = v; break;
                        case "up": s.Up = v; break;
                        case "side": s.Side = v; break;
                        case "fov": s.Fov = Math.Clamp(v, 20f, 120f); break;
                        case "smooth": s.Smooth = Math.Max(0f, v); break;
                        case "speed": s.Speed = v; break;
                        case "at": s.At = v; break;
                        case "hud": s.Hud = v; break;
                        case "scale": s.Scale = Math.Max(0.05f, v); break;
                        case "fit": s.Fit = v; break;
                        case "x": s.From.x = v; break;
                        case "y": s.From.y = v; break;
                        case "z": s.From.z = v; break;
                        case "tx": s.To.x = v; break;
                        case "ty": s.To.y = v; break;
                        case "tz": s.To.z = v; break;
                        case "over": s.Over = Math.Max(0.1f, v); break;
                        default: return false;
                    }
                }
            // scale: every distance at once, so a hull twice the Squirrel's size keeps the same framing with scale=2
            s.Back *= s.Scale; s.Up *= s.Scale; s.Side *= s.Scale;
            if (s.Mode == Mode.Cell && (s.To - s.From).sqrMagnitude < 1e-4f) return false;   // it must look somewhere
            shot = s;
            return true;
        }

        public static bool Set(string spec)
        {
            if (!TryParse(spec, out var shot)) return false;
            s_shot = shot;
            s_placed = false;   // a new shot starts where it belongs, never glides in from the last one
            s_away = 0f;        // and measures its level again
            s_angle = shot.At;
            s_risen = 0f;
            Console.WriteLine($"[film-camera] {spec.Trim()}");
            return true;
        }

        /// <summary>Before the game ticks: the main camera goes back to where the game left it.</summary>
        public static void Restore()
        {
            if (!s_applied) return;
            s_applied = false;
            if (s_cam == null) return;
            s_cam.transform.SetPositionAndRotation(s_savedPos, s_savedRot);
            s_cam.fieldOfView = s_savedFov;
        }

        /// <summary>After the game ticks, before the frame is drawn: the film camera takes the main camera's place.</summary>
        public static void Apply(int frame)
        {
            if (!Active || s_applied) return;   // drawn twice between ticks: it is already in place
            var cam = Camera.main;
            if (cam == null) return;
            if (s_shot.Mode == Mode.Arena) { Arena(cam); return; }
            if (s_shot.Mode == Mode.Cell) { InCell(cam); return; }
            var target = Target(frame);
            if (target == null) return;

            float dt = Math.Max(Time.deltaTime, 0f), real = Math.Max(Time.unscaledDeltaTime, 0f);
            Vector3 at = target.position, fwd = target.forward;
            // The horizon: the vessel's up, followed slowly, so a roll of the vessel never rolls the picture.
            s_up = s_placed ? Vector3.Slerp(s_up, target.up, 1f - MathF.Exp(-dt / 1.2f)).normalized : target.up;
            Vector3 right = Vector3.Cross(s_up, fwd).normalized;
            if (right.sqrMagnitude < 1e-6f) right = target.right;
            Vector3 level = Vector3.Cross(right, s_up).normalized;   // forward, kept at right angles to the horizon

            if (!s_placed) s_fit = s_shot.Fit > 0f ? LevelFrame.FitScale(FollowDistance(target)) : 1f;
            float back = s_shot.Back * s_fit, above = s_shot.Up * s_fit, aside = s_shot.Side * s_fit;

            if (s_shot.Mode == Mode.Rise)
            {
                // Real time, like the orbit: the move keeps its pace while the game runs in slow motion under it.
                var (off, up) = LevelFrame.Rise(s_risen / s_shot.Over, s_shot.At, back);
                s_risen += real;
                s_placed = true;
                var body = Quaternion.LookRotation(level, s_up);
                Take(cam, at + body * off, Quaternion.LookRotation(body * -off.normalized, body * up));
                Lens(cam);
                return;
            }

            Vector3 want;
            switch (s_shot.Mode)
            {
                case Mode.Orbit:
                    s_angle += s_shot.Speed * real;
                    var around = Quaternion.AngleAxis(s_angle, s_up) * (-level);
                    want = at + around * back + s_up * above;
                    break;
                default:
                    want = at - level * back + s_up * above + right * aside;
                    break;
            }
            // The offset from the vessel is what lags, never the position: a camera that chased the position of a
            // vessel at 150 units a second would trail it by 50 more units and lose it among the trails.
            if (!s_placed || s_shot.Smooth <= 0f) { s_off = want - at; s_vel = Vector3.zero; s_placed = true; }
            else s_off = Vector3.SmoothDamp(s_off, want - at, ref s_vel, s_shot.Smooth, float.PositiveInfinity, dt);
            var pos = at + s_off;

            // Look a little ahead of the vessel, so it sits in the lower middle of the frame with its way ahead in view.
            Vector3 look = at + level * (s_shot.Mode == Mode.Front ? 0f : back * 0.35f);
            var dir = look - pos;
            if (dir.sqrMagnitude < 1e-4f) return;

            Take(cam, pos, Quaternion.LookRotation(dir.normalized, s_up));
            Lens(cam);
        }

        /// <summary>The shot's lens, from the game's own, with the speed law's push-in.</summary>
        static void Lens(Camera cam)
        {
            float home = HomeFov(s_savedFov);
            float lens = VerticalFov(s_shot.Fov > 0f ? s_shot.Fov : Sideways(home, cam.aspect), cam.aspect);
            cam.fieldOfView = PushIn(lens, home, VesselSpeedTunnel.IsActive ? VesselSpeedTunnel.Effect01 : 0f, VesselSpeedTunnel.Config);
        }

        /// <summary>The main camera stands here for this frame; <see cref="Restore"/> puts it back.</summary>
        static void Take(Camera cam, Vector3 pos, Quaternion rot)
        {
            s_cam = cam;
            s_savedPos = cam.transform.position;
            s_savedRot = cam.transform.rotation;
            s_savedFov = cam.fieldOfView;
            s_applied = true;
            cam.transform.SetPositionAndRotation(pos, rot);
        }

        /// <summary>How far behind this hull the game's camera follows (its CameraSettingsSO), which says how big it is.</summary>
        static float FollowDistance(Transform vessel) =>
            vessel.TryGetComponent<CosmicShore.Gameplay.VesselCameraCustomizer>(out var c) && c.Settings != null ? c.Settings.followOffset.magnitude : 0f;

        /// <summary>
        /// The whole level. It is measured once a shot, from the prisms standing in it (a track runs far outside its cell,
        /// a court fills a part of it), or from the cell when it holds next to none, and seen from outside that.
        /// </summary>
        static void Arena(Camera cam)
        {
            float sideways = s_shot.Fov > 0f ? s_shot.Fov : 60f;
            // a level's picture is cut to 3:2, so on a wider frame the level keeps to that much of its middle
            float high = MathF.Tan(sideways * 0.5f * Mathf.Deg2Rad) / Math.Max(cam.aspect, 0.01f), wide = high * Math.Min(cam.aspect, 1.5f);
            if (s_away <= 0f)
            {
                var at = new List<Vector3>();
                foreach (var p in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Gameplay.Prism>(FindObjectsSortMode.None))
                    if (p.gameObject.activeInHierarchy) at.Add(p.transform.position);
                if (float.IsNaN(s_angle)) s_angle = at.Count < LevelFrame.Enough ? 35f : LevelFrame.Broadside(at, s_shot.Up);
                if (!LevelFrame.Fill(at, Quaternion.Euler(s_shot.Up, s_angle, 0f), wide, high, out s_centre, out s_away))
                {
                    s_centre = Vector3.zero;
                    s_away = 600f / wide;
                    foreach (var cell in CosmicShore.Gameplay.Cell.ActiveCellsSnapshot)
                        if (cell != null && cell.MembraneRadius > 0f) { s_centre = cell.transform.position; s_away = cell.MembraneRadius * 0.6f / wide; break; }
                }
                Console.WriteLine($"[film-camera] the level: {at.Count} prisms, seen from {s_away:0} units off, {s_angle:0} degrees round");
            }
            s_angle += s_shot.Speed * Math.Max(Time.unscaledDeltaTime, 0f);
            var from = Quaternion.Euler(s_shot.Up, s_angle, 0f) * Vector3.back;
            Take(cam, s_centre + from * (s_away * s_shot.Back), Quaternion.LookRotation(-from, Vector3.up));
            cam.fieldOfView = VerticalFov(sideways, cam.aspect);
        }

        /// <summary>A fixed place in the nearest cell to the world's middle, the one a menu or a mode plays in.</summary>
        static void InCell(Camera cam)
        {
            Vector3 middle = Vector3.zero;
            float nearest = float.PositiveInfinity;
            foreach (var cell in CosmicShore.Gameplay.Cell.ActiveCellsSnapshot)
                if (cell != null && cell.transform.position.sqrMagnitude < nearest) { middle = cell.transform.position; nearest = middle.sqrMagnitude; }
            var way = (s_shot.To - s_shot.From).normalized;
            var up = MathF.Abs(way.y) > 0.99f ? Vector3.forward : Vector3.up;
            Take(cam, middle + s_shot.From, Quaternion.LookRotation(way, up));
            cam.fieldOfView = VerticalFov(s_shot.Fov > 0f ? s_shot.Fov : 90f, cam.aspect);
        }

        /// <summary>The game's view at rest: while the speed law narrows the camera, what it narrows from.</summary>
        static float HomeFov(float live) =>
            VesselSpeedTunnel.IsActive && VesselSpeedTunnel.HomeFieldOfView > 0f ? VesselSpeedTunnel.HomeFieldOfView : live;

        /// <summary>The side-to-side view of the game's lens at this aspect, never under <see cref="MinSideways"/>.</summary>
        public static float Sideways(float home, float aspect) =>
            Math.Max(MinSideways, 2f * MathF.Atan(MathF.Tan(home * 0.5f * Mathf.Deg2Rad) * aspect) * Mathf.Rad2Deg);

        /// <summary>
        /// The speed law's push-in on a film lens: the picture is magnified by as much as the law magnifies the game's own
        /// view at this speed (degrees do not carry over: 25 degrees off a narrow lens is a far stronger zoom).
        /// </summary>
        public static float PushIn(float lens, float home, float effect01, SpeedTunnelConfigSO law)
        {
            if (effect01 <= 0f || home <= 0f) return lens;
            float k = MathF.Tan(law.FovFor(home, effect01) * 0.5f * Mathf.Deg2Rad) / MathF.Tan(home * 0.5f * Mathf.Deg2Rad);
            return 2f * MathF.Atan(MathF.Tan(lens * 0.5f * Mathf.Deg2Rad) * k) * Mathf.Rad2Deg;
        }

        /// <summary>The vertical view that shows <paramref name="sideways"/> degrees side to side at this aspect.</summary>
        public static float VerticalFov(float sideways, float aspect)
        {
            if (aspect <= 0f) return sideways;
            float half = MathF.Atan(MathF.Tan(sideways * 0.5f * MathF.PI / 180f) / aspect);
            return Math.Clamp(half * 2f * 180f / MathF.PI, 10f, 120f);
        }

        /// <summary>The local pilot's vessel (the Studio's filmed seat); looked for a few times a second.</summary>
        static Transform Target(int frame)
        {
            if (s_target != null && s_target.gameObject.activeInHierarchy) return s_target;
            if (frame < s_nextFind) return null;
            s_nextFind = frame + 15;
            foreach (var v in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Gameplay.VesselController>(FindObjectsSortMode.None))
            {
                var player = v.VesselStatus?.Player;
                if (player == null || !player.IsLocalPilot) continue;
                s_target = v.transform;
                s_placed = false;
                Console.WriteLine($"[film-camera] framing {v.name}");
                return s_target;
            }
            return null;
        }
    }
}
