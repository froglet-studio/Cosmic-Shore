# The game calls the bridge by name from C# (GoogleAndroidSignIn.cs), and the bridge calls the C# callback by
# name, so a release build's code shrinker (Player Settings > Minify > Release is on) must not rename or drop them.
-keep class com.froglet.cosmicshore.googlesignin.GoogleSignInBridge { *; }
-keep interface com.froglet.cosmicshore.googlesignin.GoogleSignInBridge$Callback { *; }
