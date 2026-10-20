"""Draw faceted diamond PNGs: gold, silver, bronze, and 12 greys, dark to light.

Pure Python (zlib only). Each is 42x42 pixels, shown at 16x16, so it stays
sharp on high-density screens. Usage, from the wiki root:
python3 tools/make_diamonds.py images
"""
import struct
import sys
import zlib
from pathlib import Path

SIZE = 42
SS = 6  # supersamples per axis
CX, CY = SIZE / 2, SIZE / 2
A, B = 16.5, 19.5  # half width, half height
RIM = 0.09  # rim width, as a fraction of the diamond's "radius"
LEVELS = 12


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def shade(c, f):
    if f >= 0:
        return tuple(v + (255 - v) * f for v in c)
    return tuple(v * (1 + f) for v in c)


def facets(base, k, rim):
    """Colors for the table, the four bevels, and the rim; k scales the contrast."""
    return {
        "table": shade(base, 0.25 * k),
        "tl": shade(base, 0.45 * k),
        "tr": shade(base, 0.15 * k),
        "bl": shade(base, -0.15 * k),
        "br": shade(base, -0.35 * k),
        "rim": shade(base, rim),
    }


def color_at(x, y, f):
    dx, dy = x - CX, y - CY
    r = abs(dx) / A + abs(dy) / B
    if r > 1:
        return None
    if r > 1 - RIM:
        return f["rim"]
    if r < 0.5:
        return f["table"]
    if dy < 0:
        return f["tl"] if dx < 0 else f["tr"]
    return f["bl"] if dx < 0 else f["br"]


def render(f):
    rows = []
    n = SS * SS
    for py in range(SIZE):
        row = bytearray([0])  # filter: none
        for px in range(SIZE):
            acc = [0.0, 0.0, 0.0]
            hits = 0
            for sy in range(SS):
                for sx in range(SS):
                    c = color_at(px + (sx + 0.5) / SS, py + (sy + 0.5) / SS, f)
                    if c:
                        hits += 1
                        for i in range(3):
                            acc[i] += c[i]
            if hits:
                rgb = [round(v / hits) for v in acc]
                row += bytes(rgb + [round(255 * hits / n)])
            else:
                row += bytes(4)
        rows.append(bytes(row))
    return png(SIZE, SIZE, b"".join(rows))


def png(w, h, raw):
    def chunk(tag, data):
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)  # 8-bit RGBA
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
metals = {"gold": "#F2BE1A", "silver": "#AEB6BF", "bronze": "#C07A3A"}
for name, h in metals.items():
    (out / f"diamond-{name}.png").write_bytes(render(facets(hexrgb(h), 1.0, -0.45)))
dark, light = 0x3A, 0xD8
for i in range(LEVELS):
    v = round(dark + (light - dark) * i / (LEVELS - 1))
    (out / f"diamond-grey-{i + 1:02d}.png").write_bytes(
        render(facets((v, v, v), 0.35, -0.35)))
print(sorted(p.name for p in out.glob("diamond-*.png")))
