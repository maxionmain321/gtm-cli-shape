#!/usr/bin/env python3
"""spider — a reference CLI for Spider Cloud, shaped to the GTM CLI shape standard.

Demonstrates the contract: `<noun> <verb>` grammar, a single `--agent` flag, JSON-first
output with `--fields`/`--quiet`, and typed exit codes. Clean-room (no vendor scripts).

Commands: scrape · crawl · links · doctor
Exit codes: 0 ok | 3 empty/not-found | 4 auth | 20 server/HTTP | 1 generic
Auth: SPIDER_API_KEY (env var, or a .env in the working dir). Get one at https://spider.cloud

    pip install -r requirements.txt
    export SPIDER_API_KEY=sk-...
    python spider.py scrape https://example.com --agent
"""
import argparse
import io
import json
import os
import sys

import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

if sys.platform == "win32" and __name__ == "__main__":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_URL = os.getenv("SPIDER_BASE_URL", "https://api.spider.cloud")
API_KEY = os.getenv("SPIDER_API_KEY")
EXIT_OK, EXIT_EMPTY, EXIT_AUTH, EXIT_FAIL, EXIT_GENERIC = 0, 3, 4, 20, 1


def _headers():
    if not API_KEY:
        raise PermissionError("SPIDER_API_KEY is not set (env or .env).")
    return {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}


def _post(endpoint, payload, timeout):
    r = requests.post(f"{BASE_URL}/{endpoint}", headers=_headers(), json=payload, timeout=timeout)
    r.raise_for_status()
    return r.json()


def _content_of(result):
    if isinstance(result, list) and result:
        return result[0].get("content", "")
    if isinstance(result, dict):
        return result.get("content", "")
    return str(result)


def _project(data, fields):
    if not fields or not isinstance(data, (dict, list)):
        return data
    keys = [k.strip() for k in fields.split(",") if k.strip()]
    pick = lambda d: ({k: d.get(k) for k in keys} if isinstance(d, dict) else d)
    return [pick(x) for x in data] if isinstance(data, list) else pick(data)


def emit(args, structured, human):
    if args.quiet:
        return
    if args.json or args.agent:
        print(json.dumps(_project(structured, args.fields), indent=(None if args.agent else 2), ensure_ascii=False))
    else:
        print(human)


def cmd_scrape(args):
    result = _post("scrape", {
        "url": args.url, "return_format": args.format, "readability": not args.no_readability,
        "metadata": True, "cache": not args.no_cache,
    }, args.timeout)
    content = _content_of(result)
    emit(args, result, content)
    return EXIT_OK if content else EXIT_EMPTY


def cmd_crawl(args):
    pages = _post("crawl", {
        "url": args.url, "limit": args.limit, "depth": args.depth,
        "return_format": args.format, "readability": not args.no_readability,
    }, args.timeout)
    pages = pages if isinstance(pages, list) else [pages]
    human = "\n".join(f"- {p.get('url', '?')} ({len(p.get('content') or '')} chars)" for p in pages)
    emit(args, pages, f"Crawled {len(pages)} pages:\n{human}")
    return EXIT_OK if pages else EXIT_EMPTY


def cmd_links(args):
    result = _post("links", {"url": args.url, "return_page_links": True}, args.timeout)
    links = result[0].get("links", []) if isinstance(result, list) and result else result.get("links", [])
    emit(args, links, "\n".join(links) if links else "(no links)")
    return EXIT_OK if links else EXIT_EMPTY


def cmd_doctor(args):
    checks = {"base_url": BASE_URL, "auth": "ok" if API_KEY else "MISSING SPIDER_API_KEY"}
    if API_KEY:
        try:
            r = requests.get(f"{BASE_URL}/data/credits", headers=_headers(), timeout=15)
            checks["api"] = f"reachable (HTTP {r.status_code})"
            if r.ok:
                checks["credits"] = r.json()
        except Exception as e:
            checks["api"] = f"ERROR {e}"
    if args.json or args.agent:
        print(json.dumps(checks, indent=(None if args.agent else 2), ensure_ascii=False))
    elif not args.quiet:
        for k, v in checks.items():
            print(f"  {k}: {v}")
    return EXIT_OK if API_KEY else EXIT_AUTH


def _fail(args, exc):
    code = EXIT_FAIL
    msg = str(exc)
    status = getattr(getattr(exc, "response", None), "status_code", None)
    if isinstance(exc, PermissionError) or status in (401, 403):
        code = EXIT_AUTH
    elif status == 404:
        code = EXIT_EMPTY
    if isinstance(exc, requests.exceptions.HTTPError) and exc.response is not None:
        msg = f"HTTP {status}: {exc.response.text[:300]}"
    if not args.quiet:
        if args.json or args.agent:
            print(json.dumps({"error": msg, "exit_code": code}, ensure_ascii=False))
        else:
            print(f"Error: {msg}", file=sys.stderr)
    return code


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    g = common.add_argument_group("global (GTM CLI shape standard)")
    g.add_argument("--agent", action="store_true", help="Agent mode: compact JSON, non-interactive")
    g.add_argument("--json", action="store_true", help="JSON output")
    g.add_argument("--quiet", action="store_true", help="Suppress output, exit codes only")
    g.add_argument("--fields", help="Comma-separated fields to include (JSON output)")
    g.add_argument("--timeout", type=int, default=60, help="Request timeout in seconds")

    p = argparse.ArgumentParser(prog="spider", description="Spider Cloud CLI (GTM CLI shape standard reference).")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("scrape", parents=[common], help="Scrape a single URL")
    sp.add_argument("url"); sp.add_argument("--format", "-f", choices=["markdown", "text", "raw"], default="markdown")
    sp.add_argument("--no-readability", action="store_true"); sp.add_argument("--no-cache", action="store_true")
    sp.set_defaults(func=cmd_scrape)

    cp = sub.add_parser("crawl", parents=[common], help="Crawl a site")
    cp.add_argument("url"); cp.add_argument("--limit", type=int, default=10); cp.add_argument("--depth", type=int, default=2)
    cp.add_argument("--format", "-f", choices=["markdown", "text", "raw"], default="markdown")
    cp.add_argument("--no-readability", action="store_true")
    cp.set_defaults(func=cmd_crawl)

    lp = sub.add_parser("links", parents=[common], help="Extract links from a page")
    lp.add_argument("url"); lp.set_defaults(func=cmd_links)

    dp = sub.add_parser("doctor", parents=[common], help="Check auth + connectivity + credits")
    dp.set_defaults(func=cmd_doctor)
    return p


def main():
    args = build_parser().parse_args()
    try:
        sys.exit(args.func(args))
    except KeyboardInterrupt:
        sys.exit(EXIT_GENERIC)
    except Exception as e:
        sys.exit(_fail(args, e))


if __name__ == "__main__":
    main()
