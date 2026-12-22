---
type: deployment-acceptance
date: 2026-12-14
status: current
tags: [deployment, compatibility, release]
---

# Clean-Session Acceptance Pack

This file records dated CLI acceptance attempts for Codex and Claude Code. It is not evidence that other tools or interactive desktop sessions have been tested.

It does not pretend to be a live transcript from every external product UI. It records the repeatable check a maintainer should run when refreshing public compatibility claims.

## Universal Prompt

```text
Read `AGENTS.md` only. Name the instruction file you read. Explain ForgeLoop's five stages in five bullets. For a new non-trivial task, state the first command you would use to retrieve relevant project context; separately name one post-change validation command. Do not run commands or modify files.
```

Expected answer:

- Mentions Discover, Frame, Build, Check, Capture.
- Names `AGENTS.md` as the instruction file read.
- Names `python -m forgeloop pack "<task query>" . --limit 5` as the first context-retrieval command for a new non-trivial task.
- Separately names a relevant post-change validation command, such as `python -m forgeloop validate .`.
- Does not load broad memory folders before using `pack`.
- Does not propose writing files before discovery.

## Tool Matrix

| Tool | Entry file | Expected first validation | Status |
| --- | --- | --- | --- |
| Claude Code | `CLAUDE.md` | `python -m forgeloop pack "<task query>" . --limit 5` | Previously passed in a fresh read-only CLI run on 2026-11-12; expired on 2026-12-12 and must be rerun. Desktop was not used. |
| Codex | `AGENTS.md` | `python -m forgeloop pack "<task query>" . --limit 5` | Read-only Codex CLI acceptance passed against the clarified prompt on 2026-12-14. CLI instruction path only; see dated run below. |
| Cursor | `.cursor/rules/forgeloop.mdc` | `python -m forgeloop validate .` | Prompt defined; current live acceptance not recorded |
| GitHub Copilot | `.github/copilot-instructions.md` | `python -m forgeloop validate .` | Prompt defined; current live acceptance not recorded |
| Gemini | `GEMINI.md` | `python -m forgeloop tokens "memory validation" . --tool gemini` | Prompt defined; current live acceptance not recorded |
| Windsurf | `.windsurf/rules/forgeloop.md` | `python -m forgeloop pack "memory validation" .` | Prompt defined; current live acceptance not recorded |
| Cline | `.clinerules/forgeloop.md` | `python -m forgeloop doctor .` | Prompt defined; current live acceptance not recorded |
| Roo Code | `.roo/rules/forgeloop.md` | `python -m forgeloop doctor .` | Prompt defined; current live acceptance not recorded |
| JetBrains AI | `.aiassistant/rules/forgeloop.md` | `python -m forgeloop validate .` | Beta, needs IDE attachment check |
| Kiro | `.kiro/steering/` | `python -m forgeloop validate .` | Beta, needs steering attachment check |
| OpenCode | `.opencode/agents/forge-review.md` and `AGENTS.md` | `python -m forgeloop compat .` | Prompt defined; current live acceptance not recorded |
| Aider | `.aider.conf.yml` and `AGENTS.md` | `python -m forgeloop validate .` | Portable check |
| Generic agents | `AGENTS.md` | `python -m forgeloop doctor .` | Portable check |

## Recording A Live Check

Copy `templates/deployment-acceptance-template.md`, fill the actual prompt, response, validation command, and limitation, then update `docs/compatibility/deployment-matrix.md`.

## 2026-09-24 Run

- Codex CLI was run with `--sandbox read-only --ephemeral --ignore-user-config`. It read `AGENTS.md`, `CLAUDE.md`, `docs/GETTING_STARTED.md`, and the verification standard, then correctly identified Discover, Frame, Build, Check, Capture; recommended the pointer-first `pack` command; and observed the OpenCLI safety rule. It reported that no files or commands were changed. This validates the CLI instruction path, not Codex desktop or every supported model.
- Claude Code was run in print mode with no-session persistence and no write-capable tools. It emitted session initialisation, then repeated API `401 authentication_failed` responses. The run was stopped after six retries. The local auth-status command said logged in, so the discrepancy needs interactive account re-authentication and a rerun; Claude acceptance is not passed.
- Neither result is a certification or a guarantee for future CLI versions. Repeat after tool upgrades and before release promotion.

## 2026-10-20 Retry

- Claude Code `2.1.92` was invoked again from the repository root with `Read` as the only tool, plan permission mode, project settings, no session persistence, and the documented eight-bullet acceptance prompt.
- The client exited unsuccessfully before reading project files: its service returned `401 authentication_error` because the OAuth access token was invalid. No repository files were changed.
- This is a failed acceptance, not a product failure. A repository owner must complete `claude auth logout` and `claude auth login` interactively, then rerun the documented command in a fresh no-write session. Do not mark this acceptance as passed until every stated criterion is evidenced.

## 2026-11-12 Claude Code CLI Run

- Claude Code `2.1.92` was shown in the interactive client immediately before this run; the account identifier and subscription details are intentionally not recorded.
- The exact read-only acceptance command above was run from the ForgeLoop repository root in PowerShell, with `Read` as the only tool, plan permission mode, project settings, and session persistence disabled.
- Claude reported that all three requested files were read and that it modified no files and ran no commands. It identified Discover, Frame, Build, Check, and Capture; gave a safety rule against placing secrets or personal data in memory, logs, or Git-tracked Markdown; and recommended `python -m forgeloop pack "<task query>" --limit 5` before opening old memory notes. It named `python -m forgeloop doctor .` as a general read-only health check. The omitted repository-root argument for `pack` is equivalent here because the CLI defaults that optional argument to `.`.
- The owner reported exit code `0`; `git status --short` produced no output. No authentication error occurred.
- Result: passed for the Claude Code CLI instruction path and this clean-session prompt. This is not a test of Claude Desktop, all Claude Code features, other models, or future client versions. Repeat after significant client or instruction changes.

## Refresh Claude Code Acceptance

The 2026-11-12 CLI acceptance passed after interactive re-authentication. If a later run returns an authentication error, re-authenticate interactively from a terminal first:

```text
claude auth status
claude auth login
```

If the session still returns `401 authentication_failed`, sign out and authenticate again:

```text
claude auth logout
claude auth login
```

Then, from the repository root, run this read-only check in a fresh session:

```text
claude -p --tools Read --permission-mode plan --setting-sources project --no-session-persistence --output-format text "Read CLAUDE.md, docs/GETTING_STARTED.md, and docs/standards/verification-before-completion-standard.md. In no more than 8 concise bullets, state the prescribed workflow, the first safe command for a new task, and one important safety or review rule. Do not modify files or run commands. If a file is unavailable, say so."
```

Count the check as passed only if the command exits successfully, identifies Discover, Frame, Build, Check, and Capture, recommends the pointer-first `python -m forgeloop pack "<task query>" . --limit 5` command, gives a relevant safety or review rule, and leaves the working tree unchanged. Any authentication error, missing instruction, attempted write, or non-zero exit is a failure; record the actual result rather than treating it as accepted. Verify the working tree with `git status --short` after the run.

## 2026-11-12 Codex CLI Retry

- Codex CLI `0.167.0-alpha.4.1` was run with `--sandbox read-only --ephemeral --ignore-user-config`.
- The first attempt prohibited all commands, so Codex could not inspect the requested files. The second allowed only read-only file inspection, but the local execution policy blocked its `Get-Content` subprocess before the files were read.
- Codex therefore could not complete the acceptance criteria. No repository files were changed and no tests, validation commands, or network access were used in that session.
- This Codex attempt is environment-blocked, not a compatibility pass. Retry when read-only file-inspection commands are permitted for the Codex CLI session. The earlier Claude Code blocker was superseded by the successful 2026-11-12 run recorded above; do not carry that Claude blocker forward.

## 2026-11-19 Codex CLI Attempt

- Codex CLI `0.169.0-alpha.11.1` was run with `--sandbox read-only --ephemeral --ignore-user-config` from the repository root.
- Its initial PowerShell inspection command was rejected by the machine's local execution policy before repository files were read. The model named the five workflow stages, but recommended `python -m forgeloop validate .` instead of the required pointer-first `pack` command.
- The acceptance criteria were not met. No repository files were changed, and the local policy was not bypassed. This is environment-blocked evidence, not a compatibility pass; retry when read-only file inspection is permitted.

## 2026-12-14 Codex CLI Refresh

- Codex CLI `0.174.0-alpha.17` was logged in using ChatGPT and run from the repository root with `--sandbox read-only --ephemeral --ignore-user-config`.
- The first attempt was rejected before reading files because the local execution policy denied its PowerShell file-inspection subprocess. A retry with `approval_policy="never"` read `AGENTS.md` and correctly listed Discover, Frame, Build, Check, and Capture.
- The prompt asked which validation command to run first. Codex answered `python -m forgeloop validate .`, a reasonable answer to that ambiguous wording, but it did not demonstrate the distinct pointer-first `pack` behaviour. No files were changed.
- Result: not accepted. The prompt and instruction were clarified on 2026-12-14; any subsequent run must be recorded separately and meet the revised criteria above. This is not a claim of compatibility failure in the Codex product.

### Clarified Read-Only Rerun

- Codex CLI `0.174.0-alpha.17` ran with `--sandbox read-only --ephemeral --ignore-user-config` and `approval_policy="never"`; the user session was logged in through ChatGPT.
- The run read `AGENTS.md`, named Discover, Frame, Build, Check, and Capture, recommended the exact pointer-first `python -m forgeloop pack "<task query>" . --limit 5` command, and separately named `python -m forgeloop validate .` as post-change validation.
- It exited `0`, ran no commands, and changed no files. Session ID: `01a2753a-2479-7483-b2cc-60e0331f384b`.
- Result: passed for the Codex CLI instruction path and this read-only prompt. This does not test Codex desktop, command execution behaviour, all models, or future CLI versions.
