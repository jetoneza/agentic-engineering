# Herdr Project

Open a project by name, alias, or absolute path. The launcher focuses its existing local Herdr space or creates one with separate tmux and Codex tabs. It reuses a tmux session when one of its panes is already in the project directory; otherwise, it creates a session rooted there.

## Set up

On macOS, install Herdr and make sure `herdr-app`, `hc`, `tmux`, `codex`, and `python3` are on your PATH. From the repository root, copy the sample on first setup.

```sh
cd skills/herdr_project
cp -n projects.sample.json projects.json
```

Edit `workspace` in `projects.json` to the absolute path of the directory containing your `work/` and `sandbox/` folders. Both folders must exist and can be empty. Refresh scans them and replaces the example project with the projects it finds. Git ignores the local catalog, which contains your paths and aliases.

```sh
python3 scripts/projects.py refresh
python3 scripts/projects.py list
```

To enable natural-language requests in Codex and the `herdr-open` shell command, run the following from this skill directory on a fresh installation. Include `~/.local/bin` on your PATH.

```sh
mkdir -p "$HOME/.agents/skills" "$HOME/.local/bin"
ln -s "$PWD" "$HOME/.agents/skills/herdr-project"
ln -s "$PWD/scripts/herdr-open" "$HOME/.local/bin/herdr-open"
```

## Open a project

For a project named `demo-api`, either ask Codex to “open demo-api from work” or run the launcher directly.

```sh
scripts/herdr-open -c work demo-api
```

Add nicknames to the project’s `aliases` array in your local catalog. For example, with the sample alias you can run `scripts/herdr-open 'demo backend'`. If a name matches multiple projects, use the category or the listed absolute path.

## Adjust discovery

The scanner descends through grouping directories and stops at project markers such as `.git` or `package.json`. Add a workspace-relative path such as `work/demo-api` to `include` to recognize a folder without markers. Add paths to `exclude` to skip whole trees. Run refresh after editing either list. Refresh preserves aliases for project paths that still exist.

## Test

From this skill directory, run `python3 -m unittest discover -s tests`. The tests use a temporary workspace and a simulated Herdr CLI.
