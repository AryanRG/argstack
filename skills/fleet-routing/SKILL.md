---
name: fleet-routing
description: Choose lane leads, workers and independent reviewers for delegated engineering work across T3 and Codex provider pools. Use when a user asks to split work into lanes, dispatch workers or choose a verification route.
---

# Fleet routing

Keep the user's chosen lead in charge. A lead can dispatch a worker directly. Add a lane lead when a workstream needs its own owner for decisions, worker coordination and acceptance. Honor the user's model choices and repository-specific checks. On Aryan's machine, read `~/.config/t3-agent-rules/fleet-routing.md` for current routes and project overrides.

Use short route names in briefs and handoffs: **CX** = Codex CPA, **CL** = Claude CPA, **K** = Kiro CPA, **Codex** = the direct Codex provider. Write model and route together, e.g. `Opus@CL` or `Sol@CX`. CPA handles account allocation within each pool.

## Choose who does the work

| Decision | Default route |
| --- | --- |
| Someone needs to own a lane | **Opus 5.5 · CL**, default effort. Use Sonnet 5.5 on CL for straightforward coordination. Opus on K is the fallback if the Claude route is unavailable. |
| The scope is bounded and the answer is cheap to check | **Haiku 5.5 · K**, default effort. Examples include matching issues, inventorying callers and implementing a function against an executable contract. |
| The cause or fix still needs discovery | **Kiro Auto · K**, model ID `kiro-auto`, with the relevant tools. Give it the observed failure, repo or data source, and a condition that distinguishes a fix from a guess. |
| UI/UX implementation | **Opus 5.5 · CL** builds the interface. Hand the diff, screenshots and expected behavior to a fresh **Sol 6.2 · CX** for review. |
| A substantial non-UI change is already understood | **Sol 6.2 · CX** for multi-file implementations, contracts and migrations. Escalate a narrowed implementation problem to Astra 6.2 with the failing example and what Sol tried. |
| The work requires Chrome automation, computer use, or the Teams or Outlook connectors | Use **Codex**. If the required tool is only available in the Codex app, hand that step to the app. |

Use a plain brief with the outcome, owned files or issue, relevant tools, and an observable acceptance condition. Keep routine effort at the provider default. For an exact scheduling or data problem, give the worker Python or SQL and a way to check its answer. When delegating a lane, pass the applicable routes and explicitly authorize the lead to dispatch within that scope. Confirm the selected provider and model when the host exposes them. Report an unavailable route before claiming a worker ran there.

## Accept or escalate

Run the executable acceptance check first. When judgment matters, use a fresh, full-capability reviewer with the expected behavior, the change and the check results.

| Work under review | Independent verifier |
| --- | --- |
| Sol- or Astra-written code | Opus 5.5 on CL |
| Other Claude-written code, including Haiku, or Kiro Auto output | Astra 6.2 on CX. Auto's underlying model is opaque. |
| UI/UX implementation and visual acceptance | Sol 6.2 on CX reviews the diff, actual screenshots, intended behavior and relevant states. Exercise the interaction as well when a screenshot alone cannot demonstrate it. |

Use Fable 5.2 on **K** (`claude-fable-5.2`) selectively for advisory work: choosing between credible design directions, weighing a consequential tradeoff, or critiquing hierarchy and taste when several versions pass acceptance. Give it the alternatives, audience and decision to make. The lead owns the decision.

Use a full-capability model for independent verification. An explicit project review assignment in the local fleet rule takes precedence.

On failure, pass the reproducer, expected and observed behavior, attempted fix and evidence to the next worker. Return changes in scope or cross-lane commitments to the owning lead. Record the result and next action on the shared issue when the workflow calls for it.

For example, on a retry-status feature, Haiku can inventory call sites, Sol can implement the API, Opus can build the UI, and Auto can investigate a sorting failure. Before requesting review, reproduce a failed run followed by a successful retry, reload the UI and verify the order. Use Opus to review the Sol-written API contract and a fresh Sol to review the Opus-built interface.
