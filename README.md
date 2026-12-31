# argstack

A collection of agent skills for building software, reviewing changes, preparing documents, and working unattended. The same skill directory can be linked into multiple agent runtimes, including Codex, Claude Code, Pi and Kiro. Each harness still supplies its own tools, permissions and model access.

## Try it

Clone to a directory you plan to keep. The installer creates symlinks; moving the clone breaks them. Use a fresh target for a trial or choose a few skills first.

~~~sh
git clone https://github.com/AryanRG/argstack.git
cd argstack
python3 install.py --list
python3 install.py --target ~/.agents/skills overnight council app-demo-video
~~~

For Claude Code, use its config directory's skills folder; for Pi, use its agent directory's skills folder. For isolated T3 providers, repeat the install against each configured provider home. Refresh provider discovery or start a new agent session. Invoke a skill from the host's picker, for example:

- **$overnight** — “Continue the current milestone. Done means the regression test passes. Leave publication for me.” Reads the goal back, makes reversible decisions and parks human-only gates. Use “confirm first” for a hard checkpoint. A skill cannot wake a sleeping machine or restart a stopped chat.
- **$council** — “Review this diff read-only. Give me the evidence and the disagreements.” Select real provider/model pairs in your environment; a second route to the same model is not a new model family.
- **$app-demo-video** — “Show how a user resolves this exception in staging. Make it a conversational walkthrough.” Includes a local editor, captions and optional voiceover; see the [production guide](skills/app-demo-video/references/production.md).

## Coordination

Install `coordinator` to link the entry point, `fleet-routing` and `fleet-shadow` together. Routing owns model and reviewer selection. Shadow owns project scope, handoffs, wakeups and optional status briefs. Its [questions and status](skills/fleet-shadow/references/questions-and-status.md) guide keeps lanes from standing still on questions and gives a dashboard one line per thread to read. Installing `council` or `fleet-shadow` separately also links the routing policy. Configure provider aliases for your environment before dispatch. These skills never provision providers or grant permission to use them.

Invoke `no-comments` explicitly on a diff or named files. It starts in audit mode. The demo video skill includes capture guidance, motion assets and an export check. Hosted speech is optional and requires explicit permission to transmit the script.

## Catalog

| Area | Skills |
| --- | --- |
| Unattended work and review | [coordinator](skills/coordinator/SKILL.md), [no-comments](skills/no-comments/SKILL.md), overnight, [sicko-mode](skills/sicko-mode/SKILL.md), [fleet-routing](skills/fleet-routing/SKILL.md), [fleet-shadow](skills/fleet-shadow/SKILL.md), council, how, statechart |
| Pull requests | file-pr, modernize |
| Communication | bro, ketchup, ketchup-video, unslop |
| Creative thinking | [be-unreasonable](skills/be-unreasonable/SKILL.md) |
| Product development | frontend-design, webapp-testing, mcp-builder, app-demo-video |
| Diagrams | [diagramming](skills/diagramming/SKILL.md), [d2-diagrams](skills/d2-diagrams/SKILL.md), [excalidraw-diagrams](skills/excalidraw-diagrams/SKILL.md) |
| Documents | docx, pdf, pptx, xlsx, [doc-coauthoring (upstream)](https://github.com/anthropics/skills/tree/2c5958ecac7cee2b583967a2c4981d0f4a75c579/skills/doc-coauthoring) |

There are **27 bundled skills and one optional upstream skill**. To link all 28, run `python3 install.py --target /path/to/skills --all`. Installing `diagramming` by name automatically links its sibling engines (`d2-diagrams` and `excalidraw-diagrams`); each engine can also be installed standalone. Fetching `--all` downloads only the pinned doc-coauthoring text from its publisher and checks its SHA-256 before linking it. Installing bundled skills makes no network calls. Existing unrelated files and skills are never replaced. To uninstall, remove only the symlinks created by the installer.

Python 3.9+ and a filesystem with directory symlink support are needed for installation. Individual skills have their own runtime dependencies. In particular, statechart needs a TypeScript-capable runtime, Java and TLC; app-demo-video uses ffmpeg, ffprobe and uv; d2-diagrams uses the local `d2` CLI (`>= 0.9.0`, e.g., `brew install d2`); excalidraw-diagrams uses Node.js 20+, a one-time cached runtime setup (`skills/excalidraw-diagrams/scripts/setup.sh`), and an existing local Chrome/Chromium headless binary. Model weights, test footage, provider configuration and logins are not included.

See [sources, adaptations, and licenses](THIRD_PARTY_NOTICES.md). This is an independent collection, not an official distribution of the upstream projects.
