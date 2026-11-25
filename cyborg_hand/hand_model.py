"""Parametric model of the Mega Cyborg Hand (Thames & Kosmos 620501) and its hidden-line views.

Axes in mm: X lateral (thumb side is negative), Y from the wrist (0) to the fingertips, Z dorsal.
Only the overall length (16 in), the tube lengths and the spring sizes are given by the maker.
Every other dimension is measured on the top photo and on the side and bottom drawings of the
manual, scaled on the overall length. The views use the engine of scripts/so101_lines.py.
"""

import json
import math
import sys
from pathlib import Path

import build123d as bd
import moderngl
import numpy as np
import trimesh
from scipy.interpolate import CubicSpline

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from so101_lines import render_view  # noqa: E402

TUBE_R = 2.15
G1_R, G3_R, G2_R = 6.4, 9.5, 7.0
G1_AXIS_Z = 49.6
CONTROL_X = (-21.7, 0.0, 21.7)
THUMB_X, THUMB_AXIS_Z = -33.6, -40.0

# Pivot of the first joint and heading (degrees, positive towards +X) of each finger.
FINGERS = {
    "index": ((-49.0, 270.0, 4.0), -14.0),
    "middle": ((0.0, 283.9, 18.0), 0.0),
    "outer": ((49.0, 270.0, 4.0), 14.0),
}
PROXIMAL, MEDIAL = 61.0, 29.0
OPEN_ANGLES = (-12.7, -29.0, -38.0)
KNOB = (0.0, 177.0)
LIFT_AXIS = (218.0, 22.0)


def to_mesh(shape):
    vertices, triangles = shape.tessellate(0.03, 0.18)
    mesh = trimesh.Trimesh(np.array([tuple(v) for v in vertices]), np.array(triangles), process=True)
    mesh.fix_normals()
    return mesh


def polygon(points):
    return bd.make_face(bd.Polyline(*points, close=True))


def prism_x(points_yz, x0, x1, rounding=0.0):
    plane = bd.Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    face = polygon(points_yz)
    if rounding:
        face = bd.fillet(face.vertices(), rounding)
    return bd.extrude(plane * face, amount=x1 - x0)


def prism_z(points_xy, z0, z1, rounding=0.0):
    face = polygon(points_xy)
    if rounding:
        face = bd.fillet(face.vertices(), rounding)
    return bd.Pos(0, 0, z0) * bd.extrude(face, amount=z1 - z0)


def smooth(points, passes=3):
    """Corner-cutting on an open polyline, end points kept."""
    points = [np.array(p, float) for p in points]
    for _ in range(passes):
        cut = [points[0]]
        for a, b in zip(points[:-1], points[1:]):
            cut += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        points = [*cut, points[-1]]
    return [tuple(p) for p in points]


def seam(body):
    """Thin raised line where the two half-shells of a part meet."""
    return bd.Pos(0, 0, 0.2) * (body & bd.Box(0.3, 400, 400))


def mirrored(points):
    return points + [(-x, y) for x, y in reversed(points)]


def box(x0, x1, y0, y1, z0, z1, edge=0.0):
    solid = bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)
    return bd.chamfer(solid.edges(), edge) if edge else solid


def rod(start, end, radius, inner=0.0):
    start, end = bd.Vector(*start), bd.Vector(*end)
    plane = bd.Plane(origin=start, z_dir=end - start)
    sketch = bd.Circle(radius)
    if inner:
        sketch -= bd.Circle(inner)
    return bd.extrude(plane * sketch, amount=(end - start).length)


def disc_x(x0, x1, y, z, radius, inner=0.0):
    return rod((x0, y, z), (x1, y, z), radius, inner)


def slotted_disc(x, outwards, y, z, radius, slot_deg=45.0, height=1.6):
    """Round pivot cover with the moulded screw slot seen on all the joints."""
    cover = disc_x(x, x + outwards * height, y, z, radius)
    slot = bd.Box(1.0, radius * 1.1, radius * 0.24)
    cut = bd.Pos(x + outwards * height, y, z) * bd.Rot(slot_deg, 0, 0) * slot
    return cover - cut


def tube_mesh(points, radius, sides=20, step=1.2, bc="natural"):
    points = np.array(points, dtype=float)
    chord = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    t = np.linspace(0, chord[-1], max(int(chord[-1] / step), 8))
    path = CubicSpline(chord, points, bc_type=bc)(t)
    return sweep(path, radius, sides)


def sweep(path, radius, sides):
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    normal = np.cross(tangent[0], [0.31, 0.22, 0.93])
    normal /= np.linalg.norm(normal)
    angles = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    rings = []
    for p, d in zip(path, tangent):
        normal = normal - d * (normal @ d)
        normal /= np.linalg.norm(normal)
        binormal = np.cross(d, normal)
        rings.append(p + radius * (np.cos(angles)[:, None] * normal + np.sin(angles)[:, None] * binormal))
    vertices = np.concatenate(rings + [path[[0]], path[[-1]]])
    count = len(path)
    faces = []
    for i in range(count - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            faces += [[a, b, b + sides], [a, b + sides, a + sides]]
    for j in range(sides):
        k = (j + 1) % sides
        faces.append([count * sides, k, j])
        faces.append([count * sides + 1, (count - 1) * sides + j, (count - 1) * sides + k])
    mesh = trimesh.Trimesh(vertices, np.array(faces), process=False)
    mesh.fix_normals()
    return mesh


def spring_mesh(start, end, radius, wire, turns):
    start, end = np.array(start, float), np.array(end, float)
    axis = end - start
    direction = axis / np.linalg.norm(axis)
    u = np.cross(direction, [0.0, 0.1, 1.0] if abs(direction[2]) < 0.9 else [1.0, 0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(direction, u)
    t = np.linspace(0, 1, int(turns * 18))
    phase = 2 * math.pi * turns * t
    path = start + np.outer(t, axis) + radius * (np.outer(np.cos(phase), u) + np.outer(np.sin(phase), v))
    return sweep(path, wire, 6)


def transform(translation=(0, 0, 0), heading=0.0, roll=0.0, pitch=0.0):
    tm = trimesh.transformations
    matrix = tm.translation_matrix(translation)
    matrix = matrix @ tm.rotation_matrix(math.radians(-heading), [0, 0, 1])
    matrix = matrix @ tm.rotation_matrix(math.radians(roll), [0, 1, 0])
    return matrix @ tm.rotation_matrix(math.radians(pitch), [1, 0, 0])


def place(parts, matrix):
    result = []
    for name, mesh in parts:
        copy = mesh.copy()
        copy.apply_transform(matrix)
        result.append((name, copy))
    return result


# ---- Hand frame E ----

ARM_OUTER = [(54.4, 0), (54.4, 98), (57.2, 99), (57.2, 106)] + smooth(
    [(54.2, 112), (55, 123), (51.5, 137), (50.8, 144), (55, 151), (62.2, 166), (66.5, 183), (64.6, 200),
     (57, 220), (52.5, 233), (46.5, 240), (38, 242)])
ARM_INNER = [(30, 242), (30, 229)] + smooth(
    [(37, 228), (45.5, 223), (49.5, 209), (51.6, 190), (49, 167), (41, 150), (38.4, 143)]) + [(38.4, 110), (44.4, 100), (44.4, 0)]
ARM_SIDE = [(0, 0), (0, 21.5), (62, 21)] + smooth(
    [(100, 24), (116, 22), (146, 14.5), (172, 12.5), (193, 8), (207, -2), (226, -12), (242, -15)]) + [
    (242, -27), (231, -27), (226, -20)] + smooth([(205, -17.5), (170, -10), (125, -2.5), (90, -1)])


def arms():
    side = prism_x(ARM_SIDE, -70, 70)
    outline = prism_z(ARM_OUTER + ARM_INNER, -40, 40)
    arm = outline & side
    return arm, bd.mirror(arm, about=bd.Plane.YZ)


def pylon(sign):
    """Support of the control cylinders: blue base and white cap (A10 / A16)."""
    base = prism_x([(105, 18), (111, 37), (143.5, 37), (146, 10), (120, 10)], 36.5, 51)
    cap = prism_x([(111.4, 37.2), (116.5, 50), (120, 52.5), (134, 52.5), (137.5, 50), (143, 37.2)], 36, 51.4)
    cap = bd.chamfer([e for e in cap.edges().filter_by(bd.Axis.Y)] + cap.edges().group_by(bd.Axis.Z)[-1], 2.2)
    cap -= prism_x([(123, 41), (123, 45.5), (126, 48), (129, 48), (129, 41)], 50.2, 53)
    solids = [base, cap]
    return solids if sign > 0 else [bd.mirror(s, about=bd.Plane.YZ) for s in solids]


def frame():
    solids = []
    right, left = arms()
    solids += [right, left]
    for sign in (1, -1):
        solids += pylon(sign)
        rail = prism_x([(2, 5.5), (2, 14), (96, 14), (96, 5.5)], 53.9, 54.8)
        teeth = bd.Pos(55.6, 0, 9.8) * bd.Box(2.2, 1.3, 7.2)
        rack = [bd.Pos(0, 4 + i * 2.75, 0) * teeth for i in range(33)]
        group = [rail] + rack
        marks = [box(48.6, 51.6, 20 + i * 9.5, 20.4 + i * 9.5, 20.4, 22.0) for i in range(7)]
        group += marks
        # Rear screw cap A6, side pivot cover A4 / A5, front boss.
        group.append(rod((43, 9, 25.5), (43, 9, 29), 4.2, 2.2))
        group.append(rod((43, 9, 21), (43, 9, 25.5), 4.2))
        group.append(slotted_disc(56.5, 1, 147, -1, 10.4, -50, 3.5))
        group.append(disc_x(52, 56.5, 147, -1, 9.4))
        group.append(prism_x([(139, -6), (131, -3), (131, 4), (139, 7)], 54, 58.5, 1.5))
        group.append(rod((43.8, 228, -20), (43.8, 228, -13.2), 9.2))
        # Rear gusset and crossbeam lugs.
        group.append(prism_z([(44.6, 40), (44.6, 56), (36, 44), (33, 44), (33, 40)], 2, 12))
        for x in (11.5, 33.0):
            group.append(prism_x([(18, 2), (18, 16), (36, 16), (44, 13), (46, 8), (44, 3), (36, 2)], x - 2.6, x + 2.6))
        solids += group if sign > 0 else [bd.mirror(s, about=bd.Plane.YZ) for s in group]

    # Rear bar, slightly arched, with the strap slot.
    top = [(-44.6, 21), (-32, 22.5), (-16, 25), (0, 25.6), (16, 25), (32, 22.5), (44.6, 21)]
    plane = bd.Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    bar_face = polygon([(x, z) for x, z in top] + [(44.6, 6), (24, 10), (-24, 10), (-44.6, 6)])
    bar = bd.extrude(plane * bar_face, amount=-18)
    bar -= box(-9, 9, -1, 4, 18, 30)
    solids.append(bar)
    for x in (-21.5, 21.5):
        solids.append(box(x - 0.3, x + 0.3, 0.2, 17.8, 23.5, 24.9))
    solids.append(rod((-36, 41, 8), (36, 41, 8), 2.0))

    # Mid beam with the pivots of the finger levers (B5).
    solids.append(box(-38.6, 38.6, 108, 114, 8, 23, 1.2))
    solids.append(rod((-38.4, 134, 8), (38.4, 134, 8), 2.0))
    for x in (-32, -10.8, 10.8, 32):
        solids.append(prism_x([(113, 8), (113, 20), (128, 17), (138, 12), (138, 4), (128, 3)], x - 4.5, x + 4.5))

    # Hub, its lateral arms, and the front tower holding the finger assembly.
    tower = prism_z(
        [(-22.3, 178), (-18, 192), (-17.5, 227), (-11.5, 227), (-11.5, 204), (11.5, 204),
         (11.5, 227), (17.5, 227), (18, 192), (22.3, 178), (21, 168), (14, 158), (-14, 158), (-21, 168)], -16, 25.5)
    hub = rod((0, 177, 8), (0, 177, 25.5), 22.4)
    solids.append(tower + hub)
    for sign in (1, -1):
        solids.append(rod((sign * 19, 172, 8), (sign * 49, 162, 4), 6.6))
        solids.append(rod((sign * 43, 164, 4.8), (sign * 51, 161.4, 3.7), 8.4))

    # Front crossbar and the three thumb slots (left, claw, right).
    solids.append(box(-40, 40, 230, 241.5, -28.0, -17.4, 1.0))
    for x in (-33.6, 0, 33.6):
        slot = box(x - 13, x + 13, 181, 243.5, -30.5, -22) - box(x - 9.5, x + 9.5, 186, 234, -32, -20)
        solids.append(slot)
    return [("frame", to_mesh(s)) for s in solids]


def extension_drive():
    """Cover A8, knob D16 with its toothed wheel, gear sector D15 and arms A12 / A13."""
    cover = prism_z(
        [(-21.5, 180), (-12, 196), (-10.5, 226), (-5.5, 226), (-6.5, 205), (6.5, 205), (5.5, 226), (10.5, 226),
         (12, 196), (21.5, 180), (21.5, 168), (15, 157), (10, 151), (-10, 151), (-15, 157), (-21.5, 168)], 25.8, 29.2)
    x, y = KNOB
    solids = [cover, rod((x, y, 29.3), (x, y, 32.5), 18.2)]
    for i in range(44):
        a = 2 * math.pi * i / 44
        tooth = bd.Pos(x, y, 31) * bd.Rot(0, 0, math.degrees(a)) * bd.Pos(18.6, 0, 0) * bd.Box(1.8, 1.1, 3)
        solids.append(tooth)
    knob = rod((x, y, 33), (x, y, 42), 20.5)
    knob = bd.chamfer(knob.edges().group_by(bd.Axis.Z)[-1], 2.2)
    for i in range(60):
        a = 360 * i / 60
        knob -= bd.Pos(x, y, 36) * bd.Rot(0, 0, a) * bd.Pos(20.6, 0, 0) * bd.Box(0.9, 0.9, 5.4)
    ring = bd.Circle(13.2) - bd.Circle(11.6)
    ring -= bd.Rectangle(5.5, 40)
    knob -= bd.Pos(x, y, 41.5) * bd.extrude(ring, amount=1)
    for dx, sketch in ((-6, bd.Rectangle(5, 1.3) + bd.Rectangle(1.3, 5)), (6, bd.Rectangle(1.3, 5))):
        knob -= bd.Pos(x + dx, y, 41.5) * bd.extrude(sketch, amount=1)
    solids.append(knob)
    for sign in (1, -1):
        wing = prism_z([(43, 171), (48, 176), (46, 181), (30, 193), (17, 208), (12, 206), (14, 196), (27, 186), (38, 173)], 17, 22.5)
        wing = wing + rod((44, 176, 15), (44, 176, 24.5), 6.0) - rod((44, 176, 20), (44, 176, 26), 3.2)
        wing -= bd.Pos(31, 189, 22) * bd.Rot(0, 0, -42) * bd.Box(7, 2, 2)
        stub = rod((30, 190.5, 18.5), (46, 195, 14.5), 2.6)
        for s in (wing, stub):
            solids.append(s if sign > 0 else bd.mirror(s, about=bd.Plane.YZ))
    return [("drive", to_mesh(s)) for s in solids]


def gear_sector():
    """Gear sector D15 driven by the worm B4 under the knob; turns with the finger assembly."""
    y, z = LIFT_AXIS
    points = [(y - 3, z)]
    for i in range(37):
        a = math.radians(20 + 150 * i / 36)
        radius = 17.0 if i % 2 else 14.6
        points.append((y + radius * math.cos(a), z + radius * math.sin(a)))
    sector = prism_x(points + [(y - 8, z - 4)], -3, 3)
    return [("gear", to_mesh(sector)), ("gear", to_mesh(disc_x(-18, 18, y, z, 3.0)))]


# ---- Control side: cylinders G1, levers B5 / B7, push rods D4, finger rings ----

def lever(points, width, half):
    """Flat truss lever following a polyline in the YZ plane."""
    points = np.array(points, float)
    solids = []
    for a, b in zip(points[:-1], points[1:]):
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([-d[1], d[0]]) * width / 2
        solids.append(prism_x([tuple(a + n), tuple(b + n), tuple(b - n), tuple(a - n)], -half, half))
    for p in points:
        solids.append(disc_x(-half, half, p[0], p[1], width / 2))
    fused = solids[0]
    for s in solids[1:]:
        fused = fused + s
    for a, b in zip(points[:-1], points[1:]):
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([-d[1], d[0]])
        length = np.linalg.norm(b - a)
        inset = width / 2 - 1.1
        cells = max(int(length / (width * 1.15)), 1)
        cell = length / cells
        for i in range(cells):
            p, q = a + d * (i * cell + 0.6), a + d * ((i + 1) * cell - 0.6)
            for tri in ([p + n * inset, q + n * inset, p - n * inset], [q - n * inset, q + n * inset, p - n * inset]):
                c = sum(tri) / 3
                tri = [tuple(c + (t - c) * 0.74) for t in tri]
                for x0 in (-half - 0.1, half - 0.7):
                    fused -= prism_x(tri, x0, x0 + 0.8)
    return fused


def control_line():
    """One master cylinder G1 and its lever train, centred on X = 0."""
    z = G1_AXIS_Z
    solids = [
        rod((0, 85, z), (0, 125, z), G1_R),
        rod((0, 125, z), (0, 128, z), 4.2),
        rod((0, 128, z), (0, 138, z), 1.9),
        rod((0, 132, z), (0, 138.5, z), 2.5),
        disc_x(-9.0, 9.0, 127.5, z - 1.5, 2.0),
        box(-8.6, 8.6, 79, 85.4, z - 6.8, z + 6.8, 1.3),
        box(-3.2, 3.2, 80.5, 84, z + 6.5, z + 8.4, 0.5),
        box(-3.2, 3.2, 80.5, 84, z - 8.4, z - 6.5, 0.5),
        rod((0, 30, z), (0, 80, z), 2.5),
        box(-5.2, 5.2, 31.5, 34.5, z - 3.2, z + 3.2, 0.6),
    ]
    for x0, x1 in ((-7.2, -4.2), (4.2, 7.2)):
        solids.append(disc_x(x0, x1, 27, z, 6.7))
    solids.append(disc_x(-7.2, 7.2, 27, z, 2.0))
    solids.append(lever([(41, 8), (34.5, 28.5), (27, 49)], 7.0, 3.4))
    solids.append(disc_x(-4.0, 4.0, 41, 8, 5.6, 2.1))
    # B5: pivot on the mid beam, knee, then down to the finger ring.
    solids.append(lever([(131, 31), (134, 8), (146, -10), (171, -44)], 7.0, 3.0))
    # D4 push rod: two flanges tapering from the clevises.
    for sign in (1, -1):
        rail = prism_z([(6.2, 30), (6.2, 43), (4.8, 56), (3.6, 60), (3.6, 108), (4.8, 112), (6.2, 121), (6.2, 135),
                        (4.4, 135), (4.4, 121), (2.2, 108), (2.2, 60), (4.4, 43), (4.4, 30)], 26.2, 33.2)
        solids.append(rail if sign > 0 else bd.mirror(rail, about=bd.Plane.YZ))
    for y in (46, 58, 74, 90, 106, 118):
        solids.append(box(-4.4, 4.4, y, y + 1.6, 27, 32.4))
    solids += [disc_x(-6.4, 6.4, 34.5, 29.3, 2.1), disc_x(-6.4, 6.4, 131, 30.5, 2.1)]
    parts = [("control", to_mesh(s)) for s in solids]
    parts.append(("spring", spring_mesh((0, 35, z), (0, 79, z), 4.1, 0.55, 17)))
    return parts


def finger_ring(kind):
    """Finger control rings D17 (closed), C6 and F10 (open hooks), at the bottom of the B5 levers."""
    ring = bd.Circle(13.0) - bd.Circle(10.4)
    solids = []
    if kind != "closed":
        ring -= bd.Pos(8 if kind == "hook_right" else -8, -13) * bd.Rectangle(16, 14)
    solids.append(bd.Pos(0, 139, -44.6) * bd.extrude(ring, amount=5))
    solids.append(box(-6.2, 6.2, 150.5, 176, -46.5, -38.5, 0.8) - box(-3.6, 3.6, 162, 173, -50, -30))
    if kind == "hook_right":
        hook = bd.Pos(16, 121) * (bd.Circle(11.5) - bd.Circle(9.0)) - bd.Pos(8, 110) * bd.Rectangle(22, 16)
        solids.append(bd.Pos(0, 0, -44.2) * bd.extrude(hook, amount=4.2))
    return [("ring", to_mesh(s)) for s in solids]


def control_side():
    parts = []
    single = control_line()
    for x in CONTROL_X:
        parts += place(single, transform((x, 0, 0)))
    for x, kind in zip(CONTROL_X, ("hook_left", "closed", "hook_right")):
        parts += place(finger_ring(kind), transform((x, 0, 0)))
    bar = [box(-36.4, 36.4, 120, 133, 37.2, 43.5, 0.8)]
    for x in (-32.6, -10.85, 10.85, 32.6):
        bar.append(prism_x([(119, 43), (119, 48), (123, 53), (131, 53), (134, 48), (134, 43)], x - 2.4, x + 2.4))
    parts += [("bar", to_mesh(s)) for s in bar]
    return parts


# ---- Fingers ----

def slave_cylinder():
    """G3 in its own frame: axis along +Y, clevis pin at the origin, hook at y = 47."""
    solids = [
        rod((0, 0.5, 0), (0, 33, 0), G3_R),
        disc_x(-11.4, 11.4, 1, -2, 2.1),
        rod((0, 4.4, 8), (0, 4.4, 14), 2.0),
        rod((0, 4.4, 14), (0, 4.4, 20), 2.6),
        box(-12.2, 12.2, 33.2, 41.5, -10.4, 10.4, 2.4),
        box(-9.5, -5.5, 35, 40, 10.2, 12, 0.6),
        box(5.5, 9.5, 35, 40, 10.2, 12, 0.6),
        rod((0, 41, 0), (0, 47, 0), 2.6),
        disc_x(-3.0, 3.0, 48, 0, 4.2, 1.9),
    ]
    for y in (10, 12.2):
        solids.append(rod((0, y, 0), (0, y + 0.7, 0), G3_R + 0.25))
    return [("cylinder", to_mesh(s)) for s in solids]


def finger_base():
    """A3 / A11 / A14: two side plates around G3, and the neck carrying the first joint."""
    plate = [(-24, -8), (-24, 5.5), (-34, 16.5), (-46, 17.5), (-58, 6), (-58, 0), (-51, -8)]
    solids = []
    for sign in (1, -1):
        wing = prism_x(plate, 12.6, 16.6)
        outer = wing.faces().sort_by(bd.Axis.X)[-1]
        wing = bd.chamfer(outer.edges(), 1.8)
        solids.append(wing if sign > 0 else bd.mirror(wing, about=bd.Plane.YZ))
    solids.append(prism_x([(-52, -10), (-52, -3), (-28, -2), (-8, 3), (3, 4), (5, 0), (3, -5), (-10, -9), (-28, -12)], -12.4, 12.4))
    solids.append(disc_x(-11, 11, 0, 0, 5.0))
    return [("base", to_mesh(s)) for s in solids]


def proximal_link():
    side = [(-11.4, 17), (-8, 19), (0, 19.2), (9, 15.6), (40.5, 11), (49.5, 6.6), (53, 0), (62, -2), (66, -5), (64, -9),
            (57, -10), (43, -8.4), (9, -10), (0, -10.3), (-7, -7), (-10.5, 4)]
    side = [(y, z * 0.95) for y, z in side]
    plan = mirrored([(-13.2, -14), (-13.2, 8), (-14, 22), (-12.4, 35), (-7.4, 46), (-7.4, 68)])
    body = prism_x(side, -20, 20) & prism_z(plan, -30, 30)
    crest = [e for e in body.edges() if e.center().Z > 9.5 and abs(e.center().X) > 8]
    try:
        body = bd.chamfer(crest, 2.2)
    except Exception:
        pass
    slot = prism_z([(-2.2, 38), (2.2, 38), (3.6, 20), (3.6, 12), (2.4, 4), (-2.4, 4), (-3.6, 12), (-3.6, 20)], -30, 30)
    window = prism_x([(27, -1.5), (39, 6), (44, 0.6), (39, -2.6)], -20, 20)
    rear = box(-8, 8, -20, 6, -20, 13.5)
    front = box(-3, 3, 52, 70, -20, 20)
    body = body - slot - window - rear - front
    solids = [body, seam(body)]
    for sign in (1, -1):
        solids.append(slotted_disc(sign * 13.2, sign, 0, 0, 9.0, 40 , 2.2))
        solids.append(disc_x(sign * 5, sign * 9.6, 48, -4, 4.0))
        solids.append(disc_x(sign * 9.5, sign * 9.9, 48, -4, 2.0))
    solids.append(disc_x(-8.2, 8.2, -6, 14, 2.0))
    # D12 link seen through the slot.
    solids.append(prism_x([(8, 2), (20, 6.5), (40, 2), (58, -4), (58, -8), (40, -3), (20, 1.5), (8, -3)], -1.8, 1.8))
    return [("proximal", to_mesh(s)) for s in solids]


def medial_link():
    side = [(-9, -1), (-8, 6), (-1, 9.2), (11, 9), (22, 6.2), (32, 4), (34, 0), (31, -4.6), (20, -9.5), (6, -10), (-5, -7.4)]
    plan = mirrored([(-10, -12), (-11.4, 5), (-9.2, 25), (-8.4, 40)])
    body = prism_x(side, -20, 20) & prism_z(plan, -30, 30)
    try:
        body = bd.chamfer([e for e in body.edges() if e.center().Z > 4 and abs(e.center().X) > 6], 1.8)
    except Exception:
        pass
    body = body - box(-2.6, 2.6, 12, 40, -4, 20)
    solids = [body, seam(body)]
    for sign in (1, -1):
        solids.append(disc_x(sign * 10.2, sign * 11.6, 0, 0, 6.0))
        solids.append(disc_x(sign * 11.5, sign * 12.0, 0, 0, 2.6, 1.4))
    solids.append(rod((-6.2, 29, 0), (6.2, 29, 0), 4.6))
    return [("medial", to_mesh(s)) for s in solids]


def distal_link():
    """D10 / D11 shells, foam pads P7 on the gripping side, and the two F2 inserts."""
    side = [(-4, 5.2), (10, 6.6), (42, 6.0)] + smooth([(44, 3.8), (41, -4.2), (34, -9.8), (24, -12.6), (13, -12.4), (6, -8.4), (0, -5.2), (-4, -3)])
    plan = mirrored([(-9, -6)] + smooth([(-9, 30), (-9, 38), (-7, 43), (-3, 44.5)]))
    shell = prism_x(side, -20, 20) & prism_z(plan, -30, 30)
    solids = [shell, seam(shell)]
    for sign in (1, -1):
        solids.append(disc_x(sign * 7, sign * 11, 0, 0, 4.8))
        solids.append(prism_x([(9, 0), (14, 4), (19, 3), (19, -4), (12, -5)], *sorted((sign * 8.6, sign * 10.0))))
        for y, z in ((24, -7.2), (30, -5.8), (36, -3.0)):
            solids.append(disc_x(sign * 8.8, sign * 9.5, y, z, 1.2))
    pad = [(44.5, 5.2), (46.4, 4.6)] + smooth([(44.6, -4.6), (36, -12), (24.4, -15.2), (12.2, -15)]) + [(9.4, -12.4)] + smooth(
        [(13, -12.2), (24, -12.4), (34, -9.6), (41, -4)])
    foam_plan = mirrored([(-12, 4)] + smooth([(-12, 32), (-12, 41), (-8, 46), (-3, 47)]))
    foam = prism_x(pad, -20, 20) & prism_z(foam_plan, -30, 30)
    rim_plan = prism_z(mirrored([(-11.4, 20)] + smooth([(-11.4, 32), (-11.4, 41), (-7.6, 45.4), (-3, 46)])), 1.5, 4.2)
    solids += [foam, rim_plan]
    return [("distal", to_mesh(s)) for s in solids]


def finger(pivot, heading, angles, lift=0.0):
    root = transform(pivot, heading)
    if lift:
        axis = np.array([0, *LIFT_AXIS])
        turn = trimesh.transformations.rotation_matrix(math.radians(lift), [1, 0, 0], axis)
        root = turn @ root
    parts = place(finger_base(), root)
    parts += place(slave_cylinder(), root @ transform((0, -54, 13)))
    a, b, c = angles
    first = root @ transform(pitch=a)
    parts += place(proximal_link(), first)
    second = root @ transform((0, PROXIMAL * math.cos(math.radians(a)), PROXIMAL * math.sin(math.radians(a))) , pitch=b)
    second = second @ transform((0, 0, -2))
    parts += place(medial_link(), second)
    tip_joint = second @ transform((0, MEDIAL, 0))
    third = tip_joint @ transform(pitch=c - b)
    parts += place(distal_link(), third)
    points = {
        "mcp": root[:3, 3].tolist(),
        "pip": second[:3, 3].tolist(),
        "dip": third[:3, 3].tolist(),
        "tip": (third @ [0, 40, 6, 1])[:3].tolist(),
        "slave": (root @ [0, -34, 22, 1])[:3].tolist(),
        "nozzle": (root @ [0, -49.6, 33, 1])[:3].tolist(),
        "spread": (root @ [0, -50, 0, 1])[:3].tolist(),
    }
    return parts, points


def spread_switches():
    """C4 / C5 blocks and wheels F18 / C10 that set the spread and tilt of the outer fingers."""
    solids = []
    for sign in (1, -1):
        x0, x1 = sorted((sign * 16.5, sign * 28))
        block = box(x0, x1, 244, 262, 8, 23, 2.0)
        plate = box(x0 + 0.6, x1 - 0.6, 238.5, 243.8, 7, 20, 0.8)
        wheel = rod((sign * 23, 253, -12), (sign * 23, 253, 4), 9.0)
        solids += [block, plate, wheel, rod((sign * 23, 253, -15), (sign * 23, 253, -12), 5.5)]
    return [("switch", to_mesh(s)) for s in solids]


# ---- Thumb ----

def side_px(x, y):
    """Converts a point read on the side drawing of the manual (p. 43, 300 dpi crop) to (Y, Z)."""
    return ((1136 - x) / 2.52, (252 - y) / 2.52)


def thumb():
    def outline(*points):
        return [side_px(*p) for p in points]

    solids = []
    neck = prism_x(outline((560, 327), (607, 327), (607, 377), (632, 377), (632, 440), (578, 446), (560, 438), (550, 420), (550, 390), (560, 385)), -11, 11)
    solids.append(neck)
    pad = prism_x(outline((528, 332), (536, 322), (559, 322), (559, 383), (528, 383)), -12, 12)
    solids.append(bd.chamfer(pad.edges().filter_by(bd.Axis.X), 0.8))
    solids.append(prism_x(outline((521, 347), (528, 347), (528, 370), (521, 370)), -8, 8))
    solids.append(prism_x(outline((607, 328), (652, 328), (652, 345), (635, 363), (607, 363)), -8, 8))
    solids.append(prism_x(outline((652, 330), (668, 322), (683, 322), (683, 332), (678, 332), (678, 327), (670, 327), (655, 340)), -5, 5))
    arch = prism_x(outline((632, 392), (660, 399), (680, 418), (686, 436), (680, 462), (664, 458), (669, 440), (664, 424), (652, 411), (632, 404)), -4, 4)
    solids.append(arch)
    link = outline((578, 420), (604, 411), (626, 424), (634, 440), (661, 447), (660, 478), (642, 487), (624, 480), (592, 474), (548, 508), (528, 520), (512, 505), (530, 488), (568, 446))
    for x0, x1 in ((-13.5, -11.2), (11.2, 13.5)):
        solids.append(prism_x(link, x0, x1))
    y, z = side_px(604, 438)
    y2, z2 = side_px(641, 472)
    knuckle_y, knuckle_z = side_px(522, 520)
    for sign in (1, -1):
        cover = disc_x(sign * 13.5, sign * 15.6, y, z, 10.2)
        yc, zc = side_px(604, 448)
        cover -= disc_x(sign * 14.8, sign * 16, yc, zc, 2.6)
        yc, zc = side_px(604, 426)
        cover -= disc_x(sign * 14.8, sign * 16, yc, zc, 1.8)
        solids.append(cover)
        solids.append(disc_x(sign * 13.4, sign * 14.8, y2, z2, 4.2, 2.0))
        solids.append(slotted_disc(sign * 13.8, sign, knuckle_y, knuckle_z, 9.8, -45, 2.2))
    solids.append(disc_x(-13, 13, y2, z2, 2.0))
    b_link = outline((440, 506), (500, 502), (522, 496), (546, 512), (580, 566), (558, 581), (540, 573), (437, 558), (408, 556), (401, 540), (415, 520))
    body = prism_x(b_link, -13.6, 13.6)
    body -= prism_x(outline((452, 517), (478, 514), (480, 528), (470, 538), (450, 538)), -20, 20)
    heel_inner = prism_x(outline((512, 508), (548, 520), (576, 566), (552, 590), (512, 560)), -10.8, 10.8)
    solids.append(body - heel_inner)
    joint_y, joint_z = side_px(416, 533)
    for sign in (1, -1):
        solids.append(disc_x(sign * 9, sign * 14.6, joint_y, joint_z, 6.6))
    tip = smooth(outline((286, 511), (293, 499), (325, 482), (368, 480), (400, 490))) + outline((446, 512), (432, 528), (414, 548), (398, 538), (352, 528), (287, 516))
    solids.append(prism_x(tip, -9.5, 9.5))
    foam = smooth(outline((289, 500), (322, 477), (368, 474), (403, 485))) + smooth(outline((403, 491), (368, 481), (325, 484), (295, 502)))
    foam_plan = prism_z(mirrored([(-12.2, 286)] + smooth([(-12.2, 324), (-12.2, 333), (-8, 339), (-3, 340)])), -130, -80)
    solids.append(prism_x(foam, -13, 13) & foam_plan)
    rim = outline((280, 510), (286, 511), (352, 527), (400, 538), (399, 544), (351, 536), (281, 520))
    rim_plan = prism_z(mirrored([(-11.6, 286)] + smooth([(-11.6, 326), (-11.6, 334), (-7.6, 339.5), (-3, 340.5)])), -130, -80)
    solids.append(prism_x(rim, -13, 13) & rim_plan)
    for sign in (1, -1):
        insert = prism_x(outline((348, 522), (364, 508), (374, 516), (374, 536), (348, 532)), *sorted((sign * 9.2, sign * 10.6)))
        solids.append(insert)
    parts = [("thumb", to_mesh(s)) for s in solids]

    pitch = math.degrees(math.atan2(side_px(586, 515)[1] - side_px(643, 468)[1], side_px(586, 515)[0] - side_px(643, 468)[0]))
    cylinder = transform((0, y2, z2), pitch=pitch)
    flipped = cylinder @ transform(roll=180)
    parts += place(slave_cylinder(), flipped)
    points = {
        "thumb_pivot": [0, y, z],
        "thumb_knuckle": [0, knuckle_y, knuckle_z],
        "thumb_joint": [0, joint_y, joint_z],
        "thumb_tip": [-9, *side_px(330, 505)],
        "thumb_slave": [0, *side_px(618, 515)],
        "thumb_nozzle": (flipped @ [0, 4.4, 20, 1])[:3].tolist(),
        "thumb_mount": [-12, *side_px(545, 352)],
    }
    return parts, points


def thumb_placement(rotation):
    """Rotation of the thumb about its longitudinal axis: 0 under the hand, 90 to the side."""
    tm = trimesh.transformations
    axis_point = [THUMB_X, 0, THUMB_AXIS_Z]
    turn = tm.rotation_matrix(math.radians(rotation), [0, 1, 0], axis_point)
    return turn @ tm.translation_matrix([THUMB_X, 0, 0])


# ---- Palm rest ----

def palm_rest(centre_y=78.0):
    solids = []
    for sign in (1, -1):
        group = []
        upright = prism_x([(-19, 4), (-19, 18), (-16, 22), (14, 22), (18, 18), (18, 6), (15, -2), (15, -8), (-15, -8), (-15, -2)], 57.4, 66.5)
        group.append(bd.chamfer(upright.faces().sort_by(bd.Axis.X)[-1].edges(), 1.6))
        group.append(box(47, 66, -18.5, 17.5, 22.2, 26, 0.9))
        group.append(prism_x([(-13, -8), (15, -8), (13, -30), (19, -55), (-3, -56), (-9, -36)], 56, 62))
        plate = prism_x([(-12, -7), (15.5, -7), (14, -30), (20, -54), (-1, -55), (-7, -36)], 62.1, 70)
        plate = bd.chamfer(plate.faces().sort_by(bd.Axis.X)[-1].edges(), 2.0)
        plate -= box(66, 72, -4, 4, -24, -16)
        group.append(plate)
        group.append(disc_x(69.5, 71, 3, -33, 2.8, 1.2))
        group.append(disc_x(69.5, 71, 6, -48, 2.8, 1.2))
        group.append(disc_x(69.5, 72.5, 8, -20, 3.4))
        for i in range(4):
            group.append(rod((64 + i * 2.1, -10.5, -19.5), (65.1 + i * 2.1, -10.5, -19.5), 5.4))
        lock = prism_z([(57.5, -24), (66, -24), (71, -27), (77, -27), (77, -17), (67, -6), (67, 14), (63, 14)], 7, 14)
        group.append(lock)
        solids += group if sign > 0 else [bd.mirror(s, about=bd.Plane.YZ) for s in group]

    # Saddle: an arched band widening towards the wrist in the middle, black pad over yellow shell.
    rows = []
    xs = np.linspace(-58, 58, 41)
    for x in xs:
        k = math.exp(-((x / 26.0) ** 2))
        rear = -8 - 32 * k
        front = 18 - 3.0 * k
        height = -54 + 7.0 * math.cos(x / 58 * math.pi / 2) ** 2
        rows.append((x, rear, front, height))
    parts = [("palm", to_mesh(s)) for s in solids]
    for top, bottom in ((1.6, -1.6), (-1.9, -4.4)):
        vertices, faces = [], []
        shrink = 0.0 if top > 0 else 1.2
        for x, rear, front, height in rows:
            sag = -2.5
            vertices += [(x, rear + shrink, height + top + sag), (x, front - shrink, height + top),
                         (x, front - shrink, height + bottom), (x, rear + shrink, height + bottom + sag)]
        for i in range(len(rows) - 1):
            for j in range(4):
                a, b = 4 * i + j, 4 * i + (j + 1) % 4
                faces += [[a, b, b + 4], [a, b + 4, a + 4]]
        last = 4 * (len(rows) - 1)
        faces += [[0, 2, 1], [0, 3, 2], [last, last + 1, last + 2], [last, last + 2, last + 3]]
        mesh = trimesh.Trimesh(np.array(vertices), np.array(faces), process=True)
        mesh.fix_normals()
        parts.append(("palm", mesh))

    # Side rails F17 (large) and F19 (small).
    for solid in (box(38, 43, -32, 26, -34, -5, 1.0), box(-43, -38, -4, 28, -34, -5, 1.0),
                  rod((43, 2, -20), (57, 2, -20), 3.0), rod((-57, 12, -20), (-43, 12, -20), 3.0)):
        parts.append(("rail", to_mesh(solid)))

    # G2 cylinder and the thumb control ring A7, under the saddle.
    tail, head = np.array([30, -4, -64.0]), np.array([-26, 16, -64.0])
    d = (head - tail) / np.linalg.norm(head - tail)
    s = lambda t: tuple(tail + d * t)
    ring_centre = tail + d * 92
    for solid in (
        rod(s(2), s(26), 3.2), rod(s(26), s(50), G2_R), rod(s(50), s(57), G2_R + 2.2),
        rod(s(57), s(80), 2.8), rod(s(6), s(8.5), 6.0), rod(s(30), tuple(tail + d * 30 + np.array([0, 11, 0])), 2.4),
        bd.Pos(*ring_centre) * bd.Torus(12.6, 2.0),
    ):
        parts.append(("g2", to_mesh(solid)))
    parts = place(parts, transform((0, centre_y, 0)))
    nozzle = (tail + d * 30 + np.array([0, 11, 0]) + np.array([0, centre_y, 0])).tolist()
    points = {
        "palm": [-20, centre_y - 10, -50],
        "palm_upright": [-70, centre_y, -30],
        "lock": [-77, centre_y - 22, 10],
        "thumb_ring": (ring_centre + np.array([0, centre_y, 0]) + d * 12.6).tolist(),
        "g2_nozzle": nozzle,
    }
    return parts, points


# ---- Tubes and assembly ----

def finger_tubes(points):
    tubes = []
    for (name, _), x in zip(FINGERS.items(), CONTROL_X):
        nx, ny, nz = points[name]["nozzle"]
        top = 61 if name == "middle" else 57
        tubes.append(tube_mesh([
            (nx, ny, nz - 5), (nx, ny, nz + 4), (nx * 0.93, ny - 4, (nz + top) / 2 + 5), (nx * 0.78 + x * 0.22, ny - 16, top),
            (nx * 0.3 + x * 0.7, ny - 36, top + 0.6), (x, 172, 57.5), (x, 152, 52.4), (x, 141, G1_AXIS_Z + 0.3), (x, 134, G1_AXIS_Z),
        ], TUBE_R))
    return [("tube", t) for t in tubes]


def thumb_tube(matrix, nozzle, g2_nozzle):
    local = [(0, *side_px(*p)) for p in ((690, 530), (712, 547), (727, 540), (716, 514), (688, 482), (683, 445))]
    start = (matrix @ [*nozzle, 1])[:3]
    back = np.array(nozzle) + np.array([0, 1.0, 1.4]) * 2
    head = [start] + [(matrix @ [*p, 1])[:3] for p in local]
    guide = [(-58, 180, -38), (-69, 162, -20), (-71, 144, -18), (-66, 133, -36), (-52, 128, -52), (-32, 124, -61),
             (-10, 118, -64), (g2_nozzle[0] - 3, g2_nozzle[1] + 9, -64)]
    return [("tube", tube_mesh(head + [np.array(p, float) for p in guide] + [np.array(g2_nozzle)], TUBE_R))]


def build(thumb_rotation):
    """Full assembly as named groups of meshes, plus the anchor points."""
    groups = {"frame": frame(), "drive": extension_drive(), "control": control_side(), "switches": spread_switches()}
    fingers, points = [], {}
    finger_points = {}
    for name, (pivot, heading) in FINGERS.items():
        parts, anchors = finger(pivot, heading, OPEN_ANGLES)
        fingers += parts
        finger_points[name] = anchors
        points.update({f"{name}_{key}": value for key, value in anchors.items()})
    groups["fingers"] = fingers + gear_sector()
    thumb_parts, thumb_points = thumb()
    matrix = thumb_placement(thumb_rotation)
    groups["thumb"] = place(thumb_parts, matrix)
    points.update({name: (matrix @ [*p, 1])[:3].tolist() for name, p in thumb_points.items()})
    palm_parts, palm_points = palm_rest()
    groups["palm"] = palm_parts
    points.update(palm_points)
    groups["tubes"] = finger_tubes(finger_points) + thumb_tube(matrix, thumb_points["thumb_nozzle"], palm_points["g2_nozzle"])
    points.update({
        "knob": [KNOB[0] - 8, KNOB[1], 42], "knob_centre": [*KNOB, 42],
        "gear": [0, LIFT_AXIS[0] - 4, LIFT_AXIS[1] + 16], "lift_axis": [0, *LIFT_AXIS],
        "master": [CONTROL_X[2], 104, G1_AXIS_Z + G1_R], "spring": [CONTROL_X[2], 55, G1_AXIS_Z + 4],
        "push_rod": [CONTROL_X[0], 74, 32], "finger_ring": [CONTROL_X[0] - 10, 147, -42], "ring_closed": [0, 128, -42],
        "frame_arm": [-64, 186, 2], "thumb_hose": [-58, 180, -38], "rail_end": [-54.4, 6, 16], "rail": [-55, 45, 10], "rear": [0, 0, 0], "cap": [-51, 127, 44],
        "tube": [CONTROL_X[0], 172, 59.5], "thumb_axis": [THUMB_X, 211, THUMB_AXIS_Z],
        "switch": [-22, 253, 23], "hub_side": [0, 177, 0],
        "width_a": [-65.2, 183, 0], "width_b": [65.2, 183, 0],
    })
    return groups, points


def lifted_fingers(lift):
    parts = []
    for name in ("middle",):
        pivot, heading = FINGERS[name]
        parts += finger(pivot, heading, OPEN_ANGLES, lift)[0]
    return parts


def main(config_path, output_path):
    config = json.loads(Path(config_path).read_text())
    ctx = moderngl.create_standalone_context()
    output = {}
    for scene_name, scene in config["scenes"].items():
        if scene.get("only") == "lifted":
            groups, points = {"fingers": lifted_fingers(scene["lift"])}, {}
        elif scene.get("only") == "thumb":
            parts, _ = thumb()
            groups, points = {"thumb": place(parts, thumb_placement(scene["thumb_rotation"]))}, {}
        else:
            groups, points = build(scene["thumb_rotation"])
        parts = [part for group in groups.values() for part in group]
        output[scene_name] = {"views": {}}
        for view_name, view in scene["views"].items():
            result = render_view(ctx, parts, view["direction"], view["up"])
            projection = np.array(result["projection"])
            result["joints_2d"] = {name: (np.array(p) @ projection.T)[:2].tolist() for name, p in points.items()}
            output[scene_name]["views"][view_name] = result
            print(scene_name, view_name, {k: len(v) for k, v in result["lines"].items()}, flush=True)
    Path(output_path).write_text(json.dumps(output))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
