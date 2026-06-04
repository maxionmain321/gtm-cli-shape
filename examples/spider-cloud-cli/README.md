# spider-cloud-cli

A clean, self-contained CLI for [Spider Cloud](https://spider.cloud), built as a reference implementation of the [GTM CLI shape standard](../../STANDARD.md). One file, no vendor scripts, copy it as a template for your own conforming CLI.

## Install

```bash
pip install -r requirements.txt
export SPIDER_API_KEY=sk-...        # https://spider.cloud dashboard
# or put SPIDER_API_KEY=... in a .env file in this directory
```

## Commands

```bash
python spider.py scrape <url> [--format markdown|text|raw] [--no-readability] [--no-cache]
python spider.py crawl  <url> [--limit 10] [--depth 2]
python spider.py links  <url>
python spider.py doctor                         # auth + connectivity + credit balance
```

## The contract (every command)

| Flag | Effect |
|------|--------|
| `--agent` | Compact JSON, non-interactive. Always safe to append. |
| `--json` | JSON output (pretty) |
| `--fields a,b` | Project only these keys in JSON output |
| `--quiet` | No output, exit code only |
| `--timeout N` | Request timeout (s) |

**Typed exit codes:** `0` ok · `3` not-found/empty · `4` auth · `20` server/HTTP · `1` generic.

```bash
python spider.py scrape https://example.com --agent --fields content
python spider.py doctor --agent && echo "auth ok"
```

## Make it a real command

Put a launcher on PATH so you can call `spider` from anywhere:

**macOS / Linux** — a `spider` script on PATH:
```sh
#!/bin/sh
exec python /path/to/spider.py "$@"
```

**Windows** — a `spider.cmd` on PATH:
```bat
@echo off
python C:\path\to\spider.py %*
```

## Notes

- Spider Cloud is metered (per page). `doctor` shows your credit balance — check it before large crawls.
- This example covers the common verbs (scrape/crawl/links). Spider Cloud also offers screenshot, transform, and search endpoints — same pattern, add subcommands as needed.
