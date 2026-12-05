import json
import os
import sys
import urllib.error
import urllib.request


EXPECTED_CATEGORY = {
    "Methodology": "knowledge",
    "Glossary": "knowledge",
    "Reference": "knowledge",
    "Architecture": "knowledge",
    "ADR": "knowledge",
    "Vision": "specification",
    "Actor": "specification",
    "Product Goal": "specification",
    "Capability": "specification",
    "Use Case": "specification",
    "Feature": "specification",
    "Requirement": "specification",
    "Roadmap": "specification",
    "Epic": "work",
    "Use-Case Slice": "work",
    "User Story": "work",
    "Enhancement": "work",
    "Task": "work",
    "Bug": "work",
    "Research": "work",
    "Specification Change": "work",
}


def validate_issue(issue):
    issue_type = issue.get("type")
    type_name = issue_type.get("name") if isinstance(issue_type, dict) else None
    expected = EXPECTED_CATEGORY.get(type_name)
    if expected is None:
        return [f"Issue type is missing or unrecognized: {type_name!r}"]

    categories = {
        label.get("name")
        for label in issue.get("labels", [])
        if isinstance(label, dict)
        and label.get("name", "").startswith("category:")
    }
    expected_label = f"category:{expected}"
    if categories != {expected_label}:
        return [
            f"Issue type {type_name!r} requires exactly {expected_label!r}; "
            f"found {sorted(categories)!r}"
        ]
    return []


def fetch_issue(api_url, repository, number, token):
    request = urllib.request.Request(
        f"{api_url.rstrip('/')}/repos/{repository}/issues/{number}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "sysnaut-issue-governance",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def main():
    event_path = os.environ.get("GITHUB_EVENT_PATH", "")
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    api_url = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    if not event_path or not repository or not token:
        print("GitHub event, repository, and read token are required.", file=sys.stderr)
        return 2

    with open(event_path, encoding="utf-8") as source:
        event = json.load(source)
    issue_event = event.get("issue") or {}
    number = issue_event.get("number")
    if not isinstance(number, int) or number < 1:
        print("GitHub event does not contain a valid issue number.", file=sys.stderr)
        return 2

    try:
        issue = fetch_issue(api_url, repository, number, token)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        print(f"Could not fetch issue #{number}: {error}", file=sys.stderr)
        return 2

    errors = validate_issue(issue)
    if errors:
        for error in errors:
            print(f"Issue #{number}: {error}", file=sys.stderr)
        return 1

    print(f"Issue #{number}: type and category label agree.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
