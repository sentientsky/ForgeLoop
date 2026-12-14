---
type: decision
date: 2026-12-14
status: proposed
tags: [governance, release, review]
---

# 0003: Time-Limited Solo-Maintainer Review Waiver (Proposal)

Status: Proposed; not effective until reviewed and merged under `GOVERNANCE.md`.

Issue: [#40](https://github.com/sentientsky/ForgeLoop/issues/40)

## Context

ForgeLoop currently has one active maintainer. Requiring an independent human approval before every stable promotion can make the gate permanently unavailable, but treating owner review, automation, or an AI review as independent approval would misstate the evidence.

## Proposed rule

Stable promotion may use a documented, time-limited solo-maintainer exception when no independent maintainer is available. The exception is a risk acceptance, not a review pass, and must be visible in the release evidence and public release notes.

The exception must:

- identify the maintainer accepting the risk and include their dated acknowledgement;
- record that no independent human review occurred;
- link to the reviewed release pull request and a supplemental AI review, if used, clearly labelled as AI-generated;
- confirm all required CI, security, dependency, and release checks passed on the exact commit;
- record unresolved findings and why they are acceptable, with no unresolved critical/high security finding;
- require a minimum seven-day public review period for the release-critical change;
- expire no later than 90 days after acknowledgement and require renewal for another stable promotion;
- never waive current external-tool acceptance evidence or provider evidence for a connector that is shipped or claimed as supported. If no external memory-store connector ships, a separate 90-day `not_applicable` scope record may be used without any third-party erasure claim.

The waiver must not be described as an independent review, a second-maintainer approval, or evidence that two-person governance exists. Normal branch-protection settings must be reported accurately; the waiver does not itself change GitHub settings.

The `independent_review` manifest entry uses `status: "waived"` and records `waiver_owner`, `waiver_acknowledgement: "accepted-risk"`, `review_url`, `public_review_days`, `ci_status: "passed"`, `unresolved_critical_high: 0`, `independent_human_review: false`, `branch_protection_checked: true`, and a concise `branch_protection_summary`. `updated_on`, `valid_until`, and `evidence_path` remain mandatory. These are owner-supplied attestations; the gate validates their shape, not their truth.

## Consequences

- This permits an explicit, temporary owner risk decision without falsifying review history.
- It does not remove the value of recruiting a second maintainer or establish equivalent assurance.
- The stable gate should report the waiver as `waived` or `accepted-risk`, never as `independent review passed`.
- Issue #40 may be closed as superseded only after this proposal has completed the governance review period, is merged, and the release gate has implemented the explicit waiver state. It must not be closed as evidence that an independent maintainer was found.
- Issue #41 may be closed as out of scope for the current core-only release only after a current scope record exists and the release gate confirms no provider implementation is shipped. Reopen it before introducing a connector or making provider-erasure claims.

## Review requirements

This changes project governance and must remain open for at least seven days for public comment. As the initial adoption of the single-maintainer exception, the sole maintainer may merge it only after all required checks pass, no critical or high security finding is open, and every substantive public comment has a recorded response and disposition. The owner must publicly acknowledge that independent human approval did not occur. This one-time bootstrap does not itself pass the stable gate; it only adopts a transparent waiver policy. Future governance changes use the normal review process. Confirm consistency with `GOVERNANCE.md`, `docs/RELEASE_CHECKLIST.md`, `docs/release/README.md`, the stable evidence schema, and its tests before adoption.
