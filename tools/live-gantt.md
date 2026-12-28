# Live Gantt

See a Claude Code or Codex session as a live timeline in your browser: what is running, what is waiting, which agents are at work, and when each milestone should finish. It reads files on your computer and sends nothing anywhere.

## Why it earns a place

Long-running work is hard to follow in a stream of messages. Live Gantt puts the plan and the recorded activity in one view, and it shows missing estimates, stale plans and lost connections instead of hiding them. That tells you how far to trust a finish time.

## When it is useful

- Following a long plan without rereading the conversation.
- Seeing which task each agent or background run belongs to.
- Spotting blocked tasks, missing estimates and work that has gone quiet.

## Limits to understand

Finish times are estimates, not promises. They are only as good as the estimates and progress reports in the task list. In Codex, ask it to plan with Live Gantt: Codex's built-in plan tool holds no estimates, so it gives no finish times.

It needs macOS or Linux and Python 3.11 or later. It reads local Claude Code and Codex files that are not a public interface, so an update to either can break parts of the chart for a while. It does not cover web chats or Cowork.

Reminders during a session are only in Claude Code. Once the chart is set up, they ask Claude to keep the plan current, and can hold a turn open for a fix, at most once every five minutes. You can turn them off. Codex is told what is missing only when it publishes a plan.

## Work behind the highlight

The [progress and timeline improvements](https://github.com/0xferit/live-gantt/pull/2) made milestone outlooks clearer, improved inspection and keyboard access, and handled missing or stale information explicitly. The [release preparation](https://github.com/0xferit/live-gantt/pull/3) made that work available through normal plugin updates.

## Get it

Claude Code:

```sh
claude plugin marketplace add 0xferit/bench-and-wrench
claude plugin install live-gantt@bench-and-wrench
```

Codex:

```sh
codex plugin marketplace add 0xferit/bench-and-wrench
codex plugin add live-gantt@bench-and-wrench
```

Start a new session, then enter `/live-gantt:open` in Claude Code or `$live-gantt:open` in Codex. The first time, Claude Code asks before setting up the chart, and Codex gives you the setup command to run in a terminal.

Live Gantt is also in Anthropic's plugin directory. Add it at [claude.ai/plugins](https://claude.ai/plugins), and Claude Code downloads it if you sign in with the same account. The version there can be older than this one.

- [Source and setup](https://github.com/0xferit/live-gantt)
- [Latest release](https://github.com/0xferit/live-gantt/releases/latest)
- [Report an issue](https://github.com/0xferit/live-gantt/issues)
- [Privacy and local data handling](https://github.com/0xferit/live-gantt#privacy)

Live Gantt offers a choice of the MIT or Apache License, Version 2.0. It runs locally and has no analytics, remote assets, or outbound requests.
