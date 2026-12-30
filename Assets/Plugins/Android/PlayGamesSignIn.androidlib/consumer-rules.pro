# The game calls the bridge by name from C# (PlayGamesPlatform.cs), and the bridge calls the C# callback by name.
# Nothing in Java names either, so without these a release build's code shrinker (Player Settings > Minify >
# Release is on) removes the bridge and Play Games sign-in quietly never happens.
-keep class com.froglet.cosmicshore.playgames.PlayGamesSignInBridge { *; }
-keep interface com.froglet.cosmicshore.playgames.PlayGamesSignInBridge$Callback { *; }
