using System.Collections.Generic;

namespace CosmicShore.Engine.UI
{
    /// <summary>
    /// Base of every raycaster the event system queries (original contract). Enabled
    /// instances self-register (the original's RaycasterManager);
    /// <see cref="EventSystem.RaycastAll"/> walks the registry. Registration order is
    /// creation order — deterministic, same convention as the trigger pass.
    /// </summary>
    public abstract class BaseRaycaster : UIBehaviour
    {
        static readonly List<BaseRaycaster> s_Raycasters = new();

        internal static IReadOnlyList<BaseRaycaster> ActiveRaycasters => s_Raycasters;

        /// <summary>Fresh-world reset — a new GameLoop clears registrations the old
        /// world never got to unregister (loop disposal skips OnDisable).</summary>
        internal static void ResetRegistry() => s_Raycasters.Clear();

        /// <summary>Appends every hit under <paramref name="eventData"/>.position.</summary>
        public abstract void Raycast(PointerEventData eventData, List<RaycastResult> resultAppendList);

        /// <summary>Canvas sortingOrder tier for cross-raycaster result ordering.</summary>
        public virtual int sortOrderPriority => 0;

        /// <summary>The camera hits are resolved through (null for screen-space overlay).</summary>
        public virtual Camera eventCamera => null;

        /// <summary>The raycaster hit depths are compared within (Unity's rootRaycaster).</summary>
        public virtual BaseRaycaster rootRaycaster => this;

        protected override void OnEnable()
        {
            if (!s_Raycasters.Contains(this)) s_Raycasters.Add(this);
        }

        protected override void OnDisable() => s_Raycasters.Remove(this);
    }
}
