# gtm-cli-shape

**How to make every GTM tool agent-native.** A small, opinionated standard for command-line tools that an AI agent (Claude Code, etc.) drives in a loop, plus a worked reference implementation.

If your go-to-market stack is operated by an LLM, your tools shouldn't look like tools built for humans. They should speak JSON by default, flip to machine mode with one flag, and tell the caller *what kind* of failure happened via the exit code, not a sentence the agent has to parse.

## Why

An MCP server loads its tool schemas into the model's context **every turn**, used or not. A CLI costs **zero context until it's invoked** — the agent reads `--help` only when it needs to. For a context-constrained agent stack, CLIs win. But only if every CLI behaves the same way, so the agent treats them as one family instead of N dialects.

This repo is that "same way," written down, plus an example you can copy.

## What's inside

- **[`STANDARD.md`](STANDARD.md)** — the contract: `<noun> <verb>` grammar, the `--agent` master flag, JSON-first output, typed exit codes, auth/state rules, and what to change for *your* setup.
- **[`examples/spider-cloud-cli/`](examples/spider-cloud-cli/)** — a clean, self-contained CLI for [Spider Cloud](https://spider.cloud) that conforms to the standard end to end. Copy it as a template.

## 60-second taste

```bash
cd examples/spider-cloud-cli
pip install -r requirements.txt
export SPIDER_API_KEY=sk-...        # from spider.cloud

python spider.py doctor --agent                    # {"auth":"ok","credits":{...}}
python spider.py scrape https://example.com --agent --fields content
python spider.py crawl https://example.com --limit 10 --agent
echo $?                                              # 0 ok · 4 auth · 3 empty · 20 server
```

Every command takes `--agent` (compact JSON, non-interactive), `--fields` (project keys), `--quiet` (exit-code only), and returns a typed exit code.

## Who this is for / not for

Built for **agent-operated, context-constrained** GTM engineering. If your tools are run by humans at a terminal, or you're happy with MCPs and not drowning in tool schemas, the standard's defaults flip — see the "what to change for your setup" section in [`STANDARD.md`](STANDARD.md). It's an opinion, not a law.

## License

MIT. Use it, fork it, ship your own conforming CLIs.
