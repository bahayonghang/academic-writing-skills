# Issue tracker · GitHub

Use GitHub Issues for specs and tickets. Run `gh` from this checkout. Before the first write in a session, check `gh repo view --json nameWithOwner,visibility` against the intended repository. Confirm the destination if a fork points upstream. Only publish material the user has authorized for that audience.

## Issue operations

- Publish a spec or ticket with `gh issue create --title "…" --body-file <file> --label ready-for-agent`. Follow the [triage label mapping](./triage-labels.md).
- Fetch the full ticket with `gh issue view <number> --json number,title,body,labels,comments,state,blockedBy`.
- List issues with `gh issue list --state open --json number,title,body,labels,comments`. Filter by label as needed.
- Add a comment with `gh issue comment <number> --body-file <file>`. Change labels with `gh issue edit <number> --add-label <label> --remove-label <old>`.
- When authorized to close an open issue, post the explanation first and then run `gh issue close <number>`. Verify both operations. On an already closed issue, send any requested comment separately.

## Parents and blocking edges

Use GitHub sub-issues for membership and native dependencies for ordering. Add `--parent <spec>` and, where needed, `--blocked-by <n>,<m>` at creation. For existing tickets use `gh issue edit <parent> --add-sub-issue <child>` and `gh issue edit <child> --add-blocked-by <blocker>`.

For older clients, obtain the numeric database ID with `gh api repos/{owner}/{repo}/issues/<n> --jq .id`. POST to the parent's `sub_issues` endpoint with `sub_issue_id` or the child's `dependencies/blocked_by` endpoint with `issue_id`. If the tracker lacks the relationship, record `Part of #<parent>` or `Blocked by: #<blocker>` in the child.

A ticket can start when all its blockers are closed. Verify with `gh issue view <n> --json blockedBy --jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'` and check any fallback links.

## Pull requests as a triage surface

**PRs as a request surface: no.** External PRs stay out of the request queue by default. Issues and PRs share numbers. Use `gh pr view <n>` to disambiguate.

## Wayfinding operations

When using wayfinder, create one map issue labelled `wayfinder:map` and link its child issues using the parent and blocker operations above. Use `wayfinder:<type>` for research, prototype, grilling or task tickets.

Read `gh api --paginate repos/{owner}/{repo}/issues/<map>/sub_issues` in map order. Choose an open, unassigned ticket with no open blockers. Claim it with `gh issue edit <n> --add-assignee @me`. When authorized, comment the answer, close the ticket and link the decision from the map.
