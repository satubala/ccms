# Google Drive backup and restore setup

CCMS uses the same Google account to store and retrieve one complete backup archive. It does **not** perform live multi-PC synchronization.

## 1. Enable the Google Drive API

1. Open Google Cloud Console and create/select the project used for CCMS.
2. Enable **Google Drive API**.
3. Configure the OAuth consent screen and add intended test users while the app is in testing.
4. Create an OAuth client ID with application type **Desktop app**.
5. Download the client JSON file.

## 2. Install the OAuth client file

Create this folder if it does not exist:

```text
%APPDATA%\CCMS
```

Copy the downloaded JSON file there and rename it:

```text
google_oauth_client.json
```

Do not put a real OAuth client file, token file, database, or backup in the source repository. The desktop OAuth client ID is not a confidential server secret, but the downloaded file and app configuration should still be managed deliberately.

The first Google Drive connection opens Google's browser sign-in and consent flow. CCMS stores the resulting refresh/access token in:

```text
%APPDATA%\CCMS\google_drive_token.json
```

Treat this token file as sensitive. Anyone who obtains it may be able to access the CCMS backup files available to this app. Sign out/disconnect on shared computers.

## 3. How backup works

- CCMS watches local SQLite tables for data changes.
- Changes are debounced briefly; rapid edits are grouped.
- A consistent SQLite snapshot and the student photo directory are packaged into one ZIP archive.
- The archive is uploaded to the user's Google Drive in a folder named `CCMS_Backup`.
- The same backup file is replaced on later uploads. Google Drive may retain file revisions according to its revision-retention behavior; this is not a guaranteed long-term backup history.
- The local database is not deleted if upload fails. CCMS keeps the backup marked as pending and retries while the app is open.

## 4. Restore on a replacement PC

1. Install CCMS.
2. Provision the same `google_oauth_client.json` file in `%APPDATA%\CCMS`.
3. On the Admin Login screen, choose **Google Drive থেকে পুরোনো ডেটা Restore**.
4. Sign in to the same Google account and approve access.
5. CCMS downloads and validates the backup, creates a local safety copy if a database exists, restores the database and photos, then asks you to restart.
6. Sign in with the Google Account linked to that CCMS database. Existing pre-Google installations require one-time verification of the previous Admin username/password to bind the Google identity; the legacy credentials are removed after successful migration.

No separate CCMS Recovery Key is required for Drive restore. The backup is not client-side encrypted: Google Drive's transport and server-side encryption protect it in Google's infrastructure, but a person with sufficient access to the Google account/Drive file may be able to read its contents. Enable 2-Step Verification on the Google account and use a trusted Windows login.

## 5. Important limitations

- This is backup/restore, not simultaneous live synchronization between PCs.
- Backup upload requires internet and a valid Google OAuth configuration.
- Automatic backup runs while CCMS is open. A computer that is damaged before its latest upload completes may lose changes made after the last successful cloud backup.
- The backup archive contains personal data, payment records and student photographs. Restrict Google account access and do not share the backup folder.
- Test restore on a spare Windows PC with synthetic data before using real student records.


## 6. Google-only administrator sign-in

CCMS uses a separate Google OpenID Connect flow for administrator login. It requests only `openid`, `email` and `profile`; it does not reuse the Google Drive backup token as proof of identity. The signed ID token is checked for issuer, audience, expiry, nonce and verified email. CCMS stores the stable Google subject ID and email in the local database, but does not persist the login access/refresh token.

Every application launch requires an internet connection and a fresh Google sign-in. There is no local password fallback, offline sign-in, Recovery Key login or USB recovery login.

For databases created before Google-only login, the existing Admin username/password is requested once during the first Google account binding. On success, legacy password/recovery hashes are removed from the database and the default recovery files under `%APPDATA%\\CCMS` are deleted. If an existing database contains business records but has no legacy Admin credential and no bound Google identity, sign-in is blocked rather than allowing an arbitrary first user to claim the data.

The Google OAuth Desktop client JSON described above is used for both separate flows. Do not commit that file or any token/database/backup to source control.
