#!/usr/bin/env python3
"""Two-part 3D printable case for the datalogger boards.

    python case.py boards/<board>.json [output folder]

Everything that depends on a board is in its JSON file. The shape of the case is below.

Coordinates (mm): origin at the lower left corner of the board seen from the top,
x right, y up, z = 0 on the TOP face of the board. The case splits at z = 0, so every
edge connector drops straight into a notch and neither part needs print supports.
"""
import json, math, sys
from pathlib import Path
import cadquery as cq

P = dict(
    wall=2.4, floor=3.0, lid=2.4,   # shell thickness
    gap=0.6,                        # board edge to wall
    under=5.0,                      # space under the board, for soldered leads
    head=1.5,                       # space above the tallest part
    seam=0.2,                       # lid wall stays this far off the base: the posts clamp first
    lip_h=1.6, lip_t=1.0, lip_c=0.2,# lip on the base, and its clearance in the lid
    corner=4.0,                     # outer vertical corner radius
    chamfer=1.0,
    post_d=8.0, screw_d=3.4, csk_d=6.6,          # M3 countersunk, from below
    insert_d=4.0, insert_h=6.5,                  # M3 heat-set insert, 4 mm hole
    btn_l=18.0, btn_w=9.0, btn_t=1.2, btn_slot=0.8, btn_stem=4.0, btn_gap=0.3,
    led_bore=3.4, led_wall=1.2, led_gap=0.5,
    text=0.5, text_size=4.5,
    hatch_t=2.4, hatch_over=3.0, hatch_c=0.3,    # cover over the headers: thickness, overlap, clearance
    vent_w=1.8, vent_l=16.0, vent_pitch=4.0,
    recess=1.5,                     # finger recess at the card slot
    # 230 V end, used when power is "mains"
    m_wall=3.0,                     # shell thickness everywhere on a mains case
    m_room=24.0,                    # wiring space between the board and the cable entry
    m_gland=15.5, m_nut=26.0,       # PG9 cable gland: hole, and room for its nut (corners)
    m_tower=34.0,                   # width of the wall that carries the gland, part of the base
    m_collar=11.6, m_collar_h=7.0,  # collar round the screw posts in the wiring space
    m_barrier=2.0, m_air=0.4,       # wall between the 230 V and low voltage sides, and its gaps
)
EDGES = ("left", "right", "bottom", "top")


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, d, z0, z1):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


class Case:
    def __init__(self, spec):
        self.s, p = spec, dict(P, **spec.get("case", {}))
        self.p = p
        b = spec["board"]
        self.w, self.d, self.t = b["width"], b["depth"], b["thickness"]
        self.holes = b["holes"]
        if b.get("max_below", 0) > p["under"] - 1.5:
            raise SystemExit("parts under the board need a larger 'under'")
        if spec["power"] not in ("dc", "mains", "undecided"):
            raise SystemExit("power must be dc, mains or undecided")
        self.m = m = spec["mains"] if spec["power"] == "mains" else None
        if m:
            p["wall"] = max(p["wall"], p["m_wall"])
            p["lid"] = max(p["lid"], p["m_wall"])
            if spec.get("vents"):
                raise SystemExit("no vents in a mains case")
            if any(c["edge"] == m["edge"] for c in spec.get("edge", [])):
                raise SystemExit("the cable entry needs a board edge without other connectors")
        g, w = p["gap"], p["wall"]
        more = [p["m_room"] if m and m["edge"] == e else 0 for e in EDGES]
        self.inner = (-g - more[0], self.w + g + more[1], -g - more[2], self.d + g + more[3])
        i = self.inner
        self.outer = (i[0] - w, i[1] + w, i[2] - w, i[3] + w)
        self.extra = []         # screws in the wiring space, where the board does not reach
        if m:
            q, i = p["m_collar"] / 2 + 0.5, self.inner
            x = {"left": [i[0] + q] * 2, "right": [i[1] - q] * 2}.get(m["edge"], [i[0] + q, i[1] - q])
            y = {"bottom": [i[2] + q] * 2, "top": [i[3] - q] * 2}.get(m["edge"], [i[2] + q, i[3] - q])
            self.extra = [(a, b, 0) for a, b in zip(x, y)]
        self.screws = list(self.holes) + self.extra
        self.z_floor = -self.t - p["under"]          # inside of the floor
        self.z_bot = self.z_floor - p["floor"]
        self.z_ceil = b["max_above"] + p["head"]     # inside of the lid
        self.z_top = self.z_ceil + p["lid"]
        self.r_in = max(p["corner"] - w, 0.5)

    # --- helpers -----------------------------------------------------------
    def slab(self, rect, z0, z1, r):
        s = box(rect[0], rect[1], rect[2], rect[3], z0, z1)
        return s.edges("|Z").fillet(r)

    def grown(self, by):
        i = self.inner
        return (i[0] - by, i[1] + by, i[2] - by, i[3] + by)

    def edge_box(self, edge, a0, a1, out0, out1, z0, z1):
        """Box along a board edge: a0..a1 along it, out0..out1 outwards from the edge."""
        if edge == "bottom": return box(a0, a1, -out1, -out0, z0, z1)
        if edge == "top":    return box(a0, a1, self.d + out0, self.d + out1, z0, z1)
        if edge == "left":   return box(-out1, -out0, a0, a1, z0, z1)
        if edge == "right":  return box(self.w + out0, self.w + out1, a0, a1, z0, z1)
        raise SystemExit(f"unknown edge {edge}")

    def openings(self):
        """Edge connectors, with those of one "join" name taken as a single wide opening."""
        done = {}
        for c in self.s.get("edge", []):
            k = c.get("join", c["ref"])
            if k in done:
                a = done[k]
                lo = min(a["at"] - a["w"] / 2, c["at"] - c["w"] / 2)
                hi = max(a["at"] + a["w"] / 2, c["at"] + c["w"] / 2)
                a.update(at=(lo + hi) / 2, w=hi - lo, h=max(a["h"], c["h"]))
            else:
                done[k] = dict(c)
        return list(done.values())

    def edge_cuts(self):
        p, reach = self.p, self.p["gap"] + self.p["wall"]
        for c in self.openings():
            m = c.get("clear", 0.5)
            a0, a1 = c["at"] - c["w"] / 2 - m, c["at"] + c["w"] / 2 + m
            # always open down to the split, so the lid can go on from above
            z0, z1 = min(0, c.get("z0", 0)) - c.get("below", 0), c.get("z0", 0) + c["h"] + m
            yield self.edge_box(c["edge"], a0, a1, -1.5, reach + 1, z0, z1)
            if c.get("plug"):   # room for the body of the plug, sunk in the outside of the wall
                pw, ph, pz, deep = c["plug"]
                yield self.edge_box(c["edge"], c["at"] - pw / 2, c["at"] + pw / 2,
                                    reach - deep, reach + 1, pz - ph / 2, pz + ph / 2)
            if c.get("finger"):
                f, zc = c["finger"], c.get("z0", 0) + c["h"] / 2
                deep = reach + 1.5 if c.get("finger_through") else p["recess"]
                yield self.edge_box(c["edge"], c["at"] - f / 2, c["at"] + f / 2,
                                    reach - deep, reach + 1, zc - 5, zc + 6.5)

    def lip_gaps(self):
        """Stretches of the wall where the lip would only leave crumbs between two openings."""
        cuts = self.openings()
        for e in EDGES:
            on = sorted((c for c in cuts if c["edge"] == e), key=lambda c: c["at"])
            for a, b in zip(on, on[1:]):
                a1, b0 = a["at"] + a["w"] / 2, b["at"] - b["w"] / 2
                if 0 < b0 - a1 < 10:
                    yield e, a1, b0

    # --- 230 V end ---------------------------------------------------------
    def gland_z(self):
        return (self.z_floor + self.z_ceil) / 2

    def tower(self, grow=0.0, inside=True):
        """The piece of end wall that holds the cable gland. It belongs to the base."""
        p, m, zc = self.p, self.m, self.z_ceil
        out0 = p["gap"] + p["m_room"]
        h = p["m_tower"] / 2 + grow
        y = m["gland_at"]
        t = self.edge_box(m["edge"], y - h, y + h, out0, out0 + p["wall"] + (1 if grow else 0),
                          -0.5 if not grow else -1, zc - (0.3 if not grow else 0))
        if inside:          # ribs that stiffen it against a pull on the cable
            for q in (y - h, y + h - 3):
                t = t.union(self.edge_box(m["edge"], q, q + 3, out0 - 7, out0 + 1, self.z_floor - 0.5, zc - 0.3))
        return t

    def gland_hole(self, d=None):
        p, m = self.p, self.m
        a, z, r = m["gland_at"], self.gland_z(), (d or p["m_gland"]) / 2
        x0 = p["gap"] + p["m_room"] - 1
        c = cq.Workplane("YZ").circle(r).extrude(p["wall"] + 2)
        turn = {"right": 0, "top": 90, "left": 180, "bottom": 270}[m["edge"]]
        x, y = {"right": (self.w + x0, a), "top": (a, self.d + x0), "left": (-x0, a), "bottom": (a, -x0)}[m["edge"]]
        return c.rotate((0, 0, 0), (0, 0, 1), turn).translate((x, y, z))

    def barrier(self, z0, z1, reach):
        """Walls along the isolation gap of the board; ends at a board edge run on to the case."""
        w, i, s = self.p["m_barrier"] / 2, self.inner, None
        def end(v, size, lo, hi):
            return lo - reach if v <= 0.5 else hi + reach if v >= size - 0.5 else v
        for x0, y0, x1, y1 in self.m["barrier"]:
            x0, x1 = sorted((end(x0, self.w, i[0], i[1]), end(x1, self.w, i[0], i[1])))
            y0, y1 = sorted((end(y0, self.d, i[2], i[3]), end(y1, self.d, i[2], i[3])))
            b = box(x0 - w, x1 + w, y0, y1, z0, z1) if x0 == x1 else box(x0, x1, y0 - w, y1 + w, z0, z1)
            s = b if s is None else s.union(b)
        return s

    def bridges(self):
        """Room for the parts that sit across the barrier: they are what isolates the two sides."""
        a = self.p["m_air"]
        for o in self.s.get("parts", []):
            if o["ref"] in self.m.get("bridges", []):
                yield box(o["x"] - o["w"] / 2 - a, o["x"] + o["w"] / 2 + a, o["y"] - o["d"] / 2 - a,
                          o["y"] + o["d"] / 2 + a, -1, o["h"] + a)

    # --- parts -------------------------------------------------------------
    def base(self):
        p = self.p
        s = self.slab(self.outer, self.z_bot, 0, p["corner"])
        s = s.faces("<Z").edges().chamfer(p["chamfer"])
        s = s.cut(self.slab(self.inner, self.z_floor, 1, self.r_in))
        lip = self.slab(self.grown(p["lip_t"]), -0.5, p["lip_h"], self.r_in + p["lip_t"])
        s = s.union(lip.cut(self.slab(self.inner, -1, p["lip_h"] + 1, self.r_in)))
        for e, a, b in self.lip_gaps():
            s = s.cut(self.edge_box(e, a, b, 0, p["gap"] + p["wall"] + 1, 0, 5))
        if self.m:
            s = s.union(self.tower()).cut(self.gland_hole())
            s = s.union(self.barrier(self.z_floor - 0.5, -self.t - p["m_air"], 0.5))
        for x, y, _ in self.holes:
            s = s.union(cyl(x, y, p["post_d"], self.z_floor - 0.5, -self.t))
        for x, y, _ in self.extra:      # the collar hides the screw from a loose 230 V wire
            s = s.union(cyl(x, y, p["m_collar"], self.z_floor - 0.5, p["m_collar_h"]))
            s = s.cut(cyl(x, y, p["post_d"] + 0.6, 0, p["m_collar_h"] + 1))
        for c in self.edge_cuts():
            s = s.cut(c)
        for x, y, _ in self.screws:
            s = s.cut(cyl(x, y, p["screw_d"], self.z_bot - 1, 1))
            k = (p["csk_d"] - p["screw_d"]) / 2
            s = s.cut(cq.Workplane("XY").circle(p["csk_d"] / 2).workplane(offset=k)
                      .circle(p["screw_d"] / 2).loft().translate((x, y, self.z_bot + 0.3)))
            s = s.cut(cyl(x, y, p["csk_d"], self.z_bot - 1, self.z_bot + 0.3))
        return s

    def lid(self):
        p, zc, zt = self.p, self.z_ceil, self.z_top
        s = self.slab(self.outer, p["seam"], zt, p["corner"])
        s = s.faces(">Z").edges().chamfer(p["chamfer"])
        s = s.cut(self.slab(self.inner, -1, zc, self.r_in))
        groove = self.slab(self.grown(p["lip_t"] + p["lip_c"]), -1, p["lip_h"] + p["lip_c"],
                           self.r_in + p["lip_t"] + p["lip_c"])
        for e, a, b in self.lip_gaps():
            groove = groove.cut(self.edge_box(e, a, b, p["gap"], 20, -2, 5))
        s = s.cut(groove)
        if self.m:
            s = s.cut(self.tower(grow=0.25, inside=False))
            b = self.barrier(p["m_air"], zc + 0.5, -0.2)
            s = s.union(b.union(self.barrier(p["lip_h"] + p["lip_c"], zc + 0.5, 0.5)))
            for q in self.bridges():
                s = s.cut(q)
        for x, y, _ in self.screws:
            s = s.union(cyl(x, y, p["post_d"], 0, zc + 0.5))
        for c in self.edge_cuts():
            s = s.cut(c)
        for x, y, _ in self.screws:
            s = s.cut(cyl(x, y, p["insert_d"], -1, p["insert_h"]))
            s = s.cut(cyl(x, y, 3.2, -1, min(self.screw_tip() + 1, zc)))
        for h in self.s.get("windows", []):
            m = h.get("clear", 1.0)
            x0, x1 = h["x"] - h["w"] / 2 - m, h["x"] + h["w"] / 2 + m
            y0, y1 = h["y"] - h["d"] / 2 - m, h["y"] + h["d"] / 2 + m
            s = s.cut(box(x0, x1, y0, y1, zc - 1, zt + 1))
        if self.s.get("hatch"):
            h = self.s["hatch"]
            x, y = self.hatch_screw()
            s = s.union(cyl(x, y, p["post_d"], zt - p["insert_h"] - 1.2, zc + 0.5))
            s = s.cut(cyl(x, y, p["insert_d"], zt - p["insert_h"], zt + 1))
            s = s.cut(box(h["x0"], h["x1"], h["y0"], h["y1"], zc - 1, zt + 1).edges("|Z").fillet(1.5))
        for v in self.s.get("vents", []):
            n = v.get("n", 4)
            for i in range(n):
                y = v["y"] + (i - (n - 1) / 2) * p["vent_pitch"]
                s = s.cut(cq.Workplane("XY").slot2D(p["vent_l"], p["vent_w"]).extrude(p["lid"] + 2)
                          .translate((v["x"], y, zc - 1)))
        for l in self.s.get("leds", []):
            tube = l["z"] + p["led_gap"]
            if zc - tube > 1:
                s = s.union(cyl(l["x"], l["y"], p["led_bore"] + 2 * p["led_wall"], tube, zc + 0.5))
            s = s.cut(cyl(l["x"], l["y"], p["led_bore"], tube - 1, zt + 1))
        for b in self.s.get("buttons", []):
            s = self.button(s, b)
        for q in self.lettering():
            s = s.cut(q)
        return s

    def hatch_screw(self):
        h = self.s["hatch"]
        return h["x0"] - self.p["post_d"] / 2 - 1.5, (h["y0"] + h["y1"]) / 2

    def hatch(self):
        """Cover over the header opening: two hooks on the right, one screw on the left."""
        p, h, zc, zt = self.p, self.s["hatch"], self.z_ceil, self.z_top
        o, c, t = p["hatch_over"], p["hatch_c"], p["hatch_t"]
        x, y = self.hatch_screw()
        s = box(x - p["post_d"] / 2 - 0.5, h["x1"] + o, h["y0"] - o, h["y1"] + o, zt, zt + t)
        s = s.edges("|Z").fillet(3).faces(">Z").edges().chamfer(0.8)
        # a frame that drops into the opening and keeps the cover in place
        r = [h["x0"] + c, h["x1"] - c, h["y0"] + c, h["y1"] - c]
        f = box(r[0], r[1], r[2], r[3], zt - 1.5, zt + 0.5).edges("|Z").fillet(1.3)
        s = s.union(f.cut(box(r[0] + 1.6, r[1] - 1.6, r[2] + 1.6, r[3] - 1.6, zt - 2, zt)))
        third = (h["y1"] - h["y0"]) / 4
        for q in (h["y0"] + third, h["y1"] - third):
            s = s.union(box(r[1] - 1.8, r[1], q - 3, q + 3, zc - 1.8, zt + 0.5))
            s = s.union(box(r[1] - 1.8, r[1] + 1.5, q - 3, q + 3, zc - 1.8, zc - 0.25))
        s = s.cut(cyl(x, y, p["screw_d"], zt - 1, zt + t + 1))
        k = (p["csk_d"] - p["screw_d"]) / 2
        s = s.cut(cq.Workplane("XY").circle(p["screw_d"] / 2).workplane(offset=k).circle(p["csk_d"] / 2).loft()
                  .translate((x, y, zt + t - 0.3 - k))).cut(cyl(x, y, p["csk_d"], zt + t - 0.3, zt + t + 1))
        w = h.get("cable")      # way out for a flat cable, in the front edge
        if w:
            s = s.cut(box(w[0], w[1], h["y0"] - o - 1, h["y0"] + 4, zc - 5, zt + t + 1))
        for q in self.lettering("hatch"):
            s = s.cut(q)
        return s

    def lettering(self, part="lid"):
        """Everything that is sunk into the lid, or into its cover, as text."""
        p, zt = self.p, self.z_top
        if part == "hatch":
            zt += p["hatch_t"]
        elif self.m:
            yield self.warning()
        for t in (self.s["hatch"].get("labels", []) if part == "hatch" else self.s.get("labels", [])):
            yield (cq.Workplane("XY").text(t["text"], t.get("size", p["text_size"]), p["text"] + 1,
                                           kind="bold", halign="center", valign="center")
                   .rotate((0, 0, 0), (0, 0, 1), t.get("rot", 0)).translate((t["x"], t["y"], zt - p["text"])))

    def mains_area(self):
        """Inside of the case on the 230 V side, wiring space included (x0, x1, y0, y1)."""
        z, i, e = list(self.m["zone"]), self.inner, self.m["edge"]
        for k, (side, size) in enumerate(((0, 0), (1, self.w), (2, 0), (3, self.d))):
            if abs(z[k] - size) < 0.5:
                z[k] = i[side]
        return z

    def warning(self):
        """Triangle with a flash and the words, cut into the lid over the 230 V side."""
        zt, deep = self.z_top, self.p["text"]
        a = self.mains_area()
        x, y = (a[0] + a[1]) / 2, (a[2] + a[3]) / 2 + self.m.get("warning_dy", 0)
        up = cq.Workplane("XY")
        tri = up.polyline([(-10, 0), (10, 0), (0, 17.3)]).close().extrude(deep + 1).edges("|Z").fillet(1.2)
        tri = tri.cut(up.polyline([(-6.6, 1.9), (6.6, 1.9), (0, 13.4)]).close().extrude(deep + 1))
        bolt = up.polyline([(1.3, 10.2), (-2.3, 5.9), (0.1, 5.9), (-1.1, 2.7), (2.5, 7.1), (0.2, 7.1)]).close().extrude(deep + 1)
        word = lambda t, size, dy: up.text(t, size, deep + 1, kind="bold", halign="center", valign="center").translate((0, dy, 0))
        s = tri.union(bolt).union(word("230 V~", 6, -5)).union(word("UNPLUG BEFORE", 4, -12)).union(word("OPENING", 4, -17.5))
        return s.translate((x, y, zt - deep))

    def button(self, s, b):
        """A springy tongue cut in the lid, with a stem down to the button on the board."""
        p, zc, zt = self.p, self.z_ceil, self.z_top
        L, W, sl = p["btn_l"], p["btn_w"], p["btn_slot"]
        # drawn with the free end at the button and the root at +x, then turned
        tip = -W / 2
        cut = box(tip - sl, L, -W / 2 - sl, W / 2 + sl, zc - 1, zt + 1)
        tongue = box(tip, L, -W / 2, W / 2, zt - p["btn_t"], zt)
        tongue = tongue.edges("|Z and <X").fillet(2.0)
        stem = cyl(0, 0, p["btn_stem"], b["z"] + p["btn_gap"], zt - p["btn_t"] / 2)
        a, at = b.get("dir", 0), (b["x"], b["y"], 0)
        put = lambda q: q.rotate((0, 0, 0), (0, 0, 1), a).translate(at)
        dot = cyl(0, 0, 5, zt - 0.4, zt + 1)
        return s.cut(put(cut)).union(put(tongue)).union(put(stem)).cut(put(dot))

    def screw_len(self):
        """Longest standard M3 countersunk screw that stays inside the lid post."""
        room = min(self.p["insert_h"], self.z_ceil) - (self.z_bot + 0.3)
        return max(n for n in (8, 10, 12, 14, 16, 18, 20, 25) if n <= room)

    def screw_tip(self):
        return self.z_bot + 0.3 + self.screw_len()

    def stand_in(self):
        """The board as plain boxes, straight from the JSON file."""
        parts = {"board": box(0, self.w, 0, self.d, -self.t, 0)}
        for x, y, dia in self.holes:
            parts["board"] = parts["board"].cut(cyl(x, y, dia, -self.t - 1, 1))
        for x0, x1, y0, y1 in self.s["board"].get("notches", []):
            parts["board"] = parts["board"].cut(box(x0, x1 + 1, y0, y1 + 1, -self.t - 1, 1))
        for c in self.s.get("edge", []):
            parts[c["ref"]] = self.edge_box(c["edge"], c["at"] - c["w"] / 2, c["at"] + c["w"] / 2,
                                            -c["deep"], c.get("past", 0), c.get("z0", 0), c.get("z0", 0) + c["h"])
        for h in self.s.get("windows", []):
            parts[h["ref"]] = box(h["x"] - h["w"] / 2, h["x"] + h["w"] / 2, h["y"] - h["d"] / 2,
                                  h["y"] + h["d"] / 2, 0, h["h"])
        for b in self.s.get("buttons", []):
            parts[b["ref"]] = box(b["x"] - 3, b["x"] + 3, b["y"] - 3, b["y"] + 3, 0, b["z"] - 0.6).union(
                cyl(b["x"], b["y"], 3, 0, b["z"]))
        for l in self.s.get("leds", []):
            parts[l["ref"]] = cyl(l["x"], l["y"], 3, 0, l["z"])
        for o in self.s.get("parts", []) + self.s.get("inside", []):
            parts[o["ref"]] = box(o["x"] - o["w"] / 2, o["x"] + o["w"] / 2, o["y"] - o["d"] / 2,
                                  o["y"] + o["d"] / 2, o.get("z0", 0), o.get("z0", 0) + o["h"])
        return parts


def main():
    src = Path(sys.argv[1])
    spec = json.loads(src.read_text())
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "out") / spec["name"]
    out.mkdir(parents=True, exist_ok=True)
    c = Case(spec)
    lid = c.lid()
    parts = {"base": c.base(), "lid": lid}
    if spec.get("hatch"):
        parts["cover"] = c.hatch()
    for n, s in parts.items():
        cq.exporters.export(s, str(out / f"{spec['name']}-{n}.step"), opt={"write_pcurves": False})
        # STL files lie the way they print: lid and cover on their top face
        flat = s.rotate((0, 0, 0), (1, 0, 0), 180) if n != "base" else s
        z = flat.val().BoundingBox().zmin
        cq.exporters.export(flat.translate((0, 0, -z)), str(out / f"{spec['name']}-{n}.stl"),
                            tolerance=0.03, angularTolerance=0.15)
    asm = cq.Assembly()
    for n, s in parts.items():
        asm.add(s, name=n)
    asm.export(str(out / f"{spec['name']}-case.step"), write_pcurves=False)
    o = c.outer
    print(f"{spec['name']}: {o[1]-o[0]:.1f} x {o[3]-o[2]:.1f} x {c.z_top-c.z_bot:.1f} mm, "
          f"{len(c.screws)} x M3x{c.screw_len()} countersunk, power {spec['power']}, board {spec['status']}")


if __name__ == "__main__":
    main()
