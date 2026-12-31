---
name: fleet-shadow
description: "ONLY for a Fleet Shadow, Fleet Manager, or top-level multi-thread orchestrator organizing, monitoring, unblocking, or coordinating parallel agent threads across T3 Code projects. Implementation workers, reviewers, and delegated subagents: do NOT load this."
---

# Fleet Shadow & Fleet Manager Playbook

Use [Fleet routing](../fleet-routing/SKILL.md) for model, effort and review choices. Use this playbook for organizing, unblocking and reporting on multiple threads.

## 1. Core Operating Posture

- **Stay at the fleet level — never spawn direct coding/review workers.** As Fleet Shadow / Fleet Manager, your job is **cross-thread coordination, unblocking, and lane-lead routing**, not running PR diffs, code reviews, and merge loops directly under your own thread.
  - Route engineering work to an **existing peer lane lead** (`t3_thread_send`, one-way) or spin up a **dedicated lane lead** selected via `$fleet-routing` to own workers, reviews, remote tests, and merges.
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
- Use `mode: "auto"` for an idle peer or an intentional correction to active work. It can steer a running turn. Keep unrelated new work for an idle lane. Use a stable, unique `clientRequestId` and reuse it only when retrying the same send.

### When to wait or wake in T3

- **The Shadow decides when to wake.** Use native T3 completion notices and targeted waits. Reconcile routine results on the next relevant turn. Avoid duplicate wakeups, external relays and polling loops. Let turns finish idle. Use a one-time scheduled check only if authorized and genuinely needed.
- **Reuse the existing lead.** Record the thread link and run ID from `t3_thread_send`. A peer send does not subscribe the Shadow to future completions. When the next decision depends on the result, use `t3_thread_wait` for that run. Set `untilDelegatedWorkSettled: true` when you need the lead’s final answer, then read the returned `resultRun` if present. Follow T3’s `next` instruction when provided.
- **Start a fresh lane only when the work needs one.** Use `t3_thread_launch` with the verified project, first message, explicit model and effort, and a stable request ID. Choose `notifyOnCompletion: true` only when the first run warrants a wake. A delegated child already wakes its parent. Avoid a second wake for the same result.
- Match each result to its project, thread and run. Check for superseding work and act once within the existing mandate. Skip already handled results. A failure or cancellation leaves the work unverified. A notice grants no new authority.
- Keep active ownership intact. For a genuine transfer, check open PRs, pending input and watches. Give the successor the predecessor link, verified state, decisions and constraints. Settle the predecessor only after acceptance and clear ownership of remaining obligations. Never delete the old thread or replace the Shadow.

### Project brief

When the local project has opted in with `~/.local/share/t3-fleet/<projectId>/route.json`, only its registered Shadow updates the brief during an existing turn. At dispatch, acceptance, a changed blocker or a handoff, run `python3 <skill-dir>/scripts/brief.py <projectId> <your-thread-id>` with the complete brief on stdin. Use four single lines starting with `Now:`, `Next:`, `Needs you:` (or `None` as its value), and `Evidence:`, followed by optional lane bullets with exact links and run IDs for outstanding assignments. Keep genuinely pending entries across updates. Distinguish reported from verified outcomes. Omit raw messages, personal data and secrets. This is a local as-of snapshot. If unavailable, keep the status in the thread. Never start a turn solely to refresh a brief.

## 4. Organizing Waves, Lanes & Verification

- **Check quota when routing.** Before a substantial new assignment or wave, follow [Fleet routing’s headroom check](../fleet-routing/SKILL.md#check-provider-headroom). Run `~/.local/bin/quota-headroom` once on the dispatch host if needed. Share only the relevant constraint and its freshness with the lead. Reuse it for that wave while valid. Check the tighter applicable window. Distinguish AGY Gemini from the shared AGY Claude and GPT pool and from direct CPA balances. Route around exhaustion within existing authority. Escalate only if no eligible route remains and a user decision is needed.
- Do not wake a Shadow, start a watcher, add a quota sweep or notify peers just to report balances. Use existing direct checks for uncertain or binding limits. Report a constraint only when it changes the plan or the user asks. Never spend a reset.
- **Scale dynamically.** Size lanes and their subagents by independent work, ownership, memory, disk space, I/O pressure, remaining GitHub requests and provider headroom. Check capacity on the execution host before a wave or new worktree. Reduce concurrency for the affected work as pressure rises. Reuse available results and reserve API capacity for merges and releases. Reassess on material changes. There is no fixed lane or child count.
- **Enforce READY by SHA.** The owner withdraws READY before further pushes. Reject a stale handoff, require the current head to pass Fleet routing's checks, and verify it still matches at merge time.
- **Separate fleet oversight from lane execution (`Fleet Shadow → Lane Lead → Workers & Reviewers`):**
  - Fleet Shadow defines the wave boundaries, disjoint file ownership, and acceptance contract. Include any actual deadline or resource ceiling when handing each workstream to an **existing peer lane lead** (`t3_thread_send`) or a **dedicated lane lead** selected via `$fleet-routing`.
  - The **lane lead** owns worker dispatches (`isolation: "worktree"`), independent cross-family reviews under `$fleet-routing`, required checks, remote test checkpoints and merges within existing authority.
- **Decide escalated reviews.** Round and blocker counts are guidance. Let the lane lead continue focused rechecks of reproduced in-scope defects while progress is clear. If escalated, apply `$fleet-routing` yourself and route the next action through the lead. Never require a second approval or escalate solely on counts. If fixes churn, narrow, change approach or park the work. Decide shared behavior as the owning coordinator within the mandate. Bring the user one recommendation only for reserved decisions, scope expansion or missing authority.
- **Decompose by contract and disjoint file ownership:**
  - **Wave 0 / 1:** Freeze shared contracts, types, and database migrations first.
  - **Parallel waves:** Give each lane lead an explicit owned-file scope and explicit do-not-touch boundaries against sibling open PRs.
- **Pass `$fleet-routing` and host/test cadence into lane-lead briefs:**
  - Use `$fleet-routing` for model selection, workload balance, reviewer eligibility and effort. Pass along any explicit user overrides and applicable workspace rules.
  - Pass the current project and host testing instructions. Use approved remote runners when required. Check the touched files once per finished change and batch broader suites according to project policy. Never bypass a local restriction, start a deploy for testing or move private credentials into a worker.

## 5. Thread Hygiene & Clean Reporting

- **Questions and status.** Follow [questions and status](references/questions-and-status.md), or the host's own format where its rules define one. With several Shadows, each is a department: answer and watch only your own lanes, and talk to another Shadow yourself instead of letting a lane do it.
  - Answer a lane's question at once. Bring the user only a reserved decision, verified, in your own words, with one recommendation. Never forward a raw question.
  - Never let your own question block the fleet. List decisions in your status and keep working. Raise each question in one place only.
  - Check idle lanes and open question prompts, so no lane stands still unnoticed.
  - Put the lane part into every brief: decide what is reversible and within the task, ask with a recommendation in the thread, continue with the rest, and end with the closing line.
  - Rename a lane when you give it a different task.
- **Keep the board tidy:** Settle (`t3_thread_organize`) completed threads once PRs merge, deployments verify, and no follow-up remains. Snooze deferred/scheduled threads instead of leaving them noisy in the active list.
- **Concise, executive-first updates:** Lead with (1) bottom-line status, (2) any decision or blocker needing the user, and (3) a compact table or tight bullet list of active lanes. No walls of text.
- **Report continued reviews as status.** State the remaining defect and next check when relevant. Reserve the decision list for choices that need the user.
- **Skip unsolicited telemetry:** Do **not** poll or display quota widgets, raw log dumps, or settled/archived noise in routine updates unless explicitly asked.
- **Report only what you verified:** Cite exact PR numbers, SHAs, CI run IDs, test counts, or live endpoint/DB checks.
- **Communications.** Keep private context out of external updates. Draft by default. Send only within explicit authority for the project, recipient and channel.
