---
name: fleet-routing
description: Choose lane leads, workers and independent reviewers for delegated engineering work across T3 and Codex provider pools. Use when a user asks to split work into lanes, dispatch workers or choose a verification route.
---

# Fleet routing

Keep the user's chosen lead in charge. A lead can dispatch a worker directly. Add a lane lead when a workstream needs its own owner for decisions, worker coordination and acceptance. Apply it when delegation is authorized. Honor explicit instructions for the current task and applicable repository checks.

For new dispatches, the lane lead owns the review scope and round count. The owning orchestrator watches for repeated findings, fixes that introduce regressions, and work that has shifted outside the implementer's specialty. Either can intervene at the first sign of churn, within the authority already delegated.

Use short route names in briefs and handoffs: **CX** = Codex CPA, **CL** = Claude CPA, **K** = Kiro CPA, **AGY** = Antigravity, **Codex** = the direct Codex provider. Write model and route together, e.g. `Opus@CL` or `Sol@CX`. CPA handles account allocation within each pool. When two routes suit the task and both report current quota, favor the pool with more usable capacity relative to its reset. Neon parents, standalone Neon workers and Hydrogen workers share AGY Gemini quota. After a quota error, repeated throttling, or sustained delays that block the lane, give the next eligible implementation to Sol@CX. Opus on AGY draws on a separate Claude quota. When T3 has no AGY quota reading, proceed with visible workload and recent dispatches. Treat remaining AGY capacity as unknown. Skip routes known to be exhausted or unavailable. If headroom cannot be compared, favor the less busy eligible pool for that model family. When visible workloads offer no preference, alternate using the last comparable dispatch visible to the lead. Keep an active worker on its route.

**Reasoning effort.** For every new dispatch (lane lead, worker, advisor, reviewer or recheck), explicitly select `high` when the route supports it. Use the effort option advertised for that exact model and provider. The owning orchestrator or lane lead may lower effort for a mechanical inventory or simple coordination, or raise it for a difficult task. An explicit user choice takes precedence. If the route offers effort levels without `high`, the lead chooses a supported level. If it exposes no effort control, omit the option.

For AGY workers in T3, use `delegate_task` with `target.providerInstanceId: "antigravity"` and the exact worker slug (`gemini-4-neon`, `gemini-4-hydrogen`, or `claude-opus-5-5`). Search the full catalog if the shortlist omits a model.

## Choose who does the work

| Decision | Default route |
| --- | --- |
| Someone needs to own a lane | **Opus 5.5 on CL or AGY**. When quota is unknown, count substantial UI/UX work on CL alongside other active Opus work. If CL is carrying that work and AGY Claude is less busy, give the next eligible lane to AGY. Start on CL when neither workload nor prior dispatch is visible. Sonnet 5.5 on CL can own straightforward coordination. Opus on K is the fallback when neither Opus route is available. |
| The scope is bounded and the answer is cheap to check | **Haiku 5.5 · K**. Examples include matching issues, inventorying callers and implementing a function against an executable contract. |
| The failure is open-ended and you still need to find a reproducer or a discriminating signal | **Kiro Auto · K**, model ID `kiro-auto`, with the relevant tools. Give it the observed failure, repo or data source, and a condition that distinguishes a fix from a guess. |
| A failing command or test gives the worker a repeatable feedback loop | **Hydrogen@AGY** owns terminal debugging, implementation and repair. Give it the command, expected behavior and relevant files. |
| UI/UX implementation | **Opus 5.5 · CL** builds the interface. Use the visual acceptance guidance below for review. |
| The hard part of a non-UI change is reconciling a contract across components or repos | Give **standalone Neon@AGY** first choice. For example, ask it to align the retry status a starter emits with how a coordinator interprets it. |
| A non-UI implementation or fix has a clear contract | **Hydrogen@AGY** and **Sol@CX** can each own the whole change, including multi-file fixes. Use a permitted acceptance check such as a contract comparison or hosted CI result when local tests are off. Escalate a narrowed hard problem to Astra on CX with the failing example and what the worker tried. |
| The work requires Chrome automation, computer use, or the Teams or Outlook connectors | Use **Codex**. If the required tool is only available in the Codex app, hand that step to the app. |

For new non-UI assignments either Hydrogen or Sol can own, aim for **1:1 by implementation dispatches**. Choose the worker with fewer recent comparable assignments visible to the lead. Start with Hydrogen on a tie or with no history. For two equally suitable parallel tasks, give one to each. Count each explicit implementation worker once, including in-flight work. Exclude reviews and parent turns from that count. Honor explicit routes, required tools and capacity limits.

Use a plain brief with the outcome, owned files or issue, relevant tools, and an observable acceptance condition. Include a deadline or resource limit when one actually applies. For an exact scheduling or data problem, give the worker Python or SQL and a way to check its answer. When delegating a lane, pass the applicable routes and explicitly authorize the lead to dispatch within that scope. Confirm the selected provider, model and reasoning effort when the host exposes them. Report an unavailable route before claiming a worker ran there.

## Accept or escalate

Run the permitted executable acceptance check first. If execution is restricted, give the reviewer the available evidence and identify what remains unverified. Carry applicable workspace testing and capacity instructions into delegated briefs. When judgment matters, give a fresh, full-capability reviewer the expected behavior, the change and the check results. For general verification, choose one reviewer from a different model family than the author. Give the review to a fresh instance that took no part in planning or implementing the change. Use standalone Neon for a Neon review assignment.

Before implementing a change to authentication, provisioning, or a security flow, briefly review who owns the state, which platform primitive already handles it, and what happens on retry or partial failure. Resolve a design choice that needs the user before coding.

For new dispatches, use this review sequence. The round cap governs our agents’ fix loops. When reviewing someone else’s PR, assess each new head on its merits.

1. **Set the contract.** Every review brief names the revision, supported behavior, acceptance checks, and excluded classes of edge cases. Round 1 audits the full agreed scope. Ask reviewers returning `CHANGES` to tie each blocker to an in-scope failure and give a reproducer or observable evidence. Record out-of-scope observations, including adjacent issues and unrequested refactors, only as non-blocking follow-ups in every round.
2. **Recheck the fix.** Give the fresh reviewer the same contract, prior findings and dispositions, the diff since the reviewed revision, and new check results. Verify the fixes and regressions the delta could introduce. Reopen the full audit only if the architecture or approach changed.
3. **Settle code before visual acceptance.** Once code passes, send the named visual reviewer evidence from that revision. If a later patch affects a reviewed state, refresh its screenshots and recheck that state after code settles. Code and visual checks on one revision may belong to the same round.
4. **Decide at round 2.** A second-round `CHANGES` stops automatic patching. Record the reviewed SHA, remaining blockers, reproducers and proposed delta. The lane lead owns the decision. If the lane has escalated, the owning orchestrator or Fleet Shadow decides; one approval covers the lane.

**One narrowed round 3.** The owner may authorize it without asking the user when all of the following hold:

- There are one to three blocking findings, each reproduced on the reviewed revision and within the agreed contract.
- The fix fits the PR’s original file scope and preserves shared and cross-connector behavior. A shared file already in the PR still needs this check. The owner may drop an earlier shared edit by restoring it exactly to the target base and verifying unaffected consumers.
- The owner names the implementer and a fresh cross-family reviewer. Give that reviewer the prior findings, the fix diff and its checks. Recheck the fixes and any regressions introduced by that delta.

Flag any proposed expansion into shared code before editing. If shared behavior must change, take one recommendation to the user. For shared connector edits or reversions, the reviewer compares representative unaffected integrations’ descriptions and outcomes before and after the change. Include worst-case input timing when the change affects input processing or performance.

When round 2 uncovers new defects in different areas that the first fixes did not introduce, stop and check the design assumption they share. If the design is at fault, propose a redesign to the user and skip round 3. For other ineligible cases, such as four blockers, missing evidence or a new file outside scope, the owner gathers evidence, drops unnecessary changes or parks the PR. Keep all remaining blockers together when judging eligibility.

**If round 3 returns `CHANGES`, park the PR, bring the user one recommendation, and stop. No round 4.** Changing reviewer, implementer or gate does not reset the count. Accept when the contract and required checks pass. Merge only with existing authority.

| Work under review | Independent verifier |
| --- | --- |
| Sol- or Astra-written code | Fresh Opus on CL or AGY, or standalone Neon on AGY. |
| Claude-written code, including Haiku | Prefer fresh standalone Neon on AGY for routine code reviews and scoped rechecks. Use fresh Sol or Astra on CX for higher-risk changes such as permissions, state transitions, migrations or cross-service contracts. |
| Kiro Auto output | Fresh Sol on CX or standalone Neon on AGY. Prefer Astra on CX for difficult changes. Auto’s underlying model is opaque. |
| Neon- or Hydrogen-written work | Fresh Sol or Astra on CX. If CX is unavailable or busy, use fresh Opus on CL or AGY. Opus on either route is an independent model family for Gemini-authored work. |
| UI/UX implementation and visual acceptance | Default to fresh Sol on CX for visual acceptance. Use fresh Fable on K when the task explicitly assigns it visual acceptance. Give the reviewer the diff, actual screenshots, intended behavior and relevant states. Exercise the interaction when permitted and needed to demonstrate the behavior. |

Any lane lead may consult **Fable@K** (`claude-fable-5.2`) when they need help with an architecture decision, a consequential tradeoff, design or taste, or another question that would benefit from a second opinion. The lead can initiate the consult within the delegated scope. Give Fable the actual question, relevant constraints, and options or evidence already available. The lead owns the decision and records the rationale when it affects the lane. An advisory opinion does not fulfill an independent acceptance check.

Use full-capability independent verifiers and exclude Hydrogen from verifier routes, including fallbacks. If a required route is unavailable, report it and follow the host’s provider-selection rules. Preserve repository-required checks and reviews.

On failure, pass the reproducer, expected and observed behavior, attempted fix and evidence to the next worker. Return changes in scope or cross-lane commitments to the owning lead. Record the result and next action on the shared issue when the workflow calls for it.

For example, on a retry-status feature, Haiku can inventory call sites, Sol can implement the API, Opus can build the UI, and Auto can investigate an unexplained sorting failure. A Hydrogen worker can reproduce and repair a failing retry test. A fresh standalone Neon can review the Sol-written contract if it took no part in planning or implementing it. Where executable checks are permitted, reproduce a failed run followed by a successful retry, reload the UI and verify the order. Use a fresh Sol to review the Opus-built interface.
