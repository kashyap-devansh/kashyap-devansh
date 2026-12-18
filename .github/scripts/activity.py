"""Rewrite the recent-activity block in README.md from the GitHub API."""
import json, os, re, urllib.request
from datetime import datetime

USER = os.environ.get("GH_USER", "kashyap-devansh")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
SKIP = {USER}  # the profile repo itself


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


repos = get(f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=20")
lines = []
for repo in repos:
    if repo["name"] in SKIP or repo["fork"]:
        continue
    commits = get(f"https://api.github.com/repos/{USER}/{repo['name']}/commits?per_page=1")
    if not commits:
        continue
    c = commits[0]
    msg = c["commit"]["message"].splitlines()[0].replace("|", "/")
    if len(msg) > 60:
        msg = msg[:57] + "..."
    when = datetime.fromisoformat(c["commit"]["committer"]["date"].replace("Z", "+00:00"))
    day = when.strftime("%b %d")
    lines.append((when, f"`{day}` &nbsp; **[{repo['name']}]({repo['html_url']})** &nbsp;·&nbsp; {msg}<br>"))

lines = [l for _, l in sorted(lines, reverse=True)[:5]]

block = "<!--ACTIVITY:START-->\n" + "\n".join(lines) + "\n<!--ACTIVITY:END-->"
readme = open("README.md").read()
new = re.sub(r"<!--ACTIVITY:START-->.*?<!--ACTIVITY:END-->", lambda _: block, readme, flags=re.S)
open("README.md", "w").write(new)
print("\n".join(lines))
