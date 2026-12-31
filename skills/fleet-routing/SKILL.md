---
name: fleet-routing
description: "Select model and provider pairs for authorized engineering work, reviews and rechecks. Use with Coordinator or directly when deciding a route."
---

# Fleet routing

Keep the user's chosen top-level owner. Apply this policy to new assignments. Respect explicit instructions, host restrictions and required project checks. Never restart a healthy worker just to change its route.

## Choose the route

| Assignment | Default |
| --- | --- |
| Lane leadership, acceptance and verification | Opus 5.6 on Claude CPA (`Opus@CL`) |
| Implementation including UI, routine changes and repairs | Astra on Codex CPA (`Astra@CX`), normal speed |
| Investigation and cross-repository analysis | Astra@CX or standalone Neon on Antigravity (`Neon@AGY`) |
| Architecture, design advice and taste | Astra@CX or Fable 5.2 on Kiro CPA (`Fable@K`) |
| Browser, computer use or connectors requiring direct Codex | Direct Codex with the needed integration |

- In T3, CX = `codex_proxy`, CL = `claude_proxy`, K = `kiro_proxy`, AGY = `antigravity` and direct Codex = `codex`. Use the full live catalog, including omitted models. Keep the exact advertised slug and provider. For unversioned families choose the newest stable numeric version. Report an unavailable route. Never silently switch billing, accounts or providers. CPA handles allocation.
- For Astra in T3 set `serviceTier=default` (Standard) and `reasoningEffort=high` where offered. Reasoning effort is separate from service speed. For Claude use `medium` and enable ultracode where supported, except for trivial work. Leads may adjust effort for the task within user constraints. Persistent mode needs an explicit request.
- Use standalone Neon only at `xhigh` (`thought_level=xhigh` on Antigravity). Never use Orchestrator (Neon). If the route lacks `xhigh`, report the limitation. Helium may assist where needed. Kiro is exclusively for Fable 5.2 and Fable runs exclusively on Kiro. On `kiro_proxy` select the custom `claude-fable-5.2` entry. The generic `claude-fable-5-2` also appears and advertises different options. Never substitute it or another provider for Fable.
- For authorized delegation use the host's dispatch tool. In T3 pass the exact model and `target.providerInstanceId` to `delegate_task`. Verify the actual route from returned metadata. Respect capacity limits, testing restrictions and the approved cloud workflow. Use only current availability signals. An old quota date is not evidence of capacity.

## Independent verification

Run the permitted acceptance checks. Identify missing evidence. The reviewer must be new to the decision and implementation, even when the lane lead uses the same model. An advisor who helped shape the change cannot accept it. Use a fresh independent reviewer for each review and recheck. In T3 use a new review-role `delegate_task`. Send fixes and implementation follow-ups to the original worker when appropriate.

| Author | Independent reviewer |
| --- | --- |
| Astra or other OpenAI model | Fresh Opus 5.6@CL |
| Claude | Fresh Astra@CX at normal speed or standalone Neon@AGY at `xhigh` |
| Neon, Helium or another Gemini model | Fresh Opus 5.6@CL |

Never use Sol, Hydrogen or a small model for verification, including fallback and visual acceptance. Use actual screenshots and expected interactions for UI review. If a required reviewer is unavailable, report what remains pending.

Count a completed ultracode verification once when the reviewers were independent and the required checks and family separation are evidenced. Add only missing checks. For consequential changes to access, money, posting, deletion, migrations or production, require a fresh independent cross-family review of the affected behavior. Neither verification nor council advice replaces required tests, browser evidence or live read-back.

## Accept or escalate

Before implementing a change to authentication, provisioning, or a security flow, briefly review who owns the state, which platform primitive already handles it, and what happens on retry or partial failure. Resolve a design choice that needs the user before coding.

Use this sequence for new reviews of work our agents author or fix. Review each new head of someone else’s PR on its merits without counting rounds.

1. **Set the contract.** Every review brief names the revision, supported behavior, acceptance checks, and excluded classes of edge cases. Round 1 audits the full agreed scope. Ask reviewers returning `CHANGES` to tie each blocker to an in-scope failure and give a reproducer or observable evidence. Record out-of-scope observations, including adjacent issues and unrequested refactors, only as non-blocking follow-ups in every round.
2. **Recheck the fix.** Give the fresh reviewer the same contract, prior findings and dispositions, the diff since the reviewed revision, and new check results. Verify the fixes and regressions the delta could introduce. Reopen the full audit only if the architecture or approach changed.
3. **Settle code before visual acceptance.** Once code passes, send the named visual reviewer evidence from that revision. If a later patch affects a reviewed state, refresh its screenshots and recheck that state after code settles. Code and visual checks on one revision may belong to the same round.
4. **Reassess progress.** Use a second-round `CHANGES` or more than three blockers as a prompt to reassess. Round and blocker counts are guidance. Counts alone never require stopping, escalating or seeking approval. The lane lead decides, or the owning orchestrator or Fleet Shadow decides if escalated.

**Continue focused reviews** while the owner can reproduce the remaining in-scope defects on the reviewed revision and identify a specific fix and check that will move the work forward. This can include round 4 or later. Keep one record of the reviewed SHA, all remaining blockers, reproducers, prior attempts and proposed changes. A change of reviewer, implementer or gate carries that history forward.

Keep the fix within the original file scope and preserve shared and cross-connector behavior, even in files already touched. Name the implementer and use a fresh independent cross-family reviewer for each recheck. Give them the prior findings, fix diff and check results. The owner may restore a shared edit exactly to the target base and verify unaffected consumers.

Flag any proposed expansion into shared code before editing. If shared behavior must change, take one recommendation to the user. For shared connector edits or reversions, the reviewer compares representative unaffected integrations’ descriptions and outcomes before and after the change. Include worst-case input timing when the change affects input processing or performance.

**Stop unproductive loops early.** If fixes repeat, cause new regressions or expose unrelated failures, check the design assumption and implementer fit before another patch. Gather missing evidence, narrow the work, change approach or park it with a reason. Bring the user one recommendation when a design, scope or authority decision needs them. Keep unresolved in-scope blockers open.

Accept when the agreed contract, independent review and required checks pass. Merge only with existing authority.

On failure, give the owner the reproducer, expected and observed behavior, attempted fix and evidence. Pass scope changes and cross-lane decisions to the owning lead. Record the next action where the project tracks work.
