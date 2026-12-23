# Working on this project

For people and for coding assistants. Read [docs/DESIGN.md](docs/DESIGN.md) first, it explains why the numbers are what they are.

## Setup

Python 3.10 or newer:

```
python -m venv .venv
.venv/bin/pip install -r requirements.txt        # Windows: .venv\Scripts\pip
```

Activate the environment, then run from anywhere:

| Command | Writes |
|---|---|
| `python cad/reflector.py` | `stl/`, `step/`; prints size, weight and tape dimensions |
| `python sim/gain.py` | `sim/gain.csv`; prints the gain table |
| `python tools/render.py` | `docs/images/`; needs the two above |

## Changing the parts

All dimensions are constants at the top of `cad/reflector.py`.

| You want | Change |
|---|---|
| looser or tighter sideways | `SLEEVE_W` (print `stl/fit_rings_all.stl` first; widths in `RINGS`) |
| more or less foam pressure, other tape | `FOAM_GAP`, `FOAM_W` |
| other wall thickness | `WALL`, a multiple of your line width |
| other beam width | `WIDTH_ALLROUND`, `WIDTH_LONGRANGE` |
| another antenna | `PADDLE_*`, `NUB_*`, `SLEEVE_L`, `HEIGHT` |

Rules that keep it working:

- The antenna stays on the focal line (the Z axis). `WIDTH`, `HEIGHT` and `FOCUS` affect the gain: make the same change in `sim/gain.py`, which
  does not read the CAD file.
- Z = 0 is the print bed and the antenna tip. Everything is a vertical prism, so no supports. Please keep it that way.
- Regenerate `stl/`, `step/`, `sim/gain.csv` and the pictures together with the code, and add a line to [CHANGELOG.md](CHANGELOG.md).
- **Anything calculated must be labelled as theory** in text, tables and pictures until somebody has measured it. Measured values get
  date, setup and conditions.

## Open questions, most important first

1. Is there a measurable gain, and in which directions?
2. Where is the antenna element inside the paddle?
3. Do the hinges hold 4–6 g each in wind and while flying?
4. Does the sleeve fit other pairs of goggles and other printers?

## Test procedure

Bare goggles against goggles with reflectors: same spot, same head position, quad on the ground and disarmed, on its lowest video power, far
enough away that the picture is slightly noisy. Leave video transmitter and channel unchanged and let the VTX warm up. Record
the goggles screen or RSSI if available. Alternate A-B-A-B at least five times, because multipath can change the signal by more
than the expected gain when you move a few centimetres. Repeat at 0°, 30°, 60°, 90° and 180° to the quad.

**Report:** goggles firmware and mod version, video transmitter with power and antenna, distance, surroundings, printed version, tape used, results for each
angle. Negative results are just as welcome.
