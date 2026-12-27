#!/usr/bin/env python3
"""Generate an animated Conway's Game of Life SVG for the profile README.

Self-contained: every generation is a <g> layer that an opacity keyframe
switches on for one time slot; a SMIL <animate> drives the progress line.
No JavaScript, no external requests, no fonts to load.
"""

from __future__ import annotations

import random
from pathlib import Path

# ---------------------------------------------------------------- layout ----
WIDTH, HEIGHT = 1280, 360
COLS, ROWS = 60, 13
CELL, PITCH = 15, 20
X0, Y0 = 40, 58
GRID_W = (COLS - 1) * PITCH + CELL  # 1195
GRID_H = (ROWS - 1) * PITCH + CELL  # 255

FPS_MS = 90
FRAMES = 70
LOOP_MS = FPS_MS * FRAMES
SLOT_PCT = 100 / FRAMES

# ---------------------------------------------------------------- palette ---
BG = "#0b0e13"
BORDER = "#1d2531"
INK = "#a9b4c0"
DIM = "#566170"
LATTICE = "#161d28"
ACCENT = "#3fb950"
TRACK = "#1a212c"

# age buckets: (css class, fill, legend label)
BUCKETS = (
    ("new", "#7ee787", "new"),
    ("young", "#3fb950", "young"),
    ("old", "#2a7a44", "stable"),
)

MONO = "'Cascadia Code','JetBrains Mono','SF Mono',Consolas,Menlo,monospace"
SANS = "'Inter','Segoe UI',Helvetica,Arial,sans-serif"


def step(alive: set[tuple[int, int]]) -> set[tuple[int, int]]:
    """One generation of Conway's Game of Life (B3/S23) on a bounded grid."""
    neighbours: dict[tuple[int, int], int] = {}
    for r, c in alive:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    key = (r + dr, c + dc)
                    neighbours[key] = neighbours.get(key, 0) + 1
    nxt = set()
    for (r, c), n in neighbours.items():
        if 0 <= r < ROWS and 0 <= c < COLS:
            if n == 3 or (n == 2 and (r, c) in alive):
                nxt.add((r, c))
    return nxt


def simulate(seed: int, density: float = 0.32):
    rng = random.Random(seed)
    alive = {
        (r, c)
        for r in range(1, ROWS - 1)
        for c in range(1, COLS - 1)
        if rng.random() < density
    }
    frames: list[set[tuple[int, int]]] = []
    ages: list[dict[tuple[int, int], int]] = []
    age: dict[tuple[int, int], int] = {}
    for _ in range(FRAMES):
        frames.append(set(alive))
        age = {cell: age.get(cell, 0) + 1 for cell in alive}
        ages.append(age)
        alive = step(alive)
    return frames, ages


def bucket_of(age: int) -> int:
    if age <= 1:
        return 0
    if age <= 3:
        return 1
    return 2


def pick_seed() -> int:
    """Pick a soup that stays alive through the whole loop."""
    best, best_score = None, -1.0
    for seed in range(800):
        frames, _ = simulate(seed)
        counts = [len(f) for f in frames]
        if min(counts[3:]) < 100 or max(counts) > 430:
            continue
        score = min(counts[5:]) + sum(counts[5:]) / len(counts[5:]) * 0.2
        if score > best_score:
            best, best_score = seed, score
    assert best is not None
    return best


def cell_path(cells: list[tuple[int, int]]) -> str:
    return "".join(
        f"M{X0 + c * PITCH} {Y0 + r * PITCH}h{CELL}v{CELL}h-{CELL}z"
        for r, c in cells
    )


def build_svg(seed: int):
    frames, ages = simulate(seed)
    counts = [len(f) for f in frames]
    loop_s = LOOP_MS / 1000
    pct = f"{SLOT_PCT:.4f}".rstrip("0").rstrip(".")
    bar_x = 40
    bar_w = WIDTH - 2 * 40

    o: list[str] = []
    w = o.append
    w(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t d">'
    )
    w('<title id="t">Conway\'s Game of Life</title>')
    w(
        '<desc id="d">Animated cellular automaton, 60 by 13 cells, 70 generations per loop. '
        'Bright green cells are newborn, mid green are young, dark green are stable.</desc>'
    )
    w("<defs>")
    w(f'<clipPath id="card"><rect width="{WIDTH}" height="{HEIGHT}" rx="16"/></clipPath>')
    w("</defs>")
    w("<style>")
    w(
        f".f{{opacity:0;animation:slot {loop_s:.2f}s step-end infinite}}"
        f".f0{{opacity:1}}"
        f"@keyframes slot{{0%{{opacity:1}}{pct}%{{opacity:0}}100%{{opacity:0}}}}"
    )
    for cls, fill, _ in BUCKETS:
        w(f".{cls}{{fill:{fill};stroke:{fill};stroke-width:1.2;stroke-linejoin:round}}")
    w(f".mono{{font-family:{MONO}}}")
    w(f".sans{{font-family:{SANS}}}")
    w("</style>")

    w('<g clip-path="url(#card)">')
    w(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>')
    # faint cell lattice
    w(f'<g fill="{LATTICE}">')
    w(
        "".join(
            f'<circle cx="{X0 + c * PITCH + 7.5:g}" cy="{Y0 + r * PITCH + 7.5:g}" r="1"/>'
            for r in range(ROWS)
            for c in range(COLS)
        )
    )
    w("</g>")

    # header
    w(f'<rect x="{X0}" y="27" width="8" height="8" rx="2" fill="{ACCENT}"/>')
    w(
        f'<text x="{X0 + 18}" y="35.5" class="mono" font-size="12.5" font-weight="600" '
        f'letter-spacing="2.2" fill="{INK}">CONWAY&#39;S GAME OF LIFE</text>'
    )
    w(
        f'<text x="{X0 + 258}" y="35.5" class="mono" font-size="11.5" '
        f'letter-spacing="1.6" fill="{DIM}">B3/S23</text>'
    )

    # legend (right aligned)
    lx = WIDTH - X0
    for _, color, label in reversed(BUCKETS):
        w(
            f'<text x="{lx}" y="35.5" text-anchor="end" class="sans" font-size="12" '
            f'fill="#74808f">{label}</text>'
        )
        tw = len(label) * 6.3
        w(f'<rect x="{lx - tw - 14:.1f}" y="28" width="8" height="8" rx="1.5" fill="{color}"/>')
        lx -= tw + 14 + 22

    # generations
    for k, (cells, age) in enumerate(zip(frames, ages)):
        groups: list[list[tuple[int, int]]] = [[], [], []]
        for cell in sorted(cells):
            groups[bucket_of(age[cell])].append(cell)
        cls = "f f0" if k == 0 else "f"
        w(f'<g class="{cls}" style="animation-delay:{k * FPS_MS / 1000:.2f}s">')
        for (bcls, _, _), grp in zip(BUCKETS, groups):
            if grp:
                w(f'<path class="{bcls}" d="{cell_path(grp)}"/>')
        w("</g>")

    # progress line
    w(f'<rect x="{bar_x}" y="336" width="{bar_w}" height="2" rx="1" fill="{TRACK}"/>')
    w(
        f'<rect x="{bar_x}" y="336" width="0" height="2" rx="1" fill="{ACCENT}">'
        f'<animate attributeName="width" from="0" to="{bar_w}" dur="{loop_s:.2f}s" '
        f'repeatCount="indefinite"/></rect>'
    )
    w("</g>")
    w(
        f'<rect x="0.75" y="0.75" width="{WIDTH - 1.5}" height="{HEIGHT - 1.5}" rx="15.25" '
        f'fill="none" stroke="{BORDER}" stroke-width="1.5"/>'
    )
    w("</svg>")
    return "\n".join(o) + "\n", counts


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets = root / "assets"
    assets.mkdir(exist_ok=True)

    seed = pick_seed()
    svg, counts = build_svg(seed)
    target = assets / "game-of-life.svg"
    target.write_text(svg, encoding="utf-8")
    print(
        f"seed={seed} frames={FRAMES} loop={LOOP_MS / 1000:.2f}s "
        f"alive min/avg/max={min(counts)}/{sum(counts) // len(counts)}/{max(counts)}"
    )
    print(f"wrote {target} ({len(svg) / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
