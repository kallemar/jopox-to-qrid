# Jopox to QRID

Export Jopox calendar events to an ICS file with date filtering capabilities.

## Features

- Fetch calendar events from Jopox calendar feed
- Filter events by date range
- Export filtered events to ICS file
- Command-line interface with flexible date input formats

## Installation

This project uses `pyenv` for Python version management and `poetry` for dependency management.

### Prerequisites

- Python 3.12 or higher
- pyenv
- poetry

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd jopox-to-qrid
```

2. Install dependencies:
```bash
poetry install
```

## Usage

By default, the tool exports events from today onwards to `events.ics`:

```bash
poetry run jopox-to-qrid
```

### Command-line Options

- `--start DATE`: Start date for filtering (default: today)
- `--end DATE`: End date for filtering (optional)
- `-o, --output FILE`: Output filename (default: events.ics)
- `--url URL`: Custom calendar URL (default: configured Jopox URL)

### Date Formats

Dates can be specified in multiple formats:
- ISO format: `2026-03-01`
- European format: `01.03.2026`
- Slash format: `01/03/2026`

### Examples

Export all events from today onwards:
```bash
poetry run jopox-to-qrid
```

Export events starting from a specific date:
```bash
poetry run jopox-to-qrid --start 2026-03-01
```

Export events for a specific date range:
```bash
poetry run jopox-to-qrid --start 2026-03-01 --end 2026-03-31
```

Save to a custom file:
```bash
poetry run jopox-to-qrid -o my_calendar.ics
```

## Development

### Project Structure

```
jopox-to-qrid/
├── jopox_to_qrid/
│   ├── __init__.py
│   └── main.py          # Main application logic
├── pyproject.toml       # Poetry configuration
└── README.md
```

### Running Tests

```bash
poetry run pytest
```

## License

MIT License
