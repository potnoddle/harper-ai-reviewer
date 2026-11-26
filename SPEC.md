# Technical Specification: Harper AI Reviewer & Agent Skill Architecture

## 1. System Overview

Harper is an open-source, privacy-first grammar and spell-checking engine optimized for developers. This specification details the execution architecture for integrating `harper-ls` and `harper-cli` into local AI agent tooling (`Antigravity Agent Skills`) and developer workflows.

```
┌─────────────────────────────────────────────────────────┐
│               AI Agent / Antigravity Execution          │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│             Python Wrapper (`harper_skill.py`)          │
├────────────────────────────┬────────────────────────────┤
│   `check_text_grammar`     │    `check_file_grammar`    │
└──────────────┬─────────────┴──────────────┬─────────────┘
               │ (Temp File / STDIN)        │ (Target File Path)
               ▼                            ▼
┌─────────────────────────────────────────────────────────┐
│              Harper CLI Engine (`harper-cli`)           │
├─────────────────────────────────────────────────────────┤
│ - AST Code/Docstring/Markdown Parser                    │
│ - Local WASM/Rust Linter Rules                          │
│ - Shared Workspace Dictionary (`.harper-dictionary.txt`) │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
              [ Diagnostic Output / JSON Payload ]
```

---

## 2. Component Protocols

### 2.1 Snippet Linting Protocol (`check_text_grammar`)
* **Input Vector:** UTF-8 raw text string via temporary markdown file or STDIN.
* **CLI Invocation:** `harper-cli lint --dialect <Dialect> <temp_file>`
* **Execution Latency Goal:** $< 15\text{ms}$ per 1,000 words.
* **Dialect Normalization:** Capitalized string (`American`, `British`, `Australian`, `Canadian`, `Indian`).

### 2.2 Local File Linting Protocol (`check_file_grammar`)
* **Input Vector:** Relative or absolute path to markdown (`.md`), documentation, or code file (`.py`, `.ts`, `.rs`, `.js`).
* **CLI Invocation:** `harper-cli lint --dialect <Dialect> <file_path>`
* **AST Parsing:** Automatically skips code syntax (variable names, control structures) while extracting and parsing docstrings, Markdown headings, body text, and line comments.

### 2.3 Diagnostic Reporting
Returns structured JSON data:
- `status`: `"success"` | `"error"`
- `has_issues`: `true` | `false`
- `issues_count`: integer count of reported errors and warnings
- `output`: raw line-by-line linter diagnostics with file, line, and column markers
- `errors`: stderr content if any

---

## 3. Workspace Dictionary & Configuration

Harper uses line-separated plain-text dictionary files rather than arbitrary TOML arrays:

### 3.1 Workspace Dictionary (`.harper-dictionary.txt`)
Contains domain-specific terminology, technical acronyms, and product names (one per line, case-sensitive):
```
Antigravity
Automattic
GraphQL
Jekyll
LSP
OAuth
Optimizely
Substack
VSCode
docstring
```

### 3.2 Editor & LSP Configuration (`.vscode/settings.json`)
```json
{
  "harper.path": "harper-ls",
  "harper.linters": {
    "SpellCheck": true,
    "SpelledNumbers": false,
    "AnA": true,
    "SentenceCapitalization": true,
    "RepeatedWords": true
  },
  "harper-ls": {
    "dialect": "American",
    "workspaceDictPath": ".harper-dictionary.txt"
  }
}
```

---

## 4. Verification & Testing Protocol

Agents and automated pipelines must verify tool health prior to linting tasks:
1. **Binary Check:** Run `python harper_skill.py --doctor` to verify binary presence and versions.
2. **Deterministic Error Check:** Lint a test sentence with known grammar error (`"This is a example."`) and verify `AnA` rule triggers diagnostic output.
3. **Clean File Verification:** Lint a known valid Markdown file and confirm `has_issues == false`.
