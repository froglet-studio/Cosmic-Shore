using System.Collections.Generic;

namespace CosmicShore.Engine.UI
{
    /// <summary>
    /// Canvas hit-tester (original contract; REAL as of Arc D). Walks this canvas's
    /// subtree in hierarchy order — which IS draw order, later siblings on top — and
    /// reports every active, enabled, <see cref="Graphic.raycastTarget"/> graphic whose
    /// rect contains the screen point (Arc-A world corners are screen pixels for
    /// screen-space canvases). A nested Canvas owns its own subtree: the walk stops
    /// there, matching the original's per-canvas graphic registry.
    /// </summary>
    [RequireComponent(typeof(Canvas))]
    public class GraphicRaycaster : BaseRaycaster
    {
        public enum BlockingObjects { None = 0, TwoD = 1, ThreeD = 2, All = 3 }

        [SerializeField] bool m_IgnoreReversedGraphics = true;
        [SerializeField] BlockingObjects m_BlockingObjects = BlockingObjects.None;

        public bool ignoreReversedGraphics { get => m_IgnoreReversedGraphics; set => m_IgnoreReversedGraphics = value; }
        public BlockingObjects blockingObjects { get => m_BlockingObjects; set => m_BlockingObjects = value; }

        Camera eventData_camera;
        Canvas m_Canvas;
        Canvas canvas => m_Canvas ??= gameObject.GetComponent<Canvas>();

        public override int sortOrderPriority => canvas != null ? canvas.sortingOrder : 0;

        public override Camera eventCamera
            => canvas == null || canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : canvas.worldCamera;

        /// <summary>
        /// The raycaster of the outermost canvas this one is nested in (itself when that canvas has none).
        /// Unity compares hit depths across raycasters that share it.
        /// </summary>
        public override BaseRaycaster rootRaycaster
        {
            get
            {
                if (canvas == null) return this;
                var root = canvas.rootCanvas;
                if (ReferenceEquals(root, canvas) || root == null) return this;
                var onRoot = root.gameObject.GetComponent<GraphicRaycaster>();
                return onRoot != null ? onRoot : this;
            }
        }

        // The draw position of each nested canvas's first graphic within its root canvas, for one frame.
        // Unity's hit depth is the graphic's absolute depth in the ROOT canvas, so a modal in one nested
        // canvas covers a button in another that draws before it.
        static readonly Dictionary<Canvas, int> s_BaseDepth = new();
        static int s_BaseDepthFrame = -1;

        static int BaseDepth(Canvas nested)
        {
            if (s_BaseDepthFrame != Time.frameCount)
            {
                s_BaseDepth.Clear();
                s_BaseDepthFrame = Time.frameCount;
            }
            if (s_BaseDepth.TryGetValue(nested, out int known)) return known;

            var root = nested.rootCanvas;
            if (root == null || ReferenceEquals(root, nested)) return s_BaseDepth[nested] = 0;
            int count = 0;
            IndexCanvases(root.transform, ref count);
            return s_BaseDepth.TryGetValue(nested, out known) ? known : s_BaseDepth[nested] = 0;
        }

        static void IndexCanvases(Transform node, ref int count)
        {
            if (!node.gameObject.activeInHierarchy) return;
            var nestedCanvas = node.gameObject.GetComponent<Canvas>();
            if (nestedCanvas != null) s_BaseDepth[nestedCanvas] = count;
            count += CountOwnGraphics(node);
            for (int i = 0; i < node.childCount; i++)
                IndexCanvases(node.GetChild(i), ref count);
        }

        static int CountOwnGraphics(Transform node)
        {
            int n = 0;
            foreach (var graphic in node.gameObject.GetComponents<Graphic>())
                if (graphic.isActiveAndEnabled) n++;
            return n;
        }

        static int CountGraphics(Transform node)
        {
            if (!node.gameObject.activeInHierarchy) return 0;
            int n = CountOwnGraphics(node);
            for (int i = 0; i < node.childCount; i++)
                n += CountGraphics(node.GetChild(i));
            return n;
        }

        public override void Raycast(PointerEventData eventData, List<RaycastResult> resultAppendList)
        {
            if (canvas == null) return;

            int drawOrder = BaseDepth(canvas);
            eventData_camera = eventCamera;
            WalkGraphics(canvas.transform, eventData.position, resultAppendList, ref drawOrder, isRoot: true);
        }

        void WalkGraphics(Transform node, Vector2 screenPoint, List<RaycastResult> results, ref int drawOrder, bool isRoot)
        {
            if (!node.gameObject.activeInHierarchy) return;

            // A nested canvas owns its own graphics (and its own raycaster). Every subtree that is
            // skipped still advances the draw order, so depths stay absolute within the root canvas.
            if (!isRoot && node.gameObject.GetComponent<Canvas>() != null)
            {
                drawOrder += CountGraphics(node);
                return;
            }

            // Original rule: a CanvasGroup with blocksRaycasts=false makes its whole
            // subtree invisible to raycasts (the hidden-modal case — alpha 0 overlays
            // must not swallow clicks). ignoreParentGroups re-opt-in is not yet
            // consumed by any ported UI; add it when a consumer arrives.
            var group = node.gameObject.GetComponent<CanvasGroup>();
            if (group != null && group.isActiveAndEnabled && !group.blocksRaycasts)
            {
                drawOrder += CountGraphics(node);
                return;
            }

            // Original rule: every ICanvasRaycastFilter on the graphic or an ancestor (Mask,
            // RectMask2D, custom filters) must accept the point, so a scroll viewport clips
            // hits on everything scrolled out of it. Rejecting here prunes the subtree.
            foreach (var c in node.gameObject.GetComponents<Component>())
                if (c is ICanvasRaycastFilter filter && c is Behaviour { isActiveAndEnabled: true }
                    && !filter.IsRaycastLocationValid(screenPoint, eventData_camera))
                {
                    drawOrder += CountGraphics(node);
                    return;
                }

            foreach (var graphic in node.gameObject.GetComponents<Graphic>())
            {
                if (!graphic.isActiveAndEnabled) continue;
                int depth = drawOrder++;
                if (!graphic.raycastTarget) continue;
                if (node is not RectTransform rect) continue;
                if (!RectTransformUtility.RectangleContainsScreenPoint(rect, screenPoint)) continue;

                results.Add(new RaycastResult
                {
                    gameObject = node.gameObject,
                    module = this,
                    distance = 0f,
                    index = results.Count,
                    depth = depth,
                    sortingOrder = canvas.sortingOrder,
                    screenPosition = screenPoint,
                });
            }

            for (int i = 0; i < node.childCount; i++)
                WalkGraphics(node.GetChild(i), screenPoint, results, ref drawOrder, isRoot: false);
        }
    }
}
