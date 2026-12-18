from collections import Counter
from datetime import date, timedelta
from statistics import median

SERVICES = sorted("auth-api payments-api search notifications reports media-resize web-gateway ledger".split())


def clean(raw):
    rows, seen, issues = [], set(), []
    for number, original in enumerate(raw, 1):
        row = original.copy()
        signature = tuple(sorted(row.items()))
        def flag(reason):
            issues.append(dict(row=number, service=row["service"], date=row["date"], reason=reason))
        if signature in seen:
            flag("Exact duplicate dropped")
            continue
        seen.add(signature)
        if row["service"] not in SERVICES:
            flag("Unverified service label quarantined")
            continue
        if row["cost_usd"] < 0:
            flag("Negative cost excluded")
            row["cost_usd"] = None
        if row["p95_ms"] is None:
            flag("Missing P95")
        rows.append(row)
    return rows, issues


def rate(rows):
    requests = sum(r["requests"] for r in rows)
    return 100 * sum(r["errors"] for r in rows) / requests if requests else None


def alerts(rows, latest):
    end = date.fromisoformat(latest)
    result = []
    for service in SERVICES:
        windows = [[], []]
        for row in rows:
            age = (end - date.fromisoformat(row["date"])).days
            if row["service"] == service and 0 <= age < 10:
                windows[int(age >= 3)].append(row)
        recent, prior = windows
        if len(recent) != 3 or len(prior) != 7:
            continue
        metrics = [("error rate", rate(recent), rate(prior))]
        if all(r["p95_ms"] is not None for r in recent + prior):
            metrics.append(("median daily P95", median(r["p95_ms"] for r in recent),
                            median(r["p95_ms"] for r in prior)))
        for metric, current, base in metrics:
            if current is not None and base is not None and current > base * 1.5:
                result.append(dict(service=service, metric=metric, current=current, baseline=base))
    return result


def dashboard(rows, issues, service):
    dates = sorted({r["date"] for r in rows})
    selected = [r for r in rows if service is None or r["service"] == service]
    expected = {service} if service else set(SERVICES)
    daily = []
    for day in dates:
        batch = [r for r in selected if r["date"] == day]
        known = [r for r in batch if r["p95_ms"] is not None]
        slowest = max(known, key=lambda r: r["p95_ms"], default={})
        costs = [r["cost_usd"] for r in batch if r["cost_usd"] is not None]
        daily.append(dict(date=day, rate=rate(batch), p95=slowest.get("p95_ms"),
                          slowest=slowest.get("service"), cost=round(sum(costs), 2) if costs else None,
                          missing=sorted(expected - {r["service"] for r in batch}),
                          invalid_cost=len(batch)-len(costs)))
    return dict(latest=dates[-1], services=SERVICES, daily=daily, rows=selected,
                alerts=alerts(selected, dates[-1]), issues=issues,
                counts=dict(Counter(i["reason"] for i in issues)),
                affected=len({i["row"] for i in issues}))
