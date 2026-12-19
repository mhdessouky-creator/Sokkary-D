# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues in `mhdessouky-creator/Sokkary-D`.

## Cloud-session note

This repo is worked on from Claude Code cloud sessions, where `gh issue ...` and `gh pr ...`
(GraphQL) are refused. Use the REST form `gh api repos/{owner}/{repo}/...` for every operation
below. `{owner}/{repo}` is `mhdessouky-creator/Sokkary-D`.

## Conventions

- **Create an issue**: `gh api repos/{owner}/{repo}/issues -f title="..." -f body="..."` (add `-f "labels[]=needs-triage"` to label it). Use a heredoc variable for multi-line bodies.
- **Read an issue**: `gh api repos/{owner}/{repo}/issues/<number>` and `gh api repos/{owner}/{repo}/issues/<number>/comments --jq '[.[].body]'`.
- **List issues**: `gh api -X GET repos/{owner}/{repo}/issues -f state=open -f per_page=100 --jq '[.[] | select(.pull_request == null) | {number, title, body, labels: [.labels[].name]}]'`, adding `-f labels=<label>` to filter.
- **Comment on an issue**: `gh api repos/{owner}/{repo}/issues/<number>/comments -f body="..."`
- **Apply a label**: `gh api repos/{owner}/{repo}/issues/<number>/labels -f "labels[]=<label>"`
- **Remove a label**: `gh api -X DELETE repos/{owner}/{repo}/issues/<number>/labels/<label>`
- **Close**: comment first, then `gh api -X PATCH repos/{owner}/{repo}/issues/<number> -f state=closed`

## Pull requests as a triage surface

**PRs as a request surface: no.** _(Set to `yes` if this repo treats external PRs as feature requests; `/triage` reads this flag.)_

When set to `yes`, PRs run through the same labels and states as issues. Read them with
`gh api repos/{owner}/{repo}/pulls/<number>` and the diff with
`gh api repos/{owner}/{repo}/pulls/<number> -H "Accept: application/vnd.github.diff"`.
Labels and comments on a PR use the same `issues/<number>/...` endpoints as above.

GitHub shares one number space across issues and PRs, so a bare `#42` may be either:
`gh api repos/{owner}/{repo}/issues/42` returns a `pull_request` field when it is a PR.

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Read the issue and its comments as shown above.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a single issue with **child** issues as tickets.

- **Map**: a single issue labelled `wayfinder:map`, holding the Notes / Decisions-so-far / Fog body.
- **Child ticket**: an issue linked to the map as a GitHub sub-issue (`gh api repos/{owner}/{repo}/issues/<map>/sub_issues -F sub_issue_id=<child-db-id>`). Where sub-issues aren't enabled, add the child to a task list in the map body and put `Part of #<map>` at the top of the child body. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`). Once claimed, the ticket is assigned to the driving dev.
- **Blocking**: GitHub's native issue dependencies. Add an edge with `gh api --method POST repos/{owner}/{repo}/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, where `<blocker-db-id>` is the blocker's numeric database id (`gh api repos/{owner}/{repo}/issues/<n> --jq .id`, not the `#number` or `node_id`). Where dependencies aren't available, fall back to a `Blocked by: #<n>, #<n>` line at the top of the child body. A ticket is unblocked when every blocker is closed.
- **Frontier query**: list the map's open children, drop any with an open blocker or an assignee; first in map order wins.
- **Claim**: `gh api repos/{owner}/{repo}/issues/<n>/assignees -f "assignees[]=mhdessouky-creator"`, the session's first write.
- **Resolve**: comment the answer, close the issue, then append a context pointer (gist + link) to the map's Decisions-so-far.
