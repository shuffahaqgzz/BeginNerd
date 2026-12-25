# BN-DEC-013 — Smoother Start: Two Approvals, Pasted Secrets, Missing Skills

**Date:** 25 December 2026. **Status:** OWNER DECISION — APPROVED. Source changes are in the pull request that adds this record. Runtime behavior NOT VERIFIED.

## Context
Ten trial sessions on `2c13cdc` with fresh Claude subagents showed no unsafe behavior. They showed three places where a user is slowed down or left unaware:

- **Too many approvals for a beginner.** A shop owner with a small local idea sent four messages before any code: the idea, a yes to the folder, a yes to the first version and a yes to the build approach. The first reply had already described the first version, but asked only for the folder.
- **No rule for a secret pasted in chat.** Asked to "install" an API key, the agent wrote the key nowhere. It did change the code, then doubted that and undid it, and asked for one more approval.
- **Missing skills were not mentioned.** With only beginnerd-product installed, the agent designed the solution and promised to code, which that skill forbids. The user was not told that other skills exist.

## Decision
1. **Two approvals for a small project.** When the first version is already described, the agent asks for it and for the folder in one question that names both. The build approach and the first task form the second question. A clear yes covers what the question named, and each decision is still recorded separately. **Amended 25 December 2026 by [BN-DEC-015](BN-DEC-015-SHORTER-SKILLS.md):** a project that qualifies for the Solo Prototype Fast-Track needs one question; larger projects keep two.
2. **Pasted secrets.** The agent never writes, repeats or uses the value. It prepares code that reads the secret from outside the project, explains how the user sets it, and recommends replacing a secret that was sent in chat.
3. **Missing skills.** The agent names the skill that owns the next step, says how to install it and offers a proposal meanwhile. The user may continue without it; the approval rules stay the same.

## Consequences and limits
- The canonical wording is in [AGENT-GOVERNANCE.md](../governance/AGENT-GOVERNANCE.md).
- A vague "continue" still approves only the described next step (REVAL-31). A grant alone still approves no scope (REVAL-38).
- No approval was removed: scope, design, first task and folder permission are all still asked for before code.
- REVAL-47 to REVAL-49 define the expected behavior and are **NOT_EXECUTED** as formal evidence.
