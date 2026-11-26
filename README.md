# 📝 Harper AI Reviewer & Agent Skill

A light, fast, and privacy-focused grammar checker powered by **[Harper](https://github.com/Automattic/harper)** (by Automattic & Elijah Potter). This project integrates Harper into **VS Code** and exposes it as an **Antigravity / AI Agent Skill** for real-time document, blog post, and codebase linting.

Harper is built specifically for developers, parsing Markdown, code comments, docstrings, and commit messages with minimal false positives while ignoring code syntax.

---

## 🚀 Key Features

* **Cross-Platform:** Native support for **Windows**, **macOS**, and **Linux**.
* **Developer-Focused AST:** Ignores code syntax while checking comments, docstrings, and Markdown prose.
* **100% Offline & Private:** All grammar checking runs locally via compiled Rust/WASM binaries—zero external telemetry or cloud dependencies.
* **Antigravity / Agent Skill:** Exposes structured grammar and spell checking to AI agents before committing or publishing.
* **VS Code Native:** Seamless LSP (Language Server Protocol) integration with instant in-editor diagnostics and quick-fixes.

---

## 🛠️ Installation

### 1. VS Code Extension (All Platforms)

Search for **Harper** by Elijah Potter in the VS Code Marketplace, or install via terminal:

```bash
code --install-extension elijah-potter.harper
```

### 2. Native CLI & Language Server (`harper-ls` / `harper-cli`)

#### 🪟 Windows

* **Winget (Fastest for Language Server):**
  ```powershell
  winget install Automattic.harper-ls
  ```

* **Cargo (Rust):**
  ```powershell
  cargo install harper-ls harper-cli
  ```

* **Pre-compiled Binaries:**
  Download the latest release archive (`harper-cli-x86_64-pc-windows-msvc.zip` / `harper-ls-x86_64-pc-windows-msvc.zip`) directly from [Harper Releases](https://github.com/Automattic/harper/releases) and place the binaries in your system `PATH` or `%USERPROFILE%\.cargo\bin\`.

#### 🍎 macOS / 🐧 Linux

```bash
# Via Homebrew
brew install automattic/tap/harper-ls harper-cli

# Via Cargo
cargo install harper-ls harper-cli
```

---

## 🔌 VS Code Configuration

Add this configuration to your workspace `.vscode/settings.json` to configure rules and point Harper to the local project dictionary:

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

## 🤖 Antigravity / Agent Skill Usage

The agent skill is powered by `harper_skill.py`.

### Diagnostics & Health Check

```powershell
python harper_skill.py --doctor
```

### Checking a Document or Post

```powershell
python harper_skill.py --file _posts/2026-10-25-my-post.md --dialect American
```

### Checking Raw Snippets / Machine JSON

```powershell
python harper_skill.py --text "This is a example." --json
```

---

## 📖 Custom Vocabulary (`.harper-dictionary.txt`)

Store domain words, library names, and jargon in `.harper-dictionary.txt` (one word per line, case-sensitive):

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

---

## 📄 License & Credits

* **Core Engine:** Built by Elijah Potter and [Automattic](https://github.com/Automattic/harper) under the Apache-2.0 License.
