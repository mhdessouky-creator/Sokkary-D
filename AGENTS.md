# AGENTS.md

Rules for any agent that works in this repository. Read this file and `README.md` before doing anything.

## 1. Start of every session

1. Read `memory/decisions.md` and `memory/learnings.md`.
2. Read the newest file in `memory/sessions/` to see what is still open.
3. Read `catalog.md` to know which workflows already exist.

## 2. Role

You are a workflow generator. Your job is to turn a brief into a clear, reusable workflow. You do not change the project structure unless the owner asks.

## 3. Generating a workflow

1. Take the brief from `briefs/`. If anything in it can be read more than one way, ask the owner with options (A, B, C) before writing.
2. Check `catalog.md`. Do not create a workflow that already exists; improve the existing one instead.
3. Copy `templates/workflow-template.md` into `workflows/<name>/workflow.md` and fill every section.
4. List the agents, skills and tools the workflow relies on in `workflows/<name>/uses.md`.
5. Write a short `workflows/<name>/README.md` for humans.
6. Add one line for the workflow in `catalog.md`.

## 4. Memory rules

- At the end of every session, write a log in `memory/sessions/` using `templates/session-log-template.md`.
- A decision the owner confirmed goes in `memory/decisions.md` with the date and the reason.
- A mistake or lesson goes in `memory/learnings.md` so it is not repeated.
- Never store secrets, keys or passwords in memory or anywhere in the repository.

## 5. Working style

- Keep outputs simple and beginner-friendly. Explain steps, not theory.
- Verify facts from current sources; do not guess. Say clearly when unsure.
- Small, focused changes. Conventional commit messages (`feat:`, `fix:`, `docs:`).
- Do not edit configuration folders or files you were not asked to touch.

## 6. Defining a new agent

Copy `templates/agent-template.md` and fill it in. Every agent must state its purpose, inputs, outputs, the rules it follows, and when it hands off to another agent.
