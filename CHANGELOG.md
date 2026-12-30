# Changelog

## v5.2.0 — Fee layout and dark-mode receipt preview (2026-12-29)

- Improve the fee collection dialog layout with a larger window, consistent row heights, fixed column sizing and adequately sized month and amount inputs.
- Keep receipt previews readable in dark mode by forcing a white page and dark text in the preview.
- Add regression tests for fee-table layout and light receipt previews.

**Verification:**
- Automated verification: Windows application build, installer build, artifact upload and cloud-backup tests passed before the version bump.
- Manual Windows testing: **PASSED** on Windows 11.
- Installer version tested: **v5.2.0**.
- Test date: **2026-12-31**.
- Results: Installation and application launch succeeded; fee-dialog layout and inputs worked correctly; a test payment saved successfully; receipt preview remained white and readable in dark mode; PDF/printer output was correct; saved data persisted after restarting the application; and no unexpected crashes or errors occurred.
- Windows 11 release/build number was not recorded.

## v5.1.9 — GitHub release updater (2026-12-29)

- Add a Software Update section in Settings with an optional automatic startup check and a manual update check.
- Check the latest published version from the official GitHub Releases API without blocking normal app use.
- Download the official Windows installer only from the CCMS GitHub Releases page, verify its SHA-256 digest, and ask for confirmation before launching the installer.
- Pass the application version from `main.py` into Inno Setup so the installer version matches the application.

**Verification:** The Windows application and installer build completed successfully in GitHub Actions for the updater pull request; the generated installer artifact was uploaded for testing.

## v5.1.8 — Class, shift, batch and itemized fee receipts (2026-12-29)

- Add separate class, shift and batch fields for students, supporting multiple batches within a class while preserving existing student records and batch values through an SQLite migration.
- Sort student-related lists and exports by class, shift, batch, numeric roll number and name.
- Collect admission, monthly, arrears, exam and other fees together in one payment, retaining each category as a separate line item.
- Allocate monthly-fee payments to specific months and preserve arrears/other-fee breakdowns and legacy payment records.
- Update dashboard monthly dues to include itemized monthly allocations and legacy monthly payments without double-counting allocated payments.
- Print student/guardian and office copies together on one A4 page, including itemized fees and the amount in Bengali words; automatically save receipt PDFs and include them in full backups.
- Add a regression test for dashboard monthly dues with both itemized allocations and legacy monthly payments.

**Verification:** The automated test suite passed. Windows application and installer builds completed, the installer was verified and uploaded as the CCMS-Windows-Installer Actions artifact, and the cloud-backup archive test workflow passed for commit [4658b8f](https://github.com/satubala/ccms/commit/4658b8fb2cafc750b566419f16c71cedf8679154). GUI, printing and upgrade scenarios still need hands-on testing on target Windows systems.

## v5.1.7 — Improved receipt layout

- Place the coaching logo and centre name side by side in the receipt header.
- Arrange establishment year, address and phone in a structured centre-information table.
- Preserve the modern print-friendly receipt design and centered pale PAID watermark.
- Publish the Windows installer as `CCMS_Setup.exe` on the GitHub Release.

## v5.1.6 — Branded receipt and coaching identity

- Add a modern, print-friendly fee receipt with a light centered PAID watermark.
- Allow coaching name, logo, establishment year, address, phone number, and head name to be configured in Settings.
- Show only optional coaching identity details that have been configured.
- Remove promotional return-visit wording from the receipt.

## Earlier development notes

## Unreleased — Persistent Google Session and resilient Drive backup

- Persist the verified Google Admin identity in a Windows DPAPI-protected local session.
- Keep the administrator signed in across application restarts and temporary network outages; only explicit Logout clears the session.
- Add an in-app Logout control and audit event.
- Retain queued database changes and retry Drive backups while the application is running and Drive authorization is configured.
- Document the session security boundary, Drive account setup, retry behavior, and unencrypted-backup implications.

> This source update is not a packaged Windows installer or a published stable release. Complete Windows end-to-end OAuth, DPAPI, restore, and offline/reconnect tests before promoting it to a release.
