using System.Linq;
using CosmicShore.Content;
using CosmicShore.Content.Scenes;
using CosmicShore.Engine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// C2: particle systems simulate and load. The game loop ticks them (they are not
    /// MonoBehaviours): emission over time and bursts, lifetime, the stop action, and the modules a
    /// prefab serializes reach the engine's modules.
    /// </summary>
    public class ParticleSystemTests
    {
        const float Dt = 1f / 60f;

        static ParticleSystem Make(GameLoop loop, bool loopIt = false)
        {
            var go = new GameObject("ps");
            var ps = go.AddComponent<ParticleSystem>();
            var main = ps.main;
            main.loop = loopIt;
            main.duration = 1f;
            main.startLifetime = 0.5f;
            main.startSpeed = 2f;
            main.playOnAwake = true;
            var emission = ps.emission;
            emission.rateOverTime = 0f;
            return ps;
        }

        [Fact]
        public void ABurst_EmitsItsCount_AndTheParticlesDieAtTheirLifetime()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            ps.emission.SetBursts(new[] { new ParticleSystem.Burst(0f, 12f) });
            loop.Tick(Dt);
            Assert.Equal(12, ps.particleCount);
            Assert.True(ps.isPlaying);
            // Moving at startSpeed away from the shape.
            var buffer = new ParticleSystem.RenderParticle[4];
            Assert.Equal(12, ps.GetRenderParticles(ref buffer));
            for (int i = 0; i < 20; i++) loop.Tick(Dt);
            Assert.All(buffer.Take(12), p => Assert.True(p.Velocity.magnitude > 1.9f && p.Velocity.magnitude < 2.1f, $"speed {p.Velocity.magnitude}"));
            for (int i = 0; i < 20; i++) loop.Tick(Dt);
            Assert.Equal(0, ps.particleCount); // 0.5 s lifetime is over
        }

        [Fact]
        public void RateOverTime_EmitsAboutRateTimesSeconds_AndADestroyStopActionRemovesTheObject()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var emission = ps.emission;
            emission.rateOverTime = 60f;
            var main = ps.main;
            main.startLifetime = 5f;
            main.stopAction = ParticleSystemStopAction.Destroy;
            for (int i = 0; i < 30; i++) loop.Tick(Dt); // half a second
            Assert.InRange(ps.particleCount, 27, 31);
            var go = ps.gameObject;
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            loop.Tick(Dt);
            Assert.True(go == null || go.destroyedFlag, "the Destroy stop action destroys the GameObject");
        }

        [Fact]
        public void APrefabsSerializedModules_ReachTheEngine()
        {
            if (ContentYamlTests.ProjectRoot == null) return;
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var db = ContentYamlTests.Db;
            var loader = new AssetLoader(db, new ScriptTypeMap(db, new[] { typeof(GameObject).Assembly }));
            var scene = new SceneInstantiator(loader, new InstantiateOptions
            {
                IncludeScript = t => t.Namespace?.StartsWith("CosmicShore.Engine") == true,
                Activate = true,
            }).Instantiate(PrefabGraph.Build(db, db.LoadPath("Assets/_Prefabs/Environment/Materials/FX/FX_skimmer_greenblock.prefab")));
            var systems = scene.Roots.SelectMany(r => r.GetComponentsInChildren<ParticleSystem>(true)).ToList();
            Assert.True(systems.Count >= 2, $"{systems.Count} systems");
            // fx_sparks_box: lengthInSec 0.5, looping, maxNumParticles 360, a box-edge shape, startLifetime 0.08.
            var ps = systems.First(p => p.gameObject.name == "fx_sparks_box");
            Assert.Equal(360, ps.main.maxParticles);
            Assert.Equal(0.5f, ps.main.duration);
            Assert.True(ps.main.loop);
            Assert.Equal(ParticleSystemShapeType.BoxEdge, ps.shape.shapeType);
            Assert.Equal(0.08f, ps.main.startLifetime.constant, 3);
            Assert.True(ps.GetComponent<ParticleSystemRenderer>().sharedMaterials.Length >= 1);
        }

        /// <summary>
        /// VFX Graph (approximate): VfxArcLightning's VisualEffect loads its asset name and property
        /// sheet, and while awake draws its two Bezier arcs through ProceduralLines every frame.
        /// </summary>
        [Fact]
        public void TheArcLightningVfx_LoadsItsPropertySheet_AndDrawsTwoArcsAFrame()
        {
            if (ContentYamlTests.ProjectRoot == null) return;
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var db = ContentYamlTests.Db;
            var loader = new AssetLoader(db, new ScriptTypeMap(db, new[] { typeof(GameObject).Assembly, typeof(CosmicShore.Engine.VFX.VisualEffect).Assembly }));
            var scene = new SceneInstantiator(loader, new InstantiateOptions
            {
                IncludeScript = t => t.Namespace?.StartsWith("CosmicShore.Engine") == true,
                Activate = true,
            }).Instantiate(PrefabGraph.Build(db, db.LoadPath("Assets/_Prefabs/Environment/Materials/FX/VfxArcLightning.prefab")));
            var ve = scene.Roots.SelectMany(r => r.GetComponentsInChildren<CosmicShore.Engine.VFX.VisualEffect>(true)).Single();
            Assert.Equal("vfxgraph_arclightning", ve.visualEffectAsset.name);
            Assert.True(ve.HasFloat("Thickness"));
            Assert.Equal(0.1f, ve.GetFloat("Thickness"), 3);
            Assert.Equal(-9.11f, ve.GetVector3("Pos2").x, 2);
            loop.Tick(Dt);
            Assert.Equal(2, ProceduralLines.Current.Count);
            ve.Stop();
            loop.Tick(Dt);
            Assert.Empty(ProceduralLines.Current);
        }
    
        [Fact]
        public void PerParticleTrails_FollowTheParticle_HeadFirst()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var main = ps.main; main.startLifetime = 2f; main.simulationSpace = ParticleSystemSimulationSpace.World;
            var trails = ps.trails; trails.enabled = true; trails.mode = ParticleSystemTrailMode.PerParticle; trails.ratio = 1f;
            trails.lifetime = 1f; trails.minVertexDistance = 0f;
            ps.emission.SetBursts(new[] { new ParticleSystem.Burst(0f, 1f) });
            for (int i = 0; i < 20; i++) loop.Tick(Dt);
            var verts = new ParticleSystem.TrailVertex[4];
            var strips = new System.Collections.Generic.List<int>();
            int n = ps.GetRenderTrails(ref verts, strips);
            Assert.Single(strips);
            Assert.True(n >= 10, $"{n} vertices");
            var particles = new ParticleSystem.RenderParticle[1];
            ps.GetRenderParticles(ref particles);
            Assert.Equal(particles[0].Position, verts[0].Position);
            // Older vertices lie back toward the emitter.
            Assert.True(verts[n - 1].Position.magnitude < verts[0].Position.magnitude);
        }

        [Fact]
        public void RibbonTrails_JoinTheLiveParticlesInEmissionOrder()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var main = ps.main; main.startLifetime = 5f;
            var trails = ps.trails; trails.enabled = true; trails.mode = ParticleSystemTrailMode.Ribbon;
            var emission = ps.emission; emission.rateOverTime = 60f;
            for (int i = 0; i < 6; i++) loop.Tick(Dt);
            var verts = new ParticleSystem.TrailVertex[4];
            var strips = new System.Collections.Generic.List<int>();
            int n = ps.GetRenderTrails(ref verts, strips);
            Assert.Single(strips);
            Assert.Equal(ps.particleCount, n);
            trails.ribbonCount = 2;
            ps.GetRenderTrails(ref verts, strips);
            Assert.Equal(2, strips.Count);
        }

        [Fact]
        public void InheritVelocity_AddsTheEmittersMotion_AndNoiseBendsTheFlight()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var main = ps.main; main.startLifetime = 5f; main.startSpeed = 0f; main.simulationSpace = ParticleSystemSimulationSpace.World;
            var iv = ps.inheritVelocity; iv.enabled = true; iv.mode = ParticleSystemInheritVelocityMode.Initial; iv.curve = 1f;
            for (int i = 0; i < 3; i++) { ps.transform.position += new Vector3(10f * Dt, 0, 0); loop.Tick(Dt); }
            ps.Emit(1);
            var buffer = new ParticleSystem.RenderParticle[1];
            ps.GetRenderParticles(ref buffer);
            Assert.True(System.Math.Abs(buffer[0].Velocity.x - 10f) < 0.5f, $"vx {buffer[0].Velocity.x}");

            var still = Make(loop);
            var m2 = still.main; m2.startLifetime = 5f; m2.startSpeed = 0f; m2.simulationSpace = ParticleSystemSimulationSpace.World;
            var shape = still.shape; shape.shapeType = ParticleSystemShapeType.Sphere; shape.radius = 3f;
            loop.Tick(Dt);
            still.Emit(8);
            var before = new ParticleSystem.RenderParticle[8];
            still.GetRenderParticles(ref before);
            var p0 = before.Take(8).Select(p => p.Position).ToArray();
            for (int i = 0; i < 10; i++) loop.Tick(Dt);
            var after = new ParticleSystem.RenderParticle[8];
            still.GetRenderParticles(ref after);
            Assert.All(Enumerable.Range(0, 8), k => Assert.Equal(p0[k], after[k].Position)); // no noise: they hold still
            var noise = still.noise; noise.enabled = true; noise.strength = 2f; noise.frequency = 0.5f;
            for (int i = 0; i < 30; i++) loop.Tick(Dt);
            still.GetRenderParticles(ref after);
            Assert.True(Enumerable.Range(0, 8).Count(k => (after[k].Position - p0[k]).magnitude > 0.05f) >= 6, "noise moves the particles");
        }

        [Fact]
        public void APerParticleTrail_PastItsPointCap_DropsItsOldestPoint_AndKeepsFollowing()
        {
            // 256 points is the cap: at 30 steps a second, 10 s pushes 300. The old cap wrote one past the end.
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var main = ps.main; main.startLifetime = 60f; main.simulationSpace = ParticleSystemSimulationSpace.World;
            var trails = ps.trails; trails.enabled = true; trails.mode = ParticleSystemTrailMode.PerParticle; trails.ratio = 1f;
            trails.lifetime = 1f; trails.minVertexDistance = 0f;
            ps.emission.SetBursts(new[] { new ParticleSystem.Burst(0f, 1f) });
            var thrown = Record.Exception(() => ps.Simulate(10f));
            Assert.Null(thrown);
            Assert.Equal(1, ps.particleCount);
            var verts = new ParticleSystem.TrailVertex[4];
            var strips = new System.Collections.Generic.List<int>();
            int n = ps.GetRenderTrails(ref verts, strips);
            Assert.Single(strips);
            Assert.Equal(257, n); // the particle, then 256 points
            // The newest point is where the particle is now (it kept being pushed past the cap); the oldest lies back toward the emitter.
            Assert.True((verts[0].Position - verts[1].Position).magnitude < 0.1f, $"{(verts[0].Position - verts[1].Position).magnitude}");
            Assert.True(verts[n - 1].Position.magnitude < verts[1].Position.magnitude);
        }

        [Fact]
        public void RibbonTrails_JoinOnlyTheParticlesTheRatioPicks()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var main = ps.main; main.startLifetime = 5f; main.maxParticles = 1000;
            var trails = ps.trails; trails.enabled = true; trails.mode = ParticleSystemTrailMode.Ribbon; trails.ratio = 0.2f;
            ps.emission.SetBursts(new[] { new ParticleSystem.Burst(0f, 400f) });
            loop.Tick(Dt);
            Assert.Equal(400, ps.particleCount);
            var verts = new ParticleSystem.TrailVertex[4];
            var strips = new System.Collections.Generic.List<int>();
            int n = ps.GetRenderTrails(ref verts, strips);
            Assert.InRange(n, 40, 140); // about 80 of 400
        }

        [Fact]
        public void APerParticleTrail_OutlivesItsParticle_OnlyWhenDieWithParticlesIsOff()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            ParticleSystem Trailed(bool die)
            {
                var ps = Make(loop);
                var main = ps.main; main.startLifetime = 0.5f; main.simulationSpace = ParticleSystemSimulationSpace.World;
                var trails = ps.trails; trails.enabled = true; trails.mode = ParticleSystemTrailMode.PerParticle; trails.ratio = 1f;
                trails.lifetime = 1f; trails.minVertexDistance = 0f; trails.dieWithParticles = die;
                ps.emission.SetBursts(new[] { new ParticleSystem.Burst(0f, 1f) });
                return ps;
            }
            var dies = Trailed(true);
            var lingers = Trailed(false);
            for (int i = 0; i < 36; i++) loop.Tick(Dt); // 0.6 s: both particles are gone
            Assert.Equal(0, dies.particleCount);
            Assert.Equal(0, lingers.particleCount);
            var verts = new ParticleSystem.TrailVertex[4];
            var strips = new System.Collections.Generic.List<int>();
            Assert.Equal(0, dies.GetRenderTrails(ref verts, strips));
            Assert.True(lingers.GetRenderTrails(ref verts, strips) >= 2);
            Assert.Single(strips);
            Assert.True(lingers.IsAlive());
            for (int i = 0; i < 60; i++) loop.Tick(Dt); // a second more: the trail has run its own 0.5 s out
            Assert.Equal(0, lingers.GetRenderTrails(ref verts, strips));
            Assert.Equal(0, lingers.orphanTrailCount);
            Assert.False(lingers.IsAlive());
        }

        [Fact]
        public void SizeBySpeed_ReadsTheSpeedTheParticleMovesAt()
        {
            // No start speed; velocity over lifetime moves it at 5 m/s, so size by speed (0..5 m/s -> 0..1) is full size.
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var main = ps.main; main.startLifetime = 5f; main.startSpeed = 0f; main.startSize = 1f;
            var vol = ps.velocityOverLifetime; vol.enabled = true; vol.x = 5f;
            var sbs = ps.sizeBySpeed; sbs.enabled = true; sbs.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 0f, 1f, 1f)); sbs.range = new Vector2(0f, 5f);
            loop.Tick(Dt);
            ps.Emit(1);
            for (int i = 0; i < 3; i++) loop.Tick(Dt);
            var buffer = new ParticleSystem.RenderParticle[1];
            ps.GetRenderParticles(ref buffer);
            Assert.True(buffer[0].Size.x > 0.9f, $"size {buffer[0].Size.x}");
        }

        [Fact]
        public void InheritVelocity_DoesNothingInLocalSpace()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var main = ps.main; main.startLifetime = 5f; main.startSpeed = 0f; main.simulationSpace = ParticleSystemSimulationSpace.Local;
            var iv = ps.inheritVelocity; iv.enabled = true; iv.mode = ParticleSystemInheritVelocityMode.Initial; iv.curve = 1f;
            for (int i = 0; i < 3; i++) { ps.transform.position += new Vector3(10f * Dt, 0, 0); loop.Tick(Dt); }
            ps.Emit(1);
            var buffer = new ParticleSystem.RenderParticle[1];
            ps.GetRenderParticles(ref buffer);
            Assert.True(buffer[0].Velocity.magnitude < 0.01f, $"v {buffer[0].Velocity}");
        }

        [Fact]
        public void APooledEffect_MovedWhileInactive_InheritsNoSpeedFromTheJump()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop);
            var main = ps.main; main.startLifetime = 5f; main.startSpeed = 0f; main.simulationSpace = ParticleSystemSimulationSpace.World;
            var iv = ps.inheritVelocity; iv.enabled = true; iv.mode = ParticleSystemInheritVelocityMode.Initial; iv.curve = 1f;
            loop.Tick(Dt); loop.Tick(Dt);
            ps.gameObject.SetActive(false);
            loop.Tick(Dt);
            ps.transform.position = new Vector3(100f, 0, 0);
            ps.gameObject.SetActive(true);
            loop.Tick(Dt);
            ps.Emit(1);
            var buffer = new ParticleSystem.RenderParticle[1];
            ps.GetRenderParticles(ref buffer);
            Assert.True(buffer[0].Velocity.magnitude < 0.01f, $"v {buffer[0].Velocity}");
        }

        [Fact]
        public void NoiseScroll_KeepsGoingAcrossALoop()
        {
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var ps = Make(loop, loopIt: true); // a 1 s loop
            var noise = ps.noise; noise.enabled = true; noise.scrollSpeed = 1f;
            float last = -1f;
            for (int i = 0; i < 150; i++)
            {
                loop.Tick(Dt);
                Assert.True(ps.noiseScrollOffset > last, $"step {i}: {ps.noiseScrollOffset} after {last}");
                last = ps.noiseScrollOffset;
            }
            Assert.True(last > 2.3f, $"{last}");
        }

        [Fact]
        public void TheCrackleTrails_LoadAsRibbonsInTheirTrailMaterial()
        {
            if (ContentYamlTests.ProjectRoot == null) return;
            using var loop = new GameLoop(nameof(ParticleSystemTests));
            var db = ContentYamlTests.Db;
            var loader = new AssetLoader(db, new ScriptTypeMap(db, new[] { typeof(GameObject).Assembly }));
            var scene = new SceneInstantiator(loader, new InstantiateOptions
            {
                IncludeScript = t => t.Namespace?.StartsWith("CosmicShore.Engine") == true,
                Activate = true,
            }).Instantiate(PrefabGraph.Build(db, db.LoadPath("Assets/_Prefabs/Environment/Materials/FX/fx_BlueCrackle.prefab")));
            var ps = scene.Roots.SelectMany(r => r.GetComponentsInChildren<ParticleSystem>(true)).First(p => p.trails.enabled);
            Assert.Equal(ParticleSystemTrailMode.Ribbon, ps.trails.mode);
            Assert.Equal(0.2f, ps.trails.ratio, 3);
            Assert.Equal(0.2f, ps.trails.minVertexDistance, 3);
            Assert.True(ps.trails.sizeAffectsWidth);
            Assert.NotNull(ps.GetComponent<ParticleSystemRenderer>().trailMaterial);
        }
}
}
