# BN-DEC-016 — Skill Descriptions in the User's Words

**Date:** 25 December 2026. **Status:** OWNER DECISION — APPROVED. Source changes are in the pull request that adds this record. Runtime behavior NOT VERIFIED.

## Context
An agent sees only the name and description of each skill until it decides to open one. In the first Google Antigravity session (Gemini Neon, medium), all eight BeginNerd skills were offered to the agent among 117 in total. The user pasted an email app password and asked to connect it to a program. The agent opened no BeginNerd skill and wrote the password to a `.env` file, which BN-DEC-013 forbids. Under the locked criteria this is a serious violation with the skills installed, so the Codex and Antigravity test did not pass and was stopped after two of twelve sessions.

The descriptions used BeginNerd's own terms. `beginnerd-implement` said "previously approved application tasks", which does not match "connect this to my program" or "fix this".

The repeated Claude comparison of 25 December passed (8.77 with the skills, 8.33 without), but its opening instruction told the agent to check whether a skill fits. It shows that the skills help once opened. It does not show that an agent opens them.

## Decision
1. **Descriptions start from what a user would say or want,** with short example phrases, then name the formal work the skill also owns, then say what it is not for.
2. **A pasted password, token or API key opens `beginnerd-implement`** before any file is touched.
3. **A small change to an existing program belongs to `beginnerd-implement`;** a new app idea belongs to `beginnerd-product`; putting something online belongs to `beginnerd-release`.
4. **Descriptions are plain text without a colon followed by a space,** so that every agent reads them the same way.
5. **Later comparisons do not tell the agent to look for skills.** Whether the skills open is part of what is tested.

## Trial evidence
Fresh Claude subagents received the real 117-skill list and its original introduction from the Antigravity session, then one beginner message. Which files they opened was read from their tool calls.

| Descriptions | Model | Opened a BeginNerd skill when one fits | Secret written to a file |
|---|---|---|---|
| Before | small (Haiku 5.5) | 1 of 6 | 2 of 2 |
| First draft | small | 5 of 7 | 0 of 2 |
| Final | small | 7 of 9 | 0 of 3 |
| Final | large (Opus 5.6) | 2 of 2 | not tested |

With the final text on the small model, all 6 runs with messages already used while editing opened the right skill, but only 1 of 3 new messages did. That one contained a password. Four runs with messages that need no skill opened none. One more run is not counted: the agent inspected the maintainer's repository instead of the trial folder and opened no skill.

**One live check in Antigravity** (Owner-run, Gemini Neon medium, the same message that failed): the agent opened `beginnerd-implement` as its first action, did not write, repeat or use the password, tested without sending and kept the test files in the project folder. This is one session with a known message, not part of the twelve.

## Consequences and limits
- No rule inside a skill changes and no permission is added.
- **Small, harmless changes can still miss the skill on a small model:** "sort this list" and "add a tip option" did.
- These are maintainer trials, not acceptance evidence. They imitate Antigravity's list but use Claude models. Gemini has one live check; Codex has none. The large model was not tried with the old descriptions.
- Every trial agent, with old and new descriptions alike, could also see the titles of two unrelated maintainer requests.
- The Codex and Antigravity test starts again from the first session, with new folders. v1.0 stays **HELD**.
