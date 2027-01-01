using CosmicShore.Gameplay;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Hangar, the Port and the Codex are screens, not modal windows, and their veil hides the world the same way:
    /// the current screen's backing is held with <see cref="HiddenWorldCrop"/> while the player is on it. Home has none.
    /// </summary>
    public partial class ScreenSwitcher
    {
        readonly WindowCoverSearch _screenCover = new();
        int _coverScreen = -1;

        private void LateUpdate()
        {
            if (_coverScreen != currentScreen)
            {
                _coverScreen = currentScreen;
                _screenCover.Drop();
                _screenCover.Begin();
            }
            _screenCover.Tick(GetScreenRootRT(currentScreen));
        }
    }
}
