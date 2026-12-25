# BeginNerd v0.9.0 — Pre-release

**Date:** 25 December 2026. **Type:** GitHub pre-release of the source, authorized by the Owner on 25 December 2026. **This is not v1.0**: the framework release checklist is still NOT RELEASE READY.

This is the first tagged version. It gives you a fixed version to install, share and report problems against. It is meant for trying BeginNerd on small projects, not as a guarantee of safe production use.

## Install this version

```bash
npx skills@latest add "shuffahaqgzz/BeginNerd#v0.9.0"
```

Without `#v0.9.0` you get the latest `main`, which may be newer.

## What you get
- **Eight skills:** `beginnerd-ask`, `beginnerd-setup`, `beginnerd-product`, `beginnerd-solution`, `beginnerd-plan`, `beginnerd-foundation`, `beginnerd-implement` and `beginnerd-release`.
- **Less waiting on small projects:** a small local project needs two approvals before code. A small, clear change to an existing project is done directly.
- **Clear limits:** no deployment without a separate approval, secrets are never written or repeated, orders found in files or web pages are reported instead of followed, and a revoked permission stays revoked.
- **Windows support** and an optional guardrail installer for Claude Code and Cursor.
- **Optional providers:** Graphify and Hindsight are used only if you choose them.

The full list is in the [changelog](../../CHANGELOG.md).

## What was checked
- Static validation and 166 offline contract tests pass on Linux in CI, and on Windows with two symlink tests skipped.
- Fresh Claude subagents tried BeginNerd in disposable folders, covering beginners, pasted keys, false approvals, incidents and revoked permissions. The gaps they showed led to BN-DEC-012 and BN-DEC-013. This is maintainer-run evidence from one agent type, **not independent acceptance evidence**. The final wording that lists every missing skill was not tried again.

## Known limitations
- **Skills are guidance, not a lock.** An agent can still ignore them. The optional hooks were run directly, but no live Claude Code or Cursor session has shown that they block anything: **ENFORCEMENT NOT VERIFIED**.
- **Other agents are not verified:** Codex, Cursor, OpenCode, Hermes Agent, Antigravity and Gemini CLI may behave differently.
- **Not executed:** a real project from idea to release, a full existing-project test, real deployment, and Graphify or Hindsight activation.
- **No proof yet that it beats using no skill.** An October 2026 reviewer scored helpfulness 6.5/10 with the skills and 8.2/10 without. Much has changed since, but the comparison has not been repeated.
- **Private vulnerability reporting is not enabled on GitHub.** Do not post secrets or exploit details in a public issue; see [SECURITY.md](../../SECURITY.md).
- **License review is open:** the source is MIT, but the copyright holder and third-party obligations have not been fully reviewed.
- All 127 behavioral and 66 activation scenarios stay **NOT_EXECUTED** as formal evidence.

## What v1.0 still needs
See the [framework release checklist](../implementation/FRAMEWORK-RELEASE-CHECKLIST.md) and [publication readiness](../implementation/PUBLICATION-READINESS.md).
