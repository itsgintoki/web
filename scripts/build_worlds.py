"""Procedural generator for the /worlds.html infinite-horizon playground and lazy-loaded worlds/*.json packs."""
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

rng = random.Random(108)


def wobble_line(x1, y1, x2, y2, step=12.0, amp=0.65):
    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1e-3:
        return f"M{x1:.1f} {y1:.1f}"
    n = max(1, int(round(dist / step)))
    nx, ny = -dy / dist, dx / dist
    pts = [(x1, y1)]
    for i in range(1, n):
        t = i / n
        off = rng.uniform(-amp, amp)
        pts.append((x1 + dx * t + nx * off, y1 + dy * t + ny * off))
    pts.append((x2, y2))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for x, y in pts[1:]:
        d += f"L{x:.1f} {y:.1f}"
    return d


def wobble_poly(points, closed=False, step=12.0, amp=0.6):
    if len(points) < 2:
        return ""
    all_pts = list(points) + ([points[0]] if closed else [])
    full = []
    for i in range(len(all_pts) - 1):
        x1, y1 = all_pts[i]
        x2, y2 = all_pts[i + 1]
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist < 1e-3:
            continue
        n = max(1, int(round(dist / step)))
        nx, ny = -dy / dist, dx / dist
        if i == 0:
            full.append((x1, y1))
        for k in range(1, n):
            t = k / n
            off = rng.uniform(-amp, amp)
            full.append((x1 + dx * t + nx * off, y1 + dy * t + ny * off))
        full.append((x2, y2))
    if not full:
        return ""
    d = f"M{full[0][0]:.1f} {full[0][1]:.1f}"
    for x, y in full[1:]:
        d += f"L{x:.1f} {y:.1f}"
    if closed:
        d += "Z"
    return d


def wobble_arch(cx, base_y, r, leg_h, amp=0.5):
    pts = []
    x_l = cx - r
    x_r = cx + r
    steps_leg = max(2, int(leg_h / 10))
    for i in range(steps_leg + 1):
        t = i / steps_leg
        pts.append((x_l + rng.uniform(-amp, amp), base_y - t * leg_h))
    steps_arc = 10
    for i in range(1, steps_arc):
        ang = math.pi * (1 - i / steps_arc)
        ax = cx + r * math.cos(ang) + rng.uniform(-amp, amp)
        ay = (base_y - leg_h) - r * math.sin(ang) + rng.uniform(-amp, amp)
        pts.append((ax, ay))
    for i in range(steps_leg + 1):
        t = i / steps_leg
        pts.append((x_r + rng.uniform(-amp, amp), (base_y - leg_h) + t * leg_h))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for x, y in pts[1:]:
        d += f"L{x:.1f} {y:.1f}"
    return d


def wobble_dome(cx, base_y, rx, ry, pointed=0.0, amp=0.45):
    pts = []
    steps = 16
    for i in range(steps + 1):
        t = i / steps
        ang = math.pi * (1 - t)
        x = cx + rx * math.cos(ang) + rng.uniform(-amp, amp)
        y = base_y - ry * math.sin(ang)
        if pointed:
            y -= pointed * (math.sin(ang) ** 3)
        pts.append((x, y + rng.uniform(-amp, amp)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for x, y in pts[1:]:
        d += f"L{x:.1f} {y:.1f}"
    return d


def wobble_circle(cx, cy, r, steps=16, amp=0.45):
    pts = []
    for i in range(steps):
        ang = 2 * math.pi * i / steps
        pts.append((cx + r * math.cos(ang) + rng.uniform(-amp, amp), cy + r * math.sin(ang) + rng.uniform(-amp, amp)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for x, y in pts[1:]:
        d += f"L{x:.1f} {y:.1f}"
    return d + "Z"


def draw_tree_deciduous(cx, base_y, h, r, cls="illus-sage"):
    p = [f'<path class="illus-trunk" stroke-width="1.3" d="{wobble_line(cx, base_y, cx + rng.uniform(-2, 2), base_y - h * 0.6, 8, 0.5)}"/>']
    if h > 28:
        p.append(f'<path class="illus-trunk" stroke-width="1" d="{wobble_line(cx, base_y - h * 0.45, cx - r * 0.4, base_y - h * 0.68, 7, 0.4)}"/>')
        p.append(f'<path class="illus-trunk" stroke-width="1" d="{wobble_line(cx, base_y - h * 0.52, cx + r * 0.42, base_y - h * 0.72, 7, 0.4)}"/>')
    cy = base_y - h * 0.74
    p.append(f'<path class="{cls} leaf-fill" stroke-width="1.35" d="{wobble_circle(cx, cy, r, 14, 0.9)}"/>')
    p.append(f'<path class="{cls}" stroke-width="0.95" opacity="0.6" d="{wobble_circle(cx - r * 0.25, cy - r * 0.12, r * 0.52, 10, 0.7)}"/>')
    return "\n".join(p)


def draw_pine(cx, base_y, h, w, cls="illus-sage"):
    p = [f'<path class="illus-trunk" stroke-width="1.35" d="{wobble_line(cx, base_y, cx, base_y - h * 0.42, 8, 0.4)}"/>']
    tiers = [
        (base_y - h * 0.25, base_y - h * 0.62, w),
        (base_y - h * 0.48, base_y - h * 0.82, w * 0.76),
        (base_y - h * 0.68, base_y - h, w * 0.52),
    ]
    for y_bot, y_top, tw in tiers:
        p.append(f'<path class="{cls} leaf-fill" stroke-width="1.25" d="{wobble_poly([(cx - tw, y_bot), (cx, y_top), (cx + tw, y_bot)], True, 9, 0.7)}"/>')
    return "\n".join(p)


def draw_palm(cx, base_y, h, tilt, cls="illus-sage"):
    mid_x = cx + tilt * 0.45
    top_x = cx + tilt
    top_y = base_y - h
    p = [f'<path class="illus-trunk" stroke-width="1.6" d="{wobble_poly([(cx, base_y), (mid_x, base_y - h * 0.55), (top_x, top_y)], False, 8, 0.55)}"/>']
    for ang_deg in [-155, -125, -80, -35, 10, 40]:
        a = math.radians(ang_deg)
        ex = top_x + math.cos(a) * 18
        ey = top_y + math.sin(a) * 12 + 4
        mx = top_x + math.cos(a) * 10
        my = top_y + math.sin(a) * 8 - 3
        p.append(f'<path class="{cls}" stroke-width="1.15" d="{wobble_poly([(top_x, top_y), (mx, my), (ex, ey)], False, 6, 0.5)}"/>')
    return "\n".join(p)


def draw_rock_craters(cx, base_y, rx, ry):
    p = [
        f'<path class="illus-ink" fill="var(--paper)" fill-opacity="0.7" stroke-width="1.2" d="{wobble_poly([(cx - rx, base_y), (cx - rx * 0.55, base_y - ry), (cx + rx * 0.35, base_y - ry * 0.82), (cx + rx, base_y)], False, 8, 0.7)}"/>',
        f'<path class="illus-amber" stroke-width="0.9" opacity="0.6" d="{wobble_line(cx - rx * 0.35, base_y - ry * 0.4, cx - rx * 0.1, base_y - 4, 6, 0.4)}"/>',
    ]
    return "\n".join(p)


def ground_arches(w, water_y=240):
    p = []
    n_arches = max(3, round(w / 32))
    step = w / n_arches
    for k in range(n_arches):
        ax = (k + 0.5) * step
        p.append(f'<path class="illus-amber" stroke-width="0.95" opacity="0.78" d="{wobble_arch(ax, water_y, min(11.0, step * 0.35), 7, 0.3)}"/>')
    return "\n".join(p)


def build_bg_parallax(kind):
    y = 224
    if kind == "himalayas":
        pts = [(0, 198), (90, 174), (195, 192), (310, 148), (430, 184), (560, 140), (690, 180), (820, 152), (960, 188), (1100, 144), (1240, 178), (1350, 166), (1440, 198)]
        return f'<path class="illus-ink" stroke-width="1.05" d="{wobble_poly(pts, False, 18, 0.8)}"/>'
    if kind == "nyc":
        boxes = [(40, 162, 55), (120, 138, 42), (190, 172, 62), (285, 128, 48), (370, 154, 66), (480, 134, 44), (575, 168, 72), (680, 124, 52), (770, 156, 60), (880, 140, 46), (975, 164, 68), (1090, 132, 48), (1190, 160, 64), (1300, 144, 52)]
        pts = [(0, y)]
        for bx, by, bw in boxes:
            pts.extend([(bx, y), (bx, by), (bx + bw, by), (bx + bw, y)])
        pts.append((1440, y))
        return f'<path class="illus-ink" stroke-width="1" d="{wobble_poly(pts, False, 14, 0.45)}"/>'
    if kind == "tokyo":
        fuji = wobble_poly([(0, 212), (210, 206), (340, 148), (375, 148), (505, 206), (720, 208), (910, 154), (960, 154), (1020, 206), (1190, 162), (1250, 162), (1320, 208), (1440, 212)], False, 16, 0.6)
        snow = wobble_poly([(315, 162), (340, 148), (375, 148), (400, 162), (378, 166), (356, 159), (334, 166)], False, 8, 0.4)
        return f'<path class="illus-ink" stroke-width="1.05" d="{fuji}"/><path class="illus-water" stroke-width="0.9" d="{snow}"/>'
    if kind == "thar":
        pts = [(0, 204), (130, 186), (270, 202), (430, 174), (590, 200), (760, 180), (920, 204), (1100, 176), (1270, 202), (1440, 204)]
        return f'<path class="illus-amber" stroke-width="1.05" d="{wobble_poly(pts, False, 18, 0.6)}"/>'
    if kind == "moon":
        pts = [(0, 206), (110, 188), (190, 198), (320, 176), (450, 202), (610, 182), (760, 200), (900, 174), (1040, 198), (1210, 180), (1340, 196), (1440, 206)]
        return f'<path class="illus-ink" stroke-width="1" d="{wobble_poly(pts, False, 16, 0.65)}"/>'
    if kind == "coast":
        pts = [(0, 212), (180, 210), (260, 186), (380, 194), (520, 212), (820, 212), (910, 182), (1030, 196), (1180, 212), (1440, 212)]
        return f'<path class="illus-water" stroke-width="1.05" d="{wobble_poly(pts, False, 16, 0.55)}"/>'
    if kind == "mariana":
        pts = [(0, 206), (140, 166), (230, 192), (380, 152), (500, 196), (680, 164), (820, 204), (990, 156), (1140, 194), (1290, 168), (1440, 206)]
        return f'<path class="illus-water" stroke-width="1.05" d="{wobble_poly(pts, False, 16, 0.75)}"/>'
    # delhi default subtle tree-line & distant domes
    pts = [(0, 208), (120, 204), (160, 190), (200, 204), (360, 206), (440, 186), (520, 206), (690, 204), (760, 184), (830, 204), (1020, 206), (1120, 188), (1210, 206), (1440, 208)]
    return f'<path class="illus-ink" stroke-width="1" d="{wobble_poly(pts, False, 16, 0.55)}"/>'



def build_delhi_pack():
    Y = 224
    segments = {}
    ig_cx, ig_w = 180, 360
    ig = [ground_arches(ig_w),
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(ig_cx - 46, Y), (ig_cx - 46, 138), (ig_cx + 46, 138), (ig_cx + 46, Y)], False, 10, 0.5)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_poly([(ig_cx - 50, 138), (ig_cx - 50, 126), (ig_cx + 50, 126), (ig_cx + 50, 138)], True, 10, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_poly([(ig_cx - 38, 126), (ig_cx - 38, 118), (ig_cx + 38, 118), (ig_cx + 38, 126)], False, 10, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_dome(ig_cx, 118, 22, 6, 0, 0.3)}"/>',
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_arch(ig_cx, Y, 19, 44, 0.45)}"/>',
          f'<path class="illus-amber" stroke-width="1" d="{wobble_arch(ig_cx, Y, 16, 42, 0.35)}"/>',
          draw_tree_deciduous(46, Y, 34, 14, "illus-sage"), draw_tree_deciduous(314, Y, 36, 15, "illus-gold")]
    segments["india_gate"] = {"w": ig_w, "a": 124, "b": 236, "name": "india gate", "fact": "India Gate (1931) — 42m sandstone memorial arch on Kartavya Path.", "svg": "\n".join(ig)}

    q_cx, q_w = 130, 260
    qm = [ground_arches(q_w)]
    tiers = [(Y, 184, 15, 13.5), (184, 150, 13, 11), (150, 121, 10.5, 9), (121, 97, 8.5, 7.5), (97, 77, 7, 5.5)]
    for i, (yb, yt, rb, rt) in enumerate(tiers):
        qm.append(f'<path class="illus-red" stroke-width="1.35" d="{wobble_poly([(q_cx - rb, yb), (q_cx - rt, yt), (q_cx + rt, yt), (q_cx + rb, yb)], i > 0, 8, 0.4)}"/>')
        qm.append(f'<path class="illus-gold" stroke-width="1.15" d="{wobble_line(q_cx - rt - 2.5, yt, q_cx + rt + 2.5, yt, 6, 0.3)}"/>')
    qm.append(draw_tree_deciduous(34, Y, 32, 13, "illus-sage"))
    qm.append(draw_tree_deciduous(224, Y, 30, 12, "illus-gold"))
    segments["qutub"] = {"w": q_w, "a": 92, "b": 168, "name": "qutub minar", "fact": "Qutub Minar (1199) — 72.5m fluted sandstone & marble minaret, Mehrauli.", "svg": "\n".join(qm)}

    l_cx, l_w = 150, 300
    lt = [ground_arches(l_w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(l_cx - 60, Y), (l_cx - 46, 198), (l_cx - 26, 212)], True, 8, 0.45)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(l_cx + 60, Y), (l_cx + 46, 198), (l_cx + 26, 212)], True, 8, 0.45)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.5" d="{wobble_poly([(l_cx - 44, Y), (l_cx - 26, 174), (l_cx - 6, 206)], True, 8, 0.45)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.5" d="{wobble_poly([(l_cx + 44, Y), (l_cx + 26, 174), (l_cx + 6, 206)], True, 8, 0.45)}"/>',
          f'<path class="illus-red" fill="var(--paper)" stroke-width="1.6" d="{wobble_poly([(l_cx - 18, Y), (l_cx, 152), (l_cx + 18, Y)], True, 8, 0.4)}"/>',
          draw_tree_deciduous(34, Y, 28, 12, "illus-sage")]
    segments["lotus"] = {"w": l_w, "a": 84, "b": 216, "name": "lotus temple", "fact": "Lotus Temple (1986) — 27 free-standing marble petals, Kalkaji.", "svg": "\n".join(lt)}

    h_cx, h_w = 150, 300
    ht = [ground_arches(h_w),
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_poly([(h_cx - 64, Y), (h_cx - 64, 204), (h_cx + 64, 204), (h_cx + 64, Y)], False, 10, 0.45)}"/>',
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(h_cx - 52, 204), (h_cx - 52, 166), (h_cx + 52, 166), (h_cx + 52, 204)], False, 10, 0.45)}"/>',
          f'<path class="illus-red" stroke-width="1.4" d="{wobble_arch(h_cx, 204, 14, 18, 0.4)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.5" d="{wobble_dome(h_cx, 160, 27, 36, 7, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_line(h_cx, 117, h_cx, 106, 6, 0.3)}"/>',
          draw_tree_deciduous(28, Y, 30, 12, "illus-sage")]
    segments["humayun"] = {"w": h_w, "a": 78, "b": 222, "name": "humayun's tomb", "fact": "Humayun's Tomb (1570) — red sandstone charbagh tomb.", "svg": "\n".join(ht)}

    rf_cx, rf_w = 170, 340
    rf = [ground_arches(rf_w),
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(rf_cx - 72, Y), (rf_cx - 72, 174), (rf_cx + 72, 174), (rf_cx + 72, Y)], False, 10, 0.45)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_poly([(rf_cx - 26, 174), (rf_cx - 26, 134), (rf_cx + 26, 134), (rf_cx + 26, 174)], False, 8, 0.4)}"/>',
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_arch(rf_cx, Y, 14, 24, 0.35)}"/>',
          f'<path class="illus-gold" stroke-width="1.25" d="{wobble_dome(rf_cx - 14, 134, 9, 9, 2, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.25" d="{wobble_dome(rf_cx + 14, 134, 9, 9, 2, 0.3)}"/>',
          f'<path class="illus-red" stroke-width="1.2" d="{wobble_line(rf_cx, 134, rf_cx, 108, 6, 0.3)}"/>',
          f'<path class="illus-amber" stroke-width="1.3" d="{wobble_poly([(rf_cx, 108), (rf_cx + 16, 112), (rf_cx, 116)], True, 6, 0.3)}"/>']
    segments["red_fort"] = {"w": rf_w, "a": 88, "b": 252, "name": "red fort", "fact": "Red Fort (1648) — Lahori Gate & red sandstone ramparts of Shahjahanabad.", "svg": "\n".join(rf)}

    sb_cx, sb_w = 170, 340
    sb = [ground_arches(sb_w),
          f'<path class="illus-ink" stroke-width="2" d="{wobble_poly([(sb_cx + 38, Y), (sb_cx - 10, 146), (sb_cx - 28, 96)], False, 10, 0.5)}"/>',
          f'<path class="illus-gold" stroke-width="1.4" d="{wobble_poly([(sb_cx - 28, 96), (sb_cx - 32, 82), (sb_cx - 22, 84), (sb_cx - 20, 96)], True, 6, 0.3)}"/>']
    for sx in range(44, 160, 22):
        sb.append(f'<path class="illus-amber" stroke-width="0.9" opacity="0.72" d="{wobble_line(sb_cx - 22, 108, sb_cx - sx, Y, 10, 0.35)}"/>')
    for sx in range(60, 145, 22):
        sb.append(f'<path class="illus-amber" stroke-width="0.9" opacity="0.72" d="{wobble_line(sb_cx - 10, 140, sb_cx + sx, Y, 10, 0.35)}"/>')
    segments["signature_bridge"] = {"w": sb_w, "a": 50, "b": 290, "name": "signature bridge", "fact": "Signature Bridge (2018) — 154m asymmetric steel pylon across the Yamuna.", "svg": "\n".join(sb)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_arches(220) + "\n" + draw_tree_deciduous(55, Y, 36, 15, "illus-sage") + "\n" + draw_tree_deciduous(115, Y, 44, 18, "illus-gold") + "\n" + draw_tree_deciduous(175, Y, 30, 13, "illus-amber")},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_arches(200) + "\n" + draw_tree_deciduous(60, Y, 40, 16, "illus-gold") + "\n" + draw_tree_deciduous(140, Y, 34, 14, "illus-sage")},
    }
    boats = [f'<g class="world-boat" transform="translate({bx} 250)"><path class="illus-water" fill="var(--paper)" stroke-width="1.2" d="{wobble_poly([(-14, 0), (14, 0), (9, 5), (-9, 5)], True, 6, 0.3)}"/><path class="illus-amber" stroke-width="1.15" d="{wobble_line(0, 0, 0, -18, 6, 0.25)}"/><path class="illus-gold" fill="var(--paper)" stroke-width="1.1" d="{wobble_poly([(0, -17), (10, -4), (0, -4)], True, 6, 0.3)}"/></g>' for bx in (170, 560, 1040)]

    return {
        "id": "delhi",
        "label": "New Delhi",
        "meta": "28.6139° N · 77.2090° E · 216m",
        "physics": "1.00g · flat tarmac",
        "gravity": 760,
        "jumpVel": -185,
        "cruise": 325,
        "drag": 4.2,
        "biomeSound": "delhi",
        "skyMode": "solar",
        "skyCue": "delhi sky · sun",
        "waterLabel": "yamuna river",
        "waterFact": "Wooden skiff drifting along the Yamuna embankment.",
        "terrain": {"amp": 0, "freq": 0.004, "amp2": 0, "freq2": 0.01},
        "milestones": ["Connaught Loop", "Rajpath Marker", "Yamuna Overlook", "Mehrauli Ridge"],
        "cycle": ["india_gate", "g0", "qutub", "g1", "lotus", "g0", "humayun", "g1", "red_fort", "g0", "signature_bridge", "g1"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "vehicle": "bike",
    }


def build_himalayas_pack():
    Y = 228
    segments = {}
    w = 340
    kd = [ground_arches(w),
          f'<path class="illus-ink" stroke-width="1.35" d="{wobble_poly([(65, Y), (65, 198), (95, 198), (95, Y)], False, 8, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_dome(80, 198, 12, 16, 4, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.2" d="{wobble_line(80, 178, 80, 164, 6, 0.25)}"/>',
          f'<path class="illus-ink" stroke-width="1.35" d="{wobble_line(265, Y, 265, 146, 10, 0.4)}"/>',
          f'<path class="illus-ink" stroke-width="1.35" d="{wobble_line(80, 164, 265, 148, 16, 0.6)}"/>']
    flag_cls = ["illus-water", "illus-ink", "illus-red", "illus-sage", "illus-gold"]
    for i, fx in enumerate(range(98, 256, 14)):
        t = (fx - 80) / 185.0
        fy = 164 * (1 - t) + 148 * t + math.sin(t * math.pi) * 14
        kd.append(f'<path class="{flag_cls[i % 5]}" stroke-width="1.15" d="{wobble_poly([(fx, fy), (fx + 9, fy), (fx + 9, fy + 10), (fx, fy + 10)], True, 5, 0.35)}"/>')
    kd.append(draw_pine(32, Y, 48, 13))
    kd.append(draw_pine(308, Y, 52, 14))
    segments["khardung"] = {"w": w, "a": 60, "b": 275, "name": "khardung pass", "fact": "Khardung La (5,359m) — stone chorten & fluttering prayer flags over Leh.", "svg": "\n".join(kd)}

    w, cx = 360, 180
    th = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.3" d="{wobble_poly([(cx - 88, Y), (cx - 72, 182), (cx + 76, 182), (cx + 88, Y)], False, 10, 0.5)}"/>',
          f'<path class="illus-ink" stroke-width="1.35" d="{wobble_poly([(cx - 60, 182), (cx - 56, 152), (cx + 56, 152), (cx + 60, 182)], False, 10, 0.45)}"/>',
          f'<path class="illus-red" stroke-width="1.4" d="{wobble_poly([(cx - 38, 152), (cx - 35, 126), (cx + 35, 126), (cx + 38, 152)], False, 8, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.45" d="{wobble_poly([(cx - 42, 126), (cx - 24, 114), (cx + 24, 114), (cx + 42, 126)], True, 8, 0.35)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_line(cx, 114, cx, 102, 5, 0.25)}"/>']
    for wx in range(cx - 44, cx + 48, 16):
        th.append(f'<path class="illus-red" stroke-width="0.9" d="{wobble_poly([(wx - 3, 166), (wx + 3, 166), (wx + 3, 174), (wx - 3, 174)], True, 5, 0.25)}"/>')
    segments["thiksey"] = {"w": w, "a": 85, "b": 275, "name": "thiksey gompa", "fact": "Thiksey Monastery (1430) — twelve-storey Ladakhi hillside complex.", "svg": "\n".join(th)}

    w, cx = 380, 190
    sk = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 140, Y), (cx - 72, 128), (cx - 34, 156), (cx + 12, 86), (cx + 68, 148), (cx + 112, 126), (cx + 148, Y)], False, 12, 0.7)}"/>',
          f'<path class="illus-water" stroke-width="1.15" d="{wobble_poly([(cx - 12, 116), (cx + 12, 86), (cx + 34, 114), (cx + 18, 110), (cx + 4, 122), (cx - 4, 112)], False, 7, 0.5)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.7" d="{wobble_line(cx + 12, 86, cx - 22, 200, 12, 0.6)}"/>',
          draw_pine(28, Y, 44, 11), draw_pine(352, Y, 46, 12)]
    segments["stok_kangri"] = {"w": w, "a": 70, "b": 310, "name": "stok kangri", "fact": "Stok Kangri (6,153m) — glaciated summit overlooking the Indus valley.", "svg": "\n".join(sk)}

    w, cx = 280, 140
    st = [ground_arches(w),
          f'<path class="illus-ink" stroke-width="1.35" d="{wobble_poly([(cx - 58, Y), (cx - 58, 194), (cx + 58, 194), (cx + 58, Y)], False, 9, 0.4)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.5" d="{wobble_dome(cx, 194, 34, 42, 0, 0.45)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_poly([(cx - 10, 152), (cx - 10, 140), (cx + 10, 140), (cx + 10, 152)], True, 6, 0.3)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_line(cx, 140, cx, 114, 6, 0.25)}"/>',
          draw_pine(36, Y, 46, 12), draw_pine(244, Y, 44, 12)]
    segments["shanti_stupa"] = {"w": w, "a": 80, "b": 200, "name": "shanti stupa", "fact": "Shanti Stupa — white peace dome on Chanspa hilltop above Leh.", "svg": "\n".join(st)}

    w, cx = 300, 150
    pp = [ground_arches(w),
          f'<path class="illus-trunk" stroke-width="1.4" d="{wobble_line(cx - 80, 194, cx + 80, 194, 12, 0.4)}"/>',
          f'<path class="illus-trunk" stroke-width="1.4" d="{wobble_line(cx - 80, 186, cx + 80, 186, 12, 0.4)}"/>']
    for px in range(cx - 70, cx + 76, 28):
        pp.append(f'<path class="illus-trunk" stroke-width="1.4" d="{wobble_line(px, Y, px, 182, 8, 0.3)}"/>')
    pp.append(draw_pine(38, Y, 50, 13))
    segments["pangong_pier"] = {"w": w, "a": 70, "b": 230, "name": "pangong shore", "fact": "Pangong Tso (4,225m) — high-altitude brackish lake spanning Ladakh.", "svg": "\n".join(pp)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_arches(220) + "\n" + draw_pine(50, Y, 52, 14) + "\n" + draw_pine(112, Y, 62, 16, "illus-gold") + "\n" + draw_pine(172, Y, 46, 12)},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_arches(200) + "\n" + draw_pine(58, Y, 56, 15) + "\n" + draw_pine(142, Y, 44, 12)},
    }
    boats = [f'<g class="world-boat" transform="translate({bx} 250)"><path class="illus-water" fill="var(--paper)" stroke-width="1.2" d="{wobble_poly([(-12, 0), (12, 0), (8, 4), (-8, 4)], True, 6, 0.25)}"/><path class="illus-red" stroke-width="1.1" d="{wobble_line(0, 0, 0, -11, 5, 0.2)}"/></g>' for bx in (240, 760)]

    return {
        "id": "himalayas",
        "label": "Himalayas",
        "meta": "34.1526° N · 77.5771° E · 4,250m",
        "physics": "1.00g · rolling alpine pass",
        "gravity": 760,
        "jumpVel": -185,
        "cruise": 300,
        "drag": 4.2,
        "biomeSound": "himalayas",
        "skyMode": "solar",
        "skyCue": "ladakh sky · sun",
        "waterLabel": "pangong meltwater",
        "waterFact": "Glacial stream fed by snowmelt off Stok Kangri.",
        "terrain": {"amp": 6.5, "freq": 0.0046, "amp2": 2.8, "freq2": 0.0115},
        "milestones": ["Khardung La · 5,359m", "Chang La Ridge", "Indus Confluence", "Pangong Basin"],
        "cycle": ["khardung", "g0", "thiksey", "g1", "stok_kangri", "g0", "shanti_stupa", "g1", "pangong_pier", "g0"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "vehicle": "bike",
    }


def build_coast_pack():
    Y = 227
    segments = {}
    w, cx = 300, 150
    lh = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 16, Y), (cx - 11, 114), (cx + 11, 114), (cx + 16, Y)], True, 10, 0.4)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_line(cx - 14, 178, cx + 14, 178, 6, 0.3)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_line(cx - 12, 146, cx + 12, 146, 6, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.35" d="{wobble_poly([(cx - 16, 114), (cx + 16, 114), (cx + 14, 106), (cx - 14, 106)], True, 6, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.35" d="{wobble_dome(cx, 106, 11, 10, 2, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="0.9" opacity="0.5" stroke-dasharray="4 3" d="M{cx + 14} 108 L{cx + 105} 86 M{cx + 14} 111 L{cx + 105} 122"/>',
          draw_palm(42, Y, 58, -9), draw_palm(258, Y, 52, 8)]
    segments["lighthouse"] = {"w": w, "a": 108, "b": 192, "name": "aguada lighthouse", "fact": "Aguada Beacon — red-and-white coastal tower over the Mandovi estuary.", "svg": "\n".join(lh)}

    w, cx = 340, 170
    sf = [ground_arches(w),
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(cx - 86, Y), (cx - 86, 176), (cx + 86, 176), (cx + 86, Y)], False, 10, 0.5)}"/>',
          f'<path class="illus-red" stroke-width="1.35" d="{wobble_poly([(cx - 94, Y), (cx - 94, 168), (cx - 68, 168), (cx - 68, Y)], False, 8, 0.4)}"/>',
          f'<path class="illus-red" stroke-width="1.35" d="{wobble_poly([(cx + 68, Y), (cx + 68, 168), (cx + 94, 168), (cx + 94, Y)], False, 8, 0.4)}"/>']
    for bx in range(cx - 62, cx + 64, 18):
        sf.append(f'<path class="illus-red" stroke-width="1.2" d="{wobble_poly([(bx - 5, 176), (bx - 5, 169), (bx + 5, 169), (bx + 5, 176)], False, 5, 0.25)}"/>')
    sf.append(f'<path class="illus-amber" stroke-width="1.2" d="{wobble_line(cx, 176, cx, 146, 6, 0.25)}"/>')
    sf.append(f'<path class="illus-gold" stroke-width="1.2" d="{wobble_poly([(cx, 146), (cx + 15, 151), (cx, 156)], True, 5, 0.25)}"/>')
    segments["sea_fort"] = {"w": w, "a": 76, "b": 264, "name": "sindhudurg fort", "fact": "Sindhudurg (1664) — laterite island ramparts anchored into Arabian Sea basalt.", "svg": "\n".join(sf)}

    w, cx = 320, 160
    hp = [ground_arches(w),
          f'<path class="illus-trunk" stroke-width="1.4" d="{wobble_poly([(cx - 68, Y), (cx - 68, 184), (cx - 18, 164), (cx + 32, 184), (cx + 32, Y)], False, 8, 0.4)}"/>',
          f'<path class="illus-amber" stroke-width="1.2" d="{wobble_line(cx - 74, 186, cx + 38, 186, 8, 0.35)}"/>',
          f'<path class="illus-water" stroke-width="1.3" d="{wobble_line(cx + 32, 198, cx + 96, 198, 10, 0.35)}"/>',
          f'<path class="illus-ink" stroke-width="1.2" d="{wobble_line(cx + 82, Y, cx + 82, 152, 8, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.15" d="{wobble_line(cx + 82, 154, cx + 110, 164, 6, 0.3)}"/>',
          draw_palm(34, Y, 54, -7)]
    segments["jetty"] = {"w": w, "a": 78, "b": 260, "name": "konkan jetty", "fact": "Tidal fishing jetty — morning dhow moorings and tiled boathouse.", "svg": "\n".join(hp)}

    w, cx = 320, 160
    hv = [ground_arches(w),
          f'<path class="illus-amber" stroke-width="1.4" d="{wobble_line(cx - 110, 174, cx + 110, 174, 14, 0.4)}"/>']
    for ax in range(cx - 88, cx + 96, 44):
        hv.append(f'<path class="illus-red" stroke-width="1.35" d="{wobble_arch(ax, Y, 16, 32, 0.4)}"/>')
    hv.append(draw_palm(286, Y, 60, 10))
    segments["viaduct"] = {"w": w, "a": 50, "b": 270, "name": "coastal viaduct", "fact": "Konkan sea viaduct — red stone arches bridging a monsoon creek.", "svg": "\n".join(hv)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_arches(220) + "\n" + draw_palm(55, Y, 62, -11) + "\n" + draw_palm(122, Y, 70, 9, "illus-gold") + "\n" + draw_palm(178, Y, 52, 13)},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_arches(200) + "\n" + draw_palm(64, Y, 60, -8) + "\n" + draw_palm(144, Y, 64, 11)},
    }
    boats = [f'<g class="world-boat" transform="translate({bx} 248)"><path class="illus-water" fill="var(--paper)" stroke-width="1.3" d="{wobble_poly([(-18, 0), (18, 0), (12, 6), (-12, 6)], True, 6, 0.3)}"/><path class="illus-amber" stroke-width="1.2" d="{wobble_line(-2, 0, -2, -22, 6, 0.25)}"/><path class="illus-gold" fill="var(--paper)" stroke-width="1.15" d="{wobble_poly([(-2, -21), (13, -5), (-2, -5)], True, 6, 0.3)}"/></g>' for bx in (190, 620, 1090)]

    return {
        "id": "coast",
        "label": "Coast",
        "meta": "15.9129° N · 73.6660° E · 0m",
        "physics": "1.00g · sea headlands",
        "gravity": 760,
        "jumpVel": -185,
        "cruise": 325,
        "drag": 4.2,
        "biomeSound": "coast",
        "skyMode": "coast",
        "skyCue": "arabian sea · gulls",
        "waterLabel": "arabian sea",
        "waterFact": "Konkan outrigger trawler gliding past the breakwater.",
        "terrain": {"amp": 4.2, "freq": 0.0038, "amp2": 1.6, "freq2": 0.009},
        "milestones": ["Aguada Shoals", "Mandovi Bar", "Malvan Reef", "Vengurla Head"],
        "cycle": ["lighthouse", "g0", "sea_fort", "g1", "jetty", "g0", "viaduct", "g1"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "vehicle": "bike",
    }


def build_nyc_pack():
    Y = 224
    segments = {}
    w, cx = 380, 190
    bb = [ground_arches(w),
          f'<path class="illus-amber" stroke-width="1.3" d="{wobble_line(cx - 140, 186, cx + 140, 186, 16, 0.4)}"/>']
    for tx in (cx - 72, cx + 72):
        bb.append(f'<path class="illus-red" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(tx - 16, Y), (tx - 14, 128), (tx + 14, 128), (tx + 16, Y)], True, 10, 0.4)}"/>')
        bb.append(f'<path class="illus-gold" stroke-width="1.15" d="{wobble_arch(tx - 6, 180, 4.5, 22, 0.25)}"/>')
        bb.append(f'<path class="illus-gold" stroke-width="1.15" d="{wobble_arch(tx + 6, 180, 4.5, 22, 0.25)}"/>')
        for sx in (-54, -36, -18, 18, 36, 54):
            bb.append(f'<path class="illus-ink" stroke-width="0.85" opacity="0.68" d="{wobble_line(tx, 132, tx + sx, 186, 10, 0.3)}"/>')
    segments["brooklyn_bridge"] = {"w": w, "a": 60, "b": 320, "name": "brooklyn bridge", "fact": "Brooklyn Bridge (1883) — limestone gothic arches & diagonal steel stays.", "svg": "\n".join(bb)}

    w, cx = 280, 140
    es = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(cx - 34, Y), (cx - 34, 186), (cx - 24, 186), (cx - 24, 146), (cx - 16, 146), (cx - 16, 114), (cx - 8, 114), (cx - 8, 96), (cx + 8, 96), (cx + 8, 114), (cx + 16, 114), (cx + 16, 146), (cx + 24, 146), (cx + 24, 186), (cx + 34, 186), (cx + 34, Y)], False, 8, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.4" d="{wobble_line(cx, 96, cx, 72, 6, 0.25)}"/>',
          f'<circle class="beacon-dot" cx="{cx}" cy="71" r="1.9"/>',
          f'<path class="illus-gold" stroke-width="1" d="{wobble_line(cx - 10, 146, cx - 10, 186, 6, 0.25)}"/>',
          f'<path class="illus-gold" stroke-width="1" d="{wobble_line(cx + 10, 146, cx + 10, 186, 6, 0.25)}"/>',
          draw_tree_deciduous(38, Y, 30, 12, "illus-sage"), draw_tree_deciduous(242, Y, 32, 13, "illus-gold")]
    segments["empire_state"] = {"w": w, "a": 92, "b": 188, "name": "empire state", "fact": "Empire State (1931) — limestone Art Deco setbacks in Midtown.", "svg": "\n".join(es)}

    w, cx = 280, 140
    ch = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(cx - 24, Y), (cx - 24, 132), (cx + 24, 132), (cx + 24, Y)], False, 9, 0.4)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.35" d="{wobble_dome(cx, 132, 22, 28, 14, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.35" d="{wobble_line(cx, 90, cx, 72, 5, 0.2)}"/>',
          f'<circle class="beacon-dot" cx="{cx}" cy="71" r="1.7"/>',
          f'<path class="illus-amber" stroke-width="1.2" d="{wobble_poly([(cx - 64, Y), (cx - 64, 172), (cx - 32, 172), (cx - 32, Y)], False, 8, 0.35)}"/>',
          f'<path class="illus-trunk" stroke-width="1.1" d="{wobble_poly([(cx - 52, 172), (cx - 52, 158), (cx - 42, 158), (cx - 42, 172)], True, 5, 0.2)}"/>']
    segments["chrysler"] = {"w": w, "a": 80, "b": 200, "name": "chrysler spire", "fact": "Chrysler Building (1930) — sunburst steel crown beside rooftop water tanks.", "svg": "\n".join(ch)}

    w, cx = 300, 150
    br = [ground_arches(w)]
    for bx, bh, cls in [(cx - 72, 48, "illus-red"), (cx - 24, 54, "illus-amber"), (cx + 24, 46, "illus-red"), (cx + 68, 52, "illus-trunk")]:
        br.append(f'<path class="{cls}" stroke-width="1.35" d="{wobble_poly([(bx - 20, Y), (bx - 20, Y - bh), (bx + 20, Y - bh), (bx + 20, Y)], False, 8, 0.35)}"/>')
        br.append(f'<path class="illus-gold" stroke-width="1" d="{wobble_line(bx - 22, Y - bh, bx + 22, Y - bh, 6, 0.25)}"/>')
    br.append(f'<path class="illus-trunk" stroke-width="1.15" d="{wobble_poly([(cx - 30, Y - 54), (cx - 26, Y - 70), (cx - 16, Y - 70), (cx - 12, Y - 54)], False, 5, 0.25)}"/>')
    br.append(f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.2" d="{wobble_poly([(cx - 28, Y - 66), (cx - 28, Y - 78), (cx - 21, Y - 83), (cx - 14, Y - 78), (cx - 14, Y - 66)], True, 5, 0.25)}"/>')
    segments["brownstones"] = {"w": w, "a": 56, "b": 244, "name": "west village", "fact": "Cedar rooftop water towers above brick stoops in Lower Manhattan.", "svg": "\n".join(br)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_arches(220) + "\n" + draw_tree_deciduous(54, Y, 38, 15, "illus-sage") + "\n" + draw_tree_deciduous(115, Y, 44, 17, "illus-gold") + "\n" + draw_tree_deciduous(172, Y, 32, 13, "illus-amber")},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_arches(200) + "\n" + draw_tree_deciduous(60, Y, 40, 16, "illus-gold") + "\n" + draw_tree_deciduous(142, Y, 34, 14, "illus-sage")},
    }
    boats = [f'<g class="world-boat" transform="translate({bx} 250)"><path class="illus-water" fill="var(--paper)" stroke-width="1.25" d="{wobble_poly([(-18, 0), (18, 0), (15, 5), (-15, 5)], True, 6, 0.25)}"/><path class="illus-red" fill="var(--paper)" stroke-width="1.15" d="{wobble_poly([(-8, 0), (-8, -8), (2, -8), (2, 0)], True, 5, 0.2)}"/><path class="illus-amber" stroke-width="1.1" d="{wobble_line(-3, -8, -3, -14, 4, 0.2)}"/></g>' for bx in (200, 680)]

    return {
        "id": "nyc",
        "label": "NYC",
        "meta": "40.7128° N · 74.0060° W · 10m",
        "physics": "1.00g · avenues",
        "gravity": 760,
        "jumpVel": -185,
        "cruise": 345,
        "drag": 4.2,
        "biomeSound": "nyc",
        "skyMode": "solar",
        "skyCue": "hudson sky · beacons",
        "waterLabel": "east river",
        "waterFact": "Harbor tug churning wake under the East River spans.",
        "terrain": {"amp": 0, "freq": 0.004, "amp2": 0, "freq2": 0.01},
        "milestones": ["Battery Park", "Midtown Grid", "DUMBO Waterfront", "Hudson Greenway"],
        "cycle": ["brooklyn_bridge", "g0", "empire_state", "g1", "chrysler", "g0", "brownstones", "g1"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "vehicle": "bike",
    }


def build_moon_pack():
    Y = 228
    segments = {}
    w, cx = 320, 160
    lm = [ground_arches(w),
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 24, 198), (cx - 18, 174), (cx + 18, 174), (cx + 24, 198)], True, 8, 0.35)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(cx - 18, 174), (cx - 20, 148), (cx - 6, 138), (cx + 14, 138), (cx + 20, 152), (cx + 18, 174)], True, 7, 0.35)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_line(cx - 20, 192, cx - 38, Y, 7, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_line(cx + 20, 192, cx + 38, Y, 7, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_line(cx, 198, cx, Y, 6, 0.25)}"/>',
          f'<path class="illus-red" stroke-width="1.25" d="{wobble_line(cx, 138, cx, 118, 6, 0.2)}"/>',
          f'<path class="illus-water" stroke-width="1.2" d="{wobble_dome(cx - 6, 128, 9, 5, 0, 0.25)}"/>',
          draw_rock_craters(44, Y, 24, 16), draw_rock_craters(276, Y, 28, 18)]
    segments["lander"] = {"w": w, "a": 100, "b": 220, "name": "tranquility base", "fact": "Tranquility Base (0.67° N, 23.47° E) — gold-foil descent stage on basalt regolith.", "svg": "\n".join(lm)}

    w, cx = 340, 170
    oa = [ground_arches(w)]
    for dx, h in [(cx - 56, 36), (cx + 4, 48), (cx + 66, 34)]:
        oa.append(f'<path class="illus-ink" stroke-width="1.3" d="{wobble_poly([(dx - 8, Y), (dx, 222 - h), (dx + 8, Y)], False, 8, 0.3)}"/>')
        oa.append(f'<path class="illus-water" fill="var(--paper)" stroke-width="1.35" d="{wobble_poly([(dx - 22, 222 - h - 10), (dx, 222 - h + 2), (dx + 20, 222 - h - 18)], False, 7, 0.35)}"/>')
        oa.append(f'<path class="illus-gold" stroke-width="1" d="{wobble_line(dx, 222 - h, dx - 2, 222 - h - 20, 6, 0.25)}"/>')
    segments["observatory"] = {"w": w, "a": 80, "b": 260, "name": "farside array", "fact": "Regolith radio interferometer — shielded from terrestrial RF chatter.", "svg": "\n".join(oa)}

    w, cx = 340, 170
    go = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_dome(cx, Y, 44, 48, 0, 0.45)}"/>',
          f'<path class="illus-amber" stroke-width="0.95" opacity="0.65" d="{wobble_dome(cx, Y, 24, 47, 0, 0.3)}"/>',
          f'<path class="illus-amber" stroke-width="0.95" opacity="0.65" d="{wobble_line(cx - 38, 202, cx + 38, 202, 10, 0.3)}"/>',
          f'<path class="illus-water" stroke-width="1.3" d="{wobble_poly([(cx - 102, 188), (cx - 54, 178), (cx - 54, 198), (cx - 102, 208)], True, 8, 0.35)}"/>',
          f'<path class="illus-trunk" stroke-width="1.2" d="{wobble_line(cx - 78, Y, cx - 78, 194, 6, 0.2)}"/>',
          f'<path class="illus-red" stroke-width="1.2" d="{wobble_line(cx, 180, cx, 152, 6, 0.25)}"/>']
    segments["outpost"] = {"w": w, "a": 62, "b": 240, "name": "lava tube dome", "fact": "Mare Tranquillitatis habitat dome with dual-axis solar arrays.", "svg": "\n".join(go)}

    w, cx = 340, 170
    cr = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(cx - 120, Y), (cx - 64, 156), (cx - 22, 194), (cx + 12, 172), (cx + 42, 196), (cx + 82, 148), (cx + 130, Y)], False, 11, 0.65)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.65" d="{wobble_line(cx - 64, 156, cx - 42, Y, 10, 0.4)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.65" d="{wobble_line(cx + 82, 148, cx + 64, Y, 10, 0.4)}"/>']
    segments["crater_rim"] = {"w": w, "a": 50, "b": 290, "name": "tycho rim", "fact": "Terraced highland crater rim casting sharp vacuum-edge shadows.", "svg": "\n".join(cr)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_arches(220) + "\n" + draw_rock_craters(56, Y, 28, 20) + "\n" + draw_rock_craters(152, Y, 34, 24)},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_arches(200) + "\n" + draw_rock_craters(96, Y, 40, 22)},
    }

    return {
        "id": "moon",
        "label": "Moon",
        "meta": "0.6740° N · 23.4730° E · Mare Tranquillitatis",
        "physics": "0.165g · cratered hop",
        "gravity": 165,
        "jumpVel": -162,
        "cruise": 270,
        "drag": 1.6,
        "biomeSound": "moon",
        "skyMode": "lunar",
        "skyCue": "earthrise · 384,400 km",
        "waterLabel": "lunar regolith",
        "waterFact": "Dust plume settling slowly in 1/6th Earth gravity.",
        "terrain": {"amp": 5.2, "freq": 0.0062, "amp2": 2.4, "freq2": 0.014},
        "milestones": ["Statio Tranquillitatis", "Hadley Rille", "Copernicus Ray", "Aristarchus Ridge"],
        "cycle": ["lander", "g0", "observatory", "g1", "outpost", "g0", "crater_rim", "g1"],
        "segments": {**segments, **groves},
        "boats": "",
        "vehicle": "rover",
    }


def build_tokyo_pack():
    Y = 224
    segments = {}

    # 1. Tokyo Tower (320)
    w, cx = 320, 160
    tt = [ground_arches(w),
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(cx - 32, Y), (cx - 12, 134), (cx - 5, 76), (cx + 5, 76), (cx + 12, 134), (cx + 32, Y)], False, 10, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.35" d="{wobble_line(cx, 76, cx, 58, 5, 0.2)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.3" d="{wobble_poly([(cx - 18, 152), (cx + 18, 152), (cx + 15, 142), (cx - 15, 142)], True, 6, 0.25)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_line(cx - 11, 108, cx + 11, 108, 5, 0.2)}"/>',
          f'<path class="illus-amber" stroke-width="0.9" opacity="0.7" d="{wobble_line(cx - 20, 192, cx + 18, 164, 8, 0.3)}"/>',
          f'<path class="illus-amber" stroke-width="0.9" opacity="0.7" d="{wobble_line(cx + 20, 192, cx - 18, 164, 8, 0.3)}"/>',
          f'<circle class="beacon-dot" cx="{cx}" cy="57" r="1.8"/>']
    segments["tokyo_tower"] = {"w": w, "a": 100, "b": 220, "name": "tokyo tower", "fact": "Tokyo Tower (1958) — 333m lattice radio spire overlooking Shiba Park.", "svg": "\n".join(tt)}

    # 2. Shibuya Viaduct & Shinkansen Streak (380)
    w, cx = 380, 190
    sh = [ground_arches(w),
          f'<path class="illus-ink" stroke-width="1.4" d="{wobble_line(cx - 150, 184, cx + 150, 184, 16, 0.35)}"/>',
          f'<path class="illus-ink" stroke-width="1.4" d="{wobble_line(cx - 150, 192, cx + 150, 192, 16, 0.35)}"/>']
    for px in range(cx - 110, cx + 120, 72):
        sh.append(f'<path class="illus-trunk" stroke-width="1.45" d="{wobble_poly([(px - 5, Y), (px - 5, 192), (px + 5, 192), (px + 5, Y)], False, 6, 0.25)}"/>')
    sh.append('<g class="train-pass"><path class="illus-water" stroke-width="1.6" d="M24 181h92l12-4h-88z"/><path class="illus-red" stroke-width="1.1" d="M36 179h68"/></g>')
    sh.append(f'<path class="illus-amber" fill="var(--paper)" stroke-width="1.3" d="{wobble_poly([(cx - 42, Y), (cx - 42, 134), (cx - 10, 134), (cx - 10, Y)], False, 7, 0.3)}"/>')
    sh.append(f'<path class="illus-water" stroke-width="1.1" d="{wobble_poly([(cx - 38, 146), (cx - 14, 146), (cx - 14, 164), (cx - 38, 164)], True, 5, 0.2)}"/>')
    segments["shinkansen_viaduct"] = {"w": w, "a": 60, "b": 320, "name": "tokaido viaduct", "fact": "Tokaido Shinkansen — N700S bullet line threading high-speed concrete piers.", "svg": "\n".join(sh)}

    # 3. Torii Gate & Lanterns (300)
    w, cx = 300, 150
    tg = [ground_arches(w),
          f'<path class="illus-red" stroke-width="1.7" d="{wobble_line(cx - 28, Y, cx - 25, 148, 9, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.7" d="{wobble_line(cx + 28, Y, cx + 25, 148, 9, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.6" d="{wobble_poly([(cx - 44, 142), (cx, 147), (cx + 44, 142)], False, 8, 0.3)}"/>',
          f'<path class="illus-ink" stroke-width="1.4" d="{wobble_line(cx - 34, 158, cx + 34, 158, 8, 0.25)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.25" d="{wobble_poly([(cx - 6, 147), (cx + 6, 147), (cx + 8, 165), (cx - 8, 165)], True, 5, 0.25)}"/>',
          draw_tree_deciduous(42, Y, 36, 14, "illus-red"), draw_tree_deciduous(258, Y, 34, 13, "illus-gold")]
    segments["torii"] = {"w": w, "a": 92, "b": 208, "name": "kaminarimon torii", "fact": "Vermilion sanctuary gate draped in paper chochin lanterns.", "svg": "\n".join(tg)}

    # 4. Five-Storey Pagoda (280)
    w, cx = 280, 140
    pg = [ground_arches(w)]
    for lvl in range(4):
        yb = Y - lvl * 28
        rw = 34 - lvl * 5
        pg.append(f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.3" d="{wobble_poly([(cx - rw * 0.65, yb), (cx - rw * 0.65, yb - 20), (cx + rw * 0.65, yb - 20), (cx + rw * 0.65, yb)], False, 6, 0.3)}"/>')
        pg.append(f'<path class="illus-red" stroke-width="1.35" d="{wobble_poly([(cx - rw - 6, yb - 16), (cx, yb - 25), (cx + rw + 6, yb - 16)], False, 7, 0.35)}"/>')
    pg.append(f'<path class="illus-gold" stroke-width="1.3" d="{wobble_line(cx, Y - 112, cx, Y - 134, 5, 0.2)}"/>')
    segments["pagoda"] = {"w": w, "a": 85, "b": 195, "name": "senso-ji pagoda", "fact": "Goju-no-to — five-tiered timber pagoda rising over Asakusa roofs.", "svg": "\n".join(pg)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_arches(220) + "\n" + draw_tree_deciduous(55, Y, 34, 14, "illus-red") + "\n" + draw_tree_deciduous(115, Y, 42, 16, "illus-gold") + "\n" + draw_tree_deciduous(175, Y, 30, 13, "illus-sage")},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_arches(200) + "\n" + draw_tree_deciduous(64, Y, 38, 15, "illus-red") + "\n" + draw_tree_deciduous(142, Y, 32, 13, "illus-sage")},
    }
    boats = [f'<g class="world-boat" transform="translate({bx} 250)"><path class="illus-water" fill="var(--paper)" stroke-width="1.2" d="{wobble_poly([(-16, 0), (16, 0), (12, 5), (-12, 5)], True, 6, 0.25)}"/><path class="illus-red" stroke-width="1.1" d="{wobble_line(-4, 0, -4, -9, 4, 0.2)}"/></g>' for bx in (220, 740)]

    return {
        "id": "tokyo",
        "label": "Tokyo",
        "meta": "35.6762° N · 139.6503° E · 40m",
        "physics": "1.00g · maglev rail",
        "gravity": 760,
        "jumpVel": -185,
        "cruise": 395,
        "drag": 3.4,
        "biomeSound": "tokyo",
        "skyMode": "tokyo",
        "skyCue": "tokyo sky · neon",
        "waterLabel": "sumida canal",
        "waterFact": "Yakata-bune lantern boat gliding down the Sumida River.",
        "terrain": {"amp": 0, "freq": 0.004, "amp2": 0, "freq2": 0.01},
        "milestones": ["Shiba Crossing", "Shinkansen Siding", "Asakusa Gate", "Sumida Quay"],
        "cycle": ["tokyo_tower", "g0", "shinkansen_viaduct", "g1", "torii", "g0", "pagoda", "g1"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "vehicle": "shinkansen",
    }


def build_thar_pack():
    Y = 232
    segments = {}

    # 1. Jaisalmer Fort Battlements (360)
    w, cx = 360, 180
    jf = [ground_arches(w),
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 96, Y), (cx - 92, 174), (cx + 92, 174), (cx + 96, Y)], False, 10, 0.5)}"/>',
          f'<path class="illus-amber" stroke-width="1.35" d="{wobble_dome(cx - 56, 174, 20, 22, 0, 0.35)}"/>',
          f'<path class="illus-amber" stroke-width="1.35" d="{wobble_dome(cx + 56, 174, 20, 22, 0, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.4" d="{wobble_poly([(cx - 28, 174), (cx - 24, 142), (cx + 24, 142), (cx + 28, 174)], False, 8, 0.35)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_dome(cx, 142, 18, 14, 3, 0.3)}"/>']
    for bx in range(cx - 82, cx + 84, 16):
        jf.append(f'<path class="illus-amber" stroke-width="1.15" d="{wobble_arch(bx, 174, 5, 5, 0.2)}"/>')
    segments["sonar_quila"] = {"w": w, "a": 76, "b": 284, "name": "sonar quila", "fact": "Jaisalmer Fort (1156) — honey-gold Trikuta sandstone bastions in the Thar.", "svg": "\n".join(jf)}

    # 2. Bhadla Solar Collectors & Wind Mast (320)
    w, cx = 320, 160
    bs = [ground_arches(w)]
    for mx in (cx - 84, cx - 22, cx + 40):
        bs.append(f'<path class="illus-water" fill="var(--paper)" stroke-width="1.3" d="{wobble_poly([(mx - 22, 194), (mx + 22, 184), (mx + 22, 198), (mx - 22, 208)], True, 7, 0.3)}"/>')
        bs.append(f'<path class="illus-trunk" stroke-width="1.2" d="{wobble_line(mx, Y, mx, 196, 6, 0.2)}"/>')
    bs.append(f'<path class="illus-ink" stroke-width="1.3" d="{wobble_line(cx + 96, Y, cx + 96, 134, 8, 0.3)}"/>')
    for ang in (0, 120, 240):
        a = math.radians(ang)
        bs.append(f'<path class="illus-red" stroke-width="1.25" d="{wobble_line(cx + 96, 134, cx + 96 + math.cos(a) * 24, 134 + math.sin(a) * 24, 6, 0.25)}"/>')
    segments["bhadla_solar"] = {"w": w, "a": 60, "b": 270, "name": "bhadla solar", "fact": "Thar desert photovoltaic arrays capturing 2,200 kWh/m² annual insolation.", "svg": "\n".join(bs)}

    # 3. Sandstone Chhatri Pavilion (280)
    w, cx = 280, 140
    ch = [ground_arches(w),
          f'<path class="illus-amber" stroke-width="1.3" d="{wobble_poly([(cx - 44, Y), (cx - 44, 198), (cx + 44, 198), (cx + 44, Y)], False, 8, 0.4)}"/>',
          f'<path class="illus-red" stroke-width="1.25" d="{wobble_line(cx - 24, 198, cx - 24, 164, 6, 0.25)}"/>',
          f'<path class="illus-red" stroke-width="1.25" d="{wobble_line(cx + 24, 198, cx + 24, 164, 6, 0.25)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.4" d="{wobble_dome(cx, 164, 28, 22, 6, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.15" d="{wobble_line(cx, 136, cx, 124, 4, 0.2)}"/>']
    segments["chhatri"] = {"w": w, "a": 84, "b": 196, "name": "bada bagh chhatri", "fact": "Bada Bagh carved sandstone cenotaph cupola at the edge of Sam dunes.", "svg": "\n".join(ch)}

    # 4. Singing Sand Dunes (340)
    w, cx = 340, 170
    dn = [ground_arches(w),
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 140, Y), (cx - 56, 164), (cx - 12, 188), (cx + 58, 150), (cx + 146, Y)], False, 12, 0.55)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.72" d="{wobble_line(cx - 56, 164, cx - 32, Y, 8, 0.4)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.72" d="{wobble_line(cx + 58, 150, cx + 26, Y, 8, 0.4)}"/>']
    segments["dunes"] = {"w": w, "a": 40, "b": 300, "name": "sam dunes", "fact": "Wind-sculpted crescent barchan dunes shifting across western Rajasthan.", "svg": "\n".join(dn)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_arches(220) + "\n" + draw_rock_craters(72, Y, 36, 18) + "\n" + draw_tree_deciduous(154, Y, 30, 12, "illus-sage")},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_arches(200) + "\n" + draw_rock_craters(110, Y, 44, 22)},
    }

    return {
        "id": "thar",
        "label": "Thar",
        "meta": "26.9157° N · 70.9083° E · 225m",
        "physics": "0.95g · rolling sand dunes",
        "gravity": 720,
        "jumpVel": -182,
        "cruise": 290,
        "drag": 5.4,
        "biomeSound": "thar",
        "skyMode": "solar",
        "skyCue": "thar mirage · heat",
        "waterLabel": "desert mirage",
        "waterFact": "Shimmering dry salt pan along the edge of Sam dunes.",
        "terrain": {"amp": 9.5, "freq": 0.0041, "amp2": 3.6, "freq2": 0.0095},
        "milestones": ["Trikuta Gate", "Sam Crest", "Bhadla Array", "Longewala Ridge"],
        "cycle": ["sonar_quila", "g0", "bhadla_solar", "g1", "chhatri", "g0", "dunes", "g1"],
        "segments": {**segments, **groves},
        "boats": "",
        "vehicle": "buggy",
    }


def build_mariana_pack():
    Y = 228
    segments = {}

    # 1. Hydrothermal Black Smoker Vents (320)
    w, cx = 320, 160
    hv = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 46, Y), (cx - 38, 168), (cx - 22, 168), (cx - 14, Y)], False, 8, 0.5)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx + 6, Y), (cx + 14, 146), (cx + 34, 146), (cx + 44, Y)], False, 8, 0.5)}"/>',
          f'<path class="illus-red" stroke-width="1.15" opacity="0.8" d="{wobble_line(cx + 24, 146, cx + 18, 114, 6, 1.4)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.7" d="{wobble_line(cx - 30, 168, cx - 25, 134, 6, 1.2)}"/>',
          draw_rock_craters(54, Y, 28, 16), draw_rock_craters(268, Y, 30, 18)]
    segments["black_smoker"] = {"w": w, "a": 95, "b": 225, "name": "hydrothermal vents", "fact": "400°C mineral chimney vents teeming with chemosynthetic tube worms.", "svg": "\n".join(hv)}

    # 2. Abyssal Sonar Mooring Tower (300)
    w, cx = 300, 150
    sn = [ground_arches(w),
          f'<path class="illus-water" stroke-width="1.35" d="{wobble_poly([(cx - 18, Y), (cx - 4, 128), (cx + 4, 128), (cx + 18, Y)], False, 8, 0.35)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.3" d="{wobble_circle(cx, 122, 7, 10, 0.3)}"/>',
          f'<path class="illus-water" stroke-width="0.95" opacity="0.55" d="{wobble_dome(cx, 122, 22, 18, 0, 0.3)}"/>',
          f'<path class="illus-water" stroke-width="0.85" opacity="0.35" d="{wobble_dome(cx, 122, 36, 30, 0, 0.3)}"/>']
    segments["sonar_tower"] = {"w": w, "a": 100, "b": 200, "name": "bathymetric beacon", "fact": "Challenger Deep acoustic transponder moored at 10,920m depth.", "svg": "\n".join(sn)}

    # 3. Trench Basalt Arch & Bioluminescent Kelp (340)
    w, cx = 340, 170
    ta = [ground_arches(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 110, Y), (cx - 64, 158), (cx, 148), (cx + 68, 162), (cx + 114, Y)], False, 10, 0.65)}"/>',
          f'<path class="illus-water" fill="var(--bg)" stroke-width="1.3" d="{wobble_arch(cx, Y, 36, 18, 0.45)}"/>',
          f'<path class="illus-sage" stroke-width="1.2" d="{wobble_line(cx - 82, Y, cx - 88, 134, 8, 1.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_line(cx + 88, Y, cx + 96, 142, 8, 1.3)}"/>']
    segments["trench_arch"] = {"w": w, "a": 54, "b": 286, "name": "challenger arch", "fact": "Subduction basalt arch along the Pacific–Mariana plate boundary.", "svg": "\n".join(ta)}

    # 4. Abyssal Tube Worm Colony (280)
    w, cx = 280, 140
    tw = [ground_arches(w)]
    for rx, h in [(-44, 46), (-26, 62), (-8, 54), (12, 68), (30, 48), (48, 38)]:
        tw.append(f'<path class="illus-ink" stroke-width="1.3" d="{wobble_line(cx + rx, Y, cx + rx + 2, Y - h, 7, 0.6)}"/>')
        tw.append(f'<path class="illus-red" stroke-width="2" d="{wobble_line(cx + rx + 2, Y - h, cx + rx + 3, Y - h - 7, 4, 0.3)}"/>')
    segments["tube_worms"] = {"w": w, "a": 76, "b": 204, "name": "riftia colony", "fact": "Bioluminescent Riftia plumes clustered beside warm basalt fissures.", "svg": "\n".join(tw)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_arches(220) + "\n" + draw_rock_craters(62, Y, 28, 18) + "\n" + draw_rock_craters(158, Y, 34, 22)},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_arches(200) + "\n" + draw_rock_craters(100, Y, 42, 20)},
    }

    return {
        "id": "mariana",
        "label": "Mariana",
        "meta": "11.3733° N · 142.5917° E · -10,920m",
        "physics": "0.35g · buoyant float",
        "gravity": 265,
        "jumpVel": -142,
        "cruise": 245,
        "drag": 2.1,
        "biomeSound": "mariana",
        "skyMode": "abyss",
        "skyCue": "abyssal drift · sonar",
        "waterLabel": "hadal current",
        "waterFact": "1,086 bar hydrostatic pressure along Challenger Deep.",
        "terrain": {"amp": 5.8, "freq": 0.0049, "amp2": 2.9, "freq2": 0.012},
        "milestones": ["Hadal Bench", "Sirena Deep", "Nero Ridge", "Challenger Vent"],
        "cycle": ["black_smoker", "g0", "sonar_tower", "g1", "trench_arch", "g0", "tube_worms", "g1"],
        "segments": {**segments, **groves},
        "boats": "",
        "vehicle": "sub",
    }


WORLDS = [
    build_delhi_pack(),
    build_himalayas_pack(),
    build_coast_pack(),
    build_nyc_pack(),
    build_moon_pack(),
    build_tokyo_pack(),
    build_thar_pack(),
    build_mariana_pack(),
]
for _w in WORLDS:
    _w["bgParallax"] = build_bg_parallax(_w["id"])


HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Infinite horizons — Ankit Sinha</title>
<meta name="description" content="Procedural infinite horizons with terrain slopes, biome physics, milestones, and Web Audio synthesis — Delhi, Himalayas, Coast, NYC, Moon, Tokyo, Thar, and Mariana.">
<meta name="author" content="Ankit Sinha">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0d0d0c" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="https://anki.site/worlds.html">
<meta property="og:type" content="website">
<meta property="og:title" content="Infinite horizons — Ankit Sinha">
<meta property="og:description" content="8 procedural infinite horizons with terrain physics, milestones, and Web Audio soundscapes.">
<meta property="og:url" content="https://anki.site/worlds.html">
<meta property="og:site_name" content="Ankit Sinha">
<meta property="og:image" content="https://anki.site/og-card.png">
<link rel="alternate" type="application/rss+xml" title="Ankit Sinha — Notes" href="https://anki.site/rss.xml">
<link rel="icon" id="site-favicon" href="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2064%2064'%3E%3Crect%20width='64'%20height='64'%20rx='10'%20fill='%23c84b31'/%3E%3Ctext%20x='32'%20y='42'%20text-anchor='middle'%20font-family='Georgia,serif'%20font-size='26'%20fill='white'%3EA%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/base.css?v=5">
<script>
(function(){try{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t);var s=localStorage.getItem("season");if(s==="spring"||s==="summer"||s==="monsoon"||s==="autumn")document.documentElement.setAttribute("data-season",s);var W=["delhi","himalayas","coast","nyc","moon","tokyo","thar","mariana"];var h=(location.hash||"").slice(1).toLowerCase();var w=W.indexOf(h)>=0?h:"";if(!w){try{w=(localStorage.getItem("world")||"").toLowerCase();}catch(_){}}if(W.indexOf(w)>=0)document.documentElement.setAttribute("data-world",w);}catch(e){}})();
</script>
<script src="assets/theme.js?v=6" defer></script>
<script src="assets/sound.js?v=9" defer></script>
<script src="assets/cmd.js?v=3" defer></script>
<style>
  :root{
    --paper:var(--bg);
    --illus-red:#c84b31;--illus-gold:#b6802c;--illus-amber:#c97c2f;
    --illus-sage:#4e7c44;--illus-trunk:#7d6654;--illus-water:#537ea8;--illus-ink:#191918;
    --star-opacity:0;
  }
  @media (prefers-color-scheme:dark){
    :root:not([data-theme="light"]){
      --illus-red:#e06b50;--illus-gold:#ecc054;--illus-amber:#ea8861;
      --illus-sage:#7eb56b;--illus-trunk:#9c7a62;--illus-water:#70a8df;--illus-ink:#ece9e1;
      --star-opacity:0.65;
    }
  }
  :root[data-theme="dark"]{
    --illus-red:#e06b50;--illus-gold:#ecc054;--illus-amber:#ea8861;
    --illus-sage:#7eb56b;--illus-trunk:#9c7a62;--illus-water:#70a8df;--illus-ink:#ece9e1;
    --star-opacity:0.65;
  }
  :root[data-sky="dusk"]{
    --sky-glow:rgba(234,120,70,0.16);--star-opacity:0.35;
  }
  :root[data-sky="night"]{
    --sky-glow:rgba(82,126,196,0.18);--star-opacity:0.92;
  }
  :root[data-sky="night"]:not([data-world="moon"]):not([data-world="mariana"]){
    --bg:#0e1218;--paper:#0e1218;--bg-soft:#151a22;--surface:#19202a;--surface-hover:#222b38;
    --text:#ebe9e2;--muted:#b4b8c2;--dim:#838a98;
    --line:rgba(235,233,226,0.14);--line-strong:rgba(235,233,226,0.26);--rule:rgba(235,233,226,0.26);
    --pill-bg:rgba(235,233,226,0.055);--pill-border:rgba(235,233,226,0.18);--toggle-hover:rgba(235,233,226,0.1);
    --illus-ink:#ebe9e2;--illus-red:#e26d52;--illus-gold:#ecc054;--illus-amber:#ea8861;--illus-sage:#7eb56b;--illus-water:#70a8df;
  }
  :root[data-world="moon"]{
    --bg:#0b0c10;--paper:#0b0c10;--bg-soft:#12141b;--surface:#181b24;--surface-hover:#202430;
    --text:#e6e8ef;--muted:#b2b6c6;--dim:#84899b;--line:rgba(230,232,239,0.14);--line-strong:rgba(230,232,239,0.28);--rule:rgba(230,232,239,0.24);
    --pill-bg:rgba(230,232,239,0.06);--pill-border:rgba(230,232,239,0.2);--toggle-hover:rgba(230,232,239,0.1);
    --accent:#e5a95e;--illus-red:#e5a95e;--illus-gold:#dcd4b8;--illus-amber:#9aa5c4;
    --illus-sage:#8796b2;--illus-trunk:#7e869c;--illus-water:#7aa5e8;--illus-ink:#e6e8ef;
    --sky-glow:rgba(122,165,232,0.11);--horizon-glow:rgba(230,232,239,0.05);--star-opacity:0.95;
  }
  :root[data-world="moon"][data-sky="dusk"]{--sky-glow:rgba(229,169,94,0.14);}
  :root[data-world="moon"][data-sky="night"]{--sky-glow:rgba(122,165,232,0.19);}
  :root[data-world="moon"] #water-band .water-surface,
  :root[data-world="thar"] #water-band .water-surface{
    stroke:var(--illus-amber);stroke-dasharray:5 9;opacity:.32;
  }
  :root[data-world="mariana"]{
    --bg:#07131a;--paper:#07131a;--bg-soft:#0b1b24;--surface:#102430;--surface-hover:#163140;
    --text:#dff1f6;--muted:#9ec4d1;--dim:#6e94a3;--line:rgba(158,196,209,0.15);--line-strong:rgba(158,196,209,0.28);--rule:rgba(158,196,209,0.24);
    --pill-bg:rgba(158,196,209,0.06);--pill-border:rgba(158,196,209,0.22);--toggle-hover:rgba(158,196,209,0.11);
    --accent:#5ad2c8;--illus-red:#f08a6c;--illus-gold:#7ee0d2;--illus-amber:#5aa8c9;
    --illus-sage:#4fb99f;--illus-trunk:#4a768a;--illus-water:#5ec2eb;--illus-ink:#dff1f6;
    --sky-glow:rgba(66,184,212,0.14);--horizon-glow:rgba(90,210,200,0.08);--star-opacity:0.75;
  }
  :root[data-world="tokyo"]:not([data-theme="dark"]):not([data-sky="night"]){
    --accent:#c83e63;--illus-red:#c83e63;--illus-water:#4b7ec9;--sky-glow:rgba(200,62,99,0.09);
  }
  :root[data-world="thar"]:not([data-theme="dark"]):not([data-sky="night"]){
    --bg:#fcf7ed;--paper:#fcf7ed;--accent:#c46a22;--illus-gold:#c78726;--illus-amber:#d47c2a;--sky-glow:rgba(218,145,42,0.12);
  }
  :root[data-world="himalayas"]:not([data-theme="dark"]):not([data-sky="night"]){
    --accent:#3b6f9c;--illus-water:#4b89c2;--illus-red:#c84b31;--illus-sage:#3f6e59;--sky-glow:rgba(75,137,194,0.12);
  }
  :root[data-world="coast"]:not([data-theme="dark"]):not([data-sky="night"]){
    --accent:#2b7a78;--illus-water:#2b82a8;--illus-sage:#3e7c4f;--sky-glow:rgba(43,130,168,0.11);
  }
  body{min-height:100svh;display:flex;flex-direction:column;position:relative;}
  .page-shell{
    position:relative;z-index:1;width:100%;max-width:44rem;
    margin:0 auto;padding:20px 24px 8px;
    display:flex;flex-direction:column;gap:12px;flex:1;justify-content:center;
  }
  .topbar{display:flex;justify-content:space-between;align-items:center;gap:12px;}
  .back{
    color:var(--dim);font-family:var(--mono);font-size:11.5px;letter-spacing:.01em;
    text-decoration-line:underline;text-decoration-color:transparent;text-underline-offset:.25em;
    transition:color .16s ease,text-decoration-color .16s ease;
  }
  .back:hover{color:var(--text);text-decoration-color:var(--rule);}
  .top-actions{display:flex;align-items:center;gap:6px;}
  .sound-toggle,.cmd-btn,.snap-btn{
    height:30px;padding:0 10px;display:inline-flex;align-items:center;gap:6px;
    border:1px solid var(--pill-border);border-radius:999px;background:var(--pill-bg);
    color:var(--muted);font-family:var(--mono);font-size:11px;line-height:1;cursor:pointer;
    transition:color .16s ease,border-color .16s ease,background-color .16s ease;
  }
  .snap-btn.is-saved{color:var(--accent);border-color:var(--accent);}
  .theme-toggle{
    width:32px;height:32px;display:grid;place-items:center;
    border:1px solid transparent;border-radius:999px;background:transparent;
    color:var(--dim);cursor:pointer;padding:0;
    transition:color .16s ease,border-color .16s ease,background-color .16s ease;
  }
  .sound-toggle:hover,.cmd-btn:hover,.snap-btn:hover,.theme-toggle:hover{
    color:var(--text);border-color:var(--pill-border);background:var(--toggle-hover);
  }
  .sound-toggle .icon-sound-on{display:none;}
  .sound-toggle .icon-sound-off{display:block;}
  .sound-toggle.is-on{color:var(--accent);border-color:var(--accent);}
  .sound-toggle.is-on .icon-sound-on{display:block;}
  .sound-toggle.is-on .icon-sound-off{display:none;}
  .theme-toggle .icon-sun{display:none;}
  .theme-toggle .icon-moon{display:block;}
  @media (prefers-color-scheme:dark){
    :root:not([data-theme="light"]) .theme-toggle .icon-sun{display:block;}
    :root:not([data-theme="light"]) .theme-toggle .icon-moon{display:none;}
  }
  :root[data-theme="dark"] .theme-toggle .icon-sun{display:block;}
  :root[data-theme="dark"] .theme-toggle .icon-moon{display:none;}

  .intro-block{padding:2px 0;}
  .eyebrow{
    display:inline-flex;align-items:center;gap:8px;
    color:var(--accent);font-family:var(--mono);font-size:10.5px;
    letter-spacing:.06em;text-transform:uppercase;margin-bottom:5px;
  }
  .eyebrow::before{content:"";width:5px;height:5px;border-radius:50%;background:var(--accent);}
  h1{
    font-family:var(--display);font-weight:400;
    font-size:clamp(1.65rem,1.6vw + 1.1rem,2.2rem);line-height:1.1;letter-spacing:-.025em;
  }
  .world-meta{
    margin-top:6px;display:flex;flex-wrap:wrap;gap:5px 14px;
    font-family:var(--mono);font-size:11px;color:var(--dim);font-variant-numeric:tabular-nums;
  }
  #world-odo{color:var(--accent);}
  .world-pills{margin-top:11px;display:flex;flex-wrap:wrap;gap:5px;}
  .world-pill{
    appearance:none;background:var(--pill-bg);border:1px solid var(--pill-border);
    border-radius:999px;padding:3.5px 10px;
    font-family:var(--mono);font-size:11px;line-height:1.35;
    color:var(--muted);cursor:pointer;
    transition:color .16s ease,border-color .16s ease,background-color .16s ease;
  }
  .world-pill:hover,.world-pill:focus-visible{color:var(--text);background:var(--toggle-hover);}
  .world-pill.is-active{color:var(--text);border-color:var(--accent);background:var(--toggle-hover);}
  .world-fact{
    margin-top:8px;min-height:1.45em;
    font-family:var(--mono);font-size:11px;line-height:1.42;color:var(--dim);
  }

  .horizon{
    position:relative;z-index:1;width:100%;overflow:hidden;
    user-select:none;-webkit-user-select:none;touch-action:none;cursor:grab;
    -webkit-tap-highlight-color:transparent;
  }
  .horizon:active{cursor:grabbing;}
  .horizon-bar{
    width:100%;max-width:44rem;margin:0 auto;padding:0 24px 4px;
    display:flex;align-items:center;justify-content:space-between;gap:10px;
  }
  .ride-controls{display:flex;align-items:center;gap:4px;min-width:0;}
  .ride-btn,.hop-btn,.sky-btn,.auto-btn{
    appearance:none;background:var(--pill-bg);border:1px solid var(--pill-border);border-radius:999px;
    height:24px;display:inline-flex;align-items:center;justify-content:center;padding:0 8px;
    color:var(--muted);font-family:var(--mono);font-size:10.5px;line-height:1;cursor:pointer;white-space:nowrap;
    touch-action:none;-webkit-touch-callout:none;user-select:none;-webkit-user-select:none;
    transition:color .16s ease,border-color .16s ease,background-color .16s ease;
  }
  .ride-btn{width:24px;padding:0;font-size:12px;}
  .ride-btn:hover,.ride-btn.active,.hop-btn:hover,.sky-btn:hover,.auto-btn:hover{
    color:var(--text);background:var(--toggle-hover);border-color:var(--line-strong);
  }
  .auto-btn.is-active{color:var(--accent);border-color:var(--accent);background:var(--toggle-hover);}
  .cue-text{
    font-family:var(--mono);font-size:10.5px;color:var(--dim);margin-left:4px;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  }
  .hint-keys{font-family:var(--mono);font-size:10px;color:var(--dim);white-space:nowrap;opacity:.7;}
  .horizon svg{display:block;width:100%;height:clamp(180px,max(29svh,17vw),380px);}
  .illus-red{stroke:var(--illus-red);transition:stroke .6s ease;}
  .illus-gold{stroke:var(--illus-gold);transition:stroke .6s ease;}
  .illus-amber{stroke:var(--illus-amber);transition:stroke .6s ease;}
  .illus-sage{stroke:var(--illus-sage);transition:stroke .6s ease;}
  .illus-trunk{stroke:var(--illus-trunk);transition:stroke .6s ease;}
  .illus-water{stroke:var(--illus-water);transition:stroke .6s ease;}
  .illus-ink{stroke:var(--illus-ink);transition:stroke .6s ease;}
  .leaf-fill{fill:var(--illus-gold);fill-opacity:.22;}
  .runner-head{fill:var(--bg);}
  .sky-stars{opacity:var(--star-opacity);transition:opacity .7s ease;}
  .headlamp-cone{opacity:0;transition:opacity .45s ease;pointer-events:none;}
  :root[data-sky="night"] .headlamp-cone,
  :root[data-world="moon"] .headlamp-cone,
  :root[data-world="mariana"] .headlamp-cone,
  :root[data-theme="dark"] .headlamp-cone{opacity:1;}
  @media(prefers-color-scheme:dark){
    :root:not([data-theme="light"]) .headlamp-cone{opacity:1;}
  }
  .fx-mote{stroke:var(--dim);opacity:.38;pointer-events:none;}
  .dust-puff{stroke:var(--illus-amber);fill:none;opacity:.7;animation:puff-fade .45s ease-out forwards;pointer-events:none;}
  @keyframes puff-fade{0%{opacity:.75;r:1.2;}100%{opacity:0;r:5.2;}}
  .beacon-dot{fill:var(--illus-red);animation:beacon-blink 2.2s ease-in-out infinite;}
  @keyframes beacon-blink{0%,100%{opacity:1;}50%{opacity:.22;}}
  .train-pass{animation:train-zip 5.6s linear infinite;}
  @keyframes train-zip{0%{transform:translateX(-110px);opacity:0;}12%{opacity:1;}88%{opacity:1;}100%{transform:translateX(260px);opacity:0;}}
  .lunar-meteor{animation:meteor-shoot 7.5s ease-out infinite;cursor:pointer;}
  @keyframes meteor-shoot{0%,72%{transform:translate(0,0);opacity:0;}76%{opacity:.95;}88%{transform:translate(85px,36px);opacity:0;}100%{opacity:0;}}
  .abyss-bubble{animation:bubble-rise 5.4s linear infinite;}
  @keyframes bubble-rise{0%{transform:translateY(0);opacity:0;}20%{opacity:.65;}85%{opacity:.4;}100%{transform:translateY(-64px);opacity:0;}}
  .milestone-token{animation:token-bob 2.2s ease-in-out infinite;}
  @keyframes token-bob{0%,100%{transform:translateY(0);}50%{transform:translateY(-4px);}}
  .water-ripple{stroke:var(--illus-water);stroke-width:1;fill:none;animation:ripple-expand 1.05s ease-out forwards;pointer-events:none;}
  .token-pop{stroke:var(--accent);stroke-width:1.4;fill:none;animation:token-burst .65s ease-out forwards;pointer-events:none;}
  @keyframes ripple-expand{0%{opacity:.85;rx:2;ry:.8;}100%{opacity:0;rx:30;ry:4.8;}}
  @keyframes token-burst{0%{opacity:.95;r:5;}100%{opacity:0;r:24;}}
  @media(max-width:600px){
    .page-shell{padding:14px 18px 4px;gap:8px;}
    .horizon-bar{padding:0 18px 4px;}
    .ride-controls{flex-wrap:wrap;gap:5px;row-gap:5px;}
    .ride-btn,.hop-btn,.sky-btn,.auto-btn{height:28px;padding:0 10px;}
    .ride-btn{width:28px;padding:0;font-size:13px;}
    .cue-text{flex-basis:100%;margin-left:0;font-size:10px;opacity:.75;}
    .hint-keys{display:none;}
    .world-pills{gap:4px;}
    .world-pill{padding:3px 8px;font-size:10.5px;}
    .horizon svg{height:clamp(145px,24svh,215px);}
  }
  @media(max-width:440px){
    .top-actions{gap:4px;}
    .sound-toggle,.cmd-btn,.snap-btn{padding:0 8px;height:28px;font-size:10.5px;}
    .sound-toggle span{display:none;}
  }
  @media(prefers-reduced-motion:reduce){
    *{transition:none !important;animation:none !important;}
  }
</style>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<main class="page-shell" id="main">
  <div class="topbar">
    <a class="back" href="index.html"><span aria-hidden="true">&larr;</span> Ankit Sinha</a>
    <div class="top-actions">
      <button class="snap-btn" id="snap-btn" type="button" aria-label="Save horizon postcard PNG" title="Save postcard PNG (P)">snap</button>
      <button class="cmd-btn" type="button" data-cmd-open aria-label="Open quick jump palette" title="Quick jump (/ or Cmd+K)">&#x2318;K</button>
      <button class="sound-toggle" id="sound-toggle" type="button" aria-label="Toggle ambient sound" aria-pressed="false" title="Play biome soundscape (M)">
        <svg class="icon-sound-off" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/>
          <line x1="22" y1="9" x2="16" y2="15"/><line x1="16" y1="9" x2="22" y2="15"/>
        </svg>
        <svg class="icon-sound-on" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/>
          <path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.8 5.8a9 9 0 0 1 0 12.4"/>
        </svg>
        <span>music</span>
      </button>
      <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Toggle color theme" title="Switch light / dark mode (D)">
        <svg class="icon-moon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/>
        </svg>
        <svg class="icon-sun" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <circle cx="12" cy="12" r="4"/>
          <path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4m11.4-11.4 1.4-1.4"/>
        </svg>
      </button>
    </div>
  </div>

  <div class="intro-block">
    <p class="eyebrow">Playground / 8 Infinite horizons</p>
    <h1 id="world-title">Himalayas</h1>
    <div class="world-meta">
      <span id="world-coords">34.1526° N · 77.5771° E · 4,250m</span>
      <span id="world-physics">1.00g · rolling alpine pass</span>
      <span id="world-odo">0.00 km · &#9733; 0</span>
    </div>
    <div class="world-pills" id="world-pills" role="tablist" aria-label="Choose landscape">
      <button class="world-pill" type="button" data-world-btn="delhi" aria-pressed="false">Delhi</button>
      <button class="world-pill is-active" type="button" data-world-btn="himalayas" aria-pressed="true">Himalayas</button>
      <button class="world-pill" type="button" data-world-btn="coast" aria-pressed="false">Coast</button>
      <button class="world-pill" type="button" data-world-btn="nyc" aria-pressed="false">NYC</button>
      <button class="world-pill" type="button" data-world-btn="moon" aria-pressed="false">Moon</button>
      <button class="world-pill" type="button" data-world-btn="tokyo" aria-pressed="false">Tokyo</button>
      <button class="world-pill" type="button" data-world-btn="thar" aria-pressed="false">Thar</button>
      <button class="world-pill" type="button" data-world-btn="mariana" aria-pressed="false">Mariana</button>
    </div>
    <p class="world-fact" id="world-fact" aria-live="polite">Click landmarks, hop rings (Space), cruise (A), or export postcard (P).</p>
  </div>
</main>

<div class="horizon" id="horizon">
  <div class="horizon-bar">
    <div class="ride-controls">
      <button class="ride-btn" id="ride-prev" type="button" aria-label="Ride backward">&lsaquo;</button>
      <button class="ride-btn" id="ride-next" type="button" aria-label="Ride forward">&rsaquo;</button>
      <button class="hop-btn" id="hop-btn" type="button" aria-label="Hop">hop</button>
      <button class="sky-btn" id="sky-btn" type="button" aria-label="Cycle time of day" title="Cycle day / dusk / night (T)">sky: day</button>
      <button class="auto-btn" id="auto-btn" type="button" aria-pressed="false" aria-label="Toggle ambient cruise" title="Toggle ambient cruise (A)">auto</button>
      <span class="cue-text" id="cue-text">drag / arrows · hop rings</span>
    </div>
    <span class="hint-keys">&larr;/&rarr; ride · Space hop · A auto · T sky · P snap · 1–8</span>
  </div>
  <svg id="horizon-svg" viewBox="0 62 1440 214" preserveAspectRatio="xMidYMax slice" aria-label="Infinite procedural landscape">
    <defs id="static-defs">
      <linearGradient id="headlamp-grad" x1="0%" y1="50%" x2="100%" y2="50%">
        <stop offset="0%" stop-color="var(--illus-gold)" stop-opacity="0.28"/>
        <stop offset="100%" stop-color="var(--illus-gold)" stop-opacity="0"/>
      </linearGradient>
    </defs>
    <defs id="world-defs"></defs>
    <g id="sky-layer" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <g id="bg-parallax" opacity="0.25" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <g id="world-track" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <path id="terrain-fill" fill="var(--paper)" stroke="none"/>
    <path id="terrain-line" class="illus-red" fill="none" stroke-width="1.4" stroke-linecap="round"/>
    <g id="milestone-layer" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <g id="fx-layer" fill="none" stroke-linecap="round" pointer-events="none"></g>
    <g id="water-band" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path class="illus-water water-surface" stroke-width="1.2" opacity="0.6" d="M0 242 Q360 240 720 242 T1440 242"/>
      <g id="water-track"></g>
      <g id="water-ripples"></g>
    </g>
    <g id="runner" transform="translate(556 222)" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <g id="runner-tilt">
        <path id="headlamp" class="headlamp-cone" d="M10 -12 L154 -38 L154 8 Z" fill="url(#headlamp-grad)" stroke="none"/>
        <g id="vehicle-body"></g>
      </g>
    </g>
  </svg>
</div>

<script>
(function(){
  var SVG_NS = "http://www.w3.org/2000/svg";
  var TILE_W = 1440, BASE_X = 556, BASE_Y = 222;
  var WORLD_IDS = ["delhi", "himalayas", "coast", "nyc", "moon", "tokyo", "thar", "mariana"];
  var SKIES = ["day", "dusk", "night"];
  var skyIdx = 0;

  var worldDefs = document.getElementById("world-defs");
  var bgParallax = document.getElementById("bg-parallax");
  var worldTrack = document.getElementById("world-track");
  var waterTrack = document.getElementById("water-track");
  var skyLayer = document.getElementById("sky-layer");
  var terrainFill = document.getElementById("terrain-fill");
  var terrainLine = document.getElementById("terrain-line");
  var milestoneLayer = document.getElementById("milestone-layer");
  var fxLayer = document.getElementById("fx-layer");
  var ripples = document.getElementById("water-ripples");
  var runner = document.getElementById("runner");
  var runnerTilt = document.getElementById("runner-tilt");
  var vehicleBody = document.getElementById("vehicle-body");
  var svg = document.getElementById("horizon-svg");
  var horizon = document.getElementById("horizon");
  var cueEl = document.getElementById("cue-text");
  var factEl = document.getElementById("world-fact");
  var titleEl = document.getElementById("world-title");
  var coordsEl = document.getElementById("world-coords");
  var physicsEl = document.getElementById("world-physics");
  var odoEl = document.getElementById("world-odo");
  var skyBtn = document.getElementById("sky-btn");
  var autoBtn = document.getElementById("auto-btn");
  var snapBtn = document.getElementById("snap-btn");
  var pills = document.querySelectorAll("[data-world-btn]");

  var cache = new Map();
  var pack = null;
  var posChunks = [], negChunks = [];
  var posCursor = 0, negCursor = 0, nextIdx = 0;
  var activeEls = new Map();
  var collectedSlots = new Set();
  var particles = [];
  var worldX = 0, waterX = 0, bgX = 0, vel = 0, wheelAngle = 0, crankAngle = 0.7;
  var jumpOffset = 0, jumpVel = 0, jumpBuffer = 0, runnerLean = 0, lastTime = null, rafId = null;
  var distPx = 0, starCount = 0;
  var autoCruise = false;
  var leftDown = false, rightDown = false, shiftDown = false, btnDir = 0, inputDir = 0;
  var dragging = false, dragMoved = false, dragStartX = 0, lastPX = 0, lastPT = 0, dragVel = 0, suppressClick = false;
  var wheelBack = null, wheelFront = null, legFront = null, legBack = null, propEl = null;

  function wrapMod(v, m){ return ((v % m) + m) % m; }

  function terrainY(wx){
    if(!pack || !pack.terrain || !pack.terrain.amp) return BASE_Y;
    var t = pack.terrain;
    return BASE_Y + t.amp * Math.sin(wx * t.freq) + (t.amp2 || 0) * Math.cos(wx * (t.freq2 || t.freq * 2.1));
  }

  function terrainSlopeDeg(wx){
    if(!pack || !pack.terrain || !pack.terrain.amp) return 0;
    var dy = terrainY(wx + 8) - terrainY(wx - 8);
    return Math.atan2(dy, 16) * 180 / Math.PI;
  }

  function updateTerrainPath(){
    var dLine = "", dFill = "";
    var sloped = !!(pack && pack.terrain && pack.terrain.amp);
    for(var sx = -96; sx <= 1536; sx += 24){
      var y = terrainY(sx + worldX).toFixed(1);
      dLine += (sx === -96 ? "M" : "L") + sx + " " + y;
      if(sloped) dFill += (sx === -96 ? "M" : "L") + sx + " " + y;
    }
    if(sloped) dFill += "L1536 241L-96 241Z";
    terrainLine.setAttribute("d", dLine);
    terrainFill.setAttribute("d", dFill);
  }

  function loadStats(id){
    try{
      distPx = parseFloat(localStorage.getItem("world_dist_" + id) || "0") || 0;
      starCount = parseInt(localStorage.getItem("world_stars_" + id) || "0", 10) || 0;
    }catch(_){ distPx = 0; starCount = 0; }
    syncOdo();
  }

  function saveStats(){
    if(!pack) return;
    try{
      localStorage.setItem("world_dist_" + pack.id, distPx.toFixed(0));
      localStorage.setItem("world_stars_" + pack.id, String(starCount));
    }catch(_){}
  }

  function syncOdo(){
    var km = distPx / 520;
    odoEl.textContent = km.toFixed(2) + " km · ★ " + starCount;
  }

  function setSky(idx){
    skyIdx = (idx + SKIES.length) % SKIES.length;
    var mode = SKIES[skyIdx];
    document.documentElement.setAttribute("data-sky", mode);
    if(skyBtn) skyBtn.textContent = "sky: " + mode;
    if(window.SiteFavicon && window.SiteFavicon.sync) window.SiteFavicon.sync();
  }
  skyBtn.addEventListener("click", function(e){ e.stopPropagation(); setSky(skyIdx + 1); });

  function setAuto(on){
    autoCruise = !!on;
    if(autoBtn){
      autoBtn.classList.toggle("is-active", autoCruise);
      autoBtn.setAttribute("aria-pressed", autoCruise ? "true" : "false");
    }
    if(autoCruise) ensureLoop();
  }
  if(autoBtn){
    autoBtn.addEventListener("click", function(e){ e.stopPropagation(); setAuto(!autoCruise); });
  }

  function initParticles(worldId){
    fxLayer.innerHTML = "";
    particles = [];
    for(var i = 0; i < 14; i++){
      var el = document.createElementNS(SVG_NS, "line");
      var x = (i * 109 + 37) % 1440;
      var y = 84 + (i * 43) % 126;
      var len = worldId === "tokyo" ? 11 : (worldId === "mariana" || worldId === "moon") ? 1.6 : 6;
      el.setAttribute("class", "fx-mote");
      el.setAttribute("stroke-width", (worldId === "mariana" || worldId === "moon") ? "1.3" : "0.95");
      fxLayer.appendChild(el);
      particles.push({ el: el, x: x, y: y, len: len, spd: 18 + (i % 5) * 9 });
    }
    updateParticles(0);
  }

  function updateParticles(dt){
    if(!particles.length || !pack) return;
    var isMariana = pack.id === "mariana";
    var isMoon = pack.id === "moon";
    var wind = isMoon ? (-vel * 0.28) : ((isMariana ? -8 : -22) - vel * 0.48);
    for(var i = 0; i < particles.length; i++){
      var p = particles[i];
      if(dt > 0){
        p.x = wrapMod(p.x + (wind - ((isMariana || isMoon) ? 0 : p.spd)) * dt, 1460);
        if(isMariana) p.y = 84 + wrapMod(p.y - 84 - p.spd * 0.55 * dt, 132);
      }
      var len = isMoon ? (1.4 + Math.min(6, Math.abs(vel) * 0.015)) : (p.len + Math.min(18, Math.abs(vel) * 0.032));
      p.el.setAttribute("x1", p.x.toFixed(1));
      p.el.setAttribute("y1", p.y.toFixed(1));
      p.el.setAttribute("x2", (isMariana ? p.x : p.x + len).toFixed(1));
      p.el.setAttribute("y2", (isMariana ? p.y - 4.5 : p.y).toFixed(1));
    }
  }

  function spawnLandPuff(sx, sy){
    for(var i = -1; i <= 1; i += 2){
      var c = document.createElementNS(SVG_NS, "circle");
      c.setAttribute("class", "dust-puff");
      c.setAttribute("cx", (sx + i * 7).toFixed(1));
      c.setAttribute("cy", (sy - 1.5).toFixed(1));
      c.setAttribute("r", "1.4");
      c.setAttribute("stroke-width", "1.05");
      fxLayer.appendChild(c);
      (function(node){ setTimeout(function(){ node.remove(); }, 460); })(c);
    }
  }

  function renderVehicle(type){
    propEl = null; legFront = null; legBack = null; wheelBack = null; wheelFront = null;
    if(type === "rover"){
      vehicleBody.innerHTML =
        '<g id="wheel-back" transform="translate(-10 -5)"><circle class="illus-gold" cx="0" cy="0" r="5" stroke-width="1.35"/><path class="illus-amber" stroke-width="1" d="M-4 0h8M0-4v8"/></g>' +
        '<g id="wheel-front" transform="translate(10 -5)"><circle class="illus-gold" cx="0" cy="0" r="5" stroke-width="1.35"/><path class="illus-amber" stroke-width="1" d="M-4 0h8M0-4v8"/></g>' +
        '<path class="illus-ink" stroke-width="1.3" d="M-10-5l4-5h12l4 5"/>' +
        '<path class="illus-red" fill="var(--paper)" stroke-width="1.4" d="M-11-10h22v-6h-22Z"/>' +
        '<path class="illus-water" stroke-width="1.2" d="M4-16v-8l5-4"/>';
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
    }else if(type === "shinkansen"){
      vehicleBody.innerHTML =
        '<g id="wheel-back" transform="translate(-11 -4)"><circle class="illus-gold" cx="0" cy="0" r="4" stroke-width="1.2"/><path class="illus-ink" stroke-width="0.7" d="M-3 0h6"/></g>' +
        '<g id="wheel-front" transform="translate(10 -4)"><circle class="illus-gold" cx="0" cy="0" r="4" stroke-width="1.2"/><path class="illus-ink" stroke-width="0.7" d="M-3 0h6"/></g>' +
        '<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="M-16-6h26q9 0 11-5-4-4-11-4h-26z"/>' +
        '<path class="illus-red" stroke-width="1.3" d="M-15-9h27"/>' +
        '<path class="illus-water" stroke-width="1.15" d="M4-13h8l3 2"/>';
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
    }else if(type === "buggy"){
      vehicleBody.innerHTML =
        '<g id="wheel-back" transform="translate(-10 -6.5)"><circle class="illus-ink" cx="0" cy="0" r="6.5" stroke-width="1.4"/><path class="illus-amber" stroke-width="0.9" d="M-5 0h10M0-5v10"/></g>' +
        '<g id="wheel-front" transform="translate(11 -5.5)"><circle class="illus-ink" cx="0" cy="0" r="5.5" stroke-width="1.35"/><path class="illus-amber" stroke-width="0.9" d="M-4 0h8M0-4v8"/></g>' +
        '<path class="illus-red" stroke-width="1.4" d="M-10-6.5l5-5h11l5 6"/>' +
        '<path class="illus-gold" stroke-width="1.3" d="M-6-11.5l4-7h9l3 7"/>';
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
    }else if(type === "sub"){
      vehicleBody.innerHTML =
        '<path class="illus-water" fill="var(--paper)" stroke-width="1.45" d="M-14-12q0-6 14-6t15 6q0 6-15 6t-14-6z"/>' +
        '<path class="illus-gold" stroke-width="1.3" d="M-4-18v-5h8v5"/>' +
        '<circle class="illus-gold" cx="6" cy="-12" r="2.6" stroke-width="1.15"/>' +
        '<path id="sub-prop" class="illus-red" stroke-width="1.3" d="M-17-16v8M-15-12h-4"/>';
      propEl = document.getElementById("sub-prop");
    }else{
      vehicleBody.innerHTML =
        '<g id="wheel-back" transform="translate(-7 -6)"><circle class="illus-ink" cx="0" cy="0" r="6" stroke-width="1.3"/><path class="illus-ink" stroke-width="0.7" opacity="0.55" d="M-5.4 0h10.8M0-5.4v10.8"/></g>' +
        '<g id="wheel-front" transform="translate(9 -6)"><circle class="illus-ink" cx="0" cy="0" r="6" stroke-width="1.3"/><path class="illus-ink" stroke-width="0.7" opacity="0.55" d="M-5.4 0h10.8M0-5.4v10.8"/></g>' +
        '<path class="illus-red" stroke-width="1.4" d="M-7-6 0-6 5-15-4-15ZM-7-6-4-15M5-15 9-6M5-15 6-19 9-19"/>' +
        '<path id="leg-back" class="illus-ink" stroke-width="1.2" opacity="0.65" d="M0-14 3-11 2-6"/>' +
        '<path class="illus-ink" stroke-width="1.4" d="M-3-16 0-14 2-20 8-19"/><circle class="runner-head illus-ink" cx="2" cy="-24" r="3" stroke-width="1.3"/>' +
        '<path class="illus-red" stroke-width="1.3" d="M2-23q-4-3-7-2"/>' +
        '<path id="leg-front" class="illus-ink" stroke-width="1.35" d="M0-14-1-10 1-6"/>';
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
      legFront = document.getElementById("leg-front");
      legBack = document.getElementById("leg-back");
    }
  }

  function renderSky(mode){
    var stars = '<g class="sky-stars" stroke="none">';
    for(var i = 0; i < 30; i++){
      var sx = 42 + (i * 49) % 1365;
      var sy = 69 + (i * 29) % 82;
      stars += '<circle fill="var(--illus-ink)" opacity="' + (0.35 + (i % 4) * 0.16).toFixed(2) + '" cx="' + sx + '" cy="' + sy + '" r="' + (i % 3 === 0 ? "1.15" : "0.7") + '"/>';
    }
    stars += '</g>';

    if(mode === "lunar"){
      skyLayer.innerHTML = stars +
        '<g class="sky-orb" style="cursor:pointer"><circle class="illus-water" cx="235" cy="104" r="16.5" stroke-width="1.35"/><path class="illus-sage" stroke-width="1.15" d="M225 99q5-6 11-2t4 8q-4 5-10 2t-5-8Z"/><path class="illus-sage" stroke-width="1.05" d="M240 107q4-1 5 4t-5 4"/><path class="illus-ink" opacity="0.45" stroke-width="0.9" d="M224 92a17 17 0 0 1 22 22"/></g>' +
        '<path id="meteor-hit" class="lunar-meteor illus-gold" stroke-width="1.2" d="M840 78l34 14"/>';
    }else if(mode === "abyss"){
      skyLayer.innerHTML = stars +
        '<g class="sky-orb" style="cursor:pointer"><path class="illus-water" stroke-width="1.2" d="M222 104q13-14 26 0z"/><path class="illus-gold" stroke-width="0.95" opacity="0.7" d="M228 105q-2 10 1 16M235 105v18M242 105q2 10-1 16"/></g>' +
        '<circle class="abyss-bubble illus-water" cx="480" cy="180" r="2.2" stroke-width="1"/>' +
        '<circle class="abyss-bubble illus-gold" style="animation-delay:-2.1s" cx="920" cy="190" r="1.8" stroke-width="1"/>' +
        '<circle class="abyss-bubble illus-water" style="animation-delay:-3.7s" cx="1180" cy="176" r="2.6" stroke-width="1"/>';
    }else{
      var birds = mode === "coast"
        ? '<path class="illus-ink" opacity="0.65" stroke-width="1.15" d="M880 96q4-4 8 0 4-4 8 0M940 110q3-3 6 0 3-3 6 0M1080 90q4-4 8 0 4-4 8 0"/>'
        : '<path class="illus-ink" opacity="0.52" stroke-width="1.15" d="M980 96q3-3 6 0 3-3 6 0M1050 112q2.5-2.5 5 0 2.5-2.5 5 0"/>';
      skyLayer.innerHTML = stars +
        '<g class="sky-orb" style="cursor:pointer"><circle class="illus-gold" cx="235" cy="104" r="13.5" stroke-width="1.4"/><circle class="illus-gold" cx="235" cy="104" r="24" stroke-width="0.85" stroke-dasharray="3 7" opacity="0.45"/></g>' +
        birds;
    }
  }

  function updateMilestones(){
    if(!pack) return;
    milestoneLayer.innerHTML = "";
    var startSlot = Math.floor((worldX - 160) / 520);
    var endSlot = Math.ceil((worldX + 1600) / 520);
    for(var slot = startSlot; slot <= endSlot; slot++){
      if(slot === 0 || collectedSlots.has(slot)) continue;
      var wx = slot * 520 + 260;
      var sx = wx - worldX;
      var sy = terrainY(wx) - 42;
      if(sx < -40 || sx > 1480) continue;
      var g = document.createElementNS(SVG_NS, "g");
      g.setAttribute("class", "milestone-token");
      g.setAttribute("data-slot", String(slot));
      g.innerHTML = '<circle class="illus-gold" cx="' + sx.toFixed(1) + '" cy="' + sy.toFixed(1) + '" r="6.5" stroke-width="1.25"/><path class="illus-red" stroke-width="1.1" d="M' + sx.toFixed(1) + ' ' + (sy - 3).toFixed(1) + 'v6M' + (sx - 3).toFixed(1) + ' ' + sy.toFixed(1) + 'h6"/>';
      milestoneLayer.appendChild(g);
    }
  }

  function resetWorldTrack(newPack){
    pack = newPack;
    worldDefs.innerHTML = "";
    worldTrack.innerHTML = "";
    waterTrack.innerHTML = pack.boats || "";
    activeEls.clear();
    collectedSlots.clear();
    posChunks = []; negChunks = [];
    posCursor = 0; negCursor = 0; nextIdx = 0;
    worldX = 0; waterX = 0; bgX = 0; vel = 0; jumpOffset = 0; jumpVel = 0; jumpBuffer = 0; runnerLean = 0;

    if(pack.bgParallax){
      var bgG = document.createElementNS(SVG_NS, "g");
      bgG.setAttribute("id", "bg-tile");
      bgG.innerHTML = pack.bgParallax;
      worldDefs.appendChild(bgG);
      bgParallax.innerHTML = '<use href="#bg-tile"/><use href="#bg-tile" x="1440"/>';
    }else{
      bgParallax.innerHTML = "";
    }

    Object.keys(pack.segments).forEach(function(id){
      var g = document.createElementNS(SVG_NS, "g");
      g.setAttribute("id", "wseg-" + id);
      g.innerHTML = pack.segments[id].svg;
      worldDefs.appendChild(g);
    });

    document.documentElement.setAttribute("data-world", pack.id);
    titleEl.textContent = pack.label;
    coordsEl.textContent = pack.meta;
    physicsEl.textContent = pack.physics;
    factEl.textContent = "Click landmarks, hop rings (Space), cruise (A), or export postcard (P).";
    cueEl.textContent = "drag / arrows · hop rings";
    loadStats(pack.id);
    renderSky(pack.skyMode);
    renderVehicle(pack.vehicle);
    initParticles(pack.id);
    renderChunks();
    updateTerrainPath();
    updateMilestones();
    worldTrack.setAttribute("transform", "translate(0 0)");
    waterTrack.setAttribute("transform", "translate(0 0)");
    bgParallax.setAttribute("transform", "translate(0 0)");
    runner.setAttribute("transform", "translate(" + BASE_X + " " + terrainY(BASE_X).toFixed(2) + ")");
    runnerTilt.setAttribute("transform", "");
    if(window.SiteFavicon && window.SiteFavicon.sync) window.SiteFavicon.sync();
    if(window.SiteSound && window.SiteSound.setBiome){
      window.SiteSound.setBiome(pack.biomeSound);
    }
  }

  function chunkMeta(stepIdx){
    var cyc = pack.cycle, n = cyc.length;
    var segId = cyc[((stepIdx % n) + n) % n];
    return { id: segId, w: pack.segments[segId].w };
  }
  function ensureRightTo(tx){
    while(posCursor < tx){
      var m = chunkMeta(posChunks.length);
      posChunks.push({ idx: nextIdx++, id: m.id, x0: posCursor, x1: posCursor + m.w });
      posCursor += m.w;
    }
  }
  function ensureLeftTo(tx){
    while(negCursor > tx){
      var m = chunkMeta(-(negChunks.length + 1));
      negChunks.push({ idx: nextIdx++, id: m.id, x0: negCursor - m.w, x1: negCursor });
      negCursor -= m.w;
    }
  }
  function renderChunks(){
    if(!pack) return;
    var vl = worldX - 500, vr = worldX + TILE_W + 500;
    ensureLeftTo(vl); ensureRightTo(vr);
    var visible = new Map();
    for(var i = 0; i < posChunks.length; i++){
      var ch = posChunks[i];
      if(ch.x1 >= vl && ch.x0 <= vr) visible.set(ch.idx, ch);
    }
    for(var j = 0; j < negChunks.length; j++){
      var ch2 = negChunks[j];
      if(ch2.x1 >= vl && ch2.x0 <= vr) visible.set(ch2.idx, ch2);
    }
    activeEls.forEach(function(el, id){ if(!visible.has(id)){ el.remove(); activeEls.delete(id); } });
    visible.forEach(function(ch, id){
      if(!activeEls.has(id)){
        var u = document.createElementNS(SVG_NS, "use");
        u.setAttribute("href", "#wseg-" + ch.id);
        u.setAttribute("x", ch.x0);
        worldTrack.appendChild(u);
        activeEls.set(id, u);
      }
    });
  }

  function monumentAt(wx){
    if(!pack) return null;
    for(var i = 0; i < posChunks.length; i++){
      var c = posChunks[i];
      if(wx >= c.x0 && wx < c.x1){
        var m = pack.segments[c.id];
        return (m && m.name && wx - c.x0 >= m.a && wx - c.x0 <= m.b) ? m : null;
      }
    }
    for(var j = 0; j < negChunks.length; j++){
      var c2 = negChunks[j];
      if(wx >= c2.x0 && wx < c2.x1){
        var m2 = pack.segments[c2.id];
        return (m2 && m2.name && wx - c2.x0 >= m2.a && wx - c2.x0 <= m2.b) ? m2 : null;
      }
    }
    return null;
  }

  function checkMilestoneCapture(){
    if(!pack || jumpOffset > -12) return;
    var riderWx = worldX + BASE_X;
    var slot = Math.floor(riderWx / 520);
    if(slot === 0 || collectedSlots.has(slot)) return;
    var ringWx = slot * 520 + 260;
    if(Math.abs(riderWx - ringWx) <= 30){
      collectedSlots.add(slot);
      starCount += 1;
      saveStats();
      syncOdo();
      var names = pack.milestones || ["horizon marker"];
      var label = names[Math.abs(slot) % names.length];
      cueEl.textContent = "★ " + label;
      factEl.textContent = "Collected ring · " + label + " (" + (distPx / 520).toFixed(2) + " km)";
      var c = document.createElementNS(SVG_NS, "circle");
      c.setAttribute("class", "token-pop");
      c.setAttribute("cx", String(ringWx - worldX));
      c.setAttribute("cy", String(terrainY(ringWx) - 42));
      c.setAttribute("r", "6");
      ripples.appendChild(c);
      setTimeout(function(){ c.remove(); }, 700);
      if(window.SiteSound && window.SiteSound.playMilestone) window.SiteSound.playMilestone(pack.biomeSound);
      updateMilestones();
    }
  }

  function advanceWorld(dx){
    worldX += dx;
    distPx += Math.abs(dx);
    if(Math.random() < 0.08) saveStats();
    syncOdo();
    waterX += dx * 0.34;
    bgX = wrapMod(bgX + dx * 0.25, TILE_W);
    wheelAngle = (wheelAngle + dx * (180 / (Math.PI * 6))) % 360;
    crankAngle += dx * 0.14;
    renderChunks();
    updateTerrainPath();
    updateMilestones();
    worldTrack.setAttribute("transform", "translate(" + (-worldX).toFixed(2) + " 0)");
    waterTrack.setAttribute("transform", "translate(" + (-wrapMod(waterX, TILE_W)).toFixed(2) + " 0)");
    bgParallax.setAttribute("transform", "translate(" + (-bgX).toFixed(2) + " 0)");
    if(wheelBack) wheelBack.setAttribute("transform", (pack.vehicle === "rover" ? "translate(-10 -5)" : pack.vehicle === "shinkansen" ? "translate(-11 -4)" : pack.vehicle === "buggy" ? "translate(-10 -6.5)" : "translate(-7 -6)") + " rotate(" + wheelAngle.toFixed(1) + ")");
    if(wheelFront) wheelFront.setAttribute("transform", (pack.vehicle === "rover" ? "translate(10 -5)" : pack.vehicle === "shinkansen" ? "translate(10 -4)" : pack.vehicle === "buggy" ? "translate(11 -5.5)" : "translate(9 -6)") + " rotate(" + wheelAngle.toFixed(1) + ")");
    if(propEl){
      var py = Math.sin(crankAngle * 1.4) * 2.5;
      propEl.setAttribute("d", "M-17 " + (-16 + py).toFixed(1) + "v8M-15-12h-4");
    }
    if(legFront && legBack){
      var fkx = 1.5 + Math.cos(crankAngle) * 2.8, fky = -9.5 + Math.sin(crankAngle) * 2.2;
      var ffx = Math.cos(crankAngle) * 3.4, ffy = -6 + Math.sin(crankAngle) * 2.0;
      legFront.setAttribute("d", "M0-14 " + fkx.toFixed(1) + " " + fky.toFixed(1) + " " + ffx.toFixed(1) + " " + ffy.toFixed(1));
      var bkx = 1.5 + Math.cos(crankAngle + Math.PI) * 2.8, bky = -9.5 + Math.sin(crankAngle + Math.PI) * 2.2;
      var bfx = Math.cos(crankAngle + Math.PI) * 3.4, bfy = -6 + Math.sin(crankAngle + Math.PI) * 2.0;
      legBack.setAttribute("d", "M0-14 " + bkx.toFixed(1) + " " + bky.toFixed(1) + " " + bfx.toFixed(1) + " " + bfy.toFixed(1));
    }
  }

  function spawnRipple(sx, sy){
    var e = document.createElementNS(SVG_NS, "ellipse");
    e.setAttribute("class", "water-ripple");
    e.setAttribute("cx", sx.toFixed(1)); e.setAttribute("cy", sy.toFixed(1));
    e.setAttribute("rx", "2"); e.setAttribute("ry", "0.8");
    ripples.appendChild(e);
    setTimeout(function(){ e.remove(); }, 1100);
    if(window.SiteSound) window.SiteSound.playRipple();
  }

  function ensureLoop(){ if(!rafId){ lastTime = null; rafId = requestAnimationFrame(tick); } }
  function triggerHopAudio(){
    if(window.SiteSound && window.SiteSound.playHop) window.SiteSound.playHop(pack.biomeSound);
    else if(window.SiteSound) window.SiteSound.playBell();
  }
  function hop(){
    if(!pack) return;
    if(pack.vehicle === "sub"){
      var gy = terrainY(worldX + BASE_X);
      var minOff = 96 - gy;
      if(jumpOffset <= minOff + 3){
        jumpOffset = minOff;
        if(jumpVel < 0) jumpVel = 0;
        return;
      }
      jumpVel = pack.jumpVel * (jumpOffset < minOff * 0.55 ? 0.72 : 1);
      triggerHopAudio();
      ensureLoop();
      return;
    }
    if(jumpOffset >= -3 && jumpVel >= -20){
      jumpOffset = Math.min(0, jumpOffset);
      jumpVel = pack.jumpVel;
      jumpBuffer = 0;
      triggerHopAudio();
      ensureLoop();
    }else{
      jumpBuffer = 0.2;
      ensureLoop();
    }
  }

  function tick(now){
    rafId = null;
    var dt = lastTime === null ? 0.016 : Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
    lastTime = now;
    if(pack && !dragging){
      if(inputDir !== 0){
        var tgt = inputDir * pack.cruise * (shiftDown ? 1.45 : 1);
        vel += (tgt - vel) * Math.min(1, 9 * dt);
        advanceWorld(vel * dt);
      }else if(autoCruise){
        var atgt = pack.cruise * 0.62;
        vel += (atgt - vel) * Math.min(1, 4.5 * dt);
        advanceWorld(vel * dt);
      }else if(vel !== 0){
        vel *= Math.exp(-(pack.drag || 4.2) * dt);
        if(Math.abs(vel) < 1.2) vel = 0;
        if(vel !== 0) advanceWorld(vel * dt);
      }
    }
    updateParticles(dt);
    if(window.SiteSound && pack){
      window.SiteSound.setSpeed(Math.min(1, Math.abs(vel) / pack.cruise));
    }
    if(jumpBuffer > 0) jumpBuffer = Math.max(0, jumpBuffer - dt);
    if(pack && (jumpOffset < 0 || jumpVel !== 0)){
      jumpOffset += jumpVel * dt;
      jumpVel += pack.gravity * dt;
      if(pack.vehicle === "sub"){
        var minSub = 96 - terrainY(worldX + BASE_X);
        if(jumpOffset < minSub){
          jumpOffset = minSub;
          if(jumpVel < 0) jumpVel = 0;
        }
      }
      checkMilestoneCapture();
      if(jumpOffset >= 0 && jumpVel > 0){
        var impact = jumpVel;
        jumpOffset = 0; jumpVel = 0;
        spawnLandPuff(BASE_X, terrainY(worldX + BASE_X));
        if(window.SiteSound && window.SiteSound.playLand) window.SiteSound.playLand(impact, pack.biomeSound);
        if(jumpBuffer > 0){
          jumpBuffer = 0;
          jumpVel = pack.jumpVel;
          triggerHopAudio();
        }
      }
    }
    var moving = dragging ? dragMoved : Math.abs(vel) > 4;
    var bob = (jumpOffset === 0 && moving) ? Math.sin(crankAngle * 2) * 0.45 : 0;
    var gy = terrainY(worldX + BASE_X);
    runner.setAttribute("transform", "translate(" + BASE_X + " " + (gy + jumpOffset + bob).toFixed(2) + ")");
    var slope = terrainSlopeDeg(worldX + BASE_X);
    var targetLean = jumpOffset < 0 ? Math.max(-7, Math.min(6, jumpVel * 0.03)) : Math.max(-14, Math.min(14, slope + vel * 0.01));
    runnerLean += (targetLean - runnerLean) * Math.min(1, 14 * dt);
    if(Math.abs(runnerLean - targetLean) < 0.08) runnerLean = targetLean;
    runnerTilt.setAttribute("transform", Math.abs(runnerLean) > 0.15 ? "rotate(" + runnerLean.toFixed(1) + " 0 -6)" : "");

    if(autoCruise || inputDir !== 0 || vel !== 0 || dragging || jumpOffset < 0 || jumpVel !== 0 || Math.abs(runnerLean - targetLean) > 0.08){
      rafId = requestAnimationFrame(tick);
    }else{
      saveStats();
    }
  }

  function buildPostcardSvgString(){
    var cs = getComputedStyle(document.documentElement);
    function cv(name, fb){ return cs.getPropertyValue(name).trim() || fb; }
    var vars = {
      "--paper": cv("--paper", cv("--bg", "#ffffff")),
      "--bg": cv("--bg", "#ffffff"),
      "--illus-red": cv("--illus-red", "#c84b31"),
      "--illus-gold": cv("--illus-gold", "#b6802c"),
      "--illus-amber": cv("--illus-amber", "#c97c2f"),
      "--illus-sage": cv("--illus-sage", "#4e7c44"),
      "--illus-trunk": cv("--illus-trunk", "#7d6654"),
      "--illus-water": cv("--illus-water", "#537ea8"),
      "--illus-ink": cv("--illus-ink", "#191918"),
      "--accent": cv("--accent", "#c84b31"),
      "--dim": cv("--dim", "#6f6c65"),
      "--star-opacity": cv("--star-opacity", "0"),
    };
    var clone = svg.cloneNode(true);
    clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    clone.setAttribute("width", "1440");
    clone.setAttribute("height", "214");
    var styleNode = document.createElementNS(SVG_NS, "style");
    styleNode.textContent =
      ".illus-red{stroke:" + vars["--illus-red"] + ";}" +
      ".illus-gold{stroke:" + vars["--illus-gold"] + ";}" +
      ".illus-amber{stroke:" + vars["--illus-amber"] + ";}" +
      ".illus-sage{stroke:" + vars["--illus-sage"] + ";}" +
      ".illus-trunk{stroke:" + vars["--illus-trunk"] + ";}" +
      ".illus-water{stroke:" + vars["--illus-water"] + ";}" +
      ".illus-ink{stroke:" + vars["--illus-ink"] + ";}" +
      ".leaf-fill{fill:" + vars["--illus-gold"] + ";fill-opacity:.22;}" +
      ".runner-head{fill:" + vars["--bg"] + ";}" +
      ".sky-stars{opacity:" + vars["--star-opacity"] + ";}" +
      ".fx-mote{stroke:" + vars["--dim"] + ";opacity:.38;}" +
      ".beacon-dot{fill:" + vars["--illus-red"] + ";}";
    var bgRect = document.createElementNS(SVG_NS, "rect");
    bgRect.setAttribute("x", "0"); bgRect.setAttribute("y", "62");
    bgRect.setAttribute("width", "1440"); bgRect.setAttribute("height", "214");
    bgRect.setAttribute("fill", vars["--paper"]);
    clone.insertBefore(styleNode, clone.firstChild);
    clone.insertBefore(bgRect, styleNode.nextSibling);
    var raw = new XMLSerializer().serializeToString(clone);
    return raw.replace(/var\\((--[a-z-]+)\\)/g, function(_, k){ return vars[k] || "#888"; });
  }
  window.buildPostcardSvgString = buildPostcardSvgString;

  function exportPostcard(){
    if(!pack) return;
    var svgStr = buildPostcardSvgString();
    var blob = new Blob([svgStr], { type: "image/svg+xml;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var img = new Image();
    img.onload = function(){
      var c = document.createElement("canvas");
      c.width = 1440; c.height = 248;
      var ctx = c.getContext("2d");
      var cs = getComputedStyle(document.documentElement);
      ctx.fillStyle = cs.getPropertyValue("--paper").trim() || cs.getPropertyValue("--bg").trim() || "#ffffff";
      ctx.fillRect(0, 0, c.width, c.height);
      ctx.drawImage(img, 0, 0, 1440, 214);
      ctx.fillStyle = cs.getPropertyValue("--dim").trim() || "#6f6c65";
      ctx.font = "12px monospace";
      ctx.fillText("anki.site/worlds · " + pack.label + " · " + pack.meta + " · " + odoEl.textContent, 24, 234);
      URL.revokeObjectURL(url);
      c.toBlob(function(pngBlob){
        if(!pngBlob) return;
        var a = document.createElement("a");
        a.href = URL.createObjectURL(pngBlob);
        a.download = "anki-site-" + pack.id + ".png";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(function(){ URL.revokeObjectURL(a.href); }, 1000);
        if(snapBtn){
          snapBtn.textContent = "saved";
          snapBtn.classList.add("is-saved");
          setTimeout(function(){ snapBtn.textContent = "snap"; snapBtn.classList.remove("is-saved"); }, 1500);
        }
      }, "image/png");
    };
    img.src = url;
  }
  if(snapBtn){
    snapBtn.addEventListener("click", function(e){ e.stopPropagation(); exportPostcard(); });
  }

  function svgCoords(e){
    var r = svg.getBoundingClientRect();
    if(!r.width || !r.height) return null;
    var s = Math.max(r.width / 1440, r.height / 214);
    return {
      sx: (e.clientX - r.left - (r.width - 1440 * s) / 2) / s,
      sy: 62 + (e.clientY - r.top - (r.height - 214 * s)) / s
    };
  }

  horizon.addEventListener("pointerdown", function(e){
    if(e.button !== undefined && e.button !== 0) return;
    if(e.target.closest("button")) return;
    setAuto(false);
    dragging = true; dragMoved = false; dragStartX = e.clientX; lastPX = e.clientX; lastPT = performance.now(); dragVel = 0; vel = 0;
    try{ horizon.setPointerCapture(e.pointerId); }catch(_){}
    ensureLoop();
  });
  horizon.addEventListener("pointermove", function(e){
    if(!dragging) return;
    var now = performance.now();
    if(!dragMoved && Math.abs(e.clientX - dragStartX) > 5){ dragMoved = true; suppressClick = true; }
    if(dragMoved){
      var dx = (lastPX - e.clientX) * 1.1;
      advanceWorld(dx);
      dragVel = (dx / Math.max(8, now - lastPT)) * 1000;
      lastPX = e.clientX; lastPT = now;
    }
  });
  function endDrag(e){
    if(!dragging) return;
    dragging = false;
    try{ horizon.releasePointerCapture(e.pointerId); }catch(_){}
    if(dragMoved){
      if(performance.now() - lastPT < 90) vel = Math.max(-360, Math.min(360, dragVel));
      ensureLoop(); setTimeout(function(){ suppressClick = false; }, 0);
    }
  }
  horizon.addEventListener("pointerup", endDrag);
  horizon.addEventListener("pointercancel", endDrag);
  horizon.addEventListener("click", function(e){
    if(suppressClick){ suppressClick = false; return; }
    var pt = svgCoords(e); if(!pt || !pack){ hop(); return; }
    if(pt.sy >= 242){
      if(pack.id === "moon" || pack.id === "thar"){
        spawnLandPuff(pt.sx, Math.min(266, Math.max(246, pt.sy)));
        if(window.SiteSound && window.SiteSound.playLand) window.SiteSound.playLand(120, pack.biomeSound);
      }else{
        spawnRipple(pt.sx, Math.min(273, Math.max(248, pt.sy)));
      }
      factEl.textContent = pack.waterFact;
    }else if(e.target && e.target.id === "meteor-hit"){
      cueEl.textContent = "perseid bolide · lunar sky";
      factEl.textContent = "Micrometeorite streak flashing unfiltered through lunar vacuum.";
      if(window.SiteSound && window.SiteSound.playMilestone) window.SiteSound.playMilestone("moon");
    }else if(pt.sx >= 195 && pt.sx <= 275 && pt.sy <= 135){
      setSky(skyIdx + 1);
      cueEl.textContent = pack.skyCue + " (" + SKIES[skyIdx] + ")";
      factEl.textContent = pack.skyCue + " — switched sky to " + SKIES[skyIdx] + ".";
    }else{
      var m = Math.abs(pt.sx - BASE_X) > 26 ? monumentAt(pt.sx + worldX) : null;
      if(m){ cueEl.textContent = m.name; factEl.textContent = m.fact; if(window.SiteSound) window.SiteSound.playSpokeTick(); }
      else hop();
    }
  });

  function syncInputDir(){
    var kd = (rightDown ? 1 : 0) - (leftDown ? 1 : 0);
    inputDir = kd !== 0 ? kd : btnDir;
    if(inputDir !== 0){ setAuto(false); ensureLoop(); }
  }
  function bindBtn(el, dir){
    el.addEventListener("pointerdown", function(e){
      e.stopPropagation(); e.preventDefault();
      btnDir = dir; el.classList.add("active");
      if(el.setPointerCapture){ try{ el.setPointerCapture(e.pointerId); }catch(_){} }
      syncInputDir();
    });
    function stop(e){
      e.stopPropagation();
      if(e.type === "pointerleave" && el.hasPointerCapture && e.pointerId !== undefined && el.hasPointerCapture(e.pointerId)) return;
      if(el.releasePointerCapture && e.pointerId !== undefined){ try{ el.releasePointerCapture(e.pointerId); }catch(_){} }
      if(btnDir === dir) btnDir = 0;
      el.classList.remove("active");
      syncInputDir();
    }
    el.addEventListener("pointerup", stop); el.addEventListener("pointercancel", stop); el.addEventListener("lostpointercapture", stop); el.addEventListener("pointerleave", stop);
  }
  bindBtn(document.getElementById("ride-prev"), -1);
  bindBtn(document.getElementById("ride-next"), 1);
  var hopBtn = document.getElementById("hop-btn");
  if(hopBtn){
    hopBtn.addEventListener("pointerdown", function(e){ e.stopPropagation(); });
    hopBtn.addEventListener("click", function(e){ e.stopPropagation(); hop(); });
  }

  document.addEventListener("click", function(e){
    if(e.detail > 0 && e.target && e.target.closest){
      var el = e.target.closest("button, a[href]");
      if(el) el.blur();
    }
  }, true);

  document.addEventListener("keydown", function(e){
    if(e.metaKey || e.ctrlKey || e.altKey) return;
    if(document.querySelector(".cmd-backdrop.is-open")) return;
    if(e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.tagName === "SELECT" || e.target.isContentEditable)) return;
    shiftDown = !!e.shiftKey;
    if(e.key === "ArrowRight"){ e.preventDefault(); rightDown = true; syncInputDir(); }
    else if(e.key === "ArrowLeft"){ e.preventDefault(); leftDown = true; syncInputDir(); }
    else if(e.code === "Space" || e.key === " "){
      var focusedCtrl = e.target && e.target.closest ? e.target.closest("button, a[href], [role='button']") : null;
      if(!focusedCtrl){
        e.preventDefault();
        if(!e.repeat) hop();
      }
    }
    else if(e.key === "a" || e.key === "A"){ setAuto(!autoCruise); }
    else if(e.key === "p" || e.key === "P"){ exportPostcard(); }
    else if(e.key === "t" || e.key === "T"){ setSky(skyIdx + 1); }
    else if(e.key >= "1" && e.key <= "8"){
      var id = WORLD_IDS[parseInt(e.key, 10) - 1];
      if(id) loadWorld(id);
    }
  });
  document.addEventListener("keyup", function(e){
    shiftDown = !!e.shiftKey;
    if(e.key === "ArrowRight"){ rightDown = false; syncInputDir(); }
    else if(e.key === "ArrowLeft"){ leftDown = false; syncInputDir(); }
  });

  function loadWorld(id){
    if(WORLD_IDS.indexOf(id) < 0) return;
    pills.forEach(function(p){
      var on = p.getAttribute("data-world-btn") === id;
      p.classList.toggle("is-active", on);
      p.setAttribute("aria-pressed", on ? "true" : "false");
    });
    try{ localStorage.setItem("world", id); }catch(_){}
    if(location.hash !== "#" + id){
      try{ history.replaceState(null, "", "#" + id); }catch(_){}
    }
    if(cache.has(id)){ resetWorldTrack(cache.get(id)); return; }
    fetch("worlds/" + id + ".json").then(function(r){
      if(!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function(data){
      cache.set(id, data);
      resetWorldTrack(data);
    }).catch(function(){
      factEl.textContent = "Could not load landscape pack.";
    });
  }
  window.WorldsApp = { loadWorld: loadWorld, getWorld: function(){ return pack ? pack.id : null; } };
  window.addEventListener("hashchange", function(){
    var h = (location.hash || "").slice(1).toLowerCase();
    if(WORLD_IDS.indexOf(h) >= 0) loadWorld(h);
  });

  pills.forEach(function(p){ p.addEventListener("click", function(){ loadWorld(p.getAttribute("data-world-btn")); }); });

  var initHash = (location.hash || "").slice(1).toLowerCase();
  var savedWorld = "";
  try{ savedWorld = (localStorage.getItem("world") || "").toLowerCase(); }catch(_){}
  var initId = WORLD_IDS.indexOf(initHash) >= 0 ? initHash : (WORLD_IDS.indexOf(savedWorld) >= 0 ? savedWorld : "himalayas");
  setSky(0);
  loadWorld(initId);
})();
</script>
</body>
</html>
'''


def main():
    check_mode = "--check" in sys.argv[1:]
    worlds_dir = ROOT / "worlds"
    worlds_dir.mkdir(exist_ok=True)
    drifts = []

    for pack in WORLDS:
        p = worlds_dir / f"{pack['id']}.json"
        txt = json.dumps(pack, separators=(",", ":"), ensure_ascii=False)
        if check_mode:
            cur = p.read_text(encoding="utf-8") if p.exists() else None
            if cur != txt:
                drifts.append(str(p))
        else:
            p.write_text(txt, encoding="utf-8")

    html_out = ROOT / "worlds.html"
    if check_mode:
        cur_html = html_out.read_text(encoding="utf-8") if html_out.exists() else None
        if cur_html != HTML_TEMPLATE:
            drifts.append(str(html_out))
        if drifts:
            raise SystemExit("Drift detected in worlds artifacts: " + ", ".join(drifts))
        print(f"OK {html_out} + {len(WORLDS)} world packs")
    else:
        html_out.write_text(HTML_TEMPLATE, encoding="utf-8")
        print(f"Wrote {html_out} ({len(HTML_TEMPLATE)} bytes) + {len(WORLDS)} world packs")


if __name__ == "__main__":
    main()
