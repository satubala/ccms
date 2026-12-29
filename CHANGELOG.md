# Changelog

## Unreleased — Class, shift, batch and itemized receipts

- Add a separate student shift field while preserving existing student records and batch values through an SQLite migration.
- Sort student, attendance, dues, payment selection and exports by class, shift, batch and roll number.
- Collect multiple fee categories in a single payment and retain a separate breakdown for each category and month.
- Print student/guardian and office copies together on one A4 page, including the amount in Bengali words; automatically save the PDF and include receipt PDFs in full backups.
- Preserve legacy payment history and monthly-fee allocation behavior.

> This work is under review in pull request #18. Complete automated and Windows GUI/printing tests before merging or publishing an installer.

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
