namespace CosmicShore.UI
{
    /// <summary>The way into the Hangar from elsewhere in the menu, on one vessel.</summary>
    public partial class ScreenSwitcher
    {
        /// <summary>
        /// Opens the Hangar on <paramref name="vessel"/> from anywhere in the menu: the windows over the screens close (as
        /// LT / RT's slide does) and the Hangar slides in with the vessel selected, its price and spend-crystals button in
        /// the detail. The Voyage window's Vessels page calls it for a vessel not in your hangar yet. False when the Hangar
        /// is not in this build or is closed.
        /// </summary>
        public bool OpenHangarOn(SO_Vessel vessel)
        {
            if (!vessel || !HangarMenu || IsScreenDisabled(MenuScreens.HANGAR)) return false;
            HangarMenu.Preselect(vessel);
            CloseAllModals();
            NavigateTo(MenuScreens.HANGAR);
            return true;
        }
    }
}
