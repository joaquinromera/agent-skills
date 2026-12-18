# Agent skills

Three skills for working with code changes, in the Agent Skills format (`SKILL.md`).

| Skill | What it does |
|---|---|
| `verified-review` | Reviews a PR or branch and has an independent subagent confirm or refute every finding with evidence, then writes a local HTML report. Can add a Codex adversarial review. |
| `retrace-the-change` | Builds a local HTML walkthrough of a change: the problem, the system before it, the change step by step with diagrams, and its risks. For reviewers, teammates taking over, or your own later reference. |
| `walk-the-change` | Walks you through a change live in the conversation, one step at a time. Uses an `retrace-the-change` walkthrough when there is one. |

They were written for and tested with Claude Code. `retrace-the-change` and `walk-the-change` use
little that is specific to it and may work in other agents that read skills, such as Codex,
but that is untested. `verified-review` relies on Claude Code: subagents, its built-in
code review and its Codex plugin.

## Install

Copy or link a skill folder into your agent's skills folder, for Claude Code
`~/.claude/skills/`:

```sh
git clone https://github.com/joaquinromera/agent-skills.git
ln -s "$PWD/agent-skills/verified-review" ~/.claude/skills/verified-review
```

The scripts need Python 3. The Codex review in `verified-review` is optional and needs the
Codex plugin for Claude Code.

## License

Public domain, see [LICENSE](LICENSE).
