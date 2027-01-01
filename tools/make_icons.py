"""Erzeugt icon-192.png und icon-512.png: Kalorienring mit Hantel, ohne Abhängigkeiten."""
import math, pathlib, struct, zlib

BG = (0x0B, 0x4A, 0x4F)
TRACK = (0x2A, 0x6B, 0x70)
MANGO = (0xFF, 0xB6, 0x27)
WHITE = (0xFF, 0xFF, 0xFF)


def box(x, y, cx, cy, w, h, r):
    """Abstand zu einem abgerundeten Rechteck (negativ = innen)."""
    dx, dy = abs(x - cx) - w / 2 + r, abs(y - cy) - h / 2 + r
    return math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - r


def arc(x, y, radius, width, start, sweep):
    """Abstand zu einem Bogen mit runden Enden, Winkel in Grad im Uhrzeigersinn."""
    a = (math.degrees(math.atan2(y, x)) - start) % 360
    if a <= sweep:
        return abs(math.hypot(x, y) - radius) - width / 2
    ends = (math.radians(start), math.radians(start + sweep))
    return min(math.hypot(x - radius * math.cos(e), y - radius * math.sin(e)) for e in ends) - width / 2


def color(x, y, px):
    c = BG
    layers = [
        (arc(x, y, 0.30, 0.075, 135, 270), TRACK),
        (arc(x, y, 0.30, 0.075, 135, 195), MANGO),
        (min(box(x, y, 0, 0, 0.2, 0.045, 0.02),
             box(x, y, -0.085, 0, 0.05, 0.2, 0.02), box(x, y, 0.085, 0, 0.05, 0.2, 0.02),
             box(x, y, -0.143, 0, 0.04, 0.12, 0.018), box(x, y, 0.143, 0, 0.04, 0.12, 0.018)), WHITE),
    ]
    for dist, col in layers:
        a = min(1, max(0, 0.5 - dist / px))
        c = tuple(round(b + (f - b) * a) for b, f in zip(c, col))
    return bytes(c)


def png(path, size):
    px = 1 / size
    raw = b"".join(
        b"\x00" + b"".join(color((x + 0.5) * px - 0.5, (y + 0.5) * px - 0.5, px) for x in range(size))
        for y in range(size))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    print(path.name, size, "ok")


root = pathlib.Path(__file__).resolve().parent.parent
png(root / "icon-192.png", 192)
png(root / "icon-512.png", 512)
