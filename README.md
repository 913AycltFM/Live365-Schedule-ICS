# Live365 Schedule ICS

A reusable GitHub Actions project that converts an authorized Live365 schedule JSON response into a subscribable iCalendar (`.ics`) feed. It is designed for any Live365 station; each station should use its own repository copy and configure its own source and settings.

> **Compatibility note:** Live365 has not documented a public schedule API. This project requires a schedule endpoint you are authorized to access. An internal dashboard endpoint may change, require renewed authentication, or be unavailable. This is not an officially supported Live365 integration.

## Set up for a station

1. Fork this repository (or use a separate copy for your station).
2. In the copy, open **Settings → Pages**. Select **Deploy from a branch**, branch **main**, folder **/(root)**, then save.
3. Open **Settings → Secrets and variables → Actions → Secrets** and add:
   - `LIVE365_SCHEDULE_URL` — the exact schedule JSON request URL.
   - `LIVE365_AUTHORIZATION` — optional complete Authorization header value, only if required (for example, `Bearer …`).
4. Under **Settings → Secrets and variables → Actions → Variables**, optionally add:
   - `LIVE365_STATION_NAME` — name shown in the calendar (default: `Live365 Station`).
   - `LIVE365_TIMEZONE` — IANA timezone for timestamps without an offset (default: `UTC`, e.g. `America/Chicago`).
   - `LIVE365_EVENTS_PATH` — dot path to the event array (e.g. `data.events`). Leave blank to auto-detect common containers.
   - `LIVE365_CALENDAR_ID` — unique short identifier used in calendar metadata (default: `live365-station`).
5. Run **Actions → Update Live365 ICS → Run workflow** to test.

The public feed will be:

`https://YOUR-GITHUB-OWNER.github.io/YOUR-REPOSITORY/schedule.ics`

Each station should use its own repository copy and its own GitHub secrets. Do not put multiple stations' private credentials in one shared repository.

## Supported response fields

Title: `title`, `name`, `show_name`, `program_name`, `event_title`, `summary`.

Start: `start`, `start_time`, `starts_at`, `scheduled_start`, `start_datetime`, `begin`.

End: `end`, `end_time`, `ends_at`, `scheduled_end`, `end_datetime`, `finish`.

Timestamps may be ISO-8601 strings or Unix seconds/milliseconds. If the endpoint uses other field names or a different JSON structure, inspect a redacted response sample and update the candidate field lists or `LIVE365_EVENTS_PATH`.

## Privacy and reliability

- The ICS feed is public when GitHub Pages is public. Publish only information intended for public listeners.
- Keep tokens, passwords, cookies, and private headers in GitHub Actions secrets. Never commit them or share screenshots containing them.
- The generator refuses to publish an empty calendar when it cannot recognize valid events.
- Scheduled GitHub Actions runs may be delayed; this is not a real-time feed.
- Private dashboard endpoints may expire or change. Refresh credentials or update the endpoint when needed.
