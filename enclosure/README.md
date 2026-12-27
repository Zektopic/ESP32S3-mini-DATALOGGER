# Datalogger cases

> [!CAUTION]
> **These cases enclose 230 V, which can kill.** A qualified person must check the finished
> unit, board and case together, before it is connected to the mains. The design has only been
> checked on a computer. It has no safety certificate, and nothing has been printed or built.

![ESP32-S3 case, closed](../docs/images/case-closed.png)

A base and a lid, held by six screws from below, and a small cover over the headers. Outside
size 151.2 x 107.2 x 33.3 mm, without the cable gland and the 2.4 mm header cover. All three
boards have the same outline, so the base and the cover are the same. Only the name on the lid differs.

| Part | Print | CAD |
| :-- | :-- | :-- |
| Base, all boards | [`base.stl`](print/base.stl) | [`base.step`](step/base.step) |
| Header cover, all boards | [`cover.stl`](print/cover.stl) | [`cover.step`](step/cover.step) |
| Lid, ESP32 | [`lid-esp32.stl`](print/lid-esp32.stl) | [`lid-esp32.step`](step/lid-esp32.step) |
| Lid, ESP32-S3 | [`lid-esp32-s3.stl`](print/lid-esp32-s3.stl) | [`lid-esp32-s3.step`](step/lid-esp32-s3.step) |
| Lid, ESP32-S3-MINI | [`lid-esp32-s3-mini.stl`](print/lid-esp32-s3-mini.stl) | [`lid-esp32-s3-mini.step`](step/lid-esp32-s3-mini.step) |

![Case, taken apart](../docs/images/case-open.png)

## How it works

- **230 V end:** the cable enters through a plastic gland into a wiring space of its own. A wall
  in the base and one in the lid follow the isolation gap of the board. This end has no
  openings, and the lid only comes off with a screwdriver.
- **Edges:** four RJ45 jacks in front, 5 V DC jack at the back, microSD on the right with a
  finger notch, because the card ends inside the wall.
- **Lid:** RESET and BOOT are springy tongues that you press. The power light shows between
  them. The 3-pin plugs of RS-485 1 to 3 and CAN 2 go in through their own windows.
- **Header cover:** one screw. Take it off to reach the GPIO, programming and sensor headers.
  A notch lets a flat cable out.

![Lid from above](../docs/images/case-lid.png)

## Parts to buy, per case

| Qty | Part |
| :-: | :-- |
| 6 | M3 x 16 countersunk screw |
| 1 | M3 x 8 countersunk screw, for the header cover |
| 7 | M3 brass heat-set insert for a 4.0 mm hole, 6 mm long at most |
| 1 | PG9 cable gland with nut, **plastic, not metal**, for cables of 4 to 8 mm |
| 1 | two-core mains cable, double insulated, round, with a moulded plug |

## Printing

- **Material:** a filament whose data sheet gives UL 94 V-0 at 3 mm or thinner, for example a
  flame-retardant ABS, PC or PETG. Don't use PLA or ordinary PETG for a case that takes 230 V.
- The STL files already lie the right way: base on its floor, lid and cover on their top face.
  No supports. The biggest part needs a bed of 160 x 115 mm.
- 0.2 mm layers, 0.4 mm nozzle, 6 walls, 100 % infill. The walls are insulation, so throw away a
  part with holes, splits or loose layers.
- **Print the base first.** Try the board, the jacks and the gland in it before you print a lid.

## Assembly

1. Press the inserts in with a soldering iron, flush or just below: six in the lid posts, and one
   from above beside the header opening.
2. Fit the gland in the end wall, nut on the inside. Lay the board in the base.
3. Feed the cable in, tighten the gland on the outer sheath, and pull hard. It must not move.
4. Fit ferrules and connect both cores. Tie the cores together close to the terminal, so that one
   that comes loose can't travel.
5. Lower the lid straight down. It needs no force. Fit the six screws from below.
6. Hook the cover in on the right, lower it, and fit its screw.

**Pull the mains plug before you open the case, or the header cover.** Never connect a
programmer while the unit runs from the mains.

![Board in the base](../docs/images/case-base.png)

## What was checked

On the computer, for each of the three boards, with `source/check.py`:

- No part of the case touches the board's STEP model, and nothing blocks a connector.
- A stiff 0.8 mm wire pushed in from any side, in a 0.25 mm grid and with the header cover off,
  can't reach the 230 V side.
- 8 mm or more from every live part to each screw, and to the outside along the joint.
- The nearest screw hole is 15 mm from the antenna, measured to its centre. The metal insert in it comes to about 13 mm.

## FreeCAD

| Board | Project |
| :-- | :-- |
| ESP32 | [`freecad/datalogger-case-esp32.FCStd`](freecad/datalogger-case-esp32.FCStd) |
| ESP32-S3 | [`freecad/datalogger-case-esp32-s3.FCStd`](freecad/datalogger-case-esp32-s3.FCStd) |
| ESP32-S3-MINI | [`freecad/datalogger-case-esp32-s3-mini.FCStd`](freecad/datalogger-case-esp32-s3-mini.FCStd) |

The case and the board are separate, coloured parts in it. They are plain solids without a history of steps, so you can measure, cut and add to them, but not change a number and rebuild. For that, use the script.

Checked in FreeCAD 1.1.3, apart from the script's own checks: every part is one closed solid, no part of the case touches the board, the screw holes line up, and full-size RJ45, DC and 3-pin plugs, the card and the cable gland all fit. FreeCAD and CadQuery use the same geometry engine, so this does not replace a test print. Nothing has been printed yet. With the gland fitted and the header cover off, a 0.8 mm wire pushed in from outside gets no closer than about 7 mm to a 230 V part.

![ESP32 case in FreeCAD](../docs/images/case-freecad-esp32.png)

![ESP32-S3 case in FreeCAD](../docs/images/case-freecad-esp32-s3.png)

![ESP32-S3-MINI case in FreeCAD](../docs/images/case-freecad-esp32-s3-mini.png)

## What was not checked

- **Real connectors.** The sizes of the RJ45 jacks, DC jack and mains terminal are estimates. The
  openings for the jacks have 1.2 to 2 mm of extra room. Hold the real parts against the board and
  the printed base. The openings take RJ45 jacks up to 14.4 mm high.
- **Heat.** The case has no vents, to keep the 230 V end closed. Measure the temperature inside at
  full load. The inrush limiter TH501 is 5 mm from the nearest wall.
- **Strength:** drop, pull and heat tests, and how printed plastic burns compared with moulded.
- **The board itself:** its spacing, fuse and the isolation of the power module.
- **Standards.** 3 mm walls and 8 mm distances are aims picked for this design, not proof that it
  meets one. Local rules may ask for more.

If these can't be shown, leave the 230 V parts off the board and run it from the 5 V jack with an
approved adapter, or use a bought, certified enclosure.

## Changing the design

The sizes of each board are in `source/boards/`, the shape is in `source/case.py`.

```sh
python3 -m pip install cadquery trimesh manifold3d pyvista scipy shapely networkx rtree pillow
source/all.sh       # makes, checks and pictures all three cases into source/out/
```

The pictures also need `xvfb` and Mesa's OpenGL.
