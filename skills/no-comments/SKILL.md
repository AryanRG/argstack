---
name: no-comments
description: "Audit comments on a PR diff or named files. Verify protected contracts and proposed deletions before applying an explicitly requested cleanup."
disable-model-invocation: true
---

# No comments

Invoke `/no-comments` intentionally. Default to a read-only audit. Apply comment cleanups only when the caller requests edits.

## Hosts outside Cursor

Use the bundled [Comment Sicko reviewer brief](references/comment-sicko.md) on every host. Where a named Cursor agent is unavailable, give that brief and the scoped diff to an authorized fresh reviewer. If delegation is unavailable, run the same review locally and identify it as a single-agent pass. Honor a review-only request throughout.

The optional pstack helpers have direct equivalents. For `/why`, trace the symbol, callers and relevant history. For `/architect`, sketch the smallest refactor that makes the workaround unnecessary. Use the host’s supported reasoning setting. Act only on edits made in this pass when restoring a rejected deletion.

Upstream source: [Cursor pstack at aa9d1df](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack).

## Scope

Use the PR diff, including relevant working-tree changes, or the files/modules the caller names. For a diff, use its actual base branch (default `main`). An empty diff is an empty audit. Never start a bulk subsystem cleanup automatically.

## Steps

1. Give Comment Sicko the bundled brief, scope, and mode. In Cursor use `Task` with `subagent_type: "comment-sicko"` and the job's reasoning level. In audit mode the reviewer proposes deletions without editing files.
2. Inspect each proposed deletion against the keep list. Trace thin `IMPORTANT` and `do not remove` claims to their symbols. Reject scope escapes, protected deletions, and application-code edits. Restore only edits made by this pass. Rerun a rejected report once with the failure named, then report any remaining failure open.

   **Comment-only gate.** Compare each file immediately before the pass with the proposed result, including pre-existing user edits in the baseline. Require 100% equivalence on **both** checks for every file: parse with the repository's parser and dialect (e.g. Babel or TypeScript) and compare ASTs ignoring only positions, trivia, and comment attachment; then compare the ordered non-comment tokens by kind and exact raw spelling, including literal contents. Preserve semantic newlines such as those affecting automatic semicolon insertion. Separately compare tool directives (e.g. `eslint-*`, `@ts-*`, `c8`, formatter pragmas) by exact text, order, and effective target. A parser may discard these as comments. If a check differs, parsing fails, or suitable tooling is unavailable, leave the file out of the cleanup and report why.
3. Try to disprove **every** `MUST KILL` before acting. Trace live callers, tests, and config, including defaults and failure paths. Record the evidence and classify as `CONFIRMED BUG`, `CONFIRMED STALE WORKAROUND`, or `DISPROVED (INTENTIONAL)`. If evidence is inconclusive, leave the finding open and preserve the current behavior and any potential contract.
4. In audit mode, report confirmed findings with a proposed fix. When implementation is requested, put behavioral fixes in a **separate PR** from AST-identical comment cleanups. For a complex fix use `/architect` or sketch the smallest in-scope root-cause change. Leave disproved findings alone. When a contract is stale or misplaced, correct or relocate it with evidence.
5. For a verified constraint that code could enforce, offer the cheapest suitable type, test, lint, or runtime check. Get approval before encoding it. Keep the contract until its replacement covers it.
6. Report proposed versus applied deletions, files that passed or failed the equivalence gate, restorations, classified findings and their evidence, and any open work.
