"""Exports the Mega Cyborg Hand model to GLB (metres, Y up), coloured after the product photos."""

import sys
from pathlib import Path

import numpy as np
import trimesh

from hand_model import build

THUMB_ROTATION = 20
SMOOTH_ANGLE = np.radians(32)

# Base colour (sRGB) and opacity of each material.
MATERIALS = {
    "blue": ((38, 48, 140), 1.0),
    "white": ((225, 227, 232), 1.0),
    "black": ((45, 48, 54), 1.0),
    "yellow": ((250, 176, 24), 1.0),
    "orange": ((232, 88, 32), 1.0),
    "steel": ((190, 192, 196), 1.0),
    "cylinder": ((20, 140, 220), 0.72),
    "tube": ((20, 110, 200), 1.0),
}

# Main colour of each part name, then the exceptions by index in the repeated list of solids.
MAIN_COLOR = {
    "frame": "blue", "drive": "white", "gear": "yellow", "control": "orange", "spring": "steel",
    "ring": "black", "bar": "black", "cylinder": "cylinder", "base": "white", "proximal": "white",
    "medial": "black", "distal": "yellow", "switch": "black", "thumb": "white", "palm": "black",
    "rail": "orange", "g2": "cylinder", "tube": "tube",
}
FRAME_SIDE = 52
EXCEPTIONS = {
    "frame": (None, {2 + side * FRAME_SIDE + i: "white" for side in (0, 1) for i in (1, 43, 44, 45, 46, 47)}),
    "drive": (None, {46: "yellow"}),
    "gear": (2, {1: "white"}),
    "control": (26, {**dict.fromkeys(range(5), "cylinder"), **dict.fromkeys((13, 14, 15), "white"),
                     **dict.fromkeys(range(16, 26), "yellow")}),
    "ring": (None, {2: "yellow", 3: "yellow", 4: "orange", 5: "orange", 6: "orange"}),
    "cylinder": (11, dict.fromkeys(range(4, 9), "orange")),
    "proximal": (10, {9: "yellow"}),
    "distal": (14, {3: "orange", 8: "orange", **dict.fromkeys((4, 5, 6, 9, 10, 11, 12, 13), "black")}),
    "switch": (4, {1: "yellow", 2: "orange"}),
    "thumb": (None, {**dict.fromkeys(range(3), "black"), 3: "yellow", 4: "yellow", 5: "orange", 16: "yellow",
                     17: "yellow", 18: "yellow", 19: "black", 20: "black", 21: "orange", 22: "orange"}),
    "palm": (None, {**dict.fromkeys((3, 15), "white"), **dict.fromkeys(range(6, 12), "yellow"),
                    **dict.fromkeys(range(18, 24), "yellow"), 25: "yellow"}),
    "g2": (None, {2: "orange", 3: "white", 6: "white"}),
}


def color_of(name, index):
    period, exceptions = EXCEPTIONS.get(name, (None, {}))
    return exceptions.get(index % period if period else index, MAIN_COLOR[name])


def srgb_to_linear(value):
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def to_gltf_axes():
    matrix = np.diag([0.001, 0.001, 0.001, 1.0])
    return matrix @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], dtype=float)


def main(output_path):
    groups, _ = build(THUMB_ROTATION)
    batches = {}
    for group, parts in groups.items():
        counters = {}
        for name, mesh in parts:
            index = counters.get(name, 0)
            counters[name] = index + 1
            batches.setdefault((group, color_of(name, index)), []).append(mesh)

    scene = trimesh.Scene()
    axes = to_gltf_axes()
    for (group, color), meshes in batches.items():
        shaded = [trimesh.graph.smooth_shade(m, angle=SMOOTH_ANGLE) for m in meshes]
        normals = np.concatenate([m.vertex_normals for m in shaded])
        offsets = np.cumsum([0] + [len(m.vertices) for m in shaded])
        merged = trimesh.Trimesh(
            np.concatenate([m.vertices for m in shaded]),
            np.concatenate([m.faces + o for m, o in zip(shaded, offsets)]),
            vertex_normals=normals, process=False,
        )
        merged.apply_transform(axes)
        rgb, alpha = MATERIALS[color]
        linear = [round(255 * srgb_to_linear(c / 255)) for c in rgb]
        merged.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            name=color, baseColorFactor=[*linear, int(alpha * 255)], metallicFactor=0.9 if color == "steel" else 0.0,
            roughnessFactor=0.35 if color in ("steel", "cylinder", "tube") else 0.5,
            alphaMode="BLEND" if alpha < 1 else "OPAQUE", doubleSided=alpha == 1,
        ))
        scene.add_geometry(merged, node_name=f"{group}_{color}", geom_name=f"{group}_{color}")
    Path(output_path).write_bytes(scene.export(file_type="glb", include_normals=True))
    print(len(scene.geometry), "meshes,", sum(len(g.faces) for g in scene.geometry.values()), "triangles, extents (mm):",
          np.round(scene.extents * 1000, 1))


if __name__ == "__main__":
    main(sys.argv[1])
