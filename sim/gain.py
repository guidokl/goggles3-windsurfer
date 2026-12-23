"""Theoretical gain over azimuth -> sim/gain.csv.  THEORY ONLY: nothing here has been checked by a measurement.

    python sim/gain.py                 (about 10 s)

Method of moments with vertical currents only (piecewise-sinusoidal basis and testing functions, thin wires):
an ideal half-wave dipole on the focal line, the foil as a dense grid of vertical wires at 3 mm pitch.
NOT modelled: the real antenna element, its tilt, goggles housing, head, plastic, losses, multipath.
Self checks: dipole alone about 2.1 dBi, radiated power = fed power within 2 %.
"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LAM = 299.792 / 5.8                # wavelength in mm at 5.8 GHz
K = 2 * np.pi / LAM
ETA = 376.73
SEG = 4.0                          # segment length along the wires; heights are rounded to a multiple of this
AZ = np.arange(-180, 181, 2)       # 0 = straight ahead, + = wearer's right
_x, _w = np.polynomial.legendre.leggauss(8)

# trough width, beam azimuth of the left and the right antenna.
# The paddles face about 20 / 23 deg outwards (from a 3D scan); Long Range turns that back by 27 deg.
SETS = {
    "allround": (50, -20, 23),
    "longrange": (70, 5, 1),
    "longrange_swapped": (70, -47, 51),     # L and R mounted on the wrong side
}


def _ez(rho, z):
    """Axial field of a sinusoidal current element."""
    g = lambda r: np.exp(-1j * K * r) / r
    return -1j * ETA / (4 * np.pi * np.sin(K * SEG)) * (
        g(np.hypot(rho, z - SEG)) + g(np.hypot(rho, z + SEG)) - 2 * np.cos(K * SEG) * g(np.hypot(rho, z)))


def _mutual(rho, dz):
    out = 0
    for s in (-1, 1):
        t, w = s * (_x + 1) * SEG / 2, _w * SEG / 2
        out = out - np.tensordot(_ez(rho[..., None], dz[..., None] + t),
                                 w * np.sin(K * (SEG - abs(t))) / np.sin(K * SEG), 1)
    return out


def pattern(width=None, height=46.0, focus=16.0, az=AZ):
    """Gain in dBi over azimuth (0 = beam axis) and feed impedance. width=None: dipole without reflector."""
    X, Y, Z, A = np.zeros(5), np.zeros(5), (np.arange(5) - 2) * SEG, np.full(5, 0.7)
    if width:
        x = np.linspace(-width / 2, width / 2, 4001)
        y = x ** 2 / (4 * focus) - focus
        s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
        n = int(round(s[-1] / 3)) + 1
        e = np.linspace(0, s[-1], n)
        m = int(round(height / SEG)) - 1
        gx, gz = np.meshgrid(np.interp(e, s, x), (np.arange(m) - (m - 1) / 2) * SEG)
        gy, _ = np.meshgrid(np.interp(e, s, y), gz[:, 0])
        X, Y, Z = np.r_[X, gx.ravel()], np.r_[Y, gy.ravel()], np.r_[Z, gz.ravel()]
        A = np.r_[A, np.full(gx.size, s[-1] / (n - 1) / 2 / np.pi)]
    R = np.hypot(X[:, None] - X, Y[:, None] - Y)
    M = _mutual(np.where(R < 1e-6, A[None, :], R), Z[:, None] - Z)
    V = np.zeros(len(X), complex)
    V[2] = 1
    I = np.linalg.solve((M + M.T) / 2, V)

    def intensity(T, P):
        c = np.cos(T)
        el = (np.cos(K * SEG * c) - np.cos(K * SEG)) / (np.sin(K * SEG) * np.sin(T))
        ph = np.exp(1j * K * (np.multiply.outer(np.sin(T) * np.sin(P), X)
                              + np.multiply.outer(np.sin(T) * np.cos(P), Y) + np.multiply.outer(c, Z)))
        return ETA / (8 * np.pi ** 2) * abs(el * (ph @ I)) ** 2

    T, P = np.meshgrid(np.radians(np.arange(1.5, 180, 3)), np.radians(np.arange(0, 360, 3)), indexing="ij")
    radiated = (intensity(T, P) * np.sin(T)).sum() * np.radians(3) ** 2
    balance = radiated / (I[2].real / 2)
    assert abs(balance - 1) < 0.02, f"power balance {balance}"
    return 10 * np.log10(4 * np.pi * intensity(np.full(len(az), np.pi / 2), np.radians(az)) / radiated), 1 / I[2]


def main():
    dipole, z = pattern()
    assert abs(dipole.mean() - 2.15) < 0.1, "dipole check failed"
    print(f"dipole alone: {dipole.mean():.2f} dBi, feed {z.real:.0f}{z.imag:+.0f}j ohm")
    cols = {"azimuth_deg": AZ}
    for name, (width, left, right) in SETS.items():
        g, z = pattern(width)
        g = g - dipole.mean()                                  # dB relative to the bare antenna
        shift = lambda beam: np.interp((AZ - beam + 180) % 360 - 180, AZ, g)
        cols[f"{name}_left"], cols[f"{name}_right"] = shift(left), shift(right)
        cols[name] = best = np.maximum(shift(left), shift(right))   # receiver picks the better antenna
        sym = lambda a: (np.interp(a, AZ, best) + np.interp(-a, AZ, best)) / 2
        print(f"{name:18s}", "  ".join(f"{a}: {sym(a):+.1f}" for a in (0, 15, 30, 45, 60, 90, 180)))
    np.savetxt(HERE / "gain.csv", np.c_[tuple(cols.values())], delimiter=",", fmt="%.4f", comments="# ",
               header="THEORY ONLY, never measured. Gain in dB relative to the bare antenna, 5.8 GHz\n" + ",".join(cols))


if __name__ == "__main__":
    main()
