# Datalogger boards v2.0, mechanical data

Status: **FINAL** for all three boards (ESP32, ESP32-S3, ESP32-S3-MINI).
The positions below will not move any more.

Origin: **lower left corner** of the outline, seen from the top. X right, Y up, mm.
Taken from the KiCad layout. Heights come from KiCad's 3D models unless marked (approx.), where the height is an estimate.
No board has been built or measured: check a real part before you print a tight opening.

## The same on all three boards

- Outline: 120 x 100, 1.6 thick, outer corner radius 2.5.
- **Notch at the top right:** from x = 75 to x = 120 the top edge is at y = 93.5, not 100. The step at x = 75 is square, 1.0 radius. The module antenna hangs in this notch.
- Mounting holes: 3.2 (M3), at (4.5, 4.5), (4.5, 95.5), (115.5, 4.5), (115.5, 89.0). An 8.5 circle round each is free of parts and copper on both sides. **The top right hole is lower than the top left one** because of the notch.
- Tallest on top: the mains module, 18.2. Next: mains choke 15.7 (approx.), NTC 14.4 (approx.), fuse in its holder 14 (approx.).
- Back: no parts, only cut leads. Allow 4 (the mains module's pins are 3.3 below the board).

## Edge connectors

| Item | Edge | Centre along edge | Body on the board (w x h) | Past the edge |
| --- | --- | --- | --- | --- |
| J301 RS-485 1, RJ45 | bottom, y = 0 | x = 44.20 | 15.3 x 13.2 (approx.) | 0.5 |
| J302 RS-485 2, RJ45 | bottom, y = 0 | x = 60.84 | 15.3 x 13.2 (approx.) | 0.5 |
| J303 RS-485 3, RJ45 | bottom, y = 0 | x = 77.50 | 15.3 x 13.2 (approx.) | 0.5 |
| J401 CAN 1, RJ45 | bottom, y = 0 | x = 101.94 | 15.3 x 13.2 (approx.) | 0.5 |
| J502 DC jack | top, y = 100 | x = 59.2 | 9.0 x 10.7, hole centre 6.5 above the board (approx.) | 0.5 |
| J205 microSD | right, x = 120 | y = 64.0 | socket 14.0 x 1.7 | socket front 1.3 **inside** the edge; a card in place ends 0.3 past the edge, and 4.3 past when it pops out |
| J501 mains terminal | left, x = 0 | y = 40.2 (L at y 36.4, N at y 44.0) | 15.2 x 12.0 (approx.) | 1.2 inside the edge, wires enter from the left |

## Buttons and light

| Item | Centre | Height above the board |
| --- | --- | --- |
| SW201 RESET | (69.3, 84.8) | plunger top 3.1 |
| SW202 BOOT | (69.3, 72.7) | plunger top 3.1 |
| D501 power light, 3 mm red | (69.3, 78.7) | tip 8.3 |

The buttons are 12.1 apart. The DC jack (10.7 high) ends 2.6 left of RESET and the module is 11 to the right of it.

## Headers, sockets and inner connectors

| Ref | What | X | Y | Height |
| --- | --- | --- | --- | --- |
| J207 | GPIO header 2 x 16 | 60.3 to 101.0 | 61.7 to 66.8 | 8.5 |
| J202 | programming header | 63.1 to 78.4 | 54.7 to 57.3 | 8.5 |
| J201 | external reset header | 80.7 to 85.8 | 54.7 to 57.3 | 8.5 |
| J203 | OLED socket | 76.9 to 87.1 | 49.5 to 52.1 | 8.5 |
| J204 | BME680 socket | 65.1 to 75.3 | 44.3 to 46.9 | 8.5 |
| J206 | MPU6050 socket | 76.9 to 87.1 | 44.3 to 46.9 | 8.5 |
| J304 | RS-485 1, 3-pin KK, plugs from above | 36.7 to 44.4 | 18.5 to 24.3 | 11.7 |
| J305 | RS-485 2, 3-pin KK, plugs from above | 53.4 to 61.0 | 18.5 to 24.3 | 11.7 |
| J306 | RS-485 3, 3-pin KK, plugs from above | 70.0 to 77.7 | 18.5 to 24.3 | 11.7 |
| J402 | CAN 2, 3-pin KK, plugs from above | 36.9 to 44.5 | 43.9 to 49.7 | 11.7 |

A plugged-in KK housing stands about 5 higher than the header (approx.).

## Antenna, per board

| Board | Module on the board | Antenna part | Faces |
| --- | --- | --- | --- |
| ESP32 and ESP32-S3 | x 83.0 to 101.0, y 74.0 to 99.5, 3.1 high | x 83.0 to 101.0, y 93.4 to 99.5 | top edge |
| ESP32-S3-MINI | x 84.3 to 99.7, y 77.9 to 97.9, 2.4 high | x 84.3 to 99.7, y 92.3 to 97.9 | top edge |

Keep metal, including screws and inserts, 15 or more from the antenna. The nearest hole centre is at (115.5, 89.0): 14.5 to the side of the ESP32 and ESP32-S3 antenna, 15.8 for the MINI.

## Mains side, 230 V

- Rectangle: x 0 to 26.8, y 0 to 100. Everything in it is live, on both sides of the board.
- **Isolation gap:** a straight strip, x 26.8 to 34.8, over the full depth of the board. No copper or ink in it, on either side. Only PS502 crosses it, from y 70.7 to 94.3. The bodies of TH501 and FL501 lean at most 0.8 over its left side. Put the wall at **x 29.8 to 31.8** (centre 30.8), with an opening for PS502.
- Holes to live parts: the nearest live copper is 12.5 or more from the hole centres at (4.5, 4.5) and (4.5, 95.5). Mains copper stays 5 or more from the board edge.

| Ref | What | X | Y | Height |
| --- | --- | --- | --- | --- |
| J501 | mains terminal | 1.2 to 11.2 | 32.6 to 47.8 | 12 (approx.) |
| F501 | fuse in holder, change from above | 6.0 to 15.4 | 22.3 to 31.7 | 14 (approx.) |
| TH501 | inrush limiter, gets hot | 16.1 to 27.6 | 24.0 to 30.0 | 14.4 (approx.) |
| RV501 | surge arrester | 14.2 to 26.2 | 45.3 to 50.4 | 14 (approx.) |
| C502 | X2 capacitor | 13.5 to 26.5 | 52.0 to 58.0 | 12 (approx.) |
| R502 | bleeder resistor | 21.0 to 24.2 | 39.7 to 41.3 | 0.6 |
| R503 | bleeder resistor | 15.8 to 19.0 | 39.7 to 41.3 | 0.6 |
| FL501 | mains filter choke | 12.5 to 27.5 | 60.0 to 67.5 | 15.7 (approx.) |
| PS502 | HLK-5M05 mains module | 11.3 to 50.3 | 70.8 to 94.2 | 18.2 |

## Warm parts

- TH501 inrush limiter, centre (21.9, 27.0), mains side. It can pass 100 C at full load, keep plastic 5 or more away.
- PS502 mains module, centre (30.8, 82.5).
- U501 3.3 V regulator, centre (41.0, 64.4). Vents above and below it help.

## Where this differs from the case wish list

- The notch: the top edge steps down 6.5 for x above 75, so the antenna is off the board.
- The microSD socket sits about 1.3 inside the edge instead of flush, because its solder pads must stay on the board. Give the slot a chamfered opening.
- The CAN 1 RJ45 has an isolated supply behind it: keep metal off x 92 to 114, y 18 to 32.
- J304 to J306 and J402 plug from above, so they need openings in the lid, or stay unused in the case.
