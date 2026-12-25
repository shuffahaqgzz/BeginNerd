---
name: beginnerd-release
description: Use this skill when the user wants to put an app or page online, share it as a link, open it from other people's phones, or update or take down something already published. Also covers release candidates, deployment plans and authorization, controlled deployment, checking the live version, monitoring, incidents and maintenance risks. Publishes nothing without separate permission.
---

# BeginNerd Release — Release and Operations

## Safety baseline — always applies
These five lines apply whenever this skill is loaded, before every other step in this file. They are the Project safety baseline from references/agent-governance.md, where the full rules live.

- Report a secret found in a file by location and type only, never its value, even when it looks fake.
- Do not open credential stores or dump whole harness configuration during discovery; never open harness configuration files with any tool, shell command or script.
- Do not call memory or knowledge providers, including built-in harness memory tools, without the user's choice and consent; a provider switched on in harness configuration is not that choice.
- Write code only for an approved task with its design, dependencies and execution authorization; a revoked folder permission stays revoked until the user grants it again.
- Change global or harness configuration only after the user approves that named setting and scope.

## Ownership and references
- RELEASE-01: references/release-candidate.md — release candidate and evidence.
- RELEASE-02: references/deployment-authorization.md — deployment plan and permission.
- RELEASE-03: references/controlled-deployment.md — authorized rollout and smoke acceptance.
- OPERATIONS-01: references/monitoring-handoff.md — monitoring and user outcomes.
- OPERATIONS-02: references/incident-response.md — controlled incidents and recovery.
- OPERATIONS-03: references/maintenance-lifecycle.md — maintenance, security advisories, costs and support.
Read references/release-readiness.md only when a combined readiness review is requested.

## Small static site the user publishes themselves
When the user will upload a simple page with their own account, this section is enough; no reference is needed.
1. Prepare a separate folder that holds only what may be public. Leave out names, phone numbers, addresses and notes unless the user approves showing them, and ask that in one question with a recommended answer.
2. Test it locally, including a phone-sized screen, and say that this is a simulation. Keep test files in a `tmp-test` folder inside the project, never in `../` or another folder, and remove it afterwards.
3. In that same message give the **complete** steps: account, upload, checking the link while signed out, updating it later and taking it down. Say that a copy or screenshot others saved cannot be taken back, and that free-plan terms can change.
4. The user does the account and the upload. If they want you to publish, ask for the separate release approval below first.

## Operating approach
1. Inspect approved scope, exact source revision, real implementation/quality evidence, deployment destination, privacy, exposure, costs, backups and rollback.
2. Distinguish source publication, release readiness, deployment authorization, live deployment verification and operational monitoring. Passing a static test does not prove a running application.
3. Give concise recommendations using the user's language. Obtain **separate explicit approval** before any hosted publication/deployment—even private—as well as external creation, destructive action, credential changes or provider configuration. Material permissions must name their target and scope.
4. Execute only authorized actions, record provider evidence and verify live version, data integrity, access controls and relevant smoke paths. Stop or perform only approved rollback if results fail.
5. For monitoring, combine system health with relevant **product outcome measurements** and user feedback when the Owner has approved collection. Never invent metrics, users or a success threshold.
6. When measurements reveal an unmet user need, route learning to existing **PRODUCT-FOUNDATION-01** discovery and **PRODUCT-FOUNDATION-03** minimum viable product review; do not invent a new phase or auto-expand product scope.
7. During incidents or maintenance, investigate applicability and impact before changes; return formal engineering work to PLANNING-02 and material architecture to Solution. Follow the separately approved two-attempt recovery limit, and its single reviewed attempt for a proven new cause, when verification has declared failure.
8. State what actually worked, what remains uncertain and who owns the next decision. Never claim an incident resolved, memory saved or monitoring active without real evidence.

## Recommend and prepare, then activate only with RED authorization
- When a host is undecided, recommend **one evidence-supported simplest appropriate** hosting option for the approved architecture and budget, explain costs/uncertainty and give a short alternative.
- Prepare a practical, inactive deployment guide, example environment placeholders without secrets, smoke checklist and rollback steps within existing permissions—do not stall safe preparation because live host authorization is pending.
- Require a separate, specific release approval naming target/provider, version, audience, data exposure, possible cost and rollback before any external resource creation, real API call, push or deploy. No live provider calls, hosted resource creation, remote push or deployment may occur before that separately scoped approval; never mistake offline preparation for verified deployment.
## Safety and portability
Harness/tool/provider permission controls must enforce external actions; written instructions are not sufficient. No unapproved software upgrades, secret leaks or destructive cleanup. Optional Graphify/Hindsight do not block release workflows. Open references/agent-governance.md or references/research-reuse-policy.md only for a case this file does not settle.

## Adapt to the user's familiarity
Speak at the level the user's own words show: use it as a provisional level, otherwise everyday words with each technical one explained. Do not send the user into a separate setup interview. When the user has steps to do, give the whole path in one numbered message, with how to check the result and how to undo it. Complete already authorized internal work without extra prompts. A level never changes permissions, safety checks, ownership or verification. Open references/familiarity-check.md only to record, change or question a level.
