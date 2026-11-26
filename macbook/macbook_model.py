"""Parametric model of the MacBook Air 13" M4 (2025) and hidden-line rendering of its views.

Overall dimensions come from Apple's spec sheet (304.1 x 215 x 11.3 mm). Key pitch, port
positions and display layout are estimated from photos. The solids are built with build123d,
tessellated, then rendered with the hidden-line engine of scripts/so101_lines.py.
"""

import json
import math
import sys
from pathlib import Path

import build123d as bd
import moderngl
import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from so101_lines import render_view  # noqa: E402

WIDTH = 304.1
DEPTH = 215.0
BASE_H = 7.3
LID_T = 3.5
FOOT_H = 0.5
PLAN_RADIUS = 11.0

KEY_PITCH = 18.8
KEY_GAP = 2.4
FN_ROW_H = 0.8
KEYBOARD_TOP = DEPTH / 2 - 9.0
WELL_DEPTH = 0.8
KEY_H = 0.6

TRACKPAD_W, TRACKPAD_D = 134.0, 80.0
TRACKPAD_FRONT = 9.0

DISPLAY_W, DISPLAY_H = 289.6, 188.2
DISPLAY_TOP_BEZEL = 5.5
NOTCH_W, NOTCH_H = 31.5, 6.0

PORT_Z = 4.0
MAGSAFE = (19.5, 14.6, 3.6)
THUNDERBOLT = [(38.0, 8.4, 2.6), (51.0, 8.4, 2.6)]
JACK = (19.5, 3.5)

# ISO (French AZERTY) layout, widths in key units. Rows from the rear (function row) to the front.
ROWS = [
    [1.5] + [1.0] * 12 + [1.0],
    [1.0] * 13 + [1.5],
    [1.25] + [1.0] * 12,
    [1.5] + [1.0] * 12,
    [1.25] + [1.0] * 11 + [2.25],
    [1.0, 1.0, 1.0, 1.25, 5.0, 1.25, 1.0],
]
ENTER_TOP = (13.25, 14.5)
ENTER_BOTTOM = (13.5, 14.5)


def keyboard_left():
    return -14.5 * KEY_PITCH / 2


def row_top(index):
    if index == 0:
        return KEYBOARD_TOP
    return KEYBOARD_TOP - FN_ROW_H * KEY_PITCH - (index - 1) * KEY_PITCH


def row_height(index):
    return (FN_ROW_H if index == 0 else 1.0) * KEY_PITCH


def key_solid(x0, x1, y_top, y_bottom, z_bottom):
    """Rounded key cap spanning [x0, x1] x [y_bottom, y_top] in mm, shrunk by half the key gap."""
    width = x1 - x0 - KEY_GAP
    depth = y_top - y_bottom - KEY_GAP
    sketch = bd.RectangleRounded(width, depth, min(1.6, width / 2 - 0.1, depth / 2 - 0.1))
    return bd.Pos((x0 + x1) / 2, (y_top + y_bottom) / 2, z_bottom) * bd.extrude(sketch, amount=KEY_H)


def enter_key(z_bottom):
    half_gap = KEY_GAP / 2
    left = keyboard_left()
    top_y = row_top(2) - half_gap
    mid_y = row_top(3)
    bottom_y = row_top(3) - KEY_PITCH + half_gap
    points = [
        (left + ENTER_TOP[0] * KEY_PITCH + half_gap, top_y),
        (left + ENTER_TOP[1] * KEY_PITCH - half_gap, top_y),
        (left + ENTER_BOTTOM[1] * KEY_PITCH - half_gap, bottom_y),
        (left + ENTER_BOTTOM[0] * KEY_PITCH + half_gap, bottom_y),
        (left + ENTER_BOTTOM[0] * KEY_PITCH + half_gap, mid_y - half_gap),
        (left + ENTER_TOP[0] * KEY_PITCH + half_gap, mid_y - half_gap),
    ]
    face = bd.make_face(bd.Polyline(*points, close=True))
    face = bd.fillet(face.vertices(), 1.2)
    return bd.Pos(0, 0, z_bottom) * bd.extrude(face, amount=KEY_H)


def keys():
    z_bottom = BASE_H - WELL_DEPTH
    left = keyboard_left()
    solids = []
    for index, widths in enumerate(ROWS):
        top = row_top(index)
        bottom = top - row_height(index)
        x = left
        for width in widths:
            solids.append(key_solid(x, x + width * KEY_PITCH, top, bottom, z_bottom))
            x += width * KEY_PITCH
        if index == 5:
            arrow_w = KEY_PITCH
            middle = (top + bottom) / 2
            solids.append(key_solid(x, x + arrow_w, middle, bottom, z_bottom))
            solids.append(key_solid(x + arrow_w, x + 2 * arrow_w, top, middle + KEY_GAP / 4, z_bottom))
            solids.append(key_solid(x + arrow_w, x + 2 * arrow_w, middle - KEY_GAP / 4, bottom, z_bottom))
            solids.append(key_solid(x + 2 * arrow_w, x + 3 * arrow_w, middle, bottom, z_bottom))
    solids.append(enter_key(z_bottom))
    return solids


def stadium(length, height):
    return bd.SlotOverall(length, height)


def base_solid():
    base = bd.extrude(bd.RectangleRounded(WIDTH, DEPTH, PLAN_RADIUS), amount=BASE_H)
    base = bd.fillet(base.edges().group_by(bd.Axis.Z)[-1], 0.8)
    base = bd.fillet(base.edges().group_by(bd.Axis.Z)[0], 1.8)

    well_w = 14.5 * KEY_PITCH + 2.2
    well_top = KEYBOARD_TOP + 1.1
    well_bottom = row_top(5) - KEY_PITCH - 1.1
    well = bd.RectangleRounded(well_w, well_top - well_bottom, 3.0)
    base -= bd.Pos(0, (well_top + well_bottom) / 2, BASE_H - WELL_DEPTH) * bd.extrude(well, amount=WELL_DEPTH + 1)

    trackpad_y = -DEPTH / 2 + TRACKPAD_FRONT + TRACKPAD_D / 2
    pad = bd.RectangleRounded(TRACKPAD_W, TRACKPAD_D, 5.0)
    base -= bd.Pos(0, trackpad_y, BASE_H - 0.3) * bd.extrude(pad, amount=1)

    thumb = bd.Cylinder(40, 6, rotation=(90, 0, 0))
    base -= bd.Pos(0, -DEPTH / 2, BASE_H + 40 - 1.1) * thumb

    left_plane = bd.Plane.YZ.offset(-WIDTH / 2)
    right_plane = bd.Plane.YZ.offset(WIDTH / 2)
    from_rear, length, height = MAGSAFE
    base -= left_plane * bd.Pos(DEPTH / 2 - from_rear, PORT_Z) * bd.extrude(stadium(length, height), amount=5)
    base -= left_plane * bd.Pos(DEPTH / 2 - from_rear, PORT_Z, 4.5) * bd.extrude(bd.Rectangle(length - 4, 0.8), amount=1)
    for from_rear, length, height in THUNDERBOLT:
        y = DEPTH / 2 - from_rear
        base -= left_plane * bd.Pos(y, PORT_Z) * bd.extrude(stadium(length, height), amount=6)
    from_rear, diameter = JACK
    base -= right_plane * bd.Pos(DEPTH / 2 - from_rear, PORT_Z) * bd.extrude(bd.Circle(diameter / 2), amount=-12)

    solids = [base]
    for from_rear, length, height in THUNDERBOLT:
        y = DEPTH / 2 - from_rear
        tongue = bd.RectangleRounded(length - 2.2, 0.7, 0.3)
        solids.append(left_plane * bd.Pos(y, PORT_Z, 1.2) * bd.extrude(tongue, amount=4.8))
    return solids


def display_sketch():
    top = -DEPTH / 2 + DISPLAY_TOP_BEZEL
    screen = bd.Pos(0, top + DISPLAY_H / 2) * bd.Rectangle(DISPLAY_W, DISPLAY_H)
    screen = bd.fillet(screen.vertices().group_by(bd.Axis.Y)[0], 9.0)
    notch = bd.Pos(0, top + NOTCH_H / 2 - 1) * bd.Rectangle(NOTCH_W, NOTCH_H + 2)
    notch = bd.fillet(notch.vertices().group_by(bd.Axis.Y)[-1], 1.8)
    return screen - notch


def lid_solid():
    """Lid in closed position: display face on z = BASE_H, facing down."""
    lid = bd.Pos(0, 0, BASE_H) * bd.extrude(bd.RectangleRounded(WIDTH, DEPTH, PLAN_RADIUS), amount=LID_T)
    lid = bd.fillet(lid.edges().group_by(bd.Axis.Z)[-1], 1.0)
    lid = bd.fillet(lid.edges().group_by(bd.Axis.Z)[0], 0.8)
    glass = bd.RectangleRounded(WIDTH - 3.4, DEPTH - 3.4, PLAN_RADIUS - 1.7)
    lid -= bd.Pos(0, 0, BASE_H - 1) * bd.extrude(glass, amount=1.25)
    lid -= bd.Pos(0, 0, BASE_H) * bd.extrude(display_sketch(), amount=0.4)
    camera_y = -DEPTH / 2 + DISPLAY_TOP_BEZEL + NOTCH_H / 2 - 0.6
    lid -= bd.Pos(0, camera_y, BASE_H) * bd.extrude(bd.Circle(1.1), amount=0.4)
    return lid


def feet():
    solids = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            foot = bd.Pos(sx * (WIDTH / 2 - 26), sy * (DEPTH / 2 - 21), -FOOT_H) * bd.extrude(bd.Circle(5.0), amount=FOOT_H)
            solids.append(foot)
    return solids


def hinge_barrel():
    return bd.Pos(0, DEPTH / 2 - 1.6, BASE_H - 0.4) * bd.Cylinder(2.4, 240, rotation=(0, 90, 0))


def to_mesh(shape):
    vertices, triangles = shape.tessellate(0.02, 0.15)
    mesh = trimesh.Trimesh(
        vertices=np.array([tuple(v) for v in vertices]),
        faces=np.array(triangles),
        process=True,
    )
    mesh.fix_normals()
    return mesh


def lid_rotation(open_angle_deg):
    """Rotation of the lid about the hinge line (rear top edge of the base)."""
    to_axis = trimesh.transformations.translation_matrix([0, -DEPTH / 2, -BASE_H])
    rotate = trimesh.transformations.rotation_matrix(math.radians(-open_angle_deg), [1, 0, 0])
    back = trimesh.transformations.translation_matrix([0, DEPTH / 2, BASE_H])
    return back @ rotate @ to_axis


def build_parts():
    """Returns static meshes (base, keys, feet, hinge) and the closed lid mesh."""
    static = [("base", to_mesh(solid)) for solid in base_solid()]
    static += [("key", to_mesh(solid)) for solid in keys()]
    static += [("foot", to_mesh(solid)) for solid in feet()]
    static.append(("hinge", to_mesh(hinge_barrel())))
    return static, to_mesh(lid_solid())


def anchors(open_angle_deg):
    """Named 3D points used for balloons and dimensions."""
    rotation = lid_rotation(open_angle_deg)
    display_top = -DEPTH / 2 + DISPLAY_TOP_BEZEL
    lid_points = {
        "display": [WIDTH * 0.18, display_top + DISPLAY_H * 0.45, BASE_H],
        "camera": [0, display_top + NOTCH_H / 2 - 0.6, BASE_H],
        "display_corner_a": [-DISPLAY_W / 2, display_top + DISPLAY_H, BASE_H],
        "display_corner_b": [DISPLAY_W / 2, display_top, BASE_H],
    }
    points = {name: (rotation @ [*p, 1.0])[:3].tolist() for name, p in lid_points.items()}
    left = keyboard_left()
    points.update({
        "keyboard": [left + 5.5 * KEY_PITCH, row_top(3) - KEY_PITCH / 2, BASE_H - 0.2],
        "touch_id": [left + 14.0 * KEY_PITCH, row_top(0) - row_height(0) / 2, BASE_H - 0.2],
        "trackpad": [TRACKPAD_W * 0.3, -DEPTH / 2 + TRACKPAD_FRONT + TRACKPAD_D * 0.4, BASE_H - 0.3],
        "magsafe": [-WIDTH / 2, DEPTH / 2 - MAGSAFE[0], PORT_Z],
        "thunderbolt": [-WIDTH / 2, DEPTH / 2 - THUNDERBOLT[0][0], PORT_Z],
        "thunderbolt_2": [-WIDTH / 2, DEPTH / 2 - THUNDERBOLT[1][0], PORT_Z],
        "jack": [WIDTH / 2, DEPTH / 2 - JACK[0], PORT_Z],
        "hinge": [WIDTH * 0.3, DEPTH / 2 - 1.6, BASE_H + 1.5],
        "rear_bottom": [0, DEPTH / 2, -FOOT_H],
        "rear_top_closed": [0, DEPTH / 2, BASE_H + LID_T],
    })
    return points


def main(config_path, output_path):
    config = json.loads(Path(config_path).read_text())
    static, lid = build_parts()
    ctx = moderngl.create_standalone_context()
    output = {}
    for scene_name, scene in config["scenes"].items():
        angle = scene["open_angle"]
        posed_lid = lid.copy()
        posed_lid.apply_transform(lid_rotation(angle))
        parts = static + [("lid", posed_lid)]
        points = anchors(angle)
        output[scene_name] = {"open_angle": angle, "views": {}}
        for view_name, view in scene["views"].items():
            result = render_view(ctx, parts, view["direction"], view["up"])
            projection = np.array(result["projection"])
            result["joints_2d"] = {name: (np.array(p) @ projection.T)[:2].tolist() for name, p in points.items()}
            output[scene_name]["views"][view_name] = result
            counts = {name: len(polys) for name, polys in result["lines"].items()}
            print(scene_name, view_name, counts, flush=True)
    Path(output_path).write_text(json.dumps(output))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
