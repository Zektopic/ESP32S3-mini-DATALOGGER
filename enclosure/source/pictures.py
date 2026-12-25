#!/usr/bin/env python3
"""Pictures of a case:  python pictures.py boards/<board>.json [output folder]

The sunk lettering is shown filled in, as if painted.
"""
import json, sys, tempfile
from pathlib import Path
import cadquery as cq
import pyvista as pv
from PIL import Image, ImageChops
from case import Case

pv.OFF_SCREEN = True
DARK, LIGHT, INK = "#59667a", "#c3ccd8", "#20262e"
spec = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2] if len(sys.argv) > 2 else "out") / spec["name"]
c = Case(spec)
tmp = Path(tempfile.mkdtemp())


def mesh(shape, n):
    f = tmp / f"{n}.stl"
    cq.exporters.export(shape, str(f), tolerance=0.05, angularTolerance=0.2)
    return pv.read(str(f))


part = {n: mesh(cq.importers.importStep(str(out / f"{spec['name']}-{n}.step")), n) for n in ("base", "lid") + (("cover",) if spec.get("hatch") else ())}
model = Path(__file__).parent / spec.get("model", "-")
if model.is_file():
    b = cq.importers.importStep(str(model)).translate((0, 0, spec["board"].get("model_dz", 0))).solids().vals()
    size = [s.BoundingBox().DiagonalLength for s in b]
    board = [(mesh(cq.Workplane(s), f"s{i}"), "#2f6b4f" if size[i] == max(size) else "#c9ccd1") for i, s in enumerate(b)]
else:
    board = [(mesh(s, n), "#2f6b4f" if n == "board" else "#c9ccd1") for n, s in c.stand_in().items()]
span = c.outer[1] - c.outer[0]
ink = [mesh(q.intersect(cq.Workplane("XY").box(999, 999, c.p["text"] - 0.05, centered=(True, True, False))
                        .translate((0, 0, c.z_top - c.p["text"]))), f"ink{i}") for i, q in enumerate(c.lettering())]
K = [(part["cover"], "#aebaca", 0)] if "cover" in part else []
K += [(mesh(q.intersect(cq.Workplane("XY").box(999, 999, c.p["text"] - 0.05, centered=(True, True, False)).translate(
    (0, 0, c.z_top + c.p["hatch_t"] - c.p["text"]))), f"kink{i}"), INK, 0) for i, q in enumerate(c.lettering("hatch") if K else [])]
gland = []
if c.m:     # a stand-in for the bought cable gland
    a, z, o = c.m["gland_at"], c.gland_z(), c.p["gap"] + c.p["m_room"]
    turn = {"right": 0, "top": 90, "left": 180, "bottom": 270}[c.m["edge"]]
    x, y = {"right": (c.w + o, a), "top": (a, c.d + o), "left": (-o, a), "bottom": (a, -o)}[c.m["edge"]]
    yz = lambda x0: cq.Workplane("YZ").workplane(offset=x0)
    w = c.p["wall"]
    g = (yz(-8).circle(7.6).extrude(w + 9).union(yz(-5).polygon(6, 24).extrude(5)).union(yz(w).polygon(6, 24).extrude(5))
         .union(yz(w + 5).circle(9.5).extrude(9).faces(">X").edges().fillet(4)).cut(yz(-20).circle(3.4).extrude(60)))
    lead = yz(-14).circle(3.2).extrude(60)
    put = lambda q: q.rotate((0, 0, 0), (0, 0, 1), turn).translate((x, y, z))
    gland = [(mesh(put(g), "gland"), "#2b2e33"), (mesh(put(lead), "lead"), "#f2f2f0")]


def shot(name, items, direction, zoom=1.0, up=(0, 0, 1)):
    pl = pv.Plotter(off_screen=True, window_size=(1800, 1200))
    pl.set_background("white")
    for m, col, dz in items:
        m = m.translate((0, 0, dz), inplace=False)
        pl.add_mesh(m, color=col, smooth_shading=True, split_sharp_edges=True, feature_angle=30, specular=0.15)
        e = m.extract_feature_edges(30, boundary_edges=False, non_manifold_edges=False)
        if e.n_points: pl.add_mesh(e, color="#333a44", line_width=1.2)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [tuple(d * span * 4 for d in direction), (0, 0, 0), up]
    pl.camera.view_angle = 14
    pl.reset_camera(); pl.camera.zoom(zoom)
    im = Image.fromarray(pl.screenshot(return_img=True)); pl.close()
    x0, y0, x1, y1 = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    w = max(x1 - x0, (y1 - y0) * 3 / 2) / 2 + 30        # trimmed to 3 : 2
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    full = Image.new("RGB", (int(2 * w), int(2 * w / 1.5)), "white")
    full.paste(im, (int(w - cx), int(w / 1.5 - cy)))
    full.save(out / f"{spec['name']}-{name}.png", optimize=True)


B, L = [(part["base"], DARK, 0)], [(part["lid"], LIGHT, 0)] + [(m, INK, 0) for m in ink]
up = lambda items, dz: [(m, col, z + dz) for m, col, z in items]
inside = [(m, col, 0) for m, col in board]
G = [(m, col, 0) for m, col in gland]
shot("closed", B + L + K + inside + G, (-0.55, -0.9, 0.75), 1.25)
shot("open", up(B + G, -30) + inside + up(L, 42) + up(K, 62), (-0.55, -0.9, 0.6), 1.2)
shot("lid-top", L + K + B + inside + G, (0, -0.001, 1), 1.25, (0, 1, 0))
shot("lid-inside", L, (0.35, -0.75, -0.8), 1.25)
shot("base", up(B + G, 0) + inside, (-0.55, -0.9, 1.0), 1.25)
shot("back", B + L + K + inside + G, (0.8, 0.8, 0.6), 1.25)
print("pictures in", out)
