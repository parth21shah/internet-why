# internet-why

A CLI that explains why your internet is slow.

`internet-why` runs practical network diagnostics and translates raw signals into ranked likely causes with confidence and next steps.

![internet-why demo](https://github.com/parth21shah/internet-why/releases/download/v0.1.0/demo.gif)

## Why this exists

Most network tools show metrics. This tool answers the question users actually have:

**“Why is my internet slow right now?”**

## Example output

```text
$ internet-why

internet-why diagnostics
-----------------------
Latency (ipv4, 1.1.1.1): 38.2 ms | Loss: 0.0%
Latency (ipv4, 8.8.8.8): 41.9 ms | Loss: 0.0%
DNS (system, example.com): 246.1 ms
DNS (cloudflare-doh, example.com): 52.8 ms
Route signal: Estimated path length: 11 hops. Route-path behavior appears stable.

Possible causes:
	1) DNS resolver delay (3.0)
	2) Regional ISP congestion (1.4)

Most likely cause: DNS resolver delay (68%)

What to try next:
- Switch DNS resolver (for example 1.1.1.1 or 8.8.8.8) and re-test.
- Flush DNS cache and re-run diagnostics.
- Check router DNS forwarding settings.
```

## Install

Recommended (`pipx`):

```bash
pipx install internet-why
```

For development:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

## Usage

```bash
internet-why
internet-why doctor
internet-why --json
internet-why --include-outages
internet-why --redact
iwhy --compare-last
```

## Demo (asciinema/GIF)

Quick local demo script:

```bash
bash scripts/demo.sh
```

Record terminal demo with asciinema:

```bash
# install once (example)
pipx install asciinema

# record
asciinema rec demo.cast -c "bash scripts/demo.sh"
```

Convert to GIF (optional, using agg):

```bash
# install once
cargo install --git https://github.com/asciinema/agg

# render
agg demo.cast demo.gif
```

## Supported checks

- Latency and packet loss probes (IPv4 + IPv6 when available)
- DNS timing (system resolver + public DoH resolvers)
- Route-path signal (TTL-based hop estimation, Python-only)
- Optional external outage enrichment (`--include-outages`)
- Local connectivity pre-check for offline/local-network detection

## How it works

1. Collect network signals from independent checks
2. Normalize and score possible causes using deterministic rules
3. Rank top likely causes with confidence percentage
4. Print plain-language explanation and practical next actions

## Trust & privacy

- No telemetry
- No account required
- Data stays local by default
- Optional redaction for shareable output (`--redact`)

### Local history

- History is enabled by default
- Retention is 7 days
- Disable per run with `--no-history`
- Typical history file paths:
	- Linux: `~/.local/share/internet-why/history.jsonl`
	- macOS: `~/Library/Application Support/internet-why/history.jsonl`
	- Windows: `%LOCALAPPDATA%\\internet-why\\internet-why\\history.jsonl`

## What `--include-outages` does

- Fetches public status information from supported providers (currently Cloudflare)
- Uses outage data as supporting evidence only
- Never treats outage status as a sole root cause

## Failure behavior

- If a check fails, diagnostics continue with partial results and warnings
- If connectivity is down, tool still reports likely local/offline causes
- `doctor` command validates environment readiness quickly

## CLI flags

- `--json` machine-readable output
- `--include-outages` include external outage signals
- `--compare-last` compare with previous local run
- `--no-history` skip local history write
- `--redact` mask sensitive fields in output
- `--no-color` disable color output
- `--max-runtime` set global runtime budget

## Goals

- Cross-platform diagnostics (Linux/macOS/Windows)
- Plain-language cause analysis with confidence percentage
- Detailed output by default + JSON option
- Local history (7-day retention), opt-out per run
- No telemetry

