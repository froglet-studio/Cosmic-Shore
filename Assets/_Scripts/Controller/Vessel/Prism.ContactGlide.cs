using UnityEngine;

namespace CosmicShore.Gameplay
{
    public partial class Prism
    {
        // The CONTACT GLIDE (Docs/ECOSYSTEM.md 37.18): while a point-to-point flight stamp carries a prism's
        // picture to a transform that is already at its destination, the box a VESSEL touches goes with the
        // picture. Garrett, 2026-12-13: "the moving prisms can use the cheat of their collider being at their
        // final location for projectiles and fauna. but vessels should still collide with the moving prisms."
        //
        // So the transform and the spatial index stay final (projectiles sweep the index, fauna read it), and
        // only the two surfaces vessels touch follow the picture: the PhysX BoxCollider's centre (the hull and
        // skimmer triggers) and the shell view's centre (the shielded-contact tier). Driven by
        // PrismContactGlide; nothing here is read or written by a prism that is not gliding.

        Vector3 _authoredColliderCenter;
        Vector3 _contactGlideTravel;
        Vector3 _contactGlideOffset;
        float _contactGlideStart;
        float _contactGlideDuration;
        internal bool ContactGlideListed;

        /// <summary>World offset from the transform to where the picture is now; zero unless gliding. The
        /// shell view adds it to the shell's centre.</summary>
        internal Vector3 ContactGlideOffset => _contactGlideOffset;

        internal bool IsContactGliding => _contactGlideDuration > 0f;

        /// <summary>The collider's authored centre, whatever a glide has done to the live one.</summary>
        internal Vector3 AuthoredColliderCenter =>
            _authoredColliderSizeCached ? _authoredColliderCenter : blockCollider ? blockCollider.center : Vector3.zero;

        void CacheAuthoredColliderCenter()
        {
            if (blockCollider) _authoredColliderCenter = blockCollider.center;
        }

        /// <summary>Starts a contact glide that matches a flight stamp just written with the same start, length
        /// and travel: the picture starts at transform - <paramref name="travelled"/> and eases out to the
        /// transform over <paramref name="duration"/>.</summary>
        internal void BeginContactGlide(Vector3 travelled, float startTime, float duration)
        {
            if (!blockCollider || !_authoredColliderSizeCached) return;
            if (duration <= 1e-3f || travelled.sqrMagnitude < 1e-4f) return;
            _contactGlideTravel = travelled;
            _contactGlideStart = startTime;
            _contactGlideDuration = duration;
            PrismContactGlide.Add(this);
            StepContactGlide(startTime);
        }

        /// <summary>Poses the vessel surfaces for this clock. False once the glide is over (and the surfaces are
        /// home), or when it can no longer be honest: the prism was destroyed, carried or handed to a new life.</summary>
        internal bool StepContactGlide(float now)
        {
            if (_contactGlideDuration <= 0f) return false;
            if (destroyed || _carried || !blockCollider)
            {
                EndContactGlide();
                return false;
            }

            float t = now - _contactGlideStart;
            if (t >= _contactGlideDuration)
            {
                EndContactGlide();
                return false;
            }

            Vector3 offset = PrismContactGlide.OffsetAt(_contactGlideTravel, t, _contactGlideDuration);
            Vector3 local = transform.InverseTransformVector(offset);
            // A prism still forming sits at scale zero, and its inverse is not a number: leave it at home.
            if (!(local.sqrMagnitude < 1e12f))
                return true;

            _contactGlideOffset = offset;
            blockCollider.center = _authoredColliderCenter + local;
            RefreshShellPose();
            return true;
        }

        /// <summary>Puts the vessel surfaces back on the transform. Safe to call on a prism that is not gliding.</summary>
        internal void EndContactGlide()
        {
            bool wasOff = _contactGlideOffset != Vector3.zero;
            _contactGlideDuration = 0f;
            _contactGlideOffset = Vector3.zero;
            _contactGlideTravel = Vector3.zero;
            if (blockCollider && _authoredColliderSizeCached) blockCollider.center = _authoredColliderCenter;
            if (wasOff) RefreshShellPose();
        }

        void RefreshShellPose()
        {
            if (SpatialIndexId < 0) return;
            PrismSpatialIndex.Instance?.UpdateShellTransform(SpatialIndexId);
        }
    }
}
