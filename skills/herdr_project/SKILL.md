---
name: herdr-project
description: Open a mapped work or sandbox project in Herdr with separate tmux and Codex tabs, focus an existing project space, list projects, or refresh the local project mapping. Use for natural-language requests like “open auth module” or “open auth from work,” even when the user omits Herdr.
---

# Open a Herdr project

For an open request, run the installed `herdr-open` launcher once with the project name or alias and the requested category. A successful exit confirms selection. The same command works directly in a shell. If it is absent from PATH, use this skill's `scripts/herdr-open` executable.

| Request | Command |
| --- | --- |
| Open auth | `herdr-open auth` |
| Open auth module | `herdr-open 'auth module'` |
| Open auth from work | `herdr-open -c work auth` |
| Open my personal website from sandbox | `herdr-open -c sandbox 'personal website'` |
| List work projects | `python3 scripts/projects.py list --category work` |
| List all projects | `python3 scripts/projects.py list` |
| Refresh the mapping | `python3 scripts/projects.py refresh` |

Run the list and refresh helpers from this skill directory or by absolute path. The launcher matches local spaces by folder and ensures they have Tmux and Codex tabs. The Tmux tab attaches to the first tmux session containing a pane whose current directory is the project folder; when none exists, it creates a session rooted in that folder. Existing legacy Neovim tabs are left alone so opening a project cannot discard work. If a launch is interrupted, rerun the command.

For ambiguous matches, show the candidates and ask which to open. For a stale directory, refresh the catalog once and resolve again. Confirm a changed match before opening it. Surface permission errors and other launcher failures.

## Maintain the catalog

Edit a project's `aliases` array in projects.json to add a nickname. Refresh preserves aliases for surviving paths. After a rename, add any desired aliases to the new entry. The scanner descends through grouping directories and stops at recognized project roots. Use `include` for markerless project roots and `exclude` for non-project trees, with paths relative to `workspace`. Run refresh after editing either list.
