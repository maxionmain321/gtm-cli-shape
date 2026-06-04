# The GTM CLI shape standard

A contract for command-line tools that an **AI agent** drives, not (only) a human. If your GTM stack is operated by Claude Code / an LLM in a loop, your tools should all behave the same way so the agent never relearns flags and never has to parse prose to know what happened.

The core bet: a CLI is one shell surface that costs an agent **zero context until it's invoked**, whereas an MCP server's tool schemas load into the model's context every turn whether used or not. That tradeoff only pays off if every CLI behaves identically — same flags, same output, same exit semantics — so the agent treats them as one tool family.

## The contract

1. **Cohesive entry, `<noun> <verb>` grammar.** `tool scrape <url>`, `tool runs list`. One command per tool, subcommands underneath. Not a bag of scripts.
2. **`--agent` master flag.** One flag flips the tool into machine mode: compact JSON, non-interactive, no color, assume-yes. It is always safe for an agent to append `--agent` to any command.
3. **JSON-first output**, plus `--fields` (project keys), `--quiet` (exit-code only), and `--pretty` (human).
4. **Typed exit codes** so a caller branches on *failure type* without parsing text. Minimum: `0` ok, `3` not-found/empty, `4` auth, `20` server/HTTP, `1` generic.
5. **Auth from a known credential store** (env vars, a dotenv file, a secret manager) — never inline secrets, never prompt in agent mode.
6. **State lives in your system of record, not a hidden per-tool cache** — unless a local cache *is* the feature (then make it explicit, e.g. a `sync` command). Two competing caches is the failure mode.
7. **If the tool also ships an MCP face, pick one per context.** Agent that's drowning in tool schemas → CLI. Agent with a small toolset and native tool-calling → MCP is fine. Don't run both for the same job.

## Typed exit codes (reference)

| Code | Meaning |
|------|---------|
| 0 | success |
| 3 | not found / empty result |
| 4 | auth error |
| 20 | server / generic HTTP failure |
| 22 | validation error |
| 29 | rate limited |
| 1 | generic / unexpected |

Auth=4 and not-found=3 are the two worth standardizing hardest — they're the branches an unattended loop most needs to distinguish.

## Conform an existing tool in three moves

1. **Already a cohesive CLI?** Add `--agent` + `exitCodeFor()` at the single output/error chokepoint. (See `examples/` for a fork patch pattern.)
2. **A bag of scripts?** Write one dispatcher: shared `--agent/--json/--quiet/--fields`, typed exits, a `doctor`. (See `examples/spider-cloud-cli/` for a worked example.)
3. **Put a launcher on PATH** for every shell you use (on Windows: a no-extension shell script for git-bash + a `.cmd` for PowerShell).

## This is opinionated. What to change for *your* setup

The defaults above assume an agent-operated, context-constrained, single-system-of-record stack. Adjust:

- **Human-operated?** Make pretty/tables/colors the default and `--agent` the exception.
- **Your system of record is a warehouse / Sheets / CRM, not one DB?** You *want* a local sync cache (the thing rule 6 tells most people to avoid).
- **Not context-constrained and you like MCPs?** Keep the MCP face on; this standard is moot.
- **Mac/Linux only?** One launcher, no `.cmd`.
- **CI/CD-driven?** Typed exits matter even more; add output sinks (`--deliver webhook:`).

The standard is a starting opinion, not a law. The one part that's universal: **decide the contract once, make every tool obey it.**

---
MIT. Built for agent-operated GTM engineering. Contributions welcome — see the conformance checklist above.
