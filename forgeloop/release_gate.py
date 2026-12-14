from __future__ import annotations

import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .doctor import doctor_report

SOURCE_ALPHA_FILES = {
    "CHANGELOG.md": "changelog",
    "GOVERNANCE.md": "project governance",
    "SECURITY.md": "security policy",
    "SUPPORT.md": "support policy",
    "docs/RELEASE_GUIDE.md": "release guide",
    "docs/RELEASE_CHECKLIST.md": "release checklist",
    "docs/PUBLISHING.md": "publishing guide",
    "docs/MAINTAINER_GUIDE.md": "maintainer guide",
    "docs/ROADMAP.md": "roadmap and current status",
    "docs/compatibility/deployment-evals/2026-05-18-clean-session-acceptance.md": "clean-session evidence",
    ".github/workflows/ci.yml": "CI workflow",
    ".github/workflows/codeql.yml": "CodeQL workflow",
    ".github/workflows/fuzz.yml": "fuzz workflow",
    ".github/workflows/release.yml": "release workflow",
    ".github/CODEOWNERS": "code owner routing",
    "docs/release/stable-evidence.json": "stable-evidence manifest",
}

STABLE_EVIDENCE_PATH = "docs/release/stable-evidence.json"
MAX_STABLE_EVIDENCE_BYTES = 64_000
OPAQUE_EVIDENCE_REFERENCE_RE = re.compile(r"^[A-Z][A-Z0-9_-]{2,63}$")
STABLE_EVIDENCE_REQUIREMENTS = {
    "claude_clean_session": ("tool_version", "command_ref", "working_tree", "valid_until"),
    "independent_review": ("reviewer", "review_url", "branch_protection_checked", "valid_until"),
    "external_erasure": ("provider", "evidence_ref", "verification_method", "valid_until"),
}

UNSUPPORTED_CLAIM_PATTERNS = {
    "100% production": "Do not claim absolute production completeness.",
    "bullet proof": "Do not claim impossible security guarantees.",
    "bulletproof": "Do not claim impossible security guarantees.",
    "gdpr compliant": "Do not claim legal compliance without formal legal review.",
    "hipaa compliant": "Do not claim legal compliance without formal legal review.",
    "soc 2": "Do not claim certification or equivalent assurance without evidence.",
    "guaranteed erasure": "Do not claim third-party erasure completion without provider proof.",
    "90 percent token": "Use measured packet reports instead of fixed token-saving claims.",
    "80 percent token": "Use measured packet reports instead of fixed token-saving claims.",
}


def release_gate_report(root: Path, target: str = "source-alpha") -> dict[str, Any]:
    if target not in {"source-alpha", "stable"}:
        raise ValueError("target must be 'source-alpha' or 'stable'")

    root = root.resolve()
    checks: list[dict[str, Any]] = []

    doctor = doctor_report(root)
    _add(
        checks,
        "local-health",
        "pass" if doctor["ok"] else "fail",
        "Doctor found no blocking local health errors."
        if doctor["ok"]
        else "Doctor found blocking local health errors.",
        {"doctor_ok": doctor["ok"]},
    )

    missing = [path for path in SOURCE_ALPHA_FILES if not (root / path).is_file()]
    _add(
        checks,
        "release-files",
        "pass" if not missing else "fail",
        "Release, security, governance, compatibility, and workflow files are present."
        if not missing
        else "Required release-readiness files are missing.",
        {"missing": missing},
    )

    pyproject_text = _read(root / "pyproject.toml")
    alpha_classifier = "Development Status :: 3 - Alpha" in pyproject_text
    _add(
        checks,
        "public-status-label",
        "pass" if alpha_classifier else "fail",
        "Package metadata labels the project as alpha."
        if alpha_classifier
        else "Package metadata must not imply stable production status yet.",
    )

    unsupported_claims = _unsupported_claims(root)
    _add(
        checks,
        "unsupported-public-claims",
        "pass" if not unsupported_claims else "fail",
        "No unsupported absolute production, legal-certification, or fixed token-saving claims were found."
        if not unsupported_claims
        else "Unsupported public claims need removal or stronger evidence.",
        {"matches": unsupported_claims},
    )

    stable_evidence, stable_evidence_error = _load_stable_evidence(root)
    for evidence_name, check_name, passed_message, blocked_message in (
        (
            "claude_clean_session",
            "stable-claude-acceptance",
            "Claude Code clean-session acceptance has a current structured evidence record.",
            "Claude Code clean-session acceptance is still blocked or incomplete.",
        ),
        (
            "independent_review",
            "stable-independent-review",
            "Independent maintainer review or a documented solo-maintainer risk waiver is current.",
            "Independent maintainer review is not yet available.",
        ),
        (
            "external_erasure",
            "stable-external-erasure-evidence",
            "External-store erasure has provider-specific structured verification evidence.",
            "External-store erasure remains operator-attested, not provider-verified.",
        ),
    ):
        passed, reason, details = _stable_evidence_status(
            root, stable_evidence, stable_evidence_error, evidence_name
        )
        _add(
            checks,
            check_name,
            "pass" if passed else "block",
            (
                "Solo-maintainer risk waiver is accepted; no independent human review is asserted."
                if passed and evidence_name == "independent_review" and details.get("decision") == "accepted-risk"
                else "No external memory-store connector is shipped; third-party erasure is not claimed."
                if passed and evidence_name == "external_erasure" and details.get("decision") == "not-applicable"
                else passed_message if passed else f"{blocked_message} {reason}"
            ),
            details,
        )

    failures = [check for check in checks if check["status"] == "fail"]
    blockers = [check for check in checks if check["status"] == "block"]
    source_alpha_ready = not failures
    stable_ready = source_alpha_ready and not blockers
    ok = source_alpha_ready if target == "source-alpha" else stable_ready

    return {
        "schema_version": 1,
        "root": str(root),
        "target": target,
        "ok": ok,
        "source_alpha_ready": source_alpha_ready,
        "stable_ready": stable_ready,
        "decision": _decision(target, source_alpha_ready, stable_ready),
        "checks": checks,
    }


def format_release_gate_report(report: dict[str, Any]) -> str:
    lines = ["ForgeLoop release gate:"]
    for check in report["checks"]:
        lines.append(f"- {check['status'].upper()} {check['name']}: {check['message']}")
    lines.append("")
    lines.append(f"Source alpha ready: {'yes' if report['source_alpha_ready'] else 'no'}")
    lines.append(f"Stable production ready: {'yes' if report['stable_ready'] else 'no'}")
    lines.append(f"Decision: {report['decision']}")
    return "\n".join(lines)


def _unsupported_claims(root: Path) -> list[dict[str, str]]:
    matches: list[dict[str, str]] = []
    public_files = [
        root / "README.md",
        root / "docs/WHAT_IT_IS.md",
        root / "docs/GITHUB_PAGE.md",
        root / "docs/HOW_TO_USE.md",
        root / "docs/INSTALLATION.md",
        root / "docs/RELEASE_GUIDE.md",
        root / "docs/PUBLISHING.md",
        root / "docs/ROADMAP.md",
    ]
    for path in public_files:
        text = _read(path)
        lowered = text.casefold()
        for pattern, reason in UNSUPPORTED_CLAIM_PATTERNS.items():
            if pattern in lowered:
                matches.append({"path": str(path.relative_to(root)), "pattern": pattern, "reason": reason})
    return matches


def _decision(target: str, source_alpha_ready: bool, stable_ready: bool) -> str:
    if target == "stable":
        if stable_ready:
            return "Stable production promotion may proceed after the normal reviewed release process."
        return "Do not promote to stable production. Resolve the blocking gates first."
    if source_alpha_ready:
        return "Source alpha or release-candidate promotion may proceed after PR review and required GitHub checks."
    return "Do not promote. Fix failing release-readiness checks first."


def _read(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def _load_stable_evidence(root: Path) -> tuple[dict[str, Any] | None, str | None]:
    path = root / STABLE_EVIDENCE_PATH
    try:
        if path.stat().st_size > MAX_STABLE_EVIDENCE_BYTES:
            return None, "The stable-evidence manifest exceeds the size limit."
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "The stable-evidence manifest is missing."
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None, "The stable-evidence manifest is unreadable or invalid JSON."

    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        return None, "The stable-evidence manifest has an unsupported schema."
    return payload, None


def _stable_evidence_status(
    root: Path,
    manifest: dict[str, Any] | None,
    manifest_error: str | None,
    evidence_name: str,
) -> tuple[bool, str, dict[str, str]]:
    if manifest_error:
        return False, manifest_error, {}
    if manifest is None:
        return False, "The stable-evidence manifest is unavailable.", {}

    entry = manifest.get(evidence_name)
    if not isinstance(entry, dict):
        return False, "The required evidence entry is missing.", {}
    if evidence_name == "independent_review" and entry.get("status") == "waived":
        return _solo_maintainer_waiver_status(root, entry)
    if evidence_name == "external_erasure" and entry.get("status") == "not_applicable":
        return _external_erasure_scope_status(root, entry)
    if entry.get("status") != "passed":
        return False, "The evidence entry is deliberately marked blocked.", {}

    evidence_path = entry.get("evidence_path")
    if not _is_safe_evidence_path(root, evidence_path):
        return False, "The evidence path is missing, unsafe, or unavailable.", {}
    if not _is_iso_date(entry.get("updated_on")):
        return False, "The evidence date is missing, malformed, or in the future.", {}
    if not _is_current_validity(entry.get("valid_until")):
        return False, "The evidence is expired or has no valid expiry date.", {}

    for field in STABLE_EVIDENCE_REQUIREMENTS[evidence_name]:
        value = entry.get(field)
        if evidence_name == "independent_review" and field == "branch_protection_checked":
            if value is not True:
                return False, "The branch-protection check is not recorded as passed.", {}
            continue
        if evidence_name == "claude_clean_session" and field == "working_tree":
            if value != "unchanged":
                return False, "The clean-session evidence must record an unchanged working tree.", {}
            continue
        if evidence_name == "independent_review" and field == "review_url":
            if not _is_github_pull_request_url(value):
                return False, "The independent-review evidence needs an HTTPS GitHub pull-request URL.", {}
            continue
        if evidence_name == "external_erasure" and field == "evidence_ref":
            if not _is_opaque_evidence_reference(value):
                return False, "The erasure evidence reference must be an opaque upper-case identifier.", {}
            continue
        if not _is_short_text(value):
            return False, "The evidence entry is missing required structured details.", {}

    return True, "", {"evidence_path": str(evidence_path), "updated_on": str(entry["updated_on"])}


def _solo_maintainer_waiver_status(
    root: Path, entry: dict[str, Any]
) -> tuple[bool, str, dict[str, str]]:
    evidence_path = entry.get("evidence_path")
    if not _is_safe_evidence_path(root, evidence_path):
        return False, "The waiver evidence path is missing, unsafe, or unavailable.", {}
    updated_on = entry.get("updated_on")
    valid_until = entry.get("valid_until")
    if not _is_iso_date(updated_on) or not _is_current_validity(valid_until):
        return False, "The waiver date is malformed, in the future, or expired.", {}
    try:
        issued = date.fromisoformat(updated_on)
        expires = date.fromisoformat(valid_until)
    except (TypeError, ValueError):
        return False, "The waiver dates are malformed.", {}
    if (expires - issued).days > 90:
        return False, "The solo-maintainer waiver may not exceed 90 days.", {}

    required_text = ("waiver_owner", "waiver_acknowledgement", "review_url", "branch_protection_summary")
    if any(not _is_short_text(entry.get(field)) for field in required_text):
        return False, "The solo-maintainer waiver is missing required acknowledgement details.", {}
    if entry.get("waiver_acknowledgement") != "accepted-risk":
        return False, "The solo maintainer has not explicitly accepted the review risk.", {}
    if not _is_github_pull_request_url(entry.get("review_url")):
        return False, "The waiver needs an HTTPS GitHub pull-request URL.", {}
    public_review_days = entry.get("public_review_days")
    if isinstance(public_review_days, bool) or not isinstance(public_review_days, int) or public_review_days < 7:
        return False, "The release-critical pull request needs at least seven public review days.", {}
    unresolved_findings = entry.get("unresolved_critical_high")
    if (
        entry.get("ci_status") != "passed"
        or isinstance(unresolved_findings, bool)
        or not isinstance(unresolved_findings, int)
        or unresolved_findings != 0
    ):
        return False, "Required checks must pass with no unresolved critical or high findings.", {}
    if entry.get("independent_human_review") is not False:
        return False, "A waiver must accurately state that no independent human review occurred.", {}
    if entry.get("branch_protection_checked") is not True:
        return False, "Current branch protection must be checked and accurately documented.", {}

    return True, "", {
        "evidence_path": str(evidence_path),
        "updated_on": str(updated_on),
        "decision": "accepted-risk",
        "independent_human_review": "not-performed",
    }


def _external_erasure_scope_status(
    root: Path, entry: dict[str, Any]
) -> tuple[bool, str, dict[str, str]]:
    evidence_path = entry.get("evidence_path")
    if not _is_safe_evidence_path(root, evidence_path):
        return False, "The scope evidence path is missing, unsafe, or unavailable.", {}
    updated_on = entry.get("updated_on")
    valid_until = entry.get("valid_until")
    if not _is_iso_date(updated_on) or not _is_current_validity(valid_until):
        return False, "The scope review date is malformed, in the future, or expired.", {}
    try:
        issued = date.fromisoformat(updated_on)
        expires = date.fromisoformat(valid_until)
    except (TypeError, ValueError):
        return False, "The scope review dates are malformed.", {}
    if (expires - issued).days > 90:
        return False, "The no-connector scope review may not exceed 90 days.", {}
    if entry.get("scope") != "no-external-memory-store-connector":
        return False, "The no-connector scope marker is missing or unsupported.", {}
    if not _is_short_text(entry.get("reason")):
        return False, "The no-connector scope review needs a concise reason.", {}
    scope_text = _read(root / evidence_path).casefold()
    if "no external memory-store connector" not in scope_text:
        return False, "The linked scope evidence does not document that no connector ships.", {}
    provider_root = root / "forgeloop" / "providers"
    if provider_root.is_symlink():
        return False, "The provider directory is a symlink; scope cannot be verified.", {}
    if provider_root.is_dir() and any(path.is_file() for path in provider_root.rglob("*.py")):
        return False, "Provider implementation files exist; provider-specific erasure evidence is required.", {}

    return True, "", {
        "evidence_path": str(evidence_path),
        "updated_on": str(updated_on),
        "decision": "not-applicable",
        "external_memory_store_connector": "not-shipped",
    }


def _is_safe_evidence_path(root: Path, value: Any) -> bool:
    if not isinstance(value, str) or not value.startswith("docs/") or "\\" in value:
        return False
    candidate = (root / value).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return False
    return candidate.is_file()


def _is_iso_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value) <= datetime.now(timezone.utc).date()
    except ValueError:
        return False


def _is_current_validity(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value) >= datetime.now(timezone.utc).date()
    except ValueError:
        return False


def _is_short_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 240 and "\n" not in value and "\r" not in value


def _is_github_pull_request_url(value: Any) -> bool:
    if not _is_short_text(value):
        return False
    parsed = urlparse(value)
    return (
        parsed.scheme == "https"
        and parsed.netloc == "github.com"
        and not parsed.query
        and not parsed.fragment
        and bool(re.fullmatch(r"/[^/]+/[^/]+/pull/[1-9][0-9]*", parsed.path))
    )


def _is_opaque_evidence_reference(value: Any) -> bool:
    return isinstance(value, str) and bool(OPAQUE_EVIDENCE_REFERENCE_RE.fullmatch(value))


def _add(
    checks: list[dict[str, Any]],
    name: str,
    status: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> None:
    checks.append({"name": name, "status": status, "message": message, "details": details or {}})
