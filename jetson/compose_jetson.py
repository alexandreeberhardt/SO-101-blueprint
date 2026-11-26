"""Composes the A3 blueprint poster of the Jetson Orin Nano Developer Kit from views.json."""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "macbook"))
from compose_poster import (  # noqa: E402
    BLUE, BLUE_DEEP, INK, LABEL_FONT, MONO_FONT, SHEET_H, SHEET_W, TITLE_FONT,
    View, background, balloon, fmt, frame, line, scale_bar, text,
)
from compose_macbook import (  # noqa: E402
    horizontal_dimension, projection_symbol, section_title, vertical_dimension,
)
from jetson_model import BOARD_W, IO_PORTS  # noqa: E402

PARTS = [
    ("microsd", "LECTEUR MICROSD (SOUS LE MODULE)"),
    ("header", "CONNECTEUR D'EXTENSION 40 BROCHES"),
    ("led", "VOYANT D'ALIMENTATION"),
    ("usb_c", "USB-C · DONNÉES ET RECOVERY"),
    ("ethernet", "ETHERNET GIGABIT RJ45"),
    ("usb_a", "4 × USB 3.2 TYPE A · 10 GBIT/S"),
    ("displayport", "DISPLAYPORT 1.2 (+MST)"),
    ("dc_jack", "JACK D'ALIMENTATION 5,5 × 2,5"),
    ("cam0", "2 × CAMÉRA MIPI CSI-2 · 22 BROCHES"),
    ("m2_2280", "M.2 KEY-M 2280 · PCIE 3.0 ×4"),
    ("m2_2230", "M.2 KEY-M 2230 · PCIE 3.0 ×2"),
    ("m2_e", "M.2 KEY-E 2230 · CARTE WI-FI"),
    ("module", "MODULE ORIN NANO 8 GO · SO-DIMM"),
    ("fan", "DISSIPATEUR ET VENTILATEUR"),
]

SPECS = [
    ("MODULE", "JETSON ORIN NANO 8 GO · SO-DIMM 260 BROCHES · 69,6 × 45 MM"),
    ("GPU", "AMPERE · 1024 CŒURS CUDA · 32 CŒURS TENSOR · 625 MHZ"),
    ("CPU", "6 × ARM CORTEX-A78AE · 1,5 GHZ · 1,5 MO L2 + 4 MO L3"),
    ("CALCUL IA", "40 TOPS INT8 (CREUX) · 20 TOPS (DENSE)"),
    ("MÉMOIRE", "8 GO LPDDR5 128 BITS · 68 GO/S"),
    ("STOCKAGE", "MICROSD · 2 × M.2 KEY-M NVME"),
    ("VIDÉO", "DÉCODAGE 1 × 4K60 H.265 · ENCODAGE 1080P30 SUR CPU"),
    ("CONNECTIQUE", "4 × USB 3.2 GEN 2 · USB-C · DISPLAYPORT 1.2 · GBE"),
    ("EXTENSION", "GPIO 40 BROCHES · 2 × CSI-2 · M.2 KEY-E (WI-FI · BT)"),
    ("ÉNERGIE", "MODES 7 · 15 W · ENTRÉE CC PAR JACK"),
]

PORT_LABELS = {
    "dc_jack": "CC", "displayport": "DP", "usb_a": "USB-A", "usb_a_2": "USB-A",
    "ethernet": "RJ45", "usb_c": "USB-C",
}


def header():
    x, y = 18, 18
    return "\n".join([
        text(x, y + 20.5, "JETSON ORIN NANO", 27, TITLE_FONT, 700, spacing=0.4),
        line(x + 172, y + 3, x + 172, y + 21, 0.3),
        text(x + 176, y + 8.5, "KIT DE DÉVELOPPEMENT IA", 6.2, LABEL_FONT, 600, spacing=0.5),
        text(x + 176, y + 15.2, "NVIDIA · MODÈLE 8 GO · 2023", 4.2, LABEL_FONT, 500, spacing=0.35, opacity=0.9),
        text(x + 176, y + 20.5, "PLAN D'ENSEMBLE · MODÈLE PARAMÉTRIQUE CALÉ SUR LES COTES NVIDIA", 2.7, MONO_FONT, 400, opacity=0.7),
    ])


def specs_block():
    x, y = 316, 21
    rows = [
        ("DIMENSIONS", "103 × 90,5 × 34,8 MM"),
        ("CARTE PORTEUSE", "P3768 · 100 × 79 MM"),
        ("CALCUL IA", "40 TOPS"),
        ("ÉNERGIE", "7 À 15 W"),
    ]
    parts = []
    for i, (key, value) in enumerate(rows):
        yy = y + i * 5.4
        parts.append(text(x, yy, key, 2.5, MONO_FONT, 400, opacity=0.7))
        parts.append(text(402, yy, value, 3.3, LABEL_FONT, 600, "end", spacing=0.2))
        parts.append(line(x, yy + 1.6, 402, yy + 1.6, 0.1, opacity=0.35))
    return "\n".join(parts)


def nomenclature(x, y):
    parts = [text(x, y, "NOMENCLATURE", 3.6, LABEL_FONT, 600, spacing=0.4)]
    for i, (_, label) in enumerate(PARTS):
        yy = y + 6 + i * 4.7
        parts.append(f'<circle cx="{fmt(x + 2.2)}" cy="{fmt(yy - 1.1)}" r="2.1" fill="{BLUE}" stroke="{INK}" stroke-width="0.25"/>')
        parts.append(text(x + 2.2, yy, str(i + 1), 2.7, TITLE_FONT, 700, "middle"))
        parts.append(text(x + 6.5, yy, label, 2.6, LABEL_FONT, 600, spacing=0.12))
    return "\n".join(parts)


def spec_table(x, y, width):
    row_h = 5.6
    key_w = 26
    parts = [text(x, y - 4, "FICHE TECHNIQUE", 3.6, LABEL_FONT, 600, spacing=0.4)]
    parts.append(f'<rect x="{x}" y="{y - 1}" width="{width}" height="{row_h * len(SPECS) + 1}" fill="none" stroke="{INK}" stroke-width="0.3"/>')
    parts.append(line(x + key_w, y - 1, x + key_w, y + row_h * len(SPECS), 0.12, opacity=0.6))
    for i, (key, value) in enumerate(SPECS):
        yy = y + row_h * i
        parts.append(text(x + 1.5, yy + 3.4, key, 2.2, MONO_FONT, 400, opacity=0.75))
        parts.append(text(x + key_w + 1.8, yy + 3.5, value, 2.75, LABEL_FONT, 600, spacing=0.12))
        if i < len(SPECS) - 1:
            parts.append(line(x, yy + row_h - 0.5, x + width, yy + row_h - 0.5, 0.1, opacity=0.5))
    parts.append(text(x, y + row_h * len(SPECS) + 3.5, "SOURCE : NVIDIA (MARS 2023) · VERSION D'ORIGINE, AVANT LE MODE SUPER DE JETPACK 6.2", 1.8, MONO_FONT, 400, opacity=0.65))
    return "\n".join(parts)


def title_block(x, y, width, height):
    cells = [
        (0, 0, 1.0, 13, "DÉSIGNATION", "JETSON ORIN NANO 8 GO", 4.6),
        (0, 13, 1.0, 9, "CONCEPTION · RELEVÉ", "NVIDIA P3766 · MODÈLE PARAMÉTRIQUE BUILD123D", 2.7),
        (0, 22, 0.25, 9, "FORMAT", "A3", 3.6),
        (0.25, 22, 0.25, 9, "UNITÉS", "mm", 3.6),
        (0.5, 22, 0.25, 9, "ÉCHELLES", "1:1 · 1:2", 2.6),
        (0.75, 22, 0.25, 9, "FEUILLE", "1 / 1", 3.6),
        (0, 31, 0.5, 9, "DATE", "26.11.2026", 3.4),
        (0.5, 31, 0.5, 9, "PROPRIÉTAIRE", "ALEXANDRE", 3.4),
    ]
    parts = [f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{BLUE_DEEP}" fill-opacity="0.35" stroke="{INK}" stroke-width="0.5"/>']
    for fx, fy, fw, fh, key, value, size in cells:
        cx, cy, cw = x + fx * width, y + fy, fw * width
        parts.append(f'<rect x="{fmt(cx)}" y="{fmt(cy)}" width="{fmt(cw)}" height="{fh}" fill="none" stroke="{INK}" stroke-width="0.18"/>')
        parts.append(text(cx + 1.4, cy + 2.6, key, 1.8, MONO_FONT, 400, opacity=0.7))
        parts.append(text(cx + 1.4, cy + fh - 2.2, value, size, LABEL_FONT if size < 4 else TITLE_FONT, 600 if size < 4 else 700, spacing=0.2))
    return "\n".join(parts)


def shared_balloon(points, offset, number):
    """Balloon pointing at several features from one circle (here the two camera connectors)."""
    parts = [balloon(points[0], offset, number)]
    bx, by = points[0][0] + offset[0], points[0][1] + offset[1]
    for x, y in points[1:]:
        dx, dy = x - bx, y - by
        distance = math.hypot(dx, dy)
        parts.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="0.7" fill="{INK}"/>')
        parts.append(line(bx + dx / distance * 3, by + dy / distance * 3, x, y, 0.15))
    return "\n".join(parts)


def caption(x, y, label):
    return text(x, y, label, 2.6, LABEL_FONT, 600, "middle", spacing=0.4)


def orthographic_views(front, top, left, bottom):
    parts = [
        front.svg((0.3, 0.16, 0.1, 0.06), 0.15),
        left.svg((0.3, 0.16, 0.1, 0.06), 0.15),
        top.svg((0.3, 0.16, 0.1, 0.06), 0.15),
        bottom.svg((0.3, 0.16, 0.1, 0.06), 0.25),
    ]
    front_top = front.y0 - front.height
    parts.append(vertical_dimension(front.x0 - 5, front_top, front.y0, "34,8", front.x0))
    top_top = top.y0 - top.height
    parts.append(horizontal_dimension(top.x0, top.x0 + top.width, top.y0 + 5, "103", top.y0))
    parts.append(vertical_dimension(top.x0 - 5, top_top, top.y0, "90,5", top.x0))
    parts.append(horizontal_dimension(bottom.x0, bottom.x0 + bottom.width, bottom.y0 + 5, "100", bottom.y0))
    parts.append(caption(front.x0 + front.width / 2, front.y0 + 4.5, "VUE DE FACE · E/S"))
    parts.append(caption(left.x0 + left.width / 2, left.y0 + 4.5, "VUE DE GAUCHE"))
    parts.append(caption(top.x0 + top.width / 2, top.y0 + 10, "VUE DE DESSUS"))
    parts.append(caption(bottom.x0 + bottom.width / 2, bottom.y0 + 10, "DESSOUS · SANS SOCLE"))
    for anchor, number, offset in (("m2_2280", 10, (-7, -5)), ("m2_2230", 11, (-7, 4)), ("m2_e", 12, (7, 6))):
        parts.append(balloon(bottom.joint(anchor), offset, number, radius=2.4))
    return "\n".join(parts)


def io_facade(view, caption_y):
    """Front (I/O) view at 1:1 with ordinate dimensions of each connector centre from the left board edge."""
    top, bottom = view.y0 - view.height, view.y0
    origin_x = view.joint("board_left")[0]
    parts = [view.svg((0.35, 0.2, 0.14, 0.08), 0.18)]
    base_y = top - 3
    parts.append(line(origin_x, base_y + 1, origin_x, view.joint("board_left")[1], 0.12, opacity=0.8))
    parts.append(text(origin_x, base_y - 0.8, "0", 2.0, MONO_FONT, 400, "middle"))
    for name, x, _, _, _ in IO_PORTS:
        port_x = view.point(x, 0)[0]
        value = x + BOARD_W / 2
        parts.append(line(port_x, base_y + 1, port_x, view.joint(name)[1] - 1.5, 0.1, opacity=0.6, dash="0.8 0.6"))
        parts.append(f'<circle cx="{fmt(port_x)}" cy="{fmt(base_y + 1)}" r="0.45" fill="{INK}"/>')
        parts.append(
            f'<g transform="translate({fmt(port_x + 0.7)} {fmt(base_y - 0.6)}) rotate(-90)">'
            + text(0, 0, f"{value:g}".replace(".", ","), 2.0, MONO_FONT, 400) + "</g>"
        )
        parts.append(text(port_x, bottom + 4.2, PORT_LABELS[name], 2.0, MONO_FONT, 400, "middle"))
    parts.append(line(origin_x, base_y + 1, view.point(IO_PORTS[-1][1], 0)[0], base_y + 1, 0.15))
    right = view.x0 + view.width
    parts.append(vertical_dimension(right + 5, top, bottom, "34,8", right))
    parts.append(text(view.x0, caption_y, "FAÇADE ENTRÉES / SORTIES · ÉCH. 1:1", 2.8, LABEL_FONT, 600, spacing=0.4))
    parts.append(text(view.x0, caption_y + 4, "COTES DES AXES DEPUIS LE BORD GAUCHE DE LA CARTE", 2.0, MONO_FONT, 400, opacity=0.75))
    return "\n".join(parts)


def main(views_path, output_path):
    data = json.loads(Path(views_path).read_text())
    full = data["full"]["views"]
    hero = View(full["hero"], 1.0, 105, 188)
    front = View(full["front"], 0.5, 222, 92, align="corner")
    left = View(full["left"], 0.5, 284, 92, align="corner")
    top = View(full["top"], 0.5, 222, 152, align="corner")
    bottom = View(data["bare"]["views"]["bottom"], 0.5, 280, 152, align="corner")
    facade = View(full["front"], 1.0, 24, 254, align="corner")

    hero_balloons = {
        "microsd": (-14, -16), "header": (8, -14), "led": (14, -2), "usb_c": (12, 8),
        "ethernet": (12, 12), "usb_a": (6, 18), "displayport": (3, 18), "dc_jack": (-8, 17),
        "module": (16, -14), "fan": (16, -18),
    }

    body = [
        background(),
        frame(),
        header(),
        specs_block(),
        line(18, 50, 402, 50, 0.25, opacity=0.6),
        hero.svg((0.42, 0.22, 0.12, 0.07), 0.12),
    ]
    for number, (anchor, _) in enumerate(PARTS, start=1):
        if anchor in hero_balloons:
            body.append(balloon(hero.joint(anchor), hero_balloons[anchor], number))
    body += [
        shared_balloon([hero.joint("cam0"), hero.joint("cam1")], (-14, 8), 9),
        section_title(22, 64, "A", "VUE D'ENSEMBLE", "KIT COMPLET SUR SOCLE · ÉCH. 1:1 · TAILLE RÉELLE"),
        scale_bar(150, 194, 1.0, "ÉCH. 1:1"),
        text(212, 57, "VUES ORTHOGONALES · ÉCH. 1:2", 3.0, LABEL_FONT, 600, spacing=0.4),
        orthographic_views(front, top, left, bottom),
        nomenclature(338, 62),
        line(18, 202, 402, 202, 0.25, opacity=0.6),
        io_facade(facade, 270),
        spec_table(146, 216, 178),
        projection_symbol(334, 222),
        title_block(332, 240, 70, 40),
        text(146, 285, "COTES HORS-TOUT NVIDIA · IMPLANTATION DES CONNECTEURS ESTIMÉE D'APRÈS PHOTOS", 1.8, MONO_FONT, 400, opacity=0.65),
    ]

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SHEET_W}mm" height="{SHEET_H}mm" '
        f'viewBox="0 0 {SHEET_W} {SHEET_H}" stroke-linecap="round" stroke-linejoin="round">\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )
    Path(output_path).write_text(svg)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
