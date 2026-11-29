"""Push the Satzwerk dashboard, alert rules and alert email to a Grafana stack.

Locally the lgtm container reads ``observability/grafana/`` from disk. Grafana
Cloud can't mount files, so this script sends the same files through Grafana's
HTTP API. It's idempotent: run it again after editing any of those files.

    uv run python scripts/grafana_cloud_push.py

Reads, from the environment or ``.env``:
    GRAFANA_CLOUD_URL    e.g. https://<your-stack>.grafana.net
    GRAFANA_CLOUD_TOKEN  a service account token with the Admin role
    GRAFANA_ALERT_EMAIL  where alert emails go

Only the Satzwerk folder, its rule groups, the ``satzwerk-email`` contact point
and one notification route are touched; other routes in the stack are kept.
The default policy is pointed at ``satzwerk-email`` too, but only when it still
holds Grafana's stock default, so alerts from outside the folder aren't silent.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import httpx
import yaml
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent
GRAFANA_DIR = ROOT / "observability" / "grafana"
FOLDER_UID = "satzwerk"
FOLDER_TITLE = "Satzwerk"
CONTACT_POINT = "satzwerk-email"

# Datasource uids the repo files use (the lgtm defaults) -> Grafana Cloud names.
LOCAL_UIDS = {"prometheus": "grafanacloud-prom", "loki": "grafanacloud-logs"}
DS_TYPES = {"prometheus": "prometheus", "loki": "loki"}


def _setting(name: str) -> str:
    value = os.environ.get(name) or dotenv_values(ROOT / ".env").get(name)
    if not value:
        sys.exit(f"{name} is not set (environment or .env).")
    return value


def _seconds(duration: str) -> int:
    match = re.fullmatch(r"(\d+)([smh])", duration)
    if not match:
        raise ValueError(f"unsupported duration {duration!r}")
    return int(match[1]) * {"s": 1, "m": 60, "h": 3600}[match[2]]


def _resolve_datasources(
    client: httpx.Client, overrides: dict[str, str | None]
) -> dict[str, str]:
    """Map each local uid to the stack's uid: flag, then the Grafana Cloud
    default name, then the stack's default (or only) datasource of that type."""
    sources = client.get("/api/datasources").raise_for_status().json()
    mapping: dict[str, str] = {}
    for local, cloud_default in LOCAL_UIDS.items():
        if override := overrides.get(local):
            mapping[local] = override
            continue
        of_type = [s for s in sources if s["type"] == DS_TYPES[local]]
        uids = {s["uid"] for s in of_type}
        if cloud_default in uids:
            mapping[local] = cloud_default
        elif defaults := [s for s in of_type if s.get("isDefault")] or (
            of_type if len(of_type) == 1 else []
        ):
            mapping[local] = defaults[0]["uid"]
        else:
            sys.exit(
                f"Can't tell which {DS_TYPES[local]} datasource to use; pass "
                f"--{local}-uid with one of: {sorted(uids) or 'none found'}"
            )
    return mapping


def _remap(node: Any, mapping: dict[str, str]) -> Any:
    """Rewrite datasource uids anywhere in a dashboard or rule."""
    if isinstance(node, dict):
        out = {k: _remap(v, mapping) for k, v in node.items()}
        if out.get("uid") in mapping and "type" in out:  # {"type":..., "uid":...}
            out["uid"] = mapping[out["uid"]]
        if out.get("datasourceUid") in mapping:
            out["datasourceUid"] = mapping[out["datasourceUid"]]
        return out
    if isinstance(node, list):
        return [_remap(v, mapping) for v in node]
    return node


def push_folder(client: httpx.Client) -> None:
    if client.get(f"/api/folders/{FOLDER_UID}").status_code == 404:
        client.post(
            "/api/folders", json={"uid": FOLDER_UID, "title": FOLDER_TITLE}
        ).raise_for_status()


def push_dashboards(client: httpx.Client, mapping: dict[str, str]) -> list[str]:
    pushed = []
    for path in sorted((GRAFANA_DIR / "dashboards").glob("*.json")):
        dashboard = _remap(json.loads(path.read_text()), mapping)
        dashboard.pop("id", None)
        client.post(
            "/api/dashboards/db",
            json={
                "dashboard": dashboard,
                "folderUid": FOLDER_UID,
                "overwrite": True,
                "message": "scripts/grafana_cloud_push.py",
            },
        ).raise_for_status()
        pushed.append(dashboard["title"])
    return pushed


def push_alert_rules(client: httpx.Client, mapping: dict[str, str]) -> list[str]:
    spec = yaml.safe_load((GRAFANA_DIR / "alerts.yaml").read_text())
    pushed = []
    for group in spec["groups"]:
        rules = [
            {
                **_remap(rule, mapping),
                "folderUID": FOLDER_UID,
                "ruleGroup": group["name"],
            }
            for rule in group["rules"]
        ]
        client.put(
            f"/api/v1/provisioning/folder/{FOLDER_UID}/rule-groups/{group['name']}",
            json={
                "title": group["name"],
                "interval": _seconds(group["interval"]),
                "rules": rules,
            },
        ).raise_for_status()
        pushed += [r["title"] for r in rules]
    return pushed


def push_contact_point(client: httpx.Client, email: str) -> None:
    spec = yaml.safe_load((GRAFANA_DIR / "notifications.yaml").read_text())
    receiver = spec["contactPoints"][0]["receivers"][0]
    body = {
        "uid": receiver["uid"],
        "name": CONTACT_POINT,
        "type": receiver["type"],
        "disableResolveMessage": receiver["disableResolveMessage"],
        "settings": {**receiver["settings"], "addresses": email},
    }
    existing = client.get(
        "/api/v1/provisioning/contact-points", params={"name": CONTACT_POINT}
    ).raise_for_status()
    if existing.json():
        client.put(
            f"/api/v1/provisioning/contact-points/{existing.json()[0]['uid']}",
            json=body,
        ).raise_for_status()
    else:
        client.post("/api/v1/provisioning/contact-points", json=body).raise_for_status()


def push_route(client: httpx.Client) -> None:
    """Add (or replace) one route sending the Satzwerk folder to the email
    contact point, keeping every other route the stack already has."""
    spec = yaml.safe_load((GRAFANA_DIR / "notifications.yaml").read_text())
    policy = spec["policies"][0]
    tree = client.get("/api/v1/provisioning/policies").raise_for_status().json()
    tree.pop("provenance", None)
    routes = [r for r in tree.get("routes") or [] if r.get("receiver") != CONTACT_POINT]
    route = {
        "receiver": CONTACT_POINT,
        "object_matchers": [["grafana_folder", "=", FOLDER_TITLE]],
        **{
            k: policy[k]
            for k in ("group_by", "group_wait", "group_interval", "repeat_interval")
        },
    }
    tree["routes"] = [route, *routes]
    # Cloud's stock default contact point has no addresses, so alerts outside
    # the Satzwerk folder (e.g. Synthetic Monitoring) would fire silently.
    # Only replace that stock default; a receiver you chose yourself is kept.
    if tree.get("receiver") in (None, "", "empty", "grafana-default-email"):
        tree["receiver"] = CONTACT_POINT
    client.put("/api/v1/provisioning/policies", json=tree).raise_for_status()


def main() -> None:
    parser = argparse.ArgumentParser(description="Push Satzwerk's Grafana files.")
    parser.add_argument("--prometheus-uid", help="override the metrics datasource uid")
    parser.add_argument("--loki-uid", help="override the logs datasource uid")
    args = parser.parse_args()

    url = _setting("GRAFANA_CLOUD_URL").rstrip("/")
    token = _setting("GRAFANA_CLOUD_TOKEN")
    email = _setting("GRAFANA_ALERT_EMAIL")

    with httpx.Client(
        base_url=url, headers={"Authorization": f"Bearer {token}"}, timeout=30
    ) as client:
        try:
            mapping = _resolve_datasources(
                client, {"prometheus": args.prometheus_uid, "loki": args.loki_uid}
            )
            push_folder(client)
            dashboards = push_dashboards(client, mapping)
            rules = push_alert_rules(client, mapping)
            push_contact_point(client, email)
            push_route(client)
        except httpx.HTTPStatusError as exc:
            sys.exit(
                f"{exc.request.method} {exc.request.url.path} -> "
                f"{exc.response.status_code}: {exc.response.text[:500]}"
            )

    print(f"Pushed to {url}")
    print(f"  datasources: {mapping}")
    print(f"  dashboards:  {', '.join(dashboards)}")
    print(f"  alert rules: {', '.join(rules)}")
    print(f"  alerts email the '{CONTACT_POINT}' contact point")


if __name__ == "__main__":
    main()
