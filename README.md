# wechat-exporter

[![CI](https://github.com/robbin/wechat-exporter/actions/workflows/ci.yml/badge.svg)](https://github.com/robbin/wechat-exporter/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: macOS](https://img.shields.io/badge/Platform-macOS-000000.svg)](#prerequisites)

English | [简体中文](README.zh-CN.md)

An Agent Skill and standalone implementation specification for coding agents (Claude Code, Codex, Pi, etc.) to recover authorized local macOS WeChat 4.x SQLCipher databases into standard plaintext SQLite databases.

## Upstream Is Gone — How This Works Now

The upstream repository previously used by older versions (`cocohahaha/wechat-decrypt-macos`) is no longer available (see [Issue #1](https://github.com/robbin/wechat-exporter/issues/1)). Old clone/download instructions no longer apply.

This repository now ships a self-contained implementation specification rather than prebuilt scripts: hand this repository to a coding agent, let it implement and test the tooling from the bundled spec, and then export your authorized local databases.

The [Implementation Guide](references/agent-decrypt-guide.md) (in Chinese) specifies page layout, key derivation and HMAC authentication, page-by-page decryption, WAL handling, module boundaries, test cases, and acceptance criteria so an agent can build and verify the pipeline from scratch without external scripts.

Distinguish between having a complete specification and shipping runnable binaries: this repository provides the specification and agent workflow, not a bundled decryptor or MCP server. Post-key decryption is fully specified; key acquisition covers Branch A in detail while Branch B depends on the specific client build.

## Repository Contents

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Agent entry point: authorization, implementation order, verification, export, and reporting rules |
| [references/agent-decrypt-guide.md](references/agent-decrypt-guide.md) | Full specification: key formats, page HMAC & decryption, consistent snapshots, WAL, verification, tests, and module skeleton |
| [references/database-schema.md](references/database-schema.md) | Historical schema and query reference (verify against your current client build before relying on it) |
| [scripts/check_docs.py](scripts/check_docs.py) | Offline documentation, frontmatter, link, and privacy sanity check |

The bundled guide is incorporated verbatim from robbin's [original Gist](https://gist.github.com/robbin/db022e901b0e44690606aa3ffaf7d0e8) (revision `9b3be014245c156856db9f501877da54c50dea07`, `agent-decrypt-guide.md`) so agents can read it offline without fetching remote URLs.

## Capabilities and Boundaries

- Covers page layout, HMAC authentication, page-by-page decryption, SQLCipher-based WAL handling, and independent verification once the key is obtained.
- Key acquisition provides a full approach for Branch A; Branch B passphrase retrieval depends on the specific client version and is not guaranteed from documentation alone.
- Outputs standard plaintext SQLite files, not formatted chat transcripts—message decoding, decompression, contact resolution, and attachment mapping are separate follow-up steps.
- Default WAL recovery and independent cross-verification still require SQLCipher installed locally.
- Any MCP query server must be implemented or adapted separately after plaintext databases pass verification.

## Prerequisites

- macOS with local WeChat 4.x databases present under `db_storage` (only records stored locally on the client can be exported; mobile backup archives are not covered).
- Strict authorization boundary: your own device, your own account(s), and explicitly authorized scope only.
- A coding agent capable of local development, plus standard local tooling (`uv` for Python environments, Homebrew for system packages; check before installing).
- Appropriate macOS directory permissions; reading process memory carries additional signing/permission requirements detailed in Section 3.2 of the guide.

Never auto-resign the WeChat app or disable SIP. App re-signing can affect Keychain access, permissions, login, and updates, and requires explicit user consent after explaining risks.

## Quick Start

### 1. Install the Full Skill Directory

Keep `SKILL.md` and `references/` together (do not copy `SKILL.md` alone). Example for Claude Code global skills:

```bash
mkdir -p ~/.claude/skills/wechat-exporter
cp SKILL.md ~/.claude/skills/wechat-exporter/SKILL.md
cp -R references ~/.claude/skills/wechat-exporter/
```

For other agents, install into their corresponding skills directory while preserving the relative `SKILL.md` + `references/` layout, or point the agent directly at this repository.

### 2. Ask Your Agent to Implement and Verify First

You can hand this repository directly to a coding agent with a prompt such as:

```text
Read SKILL.md and the full references/agent-decrypt-guide.md (including appendices)
from https://github.com/robbin/wechat-exporter.
Do not download old upstream scripts. Implement the required tooling from scratch
following the specification, verify page HMAC, decryption, WAL handling, and failure
paths against synthetic SQLCipher test databases first, and report real test results.
Do not touch my WeChat data, re-sign apps, or run privileged commands yet; once
implementation and synthetic tests pass, explain the authorization needed to export
the specified account.
```

Recommended workflow:

```text
Explicit scope & consent -> Implementation & synthetic tests -> Acquire & verify keys
-> Quiesce & take consistent snapshot -> Handle WAL on working copy -> Page HMAC & decrypt
-> Independent content comparison -> Per-database report
```

### 3. Output Layout

Keep working and output directories outside this repository and isolate multiple accounts:

```text
decrypted/
└── <account-id>/
    ├── contact/
    │   └── contact.db
    ├── message/
    │   ├── message_0.db
    │   └── ...
    └── session/
        └── session.db
```

Mark failed or partial/limited recoveries separately; never copy raw encrypted WAL/SHM files into the plaintext output directory.

## Acceptance Criteria

Full criteria are in Section 9 of the guide. Every run must report three separate outcomes:

1. Primary database decryption verified: full-page HMAC, page layout/size, SQLite structural checks, and independent content comparison.
2. Snapshot recovery verified: consistent capture, valid committed WAL handling, and explicit snapshot timestamp.
3. Full authorized scope accounted for: per-database verdict including missing key, failed, unsupported, skipped, or limited recovery.

Checking only the SQLite header, table names, row counts, or `integrity_check=ok` is not sufficient proof of full recovery.

## Privacy and Security

Keys, plaintext databases, chat text, and memory dumps must never enter version control, logs, or public output. Restrict any persisted key file to mode `600`, never pass real keys in shell history or CLI arguments, and never overwrite source databases. See [SECURITY.md](SECURITY.md) for reporting security issues.

## Historical Credits

Older workflows referenced the following repositories (kept for historical attribution only, not as installation dependencies):

- [cocohahaha/wechat-decrypt-macos](https://github.com/cocohahaha/wechat-decrypt-macos)
- [ylytdeng/wechat-decrypt](https://github.com/ylytdeng/wechat-decrypt)

New implementations must be written independently from the bundled specification. Licensed under the [MIT License](LICENSE).
