# BeginNerd Framework v1.0 — Source & Runtime Release Checklist

**Status:** NOT RELEASE READY. This is not a new SDLC quality gate; it reconciles actual verification needed for public software distribution. The scope, supported agents, passing criteria and order of work for v1.0 are set by [BN-DEC-014](../decisions/BN-DEC-014-V1-SCOPE-AND-EVIDENCE.md).

| Dimension | Acceptance evidence | Current |
|---|---|---|
| 8 skill source | SKILL.md valid, references/assets self-contained, generated snapshot parity | PR #13 post-merge CI PASS; current hardening revision requires its own checks |
| 32 workflow boundaries | Correct routing, no owner overlap, approval behavior | DESIGN APPROVED, runtime NOT EXECUTED |
| Beginner guidance | Contextual Learning, first-use guidance interview, appropriate routing | PARTIAL |
| G1 Product | H02-03 actionable constraints retest and H01/H03 negative/authorized write coverage | PARTIAL / NOT ACCEPTED |
| G2 Solution | Real requirement→design→security/cost decision and G2 check | NOT EXECUTED |
| Phase 3 Planning | Approved Work Structure Agreement, vertical slices, DoR/DoD/test strategy | NOT EXECUTED |
| Phase 4 Foundation | Installed versions and runtime; permissions in Claude Code, Codex and Antigravity; selected Graphify/Hindsight integrations only if opted in (otherwise N/A) | NOT EXECUTED |
| Phase 5 Implementation | Approved tasks, QA tests, no unauthorized task split, recovery attempts | NOT EXECUTED |
| Phase 6 Release/Ops | Separately authorized deployment, actual smoke, monitoring and lifecycle | NOT EXECUTED |
| With and without skills | Blind-graded comparison that meets the BN-DEC-014 criteria; a failed comparison holds v1.0 | Claude: first run FAILED (8.44 with, 8.53 without), repeat after BN-DEC-015 PASSED (8.77 with, 8.33 without). Codex and Antigravity: first run FAILED; second run met the numbers (8.20 with, 7.34 without) but is NOT RECORDED AS PASSED because Codex permissions differed between sessions. v1.0 HELD |
| Real beginners | Three people try one small idea; at least two finish the first step without the Owner's help | NOT EXECUTED |
| Live hook | Forbidden actions blocked in a live Claude Code session; status reported for Codex and Antigravity | Claude Code 2.1.355 on Windows: every forbidden route tried was blocked, and a missing, crashing or hanging hook also blocked its tool (26 December 2026). WebFetch, `@file` mentions and symlinks were not tried live, so enforcement stays NOT VERIFIED. Codex and Antigravity: no hook, NOT TESTED |
| Real-world greenfield | A2 case: BeginNerd content board, full lifecycle, free hosting with sample data, two weeks of real use | CASE SELECTED (BN-DEC-014) / NOT EXECUTED |
| Brownfield | Existing repo safe reuse, preservation, controlled change/rollback | One trial on a disposable copy PASSED (26 December 2026): earlier user changes survived and undoing restored every file exactly. It ran in a Claude subagent that was given the skill list, so it does not show that the skills open on their own |
| Security | Secrets scan, external mutation denial, disclosure route enabled and verified | PARTIAL / UNVERIFIED |
| MIT License | D2 approved; LICENSE included in PR #8, but copyright-holder/third-party review remains | SOURCE PUBLISHED / LEGAL REVIEW OPEN |
| Documentation | README, quickstart, limitations, contributing, privacy and source-preview notes | SOURCE PUBLISHED / RUNTIME GAPS DISCLOSED |
| Version/tag | Immutable tag, source/QA provenance, Owner scoped release authorization | v0.9.0 PRE-RELEASE AUTHORIZED (25 December 2026); v1.0 NOT AUTHORIZED |

## Release procedure
1. Merge approved PRs through normal branch protection (never automatic).
2. Verify CI at final HEAD, skills CLI discovery/installation/rollback for tagged source and fresh activation in Claude Code, Codex and Antigravity.
3. Perform actual greenfield and brownfield safe tests with non-sensitive fixtures and explicit provider permissions.
4. Resolve critical behavior, provider isolation, security findings and licensing/legal status or hold release.
5. Obtain Owner's separate release/tag/publication authorization. Only then cut version, publish release notes and declare verified scope.

Repository being publicly readable, having eight SKILL.md files or static CI SUCCESS alone never means RELEASE_READY.

## Reviewer hardening evidence still outstanding
Proposed source instructions and portable snapshots are not live evidence of usability or enforceable permissions. Acceptance needs bilingual prompt-routing tests, real-user validation evidence when appropriate, measurement of approval friction, permission negative checks on each target harness, and accurate reports when optional Graphify/Hindsight are disabled. These assessments belong to existing workflows; no new SDLC workflow is created.

## Reviewer evaluation adaptation still awaiting runtime acceptance
Source changes for bounded GREEN/YELLOW/RED actions, authorized task continuity, plain-language owner artifacts, login credential guidance and inactive deployment preparation are not independently verified runtime behavior. Review raw reviewer evidence, run new matched no-skill/current/candidate scenarios and safe negative permission tests, and collect novice feedback before any validated release. Existing H-01/H-02/H-03, provider isolation, security and E2E blockers remain in effect.

## Post-merge hook and workspace-grant validation still outstanding
The stricter optional read-only hook and reusable Scoped Workspace Grant require real harness/runtime negative and positive tests on disposable data before either is claimed effective. A missing optional Hindsight/Graphify provider is NOT APPLICABLE when declined, not an automatic blocker. No source hardening CI run substitutes for the earlier failed H01 live action or the unresolved phase-level behavior acceptance.
