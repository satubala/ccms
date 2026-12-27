# Changelog

## Unreleased — Persistent Google Session and resilient Drive backup

- Persist the verified Google Admin identity in a Windows DPAPI-protected local session.
- Keep the administrator signed in across application restarts and temporary network outages; only explicit Logout clears the session.
- Add an in-app Logout control and audit event.
- Retain queued database changes and retry Drive backups while the application is running and Drive authorization is configured.
- Document the session security boundary, Drive account setup, retry behavior, and unencrypted-backup implications.

> This source update is not a packaged Windows installer or a published stable release. Complete Windows end-to-end OAuth, DPAPI, restore, and offline/reconnect tests before promoting it to a release.
