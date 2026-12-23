#!/usr/bin/env python3
"""Fetch a YouTrack ticket with description, comments, custom fields, and all attachments.

With --title-only, print only each ticket's title (SKILL.md § Title-only mode).
"""

import sys
import os
import json
import re
import subprocess
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

# Windows consoles default stdout/stderr to cp1252, which can't encode characters
# common in YouTrack content (e.g. the "→" arrow in RCA comments) and crashes the
# JSON print with UnicodeEncodeError. Force UTF-8 so output is encoding-agnostic.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

YOUTRACK_BASE = "https://swyfft.myjetbrains.com/youtrack"
TITLE_ONLY_FLAG = "--title-only"

# Custom fields worth extracting (skip noise like "Numeric Priority")
RELEVANT_FIELDS = {
    "Stage", "Priority", "IssueType", "Deployed To", "ProductLine",
    "Carrier", "RatingType", "USState", "Assignee", "QA Assignee",
    "Business Owner", "Found in Environment", "Platform", "Effort",
}


def get_api_token():
    """Get YouTrack API token. Prefer pwsh (bash truncates base64 '=' chars)."""
    # Windows user-level env var via pwsh — avoids bash truncation of '=' in base64
    try:
        result = subprocess.run(
            [
                "pwsh", "-NoProfile", "-Command",
                "[System.Environment]::GetEnvironmentVariable('YOUTRACK_API_TOKEN', 'User')",
            ],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass
    # Fallback to process environment (works on Linux/CI)
    token = os.environ.get("YOUTRACK_API_TOKEN")
    if token:
        return token
    print("ERROR: YOUTRACK_API_TOKEN not found in env or Windows user variables", file=sys.stderr)
    sys.exit(1)


def api_get(path, token):
    """GET from the YouTrack REST API. `path` starts with /api/..."""
    url = f"{YOUTRACK_BASE}{path}"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/json")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def download_file(relative_url, dest_path, token):
    """Download a file from YouTrack using a relative URL."""
    url = f"{YOUTRACK_BASE.rstrip('/youtrack')}{relative_url}"
    # The relative URL already starts with /youtrack/api/files/...
    if relative_url.startswith("/youtrack"):
        url = f"https://swyfft.myjetbrains.com{relative_url}"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        with open(dest_path, "wb") as f:
            f.write(resp.read())


def format_timestamp(ts_ms):
    """Convert millisecond timestamp to readable UTC string."""
    if not ts_ms:
        return None
    dt = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)
    return dt.strftime("%Y-%m-%d %H:%M UTC")


def extract_user(user_obj):
    """Pull a display name from a user object."""
    if not user_obj:
        return None
    if isinstance(user_obj, dict):
        return user_obj.get("name") or user_obj.get("login")
    return str(user_obj)


def extract_custom_fields(raw_fields):
    """Extract relevant custom fields into a flat dict."""
    out = {}
    for cf in raw_fields or []:
        name = cf.get("name", "")
        if name not in RELEVANT_FIELDS:
            continue
        value = cf.get("value")
        if value is None:
            out[name] = None
        elif isinstance(value, dict):
            out[name] = value.get("name") or value.get("login") or value.get("text")
        elif isinstance(value, list):
            out[name] = [
                v.get("name", str(v)) if isinstance(v, dict) else str(v)
                for v in value
            ]
        else:
            out[name] = value
    return out


def extract_field_change(activity):
    """Summarize one custom-field change activity (Stage moved, reassigned, priority changed)."""
    def names(items):
        if not items:
            return None
        if isinstance(items, list):
            vals = [i.get("name") if isinstance(i, dict) else str(i) for i in items if i is not None]
            return ", ".join(v for v in vals if v) or None
        if isinstance(items, dict):
            return items.get("name")
        return str(items)

    return {
        "on": format_timestamp(activity.get("timestamp")),
        "author": extract_user(activity.get("author")),
        "field": (activity.get("field") or {}).get("name"),
        "from": names(activity.get("removed")),
        "to": names(activity.get("added")),
    }


def download_all_attachments(attachments, images_dir, attachments_dir, token):
    """Download all attachments, returning (images, other_attachments) maps."""
    images = {}
    other = {}
    seen_names = set()
    for att in attachments:
        mime = att.get("mimeType", "")
        is_image = mime.startswith("image/")
        dest_dir = images_dir if is_image else attachments_dir
        target_map = images if is_image else other
        name = att.get("name", "unknown")
        dest = dest_dir / name
        # Deduplicate filenames
        if name in seen_names:
            stem = dest.stem
            suffix = dest.suffix
            i = 2
            while dest.exists():
                dest = dest_dir / f"{stem}_{i}{suffix}"
                i += 1
        seen_names.add(name)
        try:
            download_file(att["url"], str(dest), token)
            target_map[name] = str(dest)
        except Exception as e:
            target_map[name] = f"DOWNLOAD_FAILED: {e}"
    return images, other


def resolve_images(text, image_map):
    """Replace ![alt](filename){width=...} in markdown with [IMAGE: local_path] markers.

    This makes it obvious exactly where each image appears in the text,
    so Claude can read each image in context rather than cross-referencing
    a separate map.
    """
    # A comment can carry attachments and no body at all, in which case YouTrack returns a
    # null text. Treat that as empty rather than letting re.sub choke on it.
    if not text:
        return ""

    def replace_match(m):
        alt = m.group(1)
        filename = m.group(2).split("/")[-1]  # strip any path prefix
        local_path = image_map.get(filename)
        if local_path and not local_path.startswith("DOWNLOAD_FAILED"):
            if alt:
                return f"[IMAGE ({alt}): {local_path}]"
            return f"[IMAGE: {local_path}]"
        return m.group(0)  # leave unchanged if not downloaded

    # Match ![alt](filename) optionally followed by {width=...}
    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)(?:\{[^}]*\})?", replace_match, text)


def print_titles(issue_ids, token):
    """Title-only mode: one `SW-XXXXX "<title>"` line per ticket and nothing else (SKILL.md § Title-only mode).

    Returns the exit code: 1 when any lookup failed, else 0.
    """
    exit_code = 0
    for issue_id in issue_ids:
        try:
            summary = api_get(f"/api/issues/{issue_id}?fields=summary", token)["summary"]
        except urllib.error.HTTPError as e:
            print(f"{issue_id}: title lookup failed with HTTP {e.code}", file=sys.stderr)
            exit_code = 1
            continue
        print(f'{issue_id} "{summary}"')
    return exit_code


def main():
    usage = ("Usage: read-ticket.py <ISSUE-ID> [TICKET-FOLDER]\n"
             f"       read-ticket.py {TITLE_ONLY_FLAG} <ISSUE-ID> [<ISSUE-ID> ...]")
    if TITLE_ONLY_FLAG in sys.argv[1:]:
        issue_ids = [arg.upper() for arg in sys.argv[1:] if arg != TITLE_ONLY_FLAG]
        if not issue_ids:
            print(usage, file=sys.stderr)
            sys.exit(1)
        sys.exit(print_titles(issue_ids, get_api_token()))

    if len(sys.argv) < 2:
        print(usage, file=sys.stderr)
        sys.exit(1)

    issue_id = sys.argv[1].upper()
    # Ticket-folder name to dump under ~/.claude/tickets/<folder>/artifacts/. Optional: defaults to
    # the issue ID (correct for a first read, before a plan folder exists). Pass an existing plan
    # folder's name (e.g. SW-51860-SW-52867-<title>) to co-locate the dump with that ticket's work.
    ticket_folder = sys.argv[2] if len(sys.argv) > 2 else issue_id
    token = get_api_token()

    # Dump into the ticket's gitignored artifacts area, timestamped so re-reads never overwrite.
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    output_dir = (Path.home() / ".claude" / "tickets" / ticket_folder
                  / "artifacts" / "ticket-dumps" / timestamp)
    output_dir.mkdir(parents=True, exist_ok=True)
    images_dir = output_dir / "images"
    images_dir.mkdir(exist_ok=True)
    attachments_dir = output_dir / "attachments"
    attachments_dir.mkdir(exist_ok=True)

    # --- Fetch issue ---
    issue_fields = ",".join([
        "id", "idReadable", "summary", "description",
        "reporter(login,name)", "created", "updated", "resolved",
        "customFields(name,value(name,login,text))",
        "attachments(id,name,mimeType,size,url)",
        "links(direction,linkType(name),issues(idReadable,summary))",
        "tags(id,name)",
        "watchers(hasStar,issueWatchers(user(login,name)))",
    ])
    issue = api_get(
        f"/api/issues/{issue_id}?fields={urllib.parse.quote(issue_fields, safe='(),*')}",
        token,
    )

    # --- Fetch all comments (paginated) ---
    comments = []
    comment_fields = "id,text,author(login,name),created,updated,mentionedUsers(login,name),attachments(id,name,mimeType,size,url)"
    skip = 0
    while True:
        batch = api_get(
            f"/api/issues/{issue_id}/comments?fields={urllib.parse.quote(comment_fields, safe='(),*')}&$top=50&$skip={skip}",
            token,
        )
        if not batch:
            break
        comments.extend(batch)
        if len(batch) < 50:
            break
        skip += 50

    # --- Fetch field-change history (Stage transitions, reassignments, priority, etc.) ---
    # The MCP has no activities tool; folding this in keeps read-ticket the single source for
    # everything about a ticket. CustomFieldCategory = the field changes worth surfacing.
    activity_fields = "id,timestamp,author(login,name),field(name),added(name),removed(name)"
    try:
        activities_raw = api_get(
            f"/api/issues/{issue_id}/activities"
            f"?fields={urllib.parse.quote(activity_fields, safe='(),*')}"
            f"&categories=CustomFieldCategory&$top=100",
            token,
        )
    except Exception:
        activities_raw = []
    field_history = [
        extract_field_change(a) for a in (activities_raw or [])
        if (a.get("field") or {}).get("name")
    ]

    # --- Download images ---
    all_attachments = list(issue.get("attachments") or [])
    for c in comments:
        all_attachments.extend(c.get("attachments") or [])
    # Deduplicate by attachment id
    seen_ids = set()
    unique_attachments = []
    for att in all_attachments:
        aid = att.get("id")
        if aid and aid not in seen_ids:
            seen_ids.add(aid)
            unique_attachments.append(att)
    downloaded_images, downloaded_attachments = download_all_attachments(
        unique_attachments, images_dir, attachments_dir, token,
    )

    # --- Build output ---
    description_raw = issue.get("description", "")
    description_resolved = resolve_images(description_raw, downloaded_images)

    output = {
        "id": issue.get("idReadable", issue_id),
        "summary": issue.get("summary", ""),
        "url": f"https://swyfft.myjetbrains.com/youtrack/issue/{issue_id}",
        "reporter": extract_user(issue.get("reporter")),
        "created": format_timestamp(issue.get("created")),
        "updated": format_timestamp(issue.get("updated")),
        "resolved": format_timestamp(issue.get("resolved")),
        "customFields": extract_custom_fields(issue.get("customFields")),
        "fieldHistory": field_history,
        "tags": [t.get("name") for t in (issue.get("tags") or []) if isinstance(t, dict) and t.get("name")],
        "tagIds": {t.get("name"): t.get("id") for t in (issue.get("tags") or []) if isinstance(t, dict) and t.get("name")},
        "watchers": [
            extract_user(w.get("user"))
            for w in ((issue.get("watchers") or {}).get("issueWatchers") or [])
            if isinstance(w, dict) and w.get("user")
        ],
        "links": [],
        "description": description_resolved,
        "comments": [],
        "images": downloaded_images,
        "imagesDir": str(images_dir),
        "attachments": downloaded_attachments,
        "attachmentsDir": str(attachments_dir),
    }

    # Links
    for link in issue.get("links") or []:
        direction = link.get("direction", "")
        link_type = (link.get("linkType") or {}).get("name", "")
        for linked in link.get("issues") or []:
            output["links"].append({
                "type": link_type,
                "direction": direction,
                "id": linked.get("idReadable"),
                "summary": linked.get("summary"),
            })

    # Comments — resolve image references inline
    for c in comments:
        comment_text = c.get("text", "")
        output["comments"].append({
            "id": c.get("id"),
            "author": extract_user(c.get("author")),
            "created": format_timestamp(c.get("created")),
            "mentionedUsers": [
                extract_user(u) for u in (c.get("mentionedUsers") or []) if u
            ],
            "text": resolve_images(comment_text, downloaded_images),
        })

    # Write JSON to file
    output_file = output_dir / "ticket.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    # The file is the output. The path tells the caller which dump to read.
    print(output_file)


if __name__ == "__main__":
    main()
