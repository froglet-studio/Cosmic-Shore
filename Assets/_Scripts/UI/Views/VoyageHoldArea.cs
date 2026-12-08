using UnityEngine;
using UnityEngine.EventSystems;

namespace CosmicShore.UI
{
    /// <summary>
    /// A press that is held, not tapped: down while a finger (or the mouse) is on it, up when it lifts or slides off. The Ark
    /// Race's hold prompt reads it the way a held key is read (<see cref="VoyageRaceHud"/>).
    /// </summary>
    public sealed class VoyageHoldArea : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        public bool Held { get; private set; }
        public void OnPointerDown(PointerEventData e) => Held = true;
        public void OnPointerUp(PointerEventData e) => Held = false;
        public void OnPointerExit(PointerEventData e) => Held = false;
        void OnDisable() => Held = false;
    }
}
