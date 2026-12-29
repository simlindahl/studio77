"""Change only the pinned image of the existing idle beta."""
import json
import os
import re
import subprocess

app = ["-g", "rg-studio77-beta", "-n", "studio77-beta"]
registry = "ghcr.io/simlindahl/studio77@"
host = "studio77-beta.ambitiousmushroom-b60a2653.swedencentral.azurecontainerapps.io"


def az(*args):
    return json.loads(subprocess.check_output(["az", "containerapp", *args, *app, "-o", "json"]))


def update(digest, read=az):
    if not re.fullmatch("sha256:[a-f0-9]{64}", digest):
        raise ValueError("Invalid image digest")
    props = read("show")["properties"]
    cfg, template = props["configuration"], props["template"]
    container, = template["containers"]
    revision = props["latestReadyRevisionName"]
    if not (revision and revision == props["latestRevisionName"]
            and props["provisioningState"] == "Succeeded"
            and cfg["ingress"]["fqdn"] == host and cfg["activeRevisionsMode"] == "Single"
            and container["name"] == "studio77" and container["image"].startswith(registry)
            and template["scale"]["minReplicas"] == 0 and template["scale"]["maxReplicas"] == 1):
        raise ValueError("Unexpected beta configuration")
    if container["image"] == registry + digest:
        raise ValueError("Image already deployed")
    active = [r["name"] for r in read("revision", "list") if r["properties"]["active"]]
    if active != [revision] or read("replica", "list", "--revision", revision) != []:
        raise ValueError("Studio is not idle")
    read("update", "--image", registry + digest)
    return "https://" + host


if __name__ == "__main__":
    print(update(os.environ["DIGEST"]))
