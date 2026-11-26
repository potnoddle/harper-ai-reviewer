---
name: harper-reviewer
description: Fast, offline, developer-focused grammar and spell checking for Markdown, docstrings, and code comments powered by Automattic Harper.
---

# Harper Reviewer - Grammar & Spell Checking Skill

Fast, privacy-first grammar and spelling validation for technical documentation, blog posts, code comments, and docstrings using the **Harper** (`Automattic/harper`) engine.

## Overview

Unlike general-purpose linters, Harper is designed from the ground up for software developers:
- **AST-Aware**: Ignores code syntax, variables, and keywords; parses Markdown prose, docstrings, and inline code comments.
- **Offline & Private**: Runs 100% locally via compiled native Rust binaries without sending text to third-party cloud APIs.
- **Sub-10ms Latency**: Ultra-fast linting suitable for pre-commit verification or pre-publish reviews.

---

## Prerequisites

Harper Language Server or CLI must be installed:

```powershell
# Windows (winget):
winget install Automattic.harper-ls

# Cargo (Rust):
cargo install harper-ls harper-cli

# macOS / Linux (Homebrew):
brew install automattic/tap/harper-ls harper-cli
```

---

## Tool Interface

The skill is executed via `harper_skill.py`.

### 1. Check a Local File

```powershell
python C:\Projects\harper-ai-reviewer\harper_skill.py --file path/to/document.md --dialect American
```

### 2. Check Raw Text Snippet

```powershell
python C:\Projects\harper-ai-reviewer\harper_skill.py --text "This is a example sentence." --dialect American
```

### 3. Machine-Readable JSON Mode

```powershell
python C:\Projects\harper-ai-reviewer\harper_skill.py --file path/to/document.md --json
```

---

## Diagnostic Output Schema

When issues are detected, the response provides structured diagnostic status:

```json
{
  "status": "success",
  "file_checked": "path/to/document.md",
  "has_issues": true,
  "issues_count": 1,
  "output": "path/to/document.md:12:15: error: Did you mean 'an' instead of 'a'?",
  "errors": ""
}
```

---

## Agent Guidelines

1. **Pre-Publish Linting**: Before committing or publishing articles under `_posts/` or `DraftMaterial/`, run `harper_skill.py --file <file>` to catch spelling and grammar issues.
2. **False Positives**: Add project-specific or technical terminology to `.harper-dictionary.txt` rather than disabling lint rules.
