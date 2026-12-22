#!/usr/bin/env python3
"""PR feedback helper: fetch, reply to, and resolve PR review comments.

Subcommands:
    fetch <PR#>                       Fetch all review threads for a PR
    reply <PR#> <comment-id> <body>   Reply to a review comment
    resolve <thread-id>               Resolve a review thread
    edit <comment-id> <body>          Replace the body of a review comment you posted
    rerequest <PR#> <login>           Re-request a review, refusing Copilot and a reviewer whose latest review is an approval

Uses `gh` CLI for GitHub API calls. Must be on PATH.
"""

import json
import re
import subprocess
import sys


OWNER = "swyfft-insurance"
REPO = "swyfft_web"


def gh(*args, input_data=None):
    """Run a gh CLI command and return parsed JSON output."""
    cmd = ["gh"] + list(args)
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=input_data,
        timeout=30,
    )
    if result.returncode != 0:
        print(json.dumps({
            "error": True,
            "command": " ".join(cmd),
            "stderr": result.stderr.strip(),
        }))
        sys.exit(1)
    if result.stdout.strip():
        return json.loads(result.stdout)
    return {}


def fetch(pr_number):
    """Fetch all review threads and top-level review comments for a PR."""
    query = """
    query($owner: String!, $repo: String!, $pr: Int!) {
      repository(owner: $owner, name: $repo) {
        pullRequest(number: $pr) {
          url
          title
          reviewThreads(first: 100) {
            nodes {
              id
              isResolved
              isOutdated
              path
              line
              startLine
              diffSide
              comments(first: 50) {
                nodes {
                  id
                  databaseId
                  author { login }
                  body
                  createdAt
                  path
                  position
                }
              }
            }
          }
          reviews(first: 50) {
            nodes {
              id
              databaseId
              author { login }
              body
              state
              createdAt
            }
          }
        }
      }
    }
    """
    data = gh(
        "api", "graphql",
        "-f", f"query={query}",
        "-f", f"owner={OWNER}",
        "-f", f"repo={REPO}",
        "-F", f"pr={pr_number}",
    )

    pr_data = data["data"]["repository"]["pullRequest"]
    threads = []

    for thread in pr_data["reviewThreads"]["nodes"]:
        if thread["isResolved"]:
            continue

        comments = []
        for comment in thread["comments"]["nodes"]:
            comments.append({
                "id": comment["id"],
                "databaseId": comment["databaseId"],
                "author": comment["author"]["login"] if comment["author"] else "unknown",
                "body": comment["body"],
                "createdAt": comment["createdAt"],
            })

        threads.append({
            "threadId": thread["id"],
            "path": thread["path"],
            "line": thread["line"],
            "startLine": thread["startLine"],
            "isOutdated": thread["isOutdated"],
            "comments": comments,
        })

    # Top-level review comments (review body text, not attached to specific lines)
    reviews = []
    for review in pr_data["reviews"]["nodes"]:
        body = (review.get("body") or "").strip()
        if not body:
            continue
        reviews.append({
            "id": review["id"],
            "databaseId": review["databaseId"],
            "author": review["author"]["login"] if review["author"] else "unknown",
            "body": body,
            "state": review["state"],
            "createdAt": review["createdAt"],
        })

    result = {
        "pr": pr_number,
        "url": pr_data["url"],
        "title": pr_data["title"],
        "unresolvedThreads": threads,
        "totalUnresolved": len(threads),
        "reviews": reviews,
        "totalReviews": len(reviews),
    }

    print(json.dumps(result, indent=2))


COPILOT_BAN_MSG = (
    "BLOCKED: body contains a copilot mention. Tagging copilot is banned -- it spawns a "
    "coding-agent session on the PR. Remove the mention (including inside quoted text) and retry."
)


def block_copilot_mentions(body):
    """Tagging copilot spawns a coding-agent session on the PR under Eli's account. Banned."""
    if body and re.search(r"@copilot", body, re.IGNORECASE):
        sys.exit(COPILOT_BAN_MSG)


def reply(pr_number, comment_id, body):
    """Reply to a review comment."""
    block_copilot_mentions(body)
    result = gh(
        "api",
        f"repos/{OWNER}/{REPO}/pulls/{pr_number}/comments/{comment_id}/replies",
        "-f", f"body={body}",
    )
    print(json.dumps({
        "success": True,
        "commentId": comment_id,
        "replyId": result.get("id"),
    }))


def edit(comment_id, body):
    """Replace the body of a review comment. GitHub lets only the comment's author edit it."""
    block_copilot_mentions(body)
    result = gh(
        "api",
        "-X", "PATCH",
        f"repos/{OWNER}/{REPO}/pulls/comments/{comment_id}",
        "-f", f"body={body}",
    )
    posted = (result.get("body") or "").replace("\r\n", "\n")
    print(json.dumps({
        "success": posted == body.replace("\r\n", "\n"),
        "commentId": result.get("id"),
    }))


def resolve(thread_id):
    """Resolve a review thread."""
    mutation = f'mutation {{ resolveReviewThread(input:{{threadId:"{thread_id}"}}) {{ thread {{ isResolved }} }} }}'
    result = gh("api", "graphql", "-f", f"query={mutation}")
    is_resolved = result.get("data", {}).get("resolveReviewThread", {}).get("thread", {}).get("isResolved", False)
    print(json.dumps({
        "success": is_resolved,
        "threadId": thread_id,
    }))


def review_reply(pr_number, body):
    """Post an issue comment on the PR conversation tab (for replying to top-level reviews)."""
    block_copilot_mentions(body)
    result = gh(
        "api",
        f"repos/{OWNER}/{REPO}/issues/{pr_number}/comments",
        "-f", f"body={body}",
    )
    print(json.dumps({
        "success": True,
        "prNumber": pr_number,
        "commentId": result.get("id"),
    }))


def rerequest(pr_number, login):
    """Re-request a review. Refuses Copilot, and a reviewer whose latest review is an approval, which a re-request clears."""
    if "copilot" in login.lower():
        sys.exit("BLOCKED: a review is never re-requested from Copilot.")
    reviews = gh("pr", "view", str(pr_number), "--repo", f"{OWNER}/{REPO}", "--json", "latestReviews")
    latest = next(
        (r for r in reviews.get("latestReviews", []) if (r.get("author") or {}).get("login") == login), None)
    if latest and latest.get("state") == "APPROVED":
        sys.exit(f"BLOCKED: {login}'s latest review is APPROVED ({latest.get('submittedAt')}). "
                 "A re-request clears the approval.")
    gh("api", "-X", "POST", f"repos/{OWNER}/{REPO}/pulls/{pr_number}/requested_reviewers",
       "-f", f"reviewers[]={login}")
    print(json.dumps({"success": True, "prNumber": pr_number, "reviewer": login,
                      "latestReview": latest.get("state") if latest else None}))


def main():
    if len(sys.argv) < 2:
        print("Usage: pr-feedback.py <fetch|reply|resolve|review-reply|edit|rerequest> [args...]", file=sys.stderr)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "fetch":
        if len(sys.argv) != 3:
            print("Usage: pr-feedback.py fetch <PR#>", file=sys.stderr)
            sys.exit(1)
        fetch(int(sys.argv[2]))

    elif cmd == "reply":
        if len(sys.argv) != 5:
            print("Usage: pr-feedback.py reply <PR#> <comment-id> <body>", file=sys.stderr)
            sys.exit(1)
        reply(int(sys.argv[2]), sys.argv[3], sys.argv[4])

    elif cmd == "resolve":
        if len(sys.argv) != 3:
            print("Usage: pr-feedback.py resolve <thread-id>", file=sys.stderr)
            sys.exit(1)
        resolve(sys.argv[2])

    elif cmd == "review-reply":
        if len(sys.argv) != 4:
            print("Usage: pr-feedback.py review-reply <PR#> <body>", file=sys.stderr)
            sys.exit(1)
        review_reply(int(sys.argv[2]), sys.argv[3])

    elif cmd == "edit":
        if len(sys.argv) != 4:
            print("Usage: pr-feedback.py edit <comment-id> <body>", file=sys.stderr)
            sys.exit(1)
        edit(sys.argv[2], sys.argv[3])

    elif cmd == "rerequest":
        if len(sys.argv) != 4:
            print("Usage: pr-feedback.py rerequest <PR#> <login>", file=sys.stderr)
            sys.exit(1)
        rerequest(int(sys.argv[2]), sys.argv[3])

    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
