# Google Drive backup and restore setup

CCMS uses the same Google account to store and retrieve one complete backup archive. It does **not** perform live multi-PC synchronization.

## 1. Google Cloud setup (maintainers only)

This section is for the CCMS project maintainer who prepares official builds. End users installing the official Windows installer can skip this section; the installer already includes the OAuth client configuration.

1. Open Google Cloud Console and create/select the project used for CCMS.
2. Enable **Google Drive API**.
3. Configure the OAuth consent screen and add intended test users while the app is in testing.
4. Create an OAuth client ID with application type **Desktop app**.
5. Download the client JSON file for configuring the build pipeline.

## 2. OAuth client configuration

The official Windows installer bundles the CCMS Google Desktop OAuth client configuration. End users do **not** need to create a Google Cloud project, download a JSON file, or copy anything into `%APPDATA%\\CCMS`.

The build pipeline creates this configuration from the repository's `CCMS_GOOGLE_OAUTH_CLIENT_SECRET` Actions secret and the public Desktop client ID. The resulting desktop application necessarily contains the installed-app OAuth client configuration; a desktop client secret cannot be treated as a confidential server-side secret.

The Google Drive authorization token is stored separately at:

```text
%APPDATA%\\CCMS\\google_drive_token.json
```

Treat this token file as sensitive. Anyone who obtains it may be able to access the CCMS backup files available to this app. Disconnect Google Drive on shared computers.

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

After the first successful online Google sign-in, the verified local admin session can resume offline according to the persistent-session behavior. Explicit Logout clears that local session.

For databases created before Google-only login, the existing Admin username/password is requested once during the first Google account binding. On success, legacy password/recovery hashes are removed from the database and the default recovery files under `%APPDATA%\\CCMS` are deleted.

The bundled Desktop OAuth client configuration is shared by the two separate flows; their scopes and token storage remain separate. Do not commit user token files, databases, or backups to source control.
