#!/usr/bin/env python3
"""Convert an authorized Live365 schedule JSON response to iCalendar."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

URL = os.environ.get("LIVE365_SCHEDULE_URL", "").strip()
AUTH = os.environ.get("LIVE365_AUTHORIZATION", "").strip()
TIMEZONE = ZoneInfo(os.environ.get("LIVE365_TIMEZONE", "America/Chicago"))
STATION = os.environ.get("LIVE365_STATION_NAME", "91.3 Ayclt FM — Live365 Schedule")
EVENTS_PATH = os.environ.get("LIVE365_EVENTS_PATH", "").strip()

TITLE_KEYS = ("title", "name", "show_name", "program_name", "event_title", "summary")
START_KEYS = ("start", "start_time", "starts_at", "scheduled_start", "start_datetime", "begin")
END_KEYS = ("end", "end_time", "ends_at", "scheduled_end", "end_datetime", "finish")
ID_KEYS = ("id", "event_id", "schedule_id", "uuid")


def get_path(data, path):
    value = data
    for part in path.split("."):
        if isinstance(value, dict):
            value = value.get(part)
        elif isinstance(value, list) and part.isdigit():
            value = value[int(part)]
        else:
            return None
    return value


def find_events(data):
    if EVENTS_PATH:
        value = get_path(data, EVENTS_PATH)
        if isinstance(value, list):
            return value
        raise ValueError(f"LIVE365_EVENTS_PATH={EVENTS_PATH!r} did not resolve to a list")

    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("events", "results", "schedule", "broadcasts", "items", "data"):
            value = data.get(key)
            if isinstance(value, list):
                return value
            if isinstance(value, dict):
                try:
                    return find_events(value)
                except ValueError:
                    pass
    raise ValueError("Could not locate an event list. Set LIVE365_EVENTS_PATH to the correct JSON path.")


def first_value(item, keys):
    for key in keys:
        value = item.get(key)
        if value not in (None, ""):
            return value
    return None


def parse_datetime(value):
    if isinstance(value, (int, float)):
        # Accommodate Unix seconds and milliseconds.
        stamp = value / 1000 if value > 10_000_000_000 else value
        return datetime.fromtimestamp(stamp, tz=timezone.utc)
    if not isinstance(value, str):
        raise ValueError(f"Unsupported timestamp: {value!r}")
    raw = value.strip()
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        # Common API format without a timezone suffix.
        parsed = datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=TIMEZONE)
    return parsed.astimezone(timezone.utc)


def ics_escape(value):
    value = str(value)
    value = value.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "")
    return value.replace(",", "\\,").replace(";", "\\;")


def fold_line(line):
    # RFC 5545: fold at 75 octets, continuation begins with one space.
    chunks, current, size = [], "", 0
    for char in line:
        encoded = char.encode("utf-8")
        if size + len(encoded) > 75:
            chunks.append(current)
            current, size = " ", 1
        current += char
        size += len(encoded)
    chunks.append(current)
    return "\r\n".join(chunks)


def main():
    if not URL:
        raise ValueError("Missing LIVE365_SCHEDULE_URL repository secret.")

    headers = {"Accept": "application/json", "User-Agent": "91.3-Ayclt-FM-Live365-ICS/1.0"}
    if AUTH:
        headers["Authorization"] = AUTH
    request = urllib.request.Request(URL, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    events = find_events(payload)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//91.3 Ayclt FM//Live365 Schedule ICS//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{ics_escape(STATION)}",
        "X-WR-TIMEZONE:America/Chicago",
    ]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    count = 0

    for index, event in enumerate(events):
        if not isinstance(event, dict):
            continue
        title = first_value(event, TITLE_KEYS) or "Scheduled Broadcast"
        start_raw = first_value(event, START_KEYS)
        end_raw = first_value(event, END_KEYS)
        if start_raw is None or end_raw is None:
            continue
        try:
            start = parse_datetime(start_raw)
            end = parse_datetime(end_raw)
        except (ValueError, TypeError, OverflowError) as exc:
            print(f"Skipping event {index}: invalid date ({exc})", file=sys.stderr)
            continue
        if end <= start:
            print(f"Skipping event {index}: end is not after start", file=sys.stderr)
            continue

        event_id = first_value(event, ID_KEYS) or f"event-{index}"
        uid = re.sub(r"[^A-Za-z0-9._-]", "-", str(event_id)) + "@live365.913aycltfm.com"
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{ics_escape(uid)}",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{start.strftime('%Y%m%dT%H%M%SZ')}",
            f"DTEND:{end.strftime('%Y%m%dT%H%M%SZ')}",
            f"SUMMARY:{ics_escape(title)}",
            f"DESCRIPTION:{ics_escape('91.3 Ayclt FM — Live365 scheduled broadcast')}",
            "END:VEVENT",
        ])
        count += 1

    if count == 0:
        raise ValueError("No valid events were found; refusing to publish an empty calendar. Inspect the response and configure field mappings.")

    lines.append("END:VCALENDAR")
    with open("schedule.ics", "w", encoding="utf-8", newline="") as output:
        output.write("\r\n".join(fold_line(line) for line in lines) + "\r\n")
    print(f"Generated schedule.ics with {count} event(s).")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise
