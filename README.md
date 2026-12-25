# goggles3-windsurfer

![Long Range prototype on the DJI Goggles 3](docs/images/header.jpg)

Clip-on, 3D-printed parabolic reflectors for the two fold-up antennas of the **DJI Goggles 3**, meant for analog 5.8 GHz
video. The idea is the old Wi-Fi "windsurfer": a curved piece of foil behind an antenna that sends more of the signal
where you need it. No soldering, nothing to open, pull it off and the goggles are stock again.

**About this repo:** this is a hobby project to experiment with, not a finished product. The repository (CAD scripts, calculation,
pictures and documentation) was created by Claude Opus 5.6. Everything needed to continue is included: parametric scripts, dimensions,
the reasoning behind them and the open questions. Fork it, change it, or point your own coding agent at
[CONTRIBUTING.md](CONTRIBUTING.md) and [docs/DESIGN.md](docs/DESIGN.md) and carry on from there.

> [!IMPORTANT]
> **The printed part alone does nothing.** Plastic is practically transparent at 5.8 GHz. The reflector is the **aluminium tape** you stick on
> the curved part, the print only holds it in shape.

> [!NOTE]
> **Theory only.** All dB values, plots and tables are calculated for an ideal antenna. There has been no range or signal test yet.
> Allround and Long Range prototypes have been printed and fitted to one pair of goggles.

![The three parts](docs/images/parts.png)

## The two versions

| | Allround | Long Range |
|---|---|---|
| Width | 50 mm | 70 mm |
| Direction | each side about 20° outwards, as the antennas sit | sleeve turned by 27°, both straight ahead |
| Parts | the same part twice | **L** and **R**, marked on the sleeve (wearer's side) |
| Better than the bare antenna, in theory | up to about ±75° | up to about ±45° |

**Theoretical gain in dB relative to the bare antenna. Calculated, not measured:**

| Theory only | front | ±15° | ±30° | ±45° | ±60° | ±90° | back |
|---|---|---|---|---|---|---|---|
| Allround | +5.8 | +6.8 | +6.7 | +5.4 | +3.2 | −2.9 | −12.1 |
| Long Range | +8.1 | +7.3 | +4.5 | +0.4 | −3.8 | −9.1 | −17.0 |
| Long Range, L and R swapped by mistake | −0.8 | +2.9 | +6.4 | +8.0 | +7.5 | +1.0 | −10.5 |

![Calculated gain, theory only](docs/images/gain_theory.png)

The gain in front is paid for at the back: with either set you have to face the quad. How the numbers were made, and why
reality should be worse, is in [docs/DESIGN.md](docs/DESIGN.md).

## Check the fit first

> [!IMPORTANT]
> **Print the fit rings before you print a reflector.** The sleeve was fitted to one pair of goggles on one printer. A few tenths of a
> millimetre decide between rattling and jamming, and every printer is a little different.

[`stl/fit_rings_all.stl`](stl/fit_rings_all.stl) has four 3 mm high rings on one plate and prints in a few minutes. Use the same filament and
settings as for the reflector.

![Fit rings with notches](docs/images/fit_rings.png)

1. Slide each ring onto the bare antenna from the tip, notches to the front, to about 10 and 24 mm below the tip. Never force it.
2. The right one slides without force and has no side play. It will still wobble front to back, that is where the foam goes later.
3. **2 notches (14.05 mm):** use the STLs as they are. **Any other ring:** set `SLEEVE_W` in `cad/reflector.py` to its width and run the
   script, see [CONTRIBUTING.md](CONTRIBUTING.md). If none fits, add widths to `RINGS`.

## Print and assemble

1. Find your ring and set the width (see above).
2. Print the reflector **as oriented in the STL** (short webs on the bed): PETG, 0.2 mm layers, 2 walls, 3 mm outer brim, no
   supports. One Allround is about 4 g and 30 minutes.
3. Stick a 20 mm strip of foam tape (9 mm wide, 2 mm thick) inside the front wall, between the two small ribs, about 2 mm
   from the opening.
4. Hold the antenna near its hinge and slide the sleeve on until the tip touches the stops. Too tight: shorten the foam.
5. **Required:** when it fits, cover the curved part with aluminium tape. It must be real metal foil, not silver-coloured plastic. Both sides work:
   - **Back (cleanest):** one piece on the smooth outside, 55 × 46 mm (Allround) or 82 × 46 mm (Long Range).
   - **Inside, facing the antenna** (as in the photo above): three pieces, because the webs are in the way. Do not leave out the strip behind the
     sleeve. Gaps of a few millimetres at the webs do not matter in the calculation.
   - Keep the tape off the sleeve itself, it would shield the antenna.
6. To remove it, pull on the sleeve, not on the reflector.

## Good to know

- **Receive-only use.** With a digital DJI system the goggles also transmit through their antennas. A reflector then raises the radiated
  power in one direction (EIRP), which may break the limits where you live. Take it off for digital.
- Analog reception on these goggles needs a third-party, closed-source mod
  ([overview by Oscar Liang](https://oscarliang.com/dji-goggles-3-visor-analog-review/)). It is not part of this project.
- Don't rely on this for safety. Test close by, keep a visual observer and a working failsafe.

## Help wanted

The most useful contribution is a **measurement**, also a disappointing one. A simple test procedure, the open questions and the setup
for changing the parts are in [CONTRIBUTING.md](CONTRIBUTING.md).

```
cad/reflector.py    parametric model (CadQuery), writes stl/ and step/
sim/gain.py         gain calculation, writes sim/gain.csv
tools/render.py     draws docs/images/
docs/DESIGN.md      reasoning, formulas, dimensions, limits of the model
```

## Credits

- The reflector idea is not new: Michael Erskine's [Windsurfer template](https://freeantennas.com/projects/template/index.html)
  and [Ez-12 template](https://freeantennas.com/projects/template2/index.html). No files from there are used.

Not affiliated with or endorsed by DJI. "DJI" and "Goggles 3" are used only to say what the parts fit.

## License

[MIT](LICENSE) for everything in this repository: code, 3D models, pictures and documentation.
