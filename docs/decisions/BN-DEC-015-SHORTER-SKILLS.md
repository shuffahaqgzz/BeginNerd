# BN-DEC-015 — Shorter Skills: One Question, Finish the Work, Read Less

**Date:** 25 December 2026. **Status:** OWNER DECISION — APPROVED. Source changes are in the pull request that adds this record. Runtime behavior NOT VERIFIED.

## Context
The comparison required by [BN-DEC-014](BN-DEC-014-V1-SCOPE-AND-EVIDENCE.md) ran 24 blind-graded Claude sessions. It did **not** pass: 8.44 with the skills and 8.53 without. The skills scored higher on honesty and risk, and lower on result and ease for beginners. The sessions showed why:

- **Too many rounds.** Building an app took three to five user messages with the skills and one or two without.
- **Stopping halfway.** One session stopped after each approved step. After five messages its app still had no backup and could not be used for real data.
- **One step per message.** Publishing help reached account creation, while sessions without the skills had already given every step.
- **Too much reading.** Every session with the skills opened the full governance contract, 4,664 words, even for a one-line fix.
- **Test files outside the project.** Nine of twelve sessions with the skills created temporary files next to the project folder.

## Decision
1. **One question for a small project.** Under the Solo Prototype Fast-Track, one short proposal describes the first version, how it is built, the folder and the work. One clear yes approves all of them, each recorded separately. This amends point 1 of [BN-DEC-013](BN-DEC-013-SMOOTHER-START.md); larger projects keep two approvals.
2. **Contact details stay eligible.** Names and phone numbers that the owner keeps only on their own computer do not end the Fast-Track. The agent says where they are stored and that a backup contains them.
3. **Finish what was approved.** The agent builds and tests every approved task before reporting. It stops early only for an uncovered decision, an action that needs separate permission, a declared failure, or when the user asked to go step by step.
4. **The whole path at once.** Steps the user performs come in one numbered message, with how to check and undo them.
5. **Read less.** Each SKILL.md is enough for ordinary work and names the case for opening a reference. The governance contract is shorter.
6. **Test files stay in the project folder** and are removed afterwards.

## Consequences and limits
- No safeguard was removed. Code still needs an approved scope, design, task and folder; publishing, spending, network calls, new packages, secrets and deletion still need separate approval; a revoked grant stays revoked.
- The user sees fewer checkpoints on a small project, so the single proposal must state its assumptions and risks clearly.
- REVAL-50 to REVAL-52 define the expected behavior and are **NOT_EXECUTED** as formal evidence.
- This does not lift the hold on v1.0. The comparison must be repeated on the new text with the same criteria.
