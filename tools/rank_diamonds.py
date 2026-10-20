"""Color each table's diamonds by place: gold, silver, bronze, then greys.

In every markdown table, the rows holding a diamond (the 🔶 emoji or a diamond
image) are ranked in order, top to bottom. Places 4 to N are spread over the
grey levels, darkest first. Rerun after rows are added, removed, or reordered.
Usage, from the wiki root: python3 tools/rank_diamonds.py Leaderboard.md Slide-07-Leaderboard.md
"""
import re
import sys
from pathlib import Path

LEVELS = 12
# The diamond and the space after it. (A no-break space would not keep it on
# its number's line: browsers may always break beside an image.)
MARK = re.compile(r'(?:🔶|<img src="images/diamond-[a-z0-9-]+\.png"[^>]*>)(?: |&nbsp;)?')
METALS = ["gold", "silver", "bronze"]


def ordinal(n):
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def diamond(place, count):
    if place <= 3:
        name = METALS[place - 1]
    else:
        span = max(count - 4, 1)
        level = 1 + int((place - 4) * (LEVELS - 1) / span + 0.5)
        name = f"grey-{level:02d}"
    return f'<img src="images/diamond-{name}.png" width="16" alt="{ordinal(place)}"> '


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
            lines[k] = MARK.sub(diamond(place, len(rows)), lines[k], count=1)
        i = j
    return "\n".join(lines)


for name in sys.argv[1:]:
    path = Path(name)
    path.write_text(recolor(path.read_text()))
