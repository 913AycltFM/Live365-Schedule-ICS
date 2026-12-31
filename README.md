# Live365 Schedule ICS — 91.3 Ayclt FM

Publishes a subscribable iCalendar feed generated from an authorized Live365 schedule JSON response.

> **Compatibility note:** Live365 has not documented a public schedule API. This project is designed for a schedule endpoint that you are authorized to access. An internal dashboard endpoint may change or require renewed authentication; this is not an officially supported Live365 integration.

## Public feed

After GitHub Pages is enabled for **main / root**, the feed URL will be:

`https://913aycltfm.github.io/Live365-Schedule-ICS/schedule.ics`

The workflow is scheduled hourly and can also be started manually from **Actions → Update Live365 ICS → Run workflow**.

## Required Actions secrets

Open **Settings → Secrets and variables → Actions** and add:

- `LIVE365_SCHEDULE_URL`: exact schedule JSON request URL.
- `LIVE365_AUTHORIZATION`: optional complete value for the `Authorization` header (for example, `Bearer …`). Leave unset if the endpoint requires no authorization.

Never commit session cookies, bearer tokens, passwords, or private request headers.

## Optional Actions variables

Under **Settings → Secrets and variables → Actions → Variables**, you may set:

- `LIVE365_EVENTS_PATH`: dot path to the event array, e.g. `data.events`. If omitted, the script searches common containers.
- `LIVE365_TIMEZONE`: defaults to `America/Chicago`.
- `LIVE365_STATION_NAME`: defaults to `91.3 Ayclt FM — Live365 Schedule`.

## Recognized JSON fields

Title: `title`, `name`, `show_name`, `program_name`, `event_title`, `summary`.

Start: `start`, `start_time`, `starts_at`, `scheduled_start`, `start_datetime`, `begin`.

End: `end`, `end_time`, `ends_at`, `scheduled_end`, `end_datetime`, `finish`.

Timestamps may be ISO-8601 strings or Unix seconds/milliseconds. Timestamps without an offset are interpreted in the configured timezone. If the API uses different field names, adjust the candidate lists in `update_ics.py` after inspecting a redacted response sample.

## Reliability and privacy

- The generated calendar is public when GitHub Pages is public. Publish only information intended for public listeners.
- Authentication stays in GitHub Actions secrets.
- The script refuses to overwrite the feed with an empty calendar when it cannot recognize events.
- GitHub may delay scheduled workflow runs; this is not a real-time feed.
- Private dashboard endpoints may expire or change. Renew credentials or update the endpoint when required.
