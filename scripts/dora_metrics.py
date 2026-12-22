#!/usr/bin/env python3
"""Calcula métricas DORA básicas desde la API REST de GitHub holas."""

import json
import os
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

OWNER = os.getenv("GITHUB_OWNER", "rodriguez153941")
REPO = os.getenv("GITHUB_REPO", "WorkSpaceManager-GPI2")
TOKEN = os.getenv("GITHUB_TOKEN", "")
WINDOW_DAYS = int(os.getenv("DORA_WINDOW_DAYS", "30"))
API_BASE = f"https://api.github.com/repos/{OWNER}/{REPO}"


def parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def gh_get(url: str) -> list | dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "gpi2-dora-collector",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API error {exc.code} on {url}: {body[:300]}") from exc


def fetch_paginated(path: str, params: dict | None = None) -> list:
    items = []
    page = 1
    while True:
        query = {"per_page": 100, "page": page}
        if params:
            query.update(params)
        url = f"{API_BASE}{path}?{urllib.parse.urlencode(query)}"
        data = gh_get(url)
        if not isinstance(data, list) or not data:
            break
        items.extend(data)
        if len(data) < 100:
            break
        page += 1
    return items


def lead_time_hours(prev_tag: str, curr_tag: str, deploy_dt: datetime) -> float | None:
    url = f"{API_BASE}/compare/{urllib.parse.quote(prev_tag)}...{urllib.parse.quote(curr_tag)}"
    try:
        data = gh_get(url)
    except RuntimeError:
        return None
    commits = data.get("commits") if isinstance(data, dict) else None
    if not commits:
        return None
    first_commit = commits[0]
    date_str = (
        first_commit.get("commit", {}).get("committer", {}).get("date")
        or first_commit.get("commit", {}).get("author", {}).get("date")
    )
    first_dt = parse_iso(date_str)
    if not first_dt:
        return None
    return round((deploy_dt - first_dt).total_seconds() / 3600.0, 2)


def main() -> int:
    now = datetime.now(timezone.utc)

    releases_raw = fetch_paginated("/releases")
    releases = [
        r for r in releases_raw
        if not r.get("draft") and not r.get("prerelease") and r.get("published_at")
    ]
    releases.sort(key=lambda r: r["published_at"])

    issues_raw = fetch_paginated("/issues", {"state": "all"})
    incidents = [
        i for i in issues_raw
        if "pull_request" not in i
        and any(lbl.get("name") == "incident" for lbl in i.get("labels", []))
    ]

    total_releases = len(releases)
    weeks = max(WINDOW_DAYS / 7.0, 1.0)
    deployment_frequency_per_week = round(total_releases / weeks, 4)

    lead_times = []
    for idx, rel in enumerate(releases):
        tag = rel.get("tag_name")
        deploy_dt = parse_iso(rel.get("published_at"))
        if not tag or not deploy_dt:
            continue
        if idx == 0:
            # Sin release previa, aproxima desde el primer commit del repo si existe
            commits = fetch_paginated("/commits", {"sha": "main"})
            if commits:
                first_dt = parse_iso(commits[-1].get("commit", {}).get("committer", {}).get("date"))
                if first_dt:
                    lead_times.append(round((deploy_dt - first_dt).total_seconds() / 3600.0, 2))
        else:
            prev_tag = releases[idx - 1].get("tag_name")
            if prev_tag:
                lt = lead_time_hours(prev_tag, tag, deploy_dt)
                if lt is not None:
                    lead_times.append(lt)

    median_lead_time_hours = round(statistics.median(lead_times), 2) if lead_times else None

    failed_incidents = [
        i for i in incidents
        if any(lbl.get("name") in {"production", "hotfix", "rollback"} for lbl in i.get("labels", []))
    ]
    cfr_percent = (
        round((len(failed_incidents) / total_releases) * 100.0, 2)
        if total_releases > 0
        else 0.0
    )

    mttr_hours_list = []
    for inc in incidents:
        created_dt = parse_iso(inc.get("created_at"))
        closed_dt = parse_iso(inc.get("closed_at"))
        if created_dt and closed_dt and closed_dt >= created_dt:
            mttr_hours_list.append((closed_dt - created_dt).total_seconds() / 3600.0)

    mttr_hours = round(statistics.mean(mttr_hours_list), 2) if mttr_hours_list else None

    report = {
        "repository": f"{OWNER}/{REPO}",
        "generated_at": now.isoformat(),
        "window_days": WINDOW_DAYS,
        "dora_metrics": {
            "deployment_frequency_per_week": deployment_frequency_per_week,
            "total_releases": total_releases,
            "lead_time_for_changes_hours_median": median_lead_time_hours,
            "change_failure_rate_percent": cfr_percent,
            "mttr_hours_mean": mttr_hours,
        },
        "counts": {
            "releases_considered": total_releases,
            "incident_issues_total": len(incidents),
            "incident_issues_closed": len(mttr_hours_list),
            "failed_deployments_proxy": len(failed_incidents),
        },
    }

    os.makedirs("outputs", exist_ok=True)
    out_path = os.path.join("outputs", "dora-metrics-report.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
