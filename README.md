# Sokkary-D

A workflow generator project. It turns a short description of a task (a **brief**) into a reusable, step-by-step **workflow**, and keeps a shared **memory** so every working session starts where the last one stopped.

## How it works

```
brief  ->  generate  ->  workflow  ->  catalog
                 \-> memory (what happened, what was decided, what was learned)
```

1. Write a brief in `briefs/` using `templates/brief-template.md`.
2. Generate a workflow from it into `workflows/<workflow-name>/`.
3. Register the new workflow in `catalog.md`.
4. Record the session in `memory/sessions/` and any decision or lesson in `memory/`.

## Structure

```
Sokkary-D/
├── README.md        This file: what the project is and how to use it
├── AGENTS.md        Rules every agent working in this repository follows
├── catalog.md       Index of all finished workflows
├── briefs/          Inputs: one brief per requested workflow
├── workflows/       Outputs: one folder per workflow
│   └── <name>/
│       ├── workflow.md   The steps
│       ├── uses.md       Agents, skills and tools the workflow relies on
│       └── README.md     Short human summary
├── templates/       Blank files to copy (brief, workflow, agent, session log)
├── memory/          Persistent memory shared between sessions
│   ├── sessions/    One log file per working session
│   ├── decisions.md Decisions that were taken and why
│   └── learnings.md Lessons and mistakes not to repeat
└── docs/            Guides and conventions
```

## Naming

- Folders and files: lowercase words joined by hyphens, for example `daily-report`.
- Session logs: `memory/sessions/YYYY-MM-DD-short-topic.md`.

## Status

Skeleton only. Content is added step by step.
