"""Renders the pictures in docs/images from the STLs and sim/gain.csv.

    python cad/reflector.py && python sim/gain.py && python tools/render.py

The goggles themselves are not shown: the only 3D scan we had is third-party work without a clear license.
The grey antenna is a plain stand-in built from the caliper values in cad/reflector.py.
"""
import sys
from pathlib import Path

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))
import reflector as R  # noqa: E402

IMG = ROOT / "docs" / "images"
INK, INK2, GRID, WARN = "#191919", "#666666", "#dddddd", "#b3261e"
BLUE, ORANGE, PURPLE, GREY, FOAM = "#257de0", "#f47230", "#8a4fd0", "#7d858d", "#e8b93c"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK})


def paddle(rot=0.0):
    s = (cq.Workplane("XY").box(R.PADDLE_W, R.PADDLE_T, 47.5, centered=(True, True, False))
         .edges("|Z").fillet(1.8).translate((0, 0, R.STOP)))
    return s.rotate((0, 0, 0), (0, 0, 1), rot)


def poly(shape):
    v, f = shape.val().tessellate(0.02, 0.1)
    pts, cells = vtk.vtkPoints(), vtk.vtkCellArray()
    for p in v:
        pts.InsertNextPoint(p.x, p.y, p.z)
    for t in f:
        cells.InsertNextCell(3, t)
    d = vtk.vtkPolyData()
    d.SetPoints(pts)
    d.SetPolys(cells)
    n = vtk.vtkPolyDataNormals()
    n.SetInputData(d)
    n.SplittingOn()
    n.SetFeatureAngle(25)
    n.Update()
    return n.GetOutput()


def view(items, direction, size=(1100, 800), zoom=1.25, up=(0, 0, -1)):
    """items: [(cadquery solid, colour)]; direction: from the part to the camera. Up is -Z, as in use."""
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    for shape, col in items:
        m = vtk.vtkPolyDataMapper()
        m.SetInputData(poly(shape))
        a = vtk.vtkActor()
        a.SetMapper(m)
        a.GetProperty().SetColor(*matplotlib.colors.to_rgb(col))
        a.GetProperty().SetAmbient(0.35)
        a.GetProperty().SetDiffuse(0.7)
        ren.AddActor(a)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(8)
    win.SetSize(*size)
    win.AddRenderer(ren)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(0, 0, 0)
    cam.SetPosition(*direction)
    cam.SetViewUp(*up)
    cam.ParallelProjectionOn()
    ren.ResetCamera()
    cam.Zoom(zoom)
    win.Render()
    g = vtk.vtkWindowToImageFilter()
    g.SetInput(win)
    g.ReadFrontBufferOff()
    g.Update()
    im = g.GetOutput()
    w, h, _ = im.GetDimensions()
    return vtk_to_numpy(im.GetPointData().GetScalars()).reshape(h, w, -1)[::-1, :, :3]


def top_view(left, right, col):
    """Both sides from above, front up. left / right: (part, sleeve turn, beam azimuth, + = wearer's right)."""
    items = []
    for x, (part, turn, beam) in ((62, left), (-62, right)):               # +X = wearer's left
        for shape, c in ((R.PARTS[part](), col), (paddle(turn), GREY)):
            items.append((shape.rotate((0, 0, 0), (0, 0, 1), beam).translate((x, 0, 0)), c))
    return view(items, (0, 0, -100), (1500, 520), 2.1, up=(0, 1, 0))


def banner(fig, y=0.965, size=15):
    fig.text(.5, y, "THEORY ONLY  ·  calculated for an ideal antenna  ·  no range or signal test has been done yet",
             ha="center", va="center", fontsize=size, weight="bold", color="white",
             bbox=dict(fc=WARN, ec="none", boxstyle="round,pad=.55"))


def save(fig, name):
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / name, dpi=100, facecolor="white")
    plt.close(fig)
    print("docs/images/" + name)


def hero():
    fig, ax = plt.subplots(1, 3, figsize=(16, 6.8))
    fig.subplots_adjust(0, .1, 1, .84, .0)
    banner(fig, .955)
    rot = R.ROT_LONGRANGE
    for a, (part, turn, col, title) in zip(ax, (("allround", 0, BLUE, "Allround (same part on both sides)"),
                                                 ("longrange_L", -rot, ORANGE, "Long Range, left"),
                                                 ("longrange_R", rot, ORANGE, "Long Range, right"))):
        a.imshow(view([(R.PARTS[part](), col), (paddle(turn), GREY)], (35, 100, -45), (1000, 900)))
        a.set_title(title, fontsize=17, weight="bold", pad=8)
        a.axis("off")
    fig.text(.5, .055, "Needs aluminium tape on the curved part, back or inside. The plastic alone does not reflect.", ha="center", fontsize=16, weight="bold")
    fig.text(.5, .015, "Seen from the front as worn. Grey: simplified stand-in for the fold-up antenna.", ha="center", fontsize=12, color=INK2)
    save(fig, "parts.png")


def rings():
    fig = plt.figure(figsize=(16, 6))
    ax = fig.add_axes([.22, .1, .56, .84])
    ax.imshow(view([(R.fit_ring_plate(), BLUE)], (0, 45, 100), (1300, 800), 1.3, up=(0, 0, 1)))
    ax.axis("off")
    fig.text(.5, .05, "Notches = inside width:   1 = 13.95    2 = 14.05    3 = 14.15    4 = 14.25 mm", ha="center", fontsize=16, weight="bold")
    save(fig, "fit_rings.png")


def principle():
    fig, (a, b) = plt.subplots(1, 2, figsize=(16, 8), gridspec_kw=dict(width_ratios=(1.25, 1)))
    fig.subplots_adjust(.02, .02, .98, .86, .06)
    banner(fig, .955)
    w = R.WIDTH_ALLROUND
    x = np.linspace(-w / 2, w / 2, 200)
    a.plot(x, R.parabola(x), color=INK, lw=5, solid_capstyle="butt")
    for q in np.linspace(-22, 22, 9):
        if abs(q) > 1:
            a.annotate("", (q, R.parabola(q) + .4), (q, 27), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.5))
            a.annotate("", (0, 0), (q, R.parabola(q) + .4), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.1, alpha=.55))
    a.add_patch(plt.Rectangle((-R.PADDLE_W / 2, -R.PADDLE_T / 2), R.PADDLE_W, R.PADDLE_T, fc="#c9ced3", ec=GREY, lw=1.5, alpha=.75, zorder=3))
    a.plot(0, 0, "o", color=WARN, ms=9, zorder=5)
    a.annotate("antenna = focal line", (0, 0), (9.5, 6.5), fontsize=13, color=WARN, weight="bold", arrowprops=dict(arrowstyle="-", color=WARN),
               bbox=dict(fc="white", ec="none", pad=1.5), zorder=6)
    a.annotate("", (-31, 0), (-31, -R.FOCUS), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.6))
    a.plot([-32, -8], [0, 0], color=INK2, lw=.8, ls=":")
    a.plot([-32, 0], [-R.FOCUS] * 2, color=INK2, lw=.8, ls=":")
    a.text(-32, -R.FOCUS / 2, f"F = {R.FOCUS:.0f} mm", rotation=90, ha="right", va="center", fontsize=13)
    a.text(0, -20.5, "aluminium tape on the back, y = x²/4F − F", ha="center", fontsize=13)
    a.text(0, 28.5, "signal from the quad", ha="center", fontsize=13, color=BLUE, weight="bold")
    a.set(xlim=(-37, 30), ylim=(-24, 32), aspect="equal")
    a.set_title("How it works (top view)", fontsize=17, weight="bold")

    cut = R.sleeve()[0].intersect(R.block(60, -30, 30, 12, 12.01))
    face = cut.faces("<Z").val()
    ring = lambda wire: np.array([(p.x, p.y) for p in wire.positions(np.linspace(0, 1, 800))])
    o = ring(face.outerWire())
    b.fill(*o.T, fc="#bcd6f7", ec=BLUE, lw=1.5)
    for i in face.innerWires():
        b.fill(*ring(i).T, fc="white", ec=BLUE, lw=1.5)
    b.add_patch(matplotlib.patches.FancyBboxPatch((-R.SLEEVE_W / 2 + 1.2, -R.PADDLE_T / 2 + 1.2), R.SLEEVE_W - 2.4, R.PADDLE_T - 2.4,
                                                  boxstyle="round,pad=1.2,rounding_size=1.2", fc="#c9ced3", ec=GREY, lw=1.5))
    b.add_patch(plt.Rectangle((-4.5, R.PADDLE_T / 2), 9, R.FOAM_GAP, fc=FOAM, ec="none"))
    b.add_patch(plt.Rectangle((-4.5, -R.PADDLE_T / 2 - 1.4), 9, 1.4, fc="#555555", ec="none"))
    note = dict(fontsize=13, ha="center")
    line = dict(arrowstyle="-", color=INK2)
    b.text(0, 0, "antenna", va="center", **note)
    b.annotate("foam tape (2 mm, squeezed to 1.2)", (0, R.PADDLE_T / 2 + .6), (0, 7.4), arrowprops=line, **note)
    b.annotate("rubber nub, runs free", (0, -R.PADDLE_T / 2 - .8), (0, -8.4), arrowprops=line, **note)
    b.annotate("hard ledge", (6.3, -3.4), (8.2, -7.0), arrowprops=line, **note)
    b.annotate("hard ledge", (-6.3, -3.4), (-8.2, -7.0), arrowprops=line, **note)
    b.set(xlim=(-12, 12), ylim=(-9.5, 9), aspect="equal")
    b.set_title("Sleeve cross-section: foam in front, no rattle", fontsize=17, weight="bold")
    a.axis("off")
    b.axis("off")
    save(fig, "principle.png")


def gain(name, title, panels):
    lines = (ROOT / "sim" / "gain.csv").read_text().splitlines()
    G = dict(zip(lines[1].lstrip("# ").split(","), np.loadtxt(lines, delimiter=",").T))
    az = G["azimuth_deg"]
    fig = plt.figure(figsize=(16, 13.2))
    banner(fig)
    fig.text(.5, .918, title, ha="center", fontsize=22, weight="bold")
    fig.text(.5, .893, "dB relative to the bare antenna at 5.8 GHz, better one of the two antennas at each angle", ha="center", fontsize=14, color=INK2)
    for k, (key, head, sub, col, left, right) in enumerate(panels):
        x0 = .5 * k
        fig.text(x0 + .25, .852, head, ha="center", fontsize=19, weight="bold", color=col)
        fig.text(x0 + .25, .828, sub, ha="center", fontsize=13, color=INK2)
        ax = fig.add_axes([x0 + .06, .665, .38, .15])
        ax.imshow(top_view(left, right, col))
        ax.axis("off")
        fig.text(x0 + .25, .655, "top view, front is up", ha="center", fontsize=11, color=INK2)
        p = fig.add_axes([x0 + .06, .165, .38, .45], projection="polar")
        p.set_theta_zero_location("N")
        p.set_theta_direction(-1)
        lo, th, d = -15, np.radians(az), G[key]
        p.set_ylim(lo, 10)
        p.set_rorigin(-22)
        p.fill_between(th, lo, np.clip(d, lo, None), color=col, alpha=.14, lw=0)
        for side in ("left", "right"):
            p.plot(th, np.clip(G[f"{key}_{side}"], lo, None), color=col, lw=1.2, ls=(0, (4, 3)), alpha=.8)
        p.plot(th, np.clip(d, lo, None), color=col, lw=3)
        p.plot(np.linspace(0, 2 * np.pi, 361), np.zeros(361), color=INK, lw=1.8)
        p.set_yticks([-10, -5, 0, 5, 10])
        p.set_yticklabels([])
        for r in (-10, -5, 0, 5, 10):
            p.text(np.radians(166), r, f"{r:+d} dB" if r else "0 dB = bare antenna", fontsize=10, ha="center", va="center",
                   color=INK2 if r else INK, weight="normal" if r else "bold", bbox=dict(fc="white", ec="none", pad=1.2, alpha=.9))
        p.set_xticks(np.radians(np.arange(0, 360, 30)))
        p.set_xticklabels(["front", "30°", "60°", "90°\nright", "120°", "150°", "back", "150°", "120°", "90°\nleft", "60°", "30°"], fontsize=12)
        p.grid(color=GRID, lw=.9)
        p.spines[:].set_color(GRID)
        p.text(.5, .5, "THEORY\nONLY", transform=p.transAxes, ha="center", va="center", fontsize=17, weight="bold", color=WARN)
        for i, ang in enumerate((0, 15, 30, 45, 60, 90, 180)):
            v = (np.interp(ang, az, d) + np.interp(-ang, az, d)) / 2
            xx = x0 + .07 + i * .06
            fig.text(xx, .118, {0: "front", 180: "back"}.get(ang, f"±{ang}°"), fontsize=12.5, color=INK2, ha="center")
            fig.text(xx, .09, f"{v:+.1f}".replace("-", "−"), fontsize=17, weight="bold", ha="center")
    fig.text(.5, .035, "Calculated values, dB. Model: ideal dipole on the focal line, no losses, horizontal plane only, no head, housing or antenna tilt.\n"
             "Dashed: each antenna on its own. Values below −15 dB are clipped in the plot. The real gain is expected to be lower.",
             ha="center", va="center", fontsize=12.5, color=INK2)
    save(fig, name)


if __name__ == "__main__":
    r = R.ROT_LONGRANGE
    hero()
    rings()
    principle()
    gain("gain_theory.png", "Calculated gain: Allround and Long Range",
         [("allround", "Allround", "50 mm wide, each side ~20° outwards", BLUE, ("allround", 0, -20), ("allround", 0, 23)),
          ("longrange", "Long Range", "70 mm wide, both straight ahead", ORANGE, ("longrange_L", -r, 5), ("longrange_R", r, 1))])
    gain("gain_theory_swapped.png", "Calculated gain: Long Range, correct and swapped",
         [("longrange", "Correct: L left, R right", "both beams straight ahead", ORANGE, ("longrange_L", -r, 5), ("longrange_R", r, 1)),
          ("longrange_swapped", "Wrong: L and R swapped", "beams ~47° left and ~51° right, nothing gained in front", PURPLE,
           ("longrange_R", r, -47), ("longrange_L", -r, 51))])
