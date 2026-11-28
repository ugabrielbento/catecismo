"""Install the Agency Agents design division as OpenCode subagents.

Source: https://github.com/msitarzewski/agency-agents (design/)
The upstream files are persona prompts with a small frontmatter; OpenCode wants
`description` + `mode`, so we keep the body and translate the head.
"""
import json
import re
import urllib.request
from pathlib import Path

RAW = "https://raw.githubusercontent.com/msitarzewski/agency-agents/main/design/"
API = "https://api.github.com/repos/msitarzewski/agency-agents/contents/design"
DEST = Path(__file__).parent.parent / ".opencode" / "agent"
HDR = {"User-Agent": "catecismo-study-site/1.0"}


def get(url: str) -> str:
    req = urllib.request.Request(url, headers=HDR)
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8")


def split_front(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return {}, text
    head = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            head[k.strip()] = v.strip()
    return head, text[m.end():]


def main() -> None:
    files = json.loads(get(API))
    DEST.mkdir(parents=True, exist_ok=True)
    installed = []

    for f in files:
        if not f["name"].endswith(".md"):
            continue
        text = get(RAW + f["name"])
        head, body = split_front(text)
        slug = f["name"].removesuffix(".md")

        desc = head.get("description", "").replace('"', "'")
        # OpenCode truncates long descriptions in the picker; keep the first sentence.
        short = re.split(r"(?<=\.)\s", desc)[0][:200]

        out = (
            "---\n"
            f"description: {short}\n"
            "mode: subagent\n"
            "temperature: 0.3\n"
            "tools:\n"
            "  write: false\n"
            "  edit: false\n"
            "---\n\n"
            f"<!-- Fonte: agency-agents/design/{f['name']} (MIT) -->\n\n"
            f"{body.lstrip()}"
        )
        (DEST / f"{slug}.md").write_text(out, encoding="utf-8")
        installed.append(slug)

    print(f"instalados {len(installed)} agentes em {DEST}")
    for s in installed:
        print("  ", s)


if __name__ == "__main__":
    main()
