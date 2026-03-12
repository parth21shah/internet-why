# internet-why

Understand why your internet is slow from the command line.

## Install

Recommended:

```bash
pipx install internet-why
```

## Usage

```bash
internet-why
internet-why doctor
internet-why --json
iwhy --compare-last
```

## Goals for v1

- Cross-platform diagnostics (Linux/macOS/Windows)
- Plain-language cause analysis with confidence percentage
- Detailed output by default + JSON option
- Local history (7-day retention), opt-out per run
- No telemetry

See [SPEC.md](SPEC.md) for the complete product specification.
