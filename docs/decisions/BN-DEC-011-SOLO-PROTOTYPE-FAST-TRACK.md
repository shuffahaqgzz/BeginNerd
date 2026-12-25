# BN-DEC-011 — Solo Prototype Fast-Track

**Date:** 25 December 2026. **Status:** OWNER DECISION — APPROVED. The source text was merged earlier in [PR #25](https://github.com/shuffahaqgzz/BeginNerd/pull/25) (squash `355008b`); this record adds the Owner's approval. Runtime behavior NOT VERIFIED.

## Context
The full set of phase documents and readiness reviews is more than a person needs for a small project that only they will use. PR #25 added a leaner path to the skills, but the decision register had no entry for it.

## Decision
The Owner approved Fast-Track as an official BeginNerd path on these terms:

1. **When it applies.** All of these are true: one user, local only, no sign-in, no sensitive or payment data and no hosted release.
2. **What gets smaller.** Product scope, brief design choices and the first task may live in one lean `PRODUCT.md`. Open decisions are grouped into one plain-language question per phase, and formal readiness reviews are skipped unless requested.
3. **What stays the same.** The five-line Project safety baseline, explicit scope, design and task approval, all four coding prerequisites before the first code write, sticky grant revocation, real test evidence and separate release authorization.
4. **When it ends.** As soon as one condition stops being true or another person takes over work. The agent names the condition that changed and continues on the full track. A request to go faster does not extend Fast-Track.

## Consequences and limits
- The canonical wording is in [PHASE-USAGE-CYCLES.md](../workflows/PHASE-USAGE-CYCLES.md). A contract test keeps the conditions identical in the skills and guides.
- No skill, phase or workflow is added, and phase ownership does not change. The 32 workflow responsibilities are unchanged.
- REVAL-39 and REVAL-40 define the expected behavior and are **NOT_EXECUTED**. One informal session on the earlier P3 wording is not acceptance evidence.
- A change to the conditions or to what stays the same needs a new Owner decision.
