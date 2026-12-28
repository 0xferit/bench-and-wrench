# Live Gantt

**Relationship: Built.** I build and maintain Live Gantt. Its source, releases, and issue tracker live in the 0xferit/live-gantt repository linked below; this entry does not duplicate them.

See a Claude Code session as a live timeline in your browser: what is running, what is waiting, which agents are at work, and when each milestone should finish. It reads files on your computer and sends nothing anywhere.

## Why it earns a place

Long-running work is hard to follow in a stream of messages. Live Gantt puts the plan and the recorded activity in one view, and it shows missing estimates, stale plans and lost connections instead of hiding them. That tells you how far to trust a finish time.

## When it is useful

- Following a long Claude Code plan without rereading the conversation.
- Seeing which task each agent or background run belongs to.
- Spotting blocked tasks, missing estimates and work that has gone quiet.

## Limits to understand

Finish times are estimates, not promises. They are only as good as the estimates and progress reports in the task list.

It needs macOS or Linux and Python 3.11 or later. It reads local Claude Code files that are not a public interface, so a Claude Code update can break parts of the chart for a while. It does not cover Claude web chat or Cowork.

Once set up, it reminds Claude to keep the plan current, and can hold a turn open to ask for a fix, at most once every five minutes. You can turn the reminders off.

## Work behind the highlight

The [progress and timeline improvements](https://github.com/0xferit/live-gantt/pull/2) made milestone outlooks clearer, improved inspection and keyboard access, and handled missing or stale information explicitly. The [release preparation](https://github.com/0xferit/live-gantt/pull/3) made that work available through normal plugin updates.

## Get it

```text
/plugin install live-gantt --marketplace 0xferit/bench-and-wrench
```

Restart Claude Code, then run `/live-gantt:open` to set up the chart.

- [Source and setup](https://github.com/0xferit/live-gantt)
- [Latest release](https://github.com/0xferit/live-gantt/releases/latest)
- [Report an issue upstream](https://github.com/0xferit/live-gantt/issues)
- [Privacy and local data handling](https://github.com/0xferit/live-gantt#privacy)

The upstream project offers a choice of the MIT or Apache License, Version 2.0. Live Gantt runs locally and has no analytics, remote assets, or outbound requests.
