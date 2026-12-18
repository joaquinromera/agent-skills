# Gathering the intent and the context

A review that doesn't know what the change is for can only find crashes. With the intent, it can
also find the change that works but does the wrong thing, does half the job, or breaks a promise
another part of the project relies on. Collect the intent before the reviewers start, and record
every source, including the ones you couldn't read.

## Contents

- What you read yourself: PR, issues, epic, project
- What the context subagent reads: links, repo docs, public docs
- The context subagent brief
- Turning context into review input

## What you read yourself

Run `gh` from inside the repository: the user's `gh` is a shell wrapper that picks the GitHub
account by directory and refuses to run elsewhere.

**The PR.**

```bash
gh pr view <n> --json number,title,body,url,state,author,baseRefName,headRefName,headRefOid,\
mergeCommit,closingIssuesReferences,labels,milestone,projectItems,comments,reviews
gh api repos/{owner}/{repo}/pulls/<n>/comments --paginate   # inline review comments
```

Read the description, the comments and the review threads. Reviewers' open questions are
candidate findings. A question someone already answered is context, not a finding.

**Linked issues.** Look in `closingIssuesReferences`, in "Closes/Fixes/Refs #N" and issue URLs in
the PR body and commits, and in a number in the branch name (`feature/210-...`). Also look for
tracker keys like `ABC-123`, which point to Jira or Linear.

```bash
gh issue view <n|url> --json number,title,body,url,labels,comments,milestone,projectItems
```

Lift the acceptance criteria word for word. When none are written down, infer them from the
issue and PR, and set the criterion's `source` to something like "inferred from issue #7".

**The bigger picture.** A change is often one slice of an epic, and the slice is only right if it
fits the plan. Look for a parent issue, sibling sub-issues, the milestone and project boards:

```bash
gh api graphql -f query='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){
  issue(number:$n){title url parent{number title url body}
    subIssues(first:50){nodes{number title state url}}
    milestone{title description dueOn}}}}' -F o=<owner> -F r=<repo> -F n=<issue>
```

If a field errors, because the API or the token doesn't support it, drop it and note that in the
sources. Read the parent epic and the titles of sibling issues. Check that this change:

- doesn't do work assigned to a sibling issue, or undo it;
- doesn't leave out work the epic expects from this slice;
- matches decisions recorded in the epic, such as API shapes, naming and rollout plan.

A mismatch becomes a candidate finding raised by `intent-check`.

## What the context subagent reads

Spawn it as soon as you have the PR and issues (`general-purpose`, the profile's `context` role). It runs
in the background while you triage. It reads three kinds of source.

1. **Every link** in the PR body, the PR comments, the linked issues and the epic: design docs,
   RFCs, tickets, Slack threads, dashboards, external specs. Use `gh` for GitHub links. Use
   WebFetch for public pages. Use a connected MCP tool (Notion, Linear, Jira, Google Drive, Slack)
   when one is available and already authenticated. Don't start a login flow in the middle of a
   review: list the link as unreadable, say why, and move on.
2. **Repo docs**: README, `docs/`, ADRs (`docs/adr`, `adr/`, `architecture/`), CONTRIBUTING,
   CLAUDE.md and AGENTS.md, READMEs next to the changed files, API specs (OpenAPI, protobuf),
   migration guides and the changelog. Read the parts that touch the changed areas. Note any rule
   the change must follow, such as "all money is Decimal", "handlers are idempotent" or "never
   call the ledger outside a transaction".
3. **Public docs**: the project's own documentation site (`gh repo view --json homepageUrl`,
   links in the README, the package registry page) for documented behaviour the change affects.
   Also the docs of libraries and frameworks whose semantics the changed code depends on, such
   as transaction isolation, retry and delivery guarantees, or timezone handling. Quote the
   sentence that matters.

## The context subagent brief

```
You are collecting context for a code review of <repo> <PR #n or branch>. Don't review the code.
Find what the change is supposed to do and what rules it must follow.

Repository (run gh only from here): <repo_path>
Read-only checkout of the change: <worktree>
Changed files: <list from target.json>
Already read by the orchestrator: <PR, issues, epic, with URLs>
Links found so far: <every URL from the PR, issues and epic>

Read:
1. Every link above, and any further links that matter (one hop, not a crawl). Use gh for GitHub,
   WebFetch for public pages, and an already-authenticated MCP connector for Notion, Linear, Jira,
   Google Drive or Slack. Don't start auth flows. If you can't read a link, record why.
2. Repo docs that touch the changed areas: README, docs/, ADRs, CONTRIBUTING, CLAUDE.md,
   AGENTS.md, READMEs near changed files, API specs, changelog.
3. Public docs: the project's documentation site, and docs for library behaviour the changed
   code relies on.

Write <F>/context.md with these sections: Goal, Acceptance criteria (verbatim, with source),
Bigger picture, Rules the change must follow (each with its source), Relevant library behaviour
(quoted, with URL), Open questions. Quote, don't paraphrase, where wording matters.

Write <F>/raw/sources.json in the format in <skill>/references/review-format.md ("raw/sources.json"),
with one entry for every link or doc you tried, read or unreadable.

Reply with one line: how many sources you read, and how many you couldn't.
```

## Turning context into review input

- **Codex focus** and **deep-dive briefs** get the goal in one or two sentences, plus the rules
  that apply to their area.
- **Candidates from intent.** Compare the criteria and the epic's expectations against the diff
  yourself. Each criterion that looks unmet, half met or contradicted becomes a candidate raised
  by `intent-check`. Each one that looks met gets evidence in `assessment.json` (the code or test
  that meets it).
- **Validators** get the path to `context.md`. A rule from the docs is often the deciding
  evidence.
- **Pre-existing problems** found in docs, such as code that already breaks a documented rule,
  are fair game. Flag them as pre-existing.
