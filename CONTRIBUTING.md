# Contributing to CCMS

Thank you for considering a contribution.

## Before you start

- Search existing issues before opening a new one.
- For substantial changes, open an issue first to discuss the proposal.
- Do not include real student data, personal information, database files, backups, logs, recovery keys or photographs in issues, pull requests or tests.
- Use synthetic data only.

## Development setup

1. Use Windows 10/11 x64 for full application testing.
2. Install Python 3.13 x64.
3. Create a virtual environment and install `requirements.txt`.
4. Run `python main.py` and test the affected workflow.

## Pull request checklist

- Explain the problem and the proposed change.
- Keep changes focused and compatible with existing data where possible.
- Update English/Bengali documentation when behavior changes.
- Add or update tests where practical.
- Do not commit generated output (`build/`, `dist/`, installers), local databases or secrets.
- Include manual test steps and note any Windows-only checks not performed.

## Code style

Follow the surrounding Python style, prefer clear names, and avoid introducing dependencies without explaining why they are needed. Database changes should be backward-conscious and must not silently discard existing user data.
