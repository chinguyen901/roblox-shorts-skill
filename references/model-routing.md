# Model routing (required)

Use the cheapest model that does the step well. The table lives in [`dashboard/models.json`](../dashboard/models.json); the dashboard follows it, and so should a film made by chatting in Claude Code (delegate a step to a subagent with that model).

| Step | Model | Why |
|---|---|---|
| Story proposals (2, short) | opus | Decides whether the film is any good; the output is small |
| Monetization gate (`policy.json`) | sonnet | A wrong pass costs the channel |
| The film's own places (`places.py`), then one look at their pictures | sonnet | Two short sessions |
| Shot code (`shots.py`, `film.py`, `mix.py`) | sonnet | Code against a known API |
| Looking at stills and fixing shots; applying the user's notes | sonnet | |
| Title, description, hashtags | haiku | Short and routine |
| Voice, render, sound, mix, captions, encode, checks | none | The machine does it: 0 tokens |

## Rules

1. Never spend a model on what a script can do.
2. One step, one fresh session. Give file paths to read, not their contents, and only the files that step needs. Prefer a generated API index to long examples.
3. A step has a check (the file parses, every shot builds in Blender, the timeline tiles). Feed the error back once. After **2 failed checks go up one tier** (haiku → sonnet → opus), **once**. If it still fails, stop and ask the user. Record every escalation.
4. A second review round looks only at the shots that changed.
5. Headless sessions get file tools only (`Read, Write, Edit, Glob, Grep`), no MCP servers or skills; the server runs every command.
6. Record tokens per step and model, so the table can be tuned from numbers.
