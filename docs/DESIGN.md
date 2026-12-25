# Design notes

> **Theory only.** Every gain value on this page is calculated. Nothing has been measured or flown yet.

## 1. Principle

An upright antenna radiates and receives equally in all horizontal directions. Put it on the focal line of a parabolic trough and
waves from the front are all reflected onto it, with equal path lengths, so they add up. The antenna itself is not changed,
energy is only collected from one side at the expense of the other.

![Principle and sleeve cross-section](images/principle.png)

The metal is aluminium tape on the back. At 5.8 GHz the skin depth in aluminium is about 1.1 µm, so any normal foil is thick enough.
The thin PETG in front of it is close to transparent at this frequency.

Tape on the inside works as well: it moves the reflecting surface only 0.84 mm towards the antenna, which changes the calculated gain by about
0.1 dB. A bare vertical strip in the middle matters more (Long Range, theory only):

| Bare strip in the middle | none | 6 mm | 12 mm | 18 mm | 24 mm |
|---|---|---|---|---|---|
| Gain in front, dB | +8.1 | +8.1 | +8.0 | +7.6 | +6.9 |
| Towards the back, dB | −17 | −19 | −14 | −6 | −1 |

## 2. Choosing the numbers

Wavelength at 5.8 GHz: λ = 299.8 / 5.8 = **51.7 mm**.

| Choice | Value | Why |
|---|---|---|
| Curve | y = x²/4F − F | parabola with the antenna at the origin |
| Focal length F | 16 mm (0.31 λ) | calculated gain is nearly flat from 13 to 20 mm; 16 keeps the feed impedance close to real |
| Width | 50 / 70 mm (about 1 / 1.35 λ) | wider = more gain, narrower beam. Allround has to work while you turn your head |
| Height | 46 mm | ends just above the hinge. Shortening it from 50 cost 0.1–0.2 dB in the model |
| Long Range sleeve | turned 27° | the antennas face 20° (left) and 23° (right) outwards; this brings the beams back to the front |

A parabola is ray optics, and a reflector of about one wavelength is too small for ray optics to be accurate. That is why the
gain was calculated with a field solver instead of the usual aperture formula.

## 3. Gain calculation

[`sim/gain.py`](../sim/gain.py) is a small [method of moments](https://en.wikipedia.org/wiki/Method_of_moments_(electromagnetics))
solver with piecewise-sinusoidal functions on thin wires, the approach described by
[J. H. Richmond (NASA, 1974)](https://ntrs.nasa.gov/citations/19740013743). The antenna is an ideal half-wave dipole, the foil is a grid of
vertical wires 3 mm apart. For each angle the better of the two antennas counts, as a diversity receiver would pick it.

Two checks run every time: the dipole alone must give about 2.15 dBi (it gives 2.13, at 75 Ω), and radiated power must equal fed power
within 2 %. They show that the solver is consistent. They do **not** show that the model matches the goggles.

![Calculated gain, theory only](images/gain_theory.png)

### Why reality should be worse

| Not in the model | Expected effect |
|---|---|
| The real antenna element: shape, and position inside the paddle, are unknown | less gain. 10 mm off along the paddle costs about 0.6 dB in the model |
| The element's own pattern may not be round | gain can be higher or lower per direction |
| Paddles lean about 31° outwards; quad and goggles polarisation differ | loss, depends on attitude |
| Housing, head, battery, headband | shadowing and reflections |
| Detuning of the antenna by nearby metal | loss, size unknown |
| Beam in elevation | only the horizontal plane is plotted. The calculated elevation beam is about ±28° |
| Multipath | can hide or exaggerate any gain |

A rough guess, not a result: 4–6 dB at best. In free space a gain of G dB multiplies the range by 10^(G/20):

| Theory only | +3 dB | +4 dB | +6 dB | +8 dB |
|---|---|---|---|---|
| Free-space range | × 1.4 | × 1.6 | × 2.0 | × 2.5 |

Real flights with ground, trees and interference gain less than that.

### Swapping L and R

The sleeve is symmetric, so the wrong Long Range part slides on just as well. The beams then point about 47° left and 51° right and nothing is
gained in front. They also point 22–28° lower, which is not in the plot. Hence the raised L / R on the sleeves.

![Calculated gain when swapped, theory only](images/gain_theory_swapped.png)

### Other antennas

Analog mode uses the fold-up antennas. The goggles have further antennas inside the housing; the reflectors do not affect their gain, apart
from some shadowing to the sides.

## 4. Fit

Caliper values from **one** pair of goggles, in mm. Positions count from the antenna tip.

| Fold-up antenna | Value |
|---|---|
| Width, 10 below the tip | 14.2–14.3 |
| Width, 35 below the tip | 14.35–14.45 |
| Thickness, flat part | 5.0–5.2 |
| Thickness over the rubber nub on the back | about 6.5 |
| Thickness, 35 below the tip | about 8.5 |
| Tip to centre of the hinge pin | 47–48 |
| Rubber nub, estimated from photos | about 9–18.5 below the tip, 9 wide |
| Start of the thicker part, estimated from a photo | about 28 below the tip |

What test prints taught:

- A hard fit rattles. Sleeves 14.75 mm wide were all loose. Now one strip of foam presses the antenna onto two hard ledges.
- 14.05 mm in CAD was the right width for a 14.2–14.4 mm antenna, because thin PETG openings came out wide on that printer.
  Yours will differ, hence the fit rings.
- An early version had a snap ridge behind the rubber nub. It was removed: it would rub over the glued-in nub each time.
- The webs are 10 mm high and start on the bed. At the other end they would need a bridge or supports.

By a check against a 3D scan, the parts stay at least 3.7 mm clear of the goggles. That scan is third-party work without a clear license,
so it is neither included nor shown.
