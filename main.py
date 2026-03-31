#!/usr/bin/env python3
"""
Fetch calendar events from Jopox and save them to an ICS file.

By default, fetches events from today onwards. Start and end dates
can be specified via command-line arguments.
"""

import argparse
import sys
from datetime import datetime, date
from pathlib import Path

import requests
from icalendar import Calendar, Event
from dateutil.parser import parse as parse_date


JOPOX_CALENDAR_URL = "https://ics.jopox.fi/jopox/calendar/ical.php?ics=true&e=t&cal=P18_15734"
QRID_CALENDAR_URL = "https://coach.qridi.fi/backend/cs/MGJZwXKscoKfUDSZwLlqMzEiRXNNRmYuFZ-KzoLObF4="
DEFAULT_OUTPUT_FILE = "events.ics"


def fetch_calendar(url: str) -> Calendar | None:
    """Fetch calendar data from the given URL. Returns None if the calendar is empty."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching calendar: {e}", file=sys.stderr)
        sys.exit(1)

    if not response.content:
        return None

    try:
        calendar = Calendar.from_ical(response.content)
        return calendar
    except Exception as e:
        print(f"Error parsing calendar data: {e}", file=sys.stderr)
        sys.exit(1)


def get_existing_uids(calendar: Calendar | None) -> set[str]:
    """Return the set of UIDs already present in the given calendar."""
    if calendar is None:
        return set()
    return {
        str(component.get('uid'))
        for component in calendar.walk()
        if component.name == "VEVENT" and component.get('uid')
    }


def filter_events(calendar: Calendar, start_date: date, end_date: date = None, existing_uids: set[str] = None) -> list:
    """
    Filter events from the calendar based on date range.

    Args:
        calendar: The calendar object containing events
        start_date: Start date (inclusive)
        end_date: End date (inclusive), None means no end limit
        existing_uids: Set of UIDs already in the destination calendar

    Returns:
        List of filtered event components
    """
    filtered_events = []
    skipped_duplicates = 0

    for component in calendar.walk():
        if component.name != "VEVENT":
            continue

        # Get event start date
        dtstart = component.get('dtstart')
        if not dtstart:
            continue

        event_date = dtstart.dt

        # Convert datetime to date for comparison
        if isinstance(event_date, datetime):
            event_date = event_date.date()

        # Filter based on date range
        if event_date < start_date:
            continue

        if end_date and event_date > end_date:
            continue

        # Skip events already in the destination calendar
        if existing_uids and str(component.get('uid', '')) in existing_uids:
            skipped_duplicates += 1
            continue

        filtered_events.append(component)

    if skipped_duplicates:
        print(f"Skipped {skipped_duplicates} duplicate event(s) already in destination calendar")

    return filtered_events


def create_filtered_calendar(events: list, original_calendar: Calendar) -> Calendar:
    """Create a new calendar with filtered events, preserving calendar properties."""
    new_calendar = Calendar()

    # Copy calendar properties from original
    for key, value in original_calendar.items():
        new_calendar.add(key, value)

    # Add filtered events
    for event in events:
        new_calendar.add_component(event)

    return new_calendar


def save_calendar(calendar: Calendar, output_file: str) -> None:
    """Save calendar to an ICS file, removing unnecessary escape characters for Qgrid compatibility."""
    try:
        output_path = Path(output_file)

        # Generate ICS content
        ics_content = calendar.to_ical()

        # Convert to string and fix escaped commas for Qgrid compatibility
        # ICS standard escapes commas with \, but Qgrid doesn't handle them correctly
        ics_string = ics_content.decode('utf-8')
        ics_string = ics_string.replace('\\,', ',')

        # Write back as bytes
        output_path.write_bytes(ics_string.encode('utf-8'))

        print(f"Successfully saved {len(calendar.walk('VEVENT'))} events to {output_file}")
    except Exception as e:
        print(f"Error saving calendar: {e}", file=sys.stderr)
        sys.exit(1)


def parse_date_arg(date_string: str) -> date:
    """Parse a date string in various formats."""
    try:
        parsed = parse_date(date_string)
        return parsed.date() if isinstance(parsed, datetime) else parsed
    except Exception as e:
        print(f"Error parsing date '{date_string}': {e}", file=sys.stderr)
        print("Please use a format like: YYYY-MM-DD, DD.MM.YYYY, or DD/MM/YYYY", file=sys.stderr)
        sys.exit(1)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Export Jopox calendar events to ICS file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          # Export events from today onwards
  %(prog)s --start 2026-03-01       # Export events from March 1st onwards
  %(prog)s --start 2026-03-01 --end 2026-03-31  # Export March 2026 events
  %(prog)s -o my_events.ics         # Save to custom filename
        """
    )

    parser.add_argument(
        '--start',
        type=str,
        help='Start date (default: today). Format: YYYY-MM-DD or DD.MM.YYYY'
    )

    parser.add_argument(
        '--end',
        type=str,
        help='End date (optional). Format: YYYY-MM-DD or DD.MM.YYYY'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        default=DEFAULT_OUTPUT_FILE,
        help=f'Output file (default: {DEFAULT_OUTPUT_FILE})'
    )

    parser.add_argument(
        '--url',
        type=str,
        default=JOPOX_CALENDAR_URL,
        help='Calendar URL (default: configured Jopox URL)'
    )

    parser.add_argument(
        '--dest-url',
        type=str,
        default=QRID_CALENDAR_URL,
        help='Destination calendar URL to check for duplicates (default: configured Qrid URL)'
    )

    parser.add_argument(
        '--no-dedup',
        action='store_true',
        help='Disable duplicate filtering against destination calendar'
    )

    args = parser.parse_args()

    # Parse dates
    start_date = parse_date_arg(args.start) if args.start else date.today()
    end_date = parse_date_arg(args.end) if args.end else None

    # Validate date range
    if end_date and start_date > end_date:
        print("Error: Start date must be before or equal to end date", file=sys.stderr)
        sys.exit(1)

    # Fetch destination calendar for duplicate checking
    existing_uids = set()
    if not args.no_dedup:
        print(f"Fetching destination calendar from {args.dest_url}...")
        dest_calendar = fetch_calendar(args.dest_url)
        existing_uids = get_existing_uids(dest_calendar)
        if existing_uids:
            print(f"Found {len(existing_uids)} existing event(s) in destination calendar")
        else:
            print("Destination calendar is empty")

    # Fetch and process calendar
    print(f"Fetching calendar from {args.url}...")
    calendar = fetch_calendar(args.url)

    print(f"Filtering events from {start_date}" + (f" to {end_date}" if end_date else " onwards") + "...")
    filtered_events = filter_events(calendar, start_date, end_date, existing_uids)

    if not filtered_events:
        print("No events found in the specified date range")
        sys.exit(0)

    # Create new calendar with filtered events
    new_calendar = create_filtered_calendar(filtered_events, calendar)

    # Save to file
    save_calendar(new_calendar, args.output)


if __name__ == "__main__":
    main()
