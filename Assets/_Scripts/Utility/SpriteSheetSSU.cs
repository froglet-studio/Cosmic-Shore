using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using CosmicShore.Utility;
namespace CosmicShore.Utility
{
    /// <summary>
    /// Attach this to sprite renderers or images with a sprite shaders ultimate material.
    /// Enable Sprite Sheet Fix and let this component update the Sprite Sheet Rect variable.
    /// </summary>
    public class SpriteSheetSSU : MonoBehaviour
    {
        [SerializeField] bool updateChanges = false;
        public bool UpdateChanges => updateChanges;

        SpriteRenderer spriteRenderer;
        Image image;
        Sprite lastSprite;

        static readonly int s_sheetRectId = Shader.PropertyToID("_SpriteSheetRect");
        static MaterialPropertyBlock s_mpb;

        void Awake()
        {
            //References:
            spriteRenderer = GetComponent<SpriteRenderer>();
            image = GetComponent<Image>();

            //Instantiate Image:
            if(image != null && GetComponent<InstancerSSU>() == null)
            {
                image.material = Instantiate<Material>(image.material);
            }

            //Update Rect:
            UpdateSpriteRect();

            //Disable if updateChanges is disabled.
            if(updateChanges == false)
            {
                enabled = false;
            }
        }

        void LateUpdate()
        {
            if((spriteRenderer != null && lastSprite != spriteRenderer.sprite) || (image != null && lastSprite != image.sprite))
            {
                UpdateSpriteRect();
            }
        }

        public void UpdateSpriteRect()
        {
            if (spriteRenderer != null)
            {
                lastSprite = spriteRenderer.sprite;
            }
            else if (image != null)
            {
                lastSprite = image.sprite;
            }

            if (lastSprite != null)
            {
                if (spriteRenderer != null)
                {
                    if(spriteRenderer.HasPropertyBlock())
                    {
                        // Shared scratch block: GetPropertyBlock overwrites it whole, so reuse is safe
                        // and a sprite-swapping renderer no longer allocates per swap (perf hunt 2026-12-01).
                        var mpb = s_mpb ??= new MaterialPropertyBlock();
                        spriteRenderer.GetPropertyBlock(mpb);
                        mpb.SetVector(s_sheetRectId, GetSheetVector(lastSprite));
                        spriteRenderer.SetPropertyBlock(mpb);
                    }
                    else
                    {
                        spriteRenderer.material.SetVector(s_sheetRectId, GetSheetVector(lastSprite));
                    }
                }
                else if (image != null)
                {
                    image.materialForRendering.SetVector(s_sheetRectId, GetSheetVector(lastSprite));
                }
            }
        }

        public static Vector4 GetSheetVector(Sprite sprite)
        {
            Rect rect = sprite.rect;
            Texture text = sprite.texture;
            float width = text.width;
            float height = text.height;
            Vector2 minVector = rect.min;
            Vector2 maxVector = rect.max;

            return new Vector4(minVector.x / width, minVector.y / height, maxVector.x / width, maxVector.y / height);
        }
    }
}
