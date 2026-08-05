#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib


REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_ENV = Path.home() / ".reasonix" / ".env"
SOURCE_HOME = str(Path.home())


def repository_text() -> dict[Path, str]:
    result: dict[Path, str] = {}
    for path in REPO_ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            result[path] = path.read_text(errors="ignore")
    return result


def scan_secrets(texts: dict[Path, str]) -> list[str]:
    issues: list[str] = []
    home_hits = [str(path.relative_to(REPO_ROOT)) for path, text in texts.items() if SOURCE_HOME in text]
    if home_hits:
        issues.append(f"Local home path found in {home_hits}")

    if SOURCE_ENV.exists():
        for line in SOURCE_ENV.read_text(errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            if len(value) < 8:
                continue
            hits = [str(path.relative_to(REPO_ROOT)) for path, text in texts.items() if value in text]
            if hits:
                issues.append(f"Value from environment variable {key.strip()} found in {hits}")

    patterns = {
        "GitHub token": r"\b(?:ghp|gho|github_pat)_[A-Za-z0-9_]{20,}",
        "Bearer token": r"(?i)\bbearer\s+[A-Za-z0-9._~-]{20,}",
        "OpenAI-style key": r"\bsk-[A-Za-z0-9_-]{20,}",
        "WeChat identity": r"[A-Za-z0-9_-]{8,}@im\.wechat\b",
        "Reasonix session path": r"/Users/[^/\"'\s]+/\.reasonix/projects/[^\"'\s]+/sessions/[^\"'\s]+\.jsonl",
        "Local hostname email": r"\b[^@\s]+@[^@\s]+\.lan\b",
        "MAC address": r"(?i)(?<![0-9a-f])(?:[0-9a-f]{2}:){5}[0-9a-f]{2}(?![0-9a-f])",
    }
    for label, pattern in patterns.items():
        hits = [str(path.relative_to(REPO_ROOT)) for path, text in texts.items() if re.search(pattern, text)]
        if hits:
            issues.append(f"{label} pattern found in {hits}")
    return issues


def validate_config() -> list[str]:
    issues: list[str] = []
    config = tomllib.loads((REPO_ROOT / "config" / "config.toml").read_text())

    def walk(value: object, path: str = "") -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                child_path = f"{path}.{key}" if path else key
                sensitive = re.search(
                    r"(?i)(api[_-]?key|token|secret|password|authorization|account_id|remote_id|session_id|created_at|updated_at)$",
                    key,
                )
                if sensitive and not key.endswith("_env") and isinstance(child, str) and child != "__REDACTED__":
                    issues.append(f"Unredacted sensitive config key: {child_path}")
                identity_list = key == "users" or key.endswith("_users")
                if identity_list and isinstance(child, list):
                    unredacted = [item for item in child if isinstance(item, str) and item != "__REDACTED__"]
                    if unredacted:
                        issues.append(f"Unredacted identity list: {child_path}")
                walk(child, child_path)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, f"{path}[{index}]")

    walk(config)
    return issues


def validate_manifest() -> list[str]:
    issues: list[str] = []
    for line in (REPO_ROOT / "MANIFEST.sha256").read_text().splitlines():
        expected, relative = line.split("  ", 1)
        actual = hashlib.sha256((REPO_ROOT / relative).read_bytes()).hexdigest()
        if actual != expected:
            issues.append(f"Checksum mismatch: {relative}")
    return issues


def validate_restore() -> list[str]:
    with tempfile.TemporaryDirectory(prefix="reasonix-backup-test-") as temp_home:
        environment = os.environ.copy()
        environment["HOME"] = temp_home
        subprocess.run([str(REPO_ROOT / "scripts" / "restore.sh")], check=True, env=environment, capture_output=True)
        restored = Path(temp_home) / ".reasonix"
        required_files = [
            restored / "memory" / "global" / "MEMORY.md",
            restored / "config.toml.restored",
        ]
        required_directories = [restored / "agent-prompts"]
        return [f"Restore output missing: {path}" for path in required_files if not path.is_file()] + [
            f"Restore output missing: {path}" for path in required_directories if not path.is_dir()
        ]


def main() -> int:
    texts = repository_text()
    issues = scan_secrets(texts) + validate_config() + validate_manifest() + validate_restore()
    if issues:
        print("BACKUP_VALIDATION_FAILED")
        for issue in issues:
            print(f"- {issue}")
        return 1

    mcp_count = sum(
        1
        for line in (REPO_ROOT / "config" / "mcp-list.txt").read_text().splitlines()
        if re.match(r"^[-_A-Za-z0-9]+\s+\((?:stdio|http)\)", line)
    )
    print("BACKUP_VALIDATION_OK")
    print(f"FILES_SCANNED={len(texts)}")
    print(f"MCP_SERVICES={mcp_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
