"""Build the progress page from its sources, so the published artifact is reproducible from the repo.

  analysis/babel/site/template.html   the page, with __DATA__ and __PROMPT__ placeholders
  analysis/babel/site/data.json       the numbers, summarised from results/babel/
  shared/specs/teammate/GOAL_PROMPT.md  the teammate goal; the page embeds the text inside its ```text fence

  python -m analysis.site_build [--check]     --check only verifies the committed page matches its sources

Output: analysis/babel/site/fluxpo_progress.html, which is what gets published as the claude.ai artifact.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SITE = REPO / "analysis/babel/site"
TPL, DATA, OUT = SITE / "template.html", SITE / "data.json", SITE / "fluxpo_progress.html"
PROMPT = REPO / "shared/specs/teammate/GOAL_PROMPT.md"


def build():
    tpl = TPL.read_text(encoding="utf-8")
    data = DATA.read_text(encoding="utf-8")
    json.loads(data)                                     # fail loudly on malformed data rather than shipping it
    md = PROMPT.read_text(encoding="utf-8")
    m = re.search(r"```text\n(.*?)```", md, re.S)
    if not m:
        sys.exit(f"{PROMPT} has no ```text fence to embed")
    prompt = json.dumps(m.group(1).rstrip("\n"), ensure_ascii=False)
    for ph in ("__DATA__", "__PROMPT__"):
        if ph not in tpl:
            sys.exit(f"{TPL} is missing the {ph} placeholder")
    return tpl.replace("__DATA__", data).replace("__PROMPT__", prompt)


def main():
    page = build()
    if "--check" in sys.argv[1:]:
        cur = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if cur == page:
            print(f"{OUT.name} is up to date with its sources")
        else:
            sys.exit(f"{OUT.name} does NOT match its sources (rebuild: python -m analysis.site_build)")
        return
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT} ({len(page)} chars)")


if __name__ == "__main__":
    main()
