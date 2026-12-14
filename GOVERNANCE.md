# Governance

ForgeLoop is maintained in public. This document explains how changes are reviewed and who may approve them.

Repository governance is separate from governed memory. For retention, provenance, audit events, and erasure boundaries, read `docs/governance/README.md` and `docs/standards/governed-memory-standard.md`.

## Roles

- Contributors report issues, improve documentation, propose designs, and open pull requests.
- Reviewers examine changes but cannot merge unless they are also maintainers.
- Maintainers triage issues, protect releases, approve pull requests, and manage repository settings.

Maintainer access is earned through a sustained record of careful contributions, constructive reviews, security awareness, and respect for the Code of Conduct. Existing maintainers decide access in a public governance issue, excluding private security details.

## Pull Request Decisions

Pull requests are never auto-approved. Passing automation is evidence, not approval.

A normal pull request needs:

- a clear purpose and focused diff
- all required CI checks passing
- at least one maintainer approval
- resolved review conversations
- documentation and capture notes when behaviour or durable knowledge changed

The author may not count their own review as an independent approval. While ForgeLoop has only one active maintainer, that maintainer may merge their own low-risk change after all checks pass and the pull request has been open for at least 48 hours. The waiting period may be skipped for an actively exploited vulnerability, a broken release, or an obviously reversible documentation correction, with the reason recorded in the pull request.

Security controls, release workflows, secret handling, governance, and breaking changes need two maintainer approvals when two active maintainers are available. Before then, seek one independent reviewer with relevant experience and record any residual risk.

### Stable-Release Solo-Maintainer Exception

When no independent maintainer is available, a stable release may use a time-limited, explicit solo-maintainer risk waiver instead of claiming independent review. This is an exception, not equivalent assurance. The owner must record the accepted risk, state that no independent human review occurred, link the release pull request, confirm current branch-protection settings, and meet the checks and public review period in `docs/RELEASE_CHECKLIST.md`. The waiver expires within 90 days. AI review may be cited as supplemental analysis only, never as a human approval.

The waiver cannot override failed required checks, unresolved critical or high security findings, expired external-tool evidence, or missing provider evidence. It does not change GitHub branch protection or imply two-person governance.

Auto-merge may be enabled only after required reviews and checks are satisfied. Dependabot pull requests follow the same review rules as human contributions.

## Releases

Only maintainers may create release tags or approve the protected `pypi` environment. A release must follow `docs/RELEASE_GUIDE.md`, use a tag matching the package version, and pass the release workflow.

## Decisions And Disagreements

Prefer evidence from tests, benchmarks, user workflows, and security analysis. If maintainers cannot reach consensus, keep the current behaviour and open a decision record in `docs/decisions/`.

Conduct concerns follow `CODE_OF_CONDUCT.md`. Vulnerabilities follow `SECURITY.md` and must not be debated in public issues before coordinated disclosure.

## Changes To Governance

Governance changes use the same pull request process and must remain open for at least seven days for public comment unless they close an urgent security gap. A change does not take effect before it is merged.

For the initial adoption of the documented solo-maintainer stable-release waiver only, if no independent maintainer is available, the sole maintainer may merge the governance pull request after the seven-day period when all required automation passes, no critical or high security finding is open, and every substantive public comment has a recorded response and disposition. The maintainer must state publicly that no independent human approval occurred and accept responsibility for the decision. This one-time bootstrap resolves the review-policy deadlock; it does not authorize stable promotion by itself, and it does not create independent-review evidence. Future governance changes return to the normal review process.
