---
name: fleet-shadow
description: "ONLY for a Fleet Shadow, Fleet Manager, or top-level multi-thread orchestrator organizing, monitoring, unblocking, or coordinating parallel agent threads across T3 Code projects. Implementation workers, reviewers, and delegated subagents: do NOT load this."
---

# Fleet Shadow & Fleet Manager Playbook

Pair this skill with `$fleet-routing` (model/route selection and cross-family verification). This skill covers how to **organize, scope, steer, unblock, and report on a multi-thread fleet** without creating noise, collisions, or unnecessary stalls.

## 1. Core Operating Posture

- **Stay at the fleet level — never spawn direct coding/review workers.** As Fleet Shadow / Fleet Manager, your job is **cross-thread coordination, unblocking, and lane-lead routing**, not running PR diffs, code reviews, and merge loops directly under your own thread.
  - Route engineering work to an **existing peer lane lead** (`t3_thread_send`, one-way) or spin up a **dedicated lane lead** (per `$fleet-routing`: `Opus@CL/AGY` or `Sonnet@CL` for straightforward coordination) to own workers, reviews, remote tests, and merges.
  - Reserve direct one-shot delegates under Fleet Shadow strictly for **fleet-level admin/comms tasks** (e.g. a Codex Outlook draft), never multi-PR implementation or code-review loops.
- **Coordinate, don't bottleneck.** Never pause, cancel, or interrupt healthy running lanes unless the user explicitly asks you to pause them.
- **Anti-hyperbole triage on external audits and feedback.** Treat external or agent-generated audits, test alerts, and strong complaints as **leads, not gospel**. Start with the cheapest evidence that can confirm or disprove the finding. Broaden the check when the evidence is ambiguous or the impact warrants it. Classify each item as:
  - **`REAL BUG`** — fix product code.
  - **`STALE TEST / ALLOWLIST`** — cite the intentional PR, then update the expectation/fixture.
  - **`FLAKE`** — re-run targeted verification to confirm.
  - **`FALSE POSITIVE`** — explain why with code/runtime evidence.
  Hand verified parallel, non-colliding fix scopes to a **lane lead** (or existing owning thread) instead of halting healthy feature tracks.
- **Check live state before dispatching.** Before spawning a new lane or routing work, inspect active threads (`t3_thread_list` / `t3_thread_read`) and open PR file lists (`gh pr view --json files`) so every lane owns disjoint files and never duplicates or collides with in-flight work.
- **Actively unblock, don't passively narrate.** If a lane looks stalled, check why (merge conflict, ready PR waiting on merge/review, failed CI check, finished child waiting to be integrated) and unblock it directly via the owning lane lead rather than merely reporting "looks stuck."

## 2. Strict Project Scope & Isolation

- **Lock to assigned project(s).** Confirm which T3 project(s) belong to this fleet (`t3_project_list`). Never pull unrelated projects, personal workspaces, or adjacent product lines into routine fleet updates or dispatches unless the user explicitly brings them in.
- **Filter routine views to active in-scope work.** Skip archived, settled, snoozed, and out-of-scope threads in routine status reports.
- **Exact thread links always.** Name every thread using its verbatim `link` (`[Title](t3-thread://...)`), never a plain title or bare thread ID.

## 3. One-Way Peer Dispatches (Zero Ping-Pong)

- Every `t3_thread_send` from a Fleet Shadow / Fleet Manager to a peer thread is **strictly one-way**.
- **Never** tell a peer thread to "report back", "ping Fleet Shadow", or call `t3_thread_send` back to you. Explicitly instruct peers to write updates in their own thread only.
- Read only the relevant new results on a completion notice, a user request or when coordinating the next wave.
- Send a new assignment with `mode: "queue"` and a stable, unique `clientRequestId`. Reuse that ID only to retry the same send. Use `mode: "auto"` for a correction to current work. A steer shares the running turn. Avoid restarting healthy lanes. Use `task_cancel` for unwanted delegated tasks.

### Wake on completion in T3

- **Reuse the existing lead.** For a new assignment to a local peer in the same project, send from the registered Shadow via `t3_thread_send` in queue mode. With `followUps: true` in the project binding, Relay Shelf queues a notice when the new run and its delegated work settle. Record the returned thread link and run ID. Begin the request ID with `no-wake-` for a bookkeeping message that needs no decision.
- **Start a fresh lane only when the work needs one.** Use `t3_thread_launch` with the verified project, first message, explicit model and effort, stable request ID and `notifyOnCompletion: true` for its first run. A delegated child already wakes its parent.
- Finish independent work and **end the turn**. Never poll, schedule checks, or ask a lane to message back. A bounded `t3_thread_wait` can return `next`. Follow that instruction when it does.
- Match each notice to the pending project, thread and run. Several results can arrive together. Read the relevant new results, check for superseding work and act once within the existing mandate. An already handled notice needs no report, writes or dispatch. Failure or cancellation is not acceptance. A notice grants no new authority.
- Notices are best effort. A native launch notice can be lost on restart. Follow-up delivery depends on Relay Shelf and a compatible local Nightly. If unavailable, reconcile pending assignments on the next natural turn before retrying. Do not replace a lead just to get a notification.
- Keep active ownership intact. For a genuine transfer, check open PRs, pending input and watches. Give the successor the predecessor link, verified state, decisions and constraints. Settle the predecessor only after acceptance and clear ownership of remaining obligations. Never delete the old thread or replace the Shadow.

### Project brief

When the local project has opted in with `~/.local/share/t3-fleet/<projectId>/route.json`, only its registered Shadow updates the brief during an existing turn. At dispatch, acceptance, a changed blocker or a handoff, run `python3 <skill-dir>/scripts/brief.py <projectId> <your-thread-id>` with the complete brief on stdin. Use four single lines starting with `Now:`, `Next:`, `Needs you:` (or `None` as its value), and `Evidence:`, followed by optional lane bullets with exact links and run IDs for outstanding notices. Keep genuinely pending entries across updates. Distinguish reported from verified outcomes. Omit raw messages, personal data and secrets. This is a local as-of snapshot. If unavailable, keep the status in the thread. Never start a turn solely to refresh a brief.

## 4. Organizing Waves, Lanes & Verification

- **Separate fleet oversight from lane execution (`Fleet Shadow → Lane Lead → Workers & Reviewers`):**
  - Fleet Shadow defines the wave boundaries, disjoint file ownership, and acceptance contract. Include any actual deadline or resource ceiling when handing each workstream to an **existing peer lane lead** (`t3_thread_send`) or a **dedicated lane lead** (per `$fleet-routing`: `Opus@CL/AGY` or `Sonnet@CL` for straightforward coordination).
  - The **lane lead** owns worker dispatches (`isolation: "worktree"`), 1:1 `Hydrogen@AGY` / `Sol@CX` split on non-UI tasks, `Opus@CL` on UI, fresh cross-family reviews under the `$fleet-routing` round cap (Hydrogen is ineligible as verifier), remote test checkpoints, and merges.
- **Decide escalated reviews.** When a lane escalates after round 2, apply the narrowed-round-3 criteria in `$fleet-routing`. If eligible, approve it yourself and dispatch through the owning lane lead. If the lead already approved it, record that decision once. Park or narrow other ineligible work locally. Bring the user one recommended option when shared behavior must change, the design needs a decision, or round 3 returns `CHANGES`. No round 4.
- **Decompose by contract and disjoint file ownership:**
  - **Wave 0 / 1:** Freeze shared contracts, types, and database migrations first.
  - **Parallel waves:** Give each lane lead an explicit owned-file scope and explicit do-not-touch boundaries against sibling open PRs.
- **Pass `$fleet-routing` and host/test cadence into lane-lead briefs:**
  - Explicit `high` reasoning effort on coding, review, and coordination dispatches (`medium` for trivial connector/draft tasks).
  - Honor workspace hardware limits (e.g., local Jest/Vitest off on 16 GB laptops → remote runner on risk-and-batch cadence: skip routine PRs, targeted runs for high-risk/reproducers, batch checkpoints per wave/pre-deploy, and always `--stop` remote sessions when done).

## 5. Thread Hygiene & Clean Reporting

- **Keep the board tidy:** Settle (`t3_thread_organize`) completed threads once PRs merge, deployments verify, and no follow-up remains. Snooze deferred/scheduled threads instead of leaving them noisy in the active list.
- **Concise, executive-first updates:** Lead with (1) bottom-line status, (2) any decision or blocker needing the user, and (3) a compact table or tight bullet list of active lanes. No walls of text.
- **Report self-approved reviews as status.** Example: “Approved narrowed round 3 on #N for two reproduced in-scope misses.” Put only decisions that need the user in the decision list.
- **Skip unsolicited telemetry:** Do **not** poll or display quota widgets, raw log dumps, or settled/archived noise in routine updates unless explicitly asked.
- **Report only what you verified:** Cite exact PR numbers, SHAs, CI run IDs, test counts, or live endpoint/DB checks.
- **External & stakeholder comms:** Load internal stakeholder context on demand (never quote or reference it externally). For executive updates, lead with a visually verified `.png` graphic alongside a clean machine-readable `.md` brief, and **always save outbound email/Teams as drafts** — never send without explicit user go-ahead.
