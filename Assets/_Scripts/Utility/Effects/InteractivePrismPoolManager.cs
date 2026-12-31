using CosmicShore.ECS;
using CosmicShore.Gameplay;
using UnityEngine;
using UnityEngine.SceneManagement;
using Cysharp.Threading.Tasks;
using CosmicShore.Soap;
using CosmicShore.Utility;
namespace CosmicShore.Utility
{
    public class InteractivePrismPoolManager : GenericPoolManager<Prism>
    {
        [Header("Cleanup Events")]
        [SerializeField] private ScriptableEventNoParam OnResetForReplay;
        [SerializeField] private ScriptableEventBool OnSceneTransition;

        // One allowance for every trail pool: they release in the same frames, so they share the frame.
        static SceneExitReleasePacer s_pacer = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetPacer() => s_pacer = new SceneExitReleasePacer();

        static readonly System.Collections.Generic.List<InteractivePrismPoolManager> s_live = new();

        /// <summary>Trail prisms the live pools are still handing back after a scene exit began.</summary>
        public static int TotalPendingRelease
        {
            get
            {
                int total = 0;
                for (int i = 0; i < s_live.Count; i++)
                    if (s_live[i]) total += s_live[i].PendingReleaseCount;
                return total;
            }
        }

        /// <summary>
        /// Every live trail pool starts handing its prisms back, a slice a frame. For a guest: the SOAP
        /// scene-transition event below is local to the host, so a guest's pools used to release everything in one
        /// go inside the load's frame (1.15 s for 57,000 prisms, Docs/PartySystem/BUGS.md B45). Called when its
        /// launch splash goes up, so it works through the host's hold, and again when the host's load arrives, for
        /// what was laid in between.
        /// </summary>
        public static void BeginReleaseAllForSceneExit()
        {
            for (int i = 0; i < s_live.Count; i++)
                if (s_live[i]) s_live[i].BeginSceneExitRelease();
        }

        void BeginSceneExitRelease()
        {
            s_pacer.BeginCovered();
            ReleaseAllActivePacedAsync(s_pacer).Forget();
        }

        private void OnEnable()
        {
            if (!s_live.Contains(this)) s_live.Add(this);
            if (OnResetForReplay != null)
                OnResetForReplay.OnRaised += HandleReset;
            if (OnSceneTransition != null)
                OnSceneTransition.OnRaised += HandleSceneTransition;
            SceneManager.activeSceneChanged += HandleActiveSceneChanged;
        }

        protected override void OnDisable()
        {
            base.OnDisable();
            s_live.Remove(this);
            if (OnResetForReplay != null)
                OnResetForReplay.OnRaised -= HandleReset;
            if (OnSceneTransition != null)
                OnSceneTransition.OnRaised -= HandleSceneTransition;
            SceneManager.activeSceneChanged -= HandleActiveSceneChanged;
        }

        private void HandleReset()
        {
            // [Optimization] Batch size 100 cleans fast but keeps Main Thread responsive for Network Heartbeats
            ReleaseAllActiveAsync(100).Forget();
        }

        private void HandleSceneTransition(bool isLoading)
        {
            // Release all active prisms back to pool before scene unload
            // to prevent visual artifacts from leaking across scene transitions.
            if (!isLoading)
                BeginSceneExitRelease();
        }

        private void HandleActiveSceneChanged(Scene oldScene, Scene newScene)
        {
            // Synchronously release all active prisms on scene change.
            // Works on both host and client - critical for clients where the
            // SOAP OnSceneTransition event never fires (Netcode drives their scene load).
            ReleaseAllActive();

            // Whatever a paced release still holds goes on under the next scene, at the small slice.
            s_pacer.EndCovered();
        }

        public override Prism Get(Vector3 position, Quaternion rotation, Transform parent = null, bool worldPositionStays = true)
        {
            var instance = Get_(position, rotation, parent, worldPositionStays);
            if (instance != null)
            {
                // -= first: exactly one handler per life, whatever a previous life left behind.
                instance.OnReturnToPool -= Release;
                instance.OnReturnToPool += Release;
            }
            return instance;
        }

        // Runs on EVERY path back into the pool, including the bulk scene-change releases that
        // bypass Release() - which is where the per-Get handler used to survive and double up
        // (GenericPoolManager.Release_ has the full story).
        protected override void OnReturnedToPool(Prism instance)
        {
            if (instance) instance.OnReturnToPool -= Release;
        }

        static readonly System.Collections.Generic.List<PrismRenderHandle> s_discardedHandles = new();

        // The companion entities go in one structural change. Left to Prism.OnDisable and OnDestroy, each is hidden
        // and then destroyed by a change of its own.
        protected override void OnDiscardingOverflow(System.Collections.Generic.List<Prism> items)
        {
            s_discardedHandles.Clear();
            for (int i = 0; i < items.Count; i++)
            {
                s_discardedHandles.Add(items[i].RenderHandle);
                items[i].RenderHandle = PrismRenderHandle.Invalid;
            }
            PrismRenderService.DestroyBatch(s_discardedHandles);
            s_discardedHandles.Clear();
        }

        public override void Release(Prism instance)
        {
            instance.OnReturnToPool -= Release;
            Release_(instance);
        }
    }
}