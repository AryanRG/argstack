---
name: sicko-mode
description: Go deeper on a task using only the model and provider the user selects. Use when the user invokes sicko mode to put spare allowance on a specific route to work.
---

# Sicko mode

`/sicko-mode <model@provider> <task>`

**Pin the route.** Resolve the model and provider shorthand together in the host catalog. In T3, search the provider’s full catalog if the short list omits the model. Ask if the pair is still ambiguous. Use that exact pair for workers and reviewers. If the current chat runs elsewhere, keep it as coordinator and dispatch the substantive work to the selected route. Verify each worker’s provider instance and model from host metadata. If the host cannot address that pair or the route runs out of quota, report what is complete and where work stopped. Get the user’s say-so before switching.

**Go deeper where it matters.** Start with the requested outcome. For a bug, reproduce it and try to disprove the leading explanation. For implementation, exercise awkward inputs and recovery paths. For research, pursue the strongest counterargument. For design, explore different directions or walk the screens and states an ordinary pass would miss. Choose the extra work most likely to change the answer.

On hard steps, raise reasoning effort above the provider default when the route supports it. Choose a level such as `high` or `xhigh` from that model’s advertised options. Honor an explicit user setting. Give one worker room to reason before adding more workers.

**Split independent work.** When delegation is available and authorized, parallelize questions that can be answered independently. Give parallel writers disjoint files or isolated worktrees. Sequence edits when one depends on the other. Send implementation fixes and follow-ups to the original worker with the finding and the expected result.

**Review independently.** For every review or recheck, start a fresh reviewer on the pinned route. In T3, use a new `delegate_task` with the review role. Reserve `t3_thread_send` for implementation follow-ups. Give a rechecker the prior finding, the changed diff and the check results. If the project requires cross-family sign-off, flag that step as pending for a separately authorized review.

**Show what the extra effort bought.** Give the user the result, the evidence that confirmed or changed it, and any material gaps. Honor the task scope and any time or usage budget. Stop when another pass would only repeat the last one, even if allowance remains.
