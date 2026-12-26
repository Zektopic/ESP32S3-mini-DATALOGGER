#!/usr/bin/env python3
"""Checks a finished case against its board. Prints one line per check; exits 1 on a failure.

    python check.py boards/<board>.json [output folder] [--only fit|model|wire]

"wire" tests that no thin wire reaches the 230 V side, "model" compares the case with the STEP
model of the board, "fit" is all the rest. Left out, everything runs. all.sh runs them side by side.

The JSON file names the STEP model of the board, relative to this folder. It must use the same
origin (lower left corner); "model_dz" moves its zero height to the top face of the board.
"""
import json, sys, tempfile
from pathlib import Path
import cadquery as cq
import numpy as np
import trimesh
from manifold3d import Error, Manifold, Mesh
from case import Case, box, cyl

only = None
if "--only" in sys.argv:
    k = sys.argv.index("--only")
    only = sys.argv[k + 1]
    del sys.argv[k:k + 2]
src = Path(sys.argv[1]); spec = json.loads(src.read_text())
out = Path(sys.argv[2] if len(sys.argv) > 2 else "out") / spec["name"]
bad = 0


def say(ok, what, detail=""):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + what + (f": {detail}" if detail else ""))


def common(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


def solid(ex, shape, tol):
    f = Path(tempfile.mkdtemp()) / "a.stl"
    ex.export(shape, str(f), tolerance=tol, angularTolerance=0.2)
    m = trimesh.load(f)
    try:
        r = Manifold(Mesh(np.asarray(m.vertices, "f4"), np.asarray(m.faces, "u4")))
    except Exception as e:
        raise ValueError("not closed") from e
    if r.status() != Error.NoError or r.is_empty():
        raise ValueError("not closed")
    return r


c = Case(spec); p = c.p
load = lambda n: cq.importers.importStep(str(out / f"{spec['name']}-{n}.step"))
base, lid = load("base"), load("lid")
case = {"base": base, "lid": lid}
if spec.get("hatch"):
    case["cover"] = load("cover")

def wire():
    """A stiff wire, 0.8 mm thick (the usual test wire is 1 mm), pushed in from everywhere outside."""
    if not c.m:
        return
    from probe import reached
    x0, x1, y0, y1 = c.mains_area()
    room = (x0 + .5, x1 - .5, y0 + .5, y1 - .5)
    solids = [base, lid, *c.stand_in().values(), c.gland_hole(p["m_gland"] + 1)]
    solids += [cyl(x, y, 3.6, c.z_bot, c.z_floor + 8) for x, y, _ in c.screws]
    n, where = reached(solids, c.outer, c.z_bot, c.z_top, room, 0.8)
    say(n == 0, "a 0.8 mm wire cannot get to the 230 V side", where)
    n, _ = reached(solids[:-1 - len(c.screws)], c.outer, c.z_bot, c.z_top, room, 0.8)
    say(n > 0, "the wire test does find the way in with the gland and screws left out")


def done(what):
    print(f"{what}:", "PASSED" if not bad else f"{bad} FAILED", "| board:", spec["status"])
    sys.exit(bool(bad))


if only in (None, "wire"):
    wire()
if only == "wire":
    done("wire test")

def model():
    """Every solid of the board's STEP model against every part of the case."""
    file = Path(__file__).parent / spec.get("model", "-")
    if not file.is_file():
        say(False, "STEP model of the board", f"not found: {file}")
        return
    board = cq.importers.importStep(str(file)).translate((0, 0, spec["board"].get("model_dz", 0)))
    bb = board.val().BoundingBox() if board.solids().size() == 1 else cq.Compound.makeCompound(board.vals()).BoundingBox()
    say(bb.zmax <= c.z_ceil - 0.5, "tallest part of the model is under the lid", f"{bb.zmax:.1f} of {c.z_ceil:.1f} mm")
    say(bb.zmin >= c.z_floor + 0.5, "lowest part of the model is over the floor", f"{bb.zmin:.1f} of {c.z_floor:.1f} mm")
    solids = board.solids().vals()
    meshed = {n: solid(cq.exporters, q, 0.01) for n, q in case.items()}
    hits, exact = 0, 0
    for k, q in enumerate(solids):
        w = cq.Workplane(q)
        try:
            m = solid(cq.exporters, w, 0.02)
        except ValueError:          # not a closed mesh: compare the exact shapes, slower
            m, exact = None, exact + 1
        for n in case:
            v = common(case[n], w) if m is None else (meshed[n] ^ m).volume()
            if v > 0.05:
                hits += 1
                b = q.BoundingBox()
                say(False, f"model solid {k} hits the {n}",
                    f"{v:.2f} mm3 near x {b.center.x:.1f}, y {b.center.y:.1f}, z {b.zmin:.1f} to {b.zmax:.1f}")
    say(hits == 0, f"{len(solids)} solids of the board model compared with every part of the case", f"{exact} as exact shapes")
    # the comparison must notice a clash: lift the biggest part 5 mm into the lid
    big = max(solids, key=lambda q: q.BoundingBox().zmax)
    say(common(lid, cq.Workplane(big).translate((0, 0, 5))) > 1, "the comparison does notice a part that is too tall")


if only in (None, "model"):
    model()
if only == "model":
    done("board model")

for n, s in case.items():
    v = s.val()
    say(s.solids().size() == 1 and v.isValid(), f"{n} is one valid solid")
    m = trimesh.load(out / f"{spec['name']}-{n}.stl")
    say(m.is_watertight and m.is_winding_consistent, f"{n} STL is closed")
    say(abs(m.volume / v.Volume() - 1) < 0.01, f"{n} STL matches the solid", f"{m.volume/1000:.1f} cm3")
names = list(case)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        say(common(case[a], case[b]) < 0.01, f"{a} and {b} do not overlap")

parts = c.stand_in()
for ref, s in parts.items():
    for n, q in case.items():
        v = common(q, s)
        if v > 0.01:
            say(False, f"{ref} hits the {n}", f"{v:.1f} mm3")
say(True, f"{len(parts)} part outlines compared with both halves")


for e in spec.get("edge", []):      # nothing in front of a connector, 25 mm out
    s = c.edge_box(e["edge"], e["at"] - e["w"] / 2, e["at"] + e["w"] / 2, e.get("past", 0), 25,
                   e.get("z0", 0), e.get("z0", 0) + e["h"])
    say(sum(common(q, s) for q in case.values()) < 0.01, f"{e['ref']} is open to the outside")
    say(e.get("past", 0) <= p["gap"] + p["wall"], f"{e['ref']} mouth is not proud of the case",
        f"{p['gap'] + p['wall'] - e.get('past', 0):.1f} mm inside the outer face")
for h in spec.get("windows", []):
    s = box(h["x"] - h["w"] / 2, h["x"] + h["w"] / 2, h["y"] - h["d"] / 2, h["y"] + h["d"] / 2, 0, c.z_top + 20)
    say(common(lid, s) < 0.01, f"{h['ref']} is open from above", f"{c.z_top - h['h']:.1f} mm below the lid face")
if spec.get("hatch"):
    h = spec["hatch"]
    for o in spec["inside"]:
        s = box(o["x"] - o["w"] / 2, o["x"] + o["w"] / 2, o["y"] - o["d"] / 2, o["y"] + o["d"] / 2, 0, c.z_top + 20)
        say(common(lid, s) < 0.01, f"{o['ref']} can be reached with the cover off")
        say(o["h"] < c.z_ceil - 1.8 - 0.5, f"{o['ref']} fits under the cover")
for l in spec.get("leds", []):
    say(common(lid, cyl(l["x"], l["y"], p["led_bore"] - 0.1, l["z"], c.z_top + 5)) < 0.01, f"{l['ref']} shows through the lid")

for b in spec.get("buttons", []):
    L, w, t, E = p["btn_l"], p["btn_w"], p["btn_t"], 2000.0        # PETG, roughly
    push = p["btn_gap"] + 0.3
    force = 3 * E * (w * t**3 / 12) / L**3 * push
    strain = 1.5 * push * t / L**2 * 100
    rest = common(lid, cyl(b["x"], b["y"], 2, 0, b["z"]))
    say(rest < 0.001, f"{b['ref']} is not pressed at rest", f"{p['btn_gap']} mm free")
    hit = common(lid, cyl(b["x"], b["y"], 2, b["z"] + p["btn_gap"], b["z"] + p["btn_gap"] + 1))
    say(hit > 3, f"{b['ref']} has its stem above the plunger")
    say(force < 3 and strain < 1.5, f"{b['ref']} tongue bends easily", f"about {force:.1f} N plus the button's own, {strain:.2f} % strain")
bs = spec.get("buttons", [])
for i, a in enumerate(bs):
    for b in bs[i + 1:]:
        d = max(abs(a["x"] - b["x"]), abs(a["y"] - b["y"]))
        say(d >= p["btn_w"] + 2 * p["btn_slot"] + 1.2, f"{a['ref']} and {b['ref']} tongues are apart", f"{d:.1f} mm")

a = spec.get("antenna")
if a:
    for x, y, _ in c.screws:
        dx, dy = max(abs(x - a["x"]) - a["w"] / 2, 0), max(abs(y - a["y"]) - a["d"] / 2, 0)
        r = (dx**2 + dy**2) ** 0.5
        say(r >= 15, f"screw at {x}, {y} is clear of the antenna", f"{r:.1f} mm")
if c.m:
    m, (ax0, ax1, ay0, ay1) = c.m, c.mains_area()
    inside = lambda x, y, r=0: ax0 - r < x < ax1 + r and ay0 - r < y < ay1 + r
    for k in ("windows", "leds", "buttons"):
        for h in spec.get(k, []):
            r = max(h.get("w", 0), h.get("d", 0)) / 2 + 2 if k != "buttons" else p["btn_l"]
            say(not inside(h["x"], h["y"], r), f"{h['ref']} opening is away from the 230 V side")
    for l in m["live"]:
        for x, y, _ in c.screws:
            dx, dy = max(abs(x - l["x"]) - l["w"] / 2, 0), max(abs(y - l["y"]) - l["d"] / 2, 0)
            r = (dx**2 + dy**2) ** 0.5 - 3.3   # screw head
            if r < 25:
                say(r >= 8, f"{l['ref']} to the screw at {x}, {y}", f"{r:.1f} mm, 8 wanted")
        i = c.inner
        edge = min(l["x"] - l["w"] / 2 - i[0], i[1] - l["x"] - l["w"] / 2,
                   l["y"] - l["d"] / 2 - i[2], i[3] - l["y"] - l["d"] / 2)
        path = edge + p["lip_h"] + p["wall"]
        say(path >= 8, f"{l['ref']} to the outside through the seam", f"{path:.1f} mm, 8 wanted")
    nut = p["m_nut"] / 2
    say(c.gland_z() - nut >= c.z_floor and c.gland_z() + nut <= c.z_ceil, "cable gland nut fits inside",
        f"{c.z_ceil - c.z_floor:.1f} mm high, {p['m_nut']} needed")

tip, eng = c.screw_tip(), c.screw_tip() + 0
say(eng >= 4 and tip <= p["insert_h"], f"M3x{c.screw_len()} screw reaches the insert", f"{eng:.1f} mm into the lid post")
done("all checks" if only is None else "fit")
