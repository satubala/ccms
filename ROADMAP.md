# CCMS Roadmap

This roadmap tracks planned maintenance and improvements for the Coaching Centre Management System (CCMS). Priorities may change based on feedback, testing, and available development time.

## Current release: v5.2.0

- [ ] v5.2.0 GitHub Release published.
- [ ] v5.2.0 Windows installer asset uploaded and verified.
- [x] Windows installer build available through GitHub Actions.
- [x] English and Bengali README installation guidance maintained for v5.2.0.
- [x] Automated cloud-backup test workflow added.
- [x] Windows application build, installer build and cloud-backup tests passed for the release changes before version bump.
- [ ] Complete hands-on smoke testing on supported Windows computers before production use.

A successful CI run confirms that the automated workflow completed; it does not prove every GUI workflow or real-world recovery scenario has been manually tested.

## Next milestone: v5.3.0

**Goal:** strengthen data safety, release reliability, and day-to-day usability without disrupting existing records.

### Priority 1 — Release and CI reliability
- [ ] Consolidate overlapping Windows build workflows so each push or release tag does not trigger duplicate installer builds.
- [ ] Keep automated unit tests and installer packaging in a clearly documented release pipeline.
- [ ] Verify that bundled Google OAuth configuration is present in the release installer without exposing credentials in logs or artifacts.
- [ ] Test the installer on a clean Windows 10/11 x64 environment and verify upgrade behavior.

### Priority 2 — Data safety and regression coverage
- [ ] Expand automated tests for student records, attendance, fees, receipts, and reports.
- [ ] Add regression coverage for backup creation, backup validation, restore safeguards, and interrupted Drive uploads.
- [ ] Verify database migration using a separate copy of an older-version database.
- [ ] Review Excel import/export validation and failure handling.
- [ ] Confirm that logs and exported reports do not expose credentials or unnecessary student information.

### Priority 3 — Manual validation and usability
- [ ] Smoke-test student, attendance, payment, receipt, outstanding-fee, and report workflows on Windows.
- [ ] Test printing, print preview, and WhatsApp handoff on a real Windows installation.
- [ ] Test Google sign-in, persistent session, logout, Drive backup, and restore on a replacement test profile/device.
- [ ] Review error messages, form validation, keyboard navigation, and accessibility.
- [ ] Collect feedback using fictional or properly authorized test data only.

## Future ideas

These are ideas for consideration, not promises or confirmed features:

- [ ] Additional attendance and fee summaries.
- [ ] Optional report and export improvements.
- [ ] Further accessibility and interface improvements.

## Suggest an improvement

Bug reports and feature suggestions are welcome through [GitHub Issues](https://github.com/satubala/ccms/issues).

Before reporting a bug, include the CCMS version, Windows version, steps to reproduce the issue, and any relevant error message. Do not attach private student information, passwords, recovery keys, or database files containing personal data.
