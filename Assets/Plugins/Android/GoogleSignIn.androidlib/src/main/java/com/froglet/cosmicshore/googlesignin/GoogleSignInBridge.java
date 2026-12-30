package com.froglet.cosmicshore.googlesignin;

import android.app.Activity;
import android.os.CancellationSignal;

import androidx.credentials.Credential;
import androidx.credentials.CredentialManager;
import androidx.credentials.CredentialManagerCallback;
import androidx.credentials.CustomCredential;
import androidx.credentials.GetCredentialRequest;
import androidx.credentials.GetCredentialResponse;
import androidx.credentials.exceptions.GetCredentialCancellationException;
import androidx.credentials.exceptions.GetCredentialException;

import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption;
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential;

/**
 * Gets a Google ID token for UGS sign-in when the player presses the Google button. Called from
 * Assets/_Scripts/System/Systems/Authentication/GoogleAndroidSignIn.cs. It shows Google's own account sheet
 * (Credential Manager's "Sign in with Google" flow) and hands back nothing but the ID token; the game reads the
 * token's nonce and passes the token to UGS.
 */
public final class GoogleSignInBridge {

    /**
     * Answered exactly once: an ID token and an empty reason, or an empty token and a short reason ("cancelled"
     * when the player closed the sheet). Never null: the C# side is found by its argument types.
     */
    public interface Callback {
        void onResult(String idToken, String error);
    }

    private GoogleSignInBridge() {}

    /** Returns the signal that closes the sheet: the game cancels it when the player presses Cancel. */
    public static CancellationSignal requestIdToken(final Activity activity, final String serverClientId,
                                                    final String nonce, final Callback callback) {
        final CancellationSignal signal = new CancellationSignal();
        activity.runOnUiThread(() -> {
            try {
                final GetSignInWithGoogleOption option =
                        new GetSignInWithGoogleOption.Builder(serverClientId).setNonce(nonce).build();
                final GetCredentialRequest request =
                        new GetCredentialRequest.Builder().addCredentialOption(option).build();
                CredentialManager.create(activity).getCredentialAsync(activity, request, signal,
                        activity.getMainExecutor(),
                        new CredentialManagerCallback<GetCredentialResponse, GetCredentialException>() {
                            @Override
                            public void onResult(GetCredentialResponse response) {
                                final String idToken = idTokenOf(response.getCredential());
                                if (idToken == null || idToken.isEmpty())
                                    callback.onResult("", "not_a_google_id_token");
                                else
                                    callback.onResult(idToken, "");
                            }

                            @Override
                            public void onError(GetCredentialException e) {
                                // Google's own words go to the game's log: they name a set-up fault
                                // ("Developer console is not set up correctly") and nothing of the player's.
                                callback.onResult("", e instanceof GetCredentialCancellationException
                                        ? "cancelled" : e.getType() + ": " + e.getErrorMessage());
                            }
                        });
            } catch (RuntimeException e) {
                callback.onResult("", "init_failed");
            }
        });
        return signal;
    }

    /** The ID token inside Google's credential, or null when it is some other kind of credential. */
    private static String idTokenOf(Credential credential) {
        if (!(credential instanceof CustomCredential)
                || !GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL.equals(credential.getType()))
            return null;
        try {
            return GoogleIdTokenCredential.createFrom(credential.getData()).getIdToken();
        } catch (Exception e) {
            return null;
        }
    }
}
