package com.froglet.cosmicshore.playgames;

import android.app.Activity;

import com.google.android.gms.games.GamesSignInClient;
import com.google.android.gms.games.PlayGames;
import com.google.android.gms.games.PlayGamesSdk;

/**
 * Gets a Play Games server auth code for UGS sign-in (fair play, Threat Board T1). Called from
 * Assets/_Scripts/System/PlatformSignIn/PlayGamesPlatform.cs. Never shows a sign-in screen: it asks only whether
 * Play Games' own automatic sign-in succeeded, and reads nothing but that answer and the auth code.
 */
public final class PlayGamesSignInBridge {

    /**
     * Answered exactly once: an auth code and an empty reason, or an empty code and a short reason. Never null: the
     * C# side is found by its argument types, and a null has none.
     */
    public interface Callback {
        void onResult(String authCode, String error);
    }

    private PlayGamesSignInBridge() {}

    public static void requestServerAuthCode(final Activity activity, final String serverClientId,
                                             final Callback callback) {
        activity.runOnUiThread(() -> {
            try {
                PlayGamesSdk.initialize(activity);
                final GamesSignInClient client = PlayGames.getGamesSignInClient(activity);
                client.isAuthenticated().addOnCompleteListener(auth -> {
                    if (!auth.isSuccessful() || auth.getResult() == null || !auth.getResult().isAuthenticated()) {
                        callback.onResult("", "not_signed_in");
                        return;
                    }
                    client.requestServerSideAccess(serverClientId, false).addOnCompleteListener(code -> {
                        if (code.isSuccessful() && code.getResult() != null && !code.getResult().isEmpty())
                            callback.onResult(code.getResult(), "");
                        else
                            callback.onResult("", "auth_code_failed");
                    });
                });
            } catch (RuntimeException e) {
                callback.onResult("", "init_failed");
            }
        });
    }
}
