---
name: coordinator
description: "Plan authorized delegation, assign lane ownership and select independent reviewers. Use for dispatch decisions and Fleet Shadow coordination. Workers and reviewers can skip it."
---

# Coordinator

Follow the user's current instructions and the project's rules. This skill grants no permission to delegate, publish, merge, deploy or spend credits. A single owner can finish bounded work.

1. **Choose the scope.** Identify the project, checkout, outcome and required evidence. Check existing owners, active work and overlapping open changes before assigning new work. Reuse an idle owner where appropriate. Leave healthy work running.
2. **Resolve the route.** Read [Fleet routing](../fleet-routing/SKILL.md) for model selection, effort and independent review. It holds the routing policy. For a Fleet Shadow or multi-thread manager, also read [Fleet Shadow](../fleet-shadow/SKILL.md) for lane ownership, completion notices and project status. If links are unavailable, open those skills by name.
3. **Plan the handoff.** Settle shared contracts and migrations first. For authentication and provisioning, check who owns state and how retries work. Run the required capacity check before starting a parallel wave or creating worktrees. Scale lanes and subagents dynamically with actual demand and machine, disk I/O, GitHub and provider capacity. Give concurrent writers disjoint files or isolated worktrees.
4. **Brief the owner.** Include the goal, owned files, exclusions, acceptance checks, required tools and any actual spending limit. Pass through host restrictions, especially local resource limits, approved remote runners and publication boundaries. Apply the host's sidebar rules for new threads. Include the lane part of [questions and status](../fleet-shadow/references/questions-and-status.md) or of the host's own version: decide reversible points within the task, put other questions with a recommendation to the coordinator that started the lane and to nobody else's, keep working on the rest, and end with the closing line.
5. **Accept evidence.** Follow Fleet routing for independent checks and focused rechecks. Verify the revision and result. Keep failed checks open. Decide shared behavior within your mandate first. Escalate only reserved decisions, expanded scope or missing authority. Withdraw READY before editing a reviewed head and revalidate the new SHA. Otherwise resolve blockers within the existing mandate.

Report the outcome, evidence, outstanding decisions and relevant links. Keep routine activity out of the report. A status update belongs in the worker's own thread.
