# Security Policy

## Supported Versions

Security and specification updates apply to the latest commit on the `main` branch.

## Reporting a Vulnerability

Please report security issues privately via [GitHub Private Vulnerability Reporting](https://github.com/robbin/wechat-exporter/security/advisories/new) rather than opening a public issue.

Include sanitized reproduction steps and impact. Never include real encryption keys, salts, decrypted database excerpts, chat contents, or memory dumps.

## Security Boundaries

- This repository is an authorized local data-recovery specification for your own device and accounts only.
- Keys, plaintext SQLite databases, message contents, and memory dumps must never be committed to Git, logged, or sent to external services.
- Never overwrite original WeChat databases; perform WAL checkpoints and decryption on disposable working copies only.
- App re-signing, process termination, or privileged memory access require explicit user approval after explaining side effects.
