"""Mark each table's speedups by place: 🥇, 🥈, and 🥉, then 🔸 for the rest.

In every markdown table, the rows holding a mark (any of those emoji, or the
older 🔶) are ranked in order, top to bottom. Rerun after rows are added,
removed, or reordered.
Usage, from the wiki root: python3 tools/rank_diamonds.py Leaderboard.md Slide-07-Leaderboard.md
"""
import re
import sys
from pathlib import Path

MARK = re.compile(r"🥇|🥈|🥉|🔸|🔶")
MEDALS = ["🥇", "🥈", "🥉"]


def recolor(text):
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        if not lines[i].startswith("|"):
            i += 1
            continue
        j = i
        while j < len(lines) and lines[j].startswith("|"):
            j += 1
        rows = [k for k in range(i, j) if MARK.search(lines[k])]
        for place, k in enumerate(rows, 1):
            mark = MEDALS[place - 1] if place <= 3 else "🔸"
            lines[k] = MARK.sub(mark, lines[k], count=1)
        i = j
    return "\n".join(lines)


for name in sys.argv[1:]:
    path = Path(name)
    path.write_text(recolor(path.read_text()))
