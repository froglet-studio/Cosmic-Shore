using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // A giant whose crystals are taken leaves its body standing (Garrett, 2026-12-23: "Yes, bodies stay, stingers too").
    // Docs/ECOSYSTEM.md section 26.11.
    //
    // A joust takes one member's crystal. The rest of the body does not close ranks round it: the member's limb withers,
    // its prisms keep their station, and the giant swims on carrying its dead. When the last crystal is taken the whole
    // body is laid down where it is, every prism in its place and the stings still live, as a one-body creature's
    // skeleton is (section 26.2). A body that has to change shape first (a member shot to pieces, the ecology breaking it
    // apart) lays the dead it carries down there and then, and closes ranks with the living.
    //
    // On the stream this needs no word of its own: a jousted member is one the host's topology stops naming, in the
    // jousted style, with the layout unchanged, so a guest's copy carries it too, and lays it down when the layout
    // changes or names nobody.
    public partial class ShapeshifterColony
    {
        /// <summary>The stations whose crystal was taken: their members' prisms still ride the body.</summary>
        readonly List<Slot> _dead = new();

        /// <summary>Members the body carries whose crystal was taken.</summary>
        public int Carried => _dead.Count;

        /// <summary>True while the body carries this jousted member's prisms.</summary>
        public bool Carries(ShapeshifterMember member) => _dead.Exists(s => s.Member == member);

        /// <summary>A carried member lost its last prism: nothing of it is left to carry.</summary>
        public void ForgetCarried(ShapeshifterMember member) => _dead.RemoveAll(s => s.Member == member);

        /// <summary>The carried dead ride their stations with the living, at the size they died at.</summary>
        void PoseCarried(ShapeshifterLibrary.Colony colony)
        {
            _dead.RemoveAll(s => !s.Member);
            for (int i = 0; i < _dead.Count; i++)
            {
                Pose(colony, _dead[i], out Vector3 at, out Quaternion facing);
                _dead[i].Member.transform.SetPositionAndRotation(at, facing);
                _dead[i].Member.SyncBodyPrismsToIndex();
            }
        }

        /// <summary>Lay every carried member down where it is: its prisms become the cell's mass (a skeleton).</summary>
        void LayDownTheDead()
        {
            for (int i = 0; i < _dead.Count; i++)
                if (_dead[i].Member) _dead[i].Member.LayDown();
            _dead.Clear();
        }

        /// <summary>The colony goes and takes its dead with it, as it takes its living (a Kaiju that leaves its cell).</summary>
        void TakeTheDeadAlong()
        {
            for (int i = 0; i < _dead.Count; i++)
                if (_dead[i].Member) Destroy(_dead[i].Member.gameObject);
            _dead.Clear();
        }
    }
}
