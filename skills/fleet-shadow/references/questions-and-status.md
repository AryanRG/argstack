# Questions and status across many threads

Use this when one person oversees many agent threads. Host rules win where they differ, for example on the exact format a dashboard reads.

## Where a question goes

Each question appears in exactly one place.

| Who asks | How | What happens meanwhile |
| --- | --- | --- |
| A thread that works alone and can't go on | The host's question tool, once, everything together, with a recommendation | The thread waits |
| A coordinator with running lanes | A decision line in its status, with a recommendation | Everything keeps running |
| A lane with a coordinator | Its coordinator, in the lane's own thread | The lane keeps working |

An open question tool call blocks the turn. A coordinator that blocks holds up every lane that waits for it, so it uses the tool only when nothing at all can go on.

## Lanes don't stand still

Before asking, look at the task, the rules, the recorded decisions, the code and the latest messages. Then:

1. Decide what can be undone and lies within the task. Say what you chose.
2. For the rest write `WAITING FOR <coordinator>: <question, recommendation>` and continue with everything that doesn't depend on the answer.
3. If nothing else is left, take your recommendation if it can be undone. Wait only for what can't be undone or needs authority you don't have: production, spending, outside contacts, deletion, access rights, secrets.

Never open a question prompt for the user from a lane.

## Coordinators answer

1. Answer at once from the brief, the decisions, the code or a cheap check. Give a clear answer and the next step.
2. Bring the user only a reserved decision: verified, in your own words, with one recommendation. Never forward a raw question.
3. If the lane could have decided it, answer and add the missing rule to the brief.
4. Look for threads that stand still: idle lanes with open work, failed turns, open question prompts. A lane that stopped for a passing provider error is started again.

A button or a short yes answers exactly the question shown. It grants nothing beyond it.

## Status that a dashboard can read

Unless the host defines its own format, every final message of a lane ends with:

    NEXT: <what comes next, in simple words> | WAITS FOR: <nobody, or who and what>

A coordinator adds a block before that line, alone in its own code block:

    STATUS <YYYY-MM-DD HH:MM, local time>
    DECIDE: <question> | REC: <recommendation> | SINCE: <HH:MM>
    LIVE: <what runs where>
    GOING OUT: <what is being delivered now, and where>
    WAITING: <number of finished changes>, oldest <age>, <which>
    UNANSWERED: <person> | <about what> | <since when>

`DECIDE`, `GOING OUT` and `UNANSWERED` may repeat. Write the block complete each time and drop answered questions. Keep the wording of an open question stable. No secrets or personal data.

Titles are part of the status. Rename a lane when it gets a different task, and keep names the user chose.
