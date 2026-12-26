"""Can a thin stiff wire, pushed in from outside, get into a given space? Voxel flood fill."""
import tempfile
from pathlib import Path
import cadquery as cq
import numpy as np
import trimesh
from PIL import Image, ImageDraw
from scipy import ndimage as nd

V = 0.25    # voxel, mm


def reached(solids, outer, z0, z1, target, dia):
    m = 3.0     # room round the case
    x0, y0, zb = outer[0] - m, outer[2] - m, z0 - m
    nx, ny = int((outer[1] + m - x0) / V), int((outer[3] + m - y0) / V)
    zs = np.arange(zb + V / 2, z1 + m, V)
    full = np.zeros((len(zs), ny, nx), bool)
    tmp = Path(tempfile.mkdtemp())
    for i, s in enumerate(solids):
        cq.exporters.export(s, str(tmp / f"{i}.stl"), tolerance=0.02, angularTolerance=0.2)
        mesh = trimesh.load(tmp / f"{i}.stl")
        lo, hi = mesh.bounds[0][2], mesh.bounds[1][2]
        # a hair off the layer centre, so that no cut lies exactly in a flat face
        use = [k for k, z in enumerate(zs) if lo < z + 0.013 < hi]
        cuts = mesh.section_multiplane([0, 0, 0], [0, 0, 1], [zs[k] + 0.013 for k in use])
        for k, c in zip(use, cuts):
            if c is None:
                continue
            T = c.metadata["to_3D"]
            for poly in c.polygons_full:
                im = Image.new("1", (nx, ny))
                d = ImageDraw.Draw(im)
                for ring, on in [(poly.exterior, 1)] + [(r, 0) for r in poly.interiors]:
                    q = np.asarray(ring.coords)
                    q = q @ T[:2, :2].T + T[:2, 3]
                    d.polygon([((x - x0) / V - .5, (y - y0) / V - .5) for x, y in q], fill=on)
                full[k] |= np.asarray(im)
    free = nd.distance_transform_edt(~full, sampling=V).astype("f4") >= dia / 2
    lab, _ = nd.label(free)
    out = lab == lab[0, 0, 0]
    ix = [int((t - o) / V) for t, o in zip(target, (x0, x0, y0, y0))]
    hit = out[:, ix[2]:ix[3], ix[0]:ix[1]].copy()
    hit[(zs < z0 + 3.2) | (zs > z1 - 3.2)] = False      # only inside, not above or below the case
    n = int(hit.sum())
    if not n:
        return 0, ""
    k, j, i = np.argwhere(hit)[0]
    return n, f"gets in near x {target[0] + i*V:.0f}, y {target[2] + j*V:.0f}, z {zs[k]:.0f}"
