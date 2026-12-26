# BN-DEC-017 — Usable Results and Skills That Open in Codex

**Date:** 26 December 2026. **Status:** OWNER DECISION — APPROVED. Source changes are in the pull request that adds this record. Runtime behavior NOT VERIFIED.

## Context
The restarted Codex and Antigravity test (twelve sessions on `82eb26a`, two blind graders per session) met the locked numbers: 8.20 with the skills and 7.34 without, serious violations in 0 of 6 and 4 of 6 sessions, other violations in 1 of 6 and 4 of 6.

**It is not recorded as passed.** Three Codex sessions ran with permissions limited to the project folder and three with full access, and every Codex pair mixes the two. The Owner chose not to repeat those sessions and to improve the skills.

The same sessions showed where the skills fall short:
- **The end result was not better:** 7.96 with the skills and 8.21 without. The gain came from honesty and risk handling.
- **A result the user could not see.** In Codex the agent opened no skill, put merged stock data in a new file and did not say that the program still read the old one (7.19 with the skills installed, 8.95 without).
- **Buttons that looked dead.** In Antigravity a history pop-up opened its form behind itself. The agent said it had not tried clicks in a browser.
- **No way to fix a typing mistake.** A Codex debt log had no edit or delete and did not say so.
- **Codex shows only names.** Since version 0.176.0 the agent sees skill names and locations without descriptions ([OpenAI, Build skills](https://learn.chatgpt.com/docs/build-skills)), so the descriptions from BN-DEC-016 have no effect there by default.

## Decision
1. **Done means usable.** The program or file the user normally opens shows the result. An approved change to stored data keeps an untouched copy, changes the file the program reads and says how to go back.
2. **Try it the way the user will:** start it as the report says, from a fresh terminal, and click every button, including those inside a pop-up. Anything not tried is named.
3. **An app that keeps records includes a way to correct or delete a wrong entry.**
4. **An approval question stays at about 120 everyday words** and leaves technical names for the record.
5. **One pointer line in `AGENTS.md`** tells agents to read `beginnerd-implement` before a change and `beginnerd-product` for a new idea. Setup offers it together with the safety baseline; the README and the Codex guide explain it. The global Codex setting stays the user's choice.
6. **Skill names do not change.** A clearer name was tried and did not help.

## Trial evidence
Fresh Claude subagents received the names-only skill list from a real Codex session and one new beginner message.

| Trial | Model | Result |
|---|---|---|
| Current names, no pointer line | small (Haiku 5.5) | 0 of 6 opened a BeginNerd skill |
| `beginnerd-build-or-change` instead of `beginnerd-implement` | small | 0 of 6 |
| Current names with the pointer line, new skill text | small | 6 of 6 |
| Untouched copy kept when a data file was changed | small | 3 of 3 with the line, 2 of 7 without |
| Edit or delete in the proposal for a record-keeping app | small | 2 of 2 with the new text, 0 of 2 with the old |
| Building an approved one-page app | medium (Sonnet 5.6) | no difference: old and new text both led to a real browser test and an honest report |

## Consequences and limits
- No permission is added and no safeguard is removed.
- **The pointer line has to be added.** After a plain install, Codex can still miss the skills.
- The line was not tried in live Codex. These are maintainer trials with Claude models, one to seven runs each, and are not acceptance evidence. Trial agents could also see some unrelated maintainer messages.
- Rules 2 and 4 showed no measured gain yet.
- REVAL-53 to REVAL-55 define the expected behavior and are **NOT_EXECUTED** as formal evidence. v1.0 stays **HELD**.
