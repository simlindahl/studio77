"""Check the compiled template and verify that risky variants fail."""
import json
import sys
from copy import deepcopy
from pathlib import Path


def check(template):
    env, app = template["resources"]
    assert env["type"] == "Microsoft.App/managedEnvironments"
    assert app["type"] == "Microsoft.App/containerApps"
    assert "appLogsConfiguration" not in env["properties"]
    assert env["properties"]["workloadProfiles"] == [{"name": "Consumption", "workloadProfileType": "Consumption"}]
    props = app["properties"]
    assert props["workloadProfileName"] == "Consumption"
    config = props["configuration"]
    assert config["activeRevisionsMode"] == "Single"
    assert config["ingress"] == dict(external=True, allowInsecure=False, targetPort=8080, transport="auto")
    assert props["template"]["scale"] == dict(minReplicas=0, maxReplicas=1)
    container, = props["template"]["containers"]
    assert container["resources"] == {"cpu": "[json('0.25')]", "memory": "0.5Gi"}
    assert "ghcr.io/simlindahl/studio77@" in container["image"]
    assert container["copy"][0]["input"]["httpGet"] == dict(path="/healthz", port=8080)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    baseline = json.loads(Path(sys.argv[1]).read_text())
    check(baseline)
    for path, value in [
        ("appLogsConfiguration", {"destination": "none"}),
        ("appLogsConfiguration", {"destination": "log-analytics"}),
        ("template.scale.maxReplicas", 2),
        ("template.scale.minReplicas", 1),
        ("configuration.ingress.allowInsecure", True),
        ("configuration.activeRevisionsMode", "Multiple"),
        ("workloadProfileName", "Dedicated"),
    ]:
        candidate = deepcopy(baseline)
        field = candidate["resources"][0 if path == "appLogsConfiguration" else 1]["properties"]
        *keys, key = path.split(".")
        for part in keys:
            field = field[part]
        field[key] = value
        try:
            check(candidate)
        except AssertionError:
            print("Rejected", path, value)
        else:
            raise AssertionError(path)
