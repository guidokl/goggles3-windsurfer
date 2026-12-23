"""Parametric clip-on parabolic trough reflector ("windsurfer") for the fold-up antennas of the DJI Goggles 3.

    python cad/reflector.py            -> stl/*.stl and step/*.step

Units: mm. Part frame = print orientation:
    Z = 0 is the print bed and the antenna TIP side; in use the part hangs upside down.
    The antenna runs along Z through the origin, which is the focal line of the parabola.
    +Y = beam direction, X = across the trough.
Every feature is a vertical prism, so nothing needs supports.
The aluminium tape goes on the smooth convex BACK, so the parabola describes the outer surface.
Where the numbers come from: docs/DESIGN.md
"""
from pathlib import Path

import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

# --- reflector ---------------------------------------------------------------------------------------
FOCUS = 16.0          # focal length
WALL = 0.84           # two 0.42 lines; use a multiple of your slicer's line width
HEIGHT = 46.0         # along the antenna, ends just above the hinge
WIDTH_ALLROUND = 50.0
WIDTH_LONGRANGE = 70.0
ROT_LONGRANGE = 27.0  # deg; turns the beam from the paddle normal back to straight ahead

# --- antenna paddle (calipers, one pair of goggles) ----------------------------------------------------
PADDLE_W = 14.35      # 14.25 near the tip, 14.45 near the hinge
PADDLE_T = 5.1        # flat part
NUB_W, NUB_D = 10.6, 1.75   # groove for the rubber nub on the back of the paddle

# --- sleeve --------------------------------------------------------------------------------------------
SLEEVE_W = 14.05      # inside width. Found with printed test rings; tune this one first for your printer
FOAM_GAP = 1.2        # room for 2 mm foam tape between paddle and front wall
FOAM_W = 9.8          # between the two guide ribs, for 9 mm wide tape
SLEEVE_L = 24.0       # length on the paddle; it gets thicker ~28 below the tip
STOP = 1.2            # height of the two ribs the antenna tip rests on
WEB_H = 10.0          # webs between sleeve and reflector, on the bed side so nothing has to be bridged
MARK = 0.4            # raised L / R letters


def block(w, y0, y1, z0, z1, x=0.0):
    """Box centred on x, from y0 to y1 and z0 to z1."""
    return cq.Workplane("XY").box(w, y1 - y0, z1 - z0, centered=(True, False, False)).translate((x, y0, z0))


def prism(points, z1):
    return cq.Workplane("XY").polyline([tuple(map(float, p)) for p in points]).close().extrude(z1)


def bar(p, q, t):
    """Corner points of a straight bar of thickness t from p to q."""
    p, q = np.array(p, float), np.array(q, float)
    n = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p) * t / 2
    return [p + n, q + n, q - n, p - n]


def parabola(x):
    return x ** 2 / (4 * FOCUS) - FOCUS


def shell(width):
    """Constant-wall parabolic trough."""
    x = np.linspace(-width / 2, width / 2, 61)
    outer = np.c_[x, parabola(x)]
    n = np.c_[-x / (2 * FOCUS), np.ones_like(x)]
    inner = outer + n / np.linalg.norm(n, axis=1)[:, None] * WALL
    return (cq.Workplane("XY").moveTo(*outer[0])
            .spline([tuple(p) for p in outer[1:]], includeCurrent=True).lineTo(*inner[-1])
            .spline([tuple(p) for p in inner[::-1][1:]], includeCurrent=True).close().extrude(HEIGHT))


def tape_length(width):
    """Developed width of the back = length of the aluminium tape."""
    x = np.linspace(-width / 2, width / 2, 2001)
    return float(np.hypot(np.diff(x), np.diff(parabola(x))).sum())


def letter(txt):
    """Raised L or R, drawn from plain shapes so the result does not depend on installed fonts.
    Local axes: u = right, v = up, seen from the front with the part in use (v = -Z)."""
    y = PADDLE_T / 2 + FOAM_GAP + WALL
    plane = cq.Plane(origin=(0, y - 0.2, (STOP + SLEEVE_L) / 2), xDir=(1, 0, 0), normal=(0, 1, 0))
    t, d = 1.2, MARK + 0.2
    poly = lambda pts: cq.Workplane(plane).polyline([tuple(map(float, p)) for p in pts]).close().extrude(d)
    rect = lambda u0, v0, u1, v1: poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    s = rect(-2, -3, -2 + t, 3)
    if txt == "L":
        return s.union(rect(-2, -3, 2, -3 + t))
    if txt == "R":
        disc = lambda r: cq.Workplane(plane).center(0.2, 1.2).circle(r).extrude(d)
        bowl = (rect(-2, -0.6, 0.2, 3).cut(rect(-2, -0.6 + t, 0.2, 3 - t))
                .union(disc(1.8).cut(disc(1.8 - t)).intersect(rect(0.2, -0.6, 2.2, 3))))
        return s.union(bowl).union(poly([(-0.4, -0.3), (1.0, -0.3), (2.2, -3), (0.8, -3)]))
    raise ValueError(txt)


def sleeve(mark=None):
    """Closed sleeve. The paddle back sits on two hard ledges, foam tape presses on the front.
    Returns the solid and the y of its back face."""
    top = STOP + SLEEVE_L
    ledge, front = -PADDLE_T / 2, PADDLE_T / 2 + FOAM_GAP
    back = ledge - NUB_D - WALL
    s = block(SLEEVE_W + 2 * WALL, back, front + WALL, 0, top).edges("|Z").fillet(0.8)
    s = s.cut(block(SLEEVE_W, ledge, front, -1, top + 1)).cut(block(NUB_W, ledge - NUB_D, ledge + 1, -1, top + 1))
    for sx in (-1, 1):
        s = s.union(block(WALL, front - FOAM_GAP + 0.4, front + 0.3, 0, top, x=sx * (FOAM_W + WALL) / 2))  # foam guides
        s = s.union(block(WALL, back + 0.3, front + 0.3, 0, STOP, x=sx * 4.0))                             # tip stops
    s = s.cut(cq.Workplane("XY", origin=(0, 0, top - 0.6)).rect(SLEEVE_W, PADDLE_T)                        # lead-in
              .workplane(offset=0.6).rect(SLEEVE_W + 0.8, PADDLE_T + 1.0).loft())
    return (s.union(letter(mark)) if mark else s), back


def reflector(width, rot=0.0, mark=None):
    """rot: sleeve turned against the beam, deg, counter-clockwise seen from +Z."""
    clip, back = sleeve(mark)
    s = shell(width).union(clip.rotate((0, 0, 0), (0, 0, 1), rot))
    a = np.radians(rot)
    turn = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    for sx in (-1, 1):                                   # two splayed webs: stiff against twisting
        p = turn @ np.array([sx * 6.0, back + WALL / 2])
        x = p[0] + sx * 1.5
        s = s.union(prism(bar(p, (x, parabola(x) + WALL / 2), WALL), WEB_H))
    v = s.val()
    assert v.isValid() and len(s.solids().vals()) == 1, "invalid or disconnected solid"
    return s


def fit_ring(inside_width, notches):
    """3 mm slice of the sleeve: prints in minutes, for finding SLEEVE_W on your printer.
    Notches on the outside of the front wall tell the rings apart."""
    global SLEEVE_W
    keep, SLEEVE_W = SLEEVE_W, inside_width
    try:
        s = sleeve()[0].intersect(block(60, -30, 30, 8, 11)).translate((0, 0, -8))
    finally:
        SLEEVE_W = keep
    front = PADDLE_T / 2 + FOAM_GAP + WALL
    for i in range(notches):
        s = s.cut(block(1.0, front - 0.4, front + 1, -1, 4, x=2.5 * (i - (notches - 1) / 2)))
    return s


RINGS = (13.95, 14.05, 14.15, 14.25)     # inside widths; 1, 2, 3, 4 notches


def fit_ring_plate():
    """All rings side by side in one file: print this before any reflector."""
    s = cq.Workplane("XY")
    for i, w in enumerate(RINGS):
        s = s.add(fit_ring(w, i + 1).translate((22 * (i % 2) - 11, 16 * (i // 2) - 8, 0)))
    return s.combine()


# L / R = wearer's left / right. The Allround part is symmetric: print it twice.
PARTS = {
    "allround": lambda: reflector(WIDTH_ALLROUND),
    "longrange_L": lambda: reflector(WIDTH_LONGRANGE, -ROT_LONGRANGE, "L"),
    "longrange_R": lambda: reflector(WIDTH_LONGRANGE, ROT_LONGRANGE, "R"),
    "fit_rings_all": fit_ring_plate,
    **{f"fit_ring_{w}": lambda w=w, n=n: fit_ring(w, n) for n, w in enumerate(RINGS, 1)},
}


def main():
    for d in ("stl", "step"):
        (ROOT / d).mkdir(exist_ok=True)
    for name, make in PARTS.items():
        s = make()
        cq.exporters.export(s, str(ROOT / "stl" / f"{name}.stl"), tolerance=0.01, angularTolerance=0.1)
        if not name.startswith("fit_ring"):
            cq.exporters.export(s, str(ROOT / "step" / f"{name}.step"))
        b = s.val().BoundingBox()
        print(f"{name:15s} {b.xlen:5.1f} x {b.ylen:4.1f} x {b.zlen:4.1f} mm   {s.val().Volume() / 1000 * 1.27:.1f} g PETG solid")
    for name, w in (("allround", WIDTH_ALLROUND), ("longrange", WIDTH_LONGRANGE)):
        print(f"aluminium tape {name}: {tape_length(w):.0f} x {HEIGHT:.0f} mm")


if __name__ == "__main__":
    main()
