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
