---
name: fleet-routing
description: "Select model and provider pairs for authorized engineering work, reviews and rechecks. Use with Coordinator or directly when deciding a route."
---

# Fleet routing

Keep the user's chosen top-level owner. Apply this policy to new assignments. Respect explicit instructions, host restrictions and required project checks. Never restart a healthy worker just to change its route.

## Choose the route

Lane leads are **Opus 5.6@CL**, **standalone Neon@AGY** at `xhigh`, or **Astra@CX** at normal speed. Pick the lead for the work and available capacity. Keep the user's chosen lead in place. The implementation tier never downgrades leadership or verification.

| Implementation pool | Normal | Surplus or exception |
| --- | --- | --- |
| Claude CPA (CL, `claude_proxy`) | Sonnet 5.6@CL | Opus 5.6@CL |
| Antigravity (AGY, `antigravity`) | Helium@AGY | Neon@AGY at `xhigh` |
| Codex CPA (CX, `codex_proxy`) | Sol 6.2@CX | Astra@CX at normal speed |

**Risk takes priority over quota.** Use Opus, standalone Neon or Astra even at normal capacity for money, credits, posting, access, authentication, provisioning, migrations, data deletion, builder generation, public exposure and production-bound changes. Classify by behavior, including changes in UI, shared code or tests. If no suitable route is available, defer or escalate instead of downgrading.

Use normal for routine implementation, including low-risk UI, help pages, tests and repairs. Match the task and distribute comparable work across eligible pools. Upgrade within the pool when the user or active host policy enables surplus, when current quota is likely to expire unused, or when a specific hard problem warrants escalation. Assess each pool separately. Respect narrower overrides. Stop using the exception when its scope ends, capacity becomes constrained or the user withdraws it. Without evidence or an active override, use normal. Never infer surplus from an old date, launch extra workers to consume it or interrupt running work.

- Customer-facing writing defaults to Astra@CX. After Kiro expires use **Astra@CX** at normal speed regardless of tier. No automatic substitution of Opus or paid Pi.
- For open investigations and cross-repository analysis, use Astra@CX or standalone Neon@AGY. For architecture, design and taste, start with Astra or Neon. Use direct Codex (`codex`) for browser, computer use or connectors that need its integrations.
- Reserve Fable 5.2 for high-value advisory work. The active route is **Fable@Pi** (`pi_anthropic_api`, `claude-api-credits/api-credits/fable-5-2`). It spends API credits. Use it only within explicit spending authority, never as an automatic fallback. If absent, report the advisory seat unavailable. Kiro is inactive unless an unexpired local writing exception applies. After expiry it requires explicit reactivation. Never use Kiro for another model.
- Use the full live catalog, including omitted models. Keep the exact advertised slug and provider. For unversioned families choose the newest stable numeric version. Report an unavailable route. Never silently switch billing, accounts or providers. CPA handles allocation.
- Use `serviceTier=default` (Standard) and `reasoningEffort=high` for Sol and Astra where offered. For Claude use `medium` and enable ultracode where supported, except for trivial work. Use Helium at `high` where available. Leads can adjust effort within user constraints. Use standalone Neon only with `thought_level=xhigh`. Never use Orchestrator (Neon). If `xhigh` is unavailable, skip Neon. Persistent mode needs an explicit request.
- For authorized delegation use the host's dispatch tool. In T3 pass the exact model and `target.providerInstanceId` to `delegate_task`. Verify the route from returned metadata. Follow host capacity, testing and cloud rules.

## Check provider headroom

Before a substantial new dispatch or wave, reuse the owner's fresh result or run `~/.local/bin/quota-headroom` once on the execution host. Alternatively run the bundled [reader](scripts/headroom.py) with Python 3. If unavailable, use the uncertainty rule below. It reads QuotaBar locally on the Mac or its expiring snapshot on the VM. No polling or per-worker refreshes.

- Read weekly (Kiro monthly) and applicable five-hour balances separately. Check both refill schedules in IST. Codex uses estimated plan-price weights. The short window may cover fewer seats. A session balance on a seat with no weekly quota is unusable there. Do not apply a subset’s five-hour limit to the rest of the pool. Never treat an unreported window as full or exhausted. Percentages across providers represent different allowances.
- Match the provider as well as the model. AGY Gemini has its own weekly and five-hour windows. Claude and GPT on AGY share a separate pair, independent of CL and CX. If the AGY weekly balance is empty, ignore any residual session percentage. Only use routes allowed by policy and listed in the live catalog. Never infer model access from a quota label.
- Prefer a suitable pool that can finish before the tighter window runs out. Break ties with capacity likely to expire unused. Skip exhausted routes, preserve explicit pins, risk requirements and independent review, and leave healthy work running. A balance never enables a restricted route or paid fallback.
- `unknown` includes stale or incomplete readings. It cannot justify surplus. If an imminent decision depends on missing data, a near limit, conflicting signals or seat-level eligibility, use the relevant existing direct check once. Respect stricter live gates. A pooled reading cannot guarantee that one seat has both windows available.
- Banked resets are separate from scheduled refills. Available, applicable and app-only counts differ. Never count them as spendable headroom or redeem them automatically.

## Independent verification

Run the permitted acceptance checks. Identify missing evidence. The initial reviewer must be independent of planning and implementation and from a different model family. An advisor who helped shape a change cannot accept it. Return fixes to the original implementer where practical. The same independent reviewer can recheck their own findings using the original reproducer and changed diff. Respect the host's review tools. If it requires a fresh task, use a new review-role `delegate_task` with the prior evidence. Never turn the author into the reviewer.

| Author | Independent reviewer |
| --- | --- |
| Sol, Astra or other OpenAI model | Fresh Opus 5.6@CL or standalone Neon@AGY at `xhigh` |
| Claude | Fresh Astra@CX at normal speed or standalone Neon@AGY at `xhigh` |
| Neon, Helium or another Gemini model | Fresh Opus 5.6@CL or Astra@CX at normal speed |

Only Opus 5.6, standalone Neon and Astra can sign off. Never use Sol, Sonnet, Helium, Hydrogen or a small model for verification, including fallback and visual acceptance. Use actual screenshots and expected interactions for UI review. If a required reviewer is unavailable, report what remains pending.

Count an independent ultracode verification once if it meets the applicable review requirements. For high-risk work, require a fresh cross-family reviewer on the exact final head, independent of the author, planners and earlier review rounds. A returning reviewer’s delta check alone cannot sign off on that head. Never duplicate a qualifying final review. Preserve required tests, browser evidence and live read-back.

## Accept or escalate

Before implementing a change to authentication, provisioning, or a security flow, briefly review who owns the state, which platform primitive already handles it, and what happens on retry or partial failure. Resolve a design choice that needs the user before coding.

Use this sequence for new reviews of work our agents author or fix. Review each new head of someone else’s PR on its merits without counting rounds.

1. **Set the contract.** Every review brief names the revision, supported behavior, acceptance checks, and excluded classes of edge cases. Round 1 audits the full agreed scope. Ask reviewers returning `CHANGES` to tie each blocker to an in-scope failure and give a reproducer or observable evidence. Record out-of-scope observations, including adjacent issues and unrequested refactors, only as non-blocking follow-ups in every round.
2. **Recheck the fix.** Give the reviewer the same contract, prior findings and dispositions, the diff since the reviewed revision, and new check results. Verify the fixes and regressions the delta could introduce. Reopen the full audit only if the architecture or approach changed.
3. **Settle code before visual acceptance.** Once code passes, send the named visual reviewer evidence from that revision. If a later patch affects a reviewed state, refresh its screenshots and recheck that state after code settles. Code and visual checks on one revision may belong to the same round.
4. **Reassess progress.** Use a second-round `CHANGES` or more than three blockers as a prompt to reassess. Round and blocker counts are guidance. Counts alone never require stopping, escalating or seeking approval. The lane lead decides, or the owning orchestrator or Fleet Shadow decides if escalated.

**Continue focused reviews** while the owner can reproduce the remaining in-scope defects on the reviewed revision and identify a specific fix and check that will move the work forward. This can include round 4 or later. Keep one record of the reviewed SHA, all remaining blockers, reproducers, prior attempts and proposed changes. A change of reviewer, implementer or gate carries that history forward.

Keep the fix within the original file scope and preserve shared and cross-connector behavior, even in files already touched. Name the implementer and keep rechecks independent and cross-family. Give them the prior findings, fix diff and check results. The owner may restore a shared edit exactly to the target base and verify unaffected consumers.

Flag any proposed expansion into shared code before editing. Route shared-behavior decisions to the owning coordinator first. The coordinator decides within the delegated scope. Only reserved decisions, scope expansions or missing authority go to the user with one recommendation. For shared connector edits or reversions, the reviewer compares representative unaffected integrations’ descriptions and outcomes before and after the change. Include worst-case input timing when the change affects input processing or performance.

**Stop unproductive loops early.** If fixes repeat, cause new regressions or expose unrelated failures, check the design assumption and implementer fit before another patch. Gather missing evidence, narrow the work, change approach or park it with a reason. Bring the user one recommendation when a design, scope or authority decision needs them. Keep unresolved in-scope blockers open.

**Freeze READY at the reviewed SHA.** Mark READY only when the contract, independent sign-off and all required checks pass. Record the SHA in the handoff. Withdraw READY before any further push and notify the merge owner. Any head change invalidates acceptance. Recheck the delta, repeat required gates and issue a new READY for that head. The merge owner must compare the live head with the recorded SHA immediately before merging and use an expected-head guard where supported. Stop on mismatch. Merge only with existing authority.

On failure, give the owner the reproducer, expected and observed behavior, attempted fix and evidence. Pass scope changes and cross-lane decisions to the owning lead. Record the next action where the project tracks work.
