# Access codes: who can start a release build from `development`

Decided by Shombith, 2026-12-22: every release PC build that goes out from `development` asks for a code before the
game starts. Each new player gets their own code, from Shombith or from the website store with the game. The Froglet team
uses one shared password, behind a key combination.

## What a player sees

1. The game signs in and asks for a pilot name, as before. Then **Enter your code** holds the way to the menu.
2. A good code is remembered on that device. Every start asks the server about it again, so a refunded or switched-off
   code stops opening the game.
3. If the server does not answer, a remembered code keeps working for 14 days since its last good check. A first code
   always needs the internet.
4. The game knows what a bought code carries (`AccessCodes.TokensOnCodes`, `LifetimeOnCodes`), so a screen can show it.
   The numbers are the server's last answer and leave with a refunded code. They are not in the player's wallet.

**The team:** on that screen press **Ctrl + Shift + F** (gamepad: both bumpers + Y; touch: hold the title for 3 seconds)
and type the team password. The combination is public, like this repository. The password is made and replaced on the
store's private page and checked by the server, so it is not in the game or in this repository.

## Turning it on

1. Set up the store's Worker (landing-page repo, `tools/store/README.md`).
2. Put its `https://` address in `Assets/Resources/AccessCodeConfig.asset`, **Server Url**.

**While that address is empty, no build asks for a code**, and a build that should have asked says so in the build log.

## Which builds ask

`AccessCodeRule` decides when the player is built, and the build stamp carries the answer (`accessCode`;
`build_manifest.txt` shows it for Windows builds).

| Build | Asks |
|---|---|
| PC release build of `development`, a `build/*` branch or a `testbuild/*` tag | yes |
| PC release build that cannot tell where it came from (no git, no ref given) | yes |
| PC release build of any other branch or tag (`master`, `bleeding-edge`, `v*`) | no |
| iOS and Android builds, Unity development builds, the Editor, the browser Toybox | never |

`-accessCode on|off` or `CS_ACCESS_CODE=on|off` overrides the first three rows. On a build server that checks out a bare
commit, every branch and tag on that commit counts, so set `CS_ACCESS_CODE=off` on the target that builds `master`.

**Phones never ask** (Shombith, 2026-12-22), even with the override: phone testers come in through TestFlight or the Play
test group, and the app stores restrict codes for things sold elsewhere.

## The server call

`POST {Server Url}/redeem` with `{"code", "player"}`, where `player` is the Unity player id.

| Answer | The game |
|---|---|
| 200 `{"ok":true,"kind","item","tokens","lifetime"}` | opens, and remembers `tokens` / `lifetime` for display |
| 403 with `reason` `unknown`, `used` or `off` | refuses, in the config's words |
| anything else, or nothing | treats the server as unreachable; never a refusal |

A buyer or guest code works for 3 player ids, because a reinstall can make a new one. That is why the game never writes
its tokens or lifetime access to the wallet (`EpisodeTokenService`): each of the three could keep a full copy.

**Not built, and needed before the first episode opens:** the store server holds one balance per code, shared by its
player ids, and takes tokens off when an episode is opened.

## Limits

It is a door, not a vault. The source is public and the check runs on the player's computer, so someone who builds or
patches the game themselves can walk round it.

## Where it lives

- `System/Access/AccessCodes.cs` (the check, and what the codes carry), `AccessCodeRecord.cs` (the saved codes, one spelling per code)
- `UI/Privacy/AccessCodeOverlay.cs` (the screen; `ShowRedeem()` opens it from the menu, offered while `AccessCodes.CanRedeem`)
- `AuthenticationSceneController.NavigateToMainMenu` (the one place the start is held)
- `Editor/Build/AccessCodeRule.cs`, `Tests/Editor/AccessCodeTests.cs`
