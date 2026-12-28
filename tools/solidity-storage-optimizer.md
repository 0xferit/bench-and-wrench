# Solidity Storage Optimizer

A skill for coding agents that cuts what a Solidity contract pays for storage. It packs each record into fewer slots and, where records are created and deleted all the time, reuses freed slots instead of paying for new ones.

## Why it earns a place

Storage is the most expensive resource a contract touches, and the saving depends on details that are easy to get wrong by hand: how many bits a value needs, what may be rounded, which bits mark a slot as free. The skill turns those into a plan you approve, writes the code against two tested libraries of mine, and checks it with boundary tests and measured gas.

It also says no. It refuses rounding nobody approved, and tells you when recycling would not pay.

## When it is useful

- Fitting a struct that spans several slots into fewer.
- Reusing slots in a collection that keeps creating and deleting records.
- Cutting storage costs before a network upgrade that raises them.

## Limits to understand

It changes storage layout, so it suits contracts that are not deployed yet. For a deployed or upgradeable contract it stops until there is a migration plan, which it does not write.

Savings depend on the workload, and can be almost nothing. Rounding discards low bits by design, and reused slots mean identifiers can repeat unless the record carries a generation.

It needs a Foundry project on Solidity 0.8.25 or later, and never installs the libraries itself. Treat the libraries and the generated code as unaudited, and review them like any other contract change.

## Get it

Claude Code:

```sh
claude plugin marketplace add 0xferit/bench-and-wrench
claude plugin install solidity-workbench@bench-and-wrench
```

Codex:

```sh
codex plugin marketplace add 0xferit/bench-and-wrench
codex plugin add solidity-workbench@bench-and-wrench
```

This installs Solidity Workbench, the plugin that holds the skill. Start a new session and ask Claude or Codex to reduce the storage cost of a contract. It shows you a plan before it edits anything.

Solidity Workbench is also in Anthropic's plugin directory. Add it at [claude.ai/plugins](https://claude.ai/plugins), and Claude Code downloads it if you sign in with the same account.

- [Skill source](https://github.com/0xferit/bench-and-wrench/tree/main/plugins/solidity-workbench)
- [uint-quantization-lib](https://github.com/0xferit/uint-quantization-lib), which quantizes values that exact types cannot fit
- [slot-recycling-lib](https://github.com/0xferit/slot-recycling-lib), which reuses freed slots

It installs with the plugin `solidity-workbench@bench-and-wrench` in Claude Code and in Codex, as the skill `storage-optimizer`. The skill and both libraries are released under the MIT License.
