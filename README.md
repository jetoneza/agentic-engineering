# Agentic Engineering

This repository contains my plans, notes, skills, tools, and machine setup for adopting an agentic engineering workflow.

The goal is to gradually improve how I use AI agents alongside my existing software development workflow.

## Objectives

- Integrate AI agents into my sandbox development workflow
- Keep track of tools, configurations, and experiments
- Document useful prompts and workflows
- Build reusable skills and instructions for AI agents
- Review what works and what does not

## Current Setup

- macOS
- Neovim
- Git
- GitHub
- Terminal-based development workflow

More tools and configurations will be added as I explore different agentic engineering approaches.

## Repository Structure

```text
agentic-engineering/
├── README.md
├── plans/
├── skills/
├── setup/
├── prompts/
├── workflows/
├── notes/
└── experiments/
```

### plans

Goals, learning plans, and future improvements.

### skills

Reusable instructions or skills that AI agents can follow.

- [Basic Review](skills/basic_review/SKILL.md): compare a branch with `dev`,
  understand its changes, and draft PR comments with exact file and line
  locations without implementing fixes.
- [Herdr Project](skills/herdr_project/README.md) opens mapped projects in Herdr.
  The launcher and catalog tests use Python’s standard `unittest` framework.
  Run `python3 -m unittest discover -s skills/herdr_project/tests` from the repository root.
- [Session Handoff](skills/session_handoff/SKILL.md): save the current goal,
  decisions, progress, and remaining work to a dated Markdown file, then provide
  a prompt to continue in a new session. Invoke `$session-handoff` before context
  runs low or when pausing work. Handoffs default to `notes/session_handoffs/`
  in the active project; a different destination can be requested.

### setup

Machine setup, tool installation, configuration files, and environment notes.

### prompts

Useful prompts for planning, coding, reviewing, debugging, and documentation.

### workflows

Documented development workflows that use AI agents.

Examples:

- Starting a new feature
- Investigating a bug
- Reviewing a pull request
- Writing tests
- Refactoring code
- Creating documentation

### notes

General notes, lessons learned, and useful references.

### experiments

Small experiments with different AI tools, agents, prompts, and workflows.

## Guiding Principles

- Understand generated code before using it.
- Keep changes small and reviewable.
- Use version control for every meaningful change.
- Do not give agents unnecessary access to secrets or production systems.
- Verify commands before running them.
- Treat AI output as a suggestion, not automatically as the correct answer.
- Document useful discoveries for future reference.

## Status

This repository is currently in its early stage.

The structure, tools, and workflows will evolve as I gain more experience with agentic engineering.
