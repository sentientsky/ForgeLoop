# Stable Evidence Contract

`stable-evidence.json` is a narrow, machine-checked release attestation. It keeps the stable-release decision independent of incidental wording in Markdown evidence files.

A `passed` entry is only allowed after the linked evidence has been reviewed by a maintainer. The independent-review entry may instead use `waived` for a documented solo-maintainer risk acceptance. That status is not independent review and must explicitly record that no independent human review occurred. The waiver requires an owner acknowledgement, a release PR link, at least seven public review days, passing CI, no unresolved critical or high security findings, checked branch-protection details, and expiry within 90 days. The release gate checks the manifest's structure and dates; it does not authenticate the owner, inspect GitHub history/settings, authenticate Claude Code, inspect provider receipts, or prove external deletion.

Do not change an entry to `passed` in the same pull request that claims to create its underlying evidence. Record the evidence first, have a qualified maintainer review it in a separate pull request, then update the manifest. A `waived` entry must be reviewed as a governance decision and remain open for the required public-comment period before it takes effect. Keep identifiers minimal. Do not put credentials, personal data, receipt contents, or private filesystem paths in the manifest.

The checked-in manifest remains deliberately blocked until each real-world stable requirement is met. See `../RELEASE_CHECKLIST.md` and `../ROADMAP.md` for the current release decision.
