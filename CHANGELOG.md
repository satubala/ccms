# Changelog

## 5.0.0

- Set application version to 5.0.0.
- Added a schema migration ledger for release/migration history.
- Added a read-only System Health panel with SQLite integrity, foreign-key, migration, disk-space, backup-time and record-count diagnostics.
- Retained the existing student, attendance, fee, payment, receipt, reporting, WhatsApp, recycle-bin, administrator recovery, theme and backup/restore workflows.
- Updated installer version metadata.

### Verification limitations

Python source syntax, repository packaging and basic SQLite schema sanity checks were run during release preparation. Windows GUI, EXE/installer, printing, WhatsApp handoff and real backup/restore workflows still require testing on supported Windows systems.
