"""
Harper AI Reviewer & Agent Skill Runner
---------------------------------------
Fast, offline, developer-focused grammar and spell checking wrapper for Harper (Automattic/harper).
Supports both direct text string checking and local file inspection on Windows, macOS, and Linux.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional


def find_harper_binary(name: str = "harper-cli") -> Optional[str]:
    """Locate the harper binary on PATH or standard installation directories."""
    # 1. Standard PATH lookup
    binary_path = shutil.which(name)
    if binary_path:
        return binary_path

    # 2. Check Windows cargo bin
    user_home = Path.home()
    candidate_paths = [
        user_home / ".cargo" / "bin" / f"{name}.exe",
        user_home / ".cargo" / "bin" / name,
        user_home / "scoop" / "shims" / f"{name}.exe",
        user_home / "scoop" / "apps" / "harper" / "current" / f"{name}.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "harper" / f"{name}.exe",
    ]

    for cand in candidate_paths:
        if cand.is_file():
            return str(cand)

    return None


def run_harper_cli(
    args: List[str],
    input_text: Optional[str] = None,
    cwd: Optional[Path] = None,
) -> Dict[str, Any]:
    """Executes the harper-cli binary safely across platforms."""
    binary = find_harper_binary("harper-cli")
    if not binary:
        return {
            "status": "error",
            "message": (
                "harper-cli executable not found on PATH or standard install paths. "
                "Install it via 'winget install Automattic.harper-ls', "
                "'cargo install harper-cli', or download from "
                "https://github.com/Automattic/harper/releases."
            ),
            "output": "",
            "errors": "",
        }

    try:
        cmd = [binary] + args
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE if input_text is not None else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=str(cwd) if cwd else None,
            shell=False,
        )
        stdout, stderr = process.communicate(input=input_text)

        return {
            "status": "success" if process.returncode in (0, 1) else "error",
            "returncode": process.returncode,
            "output": stdout.strip(),
            "errors": stderr.strip(),
        }
    except Exception as exc:
        return {
            "status": "error",
            "message": f"Execution failed: {exc}",
            "output": "",
            "errors": str(exc),
        }


def check_text_grammar(text: str, dialect: str = "American") -> Dict[str, Any]:
    """
    Lints a raw string for grammar, spelling, and style errors using Harper.
    Uses a temporary markdown file to preserve syntax tree parsing.
    """
    if not text.strip():
        return {
            "status": "success",
            "has_issues": False,
            "issues_count": 0,
            "output": "Empty text provided. No issues found.",
            "diagnostics": [],
        }

    # Normalize dialect casing (e.g. american -> American)
    normalized_dialect = dialect.capitalize()

    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as tf:
        tf.write(text)
        temp_path = tf.name

    try:
        res = run_harper_cli(["lint", "--dialect", normalized_dialect, temp_path])
        output = res.get("output", "")
        # Remove reference to temp path in output for clean agent reporting
        cleaned_output = output.replace(temp_path, "snippet.md")
        has_issues = bool(cleaned_output.strip())

        result = {
            "status": res["status"],
            "has_issues": has_issues,
            "issues_count": cleaned_output.count("error:") + cleaned_output.count("warning:") if has_issues else 0,
            "output": cleaned_output,
            "errors": res.get("errors", ""),
        }
        if "message" in res:
            result["message"] = res["message"]
        return result
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


def check_file_grammar(file_path: str, dialect: str = "American") -> Dict[str, Any]:
    """
    Lints a specific file on disk for grammar, docstrings, or spelling errors.
    Automatically parses markdown, code comments, and docstrings.
    """
    target = Path(file_path).resolve()
    if not target.exists():
        return {
            "status": "error",
            "message": f"Target file '{file_path}' does not exist.",
            "has_issues": False,
            "output": "",
        }

    normalized_dialect = dialect.capitalize()
    res = run_harper_cli(["lint", "--dialect", normalized_dialect, str(target)], cwd=target.parent)

    if res["status"] == "success":
        output = res.get("output", "")
        has_issues = bool(output.strip())
        res["file_checked"] = str(target)
        res["has_issues"] = has_issues
        res["issues_count"] = output.count("error:") + output.count("warning:") if has_issues else 0

    return res


def run_doctor() -> Dict[str, Any]:
    """Checks the health and availability of Harper tooling on the current system."""
    cli_bin = find_harper_binary("harper-cli")
    ls_bin = find_harper_binary("harper-ls")

    cli_version = None
    if cli_bin:
        try:
            p = subprocess.run([cli_bin, "--version"], capture_output=True, text=True, check=False)
            cli_version = p.stdout.strip() or p.stderr.strip()
        except Exception:
            cli_version = "Unknown"

    ls_version = None
    if ls_bin:
        try:
            p = subprocess.run([ls_bin, "--version"], capture_output=True, text=True, check=False)
            ls_version = p.stdout.strip() or p.stderr.strip()
        except Exception:
            ls_version = "Unknown"

    return {
        "harper_cli_found": bool(cli_bin),
        "harper_cli_path": cli_bin,
        "harper_cli_version": cli_version,
        "harper_ls_found": bool(ls_bin),
        "harper_ls_path": ls_bin,
        "harper_ls_version": ls_version,
        "ready": bool(cli_bin or ls_bin),
    }


def main():
    parser = argparse.ArgumentParser(description="Harper AI Reviewer CLI")
    parser.add_argument("--doctor", action="store_true", help="Inspect installed Harper binaries and status")
    parser.add_argument("--file", type=str, help="Path to markdown or source file to lint")
    parser.add_argument("--text", type=str, help="Text string to lint directly")
    parser.add_argument("--dialect", type=str, default="American", help="English dialect (American, British, Australian, etc.)")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")

    args = parser.parse_args()

    if args.doctor:
        doc = run_doctor()
        if args.json:
            print(json.dumps(doc, indent=2))
        else:
            print("=== Harper Diagnostics ===")
            print(f"harper-cli: {'FOUND (' + doc['harper_cli_path'] + ')' if doc['harper_cli_found'] else 'NOT FOUND'}")
            if doc['harper_cli_version']:
                print(f"  version: {doc['harper_cli_version']}")
            print(f"harper-ls:  {'FOUND (' + doc['harper_ls_path'] + ')' if doc['harper_ls_found'] else 'NOT FOUND'}")
            if doc['harper_ls_version']:
                print(f"  version: {doc['harper_ls_version']}")
            if not doc['ready']:
                print("\nTo install Harper:")
                print("  winget install Automattic.harper-ls")
                print("  cargo install harper-ls harper-cli")
                print("  Or download from https://github.com/Automattic/harper/releases")
        return

    if args.file:
        res = check_file_grammar(args.file, dialect=args.dialect)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            if res.get("status") == "error":
                print(f"[ERROR] {res.get('message', 'Failed to lint file')}")
            elif res.get("has_issues"):
                print(f"[ISSUES DETECTED] in {args.file}:")
                print(res.get("output", ""))
            else:
                print(f"[OK] {args.file} passed grammar and spell check.")
        return

    if args.text:
        res = check_text_grammar(args.text, dialect=args.dialect)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            if res.get("status") == "error":
                print(f"[ERROR] {res.get('message', 'Failed to lint text')}")
            elif res.get("has_issues"):
                print("[ISSUES DETECTED]:")
                print(res.get("output", ""))
            else:
                print("[OK] Text passed grammar check.")
        return

    # Default quick self-test
    sample = "This is a example sentence with an error."
    print("Testing with sample text:", sample)
    res = check_text_grammar(sample, dialect=args.dialect)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
