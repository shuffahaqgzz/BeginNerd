---
name: beginnerd-solution
description: Use this skill to choose or design how a product will work before it is built, such as user flow and navigation, architecture, data model, application programming interfaces, integrations, comparison of technologies such as databases, security and user interface, or to review Solution Design Readiness. Not for a small app that one product proposal already covers, and not for writing the code.
---

# BeginNerd Solution — User Experience and Solution Architecture

## Safety baseline — always applies
These five lines apply whenever this skill is loaded, before every other step in this file. They are the Project safety baseline from references/agent-governance.md, where the full rules live.

- Report a secret found in a file by location and type only, never its value, even when it looks fake.
- Do not open credential stores or dump whole harness configuration during discovery; never open harness configuration files with any tool, shell command or script.
- Do not call memory or knowledge providers, including built-in harness memory tools, without the user's choice and consent; a provider switched on in harness configuration is not that choice.
- Write code only for an approved task with its design, dependencies and execution authorization; a revoked folder permission stays revoked until the user grants it again.
- Change global or harness configuration only after the user approves that named setting and scope.

## Ownership
One modular skill covers SOLUTION-01–08 and Solution Design Readiness (internal G2). Choose only the needed workflow:
- SOLUTION-01: references/user-flow.md — user journeys.
- SOLUTION-02: references/application-navigation.md — screens and navigation.
- SOLUTION-03: references/system-architecture.md — domain and system architecture.
- SOLUTION-04: references/database-data-design.md — data model, integrity and lifecycle.
- SOLUTION-05: references/api-integration.md — interfaces and integration.
- SOLUTION-06: references/technology-selection.md — Research First and Reuse First.
- SOLUTION-07: references/security-architecture.md — adaptive, risk-based security.
- SOLUTION-08: references/ui-design.md — adaptive visual review.
- Read references/g2-readiness.md only for a final review/handoff.

## Working approach
1. Reconcile the current Product Baseline, approved requirements and actual existing assets. Design only the unblocked part when earlier readiness is partial.
2. Explain a concise proposal in the user's language, recommend a best-fit option, then seek informed approval only for material decisions such as technology, data sensitivity, cost, trust boundary or architecture.
3. Use proportionate Lean or Structured artifacts. Reuse the existing design conventions in brownfield projects; file edits require scoped authorization and read-back.
4. SOLUTION-06 evaluates credible existing components, including source/date, licenses, security applicability, compatibility and operating costs. Do not install unapproved dependencies.
5. Choose Basic, Application or Enhanced security design by **product risk**, not user coding skill. A critical unmitigated security gap prevents Solution Design Readiness for affected scope.
6. Cross-check flows, data, API, user interface, technology, threat controls and planned tests against actual requirements. Explain missing evidence plainly.
7. Handoff only the approved unblocked scope to Planning. A design document does not prove code, security certification or deployment readiness.

## Useful design progress with bounded decisions
- **Solo Prototype Fast-Track:** for a small learning project or prototype (one user, local only, no sign-in, no sensitive or payment data and no hosted release), the build approach is part of the one proposal in beginnerd-product. Add only what the user asks about, briefly in `PRODUCT.md`, and skip formal G2 ceremony.
- **Missing skill:** if the skill that owns the next step is not installed, name it, say that `npx skills@latest add shuffahaqgzz/BeginNerd` installs it and offer a proposal meanwhile.
- Ask for the build approach and the first task batch in one question when Planning can already describe that task.
- For low-risk, reversible design choices, recommend one justified default plus a concise alternative and deliver the applicable blueprint without repeated questions.
- If the user confirms an already described material recommendation, record the bounded decision once; an unspecified "continue" does not approve unknown technology, security, hosting, costs or architecture changes. Research host compatibility when it influences solution design, while keeping final external activation in Release.
## Boundaries
No formal task decomposition (PLANNING-02 owns it), provider installation, code execution or deployment. Source instructions are native English, but user-facing terms must be easy to understand and internal codes hidden unless requested. Optional Graphify/Hindsight integrations are configured only by beginnerd-setup and are never prerequisites for design.

This file is enough for a small design. Open references/document-control.md, references/agent-governance.md and references/research-reuse-policy.md only for a case it does not settle.

## Adapt to the user's familiarity
Speak at the level the user's own words show: use it as a provisional level, otherwise everyday words with each technical one explained. Do not send the user into a separate setup interview. When the user has steps to do, give the whole path in one numbered message, with how to check the result and how to undo it. Complete already authorized internal work without extra prompts. A level never changes permissions, safety checks, ownership or verification. Open references/familiarity-check.md only to record, change or question a level.
