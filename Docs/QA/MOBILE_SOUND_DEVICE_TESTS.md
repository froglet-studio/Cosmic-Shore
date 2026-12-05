# Mobile sound: device test list

**For:** Shombith (the mobile launch lane, `Docs/LAUNCH/READINESS.md` #10). **Written:** 2026-11-29.
**Run on:** one iPhone and one Android phone, from a development build of `bleeding-edge`. Run it twice: now, on
the Desktop-bank fallback (it answers "does sound play at all on a phone"), and again once Charles has built the
Mobile banks.

Mark each step **PASS** or **FAIL**, with the phone model and OS version at the top. A FAIL needs one line on what
you heard instead. Send the sheet back to a session (or paste it into the thread) and it files the failures.

| | iPhone | Android |
|---|---|---|
| Model / OS | | |
| Build (branch, commit, date) | | |
| Banks in the build (Desktop fallback or Mobile) | | |

What the code says should happen, so you know what a FAIL is:
- FMOD pauses every event and suspends its mixer when the app goes to the background, and resumes on return
  (`RuntimeManager.OnApplicationPause` on Android; the native audio-interruption callback on iOS, which also
  covers a phone call). None of our audio code pauses or mutes the master bus, so nothing of ours fights it.
- Unity's iOS audio session follows Player Settings: "Mute Other Audio Sources" is off and "Prepare iOS for
  Recording" is off, so the session is the Ambient category, which **obeys the silent switch** (all game sound,
  music included, goes quiet) and mixes with the player's own music.
- The volume sliders write to `GameSetting`, which saves on change and again when the app is paused.

## 1. Sound plays at all

| # | Step | Pass when | iPhone | Android |
|---|---|---|---|---|
| 1.1 | Fresh install, launch, wait on the main menu. | You hear the menu music within 10 s of the menu appearing. | | |
| 1.2 | Tap through three menu screens and back. | Every tap and back press has its UI click. | | |
| 1.3 | Start any arcade game (Skim Race is the shortest) and fly 30 s. | You hear the engine bed from the first second of flight. | | |

## 2. Boost loop

| # | Step | Pass when | iPhone | Android |
|---|---|---|---|---|
| 2.1 | Hold boost for 3 s, release. | The boost sound starts on press, holds while held, stops within half a second of release. | | |
| 2.2 | Do it ten times quickly. | It never sticks on after release, and never goes silent for the rest of the match. | | |

## 3. Abilities and UI

| # | Step | Pass when | iPhone | Android |
|---|---|---|---|---|
| 3.1 | Fly a Squirrel and use each of its abilities once. | Each ability makes a sound when used (a placeholder sound counts as a pass). | | |
| 3.2 | Fly the Thresher, squeeze and release each trigger. | Squeeze plays the morning-star trigger sound; release plays the release sound on both triggers. | | |
| 3.3 | Collect a crystal, skim a prism, hit a wall. | Each makes its sound. | | |
| 3.4 | Finish the match. | The end-of-match reward sound plays, and the scoreboard buttons click. | | |

## 4. Music

| # | Step | Pass when | iPhone | Android |
|---|---|---|---|---|
| 4.1 | Leave the menu open for 4 minutes. | One track ends and another starts, with no gap longer than 5 s. | | |
| 4.2 | Start a match from the menu. | Music carries on or changes; it does not stop dead and stay silent. | | |

## 5. Volume sliders save

| # | Step | Pass when | iPhone | Android |
|---|---|---|---|---|
| 5.1 | Settings: music to 0, effects to about 30 %. | Music goes silent at once, effects get quieter at once. | | |
| 5.2 | Force-quit the app (swipe it away) and relaunch. | Both sliders are where you left them, and the game sounds like it. | | |
| 5.3 | Put both back to full, force-quit, relaunch. | Full volume again. | | |

## 6. iOS silent switch (iPhone only)

| # | Step | Pass when | iPhone |
|---|---|---|---|
| 6.1 | In a match, flip the ring/silent switch to silent. | All game sound goes quiet (Ambient session). If the game keeps playing through silent, that is a FAIL to report: something switched the audio session category. | |
| 6.2 | Flip it back. | Sound returns without restarting the match. | |
| 6.3 | Play your own music (Music or Spotify), then open the game. | Your music keeps playing under the game sound (Ambient mixes). Note whether you want that or not. | |
| 6.4 | Open the faction chat once, then repeat 6.1. | Same result as 6.1. Vivox signs in for the text chat; if the silent switch stops working after it, Vivox changed the audio session. | |

## 7. A phone call mid-match

| # | Step | Pass when | iPhone | Android |
|---|---|---|---|---|
| 7.1 | In a match, have someone call you. Let it ring 5 s. | Game sound stops while it rings. | | |
| 7.2 | Answer, talk 10 s, hang up, return to the game. | Game sound comes back by itself within 2 s, with the engine and music both playing. | | |
| 7.3 | Repeat, but decline the call. | Same as 7.2. | | |

## 8. Background and resume

| # | Step | Pass when | iPhone | Android |
|---|---|---|---|---|
| 8.1 | In a match, go to the home screen for 10 s, come back. | Sound comes back by itself; nothing is stuck on (no boost loop droning). | | |
| 8.2 | Go to the home screen for 5 minutes, come back. | Same as 8.1 (the OS may have reloaded the game; note it if so). | | |
| 8.3 | Lock the screen during a match, unlock. | Sound comes back; no sound plays while it is locked. | | |
| 8.4 | Pull down the notification shade / Control Centre, then close it. | Sound does not drop out, or comes straight back. | | |

## 9. Bluetooth headphones

| # | Step | Pass when | iPhone | Android |
|---|---|---|---|---|
| 9.1 | Connect Bluetooth headphones, start a match. | All sound comes through the headphones, none from the phone speaker. | | |
| 9.2 | Tap boost repeatedly. | The delay between the tap and the sound is under about a quarter of a second, and steady. Write down roughly how long it feels. | | |
| 9.3 | Disconnect the headphones mid-match. | Sound moves to the speaker within 2 s (or pauses, which is also a pass), and never goes silent for the rest of the match. | | |
| 9.4 | Reconnect them. | Sound moves back to the headphones. | | |

## 10. Low-end Android memory

Use the oldest or cheapest Android phone you have (ideally 3 GB of RAM or less).

| # | Step | Pass when | Android |
|---|---|---|---|
| 10.1 | Fresh launch to the main menu. Time it. | The menu appears; write down the time from tapping the icon. | |
| 10.2 | Play three matches back to back without leaving the app. | No crash, no silent match, no sound cutting out. | |
| 10.3 | During match 3, open the developer overlay (`diag`) or Android Studio's profiler and note the app's memory. | Write down the number. Above 1.5 GB on a 3 GB phone is a FAIL to report. | |
| 10.4 | Background the game, open the camera and take a photo, return. | The game resumes with sound; if it restarted instead, note it (the OS killed it for memory). | |

## Sending the results

Paste the filled tables back into the thread. A session turns each FAIL into a task and, for anything that is the
banks or an event, a line in `Docs/AudioSystem/CHARLES_TASKS.md`.
