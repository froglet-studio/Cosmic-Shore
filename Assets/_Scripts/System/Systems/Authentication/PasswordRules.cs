namespace CosmicShore.Core
{
    /// <summary>
    /// UGS Authentication's rules for username/password accounts, checked before a request is sent so the window can
    /// say what is wrong (<see cref="UgsPasswordAccount"/>, the TEMPORARY cross-play sign-in). Kept apart from the
    /// service calls so they test without UGS.
    /// </summary>
    public static class PasswordRules
    {
        /// <summary>UGS: 3 to 20 characters, letters, digits and . - @ _ only.</summary>
        public static bool IsValidUsername(string username)
        {
            if (string.IsNullOrEmpty(username) || username.Length < 3 || username.Length > 20) return false;
            foreach (char c in username)
                if (!(c < 128 && char.IsLetterOrDigit(c)) && c != '.' && c != '-' && c != '@' && c != '_') return false;
            return true;
        }

        /// <summary>UGS: 8 to 30 characters with an upper case and a lower case letter, a digit and a symbol.</summary>
        public static bool IsValidPassword(string password)
        {
            if (string.IsNullOrEmpty(password) || password.Length < 8 || password.Length > 30) return false;
            bool upper = false, lower = false, digit = false, symbol = false;
            foreach (char c in password)
            {
                if (char.IsUpper(c)) upper = true;
                else if (char.IsLower(c)) lower = true;
                else if (char.IsDigit(c)) digit = true;
                else if (!char.IsWhiteSpace(c)) symbol = true;
            }
            return upper && lower && digit && symbol;
        }
    }
}
