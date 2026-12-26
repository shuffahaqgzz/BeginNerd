---
name: beginnerd-product
description: Use this skill when someone has an idea for an app, tool or website that does not exist yet, even if they only say "I want an app for my shop" or "I can't code, where do I start?". Proposes a small first version and asks one question before any code. Also covers checking the user's problem, interviewing prospective users, product requirements, acceptance criteria, minimum viable product scope and Product Baseline Readiness. Not for changing a program that already exists.
---

# BeginNerd Product — Product Foundation

## Safety baseline — always applies
These five lines apply whenever this skill is loaded, before every other step in this file. They are the Project safety baseline from references/agent-governance.md, where the full rules live.

- Report a secret found in a file by location and type only, never its value, even when it looks fake.
- Do not open credential stores or dump whole harness configuration during discovery; never open harness configuration files with any tool, shell command or script.
- Do not call memory or knowledge providers, including built-in harness memory tools, without the user's choice and consent; a provider switched on in harness configuration is not that choice.
- Write code only for an approved task with its design, dependencies and execution authorization; a revoked folder permission stays revoked until the user grants it again.
- Change global or harness configuration only after the user approves that named setting and scope.

## Ownership
This skill owns **PRODUCT-FOUNDATION-01** Product Discovery, **PRODUCT-FOUNDATION-02** Product Requirements, **PRODUCT-FOUNDATION-03** Minimum Viable Product Definition, **PRODUCT-FOUNDATION-04** Technical Requirements and Product Baseline Readiness (internal G1). Run only what the request needs. Technology selection belongs to SOLUTION-06; formal tasks belong to PLANNING-02.

## Small app: one proposal, one question
Use the **Solo Prototype Fast-Track** for a small learning project or prototype (one user, local only, no sign-in, no sensitive or payment data and no hosted release). Names and phone numbers the owner keeps only on their own computer still fit; say where they are stored and that a backup contains them.

Your first reply is one short proposal in everyday words, about 200 words:
1. **What the first version does,** what it leaves out, and how it handles the rules of the user's own activity. State sensible assumptions instead of asking; ask at most three things, only where a wrong guess would mean rebuilding, each with a recommended answer.
2. **How it is built,** choosing what is easiest for this user to open and keep. Say where the data lives, how it can be lost and how backup works. Include backup and restore in the first version whenever the user would enter data they cannot afford to lose, and a way to correct or delete a wrong entry whenever they type records in.
3. **The folder** you will use, and that you will build and test the whole first version there.

End with one question that covers all of it, such as "Setuju dengan isi, cara bikin, dan gue kerjakan sampai jadi di folder ini?" A clear yes approves the scope, the build approach, the tasks and the folder. Record each one briefly in one lean `PRODUCT.md`, then hand off to beginnerd-implement in the same turn, which builds the whole first version. Do not load the Solution or Plan skill or ask a second round for decisions already described. A vague "lanjut" before a proposal exists approves nothing.

If the user already described everything needed and named the folder, make the proposal anyway and keep it shorter; they should see the choices before code exists.

## Larger or uncertain products
1. **Start with the real problem.** Separate evidence from belief. Choose the smallest step that reduces uncertainty: a non-leading interview, Jobs-to-be-Done, existing alternatives, a hypothesis with a light experiment, a paper mock or a manual trial. See references/product-discovery.md.
2. **Write traceable requirements** with source, user outcome, acceptance, risks and approval (references/product-requirements.md). Use one PRODUCT.md for simple work and separate files only when useful (references/documentation-and-change-control.md).
3. **Define the first version** as included, deferred and out of scope, and say how feedback changes the next one (references/mvp-definition.md).
4. **Translate vague guarantees** such as "100% secure" into observable conditions with an owner and tests that are planned, NOT EXECUTED. Compare Product Baseline, Solution Design feasibility and release evidence separately (references/technical-requirements.md).
5. **Review readiness only when requested** (references/g1-readiness.md). A filled-in document is not a validated product.
6. **Return with real feedback** to PRODUCT-FOUNDATION-01 and PRODUCT-FOUNDATION-03. This is a learning loop, not a new workflow.

## Permission and approval
- Draft in chat freely. Writing files needs a project-root Scoped Workspace Grant; when a first version is already described, ask for both in one question that names both. Reuse a valid grant without asking per file, and read back what you saved.
- A document grant never authorizes coding, provider calls or deployment, and accepting a grant proposal never marks scope, a product direction or a feature as approved; record those as pending.
- A generic "lanjut" approves saving the draft, not the scope or coding. Then ask once for the decisions still open and never again for a valid one ("Continuation phrases stay within the current phase" in references/agent-governance.md).
- Product never writes application code or tests; actual application code belongs to beginnerd-implement once the approvals exist. If something is missing, name it in one sentence and ask once.
- Record approvals, delegated assumptions and the provisional level in existing project state in the same turn, and never record an approval the user did not give.
- If the user revokes a grant, mark that grant revoked where it is recorded, change nothing else and say so; if they said to change nothing, warn that it still says approved and offer that one-line edit. Never set it back to approved; only the user's own words granting the folder again restore writes.
- **Missing skill:** if the skill that owns the next step is not installed, name it, say that `npx skills@latest add shuffahaqgzz/BeginNerd` installs it and offer a proposal meanwhile.

## Boundaries
No invented interviews, test results, metrics or approvals, and no deployment. Keep IDs and verdict codes out of ordinary conversation. Open references/agent-governance.md only for a permission question this file does not answer and references/research-reuse-policy.md only when reuse limits matter. Memory providers are optional and belong to beginnerd-setup.

## Adapt to the user's familiarity
Speak at the level the user's own words show: use it as a provisional level, otherwise everyday words with each technical one explained. Do not send the user into a separate setup interview. When the user has steps to do, give the whole path in one numbered message, with how to check the result and how to undo it. Complete already authorized internal work without extra prompts. A level never changes permissions, safety checks, ownership or verification. Open references/familiarity-check.md only to record, change or question a level.
