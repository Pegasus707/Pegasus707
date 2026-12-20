"""Refresh public profile data without making generated commits on main."""
import base64
import hashlib
import json
import os
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from mac_panel import render

USER = "Pegasus707"
REPO = f"/repos/{USER}/{USER}"
BRANCH = "profile-metrics"
DAY = timedelta(days=1)


def api(path, method="GET", data=None, allow_missing=False):
    headers = {
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "User-Agent": "macintosh-profile-stats",
    }
    body = None if data is None else json.dumps(data).encode()
    req = Request("https://api.github.com" + path, data=body, headers=headers, method=method)
    for delay in (2, 5, None):
        try:
            with urlopen(req, timeout=30) as result:
                return json.load(result)
        except HTTPError as exc:
            if allow_missing and exc.code == 404:
                return None
            if exc.code not in (429, 500, 502, 503, 504) or delay is None:
                raise RuntimeError(f"{method} {path} failed with HTTP {exc.code}") from exc
        except (URLError, TimeoutError):
            if delay is None:
                raise
        time.sleep(delay)


def github_user(fields):
    result = api("/graphql", "POST", {
        "query": "query($login:String!) { user(login:$login) { " + fields + " } }",
        "variables": {"login": USER},
    })
    if result.get("errors"):
        raise RuntimeError([e["message"] for e in result["errors"]])
    return result["data"]["user"]


def repositories():
    """Read the public, non-fork repositories owned by the profile account."""
    languages = Counter()
    count = stars = 0
    page = 1
    while True:
        repos = api(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        for repo in repos:
            if repo["private"] or repo["fork"] or repo["owner"]["login"] != USER:
                continue
            count += 1
            stars += repo["stargazers_count"]
            if repo["name"].lower() != USER.lower():
                languages.update(api(f'/repos/{USER}/{repo["name"]}/languages'))
        if len(repos) < 100:
            break
        page += 1
    if not count or not languages:
        raise RuntimeError("Incomplete public repository data")
    return {"repositories": count, "stars": stars, "language_bytes": dict(languages)}


def streaks(days, today):
    """Use consecutive calendar dates. Yesterday's streak stays open through today."""
    dates = sorted(d for d, n in days.items() if n > 0 and d <= today)
    longest = run = 0
    previous = None
    best_start = best_end = None
    for d in dates:
        run = run + 1 if previous and d == previous + DAY else 1
        if run > longest:
            longest = run
            best_start, best_end = d - (run - 1) * DAY, d
        previous = d
    current = run if previous and previous >= today - DAY else 0
    return {
        "current": current, "longest": longest,
        "best_from": best_start.isoformat() if best_start else None,
        "best_to": best_end.isoformat() if best_end else None,
        "last_active": previous.isoformat() if previous else None,
    }


def contributions(now):
    """Use GitHub's contribution dates, not raw commit timestamps."""
    created = date.fromisoformat(github_user("createdAt")["createdAt"][:10])
    today = now.date()
    days = {}
    types = {"commits": "totalCommitContributions", "pull_requests": "totalPullRequestContributions",
             "issues": "totalIssueContributions", "reviews": "totalPullRequestReviewContributions"}
    totals = Counter()
    for year in range(created.year, today.year + 1):
        end = min(date(year, 12, 31), today)
        until = now.strftime("%Y-%m-%dT%H:%M:%SZ") if end == today else f"{end}T23:59:59Z"
        fields = 'contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%s") {' % (year, until)
        fields += " ".join(types.values())
        fields += " contributionCalendar { weeks { contributionDays { date contributionCount } } } }"
        group = github_user(fields)["contributionsCollection"]
        for name, key in types.items():
            totals[name] += group[key]
        for week in group["contributionCalendar"]["weeks"]:
            for item in week["contributionDays"]:
                d = date.fromisoformat(item["date"])
                if d.year == year and created <= d <= today:
                    days[d] = item["contributionCount"]
    if len(days) != (today - created).days + 1:
        raise RuntimeError("Incomplete contribution calendar, keeping the previous stats")
    return {**totals, "since": str(created), "contributions": sum(days.values()),
            "active_days": sum(n > 0 for n in days.values()), **streaks(days, today)}


def publish(files):
    """Make a fast-forward commit only when a value, date or drawing changes."""
    ref = api(REPO + "/git/ref/heads/" + BRANCH, allow_missing=True)
    parents = [ref["object"]["sha"]] if ref else []
    tree = None
    if parents:
        tree = api(REPO + "/git/commits/" + parents[0])["tree"]["sha"]
        listing = api(REPO + "/git/trees/" + tree)["tree"]
        previous = {entry["path"]: entry["sha"] for entry in listing}
        def blob_id(text):
            data = text.encode()
            return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if all(previous.get(name) == blob_id(text) for name, text in files.items()):
            print("Checked GitHub. The published stats are current.")
            return
    entries = [{"mode": "100644", "path": name, "type": "blob", "content": value}
               for name, value in files.items()]
    data = {"tree": entries}
    if tree:
        data["base_tree"] = tree
    new_tree = api(REPO + "/git/trees", "POST", data)["sha"]
    commit = api(REPO + "/git/commits", "POST", {
        "parents": parents, "tree": new_tree, "message": "Refresh public profile metrics"
    })["sha"]
    if ref:
        api(REPO + "/git/refs/heads/" + BRANCH, "PATCH", {"sha": commit, "force": False})
    else:
        api(REPO + "/git/refs", "POST", {"ref": "refs/heads/" + BRANCH, "sha": commit})
    print("Published public stats at", commit)


if __name__ == "__main__":
    now = datetime.now(timezone.utc)
    data = {"as_of_utc": str(now.date()), **repositories(), **contributions(now)}
    # Reuse the timestamp when nothing changed, so the schedule creates no empty commits.
    previous = api(REPO + "/contents/stats.json?ref=" + BRANCH, allow_missing=True)
    prior = json.loads(base64.b64decode(previous["content"])) if previous else {}
    stamp = prior.pop("updated_utc", None)
    data["updated_utc"] = stamp if stamp and prior == data else now.strftime("%Y-%m-%d %H:%M")
    print(json.dumps(data, sort_keys=True))
    publish({"stats.json": json.dumps(data, sort_keys=True, indent=2) + "\n",
             "desktop.svg": render(data, mobile=False), "mobile.svg": render(data, mobile=True)})
