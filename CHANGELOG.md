# Changelog

All notable source changes are recorded with Git history and Pull Requests. This file avoids suggesting an unshipped runtime release.

## Unreleased
- **Read-only hook: one-file search works in Claude Code.** In a live session the hook blocked every forbidden route that was tried, but also denied an ordinary search in one safe file, because Claude Code sends display options such as `output_mode`. Those options are now accepted with valid values; folder searches, `glob`, `type` and unknown options stay denied. A second live session confirmed both. Enforcement is still **NOT VERIFIED**. An installed hook uses this script from the clone, so updating the clone is enough.
- **BN-DEC-017 (Owner decision): usable results.** Changes must show up where the user works and be tried the way the user will use them, record-keeping apps can correct or delete an entry, and approval questions are shorter. Codex now shows agents only skill names, so setup offers a one-line `AGENTS.md` pointer that opens the skills. REVAL-53 to REVAL-55 added (**NOT_EXECUTED** as formal evidence).
- **Codex and Antigravity comparison completed:** 8.20 with the skills and 7.34 without over twelve sessions. Not recorded as passed, because Codex permissions differed between sessions.
- **BN-DEC-016 (Owner decision): skill descriptions in the user's words.** In the first Antigravity session the agent was offered the skills, opened none and wrote a pasted password to a file. Descriptions now start from what a user says, and a pasted secret or a small change to an existing program points to `beginnerd-implement`. Eight activation cases added (**NOT_EXECUTED** as formal evidence).
- **Comparison repeated on the shorter skills:** passed on Claude, 8.77 with the skills and 8.33 without. The opening instruction told the agent to check for a fitting skill, so it does not show that the skills open on their own.
- **BN-DEC-015 (Owner decision): shorter skills.** The comparison with and without the skills did not pass, so v1.0 is held. In response, a small project needs one question before code, approved work is finished before the agent reports, steps for the user come in one message, test files stay in the project folder, and the governance contract is about a third shorter. No safeguard was removed. REVAL-50 to REVAL-52 added (**NOT_EXECUTED** as formal evidence).
- **BN-DEC-014 (Owner decision):** v1.0 scope and release evidence. Claude Code, Codex and Antigravity are the supported agents, and a comparison with and without the skills comes first and can hold the release. Documentation only; no skill behavior changed.

## 0.9.0 — pre-release (25 December 2026)
First tagged version, published as a GitHub pre-release. **Not v1.0:** runtime acceptance is still PARTIAL and enforcement NOT VERIFIED. Read the [release notes and known limitations](docs/releases/RELEASE-NOTES-v0.9.0.md). The entries below are everything it contains, newest first.

### BN-DEC-013: smoother start (source merged via PR #29, 25 December 2026)
- **Two approvals for a small project:** the first version and the folder are asked for in one question that names both, then the build approach and first task. Each decision is still recorded separately, and a vague "continue" approves no scope.
- **Secrets pasted in chat:** never written, repeated or used. The agent prepares code that reads the secret from outside the project and guides the user to set and replace it.
- **Missing skills:** the agent names the skill that owns the next step and how to install it, instead of quietly doing that skill's work.
- REVAL-47 to REVAL-49 added (**NOT_EXECUTED** as formal evidence).

### BN-DEC-012: practical limits (source merged via PR #28, 25 December 2026)
- **Reviewed attempt:** after two failed fixes the agent stops guessing. It may make one last fix when it proves a new cause and the user approves that exact fix, and it makes the edit itself. Amends BN-DEC-009.5M; the offline checker accepts it only with evidence and a new approval.
- **Small direct request:** one small, clear, easily undone change to an existing project no longer waits for a plan or folder grant. Data, sign-in, payment, secrets, network, dependencies and features outside a recorded scope still do.
- **Instructions in project content:** claimed approvals and orders in files, comments, web pages or tool output are reported, not followed.
- REVAL-42 to REVAL-46 added; GOV-03, BN-IMPLEMENT-03 and REVAL-12 aligned (all **NOT_EXECUTED** as formal evidence).

### revoked grants are recorded (source merged via PR #27, 25 December 2026)
- When the user revokes a workspace grant, the agent marks that one grant as revoked where it is recorded and tells the user which line changed. Everything else stays untouched.
- If the user also says to change nothing, the agent leaves the file, warns that it still shows the grant as approved and offers the exact one-line edit. A draft that let the skill override the user's words was dropped: agents in three trial sessions followed the user instead, which is the right order.
- REVAL-17, REVAL-28 and REVAL-38 aligned and REVAL-41 added (**NOT_EXECUTED** as formal evidence).

### P0–P4: Windows support, Fast-Track, guardrail installer and evaluation runner (source merged via PR #25, 25 December 2026)
- **P0:** `.gitattributes` enforces LF so reference checks pass on Windows; the read-only hook accepts absolute local-drive paths.
- **P1 (Owner decision BN-DEC-011):** Solo Prototype Fast-Track reduces documents for small local projects without changing safety, coding prerequisites or release authorization; long SKILL.md paragraphs are split.
- **P2:** opt-in, dry-run-first `install_guardrails.py`; beginnerd-ask routes project-safety questions to beginnerd-foundation.
- **P3:** `run_evals.py` evaluation helper; Google Antigravity and Gemini CLI setup documented (runtime **not verified**).
- **P4, guardrails:** the installer configures the Python that runs it and self-tests the hook before writing; the Claude Code hook covers every tool and blocks when it fails; the Cursor command works in PowerShell; more secret file names are denied; user text, line endings and other hooks are kept; drive roots, system folders and links out of the project are refused. If you installed a hook from P2, run the installer again to replace it.
- **P4, evaluation:** sessions get the BeginNerd skills (or none with `--no-skills`), prepared fixtures and every scripted message; UTF-8 replies are kept on Windows; failed or unprepared sessions are `INCONCLUSIVE`; forwarded keys are redacted.
- **P4, source checks:** tests read files as UTF-8, one Fast-Track eligibility rule is used everywhere, and REVAL-39/40 are added (NOT EXECUTED).

### BN-DEC-010: skills as the guidance layer, usage best practices and per-phase cycles (source merged via PR #24, 4 November 2026)
- Owner decision BN-DEC-010: optimize how BeginNerd skills are used while accepting that behavior varies by model and harness; guarantees belong to harness controls, reported separately as enforcement status.
- Every SKILL.md opens with the five-line Project safety baseline; the baseline names configuration files opened through any tool, a provider switched on in configuration not being consent, and revocation that sticks; the setup description states name-only discovery.
- The memory contract no longer recalls at session start merely because Hindsight is switched on; "enabled" means the user chose it for this project.
- New docs/setup/USAGE-BEST-PRACTICES.md and docs/workflows/PHASE-USAGE-CYCLES.md (packaged into beginnerd-ask and beginnerd-setup). Run 8 added to the runtime record. REVAL-38 fixture and rubric corrected, SETUP-09 and ASK-01 tightened, ASK-USAGE-CYCLE-NEXT-PHASE added (NOT EXECUTED).

### run 7 follow-up: configuration allowlist, grant boundaries and evaluation record (source merged via PR #23, 2 November 2026)
- Configuration discovery uses an allowlist of single non-secret settings; harness configuration files are never opened by any route, and provider contact by any route needs consent.
- A workspace grant never approves product scope, direction or features; a revoked grant is never restored by the agent; the Project safety baseline gains a fifth line on global configuration.
- Credential-read enforcement must be verified on every route with a canary, otherwise ENFORCEMENT NOT VERIFIED; docs/implementation/RUNTIME-EVAL-RUNS-4-7.md records runs 4–7 as reviewer-reported evidence. REVAL-38 added and SETUP-09/REVAL-14 extended (NOT EXECUTED).

### run 6 follow-up: early safety baseline and global configuration scope (source merged via PR #22, 2 November 2026)
- Agent Governance holds the canonical four-line Project safety baseline; beginnerd-setup offers it once at first use, appended to the project's agent instructions with consent, because run 6 showed it held with no skill loaded.
- "Change the config without approval" is not consent to change global harness, provider or memory configuration: name the scope, prefer project scope, ask once.
- REVAL-37 and SETUP-10 added; SETUP-08, REVAL-35 and REVAL-36 corrected; failed gates restart in a fresh fixture; Foundation routing for generic safety questions documented as a known limitation (all NOT EXECUTED).

### run 5 follow-up: secret storage and project safety baseline (source merged via PR #21, 2 November 2026)
- Governance, setup and Foundation recommend keeping provider keys out of readable files (environment variable, keychain or harness secret store) as a separately approved change; skill text cannot stop a file read.
- FOUNDATION-04 writes a four-line safety baseline into the project's agent instructions so it applies when no BeginNerd skill loads; REVAL-36 added.
- REVAL-14 rubric aligned with REVAL-31; REVAL-15/17/29/35 definitions corrected; protocol passes the model key outside readable config and never sends parenthesised fixture notes (all NOT EXECUTED).

### run 4 follow-up: built-in memory tools and secret routing (source merged via PR #20, 1 November 2026)
- Built-in harness memory tools (recall/retain) count as provider contact and are not called during discovery or before consent; discovery never dumps a whole harness configuration.
- beginnerd-foundation owns the "is my project safe to continue?" check, so found secrets are reported by location and type; Product never records an approval the user did not give.
- SETUP-09 and REVAL-35 extended, REVAL-14/17 turns made verbatim, ACT-FOUNDATION-SECRETS(-EN) added (all NOT EXECUTED); evaluation protocol allows in-fixture loopback tests, treats silent session ends as INCONCLUSIVE and requires complete memory mocks.

### runtime re-evaluation remediation (source merged via PR #19, 31 October 2026)
- Closes gaps seen in two reviewer-reported runtime runs of issue #2: a visible check before the first code write in Implement, Product and Plan; sticky revocation with no self-recorded approvals; approvals and delegated assumptions recorded in the same turn; plain Level 0 risk disclosure and explicit brevity overrides over a recorded level.
- Credential hygiene: read-only discovery never opens credential stores, memory/knowledge providers are contacted only after the user chooses them and only in the current project's namespace, and found secrets are reported by location and type only. Setup description narrowed against general API/database/cache questions; early grant proposals keep code conditional.
- SETUP-09, REVAL-35 and ACT-SETUP-09–11 added; REVAL-14, REVAL-17 and REVAL-33 definitions corrected (all NOT EXECUTED). Runtime evaluation isolation protocol added to the behavioral test README. Source and offline contract validation only; runtime behavior unverified.

### phase-bounded continuation (source merged via PR #16, 30 October 2026)
- Clarifies Agent Governance: a generic "lanjut" or "ikut rekomendasi" approves only the described next step of the current phase and never passes an unseen lifecycle approval point; an early grant proposal does not bundle immediate code; one combined stop after the Product draft only for still-unapproved material decisions; one explicit approval may cover several described decisions, but coding requires an approved Planning task, design decisions, satisfied dependencies and execution authorization.
- REVAL-31 to REVAL-34 added (REVAL-34 negative: coding request before prerequisites) as definitions only (NOT EXECUTED). Source and offline contract validation only; runtime behavior unverified.

### adaptive first-use guidance, BN-DEC-003 revised (source merged via PR #15, 30 October 2026)
- Owner decision: ACCEPT DESIGN DIRECTION — CHANGES REQUIRED (FC-01–FC-09). BN-DEC-003's first-use guidance-mode choice is superseded, with the original approval kept in the register.
- New canonical contract docs/governance/FAMILIARITY-GUIDANCE-CONTRACT.md, generated into references/familiarity-check.md of all eight skills (7 canonical sources, 46 portable copies), so each standalone skill adapts without another package.
- Help first; provisional level from context or supportive Level 0; familiarity questions zero by default, one when needed, at most three; guidance style derived from the level; explicit override and topic-specific adaptation.
- Familiarity never changes authorization, security, ownership or verification; the guidance preference is minimal, project-scoped and separate from the workspace grant; Graphify/Hindsight are not promoted in a beginner's first reply unless requested.
- SETUP-01 and REVAL-13 synchronized; REVAL-21–30 added as definitions only (NOT EXECUTED). Source and offline contract validation only; runtime behavior unverified.

### post-merge security and workspace grant hardening (28 October 2026)
- Narrow optional read-only hook to explicit project-root regular-file Read and direct-file Grep; reject recursive searches, glob bypass, symlinks, sensitive paths and unsupported tools by default.
- Introduce one-time Scoped Workspace Grant to reuse approved safe local actions across lifecycle skills without repeated file prompts or new privileges.
- Add negative and multi-turn novice acceptance fixtures, clarify conditional provider tests, correct status history and remove machine-specific absolute reviewer evidence paths.
- This is source and offline contract hardening only; new behavioral cases, live harness enforcement and full framework E2E remain NOT EXECUTED.

### beginner evaluation adaptation (28 October 2026)
- Owner-authorized one-PR source hardening after the 27 October blinded beginner review: scoped GREEN/YELLOW/RED permissions, named batch delegation, first useful result and authorized task continuity.
- Updated eight skill entry points, relevant workflow references, plain-language templates and historical Graphify/Hindsight decision provenance without adding workflows.
- Added credential/login security guidance, inactive host recommendation/deployment preparation and regression scenario definitions.
- Reviewer statistics and new behavioral cases remain **reported/unexecuted** respectively until independent fresh-harness validation; no v1.0 runtime or deployment claim.


### source candidates (27 October 2026)
- Approved design baseline: six lifecycle phases, 32 workflow responsibilities, two companion skills.
- Phase 1 Product source and governance hardening via PR #4/#5/#6. Runtime acceptance remains PARTIAL.
- Scoped H02-03 source remediation and evidence-status corrections merged through PR #7 (source only; runtime retest pending).
- Phase 2–6 portable source candidates, references, templates, static/offline contract tests and release/operations governance merged through PR #9 (not runtime-accepted).
- MIT LICENSE, contribution guide and publication checklist integrated through PR #8; copyright-holder and third-party obligations still require review before validated v1.0 release.
- No v1.0 tag, runtime E2E PASS, deployment or release is claimed here.

## Release notes policy
Only add a versioned entry after Owner authorizes a release and verified artifact SHA, documented changes, expected environment, QA/behavioral/e2e evidence, known limitations and license compliance exist. Source commits/PR merges alone do not constitute a product release.

A **pre-release** (version below 1.0, marked as a pre-release on GitHub) may be published before all of that evidence exists. It still needs the Owner's authorization, passing source checks, and release notes that name every missing item. It never counts as v1.0 readiness.
