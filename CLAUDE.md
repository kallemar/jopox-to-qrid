# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
poetry install

# Run the tool
poetry run jopox-to-qrid

# Run tests
poetry run pytest
```

## Architecture

This is a single-file Python CLI tool (`main.py`) that:

1. Fetches an ICS calendar feed from a Jopox URL via HTTP
2. Filters events by date range
3. Writes a new ICS file — with escaped commas (`\,`) replaced by literal commas for Qgrid compatibility (Qgrid does not handle standard ICS comma escaping correctly)

The pipeline is linear: `fetch_calendar` → `filter_events` → `create_filtered_calendar` → `save_calendar`.

The hardcoded `JOPOX_CALENDAR_URL` in `main.py` is the default calendar feed. It can be overridden with `--url`.

**Note:** The README references a `jopox_to_qrid/` package directory, but the project was flattened — all logic lives in the top-level `main.py`.
