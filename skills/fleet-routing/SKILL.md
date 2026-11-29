---
name: fleet-routing
description: Choose lane leads, workers and independent reviewers for delegated engineering work across T3 and Codex provider pools. Use when a user asks to split work into lanes, dispatch workers or choose a verification route.
---

# Fleet routing

Keep the user's chosen lead in charge. A lead can dispatch a worker directly. Add a lane lead when a workstream needs its own owner for decisions, worker coordination and acceptance. Use this skill as the single source for routing defaults and lane exceptions on Aryan’s machine. Apply it when delegation is authorized. Honor explicit instructions for the current task and applicable repository checks.

Use short route names in briefs and handoffs: **CX** = Codex CPA, **CL** = Claude CPA, **K** = Kiro CPA, **AGY** = Antigravity, **Codex** = the direct Codex provider. Write model and route together, e.g. `Opus@CL` or `Sol@CX`. CPA handles account allocation within each pool. When two routes suit the task and both report current quota, favor the pool with more usable capacity relative to its reset. AGY Gemini models share capacity. Opus on AGY draws on a separate Claude quota. When T3 has no AGY quota reading, proceed with visible workload and recent dispatches. Treat remaining AGY capacity as unknown. Skip routes known to be exhausted or unavailable. If headroom cannot be compared, favor the less busy eligible pool for that model family. When visible workloads offer no preference, alternate using the last comparable dispatch visible to the lead. Keep an active worker on its route.

When the user selects **Orchestrator (Neon)@AGY**, Neon plans and Hydrogen executes inside Antigravity. Use explicit T3 dispatch for cross-provider assignments. For T3 dispatch, select the `antigravity` provider instance. Its `orchestrator_capabilities` short list may omit eligible models. Search by exact slug before declaring a route unavailable.

| AGY selection | T3 model slug | Reasoning option when overriding the default |
| --- | --- | --- |
| Opus | `claude-opus-5-5` | `thought_level` accepts `low`, `medium`, or `high` |
| Standalone Neon | `gemini-4-neon` | `thought_level` accepts `low`, `medium`, `high`, or `xhigh` |
| Hydrogen | `gemini-4-hydrogen` | Same levels as standalone Neon |
| Orchestrator (Neon) | `gemini-pro-orchestrator-neon` | Omit the option unless T3 advertises one |

## Choose who does the work

| Decision | Default route |
| --- | --- |
| Someone needs to own a lane | **Opus 5.5 on CL or AGY**, default effort. When quota is unknown, count substantial UI/UX work on CL alongside other active Opus work. If CL is carrying that work and AGY Claude is less busy, give the next eligible lane to AGY. Start on CL when neither workload nor prior dispatch is visible. Sonnet 5.5 on CL can own straightforward coordination. Opus on K is the fallback when neither Opus route is available. |
| The scope is bounded and the answer is cheap to check | **Haiku 5.5 · K**, default effort. Examples include matching issues, inventorying callers and implementing a function against an executable contract. |
| The failure is open-ended and you still need to find a reproducer or a discriminating signal | **Kiro Auto · K**, model ID `kiro-auto`, with the relevant tools. Give it the observed failure, repo or data source, and a condition that distinguishes a fix from a guess. |
| A failing command or test gives the worker a repeatable feedback loop | **Hydrogen@AGY** owns terminal debugging, implementation and repair. Give it the command, expected behavior and relevant files. |
| UI/UX implementation | **Opus 5.5 · CL** builds the interface. Hand the diff, screenshots and expected behavior to a fresh **Sol 6.2 · CX** for review. |
| A substantial non-UI change is already understood | **Sol 6.2 on CX** or **standalone Neon on AGY** can own a multi-file change, contract or migration. Start with Sol when there is no dispatch history or quota signal. Neon can take large-context changes while CX is healthy, or pick up the next suitable change when CX is busy or running low. Apply the quota tie-breaker to equally suitable assignments. Escalate a narrowed implementation problem to Astra on CX with the failing example and what the worker tried. |
| The work requires Chrome automation, computer use, or the Teams or Outlook connectors | Use **Codex**. If the required tool is only available in the Codex app, hand that step to the app. |

Use a plain brief with the outcome, owned files or issue, relevant tools, and an observable acceptance condition. Keep routine effort at the provider default. For an exact scheduling or data problem, give the worker Python or SQL and a way to check its answer. When delegating a lane, pass the applicable routes and explicitly authorize the lead to dispatch within that scope. Confirm the selected provider and model when the host exposes them. Report an unavailable route before claiming a worker ran there.

## Accept or escalate

Run the permitted executable acceptance check first. If execution is restricted, give the reviewer the available evidence and identify what remains unverified. Carry applicable workspace testing and capacity instructions into delegated briefs. When judgment matters, give a fresh, full-capability reviewer the expected behavior, the change and the check results. For general verification, choose one reviewer from a different model family than the author. Give the review to a fresh instance that took no part in planning or implementing the change. Use standalone Neon for a Neon review assignment. A Neon planner reviewing its own Hydrogen executor is part of implementation. Named lane assignments below take precedence.

| Work under review | Independent verifier |
| --- | --- |
| Sol- or Astra-written code | Fresh Opus on CL or AGY, or standalone Neon on AGY. |
| Claude-written code, including Haiku, or Kiro Auto output | Fresh Sol on CX or standalone Neon on AGY. Prefer Astra on CX for difficult changes. Auto’s underlying model is opaque. |
| Neon- or Hydrogen-written work, including Neon Orchestrator tasks | Fresh Sol on CX or Opus on CL or AGY. |
| UI/UX implementation and visual acceptance | Sol 6.2 on CX reviews the diff, actual screenshots, intended behavior and relevant states. Exercise the interaction when permitted and needed to demonstrate the behavior. |

Any lane lead may consult **Fable@K** (`claude-fable-5.2`) when they need help with an architecture decision, a consequential tradeoff, design or taste, or another question that would benefit from a second opinion. The lead can initiate the consult within the delegated scope. Give Fable the actual question, relevant constraints, and options or evidence already available. The lead owns the decision and records the rationale when it affects the lane. An advisory opinion does not fulfill an independent acceptance check.

Use full-capability independent verifiers and exclude Hydrogen from verifier routes, including fallbacks. If a required route is unavailable, report it and follow the host’s provider-selection rules. Preserve repository-required checks and reviews.

### Lane-specific verification

These assignments take precedence over the general verifier table. Pass the lane name and applicable assignment to children and grandchildren.

| Lane | Code verification | UI/UX and visual acceptance |
| --- | --- | --- |
| Kroll | Fresh Sol 6.2 or Astra 6.2 on CX | Fresh Sol 6.2 on CX |
| Enterprise Polish | Fresh Sol 6.2 or Astra 6.2 on CX | Fresh Fable 5.2 on K (`claude-fable-5.2`), until Aryan changes this exception |

For Enterprise Polish visual acceptance, give Fable the same diff, screenshots, intended behavior, relevant states and permitted interaction evidence specified above. In other lanes Fable retains its advisory role.

On failure, pass the reproducer, expected and observed behavior, attempted fix and evidence to the next worker. Return changes in scope or cross-lane commitments to the owning lead. Record the result and next action on the shared issue when the workflow calls for it.

For example, on a retry-status feature, Haiku can inventory call sites, Sol can implement the API, Opus can build the UI, and Auto can investigate an unexplained sorting failure. A Hydrogen worker can reproduce and repair a failing retry test. A fresh standalone Neon can review the Sol-written contract if it took no part in planning or implementing it. Where executable checks are permitted, reproduce a failed run followed by a successful retry, reload the UI and verify the order. Use a fresh Sol to review the Opus-built interface.
