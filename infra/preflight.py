"""Check the approved budget and distinguish installation from an idle update."""
from datetime import datetime, timezone
import os
import json
import subprocess


def validate(resources, budget, now, amount, currency):
    if resources:
        raise ValueError("Resource group must be empty. Never replace a running show.")
    validate_budget(budget, now, amount, currency)


def validate_budget(budget, now, amount, currency):
    p = budget["properties"]
    if (p["amount"] != amount or len(currency) != 3 or not currency.isalpha()
            or (p.get("currentSpend") or {}).get("unit") != currency):
        raise ValueError("Confirm budget amount and currency against Azure before deployment")
    period = p["timePeriod"]
    if (p["category"] != "Cost" or p["timeGrain"] != "Monthly" or p["amount"] <= 0
            or p.get("filter") or not (period["startDate"][:10] <= now < period["endDate"][:10])):
        raise ValueError("Expected an active unfiltered monthly cost budget")
    if not any(n.get("enabled") and n.get("contactEmails")
               and n.get("thresholdType", "Actual") == "Actual"
               and n.get("operator") in ("GreaterThan", "GreaterThanOrEqualTo")
               and 0 < n["threshold"] <= 100 for n in p["notifications"].values()):
        raise ValueError("Missing enabled actual cost alert with email recipient")


if __name__ == "__main__":
    def az(*args):
        return json.loads(subprocess.check_output(["az", *args, "-o", "json"]))

    group = "rg-studio77-beta"
    target = az("group", "show", "-n", group)
    if target["location"] != os.environ["BETA_LOCATION"]:
        raise ValueError("Resource group location differs from approved location")
    scope = target["id"]
    budget = az("rest", "--url", "https://management.azure.com" + scope +
                "/providers/Microsoft.Consumption/budgets/studio77?api-version=2024-08-01")
    args = (budget, datetime.now(timezone.utc).date().isoformat(),
            float(os.environ["BETA_AMOUNT"]), os.environ["BETA_CURRENCY"])
    if os.environ.get("OPERATION") == "update":
        validate_budget(*args)
        if budget["properties"]["currentSpend"]["amount"] >= args[2]:
            raise ValueError("Monthly budget already reached")
    else:
        validate(az("resource", "list", "-g", group), *args)
    print("Preflight passed. Charges are not capped.")
