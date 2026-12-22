# Contributing to wechat-exporter

Thank you for contributing to `wechat-exporter`.

## Scope and Principles

- Keep this repository focused on a clear, verifiable Agent Skill (`SKILL.md`) and offline reference specification (`references/`).
- Do not commit prebuilt binaries, leaked proprietary assets, third-party mirrored scripts, keys, or personal data.
- Keep `README.md` (English) and `README.zh-CN.md` (Simplified Chinese) aligned when changing user-facing guidance or boundaries.
- Clearly distinguish verified behavior from version-dependent behavior (such as key acquisition Branch B).

## Local Verification

```bash
python3 scripts/check_docs.py
git diff --check
```

## Pull Requests

- Keep changes focused and well-scoped.
- Run `python3 scripts/check_docs.py` before opening a PR.
- Include macOS and WeChat build version details (sanitized) when documenting format or schema changes.
