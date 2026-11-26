"""Parametric model of the NVIDIA Jetson Orin Nano Developer Kit and hidden-line rendering of its views.

Overall dimensions come from NVIDIA (103 x 90.5 x 34.77 mm with base, carrier board, module and
thermal solution). Connector placement is estimated from NVIDIA's annotated photo of the kit.
Frame: carrier board centred on the origin, I/O edge facing -y, camera edge facing -x, z up.
"""

import json
import sys
from pathlib import Path

import build123d as bd
import moderngl
import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from so101_lines import render_view  # noqa: E402

BASE_W, BASE_D, BASE_T = 103.0, 90.5, 2.5
BOARD_W, BOARD_D, BOARD_T = 100.0, 79.0, 1.6
BOARD_Z = 6.4
BOARD_TOP = BOARD_Z + BOARD_T
FRONT = -BOARD_D / 2
TOTAL_H = 34.77

SODIMM_H = 5.2
MODULE_W, MODULE_D, MODULE_T = 69.6, 45.0, 1.2
MODULE_X0, MODULE_Y0 = -35.0, -6.0
MODULE_TOP = BOARD_TOP + SODIMM_H + MODULE_T

SINK_X0, SINK_X1 = -34.0, 20.0
SINK_Y0, SINK_Y1 = -4.0, 38.0
FAN_CENTER = (-7.0, 17.0)
FAN_R = 19.5

# I/O edge, from the camera corner to the header corner: (name, centre x, width, height, depth)
IO_PORTS = [
    ("dc_jack", -40.0, 9.0, 11.0, 14.0),
    ("displayport", -27.5, 16.6, 6.0, 15.0),
    ("usb_a", -9.0, 14.6, 15.8, 17.5),
    ("usb_a_2", 8.5, 14.6, 15.8, 17.5),
    ("ethernet", 27.5, 16.0, 13.5, 21.0),
    ("usb_c", 43.5, 9.0, 3.3, 7.5),
]
PORT = {name: (x, w, h, d) for name, x, w, h, d in IO_PORTS}

HEADER_X = 45.3
HEADER_Y0 = -11.5
PITCH = 2.54
CAMERAS = {"cam0": 5.0, "cam1": -15.0}
CAMERA_X = -44.0
MOUNT_HOLES = [(-47.0, -36.5), (-46.0, 35.5), (40.0, 35.5), (40.0, -16.0)]


def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * bd.extrude(bd.Rectangle(x1 - x0, y1 - y0), amount=z1 - z0)


def front_cut(x, z, sketch, depth):
    """Cuts `sketch` (drawn in the port face plane, centred on (x, z)) into a part from the I/O face."""
    plane = bd.Plane(origin=(x, FRONT - 1.0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return plane * bd.extrude(sketch, amount=depth + 1.0)


def base_solid():
    base = bd.extrude(bd.RectangleRounded(BASE_W, BASE_D, 4.0), amount=BASE_T)
    base = bd.fillet(base.edges().group_by(bd.Axis.Z)[-1], 1.0)
    rim = bd.extrude(bd.RectangleRounded(BASE_W, BASE_D, 4.0), amount=1.2)
    rim -= bd.extrude(bd.RectangleRounded(BASE_W - 4, BASE_D - 4, 2.5), amount=1.2)
    solids = [base, bd.Pos(0, 0, BASE_T) * rim]
    for x, y in MOUNT_HOLES:
        solids.append(bd.Pos(x, y, BASE_T) * bd.extrude(bd.Circle(2.6), amount=BOARD_Z - BASE_T))
    return solids


def board_solid():
    board = bd.Pos(0, 0, BOARD_Z) * bd.extrude(bd.RectangleRounded(BOARD_W, BOARD_D, 3.0), amount=BOARD_T)
    parts = [board]
    for x, y in MOUNT_HOLES:
        head = bd.Pos(x, y, BOARD_TOP) * bd.extrude(bd.Circle(2.4), amount=1.2)
        head -= bd.Pos(x, y, BOARD_TOP + 0.7) * box(-1.6, 1.6, -0.35, 0.35, 0, 1)
        head -= bd.Pos(x, y, BOARD_TOP + 0.7) * box(-0.35, 0.35, -1.6, 1.6, 0, 1)
        parts.append(head)
    return parts


def dc_jack():
    x, w, h, d = PORT["dc_jack"]
    body = box(x - w / 2, x + w / 2, FRONT - 0.5, FRONT - 0.5 + d, BOARD_TOP, BOARD_TOP + h)
    body = bd.fillet(body.edges().filter_by(bd.Axis.Y), 0.6)
    z = BOARD_TOP + h - 4.6
    body -= front_cut(x, z, bd.Circle(3.15), 11)
    pin = bd.Plane(origin=(x, FRONT, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * bd.extrude(bd.Circle(1.0), amount=9)
    return [body, pin]


def displayport():
    x, w, h, d = PORT["displayport"]
    shell = box(x - w / 2, x + w / 2, FRONT - 0.6, FRONT - 0.6 + d, BOARD_TOP, BOARD_TOP + h)
    opening = bd.Polygon((-7.6, -2.4), (7.6, -2.4), (7.6, 1.2), (6.4, 2.4), (-7.6, 2.4))
    shell -= front_cut(x, BOARD_TOP + h / 2, opening, 9)
    tongue = front_cut(x, BOARD_TOP + h / 2 - 0.4, bd.Rectangle(11.5, 1.2), 9)
    tongue = bd.Pos(0, 1.6, 0) * tongue
    return [shell, tongue]


def usb_stack(name):
    x, w, h, d = PORT[name]
    shell = box(x - w / 2, x + w / 2, FRONT - 0.8, FRONT - 0.8 + d, BOARD_TOP, BOARD_TOP + h)
    shell = bd.fillet(shell.edges().filter_by(bd.Axis.Y).group_by(bd.Axis.Z)[-1], 0.8)
    parts = []
    for z in (BOARD_TOP + 4.2, BOARD_TOP + 11.6):
        shell -= front_cut(x, z, bd.Rectangle(12.4, 5.2), 14)
        tongue = bd.Pos(0, 1.2, 0) * front_cut(x, z + 1.0, bd.Rectangle(11.0, 1.8), 12)
        parts.append(tongue)
    flange = front_cut(x, BOARD_TOP + h / 2, bd.Rectangle(w + 1.2, h + 0.6) - bd.Rectangle(w - 0.2, h - 0.2), 0.0)
    return [shell, *parts, bd.Pos(0, 0.2, 0) * flange]


def ethernet():
    x, w, h, d = PORT["ethernet"]
    body = box(x - w / 2, x + w / 2, FRONT - 0.8, FRONT - 0.8 + d, BOARD_TOP, BOARD_TOP + h)
    z = BOARD_TOP + 6.2
    opening = bd.Rectangle(11.7, 8.0) + bd.Pos(0, -4.6) * bd.Rectangle(6.0, 1.8)
    body -= front_cut(x, z, opening, 15)
    parts = [body]
    for sx in (-1, 1):
        parts.append(bd.Pos(0, -0.1, 0) * front_cut(x + sx * 5.6, BOARD_TOP + 11.2, bd.Rectangle(2.6, 1.6), 0.6))
    return parts


def usb_c():
    x, w, h, d = PORT["usb_c"]
    plane = bd.Plane(origin=(x, FRONT - 0.6, BOARD_TOP + h / 2), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    shell = plane * bd.extrude(bd.SlotOverall(w, h), amount=d)
    shell -= front_cut(x, BOARD_TOP + h / 2, bd.SlotOverall(w - 0.8, h - 0.8), 6)
    tongue = bd.Pos(0, 1.0, 0) * front_cut(x, BOARD_TOP + h / 2, bd.RectangleRounded(6.6, 0.7, 0.3), 5)
    return [shell, tongue]


def power_led():
    return [box(41.5, 43.1, -30.0, -29.2, BOARD_TOP, BOARD_TOP + 0.6)]


def header_40():
    base = box(HEADER_X - 2.54, HEADER_X + 2.54, HEADER_Y0 - 1.27, HEADER_Y0 + 19 * PITCH + 1.27, BOARD_TOP, BOARD_TOP + 2.5)
    parts = [base]
    for row in range(20):
        for col in (-0.5, 0.5):
            px, py = HEADER_X + col * PITCH, HEADER_Y0 + row * PITCH
            parts.append(box(px - 0.32, px + 0.32, py - 0.32, py + 0.32, BOARD_TOP + 2.5, BOARD_TOP + 8.5))
    return parts


def camera_connector(y):
    body = box(CAMERA_X - 2.0, CAMERA_X + 2.0, y - 8.2, y + 8.2, BOARD_TOP, BOARD_TOP + 2.0)
    body -= box(CAMERA_X - 2.5, CAMERA_X - 0.6, y - 6.8, y + 6.8, BOARD_TOP + 0.8, BOARD_TOP + 3)
    latch = box(CAMERA_X - 3.2, CAMERA_X - 2.0, y - 7.6, y + 7.6, BOARD_TOP, BOARD_TOP + 1.4)
    return [body, latch]


def module_parts():
    connector = box(MODULE_X0 - 2, MODULE_X0 + MODULE_W + 0.5, MODULE_Y0 - 5.5, MODULE_Y0 + 0.5, BOARD_TOP, BOARD_TOP + SODIMM_H)
    connector -= box(MODULE_X0 - 0.5, MODULE_X0 + MODULE_W - 1, MODULE_Y0 - 3.0, MODULE_Y0 + 1, BOARD_TOP + 2.2, BOARD_TOP + SODIMM_H + 1)
    module = bd.Pos(MODULE_X0 + MODULE_W / 2, MODULE_Y0 + MODULE_D / 2, BOARD_TOP + SODIMM_H) * bd.extrude(
        bd.Rectangle(MODULE_W, MODULE_D), amount=MODULE_T
    )
    module -= bd.Pos(MODULE_X0 + 3.2, MODULE_Y0 + MODULE_D - 3.2, BOARD_TOP) * bd.extrude(bd.Circle(1.4), amount=20)
    sd = box(MODULE_X0, MODULE_X0 + 14.0, 18.0, 30.0, BOARD_TOP + SODIMM_H - 1.4, BOARD_TOP + SODIMM_H)
    latch = box(MODULE_X0 + MODULE_W + 0.5, MODULE_X0 + MODULE_W + 3.5, MODULE_Y0 + MODULE_D - 9, MODULE_Y0 + MODULE_D - 1, BOARD_TOP, MODULE_TOP + 0.6)
    return [connector, module, sd, latch]


def heatsink():
    sink = box(SINK_X0, SINK_X1, SINK_Y0, SINK_Y1, MODULE_TOP, TOTAL_H)
    sink = bd.fillet(sink.edges().group_by(bd.Axis.Z)[-1], 1.2)
    slots = 8
    span = SINK_Y1 - SINK_Y0 - 6
    for i in range(slots):
        y = SINK_Y0 + 3 + span * (i + 0.5) / slots
        sink -= box(SINK_X0 - 1, SINK_X0 + 11, y - 1.7, y + 1.7, MODULE_TOP + 2.5, TOTAL_H - 4.5)
    cx, cy = FAN_CENTER
    sink -= bd.Pos(cx, cy, TOTAL_H - 4.0) * bd.extrude(bd.Circle(FAN_R), amount=5)
    hub = bd.Pos(cx, cy, TOTAL_H - 4.0) * bd.extrude(bd.Circle(8.0), amount=3.5)
    hub -= bd.Pos(cx, cy, TOTAL_H - 1.0) * bd.extrude(bd.Circle(0.8), amount=1)
    parts = [sink, hub]
    for i in range(9):
        angle = 360 * i / 9
        blade = bd.Pos(cx, cy, TOTAL_H - 3.2) * bd.Rot(0, 0, angle) * bd.extrude(
            bd.Polygon((8.2, -1.6), (18.6, -4.6), (18.6, 0.8), (8.2, 2.0)), amount=1.4
        )
        parts.append(blade)
    return parts


def underside():
    """M.2 slots below the carrier board (2280 and 2230 Key M, Key E with the Wi-Fi card)."""
    z1 = BOARD_Z
    parts = [
        box(-44.0, -38.0, 14.0, 36.0, z1 - 3.2, z1),
        bd.Pos(36.0, 25.0, z1 - 3.0) * bd.extrude(bd.Circle(2.2), amount=3.0),
        box(-44.0, -38.0, -10.0, 12.0, z1 - 3.2, z1),
        bd.Pos(-8.0, 1.0, z1 - 3.0) * bd.extrude(bd.Circle(2.2), amount=3.0),
        box(10.0, 32.0, -36.0, -30.0, z1 - 3.2, z1),
        box(10.5, 31.5, -30.0, -0.5, z1 - 2.4, z1 - 1.6),
        box(14.0, 28.0, -24.0, -10.0, z1 - 3.6, z1 - 2.4),
    ]
    return parts


def to_mesh(shape):
    vertices, triangles = shape.tessellate(0.02, 0.2)
    mesh = trimesh.Trimesh(vertices=np.array([tuple(v) for v in vertices]), faces=np.array(triangles), process=True)
    mesh.fix_normals()
    return mesh


def build_parts():
    groups = {
        "base": base_solid(),
        "board": board_solid() + power_led() + header_40() + camera_connector(CAMERAS["cam0"]) + camera_connector(CAMERAS["cam1"]),
        "io": dc_jack() + displayport() + usb_stack("usb_a") + usb_stack("usb_a_2") + ethernet() + usb_c(),
        "module": module_parts() + heatsink(),
        "underside": underside(),
    }
    return {name: [(name, to_mesh(s)) for s in solids] for name, solids in groups.items()}


def anchors():
    def port_point(name, dz=None):
        x, w, h, d = PORT[name]
        return [x, FRONT - 0.5, BOARD_TOP + (h / 2 if dz is None else dz)]

    return {
        "microsd": [SINK_X0 + 0.5, 24.0, MODULE_TOP + 6.0],
        "header": [HEADER_X, HEADER_Y0 + 14 * PITCH, BOARD_TOP + 8.5],
        "led": [42.3, -29.6, BOARD_TOP + 0.6],
        "usb_c": port_point("usb_c"),
        "ethernet": port_point("ethernet", 6.2),
        "usb_a": port_point("usb_a", 11.6),
        "usb_a_2": port_point("usb_a_2", 11.6),
        "displayport": port_point("displayport"),
        "dc_jack": port_point("dc_jack", PORT["dc_jack"][3] - 4.6 - 3.4),
        "cam0": [CAMERA_X, CAMERAS["cam0"] + 4, BOARD_TOP + 2.0],
        "cam1": [CAMERA_X, CAMERAS["cam1"] + 4, BOARD_TOP + 2.0],
        "m2_2280": [-41.0, 25.0, BOARD_Z - 3.2],
        "m2_2230": [-41.0, 1.0, BOARD_Z - 3.2],
        "m2_e": [21.0, -17.0, BOARD_Z - 3.6],
        "fan": [FAN_CENTER[0] + 12, FAN_CENTER[1] - 8, TOTAL_H - 2.0],
        "module": [MODULE_X0 + MODULE_W - 6, MODULE_Y0 + 2, MODULE_TOP],
        "base": [-BASE_W / 2 + 12, -BASE_D / 2 + 1, BASE_T],
        "corner_min": [-BASE_W / 2, -BASE_D / 2, 0.0],
        "corner_max": [BASE_W / 2, BASE_D / 2, TOTAL_H],
        "board_left": [-BOARD_W / 2, FRONT, BOARD_TOP],
    }


def main(config_path, output_path):
    config = json.loads(Path(config_path).read_text())
    groups = build_parts()
    ctx = moderngl.create_standalone_context()
    points = anchors()
    output = {}
    for scene_name, scene in config["scenes"].items():
        parts = [part for group in scene["groups"] for part in groups[group]]
        output[scene_name] = {"views": {}}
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
