---
name: sicko-mode
description: Go deeper on a task using only the model and provider the user selects. Use when the user invokes sicko mode to put spare allowance on a specific route to work.
---

# Sicko mode

`/sicko-mode <model@provider> <task>`

**Pin the route.** Resolve the model and provider shorthand together in the host catalog. In T3, search the provider’s full catalog if the short list omits the model. Ask if the pair is still ambiguous. Use that exact pair for workers and eligible reviewers. If the current chat runs elsewhere, keep it as coordinator and dispatch the substantive work to the selected route. Verify each worker’s provider instance and model from host metadata. If the host cannot address that pair or the route runs out of quota, report what is complete and where work stopped. Get the user’s say-so before switching.

**Go deeper where it matters.** Start with the requested outcome. For a bug, reproduce it and try to disprove the leading explanation. For implementation, exercise awkward inputs and recovery paths. For research, pursue the strongest counterargument. For design, explore different directions or walk the screens and states an ordinary pass would miss. Choose the extra work most likely to change the answer.

Honor the active routing policy, including model and speed restrictions. On hard steps, raise effort where the policy and exact route allow it. Choose a level such as `high` or `xhigh` from that model’s advertised options. Honor an explicit user setting. Only use Persistent mode when the user explicitly requests it. Give one worker room to reason before adding more workers.

**Split independent work.** When delegation is available and authorized, parallelize questions that can be answered independently. Give parallel writers disjoint files or isolated worktrees. Sequence edits when one depends on the other. Send implementation fixes and follow-ups to the original worker with the finding and the expected result.

**Review independently.** Check reviewer eligibility before dispatch. Sol and Hydrogen are ineligible for every review and recheck, including visual acceptance. If the pin is ineligible or a cross-family check requires another route, leave review pending until a suitable route is authorized. Otherwise start a fresh reviewer on the pinned route. Reuse an independent reviewer for their own delta where the host permits. On high-risk work require a fresh cross-family reviewer on the final head. Honor host requirements for a new review task. Give a rechecker the prior finding, the changed diff and the check results.

**Show what the extra effort bought.** Give the user the result, the evidence that confirmed or changed it, and any material gaps. Honor the task scope and any time or usage budget. Stop when another pass would only repeat the last one, even if allowance remains.
