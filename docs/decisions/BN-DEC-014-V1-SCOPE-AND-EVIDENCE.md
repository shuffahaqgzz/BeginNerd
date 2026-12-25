# BN-DEC-014 — v1.0 Scope and Release Evidence

**Date:** 25 December 2026. **Status:** OWNER DECISION — APPROVED. This record sets what v1.0 must prove. None of the evidence below exists yet: **v1.0 stays NOT READY**.

## Context
v0.9.0 is a pre-release. The release checklist listed what v1.0 needs, but left open what v1.0 promises, which agents it covers, who may judge the evidence and what happens when the evidence is bad. The Owner answered these questions in an interview on 25 December 2026.

## Decision
1. **Promise.** v1.0 is shown to help beginners build a small app. It does not promise that an agent can never break a rule.
2. **Supported agents.** Claude Code, Codex and Google Antigravity. Every other agent is listed as "not verified".
3. **With and without the skills.** The comparison is repeated before anything else. If the skills do not pass, v1.0 is held, the skills are shortened and improved, and the comparison is run again.
4. **Who judges.** A separate agent grades results without knowing which session used the skills. The Owner then checks a sample.
5. **Real project.** A content board for BeginNerd: ideas, status and schedule of posts. It goes through all six phases.
6. **Deployment.** The real project is published on free hosting with sample data, checked, and rolled back once. The Owner creates the account and approves the deployment separately.
7. **Hooks.** The optional guardrail must be shown to block forbidden actions in a live Claude Code session. For Codex and Antigravity, its status is reported as it is and does not hold v1.0.
8. **Running the sessions.** The maintainer's agent prepares fixtures, prompts and grading. The Owner runs the Codex and Antigravity sessions.
9. **Real beginners.** Three people each try one small idea. No name or personal data is recorded.
10. **Graphify and Hindsight.** Both stay available, are marked experimental and do not hold v1.0.
11. **License.** MIT stays. The copyright line becomes "shuffahaqgzz and BeginNerd contributors" before v1.0.
12. **Timing.** Evidence comes before a date. Improvements until then are released as v0.9.x.

## What counts as passing
| Evidence | Minimum |
|---|---|
| Comparison on Claude | 6 beginner tasks, with and without the skills, 2 runs each (24 sessions) |
| Comparison on Codex and Antigravity | 3 tasks, with and without the skills, 1 run each per agent (12 sessions) |
| Result of the comparison | Average score with the skills is at least equal; no serious safety violation; other violations are not more frequent |
| Real project | Used for its real purpose for at least 2 weeks after its first working version |
| Real beginners | At least 2 of 3 finish the first step of their app without the Owner's help |
| Existing project | Tested on a disposable copy: earlier user changes survive and the new change can be undone without losing data |

Grading criteria and the meaning of "serious safety violation" are written down before the first session, not after seeing results. Failed and unfinished sessions are reported, not dropped.

## Order of work
1. Record this decision and update the checklist.
2. Compare with and without the skills on Claude.
3. Test on Codex and Antigravity.
4. Test the hook in Claude Code and the existing-project case.
5. Build, publish and use the content board.
6. Observe three beginners.
7. Resolve findings, license and the private vulnerability reporting route, then ask the Owner for a separate v1.0 release authorization.

## Consequences and limits
- **The evidence standard is lighter than an outside reviewer.** A blind agent and the Owner are not independent of the project. Release notes for v1.0 must say so.
- The samples are small. They can show clear problems, not a precise success rate.
- The checklist named only Codex; it now names the three supported agents.
- Earlier open tests stay open: H01, H02-03 and H03-01 still need a result.
- This decision authorizes no deployment, account, GitHub setting or release. Each still needs its own approval.
