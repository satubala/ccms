# CCMS Roadmap

This roadmap describes planned and possible improvements for the Coaching Centre Management System (CCMS). Priorities may change based on user feedback, testing, and available development time.

## Current release: v5.0.0

- [x] Version 5.0.0 published
- [x] Windows installer workflow
- [x] Project documentation and installation instructions
- [x] Installer tested by the project owner
- [x] Core application workflows tested: students, attendance, fees, receipts, outstanding fees, and reports
- [x] Backup creation and restore tested using test data
- [x] No errors reported during the completed test session

## Next milestone: v5.1.0

**Goal:** Improve reliability and day-to-day usability without disrupting existing data or established workflows.

### Priority 1 — Reliability and automated testing
- [ ] Expand automated tests for student records, attendance, fees, receipts, and reports.
- [ ] Add regression tests for backup creation, backup validation, and restore safeguards.
- [ ] Review error handling so failures show clear, actionable messages.
- [ ] Verify database migration behavior with a copy of an existing v5.0.0 database.

### Priority 2 — Data safety
- [ ] Review Excel import/export validation and failure handling.
- [ ] Improve backup and recovery instructions with clear, beginner-friendly steps.
- [ ] Confirm that restore warnings clearly explain which data may be replaced.
- [ ] Keep sensitive student information, credentials, and recovery keys out of logs and shared reports.

### Priority 3 — Usability
- [ ] Review frequently used student, attendance, and fee workflows for confusing steps.
- [ ] Improve form validation and field-level guidance where needed.
- [ ] Review confirmation messages, empty states, and error messages for clarity.
- [ ] Collect feedback from a small number of users using fictional or properly authorized test data.

### v5.1.0 release checks
- [ ] Automated test suite passes.
- [ ] Existing v5.0.0 test database can be safely opened or migrated in a separate test copy.
- [ ] Backup and restore regression tests pass.
- [ ] Manual smoke test of the main workflows passes.
- [ ] Changelog, README, and installer version are updated.
- [ ] Build and installer workflow completes successfully.

## Future ideas

These are ideas for consideration, not promises or confirmed features:

- [ ] Additional attendance and fee summaries.
- [ ] Optional report and export improvements.
- [ ] Further accessibility and interface improvements.

## Suggest an improvement

Bug reports and feature suggestions are welcome through [GitHub Issues](https://github.com/satubala/ccms/issues).

Before reporting a bug, include the CCMS version, Windows version, steps to reproduce the issue, and any relevant error message. Do not attach private student information, passwords, recovery keys, or database files containing personal data.
