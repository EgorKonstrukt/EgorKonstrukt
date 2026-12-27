#!/usr/bin/env python3
"""Generate the hero fractal animation (assets/fractal.svg).

A warm, organic fractal bloom whose *shape* keeps changing: every petal,
fork, twig and ray is recomputed over a periodic loop and morphed with SMIL
<animate attributeName="d">. Growth waves travel around the ring, branches
open and fold, rays stretch and retract.

The file is fully self-contained: no JavaScript, no external requests.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

W, H = 1280, 360
CX, CY = 640.0, 180.0
SEED = 20261227

LOOP = 14.0   # seconds per seamless loop
KF = 20       # keyframes per loop (plus the repeated end frame)
TAU = 2 * math.pi

BG = "#0c0907"
BORDER = "#231b15"


# ------------------------------------------------------------- geometry ----
def polar_xy(r: float, theta: float) -> tuple[float, float]:
    a = math.radians(theta)
    return (r * math.cos(a), r * math.sin(a))


def blade(bx: float, by: float, theta: float, length: float, w0: float,
          bend: float = 0.0) -> str:
    """Tapered leaf starting at (bx, by) pointing along theta (degrees)."""
    a = math.radians(theta)
    ca, sa = math.cos(a), math.sin(a)

    def f(u: float, v: float) -> str:
        return f"{bx + u * ca - v * sa:.1f} {by + u * sa + v * ca:.1f}"

    L, b = length, bend
    return (
        f"M{f(0, w0)}"
        f"C{f(0.40 * L, w0 * 1.06 + 0.30 * b)} {f(0.74 * L, w0 * 0.42 + 0.72 * b)} {f(L, b)}"
        f"C{f(0.74 * L, -w0 * 0.42 + 0.72 * b)} {f(0.40 * L, -w0 * 1.06 + 0.30 * b)} {f(0, -w0)}Z"
    )


def S(t: float, cycles: int, phase: float) -> float:
    return math.sin(TAU * cycles * t + phase)


# -------------------------------------------------------------- layers -----
def make_arms(rng: random.Random) -> list[dict]:
    return [
        dict(
            theta0=i * 30 + rng.uniform(-1.0, 1.0),
            L0=rng.uniform(128, 146),
            w0=rng.uniform(12.4, 14.4),
            ph=rng.uniform(0, TAU),
        )
        for i in range(12)
    ]


def arm_d(arm: dict, i: int, t: float) -> str:
    """One complete fractal arm (petal + shoulders + forks + twigs) at time t."""
    th = arm["theta0"] + 2.2 * S(t, 2, i * TAU / 12 + 0.5)
    L = arm["L0"] * (1 + 0.100 * S(t, 2, i * TAU * 2 / 12 + 0.4 + 0.4 * arm["ph"])
                     + 0.055 * S(t, 1, i * 1.1 + 1.7 + arm["ph"]))
    w0 = arm["w0"] * (1 + 0.10 * S(t, 2, i * 0.8 + 2.1 + 0.6 * arm["ph"]))
    bend = 3.2 * S(t, 2, i * 0.62 + 0.9 + 0.5 * arm["ph"])

    parts = [blade(0, 0, th, L, w0, bend)]

    for sign in (-1, 1):
        # shoulder fork
        bx, by = polar_xy(L * 0.29, th)
        d = th + sign * (33 + 5.0 * S(t, 2, i * 0.5 + sign * 0.9 + 0.2))
        ln = L * (0.19 + 0.035 * S(t, 2, i * 0.7 + sign * 1.3 + 2.6))
        wb = w0 * (0.40 + 0.045 * S(t, 2, i * 0.45 + sign * 0.6 + 1.0))
        parts.append(blade(bx, by, d, ln, wb, sign * (1.6 + 0.6 * S(t, 2, i * 0.4 + sign * 0.5 + 0.5))))

        # main fork branch
        fx, fy = polar_xy(L * (0.53 + 0.03 * S(t, 2, i * 0.45 + 0.8)), th)
        fd = th + sign * (25.5 + 5.5 * S(t, 2, i * 0.55 + sign * 1.1 + 2.0))
        fl = L * (0.37 + 0.06 * S(t, 2, i * 0.65 + sign * 0.8 + 1.4))
        fw = w0 * (0.45 + 0.05 * S(t, 2, i * 0.9 + sign * 0.7 + 0.3))
        parts.append(blade(fx, fy, fd, fl, fw, sign * (2.0 + 0.9 * S(t, 2, i * 0.3 + 1.2))))

        # twig on the branch
        tf = 0.50 + 0.08 * S(t, 2, i * 0.35 + sign * 1.4 + 0.6)
        tx, ty = polar_xy(fl * tf, fd)
        tx, ty = fx + tx, fy + ty
        td = fd + sign * (26 + 7 * S(t, 2, i * 0.75 + sign * 0.6 + 2.2))
        tl = fl * (0.45 + 0.09 * S(t, 2, i * 0.5 + sign * 0.3 + 1.9))
        parts.append(blade(tx, ty, td, tl, fw * 0.5, sign * 1.0))

    return "".join(parts)


def make_deep(rng: random.Random) -> list[dict]:
    return [
        dict(
            theta0=15 + i * 30 + rng.uniform(-1.2, 1.2),
            L0=rng.uniform(108, 134),
            w0=rng.uniform(16.0, 18.5),
        )
        for i in range(12)
    ]


def deep_d(petals: list[dict], t: float) -> str:
    out = []
    for i, p in enumerate(petals):
        th = p["theta0"] + 1.7 * S(t, 2, i * TAU / 12 + 1.2)
        L = p["L0"] * (1 + 0.12 * S(t, 2, i * TAU * 2 / 12 + 1.9) + 0.035 * S(t, 1, i * 0.9 + 0.3))
        w0 = p["w0"] * (1 + 0.09 * S(t, 2, i * 0.7 + 2.4))
        out.append(blade(0, 0, th, L, w0, 2.4 * S(t, 2, i * 0.58 + 0.3)))
    return "".join(out)


def make_leaves(rng: random.Random) -> list[dict]:
    return [
        dict(
            theta0=15 + i * 30 + rng.uniform(-1.4, 1.4),
            L0=rng.uniform(66, 84),
            w0=rng.uniform(9.5, 11.5),
        )
        for i in range(12)
    ]


def leaves_d(petals: list[dict], t: float) -> str:
    out = []
    for i, p in enumerate(petals):
        th = p["theta0"] + 2.0 * S(t, 2, i * TAU / 12 + 2.1)
        L = p["L0"] * (1 + 0.19 * S(t, 2, i * TAU * 2 / 12 + 0.6) + 0.05 * S(t, 1, i * 1.1 + 0.4))
        w0 = p["w0"] * (1 + 0.12 * S(t, 2, i * 0.8 + 0.9))
        out.append(blade(0, 0, th, L, w0, 1.8 * S(t, 2, i * 0.65 + 1.0)))
    return "".join(out)


def make_rays(rng: random.Random) -> list[dict]:
    rays = []
    for i in range(36):
        base = rng.uniform(118, 156)
        if i % 3 == 0:
            base = rng.uniform(96, 126)
        rays.append(
            dict(
                theta0=i * 10 + rng.uniform(-2.6, 2.6),
                L0=base,
                w0=rng.uniform(2.0, 3.4),
                ph=rng.uniform(0, TAU),
            )
        )
    return rays


def rays_d(rays: list[dict], t: float) -> str:
    out = []
    for i, r in enumerate(rays):
        th = r["theta0"] + 2.4 * S(t, 2, i * TAU * 2 / 36 + 0.7 + 0.3 * r["ph"])
        L = r["L0"] * (0.82 + 0.19 * S(t, 2, i * TAU * 3 / 36 + 0.2 + 0.5 * r["ph"])
                       + 0.07 * S(t, 1, i * 0.9 + 1.4 + r["ph"]))
        L = min(L, 172.0)
        out.append(blade(0, 0, th, L, r["w0"], 2.0 * S(t, 2, i * 0.55 + 0.4)))
    return "".join(out)


def smil_d(values: list[str], dur: float = LOOP, kf: int = KF) -> str:
    times = ";".join("0" if k == 0 else ("1" if k == kf else f"{k / kf:.4f}".rstrip("0"))
                     for k in range(kf + 1))
    return (
        f'<animate attributeName="d" dur="{dur:g}s" repeatCount="indefinite" '
        f'calcMode="linear" keyTimes="{times}" values="{";".join(values)}"/>'
    )


def build() -> str:
    rng = random.Random(SEED)
    arms = make_arms(rng)
    deep = make_deep(rng)
    leaves = make_leaves(rng)
    rays = make_rays(rng)
    ts = [(k % KF) / KF for k in range(KF + 1)]

    even_vals, odd_vals = [], []
    for t in ts:
        even_vals.append("".join(arm_d(arms[i], i, t) for i in range(0, 12, 2)))
        odd_vals.append("".join(arm_d(arms[i], i, t) for i in range(1, 12, 2)))
    deep_vals = [deep_d(deep, t) for t in ts]
    leaf_vals = [leaves_d(leaves, t) for t in ts]
    ray_vals = [rays_d(rays, t) for t in ts]

    o: list[str] = []
    w = o.append

    w(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">'
    )
    w('<title id="t">Living fractal</title>')
    w(
        '<desc id="d">A warm animated fractal bloom that continuously changes shape: '
        'twelve branching arms stretch and curl, forks open and fold, rays sweep '
        'around the core.</desc>'
    )

    # ------------------------------------------------------------- defs -----
    w("<defs>")
    w(f'<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>')
    w(
        '<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="640">'
        '<stop offset="0" stop-color="#1a110b"/><stop offset="0.45" stop-color="#110c09"/>'
        '<stop offset="1" stop-color="#0b0806"/></radialGradient>'
    )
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
        "@keyframes spin{to{transform:rotate(360deg)}}"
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
    w(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    w(f'<g transform="translate({CX:g} {CY:g})"><rect x="-640" y="-180" width="1280" height="360" fill="url(#bg)"/></g>')

    # aurora
    w(f'<g transform="translate({CX:g} {CY:g})">')
    w('<g class="drift" style="--dur:19s;--delay:-4s"><ellipse cx="0" cy="8" rx="560" ry="150" fill="url(#haloWarm)"/></g>')
    w('<g class="drift" style="--dur:25s;--delay:-11s"><ellipse cx="-260" cy="-26" rx="310" ry="120" fill="url(#haloPeach)"/></g>')
    w('<g class="drift" style="--dur:23s;--delay:-17s"><ellipse cx="290" cy="30" rx="330" ry="130" fill="url(#haloRust)"/></g>')
    w("</g>")

    # bloom
    w(f'<g transform="translate({CX:g} {CY:g})">')

    # outer morphing rays
    w('<g opacity=".85">')
    w(f'<path d="{ray_vals[0]}" fill="url(#ray)">{smil_d(ray_vals)}</path>')
    w("</g>")

    # deep back petals (morphing)
    w('<g opacity=".8">')
    w(f'<path d="{deep_vals[0]}" fill="url(#p3)">{smil_d(deep_vals)}</path>')
    w("</g>")

    # inner cream petals (morphing)
    w('<g opacity=".82">')
    w(f'<path d="{leaf_vals[0]}" fill="url(#leaf)">{smil_d(leaf_vals)}</path>')
    w("</g>")

    # main fractal arms (morphing): even = terracotta, odd = amber
    w(f'<path d="{even_vals[0]}" fill="url(#p1)">{smil_d(even_vals)}</path>')
    w(f'<path d="{odd_vals[0]}" fill="url(#p2)">{smil_d(odd_vals)}</path>')

    # horizontal light flares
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

    # core (breathing glow + slowly turning inner star)
    w('<g class="pulse">')
    w('<circle r="58" fill="url(#core)"/>')
    w('<g class="spin" style="animation-duration:26s" opacity=".9">')
    for i in range(8):
        theta = i * 45 + 22.5
        ln = rng.uniform(26, 38)
        w(f'<path d="{blade(0, 0, theta, ln, rng.uniform(2.0, 2.8))}" fill="#fff2da" opacity=".85"/>')
    w("</g>")
    w("</g>")
    w('<circle r="5.5" fill="#fffaf2"/>')

    # drifting dust
    for dur, count, rmin, rmax in ((205, 14, 62, 172), (163, 11, 44, 150)):
        w(f'<g class="spin" style="animation-duration:{dur}s">')
        for j in range(count):
            r = rng.uniform(rmin, rmax)
            x, y = polar_xy(r, rng.uniform(0, 360))
            cr = rng.uniform(1.0, 2.3)
            color = "#ffe1b0" if j % 3 else "#f2b35c"
            td = rng.uniform(2.8, 5.6)
            w(
                f'<circle class="twinkle" cx="{x:.1f}" cy="{y:.1f}" r="{cr:.1f}" '
                f'fill="{color}" style="--dur:{td:.2f}s;--delay:{-rng.uniform(0, td):.2f}s"/>'
            )
        w("</g>")

    w("</g>")  # bloom translate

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
