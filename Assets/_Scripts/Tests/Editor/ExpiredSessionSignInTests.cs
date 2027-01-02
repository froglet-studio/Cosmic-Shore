using System;
using System.Collections.Generic;
using System.Reflection;
using System.Threading.Tasks;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// After the sign-in expires the game signs in again by itself, in the main menu only (bug hunt 2026-12-27).
    ///
    /// The SDK's expiry itself cannot be planted here: it needs initialized Unity Services and a live session whose
    /// token ran out. These tests hold the decisions around it: what counts as a live session, when the sign-in
    /// runs and when it is held, that a sign-out is never undone, and that the facade tells an expiry from a
    /// sign-out. SOAP events do not raise outside Play mode, so the handlers are called directly.
    /// </summary>
    public class ExpiredSessionSignInTests
    {
        readonly List<UnityEngine.Object> _made = new();
        ApplicationStateDataVariable _appState;
        int _signInCalls;
        bool? _signInAnswer;
        bool _multiplayerMode;

        T Track<T>(T o) where T : UnityEngine.Object { _made.Add(o); return o; }

        [SetUp]
        public void SetUp()
        {
            AuthenticationServiceFacade.ResetShared();
            _appState = Track(ScriptableObject.CreateInstance<ApplicationStateDataVariable>());
            _appState.Value = new ApplicationStateData
            {
                OnStateChanged = Track(ScriptableObject.CreateInstance<ScriptableEventApplicationState>()),
            };
            _signInCalls = 0;
            _signInAnswer = true;
            _multiplayerMode = false;
        }

        [TearDown]
        public void TearDown()
        {
            AuthenticationServiceFacade.ResetShared();
            foreach (var o in _made)
                if (o) UnityEngine.Object.DestroyImmediate(o);
            _made.Clear();
        }

        ExpiredSessionSignIn Make() => new(SignInAgain, _appState, () => _multiplayerMode, false);

        Task<bool?> SignInAgain()
        {
            _signInCalls++;
            return Task.FromResult(_signInAnswer);
        }

        void EnterState(ExpiredSessionSignIn sut, ApplicationState state)
        {
            _appState.Value.State = state;
            sut.HandleStateChanged(state);
        }

        [Test]
        public void AnExpiredSdkSession_IsNotALiveSession()
        {
            // The SDK keeps answering IsSignedIn == true after its session expired.
            Assert.IsTrue(AuthenticationServiceFacade.HasLiveSession(sdkSignedIn: true, sdkExpired: false));
            Assert.IsFalse(AuthenticationServiceFacade.HasLiveSession(sdkSignedIn: true, sdkExpired: true));
            Assert.IsFalse(AuthenticationServiceFacade.HasLiveSession(sdkSignedIn: false, sdkExpired: false));
        }

        [Test]
        public void OnlyTheMainMenu_IsSafeToSignInAgainIn()
        {
            foreach (ApplicationState state in Enum.GetValues(typeof(ApplicationState)))
            {
                Assert.AreEqual(state == ApplicationState.MainMenu,
                    ExpiredSessionSignIn.SafeToSignIn(state, multiplayerMode: false), state.ToString());
                Assert.IsFalse(ExpiredSessionSignIn.SafeToSignIn(state, multiplayerMode: true), state.ToString());
            }
        }

        [Test]
        public void InTheMenuWithMultiplayerModeStillSet_ItIsHeld()
        {
            // A plain return to the menu after a multiplayer match leaves GameDataSO.IsMultiplayerMode set, and a
            // sign-in then re-runs the multiplayer setup from the menu.
            var sut = Make();
            _appState.Value.State = ApplicationState.MainMenu;
            _multiplayerMode = true;

            sut.HandleSessionEnded(expired: true);
            Assert.AreEqual(0, _signInCalls);
            Assert.IsTrue(sut.Pending);

            _multiplayerMode = false;
            EnterState(sut, ApplicationState.LoadingGame);
            EnterState(sut, ApplicationState.MainMenu);
            Assert.AreEqual(1, _signInCalls);
        }

        [Test]
        public void ExpiryInTheMainMenu_SignsInAgainOnce()
        {
            var sut = Make();
            _appState.Value.State = ApplicationState.MainMenu;

            sut.HandleSessionEnded(expired: true);

            Assert.AreEqual(1, _signInCalls);
            Assert.IsFalse(sut.Pending);

            // Signed in again: later state changes do nothing.
            EnterState(sut, ApplicationState.LoadingGame);
            EnterState(sut, ApplicationState.MainMenu);
            Assert.AreEqual(1, _signInCalls);
        }

        [Test]
        public void ExpiryDuringAMatch_IsHeldUntilTheMainMenu()
        {
            var sut = Make();
            _appState.Value.State = ApplicationState.InGame;

            sut.HandleSessionEnded(expired: true);
            Assert.AreEqual(0, _signInCalls, "a sign-in during a match re-runs the multiplayer setup");
            Assert.IsTrue(sut.Pending);

            EnterState(sut, ApplicationState.Paused);
            EnterState(sut, ApplicationState.InGame);
            EnterState(sut, ApplicationState.GameOver);
            Assert.AreEqual(0, _signInCalls, "the end screen is still the game scene");

            EnterState(sut, ApplicationState.MainMenu);
            Assert.AreEqual(1, _signInCalls);
            Assert.IsFalse(sut.Pending);
        }

        [Test]
        public void ASignOut_IsNeverUndone()
        {
            var sut = Make();
            _appState.Value.State = ApplicationState.MainMenu;

            sut.HandleSessionEnded(expired: false);
            Assert.AreEqual(0, _signInCalls);
            Assert.IsFalse(sut.Pending);

            // An expiry held during a match, then the player signs out: nothing signs them back in.
            _appState.Value.State = ApplicationState.InGame;
            sut.HandleSessionEnded(expired: true);
            sut.HandleSessionEnded(expired: false);
            EnterState(sut, ApplicationState.MainMenu);
            Assert.AreEqual(0, _signInCalls);
        }

        [Test]
        public void AFailedTry_IsTriedAgainAtTheNextReturnToTheMainMenu()
        {
            var sut = Make();
            _appState.Value.State = ApplicationState.MainMenu;
            _signInAnswer = false;

            sut.HandleSessionEnded(expired: true);
            Assert.AreEqual(1, _signInCalls);
            Assert.IsTrue(sut.Pending);

            _signInAnswer = true;
            EnterState(sut, ApplicationState.Disconnected);
            Assert.AreEqual(1, _signInCalls);
            EnterState(sut, ApplicationState.MainMenu);
            Assert.AreEqual(2, _signInCalls);
            Assert.IsFalse(sut.Pending);
        }

        [Test]
        public void WithNoSavedSession_ThereIsNothingToTryAgain()
        {
            var sut = Make();
            _appState.Value.State = ApplicationState.MainMenu;
            _signInAnswer = null;

            sut.HandleSessionEnded(expired: true);
            Assert.AreEqual(1, _signInCalls);
            Assert.IsFalse(sut.Pending);

            EnterState(sut, ApplicationState.LoadingGame);
            EnterState(sut, ApplicationState.MainMenu);
            Assert.AreEqual(1, _signInCalls);
        }

        [Test]
        public void WhileOneSignInIsInFlight_ASecondIsNotStarted()
        {
            var inFlight = new TaskCompletionSource<bool?>();
            int calls = 0;
            var sut = new ExpiredSessionSignIn(() => { calls++; return inFlight.Task; }, _appState, () => false, false);
            _appState.Value.State = ApplicationState.MainMenu;

            sut.HandleSessionEnded(expired: true);
            sut.HandleStateChanged(ApplicationState.MainMenu);
            sut.HandleSessionEnded(expired: true);

            Assert.AreEqual(1, calls);
        }

        [Test]
        public void TheFacade_TellsAnExpiryFromASignOut()
        {
            var variable = Track(ScriptableObject.CreateInstance<AuthenticationDataVariable>());
            variable.Value = new AuthenticationData();
            var facade = new AuthenticationServiceFacade(variable, false);

            var heard = new List<bool>();
            facade.SessionEnded += heard.Add;

            var onSignedOut = typeof(AuthenticationServiceFacade).GetMethod(
                "OnSignedOut", BindingFlags.NonPublic | BindingFlags.Instance, null,
                new[] { typeof(string), typeof(bool) }, null);
            Assert.IsNotNull(onSignedOut, "AuthenticationServiceFacade.OnSignedOut(string, bool)");

            variable.Value.IsSignedIn = true;
            onSignedOut.Invoke(facade, new object[] { "expired", true });
            onSignedOut.Invoke(facade, new object[] { "signed out", false });

            CollectionAssert.AreEqual(new[] { true, false }, heard);
            Assert.IsFalse(variable.Value.IsSignedIn);
            Assert.AreEqual(AuthenticationData.AuthState.Ready, variable.Value.State);
        }

        [Test]
        public void TheNewestInstance_ListensAlone()
        {
            // AppManager's bindings are installed into two containers, so two of these are built at boot.
            var variable = Track(ScriptableObject.CreateInstance<AuthenticationDataVariable>());
            variable.Value = new AuthenticationData();
            var facade = new AuthenticationServiceFacade(variable, false);

            var gameData = Track(ScriptableObject.CreateInstance<GameDataSO>());
            _ = new ExpiredSessionSignIn(facade, _appState, gameData, false);
            _ = new ExpiredSessionSignIn(facade, _appState, gameData, false);

            var handlers = (Delegate)typeof(AuthenticationServiceFacade)
                .GetField("SessionEnded", BindingFlags.NonPublic | BindingFlags.Instance)!
                .GetValue(facade);
            Assert.AreEqual(1, handlers.GetInvocationList().Length);
        }
    }
}
