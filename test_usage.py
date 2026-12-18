from main import rows, issues, usage
from usage import alerts, rate


def test_quality_and_coverage():
    data = usage()
    assert len(rows) == 239 and data["affected"] == 5 and len(issues) == 5
    assert sorted(data["counts"].values()) == [1, 1, 1, 2]
    assert data["daily"][18]["missing"] == ["web-gateway"]
    assert usage("web-gateway")["daily"][18]["cost"] is None
    assert usage("search")["daily"][8]["cost"] is None
    assert usage("auth-api")["daily"][14]["p95"] is None
    assert data["latest"] == "2026-10-30"


def test_alert_windows_and_strict_threshold():
    sample = [dict(service="ledger", date=f"2024-01-{day:02}", requests=100,
                   errors=2 if day <= 7 else 3, p95_ms=10 if day <= 7 else 16)
              for day in range(1, 11)]
    assert [a["metric"] for a in alerts(sample, "2024-01-10")] == ["median daily P95"]
    sample[-1].update(errors=4, p95_ms=None)
    assert [a["metric"] for a in alerts(sample, "2024-01-10")] == ["error rate"]
    assert alerts(sample[1:], "2024-01-10") == []
    assert rate([dict(requests=900, errors=0), dict(requests=100, errors=10)]) == 1
