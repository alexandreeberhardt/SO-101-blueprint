"""Composes the A3 blueprint poster of the MacBook Air 13" M4 from the views in views.json."""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from compose_poster import (  # noqa: E402
    BLUE, BLUE_DEEP, INK, LABEL_FONT, MONO_FONT, SHEET_H, SHEET_W, TITLE_FONT,
    View, arrow_head, background, balloon, fmt, frame, line, scale_bar, text,
)
from macbook_model import BASE_H, JACK, MAGSAFE, THUNDERBOLT  # noqa: E402

PARTS = [
    ("display", "ÉCRAN LIQUID RETINA 13,6″"),
    ("camera", "CAMÉRA 12 MPX CENTER STAGE"),
    ("keyboard", "MAGIC KEYBOARD RÉTROÉCLAIRÉ"),
    ("touch_id", "TOUCH ID"),
    ("trackpad", "TRACKPAD FORCE TOUCH"),
    ("magsafe", "MAGSAFE 3"),
    ("thunderbolt", "2 × THUNDERBOLT 4 (USB-C)"),
    ("hinge", "CHARNIÈRE · HAUT-PARLEURS"),
    ("jack", "JACK 3,5 MM (DÉTAIL B)"),
]

SPECS = [
    ("PUCE", "APPLE M4 · CPU 10 CŒURS (4 P + 6 E) · GPU 8 OU 10 CŒURS"),
    ("NEURAL ENGINE", "16 CŒURS"),
    ("MÉMOIRE", "16 · 24 · 32 GO UNIFIÉE · 120 GO/S"),
    ("STOCKAGE", "SSD 256 GO · 512 GO · 1 TO · 2 TO"),
    ("ÉCRAN", "13,6″ · 2560 × 1664 · 224 PPP · 500 NITS · P3"),
    ("CAMÉRA", "12 MPX CENTER STAGE · DESK VIEW"),
    ("AUDIO", "4 HAUT-PARLEURS · 3 MICROS · DOLBY ATMOS"),
    ("CONNECTIQUE", "MAGSAFE 3 · 2 × THUNDERBOLT 4 · JACK 3,5 MM"),
    ("SANS FIL", "WI-FI 6E · BLUETOOTH 5.3"),
    ("BATTERIE", "53,8 WH · JUSQU'À 18 H DE VIDÉO"),
]


def horizontal_dimension(x1, x2, y, label, from_y=None, size=2.2):
    parts = []
    if from_y is not None:
        for x in (x1, x2):
            direction = 1 if from_y > y else -1
            parts.append(line(x, from_y - direction * 0.8, x, y - direction * 1.5, 0.12, opacity=0.8))
    parts += [
        line(x1, y, x2, y, 0.15),
        arrow_head(x1, y, math.pi),
        arrow_head(x2, y, 0),
        text((x1 + x2) / 2, y - 1.0, label, size, MONO_FONT, 400, "middle"),
    ]
    return "\n".join(parts)


def vertical_dimension(x, y1, y2, label, from_x=None, size=2.2):
    parts = []
    if from_x is not None:
        for y in (y1, y2):
            direction = 1 if from_x > x else -1
            parts.append(line(from_x - direction * 0.8, y, x - direction * 1.5, y, 0.12, opacity=0.8))
    parts += [
        line(x, y1, x, y2, 0.15),
        arrow_head(x, y1, -math.pi / 2),
        arrow_head(x, y2, math.pi / 2),
        f'<g transform="translate({fmt(x - 1.2)} {fmt((y1 + y2) / 2)}) rotate(-90)">'
        + text(0, 0, label, size, MONO_FONT, 400, "middle") + "</g>",
    ]
    return "\n".join(parts)


def diagonal_dimension(p1, p2, label):
    angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
    return "\n".join([
        line(p1[0], p1[1], p2[0], p2[1], 0.15, dash="1.2 0.8"),
        arrow_head(p1[0], p1[1], angle + math.pi),
        arrow_head(p2[0], p2[1], angle),
        f'<g transform="translate({fmt(mid[0])} {fmt(mid[1])}) rotate({fmt(math.degrees(angle))})">'
        f'<rect x="-9" y="-2.6" width="18" height="3.6" fill="{BLUE}"/>'
        + text(0, 0, label, 2.4, MONO_FONT, 400, "middle") + "</g>",
    ])


def break_line(x, y_top, y_bottom):
    """Zigzag break line marking where a partial view is cut."""
    middle = (y_top + y_bottom) / 2
    points = [(x, y_top - 2), (x, middle - 1.6), (x - 1.2, middle - 0.6), (x + 1.2, middle + 0.6), (x, middle + 1.6), (x, y_bottom + 2)]
    d = "M" + " L".join(f"{fmt(px)} {fmt(py)}" for px, py in points)
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="0.2"/>'


def header():
    x, y = 18, 18
    return "\n".join([
        text(x, y + 20.5, "MACBOOK AIR", 27, TITLE_FONT, 700, spacing=0.4),
        line(x + 122, y + 3, x + 122, y + 21, 0.3),
        text(x + 126, y + 8.5, "ORDINATEUR PORTABLE 13 POUCES", 6.2, LABEL_FONT, 600, spacing=0.5),
        text(x + 126, y + 15.2, "PUCE APPLE M4 · MODÈLE 2025", 4.2, LABEL_FONT, 500, spacing=0.35, opacity=0.9),
        text(x + 126, y + 20.5, "PLAN D'ENSEMBLE · MODÈLE PARAMÉTRIQUE CALÉ SUR LES COTES CONSTRUCTEUR", 2.7, MONO_FONT, 400, opacity=0.7),
    ])


def specs_block():
    x, y = 300, 21
    rows = [
        ("DIMENSIONS", "304,1 × 215 × 11,3 MM"),
        ("MASSE", "1,24 KG"),
        ("CHÂSSIS", "ALUMINIUM RECYCLÉ · MONOBLOC"),
        ("FINITIONS", "BLEU CIEL · ARGENT · STELLAIRE · MINUIT"),
    ]
    parts = []
    for i, (key, value) in enumerate(rows):
        yy = y + i * 5.4
        parts.append(text(x, yy, key, 2.5, MONO_FONT, 400, opacity=0.7))
        parts.append(text(402, yy, value, 3.3 if i < 3 else 2.9, LABEL_FONT, 600, "end", spacing=0.2))
        parts.append(line(x, yy + 1.6, 402, yy + 1.6, 0.1, opacity=0.35))
    return "\n".join(parts)


def section_title(x, y, letter, title, subtitle):
    return "\n".join([
        f'<circle cx="{fmt(x + 4.2)}" cy="{fmt(y - 2.4)}" r="4.2" fill="none" stroke="{INK}" stroke-width="0.35"/>',
        text(x + 4.2, y - 0.3, letter, 6, TITLE_FONT, 700, "middle"),
        text(x + 11, y, title, 9, TITLE_FONT, 700, spacing=0.8),
        line(x + 11, y + 2.2, x + 70, y + 2.2, 0.25),
        text(x + 11, y + 6, subtitle, 2.7, MONO_FONT, 400, opacity=0.8),
    ])


def nomenclature(x, y):
    parts = [text(x, y, "NOMENCLATURE", 3.6, LABEL_FONT, 600, spacing=0.4)]
    for i, (_, label) in enumerate(PARTS):
        yy = y + 6 + i * 5.0
        parts.append(f'<circle cx="{fmt(x + 2.2)}" cy="{fmt(yy - 1.1)}" r="2.2" fill="{BLUE}" stroke="{INK}" stroke-width="0.25"/>')
        parts.append(text(x + 2.2, yy, str(i + 1), 2.8, TITLE_FONT, 700, "middle"))
        parts.append(text(x + 6.5, yy, label, 2.7, LABEL_FONT, 600, spacing=0.15))
    return "\n".join(parts)


def projection_symbol(x, y):
    """ISO first-angle (European) projection symbol: truncated cone side view + front view."""
    return "\n".join([
        f'<path d="M{x} {y + 1.5} L{x + 9} {y} L{x + 9} {y + 8} L{x} {y + 6.5}Z" fill="none" stroke="{INK}" stroke-width="0.25"/>',
        line(x - 1.5, y + 4, x + 10.5, y + 4, 0.12, dash="1.5 0.6 0.3 0.6"),
        f'<circle cx="{x + 17}" cy="{y + 4}" r="4" fill="none" stroke="{INK}" stroke-width="0.25"/>',
        f'<circle cx="{x + 17}" cy="{y + 4}" r="2.4" fill="none" stroke="{INK}" stroke-width="0.25"/>',
        line(x + 11.5, y + 4, x + 22.5, y + 4, 0.12, dash="1.5 0.6 0.3 0.6"),
        line(x + 17, y - 1.5, x + 17, y + 9.5, 0.12, dash="1.5 0.6 0.3 0.6"),
        text(x + 26, y + 3.2, "PROJECTION", 2.4, MONO_FONT, 400, opacity=0.8),
        text(x + 26, y + 6.6, "EUROPÉENNE", 2.4, MONO_FONT, 400, opacity=0.8),
    ])


def spec_table(x, y, width):
    row_h = 5.6
    key_w = 30
    parts = [text(x, y - 4, "FICHE TECHNIQUE", 3.6, LABEL_FONT, 600, spacing=0.4)]
    parts.append(f'<rect x="{x}" y="{y - 1}" width="{width}" height="{row_h * len(SPECS) + 1}" fill="none" stroke="{INK}" stroke-width="0.3"/>')
    parts.append(line(x + key_w, y - 1, x + key_w, y + row_h * len(SPECS), 0.12, opacity=0.6))
    for i, (key, value) in enumerate(SPECS):
        yy = y + row_h * i
        parts.append(text(x + 1.5, yy + 3.4, key, 2.2, MONO_FONT, 400, opacity=0.75))
        parts.append(text(x + key_w + 1.8, yy + 3.5, value, 2.75, LABEL_FONT, 600, spacing=0.12))
        if i < len(SPECS) - 1:
            parts.append(line(x, yy + row_h - 0.5, x + width, yy + row_h - 0.5, 0.1, opacity=0.5))
    parts.append(text(x, y + row_h * len(SPECS) + 3.5, "SOURCE : FICHE TECHNIQUE APPLE (MARS 2025) · CONFIGURATIONS SELON MODÈLE", 1.8, MONO_FONT, 400, opacity=0.65))
    return "\n".join(parts)


def title_block(x, y, width, height):
    cells = [
        (0, 0, 1.0, 13, "DÉSIGNATION", "MACBOOK AIR 13″ · M4", 4.6),
        (0, 13, 1.0, 9, "CONCEPTION · RELEVÉ", "APPLE (2025) · MODÈLE PARAMÉTRIQUE BUILD123D", 2.7),
        (0, 22, 0.25, 9, "FORMAT", "A3", 3.6),
        (0.25, 22, 0.25, 9, "UNITÉS", "mm", 3.6),
        (0.5, 22, 0.25, 9, "ÉCHELLES", "1:3 · 1:4 · 1:1", 2.6),
        (0.75, 22, 0.25, 9, "FEUILLE", "1 / 1", 3.6),
        (0, 31, 0.5, 9, "DATE", "28.10.2026", 3.4),
        (0.5, 31, 0.5, 9, "PROPRIÉTAIRE", "ALEXANDRE", 3.4),
    ]
    parts = [f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{BLUE_DEEP}" fill-opacity="0.35" stroke="{INK}" stroke-width="0.5"/>']
    for fx, fy, fw, fh, key, value, size in cells:
        cx, cy, cw = x + fx * width, y + fy, fw * width
        parts.append(f'<rect x="{fmt(cx)}" y="{fmt(cy)}" width="{fmt(cw)}" height="{fh}" fill="none" stroke="{INK}" stroke-width="0.18"/>')
        parts.append(text(cx + 1.4, cy + 2.6, key, 1.8, MONO_FONT, 400, opacity=0.7))
        parts.append(text(cx + 1.4, cy + fh - 2.2, value, size, LABEL_FONT if size < 4 else TITLE_FONT, 600 if size < 4 else 700, spacing=0.2))
    return "\n".join(parts)


def orthographic_views(front, top, left):
    parts = [
        front.svg((0.3, 0.16, 0.12, 0.06), 0.18),
        top.svg((0.3, 0.16, 0.1, 0.06), 0.12),
        left.svg((0.3, 0.16, 0.1, 0.06), 0.2),
    ]
    front_bottom, front_top = front.y0, front.y0 - front.height
    parts.append(vertical_dimension(front.x0 - 5, front_top, front_bottom, f"{front.v_max - front.v_min:.0f}", front.x0))
    parts.append(diagonal_dimension(front.joint("display_corner_a"), front.joint("display_corner_b"), "13,6″ · 345,4"))
    top_bottom, top_top = top.y0, top.y0 - top.height
    parts.append(horizontal_dimension(top.x0, top.x0 + top.width, top_bottom + 5, "304,1", top_bottom))
    rear = top.joint("rear_bottom")[1]
    parts.append(vertical_dimension(top.x0 - 5, rear, top_bottom, "215", top.x0))
    left_right = left.x0 + left.width
    parts.append(horizontal_dimension(left.x0, left_right, left.y0 + 5, f"{left.u_max - left.u_min:.1f}".replace(".", ","), left.y0))
    caption_y = front_bottom + 4.5
    parts.append(text(front.x0 + front.width / 2, caption_y, "VUE DE FACE", 2.6, LABEL_FONT, 600, "middle", spacing=0.4))
    parts.append(text(left.x0 + left.width / 2, caption_y + 5, "VUE DE GAUCHE", 2.6, LABEL_FONT, 600, "middle", spacing=0.4))
    parts.append(text(top.x0 + top.width / 2, top_bottom + 10, "VUE DE DESSUS", 2.6, LABEL_FONT, 600, "middle", spacing=0.4))
    return "\n".join(parts)


def flank_detail(view, clip_id, clip_x0, clip_x1, rear_on_left, ports, caption, caption_y):
    """Closed-lid partial flank view at 1:1, cropped to [clip_x0, clip_x1]."""
    top, bottom = view.y0 - view.height, view.y0
    seam_y = view.point(0, BASE_H)[1]
    parts = [
        f'<clipPath id="{clip_id}"><rect x="{clip_x0}" y="{fmt(top - 2)}" width="{clip_x1 - clip_x0}" height="{fmt(view.height + 4)}"/></clipPath>',
        f'<g clip-path="url(#{clip_id})">',
        view.svg((0.35, 0.2, 0.14, 0.08), 0.22),
        line(view.x0 + 1.2, seam_y, view.x0 + view.width - 1.2, seam_y, 0.2, opacity=0.9),
        "</g>",
    ]
    rear_x = clip_x0 if rear_on_left else clip_x1
    cut_x = clip_x1 if rear_on_left else clip_x0
    parts.append(break_line(cut_x, top, bottom))
    side = -1 if rear_on_left else 1
    parts.append(vertical_dimension(rear_x + side * 5, view.point(0, view.v_max)[1], view.point(0, view.v_min)[1], "11,3", rear_x))
    for level, (anchor, from_rear, label) in enumerate(ports):
        port_x = view.joint(anchor)[0]
        y = top - 3 - level * 3
        x1, x2 = sorted((rear_x, port_x))
        parts.append(horizontal_dimension(x1, x2, y, f"{from_rear:g}".replace(".", ","), None, 2.0))
        parts.append(line(port_x, y - 1, port_x, view.joint(anchor)[1], 0.1, opacity=0.6, dash="0.8 0.6"))
        parts.append(line(rear_x, y - 1, rear_x, top, 0.1, opacity=0.6))
        parts.append(text(port_x, bottom + 4.2, label, 2.0, MONO_FONT, 400, "middle"))
    parts.append(text(clip_x0, caption_y, caption, 2.8, LABEL_FONT, 600, spacing=0.4))
    return "\n".join(parts)


def main(views_path, output_path):
    data = json.loads(Path(views_path).read_text())
    hero = View(data["open"]["views"]["hero"], 1 / 3, 112, 192)
    front = View(data["square"]["views"]["front"], 0.25, 220, 117, align="corner")
    top = View(data["square"]["views"]["top"], 0.25, 220, 184, align="corner")
    left = View(data["square"]["views"]["left"], 0.25, 312, 117, align="corner")
    flank_left = View(data["closed"]["views"]["left"], 1.0, 24, 235, align="corner")
    flank_right_data = data["closed"]["views"]["right"]
    flank_right = View(flank_right_data, 1.0, 0, 269, align="corner")
    flank_right.x0 = 134 - flank_right.width

    hero_balloons = {
        "display": (12, -10), "camera": (9, -10), "keyboard": (-22, 2), "touch_id": (8, -12),
        "trackpad": (14, 16), "magsafe": (-14, -4), "thunderbolt": (-14, 7), "hinge": (12, -14),
    }

    body = [
        background(),
        frame(),
        header(),
        specs_block(),
        line(18, 50, 402, 50, 0.25, opacity=0.6),
        hero.svg((0.42, 0.22, 0.14, 0.07), 0.16),
    ]
    for number, (anchor, _) in enumerate(PARTS, start=1):
        if anchor in hero_balloons:
            body.append(balloon(hero.joint(anchor), hero_balloons[anchor], number))
    body += [
        section_title(22, 64, "A", "VUE D'ENSEMBLE", "ÉCRAN OUVERT À 115° · ÉCH. 1:3"),
        scale_bar(150, 194, 1 / 3, "ÉCH. 1:3"),
        text(212, 57, "VUES ORTHOGONALES · ÉCRAN À 90° · ÉCH. 1:4", 3.0, LABEL_FONT, 600, spacing=0.4),
        orthographic_views(front, top, left),
        nomenclature(318, 138),
        line(18, 202, 402, 202, 0.25, opacity=0.6),
        text(18, 207.5, "FLANCS · CAPOT FERMÉ · VUES PARTIELLES ÉCH. 1:1 · COTES DEPUIS LE BORD ARRIÈRE", 3.0, LABEL_FONT, 600, spacing=0.4),
        flank_detail(
            flank_left, "clip-a", 24, 134, True,
            [("magsafe", MAGSAFE[0], "MAGSAFE 3"), ("thunderbolt", THUNDERBOLT[0][0], "TB4"), ("thunderbolt_2", THUNDERBOLT[1][0], "TB4")],
            "A · FLANC GAUCHE", 245,
        ),
        flank_detail(
            flank_right, "clip-b", 24, 134, False,
            [("jack", JACK[0], "JACK 3,5")],
            "B · FLANC DROIT", 279,
        ),
        balloon(flank_right.joint("jack"), (-10, 0), 9),
        spec_table(146, 216, 178),
        projection_symbol(334, 222),
        title_block(332, 240, 70, 40),
        text(146, 285, "GÉOMÉTRIE DE DÉTAIL (CLAVIER, PORTS, ÉCRAN) ESTIMÉE D'APRÈS PHOTOS · COTES HORS-TOUT CONSTRUCTEUR", 1.8, MONO_FONT, 400, opacity=0.65),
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
