---
name: app-demo-video
description: Create an edited product demo from a working web, mobile, or desktop app. Use for a launch clip, customer walkthrough, or feature demonstration that shows real interactions and their visible result.
---

# Application demo video

Start by finishing this sentence: “After watching, [audience] will see how to [outcome].” Resolve the build/URL and audience from the request. If the app is unavailable, prepare a shot list or edit supplied footage. Label a prototype or illustrative mock explicitly; never substitute one as proof of a shipped feature.

## Direct the story

Choose one job. Open on the problem already visible in the product, show the decisive interaction, and end on a result a viewer can verify. Skip sign-in, setup, logos and menu tours unless they are the story. Aim for 20–45 seconds for one feature; use chapters for a longer walkthrough. For every shot write its starting state, action, visible proof, and one sentence a viewer can read without sound. Record a few seconds of clean footage either side of each action.

For an executive audience, one promise on a title card may come first: a few seconds, the line they should repeat afterwards, then straight into the product. Close on the same line with the two or three results the video proved. Use a chapter card only where the story turns.

When the story is data moving between two systems, show each system in its own interface: the vendor's console, not a viewer you built for the demo, which reads as a mock however honest it is. Keep one record in view on both sides, show it before the action as well as after, and re-run the same query rather than a new one so the only thing that changes is the data. Ask for the sign-in early; it is usually the one thing only the user can provide.

Use a disposable workspace or approved demo account, realistic sample names and believable amounts. Close notifications, passwords, customer records and unrelated windows before capture. Prefer recapture to blurring entire regions. Do not send emails, change real records or publish the video merely to demonstrate an action.

## Capture

In Codex, use `@Capture` when available for a local recording of the requested interaction or a before-and-after pair. Keep the draft local until sharing is authorized. Use Record & Replay only when the user wants to teach a reusable workflow.

For browser apps use real interactions in an isolated browser session: locate controls by role or accessible name, wait for the intended state, then record the hold. Match the viewport to the capture size; native-resolution footage is clearer than a large viewport squeezed into a tiny recording. For desktop/mobile use supplied footage or an available OS window/simulator recorder, crop to the app, and drive the same action. If screen recording permission is unavailable, say so. The editor accepts their clips too. See [capture and edit list](references/production.md).

Size the interface for the viewer, not for the app: lay it out as narrow as it stays comfortable and record at the pixels you will deliver, so body text lands near 20 px in the final frame. Look at a full-size crop of every take, and of the delivered file, before calling it done; a recorder can hand back a large frame with soft or blocky text, and a contact sheet will not show it. Use the bundled high quality recorder for a finished cut. Soft footage is fine at its own size and bad enlarged, so for a closer look hold on a lossless screenshot of the same state instead.

## Edit

Review the manifest before rendering or checking timing. Both can generate speech. Use hosted narration only with explicit approval for sending the script and spending API credits. Prefer the environment for credentials. Never put a key in the manifest or output.

Start from the product's typography, color and rhythm. Keep controls and outcomes readable at half size. Move the pointer deliberately and keep it off text during holds. Use cuts for elapsed time; keep cause and effect together. If an important detail is too small, capture a closer view or add a deliberate crop for that shot. Don't use zooms or animations for decoration. Never make edits imply instant processing or a successful outcome the footage did not show. When a wait is shortened, the caption says how long it really took, and every number spoken or captioned is one the footage shows or you measured.

Use the bundled renderer for a consistent 1080p cut with chapter labels, caption rail, progress line, title cards and cover frame. Its editorial labels sit outside the footage. For a different brand or aspect ratio, compose an appropriate layout and apply the same quality checks. For a walkthrough, default to local spoken narration plus captions; honor silent or supplied-audio requests. Write for the ear: one thought per shot, leave space for the action, and speak numbers and abbreviations naturally. Write the narration first and let it set each shot's length: run the renderer's timing check, then trim the footage or let a shot hold on its result. For a conversational presenter or an A/B voice comparison, use the local neural walkthrough preset in the production reference. A hosted voice sounds more natural, but the script leaves the machine: use one only when the user asks, and say on the closing card that the voice is synthetic. Preserve the previous cut for comparison. Listen for awkward pronunciation, missing words or rushed delivery. If you cannot listen, preview the phonemes before voicing and transcribe the finished audio back against the script; a product name a transcriber keeps mishearing needs a clearer sentence around it. Shorten a line or give it more screen time instead of clipping it. Do not clone a person’s voice. Keep source footage and edit list editable.

For a motion-graphics finish, use the [motion pass](references/motion.md) with the Remotion companion. Pick a moment where a viewer needs help spotting a change or understanding a relationship. Keep the existing narrated cut for comparison.

When a shot needs a closer view, mark what triggers the move, the field the viewer must read, and when to return wide. Hold the camera still long enough to read the result at normal speed. For a portrait version, reframe the action and result individually; if they cannot both fit, cut between them or recapture a narrower view. Use a short labeled diagram only for a step the UI cannot show, then return to the real result.

## Acceptance and handoff

When Video Understanding is available and the footage is approved for processing, inspect the exported cut with frames and audio together on the latest supported Astra. Check that narration, captions, clicks and visible results line up. Revisit suspicious moments at higher frame density and report timestamped corrections. For local-only footage use local playback and frame checks.

Run the local export check on the delivered MP4: `python3 <skill-dir>/scripts/review_export.py demo.mp4 --narrated` (omit the flag for silent cuts). Inspect any flagged time range before handing off; a dark screen may be intentional. A clean report does not establish that the spoken words match the screen, captions are legible, or a workflow succeeded. For those, review the relevant frames and narration; record any issue as a timestamp, what is wrong, and the edit that fixes it.


Watch the exported cut muted at the intended sharing size. Inspect a frame from every shot and both sides of each cut: is the target visible before the click, is its consequence obvious afterward, and can you read the caption before it changes? Check first and final frames for blank UI; give the final state a clean hold. Verify duration, resolution, playback and audio if included. A clip proving a frontend interaction does not prove a backend side effect: show that effect where it lands. Deliver the actual MP4, poster and optional captions, with a clear description of what was demonstrated and any fixture or staging limitations, including anything on screen that was a still or a second run. Do not publish without instruction.
