"""Composes the A3 blueprint poster of the Mega Cyborg Hand from the views in views.json."""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from compose_poster import (  # noqa: E402
    BLUE, BLUE_DEEP, INK, INK_SOFT, LABEL_FONT, MONO_FONT, SHEET_H, SHEET_W, TITLE_FONT,
    View, aligned_dimension, arrow_head, background, balloon, fmt, frame, line, scale_bar, text,
)

PARTS = [
    ("rail_end", "BÂTI E", (7, 10)),
    ("finger_ring", "ANNEAUX DES DOIGTS C6 · D17 · F10", (9, 14)),
    ("push_rod", "LEVIERS B5 · B7 ET BIELLE D4", (40, -5)),
    ("master", "VÉRIN MAÎTRE G1 (× 3)", (-4, -14)),
    ("spring", "RESSORT DE RAPPEL P6 (× 3)", (-5, -15)),
    ("tube", "TUBE 12 CM (× 3)", (-3, -24)),
    ("outer_slave", "VÉRIN RÉCEPTEUR G3 (× 4)", (-12, -12)),
    ("outer_mcp", "DOIGT À 3 PHALANGES (× 3)", (-16, -13)),
    ("knob", "MOLETTE DE RELEVÉ D16", (-16, -20)),
    ("gear", "SECTEUR DENTÉ D15", (-13, -20)),
    ("thumb_knuckle", "POUCE AMOVIBLE", (24, 5)),
    ("palm_upright", "REPOSE-PAUME C8 · C9 · C11 · D7", (19, 3)),
    ("lock", "VERROU D8 · D9", (13, 10)),
    ("thumb_ring", "VÉRIN MAÎTRE G2 ET ANNEAU DU POUCE", (15, 5)),
    ("thumb_hose", "TUBE 34 CM", (13, 17)),
]

SETTINGS = [
    ("RELEVÉ DES DOIGTS", "MOLETTE D16, VIS B4", "CONTINU, JUSQU'À 70°"),
    ("ÉCARTEMENT", "ROUES INTER-DOIGTS", "3 CRANS · 20° + 20°"),
    ("BASCULE LATÉRALE", "SÉLECTEURS C4 · C5", "2 CRANS · 16°"),
    ("ROTATION DU POUCE", "À LA MAIN", "JUSQU'À 160°"),
    ("PLACE DU POUCE", "3 GLISSIÈRES", "GAUCHE · PINCE · DROITE"),
    ("LONGUEUR DE MAIN", "VERROUS D8 · D9", "COULISSE SUR CRÉMAILLÈRE"),
    ("LARGEUR DE PAUME", "VIS D1 · D2", "RAILS F17 · F19"),
]

LOADS = [("PRISE PLEINE", "600 G"), ("PRISE LARGE (20 CM)", "150 G"), ("UN SEUL DOIGT", "60 G")]


def horizontal_dimension(x1, x2, y, label, from_y=None, size=2.2):
    parts = []
    if from_y is not None:
        direction = 1 if from_y > y else -1
        for x in (x1, x2):
            parts.append(line(x, from_y - direction * 0.8, x, y - direction * 1.5, 0.12, opacity=0.8))
    parts += [
        line(x1, y, x2, y, 0.15), arrow_head(x1, y, math.pi), arrow_head(x2, y, 0),
        text((x1 + x2) / 2, y - 1.0, label, size, MONO_FONT, 400, "middle"),
    ]
    return "\n".join(parts)


def vertical_dimension(x, y1, y2, label, from_x1=None, from_x2=None, size=2.2):
    parts = []
    for y, from_x in ((y1, from_x1), (y2, from_x2)):
        if from_x is not None:
            direction = 1 if from_x > x else -1
            parts.append(line(from_x - direction * 0.8, y, x - direction * 1.5, y, 0.12, opacity=0.8))
    parts += [
        line(x, y1, x, y2, 0.15), arrow_head(x, y1, -math.pi / 2), arrow_head(x, y2, math.pi / 2),
        f'<g transform="translate({fmt(x - 1.2)} {fmt((y1 + y2) / 2)}) rotate(-90)">'
        + text(0, 0, label, size, MONO_FONT, 400, "middle") + "</g>",
    ]
    return "\n".join(parts)


def header():
    x, y = 18, 18
    return "\n".join([
        text(x, y + 20.5, "CYBORG HAND", 27, TITLE_FONT, 700, spacing=0.4),
        line(x + 126, y + 3, x + 126, y + 21, 0.3),
        text(x + 130, y + 8.5, "MAIN MÉCANIQUE HYDRAULIQUE", 6.2, LABEL_FONT, 600, spacing=0.5),
        text(x + 130, y + 15.2, "MEGA CYBORG HAND · THAMES &amp; KOSMOS 620501", 4.2, LABEL_FONT, 500, spacing=0.35, opacity=0.9),
        text(x + 130, y + 20.5, "PLAN D'ENSEMBLE · MODÈLE PARAMÉTRIQUE D'APRÈS MANUEL ET PHOTOS", 2.7, MONO_FONT, 400, opacity=0.7),
    ])


def specs_block():
    x, y = 300, 21
    rows = [
        ("LONGUEUR", "406 MM (16 POUCES)"),
        ("TRANSMISSION", "4 CIRCUITS HYDRAULIQUES À EAU"),
        ("ÉNERGIE", "LA MAIN · NI MOTEUR NI PILE"),
        ("COMPOSITION", "203 PIÈCES"),
    ]
    parts = []
    for i, (key, value) in enumerate(rows):
        yy = y + i * 5.4
        parts.append(text(x, yy, key, 2.5, MONO_FONT, 400, opacity=0.7))
        parts.append(text(402, yy, value, 3.3, LABEL_FONT, 600, "end", spacing=0.2))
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
    for i, (_, label, _) in enumerate(PARTS):
        yy = y + 6.5 + i * 5.5
        parts.append(f'<circle cx="{fmt(x + 2.2)}" cy="{fmt(yy - 1.0)}" r="2.2" fill="{BLUE}" stroke="{INK}" stroke-width="0.25"/>')
        parts.append(text(x + 2.2, yy, str(i + 1), 2.8, TITLE_FONT, 700, "middle"))
        parts.append(text(x + 6.2, yy, label, 2.55, LABEL_FONT, 600, spacing=0.08))
    return "\n".join(parts)


def projection_symbol(x, y):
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


def phantom(view, data):
    """Dashed outline of an alternative position, drawn with the placement of the main view."""
    rings = sorted(data["fill"], key=len)[-1:]
    return f'<path d="{view.path(rings, close=True)}" fill="none" stroke="{INK}" stroke-width="0.16" stroke-opacity="0.85" stroke-dasharray="1.4 0.8"/>'


def arc(center, radius, start_deg, end_deg):
    """Arc with an arrow at its end; angles in degrees, counter-clockwise on the sheet."""
    cx, cy = center
    a0, a1 = math.radians(start_deg), math.radians(end_deg)
    x0, y0 = cx + radius * math.cos(a0), cy - radius * math.sin(a0)
    x1, y1 = cx + radius * math.cos(a1), cy - radius * math.sin(a1)
    sweep = 1 if end_deg < start_deg else 0
    tangent = math.atan2(-math.cos(a1), -math.sin(a1)) if sweep == 0 else math.atan2(math.cos(a1), math.sin(a1))
    return "\n".join([
        f'<path d="M{fmt(x0)} {fmt(y0)} A{radius} {radius} 0 0 {sweep} {fmt(x1)} {fmt(y1)}" fill="none" stroke="{INK}" stroke-width="0.15"/>',
        arrow_head(x1, y1, tangent),
    ])


def orthographic_views(side, top, lifted, thumb_out):
    parts = [
        phantom(side, lifted), phantom(top, thumb_out),
        side.svg((0.3, 0.17, 0.11, 0.05), 0.12),
        top.svg((0.3, 0.17, 0.11, 0.05), 0.12),
    ]
    # Finger lift, shown about the axis of the gear sector.
    axis = side.joint("lift_axis")
    tip = side.joint("middle_tip")
    start = math.degrees(math.atan2(axis[1] - tip[1], tip[0] - axis[0]))
    start = start % 360
    radius = round(math.hypot(tip[0] - axis[0], tip[1] - axis[1]) + 4, 2)
    parts.append(arc(axis, radius, start - 3, start - 70))
    mid = math.radians(start - 33)
    parts.append(text(axis[0] + (radius + 2.6) * math.cos(mid), axis[1] - (radius + 2.6) * math.sin(mid), "70°", 2.6, MONO_FONT, 400, "end"))
    parts.append(f'<circle cx="{fmt(axis[0])}" cy="{fmt(axis[1])}" r="0.6" fill="{INK}"/>')
    # Dimensions.
    parts.append(vertical_dimension(side.x0 + side.width + 6, side.y0 - side.height, side.y0, f"{side.v_max - side.v_min:.0f}", side.x0 + side.width * 0.94, side.x0 + side.width * 0.47))
    parts.append(aligned_dimension(side.joint("middle_mcp"), side.joint("middle_pip"), -6, "61", 2.0))
    parts.append(aligned_dimension(side.joint("middle_pip"), side.joint("middle_dip"), -6, "29", 2.0))
    top_bottom = top.y0
    parts.append(horizontal_dimension(top.x0, top.x0 + top.width, top.y0 - top.height - 4.5, "406", top.y0 - top.height + 22))
    a, b = top.joint("width_b")[1], top.joint("width_a")[1]
    parts.append(vertical_dimension(top.x0 + top.width + 6, a, b, "130", top.joint("width_b")[0], top.joint("width_a")[0]))
    out_y = max(p[1] for ring in thumb_out["fill"] for p in [top.point(*q) for q in ring])
    parts.append(text(top.joint("thumb_tip")[0] + 1, out_y - 0.5, "POUCE À 90°", 2.2, MONO_FONT, 400, "end", opacity=0.85))
    parts.append(text(side.x0 + side.width * 0.8, side.y0 - 5, "VUE CÔTÉ POUCE", 2.6, LABEL_FONT, 600, "middle", spacing=0.4))
    parts.append(text(top.x0 + top.width * 0.72, top_bottom + 6, "VUE DE DESSUS", 2.6, LABEL_FONT, 600, "middle", spacing=0.4))
    return "\n".join(parts)


# ---- Section of a finger circuit, scale 1:1 ----

def rect(x, y, w, h, fill="none", width=0.25, rx=0.0, opacity=1.0):
    return f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{width}" stroke-opacity="{opacity}"/>'


def spring(x0, x1, y, half, turns):
    step = (x1 - x0) / (2 * turns)
    points = [(x0 + i * step, y + (half if i % 2 else -half)) for i in range(2 * turns + 1)]
    return '<path d="M' + " L".join(f"{fmt(a)} {fmt(b)}" for a, b in points) + f'" fill="none" stroke="{INK}" stroke-width="0.28"/>'


def leader(x, y, label_x, label_y, label, anchor="start"):
    end_x = label_x + (1.5 if anchor == "start" else -1.5)
    end_y = label_y + 0.7 if label_y < y else label_y - 2.3
    return "\n".join([
        f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="0.5" fill="{INK}"/>',
        line(x, y, end_x, end_y, 0.13),
        text(label_x, label_y, label, 2.2, MONO_FONT, 400, anchor),
    ])


def arrow(x0, x1, y):
    direction = 0 if x1 > x0 else math.pi
    return line(x0, y, x1, y, 0.5) + arrow_head(x1, y, direction, 2.6)


def hydraulic_section(x, y):
    """Master G1 (top) and slave G3 (bottom) joined by their tube, fingers open."""
    defs = (
        f'<defs><pattern id="cut" width="1.1" height="1.1" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="1.1" stroke="{INK}" stroke-width="0.22"/></pattern>'
        f'<pattern id="water" width="3.2" height="1.8" patternUnits="userSpaceOnUse">'
        f'<path d="M0.3 0.5 h1.5 M1.9 1.4 h1.2" stroke="{INK_SOFT}" stroke-width="0.16"/></pattern></defs>'
    )
    cut, water = "url(#cut)", "url(#water)"
    wall = 1.1
    parts = [defs]
    # Tube first, so that the cylinders overlap its ends.
    left = x + 4
    g1_nose = x + 20
    g3_nose = x + 20
    y1, y3 = y, y + 33
    tube_path = f"M{fmt(g1_nose + 1)} {fmt(y1)} H{fmt(left + 7)} C{fmt(left - 5)} {fmt(y1)} {fmt(left - 5)} {fmt(y3 + 17)} {fmt(left + 8)} {fmt(y3 + 17)} H{fmt(g3_nose + 0.5)} C{fmt(g3_nose + 4.4)} {fmt(y3 + 17)} {fmt(g3_nose + 4.4)} {fmt(y3 + 15.5)} {fmt(g3_nose + 4.4)} {fmt(y3 + 10)}"
    parts.append(f'<path d="{tube_path}" fill="none" stroke="{INK}" stroke-width="4.3" stroke-linecap="butt"/>')
    parts.append(f'<path d="{tube_path}" fill="none" stroke="{BLUE}" stroke-width="3.8" stroke-linecap="butt"/>')
    parts.append(f'<path d="{tube_path}" fill="none" stroke="{INK_SOFT}" stroke-width="0.2" stroke-dasharray="1.8 1.2"/>')

    # G1: barrel 40 mm, bore 10.6, piston pulled out.
    bx, length, r = g1_nose + 6, 40, 6.4
    parts += [
        rect(g1_nose, y1 - 1.9, 6, 3.8, BLUE_DEEP),
        rect(bx, y1 - r, length, 2 * r, BLUE_DEEP),
        rect(bx, y1 - r, length, wall, cut), rect(bx, y1 + r - wall, length, wall, cut),
        rect(bx, y1 - r, wall * 1.4, 2 * r - 0, cut),
        rect(bx + wall * 1.4, y1 - r + wall, 29, 2 * (r - wall), water, 0.12),
        rect(g1_nose, y1 - 0.9, 6 + wall * 1.4, 1.8, BLUE, 0.15),
        rect(bx + 30.5, y1 - r + wall, 3.2, 2 * (r - wall), INK, 0.2, 0.6),
        rect(bx + 33.7, y1 - 2.5, 62, 5, BLUE_DEEP, 0.25),
        rect(bx + 34.2, y1 - 4.4, 4.4, 8.8, BLUE_DEEP, 0.25),
    ]
    collar = bx + length
    parts += [rect(collar - 0.6, y1 - 8.5, 6.4, 5.8, cut), rect(collar - 0.6, y1 + 2.7, 6.4, 5.8, cut)]
    parts.append(spring(collar + 6, collar + 54, y1, 4.2, 15))
    parts.append(f'<circle cx="{fmt(collar + 58)}" cy="{fmt(y1)}" r="6.7" fill="{BLUE_DEEP}" stroke="{INK}" stroke-width="0.35"/>')
    parts.append(f'<circle cx="{fmt(collar + 58)}" cy="{fmt(y1)}" r="2" fill="none" stroke="{INK}" stroke-width="0.25"/>')
    parts.append(line(g1_nose - 3, y1, collar + 68, y1, 0.1, opacity=0.7, dash="3 0.8 0.6 0.8"))
    parts.append(arrow(collar + 80, collar + 68, y1))
    parts.append(text(collar + 69, y1 - 2.2, "LE DOIGT TIRE", 2.2, MONO_FONT, 400))

    # G3: barrel 33 mm, bore 16.8, piston retracted against the nozzle end.
    gx, length3, r3 = g3_nose, 33, 9.5
    parts += [
        rect(gx, y3 - r3, length3, 2 * r3, BLUE_DEEP),
        rect(gx, y3 - r3, length3, wall, cut), rect(gx, y3 + r3 - wall, length3, wall, cut),
        rect(gx, y3 - r3, 1.5, 2 * r3, cut),
        rect(gx + 1.5, y3 - r3 + wall, 5.5, 2 * (r3 - wall), water, 0.12),
        rect(gx + 3.4, y3 + r3 - wall, 2, 6, BLUE, 0.15),
        rect(gx + 7, y3 - r3 + wall, 3.4, 2 * (r3 - wall), INK, 0.2, 0.6),
        rect(gx + 10.4, y3 - 2.6, 45, 5.2, BLUE_DEEP, 0.25),
        rect(gx + 10.4, y3 - 6, 4, 12, BLUE_DEEP, 0.25),
    ]
    c3 = gx + length3
    parts += [rect(c3 - 0.6, y3 - 12.2, 8.6, 9.4, cut), rect(c3 - 0.6, y3 + 2.8, 8.6, 9.4, cut)]
    parts.append(spring(gx + 14.6, c3 - 0.8, y3, 5.4, 7))
    parts.append(f'<circle cx="{fmt(gx + 57)}" cy="{fmt(y3)}" r="4.2" fill="{BLUE_DEEP}" stroke="{INK}" stroke-width="0.35"/>')
    parts.append(f'<circle cx="{fmt(gx + 57)}" cy="{fmt(y3)}" r="1.9" fill="none" stroke="{INK}" stroke-width="0.25"/>')
    parts.append(line(gx - 4, y3, gx + 66, y3, 0.1, opacity=0.7, dash="3 0.8 0.6 0.8"))
    parts.append(arrow(gx + 64, gx + 76, y3))
    parts.append(text(gx + 64, y3 - 2.2, "LE DOIGT SE FERME", 2.2, MONO_FONT, 400))

    # Labels.
    parts += [
        leader(bx + 14, y1 - 3, bx + 6, y1 - 10.5, "EAU"),
        leader(bx + 32, y1 - 2.5, bx + 22, y1 - 10.5, "JOINT P3"),
        leader(collar + 2.6, y1 - 6, collar + 6, y1 - 10.5, "BAGUE F11 · F12"),
        leader(collar + 30, y1 - 4.2, collar + 38, y1 - 10.5, "RESSORT P6 · 55 LIBRE"),
        leader(collar + 46, y1 + 1.6, collar + 44, y1 + 12, "TIGE F1"),
        text(bx, y1 + 11.6, "G1 · VÉRIN MAÎTRE", 2.8, LABEL_FONT, 600, spacing=0.3),
        leader(gx + 8.6, y3 - 5, gx - 4, y3 - 13.4, "JOINT P4"),
        leader(gx + 22, y3 - 5.4, gx + 15, y3 - 13.4, "RESSORT P5 · 30 LIBRE"),
        leader(c3 + 4, y3 + 8, c3 + 12, y3 + 13.4, "BAGUE F7 · F8"),
        leader(gx + 47, y3 - 1.6, c3 + 12, y3 - 9, "TIGE F13"),
        text(gx + 13, y3 + 19, "G3 · VÉRIN RÉCEPTEUR", 2.8, LABEL_FONT, 600, spacing=0.3),
        f'<g transform="translate({fmt(left - 5.6)} {fmt(y1 + 25)}) rotate(-90)">' + text(0, 0, "TUBE P8 · 12 CM", 2.2, MONO_FONT, 400, "middle") + "</g>",
    ]
    note_x = x + 112
    for i, row in enumerate([
        "G3 EST PLUS LARGE QUE G1 :",
        "PLUS DE FORCE, MOINS DE COURSE.",
        "LES RESSORTS ROUVRENT LA MAIN.",
        "POUCE : MÊME PRINCIPE, G2 VERS G3,",
        "TUBE DE 34 CM.",
    ]):
        parts.append(text(note_x, y3 + 3 + i * 3.9, row, 2.2, MONO_FONT, 400, opacity=0.85))
    return "\n".join(parts)


def settings_table(x, y, width):
    row_h = 6.2
    columns = [0, 35, 74]
    heads = ["RÉGLAGE", "COMMANDE", "AMPLITUDE"]
    height = row_h * (len(SETTINGS) + 1)
    parts = [text(x, y - 4, "TABLEAU DES RÉGLAGES", 3.6, LABEL_FONT, 600, spacing=0.4)]
    parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{fmt(height)}" fill="none" stroke="{INK}" stroke-width="0.3"/>')
    for c, head in zip(columns, heads):
        parts.append(text(x + c + 1.6, y + 4, head, 2.2, MONO_FONT, 400, opacity=0.75))
        if c:
            parts.append(line(x + c, y, x + c, y + height, 0.12, opacity=0.6))
    for i, (name, control, value) in enumerate(SETTINGS):
        yy = y + row_h * (i + 1)
        parts.append(line(x, yy, x + width, yy, 0.25 if i == 0 else 0.1, opacity=1 if i == 0 else 0.5))
        parts.append(text(x + 1.6, yy + 4.1, name, 2.75, LABEL_FONT, 600, spacing=0.12))
        parts.append(text(x + columns[1] + 1.6, yy + 4.1, control, 2.6, LABEL_FONT, 500, spacing=0.1))
        parts.append(text(x + columns[2] + 1.6, yy + 4.1, value, 2.6, LABEL_FONT, 500, spacing=0.1))
    return "\n".join(parts)


def loads_table(x, y, width):
    parts = [text(x, y - 4, "CHARGES MAXIMALES", 3.6, LABEL_FONT, 600, spacing=0.4)]
    for i, (name, value) in enumerate(LOADS):
        yy = y + 1 + i * 5
        parts.append(text(x, yy, name, 2.5, MONO_FONT, 400, opacity=0.8))
        parts.append(text(x + width, yy, value, 3.3, LABEL_FONT, 600, "end", spacing=0.2))
        parts.append(line(x, yy + 1.5, x + width, yy + 1.5, 0.1, opacity=0.35))
    return "\n".join(parts)


def title_block(x, y, width, height):
    cells = [
        (0, 0, 1.0, 13, "DÉSIGNATION", "MEGA CYBORG HAND", 4.6),
        (0, 13, 1.0, 9, "CONCEPTION · RELEVÉ", "THAMES &amp; KOSMOS 620501 · MODÈLE BUILD123D", 2.7),
        (0, 22, 0.25, 9, "FORMAT", "A3", 3.6),
        (0.25, 22, 0.25, 9, "UNITÉS", "mm", 3.6),
        (0.5, 22, 0.25, 9, "ÉCHELLES", "1:2 · 1:4 · 1:1", 2.5),
        (0.75, 22, 0.25, 9, "FEUILLE", "1 / 1", 3.6),
        (0, 31, 0.5, 9, "DATE", "25.11.2026", 3.4),
        (0.5, 31, 0.5, 9, "PROPRIÉTAIRE", "ALEXANDRE", 3.4),
    ]
    parts = [f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{BLUE_DEEP}" fill-opacity="0.35" stroke="{INK}" stroke-width="0.5"/>']
    for fx, fy, fw, fh, key, value, size in cells:
        cx, cy, cw = x + fx * width, y + fy, fw * width
        parts.append(f'<rect x="{fmt(cx)}" y="{fmt(cy)}" width="{fmt(cw)}" height="{fh}" fill="none" stroke="{INK}" stroke-width="0.18"/>')
        parts.append(text(cx + 1.4, cy + 2.6, key, 1.8, MONO_FONT, 400, opacity=0.7))
        parts.append(text(cx + 1.4, cy + fh - 2.2, value, size, LABEL_FONT if size < 4 else TITLE_FONT, 600 if size < 4 else 700, spacing=0.1 if size < 2.6 else 0.2))
    return "\n".join(parts)


def main(views_path, output_path):
    data = json.loads(Path(views_path).read_text())
    hero = View(data["hero"]["views"]["hero"], 0.5, 120, 198)
    side = View(data["ortho"]["views"]["side"], 0.25, 232, 137, align="corner")
    top = View(data["ortho"]["views"]["top"], 0.25, 232, 191, align="corner")

    body = [
        background(), frame(), header(), specs_block(),
        line(18, 50, 402, 50, 0.25, opacity=0.6),
        hero.svg((0.42, 0.22, 0.14, 0.05), 0.1),
    ]
    for number, (anchor, _, offset) in enumerate(PARTS, start=1):
        body.append(balloon(hero.joint(anchor), offset, number))
    body += [
        section_title(22, 64, "A", "VUE D'ENSEMBLE", "MAIN DROITE · DOIGTS OUVERTS · ÉCH. 1:2"),
        scale_bar(158, 196, 0.5, "ÉCH. 1:2"),
        text(262, 57, "VUES ORTHOGONALES · ÉCH. 1:4", 3.0, LABEL_FONT, 600, spacing=0.4),
        orthographic_views(side, top, data["lifted"]["views"]["side"], data["thumb_out"]["views"]["top"]),
        nomenclature(352, 62),
        projection_symbol(354, 178),
        line(18, 202, 402, 202, 0.25, opacity=0.6),
        text(18, 207.5, "CIRCUIT D'UN DOIGT · COUPE ÉCH. 1:1 · MAIN OUVERTE", 3.0, LABEL_FONT, 600, spacing=0.4),
        hydraulic_section(18, 226),
        settings_table(206, 216, 116),
        text(206, 271, "COTES FABRICANT : 406 MM, TUBES DE 12 ET 34 CM. AUTRES COTES RELEVÉES SUR PHOTO ET MANUEL.", 1.8, MONO_FONT, 400, opacity=0.65),
        text(206, 274.5, "INTÉRIEUR DES VÉRINS SCHÉMATISÉ. ANGLES ET CHARGES : MANUEL ET EMBALLAGE.", 1.8, MONO_FONT, 400, opacity=0.65),
        loads_table(332, 216, 70),
        title_block(332, 240, 70, 40),
    ]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SHEET_W}mm" height="{SHEET_H}mm" '
        f'viewBox="0 0 {SHEET_W} {SHEET_H}" stroke-linecap="round" stroke-linejoin="round">\n'
        + "\n".join(body) + "\n</svg>\n"
    )
    Path(output_path).write_text(svg)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
