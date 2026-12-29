from copy import deepcopy
from preflight import validate

today = "2026-12-28"
budget = dict(properties=dict(category="Cost", timeGrain="Monthly", amount=50, currentSpend={"unit": "SEK"},
    timePeriod=dict(startDate="2026-12-01", endDate="2027-12-01"),
    notifications=dict(alert=dict(enabled=True, threshold=80, operator="GreaterThan",
                                  thresholdType="Actual", contactEmails=["test@example.invalid"]))))
validate([], budget, today, 50, "SEK")
for case in ("existing", "filter", "expired", "no_email", "disabled", "late", "forecast", "currency", "unknown", "amount"):
    b = deepcopy(budget)
    p = b["properties"]
    n = p["notifications"]["alert"]
    if case == "currency":
        p["currentSpend"]["unit"] = "EUR"
    if case == "unknown":
        p["currentSpend"] = None
    if case == "amount":
        p["amount"] = 1000000
    if case == "filter":
        p["filter"] = {"tags": ["unrelated"]}
    if case == "expired":
        p["timePeriod"]["endDate"] = "2026-12-01"
    if case == "no_email":
        n["contactEmails"] = []
    if case == "disabled":
        n["enabled"] = False
    if case == "late":
        n["threshold"] = 110
    if case == "forecast":
        n["thresholdType"] = "Forecasted"
    try:
        validate(["existing"] if case == "existing" else [], b, today, 50, "SEK")
    except ValueError:
        print("Rejected", case)
    else:
        raise AssertionError(case)

from update import host, registry, update

digest = "sha256:" + "1" * 64
props = dict(configuration=dict(ingress=dict(fqdn=host), activeRevisionsMode="Single"),
             provisioningState="Succeeded", latestReadyRevisionName="old", latestRevisionName="old",
             template=dict(containers=[dict(name="studio77", image=registry + "sha256:" + "0"*64)],
                           scale=dict(minReplicas=0, maxReplicas=1)))
for case in ("idle", "busy", "revision", "host", "scale", "digest", "unknown"):
    state = deepcopy(props)
    writes = []
    if case == "host":
        state["configuration"]["ingress"]["fqdn"] = "other"
    if case == "scale":
        state["template"]["scale"]["minReplicas"] = 1

    def fake(*args):
        if args[0] == "show":
            return {"properties": state}
        if args[0] == "revision":
            return [dict(name="other" if case == "revision" else "old", properties=dict(active=True))]
        if args[0] == "replica":
            return None if case == "unknown" else [1] if case == "busy" else []
        writes.append(args)

    try:
        update("bad" if case == "digest" else digest, fake)
    except ValueError:
        assert case != "idle"
    assert writes == ([("update", "--image", registry + digest)] if case == "idle" else [])
