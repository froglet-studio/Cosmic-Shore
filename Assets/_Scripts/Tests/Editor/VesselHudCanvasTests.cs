using System.IO;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The vessel HUD sits UNDER a canvas, never on it (Garrett, 2026-12-15: "grizzly has no icons and doesn't work on
    /// mobile"). The Grizzly's GrizzlyHUD was its own root Canvas, so the fleet code that assumes a HUD root inside a
    /// canvas skipped it: the ability lockup added no touch raycaster (every card and phone button under it was deaf),
    /// the safe area could not wrap it, and NormaliseHudRoot stretched the canvas itself.
    /// </summary>
    public class VesselHudCanvasTests
    {
        const string VesselFolder = "Assets/_Prefabs/Spacevessels";

        [Test]
        public void NoVesselHud_IsItselfACanvas()
        {
            foreach (var path in Directory.GetFiles(VesselFolder, "*.prefab"))
            {
                var hull = AssetDatabase.LoadAssetAtPath<GameObject>(path.Replace('\\', '/'));
                if (!hull) continue;
                foreach (var view in hull.GetComponentsInChildren<VesselHUDView>(true))
                    Assert.That(view.TryGetComponent<Canvas>(out _), Is.False,
                        $"{path}: {view.name} is itself a Canvas; put it under a ShipHUDContainer canvas like the fleet's");
            }
        }

        [Test]
        public void Grizzly_HudIsUnderShipHudContainer()
        {
            var hull = AssetDatabase.LoadAssetAtPath<GameObject>(VesselFolder + "/Grizzly.prefab");
            Assert.That(hull, Is.Not.Null);
            var view = hull.GetComponentInChildren<GrizzlyHUDView>(true);
            Assert.That(view, Is.Not.Null);
            Assert.That(view.transform.parent.name, Is.EqualTo("ShipHUDContainer"));
            foreach (var element in VesselHUDView.AbilityDisplayOrder)
                Assert.That(view.TryGetAbilityIcon(element, out var icon) && icon && icon.sprite, Is.True,
                    $"{element}: the card binds an icon with art");
        }

        [Test]
        public void Lockup_OnACanvasRoot_StillGetsARaycaster()
        {
            var go = new GameObject("HudRootThatIsACanvas", typeof(RectTransform), typeof(Canvas));
            try
            {
                go.AddComponent<AbilityLockupView>();
                Assert.That(go.GetComponent<GraphicRaycaster>(), Is.Not.Null,
                    "cards and phone buttons need a raycaster on the canvas they draw in");
            }
            finally
            {
                Object.DestroyImmediate(go);
            }
        }
    }
}
