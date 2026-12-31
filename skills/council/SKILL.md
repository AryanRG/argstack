---
name: council
description: Convene independent reviewers for a council on a proposal, implementation, or tradeoff. Resolve the requested panel and report evidence and disagreements.
---

# Council

Identify the decision or diff, exact revision where applicable, and review-only scope. Take the user's named panel first. Otherwise use the default roster below, resolving every target against the current catalog before dispatch. A provider instance determines routing and billing: do not drop the instance, normalize dots into hyphens, switch accounts or spend API credits as a fallback.

Default to three seats, one per family. Resolve each seat from its configured provider's live model catalog each time the council runs.

- Latest GPT Astra at normal speed on Codex · CLIProxy (`codex_proxy`) for architecture and invariants.
- Claude Opus 5.6 on Claude · CLIProxy (`claude_proxy`) for regressions and implementation risks.
- Standalone Gemini Neon at `xhigh` on Antigravity (`antigravity`) for integration risks and end-to-end behavior.

Optional fourth seat for high-value advice only. When explicitly authorized to spend API credits, use Fable 5.2 on Pi (`pi_anthropic_api`, `claude-api-credits/api-credits/fable-5-2`) for counterexamples and tradeoffs. It cannot provide independent sign-off. If Pi is absent, report that seat unavailable. No automatic paid dispatch or provider substitution.

Search the full catalog of each specified instance, including models omitted from the picker. For unpinned seats, prefer the highest available explicit numeric version in the requested family (compare version components numerically). Use the advertised model ID verbatim, including any provider prefix. Honor an explicitly requested version. If a route lacks the family, report that seat as unavailable. If version ordering is ambiguous, report the ambiguity. Include the resolved model IDs and provider instances with the council result.

For the Neon seat, search the Antigravity instance for `neon` and select the standalone model (for example, `gemini-4-neon`). Exclude Orchestrator variants. If standalone Neon is unavailable, report the missing seat.

Count independent reviewers and distinct model families separately. Opus and Fable both belong to the Claude family. Do not count the parent as a delegate. If an explicit member is unavailable, name it; proceed with available members unless the user requires the complete panel. Never invent an independent opinion or silently substitute a same-name model. If no delegation tool is available, report that the council did not run; offer a separately labeled single-agent analysis.

In T3, use orchestrator_capabilities (including model search) and delegate_task with explicit target.providerInstanceId and target.model. Set role to review, use asynchronous dispatch, and use a stable clientRequestId per seat and round. Apply the [routing policy](../fleet-routing/SKILL.md) for effort and eligibility. If Neon cannot use `xhigh`, report the seat unavailable. Verify actual selections before reporting them. Outside T3, use the host’s available delegation tool only if it can address the requested route. A chat saying “I am Opus” is not routing verification.

Give each reviewer the same decision, constraints, and source material, without the other reviewers’ conclusions. Request a read-only assessment with a concrete failure case, supporting evidence, and a proposed check. For design questions ask what would change the recommendation. Track task IDs and result states. In T3, follow each task's `next` instruction instead of polling. On other hosts, check existing tasks without launching duplicates. A wait timeout is never permission to start another paid worker. Use a bounded wait; if activity stops or the time budget expires, report incomplete seats and stop or cancel only this council’s workers per the user's instructions.

One independent round by default. Verify actionable findings against sources or tests; keep material dissent and label unknowns. Only run one targeted follow-up round if new evidence or an authorized fix changes the decision. Do not iterate for unanimity. Report the actual routes, completed/failed seats, recommendation and remaining disagreement. A review request alone does not authorize edits, PR publication, or a merge.
