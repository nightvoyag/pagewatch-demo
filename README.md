# PageWatch — page change monitoring, ~120 lines of Python

A working reference implementation of the monitoring service I offer.
Stdlib only. No dependencies. Runs anywhere Python 3.9+ runs.

## What it does

- Watches a list of URLs (competitor pricing pages, docs, blogs, job boards)
- Fingerprint + line-level diff against the previous run
- Produces a Markdown digest of **what changed** (added/removed lines), not a raw diff dump

## Run it

```bash
python page_watch.py https://example.com/pricing https://example.com/blog
```

First run establishes a baseline; every later run reports changes.
Add it to a cron job / Task Scheduler / CI schedule and email the digest
wherever you want it.

## Verified behavior

```
run 1:  rust-lang.org -> CHANGED (baseline)      cloudflare.com -> CHANGED (baseline)
run 2:  rust-lang.org -> no change               cloudflare.com -> no change
run 3:  (simulated site update) -> CHANGED, lists the new lines
```

## Production notes

The demo is deliberately minimal. The service I deliver adds:
retry with backoff, proxy rotation, auth, HTML/PDF/JSON targets,
thresholds (ignore layout noise), delivery to Slack/Telegram/email,
and a history log so you can see when a change happened, not just that it did.

## Contact / Hire me

Fixed-price build work — small web tools, change monitors, Python automations:

- **Watch-and-tell setup** (your URLs, your digest, a month running): $150–300
- **One-job tool** (a small script or web tool, one workflow): $500–1,000, one week
- **MVP** (2–3 features, auth, deployed): $2,500–5,000, 3–4 weeks

Email: **nightvoyager56@outlook.com** — reply time: next business day.


## Writing

I built this as a public demo to show how the service works end to end.
Write-up with the reasoning behind the "boring tech" choices:
[dev.to — I Built a Page-Change Monitor in 120 Lines of Python](https://dev.to/nightvoyag/i-built-a-page-change-monitor-in-120-lines-of-python-no-dependencies-1pf0)
