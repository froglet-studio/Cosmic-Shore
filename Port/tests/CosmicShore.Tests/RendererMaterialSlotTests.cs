using CosmicShore.Engine;

namespace CosmicShore.Tests;

// Unity copies a renderer's material array both ways. Sharing it let the Dolphin's pickup effect, which copies a crystal's
// materials and then swaps in see-through ones, leave the crystal itself see-through and neon.
public class RendererMaterialSlotTests
{
    static MeshRenderer NewRenderer(params Material[] slots)
    {
        var r = new GameObject("slots").AddComponent<MeshRenderer>();
        r.sharedMaterials = slots;
        return r;
    }

    static Material NewMaterial(string name) => new(Shader.Find("Universal Render Pipeline/Unlit")) { name = name };

    [Fact]
    public void ACopiedSlotArray_BelongsToTheCopyAlone()
    {
        using var loop = new GameLoop();
        Material solid = NewMaterial("solid"), seeThrough = NewMaterial("see-through");
        var crystal = NewRenderer(solid);
        var effect = NewRenderer();
        effect.sharedMaterials = crystal.sharedMaterials;

        var slots = effect.sharedMaterials;
        slots[0] = seeThrough;
        Assert.Same(solid, effect.sharedMaterial);   // not set back yet
        effect.sharedMaterials = slots;

        Assert.Same(seeThrough, effect.sharedMaterial);
        Assert.Same(solid, crystal.sharedMaterial);
    }

    [Fact]
    public void SettingOneMaterial_LeavesTheArrayItCameFromAlone()
    {
        using var loop = new GameLoop();
        Material a = NewMaterial("a"), b = NewMaterial("b");
        var given = new[] { a, a };
        Renderer first = NewRenderer(given), second = NewRenderer(given);
        first.sharedMaterial = b;

        Assert.Same(a, given[0]);
        Assert.Same(a, second.sharedMaterial);
        Assert.Equal(2, first.MaterialSlots.Length);
        Assert.Same(b, first.MaterialSlots[0]);
        Assert.Same(a, first.MaterialSlots[1]);
    }

    [Fact]
    public void ANullArray_ClearsTheSlots()
    {
        using var loop = new GameLoop();
        var r = NewRenderer(NewMaterial("a"));
        r.sharedMaterials = null;
        Assert.Empty(r.sharedMaterials);
        Assert.Null(r.sharedMaterial);
    }
}
