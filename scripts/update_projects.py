import html
import json
import os
import re
import urllib.request

USERNAME = "Lnnaaa"
LIMIT = 5
README = "README.md"
START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"


def fetch_repos():
    repos, page = [], 1
    while True:
        url = f"https://api.github.com/users/{USERNAME}/repos?type=owner&sort=pushed&per_page=100&page={page}"
        headers = {"Accept": "application/vnd.github+json", "User-Agent": USERNAME}
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
            batch = json.load(response)
        repos.extend(batch)
        if len(batch) < 100:
            return repos
        page += 1


def is_featured(repo):
    return (
        bool((repo.get("description") or "").strip())
        and not repo["private"]
        and not repo["fork"]
        and not repo["archived"]
        and repo["name"].lower() != USERNAME.lower()
    )


def build_table(repos):
    rows = ["| Project | What it does |", "| :--- | :--- |"]
    for repo in repos:
        about = " ".join(repo["description"].split())
        about = html.escape(about, quote=False).replace("|", "\\|")
        rows.append(f"| [**{repo['name']}**]({repo['html_url']}) | {about} |")
    return "\n".join(rows)


def main():
    featured = [repo for repo in fetch_repos() if is_featured(repo)][:LIMIT]
    if not featured:
        print("No repository with an About description; README left unchanged.")
        return

    with open(README, encoding="utf-8") as file:
        content = file.read()

    pattern = re.compile(re.escape(START) + ".*?" + re.escape(END), re.DOTALL)
    block = f"{START}\n{build_table(featured)}\n{END}"
    updated, count = pattern.subn(lambda _: block, content, count=1)
    if count == 0:
        raise SystemExit("Markers not found in README.md")

    with open(README, "w", encoding="utf-8") as file:
        file.write(updated)


if __name__ == "__main__":
    main()