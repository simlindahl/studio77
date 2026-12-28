"""Refuse activation without a dedicated empty resource group and a current budget."""
from datetime import datetime, timezone
import json
import subprocess


def validate(resources, budget, now):
    if resources:
        raise ValueError("Resource group must be empty. Never replace a running show.")
    p = budget["properties"]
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
    scope = az("group", "show", "-n", group)["id"]
    budget = az("rest", "--url", "https://management.azure.com" + scope +
                "/providers/Microsoft.Consumption/budgets/studio77?api-version=2024-08-01")
    validate(az("resource", "list", "-g", group), budget, datetime.now(timezone.utc).date().isoformat())
    print("Empty resource group and active budget checked. Charges are not capped.")
