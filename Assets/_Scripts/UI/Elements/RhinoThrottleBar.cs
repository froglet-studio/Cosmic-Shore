using CosmicShore.Gameplay;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Rhino's THROTTLE BAR (rw-rhino-ubcxqh, <c>R_VesselActions/RHINO_REWORK.md</c> section 2): a vertical bar on the
    /// right-hand side of the HUD, below the toasts. A <b>marker</b> shows the set throttle and a <b>fill</b> the actual speed,
    /// so the pilot sees the freight train catching up. With a cursor or a finger it is also the input: a tap or a drag
    /// sets the throttle's target (<see cref="RhinoVesselTransformer.SetThrottleTarget"/>), and the throttle moves there
    /// at its own rate. On a pad it only shows.
    ///
    /// <para>Built at run time by <see cref="RhinoHUDController"/> (no prefab change to the shared HUD). It authors no
    /// colour: the ground is the identity black and the marker the identity white (each with an alpha), and the fill
    /// wears the pilot's domain signal colour from the worn colour set (LOCKED colour rule). It shows no words.</para>
    /// </summary>
    public sealed class RhinoThrottleBar : MonoBehaviour, IPointerDownHandler, IDragHandler
    {
        Image _ground;
        Image _fill;
        RectTransform _marker;
        RhinoVesselTransformer _rhino;
        float _shownTarget = -1f;
        float _shownSpeed = -1f;

        /// <summary>Build the bar under <paramref name="parent"/>, anchored to its right edge.</summary>
        public static RhinoThrottleBar Create(RectTransform parent, Vector2 size, Vector2 offset, float groundAlpha,
            float markerHeight)
        {
            var go = new GameObject("RhinoThrottleBar", typeof(RectTransform));
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            rt.anchorMin = rt.anchorMax = new Vector2(1f, 0.5f);
            rt.pivot = new Vector2(1f, 0.5f);
            rt.sizeDelta = size;
            rt.anchoredPosition = offset;

            var bar = go.AddComponent<RhinoThrottleBar>();
            bar._ground = go.AddComponent<Image>();
            var ground = Color.black;
            ground.a = groundAlpha;
            bar._ground.color = ground;
            bar._ground.raycastTarget = true;

            var fillGo = new GameObject("Speed", typeof(RectTransform));
            var fillRt = (RectTransform)fillGo.transform;
            fillRt.SetParent(rt, false);
            fillRt.anchorMin = Vector2.zero;
            fillRt.anchorMax = Vector2.one;
            fillRt.offsetMin = fillRt.offsetMax = Vector2.zero;
            bar._fill = fillGo.AddComponent<Image>();
            bar._fill.raycastTarget = false;
            bar._fill.type = Image.Type.Filled;
            bar._fill.fillMethod = Image.FillMethod.Vertical;
            bar._fill.fillOrigin = (int)Image.OriginVertical.Bottom;
            bar._fill.fillAmount = 0f;

            var markerGo = new GameObject("Throttle", typeof(RectTransform));
            bar._marker = (RectTransform)markerGo.transform;
            bar._marker.SetParent(rt, false);
            bar._marker.anchorMin = new Vector2(0f, 0f);
            bar._marker.anchorMax = new Vector2(1f, 0f);
            bar._marker.pivot = new Vector2(0.5f, 0.5f);
            bar._marker.sizeDelta = new Vector2(markerHeight, markerHeight);
            var marker = markerGo.AddComponent<Image>();
            marker.raycastTarget = false;
            marker.color = Color.white;
            return bar;
        }

        /// <summary>Point the bar at a Rhino (null hides it).</summary>
        public void Bind(RhinoVesselTransformer rhino)
        {
            _rhino = rhino;
            _shownTarget = _shownSpeed = -1f;
            gameObject.SetActive(rhino);
        }

        /// <summary>Push the live values; change-detected, so a steady bar costs two compares.</summary>
        public void Push(Color domain)
        {
            if (!_rhino) return;
            float target = _rhino.ThrottleTarget01;
            if (!Mathf.Approximately(target, _shownTarget))
            {
                _shownTarget = target;
                var rt = (RectTransform)transform;
                _marker.anchoredPosition = new Vector2(0f, target * rt.rect.height);
            }
            float speed = _rhino.Speed01;
            if (!Mathf.Approximately(speed, _shownSpeed))
            {
                _shownSpeed = speed;
                _fill.fillAmount = speed;
            }
            if (_fill.color != domain) _fill.color = domain;
        }

        public void OnPointerDown(PointerEventData eventData) => SetFrom(eventData);
        public void OnDrag(PointerEventData eventData) => SetFrom(eventData);

        void SetFrom(PointerEventData eventData)
        {
            if (!_rhino) return;
            var rt = (RectTransform)transform;
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(rt, eventData.position, eventData.pressEventCamera,
                    out var local))
                return;
            _rhino.SetThrottleTarget(RhinoThrottleBarMath.TargetAt(local.y, rt.rect.yMin, rt.rect.height));
        }
    }

    /// <summary>The bar's one rule, pure so <c>RhinoThrottleTests</c> can hold it.</summary>
    public static class RhinoThrottleBarMath
    {
        /// <summary>The throttle a press at local height <paramref name="y"/> asks for: 0 at the bar's foot, 1 at its top.</summary>
        public static float TargetAt(float y, float yMin, float height) =>
            height > 0f ? Mathf.Clamp01((y - yMin) / height) : 0f;
    }
}
