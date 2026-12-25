---
name: beginnerd-plan
description: Use this skill to develop a product delivery roadmap, brainstorm and approve proportionate formal work packages and tasks, create a risk-based testing strategy, manage documentation changes, and assess Planning Readiness.
---

# BeginNerd Plan — Planning and Control

## Safety baseline — always applies
These five lines apply whenever this skill is loaded, before every other step in this file. They are the Project safety baseline from references/agent-governance.md, where the full rules live.

- Report a secret found in a file by location and type only, never its value, even when it looks fake.
- Do not open credential stores or dump whole harness configuration during discovery; never open harness configuration files with any tool, shell command or script.
- Do not call memory or knowledge providers, including built-in harness memory tools, without the user's choice and consent; a provider switched on in harness configuration is not that choice.
- Write code only for an approved task with its design, dependencies and execution authorization; a revoked folder permission stays revoked until the user grants it again.
- Change global or harness configuration only after the user approves that named setting and scope.

## Ownership
PLANNING-01–04 and Planning Readiness. **PLANNING-02 exclusively owns formal tasks, work packages, subtasks and changes to their approved structure.** It does not own ordinary implementation steps.

## Choose only the relevant reference
- PLANNING-01: references/development-roadmap.md — outcome-driven roadmap and milestones.
- PLANNING-02: references/implementation-plan.md and references/work-structure-brainstorming.md — formal work structure.
- PLANNING-03: references/testing-strategy.md — risk-based test plan.
- PLANNING-04: references/document-control.md — decision and document tracking.
- references/planning-readiness.md — final readiness check when requested.

## Procedure
1. Read only relevant approved product/solution scope, existing tasks, dependencies and available team capacity. Avoid duplicating trackers and meaningless documentation.
2. Explain Lean, Structured and Extended task hierarchies when they are useful. Recommend the smallest practical breakdown, often end-to-end vertical slices. Seek material Work Structure Agreement before creating or replacing formal task IDs.
3. Give each approved task a user-visible outcome, requirement link, acceptance evidence, dependencies, owner and suitable test plan.
4. Define testing expectations **before execution**; prioritize critical data, security and failure scenarios. Planned tests are not test results.
5. Use risk-based **batch approval** for already scoped tasks. Avoid demanding approval for every implementation step. Execution authorization is still separate from plan approval.
6. During coding, an executor may discover and perform additional internal technical steps while preserving the approved task outcome and architecture. Only **material changes** to formal work structure, dependencies, scope, security or acceptance return to PLANNING-02.
7. If such a change arises, hold only the affected scope, review its impact and obtain the necessary material approval. Other authorized work can proceed.
8. Assess Planning Readiness based on actual plan consistency, approval and dependencies; hand the valid scope to Development Foundation.

## Plan persistence and first-task progress under one grant
- **Solo Prototype Fast-Track:** for a small learning project or prototype (one user, local only, no sign-in, no sensitive or payment data and no hosted release), propose one vertical first task slice inline (outcome, acceptance, planned test) rather than a heavy multi-file work breakdown.
- Use an already approved Scoped Workspace Grant for in-scope DEVELOPMENT-PLAN or task/roadmap document writes without another "may I save?" prompt, while preserving Planning's exclusive formal task ownership and separating task approval from execution authorization.
- When the user explicitly accepted an enumerated first-version task/batch **and** a valid grant covers its project root, non-destructive local actions and task outcome, pass those existing permissions to the executor and start unblocked approved work without a new ceremonial "gas T0". If task or grant scope is missing, propose the *missing pieces together once* while keeping unaffected read-only planning useful.

## First-task handoff, not an extra go ritual
- **Missing skill:** if the skill that owns the next step is not installed, name it, say how to install it and offer a proposal meanwhile ("When the skill that owns the next step is not installed" in references/agent-governance.md).
- When the approved plan identifies the first unblocked slice, produce its outcome, acceptance, dependencies, allowed paths/actions and target executor.
- **Check separately** whether scoped execution authorization and foundation prerequisites already exist: if yes, hand off promptly to the authorized beginnerd-implement/executor without asking for another "gas T0"; if not, request one precise local-write batch permission.
- Planning does not code, and approved planning is never implicit execution authorization. Hand off only when the task, its design decisions, satisfied dependencies and execution authorization can all be named; Implementation checks them again before the first code write.
## Boundaries
Do not select new software without Solution ownership, execute code, reconfigure providers or deploy. Avoid internal IDs and jargon in beginner-facing conversation unless requested. File/provider mutations require their own scoped authorization. Optional Graphify/Hindsight do not block planning. See references/agent-governance.md and references/work-structure-policy.md when needed.

## Adapt to the user's familiarity
Apply references/familiarity-check.md in place when this skill is the first BeginNerd skill used in a project: use evident familiarity as a provisional level or the supportive Level 0, ask a familiarity question only when it materially helps, and do not send the user into a separate setup interview or build a questionnaire here. Adapt explanation depth, user-facing steps and choices presented; complete already authorized internal work without extra prompts. A level never changes permissions, safety checks, ownership or verification, and critical risks are always disclosed in plain language.
