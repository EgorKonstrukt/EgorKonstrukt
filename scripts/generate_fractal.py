#!/usr/bin/env python3
"""Generate the hero fractal animation (assets/fractal.svg).

A warm, organic radial fractal: twelve branching arms, counter-rotating ray
rings, soft aurora halos and a breathing core. Every motion is a CSS
transform/opacity keyframe on a small group, so it stays smooth and cheap.
The file is fully self-contained: no JavaScript, no external requests.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

W, H = 1280, 360
CX, CY = 640.0, 180.0
SEED = 20261227

# palette (warm, ember on charcoal)
BG = "#0c0907"
BORDER = "#231b15"
CREAM = "#fff1dc"

MONO = "'Cascadia Code','JetBrains Mono','SF Mono',Consolas,Menlo,monospace"


def pt(theta: float, u: float, v: float = 0.0) -> tuple[float, float]:
    a = math.radians(theta)
    return (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))


def fmt(x: float, y: float) -> str:
    return f"{x:.1f} {y:.1f}"


def blade(bx: float, by: float, theta: float, length: float, w0: float,
          bend: float = 0.0) -> str:
    """Tapered leaf starting at (bx, by) pointing along theta (degrees)."""
    a = math.radians(theta)
    ca, sa = math.cos(a), math.sin(a)

    def f(u: float, v: float) -> str:
        return fmt(bx + u * ca - v * sa, by + u * sa + v * ca)

    b = bend
    return (
        f"M{f(0, w0)}"
        f"C{f(0.40 * length, w0 * 1.06 + 0.30 * b)} "
        f"{f(0.74 * length, w0 * 0.42 + 0.72 * b)} {f(length, b)}"
        f"C{f(0.74 * length, -w0 * 0.42 + 0.72 * b)} "
        f"{f(0.40 * length, -w0 * 1.06 + 0.30 * b)} {f(0, -w0)}"
        f"Q{f(-0.11 * length, 0)} {f(0, w0)}Z"
    )


def polar_xy(r: float, theta: float) -> tuple[float, float]:
    a = math.radians(theta)
    return (r * math.cos(a), r * math.sin(a))


def arm_paths(theta: float, length: float, w0: float, bend: float,
              rng: random.Random) -> list[tuple[str, float]]:
    """One fractal arm: main petal + shoulder forks + forked branches + twigs."""
    out: list[tuple[str, float]] = []
    out.append((blade(0, 0, theta, length, w0, bend), 0.0))

    # shoulder forks
    for sign in (-1, 1):
        u = length * rng.uniform(0.27, 0.32)
        bx, by = polar_xy(u, theta)
        d = theta + sign * rng.uniform(31, 38)
        ln = length * rng.uniform(0.17, 0.21)
        out.append((blade(bx, by, d, ln, w0 * rng.uniform(0.36, 0.44),
                          sign * rng.uniform(1.0, 2.2)), 0.0))

    # main fork pair
    for sign in (-1, 1):
        frac = rng.uniform(0.50, 0.56)
        bx, by = polar_xy(length * frac, theta)
        d = theta + sign * rng.uniform(23, 28)
        ln = length * rng.uniform(0.34, 0.40)
        wb = w0 * rng.uniform(0.42, 0.50)
        bb = sign * rng.uniform(1.2, 2.6)
        out.append((blade(bx, by, d, ln, wb, bb), 0.0))

        # twigs on the branch
        for tsign in (-1, 1):
            tf = rng.uniform(0.42, 0.58)
            tx, ty = polar_xy(ln * tf, d)
            tx, ty = bx + tx, by + ty
            td = d + tsign * rng.uniform(24, 31)
            tln = ln * rng.uniform(0.40, 0.50)
            out.append((blade(tx, ty, td, tln, wb * rng.uniform(0.44, 0.56),
                              tsign * rng.uniform(0.8, 1.6)), 0.0))
    return out


def build() -> str:
    rng = random.Random(SEED)
    o: list[str] = []
    w = o.append

    w(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">'
    )
    w('<title id="t">Living fractal</title>')
    w(
        '<desc id="d">A warm animated fractal bloom: twelve branching fractal arms, '
        'counter-rotating rays, soft ember glow and drifting dust.</desc>'
    )

    # ------------------------------------------------------------- defs -----
    w("<defs>")
    w(f'<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>')

    # background wash
    w(
        '<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="640">'
        '<stop offset="0" stop-color="#1a110b"/><stop offset="0.45" stop-color="#110c09"/>'
        '<stop offset="1" stop-color="#0b0806"/></radialGradient>'
    )
    # aurora halos
    for gid, color, alpha in (
        ("haloWarm", "#e39a63", 0.42),
        ("haloPeach", "#f6cfa0", 0.18),
        ("haloRust", "#c2603f", 0.36),
    ):
        w(
            f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" '
            f'stop-opacity="{alpha}"/><stop offset="0.55" stop-color="{color}" '
            f'stop-opacity="{alpha * 0.38:.3f}"/><stop offset="1" stop-color="{color}" '
            'stop-opacity="0"/></radialGradient>'
        )
    # petals (radial, so colour depends on the distance from the core)
    w(
        '<radialGradient id="p1" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="172">'
        '<stop offset="0" stop-color="#ffe0bf"/><stop offset="0.20" stop-color="#f3ab7d"/>'
        '<stop offset="0.48" stop-color="#dc7b58"/><stop offset="0.76" stop-color="#bf5c3e"/>'
        '<stop offset="1" stop-color="#9c4630"/></radialGradient>'
    )
    w(
        '<radialGradient id="p2" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="172">'
        '<stop offset="0" stop-color="#fff3dd"/><stop offset="0.22" stop-color="#f8cd97"/>'
        '<stop offset="0.52" stop-color="#eba55f"/><stop offset="0.80" stop-color="#d78848"/>'
        '<stop offset="1" stop-color="#b96c38"/></radialGradient>'
    )
    w(
        '<radialGradient id="p3" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="172">'
        '<stop offset="0" stop-color="#f9c8a6"/><stop offset="0.35" stop-color="#e59d75"/>'
        '<stop offset="0.72" stop-color="#c47251"/><stop offset="1" stop-color="#9e4c33"/>'
        '</radialGradient>'
    )
    w(
        '<radialGradient id="leaf" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="110">'
        '<stop offset="0" stop-color="#fff8ec"/><stop offset="0.45" stop-color="#f9dcb8"/>'
        '<stop offset="1" stop-color="#eeb689"/></radialGradient>'
    )
    w(
        '<radialGradient id="ray" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="176">'
        '<stop offset="0" stop-color="#ffe9c9" stop-opacity="0.90"/>'
        '<stop offset="0.30" stop-color="#ffd9a6" stop-opacity="0.62"/>'
        '<stop offset="0.62" stop-color="#eea373" stop-opacity="0.34"/>'
        '<stop offset="0.88" stop-color="#d97757" stop-opacity="0.14"/>'
        '<stop offset="1" stop-color="#d97757" stop-opacity="0"/></radialGradient>'
    )
    w(
        '<radialGradient id="ray2" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="176">'
        '<stop offset="0" stop-color="#ffdfb5" stop-opacity="0.0"/>'
        '<stop offset="0.30" stop-color="#ffd3a0" stop-opacity="0.42"/>'
        '<stop offset="0.70" stop-color="#e89a6a" stop-opacity="0.26"/>'
        '<stop offset="1" stop-color="#d97757" stop-opacity="0"/></radialGradient>'
    )
    w(
        '<radialGradient id="core" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="58">'
        '<stop offset="0" stop-color="#fffaf1" stop-opacity="1"/>'
        '<stop offset="0.28" stop-color="#ffe6c4" stop-opacity="0.95"/>'
        '<stop offset="0.58" stop-color="#f2a878" stop-opacity="0.55"/>'
        '<stop offset="1" stop-color="#d97757" stop-opacity="0"/></radialGradient>'
    )
    w(
        '<radialGradient id="vignette" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="620">'
        '<stop offset="0" stop-color="#060403" stop-opacity="0"/>'
        '<stop offset="0.55" stop-color="#060403" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#060403" stop-opacity="0.62"/></radialGradient>'
    )
    w(
        '<linearGradient id="flare" gradientUnits="userSpaceOnUse" x1="-640" y1="0" x2="640" y2="0">'
        '<stop offset="0" stop-color="#ffe2ba" stop-opacity="0"/>'
        '<stop offset="0.30" stop-color="#ffe2ba" stop-opacity="0.25"/>'
        '<stop offset="0.5" stop-color="#fff0d8" stop-opacity="0.85"/>'
        '<stop offset="0.70" stop-color="#ffe2ba" stop-opacity="0.25"/>'
        '<stop offset="1" stop-color="#ffe2ba" stop-opacity="0"/></linearGradient>'
    )
    w("</defs>")

    # -------------------------------------------------------------- css -----
    w("<style>")
    w(
        ".spin{animation:spin linear infinite}"
        ".spinv{animation:spinv linear infinite}"
        "@keyframes spin{to{transform:rotate(360deg)}}"
        "@keyframes spinv{to{transform:rotate(-360deg)}}"
        ".breathe{animation:breathe 9s ease-in-out infinite alternate}"
        "@keyframes breathe{from{transform:scale(1)}to{transform:scale(1.045)}}"
        ".breathe2{animation:breathe2 7s ease-in-out infinite alternate}"
        "@keyframes breathe2{from{transform:scale(1)}to{transform:scale(1.065)}}"
        ".sway{animation:sway var(--dur,8s) ease-in-out infinite alternate;"
        "animation-delay:var(--delay,0s)}"
        "@keyframes sway{from{transform:rotate(-1.7deg)}to{transform:rotate(1.7deg)}}"
        ".pulse{animation:pulse 5.2s ease-in-out infinite alternate}"
        "@keyframes pulse{from{transform:scale(.94);opacity:.9}to{transform:scale(1.1);opacity:1}}"
        ".twinkle{animation:twinkle var(--dur,3.6s) ease-in-out infinite alternate;"
        "animation-delay:var(--delay,0s)}"
        "@keyframes twinkle{from{opacity:.15}to{opacity:.85}}"
        ".flare{animation:flare var(--dur,7s) ease-in-out infinite alternate;"
        "animation-delay:var(--delay,0s)}"
        "@keyframes flare{from{transform:scaleX(.9)}to{transform:scaleX(1.06)}}"
        ".drift{animation:drift var(--dur,18s) ease-in-out infinite alternate;"
        "animation-delay:var(--delay,0s)}"
        "@keyframes drift{from{transform:translate(-26px,7px) scale(.96)}"
        "to{transform:translate(24px,-8px) scale(1.06)}}"
    )
    w("</style>")

    # ------------------------------------------------------------- scene ----
    w('<g clip-path="url(#card)">')
    # background
    w(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    w(f'<g transform="translate({CX:g} {CY:g})"><rect x="-640" y="-180" width="1280" height="360" fill="url(#bg)"/></g>')

    # aurora blobs (drawn around the card centre so drift/scale rotate about 0,0)
    w(f'<g transform="translate({CX:g} {CY:g})">')
    w(
        '<g class="drift" style="--dur:19s;--delay:-4s">'
        '<ellipse cx="0" cy="8" rx="560" ry="150" fill="url(#haloWarm)"/></g>'
    )
    w(
        '<g class="drift" style="--dur:25s;--delay:-11s">'
        '<ellipse cx="-260" cy="-26" rx="310" ry="120" fill="url(#haloPeach)"/></g>'
    )
    w(
        '<g class="drift" style="--dur:23s;--delay:-17s">'
        '<ellipse cx="290" cy="30" rx="330" ry="130" fill="url(#haloRust)"/></g>'
    )
    w("</g>")

    # ---- bloom layers (local coordinates centred on 0,0) --------------------
    w(f'<g transform="translate({CX:g} {CY:g})">')

    # outer ray ring B (short, counter-clockwise)
    w('<g class="spinv" style="animation-duration:132s" opacity=".9">')
    n = 30
    for i in range(n):
        theta = i * 360 / n + rng.uniform(-4, 4)
        r_in = rng.uniform(26, 54)
        length = rng.uniform(46, 88)
        w0 = rng.uniform(1.6, 2.8)
        bx, by = polar_xy(r_in, theta)
        w(f'<path d="{blade(bx, by, theta, length, w0, rng.uniform(-1.6, 1.6))}" fill="url(#ray2)"/>')
    w("</g>")

    # outer ray ring A (long, clockwise)
    w('<g class="spin" style="animation-duration:172s" opacity=".85">')
    n = 42
    for i in range(n):
        theta = i * 360 / n + rng.uniform(-2.6, 2.6)
        length = rng.uniform(118, 171)
        if i % 3 == 0:
            length = rng.uniform(96, 128)
        w0 = rng.uniform(2.2, 3.8)
        w(f'<path d="{blade(0, 0, theta, length, w0, rng.uniform(-2.2, 2.2))}" fill="url(#ray)"/>')
    w("</g>")

    # deep back petals (12, offset 15 deg, clockwise)
    w('<g class="spin" style="animation-duration:240s" opacity=".8">')
    for i in range(12):
        theta = 15 + i * 30 + rng.uniform(-1.2, 1.2)
        length = rng.uniform(112, 136)
        w(f'<path d="{blade(0, 0, theta, length, rng.uniform(16.0, 18.5), rng.uniform(-2.4, 2.4))}" fill="url(#p3)"/>')
    w("</g>")

    # inner leaf petals (12, offset 15 deg, clockwise, breathing)
    w('<g class="spin" style="animation-duration:150s">')
    w('<g class="breathe2">')
    for i in range(12):
        theta = 15 + i * 30 + rng.uniform(-1.4, 1.4)
        length = rng.uniform(70, 86)
        w(f'<path d="{blade(0, 0, theta, length, rng.uniform(9.5, 11.5), rng.uniform(-1.8, 1.8))}" '
          'fill="url(#leaf)" opacity=".78"/>')
    w("</g></g>")

    # main fractal arms (12, counter-clockwise, breathing, each swaying)
    w('<g class="spinv" style="animation-duration:300s">')
    w('<g class="breathe">')
    for i in range(12):
        theta = i * 30 + rng.uniform(-0.9, 0.9)
        length = rng.uniform(138, 158)
        w0 = rng.uniform(12.4, 14.4)
        grad = "p1" if i % 2 == 0 else "p2"
        dur = rng.uniform(6.4, 9.6)
        delay = -rng.uniform(0, dur)
        w(f'<g class="sway" style="--dur:{dur:.2f}s;--delay:{delay:.2f}s">')
        for d, _ in arm_paths(theta, length, w0, rng.uniform(-1.8, 1.8), rng):
            w(f'<path d="{d}" fill="url(#{grad})"/>')
        w("</g>")
    w("</g></g>")

    # horizontal light flares (lens-flare streaks through the core)
    for length, height, op, dur, delay in (
        (1280, 2.2, 0.55, 7.5, -2.0),
        (940, 7.0, 0.24, 9.5, -5.0),
        (620, 16.0, 0.13, 8.0, -1.0),
        (1280, 1.2, 0.35, 6.2, -3.4),
    ):
        w(
            f'<g class="flare" style="--dur:{dur}s;--delay:{delay}s" opacity="{op}">'
            f'<rect x="{-length / 2:g}" y="{-height / 2:g}" width="{length}" height="{height}" '
            f'rx="{height / 2:g}" fill="url(#flare)"/></g>'
        )

    # core
    w('<g class="pulse">')
    w('<circle r="58" fill="url(#core)"/>')
    w("</g>")
    w('<g class="spin" style="animation-duration:26s" opacity=".9">')
    for i in range(8):
        theta = i * 45 + 22.5
        ln = rng.uniform(26, 38)
        w(f'<path d="{blade(0, 0, theta, ln, rng.uniform(2.0, 2.8))}" fill="#fff2da" opacity=".85"/>')
    w("</g>")
    w('<circle r="5.5" fill="#fffaf2"/>')

    # drifting dust
    for dur, direction, count, rmin, rmax in (
        (205, "spin", 14, 62, 172),
        (163, "spinv", 11, 44, 150),
    ):
        w(f'<g class="{direction}" style="animation-duration:{dur}s">')
        for j in range(count):
            r = rng.uniform(rmin, rmax)
            a = rng.uniform(0, 360)
            x, y = polar_xy(r, a)
            cr = rng.uniform(1.0, 2.3)
            color = "#ffe1b0" if j % 3 else "#f2b35c"
            td = rng.uniform(2.8, 5.6)
            w(
                f'<circle class="twinkle" cx="{x:.1f}" cy="{y:.1f}" r="{cr:.1f}" '
                f'fill="{color}" style="--dur:{td:.2f}s;--delay:{-rng.uniform(0, td):.2f}s"/>'
            )
        w("</g>")

    w("</g>")  # bloom translate

    # vignette
    w(f'<g transform="translate({CX:g} {CY:g})"><rect x="-640" y="-180" width="1280" height="360" fill="url(#vignette)"/></g>')
    w("</g>")  # clip

    w(
        f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="15.25" '
        f'fill="none" stroke="{BORDER}" stroke-width="1.5"/>'
    )
    w("</svg>")
    return "\n".join(o) + "\n"


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets = root / "assets"
    assets.mkdir(exist_ok=True)
    svg = build()
    target = assets / "fractal.svg"
    target.write_text(svg, encoding="utf-8")
    print(f"wrote {target} ({len(svg) / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
