# Service usage dashboard

With uv installed, run `uv run main.py` here and open http://127.0.0.1:8000. Run `uv run pytest` for the tests. uv manages Python 3.12 and the locked dependencies. The page uses plain JavaScript with local CSS charts.

The morning review opens on the latest date present in the observations. Filter by service to update the cards, trends, alert and table. The error rate weights by traffic (total errors / total requests). The fleet latency card shows the highest service P95. Daily cost sums known amounts. Last week refers to the same weekday seven days earlier.

GET / serves the page. GET /api/usage returns cleaned observations, daily summaries, alerts and a file-wide quality audit. Use ?service=ledger to filter. An unknown service returns 404.

## Source and coverage

The original file contains 241 daily records across October 1–30, 2026. In this snapshot each service reports from one region. The cleaner retains 239 of 240 expected service-days.

- Drop the extra identical Oct 12 payments-api row.
- Keep two null P95 values (media-resize Oct 5 and auth-api Oct 15). Other metrics remain usable. Fleet P95 uses reporting services.
- Exclude the Oct 9 search cost of −130.28 from sums pending confirmation. Mark cost coverage incomplete.
- Quarantine Oct 19 Payments-API. Canonical payments-api already has a different observation that day. Traffic and latency resemble the missing web-gateway, but only the producer can confirm ownership. Mark the fleet and gateway history incomplete. Missing observations have no numeric value.
- The expandable audit identifies every affected source row by its one-based position, original service, date and reason. High but plausible observations stay in the metrics.

## Alert rule

For each service compare the final three calendar days with the preceding seven. Evaluate pooled error rate and median daily P95 independently. Raw request latency samples are unavailable, so a pooled P95 cannot be calculated. Require coverage on each day and valid values for the metric. Flag a current value strictly above 1.5 times baseline. A rise from zero is labeled explicitly. The exploratory outlier screen is not used to trigger alerts.

## Scope

The service list reflects the supplied eight-service brief. This in-memory app targets a fixed local dataset. No credentials, database or frontend build are required.
