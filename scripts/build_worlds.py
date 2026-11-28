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


def ground_strip(w, road_y=222, water_y=240):
    p = [f'<path class="illus-red" stroke-width="1.2" d="{wobble_line(0, road_y, w, road_y, 26, 0.45)}"/>']
    n_arches = max(3, round(w / 32))
    step = w / n_arches
    for k in range(n_arches):
        ax = (k + 0.5) * step
        p.append(f'<path class="illus-amber" stroke-width="0.95" opacity="0.78" d="{wobble_arch(ax, water_y, min(11.0, step * 0.35), 8, 0.3)}"/>')
    return "\n".join(p)


def build_delhi_pack():
    Y = 222
    segments = {}
    # Reuse crisp iconic subsets of Delhi landmarks
    # 1. India Gate (360)
    ig_cx, ig_w = 180, 360
    ig = [ground_strip(ig_w),
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(ig_cx - 46, Y), (ig_cx - 46, 138), (ig_cx + 46, 138), (ig_cx + 46, Y)], False, 10, 0.5)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_poly([(ig_cx - 50, 138), (ig_cx - 50, 126), (ig_cx + 50, 126), (ig_cx + 50, 138)], True, 10, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_poly([(ig_cx - 38, 126), (ig_cx - 38, 118), (ig_cx + 38, 118), (ig_cx + 38, 126)], False, 10, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_dome(ig_cx, 118, 22, 6, 0, 0.3)}"/>',
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_arch(ig_cx, Y, 19, 44, 0.45)}"/>',
          f'<path class="illus-amber" stroke-width="1" d="{wobble_arch(ig_cx, Y, 16, 42, 0.35)}"/>',
          draw_tree_deciduous(46, Y, 34, 14, "illus-sage"), draw_tree_deciduous(314, Y, 36, 15, "illus-gold")]
    segments["india_gate"] = {"w": ig_w, "a": 124, "b": 236, "name": "india gate", "fact": "India Gate (1931) — 42m sandstone memorial arch on Kartavya Path.", "svg": "\n".join(ig)}

    # 2. Qutub Minar (260)
    q_cx, q_w = 130, 260
    qm = [ground_strip(q_w)]
    tiers = [(222, 184, 15, 13.5), (184, 150, 13, 11), (150, 121, 10.5, 9), (121, 97, 8.5, 7.5), (97, 77, 7, 5.5)]
    for i, (yb, yt, rb, rt) in enumerate(tiers):
        qm.append(f'<path class="illus-red" stroke-width="1.35" d="{wobble_poly([(q_cx - rb, yb), (q_cx - rt, yt), (q_cx + rt, yt), (q_cx + rb, yb)], i > 0, 8, 0.4)}"/>')
        qm.append(f'<path class="illus-gold" stroke-width="1.15" d="{wobble_line(q_cx - rt - 2.5, yt, q_cx + rt + 2.5, yt, 6, 0.3)}"/>')
    qm.append(draw_tree_deciduous(34, Y, 32, 13, "illus-sage"))
    qm.append(draw_tree_deciduous(224, Y, 30, 12, "illus-gold"))
    segments["qutub"] = {"w": q_w, "a": 92, "b": 168, "name": "qutub minar", "fact": "Qutub Minar (1199) — 72.5m fluted sandstone & marble minaret, Mehrauli.", "svg": "\n".join(qm)}

    # 3. Lotus Temple (300)
    l_cx, l_w = 150, 300
    lt = [ground_strip(l_w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(l_cx - 60, Y), (l_cx - 46, 198), (l_cx - 26, 212)], True, 8, 0.45)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(l_cx + 60, Y), (l_cx + 46, 198), (l_cx + 26, 212)], True, 8, 0.45)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.5" d="{wobble_poly([(l_cx - 44, Y), (l_cx - 26, 174), (l_cx - 6, 206)], True, 8, 0.45)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.5" d="{wobble_poly([(l_cx + 44, Y), (l_cx + 26, 174), (l_cx + 6, 206)], True, 8, 0.45)}"/>',
          f'<path class="illus-red" fill="var(--paper)" stroke-width="1.6" d="{wobble_poly([(l_cx - 18, Y), (l_cx, 152), (l_cx + 18, Y)], True, 8, 0.4)}"/>',
          draw_tree_deciduous(34, Y, 28, 12, "illus-sage")]
    segments["lotus"] = {"w": l_w, "a": 84, "b": 216, "name": "lotus temple", "fact": "Lotus Temple (1986) — 27 free-standing marble petals, Kalkaji.", "svg": "\n".join(lt)}

    # 4. Humayun's Tomb (300)
    h_cx, h_w = 150, 300
    ht = [ground_strip(h_w),
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_poly([(h_cx - 64, Y), (h_cx - 64, 204), (h_cx + 64, 204), (h_cx + 64, Y)], False, 10, 0.45)}"/>',
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(h_cx - 52, 204), (h_cx - 52, 166), (h_cx + 52, 166), (h_cx + 52, 204)], False, 10, 0.45)}"/>',
          f'<path class="illus-red" stroke-width="1.4" d="{wobble_arch(h_cx, 204, 14, 18, 0.4)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.5" d="{wobble_dome(h_cx, 160, 27, 36, 7, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_line(h_cx, 117, h_cx, 106, 6, 0.3)}"/>',
          draw_tree_deciduous(28, Y, 30, 12, "illus-sage")]
    segments["humayun"] = {"w": h_w, "a": 78, "b": 222, "name": "humayun's tomb", "fact": "Humayun's Tomb (1570) — red sandstone charbagh tomb.", "svg": "\n".join(ht)}

    # 5. Red Fort (340)
    rf_cx, rf_w = 170, 340
    rf = [ground_strip(rf_w),
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(rf_cx - 72, Y), (rf_cx - 72, 174), (rf_cx + 72, 174), (rf_cx + 72, Y)], False, 10, 0.45)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_poly([(rf_cx - 26, 174), (rf_cx - 26, 134), (rf_cx + 26, 134), (rf_cx + 26, 174)], False, 8, 0.4)}"/>',
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_arch(rf_cx, Y, 14, 24, 0.35)}"/>',
          f'<path class="illus-gold" stroke-width="1.25" d="{wobble_dome(rf_cx - 14, 134, 9, 9, 2, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.25" d="{wobble_dome(rf_cx + 14, 134, 9, 9, 2, 0.3)}"/>',
          f'<path class="illus-red" stroke-width="1.2" d="{wobble_line(rf_cx, 134, rf_cx, 108, 6, 0.3)}"/>',
          f'<path class="illus-amber" stroke-width="1.3" d="{wobble_poly([(rf_cx, 108), (rf_cx + 16, 112), (rf_cx, 116)], True, 6, 0.3)}"/>']
    segments["red_fort"] = {"w": rf_w, "a": 88, "b": 252, "name": "red fort", "fact": "Red Fort (1648) — Lahori Gate & red sandstone ramparts of Shahjahanabad.", "svg": "\n".join(rf)}

    # 6. Signature Bridge (340)
    sb_cx, sb_w = 170, 340
    sb = [ground_strip(sb_w),
          f'<path class="illus-ink" stroke-width="2" d="{wobble_poly([(sb_cx + 38, Y), (sb_cx - 10, 146), (sb_cx - 28, 96)], False, 10, 0.5)}"/>',
          f'<path class="illus-gold" stroke-width="1.4" d="{wobble_poly([(sb_cx - 28, 96), (sb_cx - 32, 82), (sb_cx - 22, 84), (sb_cx - 20, 96)], True, 6, 0.3)}"/>']
    for sx in range(44, 160, 22):
        sb.append(f'<path class="illus-amber" stroke-width="0.9" opacity="0.72" d="{wobble_line(sb_cx - 22, 108, sb_cx - sx, Y, 10, 0.35)}"/>')
    for sx in range(60, 145, 22):
        sb.append(f'<path class="illus-amber" stroke-width="0.9" opacity="0.72" d="{wobble_line(sb_cx - 10, 140, sb_cx + sx, Y, 10, 0.35)}"/>')
    segments["signature_bridge"] = {"w": sb_w, "a": 50, "b": 290, "name": "signature bridge", "fact": "Signature Bridge (2018) — 154m asymmetric steel pylon across the Yamuna.", "svg": "\n".join(sb)}

    groves = {}
    groves["g0"] = {"w": 220, "name": "", "fact": "", "svg": ground_strip(220) + "\n" + draw_tree_deciduous(55, Y, 36, 15, "illus-sage") + "\n" + draw_tree_deciduous(115, Y, 44, 18, "illus-gold") + "\n" + draw_tree_deciduous(175, Y, 30, 13, "illus-amber")}
    groves["g1"] = {"w": 200, "name": "", "fact": "", "svg": ground_strip(200) + "\n" + draw_tree_deciduous(60, Y, 40, 16, "illus-gold") + "\n" + draw_tree_deciduous(140, Y, 34, 14, "illus-sage")}

    # Boats in water band y=250
    boats = [f'<g class="world-boat" transform="translate({bx} 250)"><path class="illus-water" fill="var(--paper)" stroke-width="1.2" d="{wobble_poly([(-14, 0), (14, 0), (9, 5), (-9, 5)], True, 6, 0.3)}"/><path class="illus-amber" stroke-width="1.15" d="{wobble_line(0, 0, 0, -18, 6, 0.25)}"/><path class="illus-gold" fill="var(--paper)" stroke-width="1.1" d="{wobble_poly([(0, -17), (10, -4), (0, -4)], True, 6, 0.3)}"/></g>' for bx in (170, 560, 1040)]

    return {
        "id": "delhi",
        "label": "New Delhi",
        "meta": "28.6139° N · 77.2090° E · 216m",
        "physics": "1.00g · tarmac",
        "gravity": 760,
        "jumpVel": -185,
        "cruise": 325,
        "drag": 4.2,
        "biomeSound": "delhi",
        "skyMode": "solar",
        "skyCue": "delhi sky · sun",
        "waterLabel": "yamuna river",
        "waterFact": "Wooden skiff drifting along the Yamuna embankment.",
        "cycle": ["india_gate", "g0", "qutub", "g1", "lotus", "g0", "humayun", "g1", "red_fort", "g0", "signature_bridge", "g1"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "boatXs": [170, 560, 1040],
        "vehicle": "bike",
    }


def build_himalayas_pack():
    Y = 222
    segments = {}

    # 1. Khardung La Prayer Flags & Chorten (340)
    w = 340
    kd = [ground_strip(w),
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
    kd.append(draw_pine(32, Y, 44, 13))
    kd.append(draw_pine(308, Y, 48, 14))
    segments["khardung"] = {"w": w, "a": 60, "b": 275, "name": "khardung pass", "fact": "Khardung La (5,359m) — stone chorten & fluttering prayer flags over Leh.", "svg": "\n".join(kd)}

    # 2. Thiksey Monastery (360)
    w, cx = 360, 180
    th = [ground_strip(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.3" d="{wobble_poly([(cx - 88, Y), (cx - 72, 182), (cx + 76, 182), (cx + 88, Y)], False, 10, 0.5)}"/>',
          f'<path class="illus-ink" stroke-width="1.35" d="{wobble_poly([(cx - 60, 182), (cx - 56, 152), (cx + 56, 152), (cx + 60, 182)], False, 10, 0.45)}"/>',
          f'<path class="illus-red" stroke-width="1.4" d="{wobble_poly([(cx - 38, 152), (cx - 35, 126), (cx + 35, 126), (cx + 38, 152)], False, 8, 0.4)}"/>',
          f'<path class="illus-gold" stroke-width="1.45" d="{wobble_poly([(cx - 42, 126), (cx - 24, 114), (cx + 24, 114), (cx + 42, 126)], True, 8, 0.35)}"/>',
          f'<path class="illus-gold" stroke-width="1.2" d="{wobble_line(cx, 114, cx, 102, 5, 0.25)}"/>']
    for wx in range(cx - 44, cx + 48, 16):
        th.append(f'<path class="illus-red" stroke-width="0.9" d="{wobble_poly([(wx - 3, 166), (wx + 3, 166), (wx + 3, 174), (wx - 3, 174)], True, 5, 0.25)}"/>')
    segments["thiksey"] = {"w": w, "a": 85, "b": 275, "name": "thiksey gompa", "fact": "Thiksey Monastery (1430) — twelve-storey Ladakhi hillside complex.", "svg": "\n".join(th)}

    # 3. Stok Kangri Massif (380)
    w, cx = 380, 190
    sk = [ground_strip(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 140, Y), (cx - 72, 128), (cx - 34, 156), (cx + 12, 86), (cx + 68, 148), (cx + 112, 126), (cx + 148, Y)], False, 12, 0.7)}"/>',
          f'<path class="illus-water" stroke-width="1.15" d="{wobble_poly([(cx - 12, 116), (cx + 12, 86), (cx + 34, 114), (cx + 18, 110), (cx + 4, 122), (cx - 4, 112)], False, 7, 0.5)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.7" d="{wobble_line(cx + 12, 86, cx - 22, 200, 12, 0.6)}"/>',
          draw_pine(28, Y, 38, 11), draw_pine(352, Y, 42, 12)]
    segments["stok_kangri"] = {"w": w, "a": 70, "b": 310, "name": "stok kangri", "fact": "Stok Kangri (6,153m) — glaciated summit overlooking the Indus valley.", "svg": "\n".join(sk)}

    # 4. Shanti Stupa (280)
    w, cx = 280, 140
    st = [ground_strip(w),
          f'<path class="illus-ink" stroke-width="1.35" d="{wobble_poly([(cx - 58, Y), (cx - 58, 194), (cx + 58, 194), (cx + 58, Y)], False, 9, 0.4)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.5" d="{wobble_dome(cx, 194, 34, 42, 0, 0.45)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_poly([(cx - 10, 152), (cx - 10, 140), (cx + 10, 140), (cx + 10, 152)], True, 6, 0.3)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_line(cx, 140, cx, 114, 6, 0.25)}"/>',
          draw_pine(36, Y, 42, 12), draw_pine(244, Y, 40, 12)]
    segments["shanti_stupa"] = {"w": w, "a": 80, "b": 200, "name": "shanti stupa", "fact": "Shanti Stupa — white peace dome on Chanspa hilltop above Leh.", "svg": "\n".join(st)}

    # 5. Pangong Wooden Pier (300)
    w, cx = 300, 150
    pp = [ground_strip(w),
          f'<path class="illus-trunk" stroke-width="1.4" d="{wobble_line(cx - 80, 194, cx + 80, 194, 12, 0.4)}"/>',
          f'<path class="illus-trunk" stroke-width="1.4" d="{wobble_line(cx - 80, 186, cx + 80, 186, 12, 0.4)}"/>']
    for px in range(cx - 70, cx + 76, 28):
        pp.append(f'<path class="illus-trunk" stroke-width="1.4" d="{wobble_line(px, Y, px, 182, 8, 0.3)}"/>')
    pp.append(draw_pine(38, Y, 46, 13))
    segments["pangong_pier"] = {"w": w, "a": 70, "b": 230, "name": "pangong shore", "fact": "Pangong Tso (4,225m) — high-altitude brackish lake spanning Ladakh.", "svg": "\n".join(pp)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_strip(220) + "\n" + draw_pine(50, Y, 48, 14) + "\n" + draw_pine(112, Y, 58, 16, "illus-gold") + "\n" + draw_pine(172, Y, 42, 12)},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_strip(200) + "\n" + draw_pine(58, Y, 52, 15) + "\n" + draw_pine(142, Y, 40, 12)},
    }
    boats = [f'<g class="world-boat" transform="translate({bx} 250)"><path class="illus-water" fill="var(--paper)" stroke-width="1.2" d="{wobble_poly([(-12, 0), (12, 0), (8, 4), (-8, 4)], True, 6, 0.25)}"/><path class="illus-red" stroke-width="1.1" d="{wobble_line(0, 0, 0, -11, 5, 0.2)}"/></g>' for bx in (240, 760)]

    return {
        "id": "himalayas",
        "label": "Himalayas",
        "meta": "34.1526° N · 77.5771° E · 4,250m",
        "physics": "1.00g · alpine pass",
        "gravity": 760,
        "jumpVel": -185,
        "cruise": 300,
        "drag": 4.2,
        "biomeSound": "himalayas",
        "skyMode": "solar",
        "skyCue": "ladakh sky · sun",
        "waterLabel": "pangong meltwater",
        "waterFact": "Glacial stream fed by snowmelt off Stok Kangri.",
        "cycle": ["khardung", "g0", "thiksey", "g1", "stok_kangri", "g0", "shanti_stupa", "g1", "pangong_pier", "g0"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "boatXs": [240, 760],
        "vehicle": "bike",
    }


def build_coast_pack():
    Y = 222
    segments = {}

    # 1. Aguada Lighthouse (300)
    w, cx = 300, 150
    lh = [ground_strip(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 16, Y), (cx - 11, 114), (cx + 11, 114), (cx + 16, Y)], True, 10, 0.4)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_line(cx - 14, 178, cx + 14, 178, 6, 0.3)}"/>',
          f'<path class="illus-red" stroke-width="1.3" d="{wobble_line(cx - 12, 146, cx + 12, 146, 6, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.35" d="{wobble_poly([(cx - 16, 114), (cx + 16, 114), (cx + 14, 106), (cx - 14, 106)], True, 6, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.35" d="{wobble_dome(cx, 106, 11, 10, 2, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="0.9" opacity="0.5" stroke-dasharray="4 3" d="M{cx + 14} 108 L{cx + 105} 86 M{cx + 14} 111 L{cx + 105} 122"/>',
          draw_palm(42, Y, 54, -9), draw_palm(258, Y, 48, 8)]
    segments["lighthouse"] = {"w": w, "a": 108, "b": 192, "name": "aguada lighthouse", "fact": "Aguada Beacon — red-and-white coastal tower over the Mandovi estuary.", "svg": "\n".join(lh)}

    # 2. Sindhudurg Sea Bastion (340)
    w, cx = 340, 170
    sf = [ground_strip(w),
          f'<path class="illus-red" stroke-width="1.45" d="{wobble_poly([(cx - 86, Y), (cx - 86, 176), (cx + 86, 176), (cx + 86, Y)], False, 10, 0.5)}"/>',
          f'<path class="illus-red" stroke-width="1.35" d="{wobble_poly([(cx - 94, Y), (cx - 94, 168), (cx - 68, 168), (cx - 68, Y)], False, 8, 0.4)}"/>',
          f'<path class="illus-red" stroke-width="1.35" d="{wobble_poly([(cx + 68, Y), (cx + 68, 168), (cx + 94, 168), (cx + 94, Y)], False, 8, 0.4)}"/>']
    for bx in range(cx - 62, cx + 64, 18):
        sf.append(f'<path class="illus-red" stroke-width="1.2" d="{wobble_poly([(bx - 5, 176), (bx - 5, 169), (bx + 5, 169), (bx + 5, 176)], False, 5, 0.25)}"/>')
    sf.append(f'<path class="illus-amber" stroke-width="1.2" d="{wobble_line(cx, 176, cx, 146, 6, 0.25)}"/>')
    sf.append(f'<path class="illus-gold" stroke-width="1.2" d="{wobble_poly([(cx, 146), (cx + 15, 151), (cx, 156)], True, 5, 0.25)}"/>')
    segments["sea_fort"] = {"w": w, "a": 76, "b": 264, "name": "sindhudurg fort", "fact": "Sindhudurg (1664) — laterite island ramparts anchored into Arabian Sea basalt.", "svg": "\n".join(sf)}

    # 3. Harbour Pier & Boathouse (320)
    w, cx = 320, 160
    hp = [ground_strip(w),
          f'<path class="illus-trunk" stroke-width="1.4" d="{wobble_poly([(cx - 68, Y), (cx - 68, 184), (cx - 18, 164), (cx + 32, 184), (cx + 32, Y)], False, 8, 0.4)}"/>',
          f'<path class="illus-amber" stroke-width="1.2" d="{wobble_line(cx - 74, 186, cx + 38, 186, 8, 0.35)}"/>',
          f'<path class="illus-water" stroke-width="1.3" d="{wobble_line(cx + 32, 198, cx + 96, 198, 10, 0.35)}"/>',
          f'<path class="illus-ink" stroke-width="1.2" d="{wobble_line(cx + 82, Y, cx + 82, 152, 8, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.15" d="{wobble_line(cx + 82, 154, cx + 110, 164, 6, 0.3)}"/>',
          draw_palm(34, Y, 50, -7)]
    segments["jetty"] = {"w": w, "a": 78, "b": 260, "name": "konkan jetty", "fact": "Tidal fishing jetty — morning dhow moorings and tiled boathouse.", "svg": "\n".join(hp)}

    # 4. Headland Viaduct (320)
    w, cx = 320, 160
    hv = [ground_strip(w),
          f'<path class="illus-amber" stroke-width="1.4" d="{wobble_line(cx - 110, 174, cx + 110, 174, 14, 0.4)}"/>']
    for ax in range(cx - 88, cx + 96, 44):
        hv.append(f'<path class="illus-red" stroke-width="1.35" d="{wobble_arch(ax, Y, 16, 32, 0.4)}"/>')
    hv.append(draw_palm(286, Y, 56, 10))
    segments["viaduct"] = {"w": w, "a": 50, "b": 270, "name": "coastal viaduct", "fact": "Konkan sea viaduct — red stone arches bridging a monsoon creek.", "svg": "\n".join(hv)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_strip(220) + "\n" + draw_palm(55, Y, 58, -11) + "\n" + draw_palm(122, Y, 66, 9, "illus-gold") + "\n" + draw_palm(178, Y, 48, 13)},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_strip(200) + "\n" + draw_palm(64, Y, 56, -8) + "\n" + draw_palm(144, Y, 60, 11)},
    }
    boats = [f'<g class="world-boat" transform="translate({bx} 248)"><path class="illus-water" fill="var(--paper)" stroke-width="1.3" d="{wobble_poly([(-18, 0), (18, 0), (12, 6), (-12, 6)], True, 6, 0.3)}"/><path class="illus-amber" stroke-width="1.2" d="{wobble_line(-2, 0, -2, -22, 6, 0.25)}"/><path class="illus-gold" fill="var(--paper)" stroke-width="1.15" d="{wobble_poly([(-2, -21), (13, -5), (-2, -5)], True, 6, 0.3)}"/></g>' for bx in (190, 620, 1090)]

    return {
        "id": "coast",
        "label": "Coast",
        "meta": "15.9129° N · 73.6660° E · 0m",
        "physics": "1.00g · sea breeze",
        "gravity": 760,
        "jumpVel": -185,
        "cruise": 325,
        "drag": 4.2,
        "biomeSound": "coast",
        "skyMode": "solar",
        "skyCue": "arabian sea · horizon",
        "waterLabel": "arabian sea",
        "waterFact": "Konkan outrigger trawler gliding past the breakwater.",
        "cycle": ["lighthouse", "g0", "sea_fort", "g1", "jetty", "g0", "viaduct", "g1"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "boatXs": [190, 620, 1090],
        "vehicle": "bike",
    }


def build_nyc_pack():
    Y = 222
    segments = {}

    # 1. Brooklyn Bridge (380)
    w, cx = 380, 190
    bb = [ground_strip(w),
          f'<path class="illus-amber" stroke-width="1.3" d="{wobble_line(cx - 140, 186, cx + 140, 186, 16, 0.4)}"/>']
    for tx in (cx - 72, cx + 72):
        bb.append(f'<path class="illus-red" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(tx - 16, Y), (tx - 14, 128), (tx + 14, 128), (tx + 16, Y)], True, 10, 0.4)}"/>')
        bb.append(f'<path class="illus-gold" stroke-width="1.15" d="{wobble_arch(tx - 6, 180, 4.5, 22, 0.25)}"/>')
        bb.append(f'<path class="illus-gold" stroke-width="1.15" d="{wobble_arch(tx + 6, 180, 4.5, 22, 0.25)}"/>')
        for sx in (-54, -36, -18, 18, 36, 54):
            bb.append(f'<path class="illus-ink" stroke-width="0.85" opacity="0.68" d="{wobble_line(tx, 132, tx + sx, 186, 10, 0.3)}"/>')
    segments["brooklyn_bridge"] = {"w": w, "a": 60, "b": 320, "name": "brooklyn bridge", "fact": "Brooklyn Bridge (1883) — limestone gothic arches & diagonal steel stays.", "svg": "\n".join(bb)}

    # 2. Empire State (280)
    w, cx = 280, 140
    es = [ground_strip(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(cx - 34, Y), (cx - 34, 186), (cx - 24, 186), (cx - 24, 146), (cx - 16, 146), (cx - 16, 114), (cx - 8, 114), (cx - 8, 96), (cx + 8, 96), (cx + 8, 114), (cx + 16, 114), (cx + 16, 146), (cx + 24, 146), (cx + 24, 186), (cx + 34, 186), (cx + 34, Y)], False, 8, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.4" d="{wobble_line(cx, 96, cx, 72, 6, 0.25)}"/>',
          f'<path class="illus-gold" stroke-width="1" d="{wobble_line(cx - 10, 146, cx - 10, 186, 6, 0.25)}"/>',
          f'<path class="illus-gold" stroke-width="1" d="{wobble_line(cx + 10, 146, cx + 10, 186, 6, 0.25)}"/>',
          draw_tree_deciduous(38, Y, 30, 12, "illus-sage"), draw_tree_deciduous(242, Y, 32, 13, "illus-gold")]
    segments["empire_state"] = {"w": w, "a": 92, "b": 188, "name": "empire state", "fact": "Empire State (1931) — limestone Art Deco setbacks in Midtown.", "svg": "\n".join(es)}

    # 3. Chrysler & Midtown Block (280)
    w, cx = 280, 140
    ch = [ground_strip(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(cx - 24, Y), (cx - 24, 132), (cx + 24, 132), (cx + 24, Y)], False, 9, 0.4)}"/>',
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.35" d="{wobble_dome(cx, 132, 22, 28, 14, 0.35)}"/>',
          f'<path class="illus-red" stroke-width="1.35" d="{wobble_line(cx, 90, cx, 72, 5, 0.2)}"/>',
          f'<path class="illus-amber" stroke-width="1.2" d="{wobble_poly([(cx - 64, Y), (cx - 64, 172), (cx - 32, 172), (cx - 32, Y)], False, 8, 0.35)}"/>',
          f'<path class="illus-trunk" stroke-width="1.1" d="{wobble_poly([(cx - 52, 172), (cx - 52, 158), (cx - 42, 158), (cx - 42, 172)], True, 5, 0.2)}"/>']
    segments["chrysler"] = {"w": w, "a": 80, "b": 200, "name": "chrysler spire", "fact": "Chrysler Building (1930) — sunburst steel crown beside rooftop water tanks.", "svg": "\n".join(ch)}

    # 4. Brownstones & Water Towers (300)
    w, cx = 300, 150
    br = [ground_strip(w)]
    for bx, bh, cls in [(cx - 72, 48, "illus-red"), (cx - 24, 54, "illus-amber"), (cx + 24, 46, "illus-red"), (cx + 68, 52, "illus-trunk")]:
        br.append(f'<path class="{cls}" stroke-width="1.35" d="{wobble_poly([(bx - 20, Y), (bx - 20, Y - bh), (bx + 20, Y - bh), (bx + 20, Y)], False, 8, 0.35)}"/>')
        br.append(f'<path class="illus-gold" stroke-width="1" d="{wobble_line(bx - 22, Y - bh, bx + 22, Y - bh, 6, 0.25)}"/>')
    br.append(f'<path class="illus-trunk" stroke-width="1.15" d="{wobble_poly([(cx - 30, Y - 54), (cx - 26, Y - 70), (cx - 16, Y - 70), (cx - 12, Y - 54)], False, 5, 0.25)}"/>')
    br.append(f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.2" d="{wobble_poly([(cx - 28, Y - 66), (cx - 28, Y - 78), (cx - 21, Y - 83), (cx - 14, Y - 78), (cx - 14, Y - 66)], True, 5, 0.25)}"/>')
    segments["brownstones"] = {"w": w, "a": 56, "b": 244, "name": "west village", "fact": "Cedar rooftop water towers above brick stoops in Lower Manhattan.", "svg": "\n".join(br)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_strip(220) + "\n" + draw_tree_deciduous(54, Y, 38, 15, "illus-sage") + "\n" + draw_tree_deciduous(115, Y, 44, 17, "illus-gold") + "\n" + draw_tree_deciduous(172, Y, 32, 13, "illus-amber")},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_strip(200) + "\n" + draw_tree_deciduous(60, Y, 40, 16, "illus-gold") + "\n" + draw_tree_deciduous(142, Y, 34, 14, "illus-sage")},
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
        "skyCue": "hudson sky · dusk",
        "waterLabel": "east river",
        "waterFact": "Harbor tug churning wake under the East River spans.",
        "cycle": ["brooklyn_bridge", "g0", "empire_state", "g1", "chrysler", "g0", "brownstones", "g1"],
        "segments": {**segments, **groves},
        "boats": "".join(boats),
        "boatXs": [200, 680],
        "vehicle": "bike",
    }


def build_moon_pack():
    Y = 222
    segments = {}

    # 1. Tranquility Lander (320)
    w, cx = 320, 160
    lm = [ground_strip(w),
          f'<path class="illus-gold" fill="var(--paper)" stroke-width="1.45" d="{wobble_poly([(cx - 24, 198), (cx - 18, 174), (cx + 18, 174), (cx + 24, 198)], True, 8, 0.35)}"/>',
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(cx - 18, 174), (cx - 20, 148), (cx - 6, 138), (cx + 14, 138), (cx + 20, 152), (cx + 18, 174)], True, 7, 0.35)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_line(cx - 20, 192, cx - 38, Y, 7, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_line(cx + 20, 192, cx + 38, Y, 7, 0.3)}"/>',
          f'<path class="illus-gold" stroke-width="1.3" d="{wobble_line(cx, 198, cx, Y, 6, 0.25)}"/>',
          f'<path class="illus-red" stroke-width="1.25" d="{wobble_line(cx, 138, cx, 118, 6, 0.2)}"/>',
          f'<path class="illus-water" stroke-width="1.2" d="{wobble_dome(cx - 6, 128, 9, 5, 0, 0.25)}"/>',
          draw_rock_craters(44, Y, 24, 14), draw_rock_craters(276, Y, 28, 16)]
    segments["lander"] = {"w": w, "a": 100, "b": 220, "name": "tranquility base", "fact": "Tranquility Base (0.67° N, 23.47° E) — gold-foil descent stage on basalt regolith.", "svg": "\n".join(lm)}

    # 2. Lunar Observatory Array (340)
    w, cx = 340, 170
    oa = [ground_strip(w)]
    for dx, h in [(cx - 56, 36), (cx + 4, 48), (cx + 66, 34)]:
        oa.append(f'<path class="illus-ink" stroke-width="1.3" d="{wobble_poly([(dx - 8, Y), (dx, Y - h), (dx + 8, Y)], False, 8, 0.3)}"/>')
        oa.append(f'<path class="illus-water" fill="var(--paper)" stroke-width="1.35" d="{wobble_poly([(dx - 22, Y - h - 10), (dx, Y - h + 2), (dx + 20, Y - h - 18)], False, 7, 0.35)}"/>')
        oa.append(f'<path class="illus-gold" stroke-width="1" d="{wobble_line(dx, Y - h, dx - 2, Y - h - 20, 6, 0.25)}"/>')
    segments["observatory"] = {"w": w, "a": 80, "b": 260, "name": "farside array", "fact": "Regolith radio interferometer — shielded from terrestrial RF chatter.", "svg": "\n".join(oa)}

    # 3. Geodesic Outpost & Solar Wings (340)
    w, cx = 340, 170
    go = [ground_strip(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.45" d="{wobble_dome(cx, Y, 44, 42, 0, 0.45)}"/>',
          f'<path class="illus-amber" stroke-width="0.95" opacity="0.65" d="{wobble_dome(cx, Y, 24, 41, 0, 0.3)}"/>',
          f'<path class="illus-amber" stroke-width="0.95" opacity="0.65" d="{wobble_line(cx - 38, 202, cx + 38, 202, 10, 0.3)}"/>',
          f'<path class="illus-water" stroke-width="1.3" d="{wobble_poly([(cx - 102, 188), (cx - 54, 178), (cx - 54, 198), (cx - 102, 208)], True, 8, 0.35)}"/>',
          f'<path class="illus-trunk" stroke-width="1.2" d="{wobble_line(cx - 78, Y, cx - 78, 194, 6, 0.2)}"/>',
          f'<path class="illus-red" stroke-width="1.2" d="{wobble_line(cx, 180, cx, 152, 6, 0.25)}"/>']
    segments["outpost"] = {"w": w, "a": 62, "b": 240, "name": "lava tube dome", "fact": "Mare Tranquillitatis habitat dome with dual-axis solar arrays.", "svg": "\n".join(go)}

    # 4. Crater Rim & Massif (340)
    w, cx = 340, 170
    cr = [ground_strip(w),
          f'<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="{wobble_poly([(cx - 120, Y), (cx - 64, 156), (cx - 22, 194), (cx + 12, 172), (cx + 42, 196), (cx + 82, 148), (cx + 130, Y)], False, 11, 0.65)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.65" d="{wobble_line(cx - 64, 156, cx - 42, Y, 10, 0.4)}"/>',
          f'<path class="illus-amber" stroke-width="1" opacity="0.65" d="{wobble_line(cx + 82, 148, cx + 64, Y, 10, 0.4)}"/>']
    segments["crater_rim"] = {"w": w, "a": 50, "b": 290, "name": "tycho rim", "fact": "Terraced highland crater rim casting sharp vacuum-edge shadows.", "svg": "\n".join(cr)}

    groves = {
        "g0": {"w": 220, "name": "", "fact": "", "svg": ground_strip(220) + "\n" + draw_rock_craters(56, Y, 28, 16) + "\n" + draw_rock_craters(152, Y, 34, 22)},
        "g1": {"w": 200, "name": "", "fact": "", "svg": ground_strip(200) + "\n" + draw_rock_craters(96, Y, 40, 19)},
    }

    return {
        "id": "moon",
        "label": "Moon",
        "meta": "0.6740° N · 23.4730° E · Mare Tranquillitatis",
        "physics": "0.165g · low-gravity hop",
        "gravity": 165,
        "jumpVel": -162,
        "cruise": 270,
        "drag": 1.6,
        "biomeSound": "moon",
        "skyMode": "lunar",
        "skyCue": "earthrise · 384,400 km",
        "waterLabel": "lunar regolith",
        "waterFact": "Dust plume settling slowly in 1/6th Earth gravity.",
        "cycle": ["lander", "g0", "observatory", "g1", "outpost", "g0", "crater_rim", "g1"],
        "segments": {**segments, **groves},
        "boats": "",
        "boatXs": [],
        "vehicle": "rover",
    }


WORLDS = [
    build_delhi_pack(),
    build_himalayas_pack(),
    build_coast_pack(),
    build_nyc_pack(),
    build_moon_pack(),
]


HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Infinite horizons — Ankit Sinha</title>
<meta name="description" content="Procedural infinite horizons with biome physics and Web Audio synthesis — New Delhi, Himalayas, Konkan Coast, NYC, and the Moon.">
<meta name="author" content="Ankit Sinha">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0d0d0c" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="https://anki.site/worlds.html">
<meta property="og:type" content="website">
<meta property="og:title" content="Infinite horizons — Ankit Sinha">
<meta property="og:description" content="Procedural infinite horizons with biome physics and Web Audio soundscapes.">
<meta property="og:url" content="https://anki.site/worlds.html">
<meta property="og:site_name" content="Ankit Sinha">
<meta property="og:image" content="https://anki.site/og-card.png">
<link rel="alternate" type="application/rss+xml" title="Ankit Sinha — Notes" href="https://anki.site/rss.xml">
<link rel="icon" href="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2064%2064'%3E%3Crect%20width='64'%20height='64'%20rx='10'%20fill='%23c84b31'/%3E%3Ctext%20x='32'%20y='42'%20text-anchor='middle'%20font-family='Georgia,serif'%20font-size='26'%20fill='white'%3EA%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/base.css?v=4">
<script>
(function(){try{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t);var s=localStorage.getItem("season");if(s==="spring"||s==="summer"||s==="monsoon"||s==="autumn")document.documentElement.setAttribute("data-season",s);}catch(e){}})();
</script>
<script src="assets/theme.js?v=4" defer></script>
<script src="assets/sound.js?v=2" defer></script>
<style>
  :root{
    --illus-red:#c84b31;--illus-gold:#b6802c;--illus-amber:#c97c2f;
    --illus-sage:#4e7c44;--illus-trunk:#7d6654;--illus-water:#537ea8;--illus-ink:#191918;
    --sun-opacity:0.85;
  }
  @media (prefers-color-scheme:dark){
    :root:not([data-theme="light"]){
      --illus-red:#e06b50;--illus-gold:#ecc054;--illus-amber:#ea8861;
      --illus-sage:#7eb56b;--illus-trunk:#9c7a62;--illus-water:#70a8df;--illus-ink:#ece9e1;
    }
  }
  :root[data-theme="dark"]{
    --illus-red:#e06b50;--illus-gold:#ecc054;--illus-amber:#ea8861;
    --illus-sage:#7eb56b;--illus-trunk:#9c7a62;--illus-water:#70a8df;--illus-ink:#ece9e1;
  }
  :root[data-world="moon"]{
    --bg:#0b0c10;--paper:#0b0c10;--bg-soft:#12141b;--surface:#181b24;--surface-hover:#202430;
    --text:#e6e8ef;--muted:#b2b6c6;--dim:#84899b;--line:rgba(230,232,239,0.14);--line-strong:rgba(230,232,239,0.28);--rule:rgba(230,232,239,0.24);
    --pill-bg:rgba(230,232,239,0.06);--pill-border:rgba(230,232,239,0.2);--toggle-hover:rgba(230,232,239,0.1);
    --accent:#e5a95e;--illus-red:#e5a95e;--illus-gold:#dcd4b8;--illus-amber:#9aa5c4;
    --illus-sage:#8796b2;--illus-trunk:#7e869c;--illus-water:#7aa5e8;--illus-ink:#e6e8ef;
    --sky-glow:rgba(122,165,232,0.11);--horizon-glow:rgba(230,232,239,0.05);
  }
  :root[data-world="himalayas"]:not([data-theme="dark"]){
    --accent:#3b6f9c;--illus-water:#4b89c2;--illus-red:#c84b31;--illus-sage:#3f6e59;
    --sky-glow:rgba(75,137,194,0.12);
  }
  :root[data-world="coast"]:not([data-theme="dark"]){
    --accent:#2b7a78;--illus-water:#2b82a8;--illus-sage:#3e7c4f;
    --sky-glow:rgba(43,130,168,0.11);
  }
  body{min-height:100svh;display:flex;flex-direction:column;position:relative;}
  .page-shell{
    position:relative;z-index:1;width:100%;max-width:44rem;
    margin:0 auto;padding:24px 24px 10px;
    display:flex;flex-direction:column;gap:14px;flex:1;justify-content:center;
  }
  .topbar{
    display:flex;justify-content:space-between;align-items:center;gap:12px;
  }
  .back{
    color:var(--dim);font-family:var(--mono);font-size:11.5px;letter-spacing:.01em;
    text-decoration-line:underline;text-decoration-color:transparent;text-underline-offset:.25em;
    transition:color .16s ease,text-decoration-color .16s ease;
  }
  .back:hover{color:var(--text);text-decoration-color:var(--rule);}
  .top-actions{display:flex;align-items:center;gap:6px;}
  .sound-toggle{
    height:32px;padding:0 10px;display:inline-flex;align-items:center;gap:6px;
    border:1px solid var(--pill-border);border-radius:999px;background:var(--pill-bg);
    color:var(--muted);font-family:var(--mono);font-size:11px;line-height:1;cursor:pointer;
    transition:color .16s ease,border-color .16s ease,background-color .16s ease;
  }
  .theme-toggle{
    width:34px;height:34px;display:grid;place-items:center;
    border:1px solid transparent;border-radius:999px;background:transparent;
    color:var(--dim);cursor:pointer;padding:0;
    transition:color .16s ease,border-color .16s ease,background-color .16s ease;
  }
  .sound-toggle:hover,.theme-toggle:hover{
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

  .intro-block{padding:4px 0;}
  .eyebrow{
    display:inline-flex;align-items:center;gap:8px;
    color:var(--accent);font-family:var(--mono);font-size:10.5px;
    letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px;
  }
  .eyebrow::before{content:"";width:5px;height:5px;border-radius:50%;background:var(--accent);}
  h1{
    font-family:var(--display);font-weight:400;
    font-size:clamp(1.75rem,1.6vw + 1.15rem,2.3rem);line-height:1.12;letter-spacing:-.025em;
  }
  .world-meta{
    margin-top:8px;display:flex;flex-wrap:wrap;gap:6px 14px;
    font-family:var(--mono);font-size:11px;color:var(--dim);
  }
  .world-pills{
    margin-top:14px;display:flex;flex-wrap:wrap;gap:6px;
  }
  .world-pill{
    appearance:none;background:transparent;border:1px solid var(--pill-border);
    border-radius:999px;padding:4px 11px;
    font-family:var(--mono);font-size:11px;line-height:1.35;
    color:var(--muted);cursor:pointer;
    transition:color .16s ease,border-color .16s ease,background-color .16s ease;
  }
  .world-pill:hover,.world-pill:focus-visible{color:var(--text);background:var(--toggle-hover);}
  .world-pill.is-active{
    color:var(--text);border-color:var(--accent);background:var(--pill-bg);
  }
  .world-fact{
    margin-top:10px;min-height:1.5em;
    font-family:var(--mono);font-size:11px;line-height:1.45;color:var(--dim);
  }

  .horizon{
    position:relative;z-index:1;width:100%;overflow:hidden;
    user-select:none;-webkit-user-select:none;touch-action:pan-y;cursor:grab;
  }
  .horizon:active{cursor:grabbing;}
  .horizon-bar{
    width:100%;max-width:44rem;margin:0 auto;padding:0 24px 6px;
    display:flex;align-items:center;justify-content:space-between;gap:12px;
  }
  .ride-controls{display:flex;align-items:center;gap:4px;min-width:0;}
  .ride-btn,.hop-btn{
    appearance:none;background:transparent;border:1px solid var(--pill-border);border-radius:999px;
    height:24px;display:inline-flex;align-items:center;justify-content:center;padding:0 8px;
    color:var(--muted);font-family:var(--mono);font-size:11px;line-height:1;cursor:pointer;
    transition:color .16s ease,border-color .16s ease,background-color .16s ease;
  }
  .ride-btn{width:26px;padding:0;font-size:12px;}
  .ride-btn:hover,.ride-btn.active,.hop-btn:hover{color:var(--text);background:var(--toggle-hover);border-color:var(--line-strong);}
  .cue-text{
    font-family:var(--mono);font-size:10.5px;color:var(--dim);margin-left:6px;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  }
  .hint-keys{
    font-family:var(--mono);font-size:10.5px;color:var(--dim);white-space:nowrap;opacity:.7;
  }
  .horizon svg{
    display:block;width:100%;
    height:clamp(190px,max(31svh,18vw),400px);
  }
  .illus-red{stroke:var(--illus-red);transition:stroke .6s ease;}
  .illus-gold{stroke:var(--illus-gold);transition:stroke .6s ease;}
  .illus-amber{stroke:var(--illus-amber);transition:stroke .6s ease;}
  .illus-sage{stroke:var(--illus-sage);transition:stroke .6s ease;}
  .illus-trunk{stroke:var(--illus-trunk);transition:stroke .6s ease;}
  .illus-water{stroke:var(--illus-water);transition:stroke .6s ease;}
  .illus-ink{stroke:var(--illus-ink);transition:stroke .6s ease;}
  .leaf-fill{fill:var(--illus-gold);fill-opacity:.22;}
  .runner-head{fill:var(--bg);}
  .water-ripple{
    stroke:var(--illus-water);stroke-width:1;fill:none;
    animation:ripple-expand 1.05s ease-out forwards;pointer-events:none;
  }
  @keyframes ripple-expand{0%{opacity:.85;rx:2;ry:.8;}100%{opacity:0;rx:30;ry:4.8;}}
  @media(max-width:600px){
    .page-shell{padding:20px 20px 8px;}
    .horizon-bar{padding:0 20px 4px;}
    .hint-keys{display:none;}
    .horizon svg{height:clamp(165px,28svh,240px);}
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
    <p class="eyebrow">Playground / Infinite horizons</p>
    <h1 id="world-title">New Delhi</h1>
    <div class="world-meta">
      <span id="world-coords">28.6139° N · 77.2090° E · 216m</span>
      <span id="world-physics">1.00g · tarmac</span>
    </div>
    <div class="world-pills" id="world-pills" role="tablist" aria-label="Choose landscape">
      <button class="world-pill" type="button" data-world-btn="delhi" aria-pressed="false">Delhi</button>
      <button class="world-pill is-active" type="button" data-world-btn="himalayas" aria-pressed="true">Himalayas</button>
      <button class="world-pill" type="button" data-world-btn="coast" aria-pressed="false">Coast</button>
      <button class="world-pill" type="button" data-world-btn="nyc" aria-pressed="false">NYC</button>
      <button class="world-pill" type="button" data-world-btn="moon" aria-pressed="false">Moon</button>
    </div>
    <p class="world-fact" id="world-fact" aria-live="polite">Click any landmark, tap Space to hop, or toggle music (M) for each biome synth.</p>
  </div>
</main>

<div class="horizon" id="horizon">
  <div class="horizon-bar">
    <div class="ride-controls">
      <button class="ride-btn" id="ride-prev" type="button" aria-label="Ride backward">&lsaquo;</button>
      <button class="ride-btn" id="ride-next" type="button" aria-label="Ride forward">&rsaquo;</button>
      <button class="hop-btn" id="hop-btn" type="button" aria-label="Hop">hop</button>
      <span class="cue-text" id="cue-text">drag / arrows · click landmarks</span>
    </div>
    <span class="hint-keys">&larr;/&rarr; ride · Shift sprint · Space hop · M audio</span>
  </div>
  <svg id="horizon-svg" viewBox="0 62 1440 214" preserveAspectRatio="xMidYMax slice" aria-label="Infinite procedural landscape">
    <defs id="world-defs"></defs>
    <g id="sky-layer" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <g id="world-track" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <g id="water-band" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path class="illus-water" stroke-width="1.2" opacity="0.6" d="M0 242 Q360 240 720 242 T1440 242"/>
      <g id="water-track"></g>
      <g id="water-ripples"></g>
    </g>
    <g id="runner" transform="translate(556 220)" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <g id="runner-tilt"></g>
    </g>
  </svg>
</div>

<script>
(function(){
  var SVG_NS = "http://www.w3.org/2000/svg";
  var TILE_W = 1440;
  var BASE_X = 556, BASE_Y = 220;
  var worldDefs = document.getElementById("world-defs");
  var worldTrack = document.getElementById("world-track");
  var waterTrack = document.getElementById("water-track");
  var skyLayer = document.getElementById("sky-layer");
  var ripples = document.getElementById("water-ripples");
  var runner = document.getElementById("runner");
  var runnerTilt = document.getElementById("runner-tilt");
  var svg = document.getElementById("horizon-svg");
  var horizon = document.getElementById("horizon");
  var cueEl = document.getElementById("cue-text");
  var factEl = document.getElementById("world-fact");
  var titleEl = document.getElementById("world-title");
  var coordsEl = document.getElementById("world-coords");
  var physicsEl = document.getElementById("world-physics");
  var pills = document.querySelectorAll("[data-world-btn]");

  var cache = new Map();
  var pack = null;
  var posChunks = [], negChunks = [];
  var posCursor = 0, negCursor = 0, nextIdx = 0;
  var activeEls = new Map();
  var worldX = 0, waterX = 0, vel = 0, wheelAngle = 0, crankAngle = 0.7;
  var jumpOffset = 0, jumpVel = 0, lastTime = null, rafId = null;
  var leftDown = false, rightDown = false, shiftDown = false, btnDir = 0, inputDir = 0;
  var dragging = false, dragMoved = false, dragStartX = 0, lastPX = 0, lastPT = 0, dragVel = 0, suppressClick = false;
  var wheelBack = null, wheelFront = null, legFront = null, legBack = null;

  function wrapMod(v, m){ return ((v % m) + m) % m; }

  function renderVehicle(type){
    if(type === "rover"){
      runnerTilt.innerHTML =
        '<g id="wheel-back" transform="translate(-10 -5)"><circle class="illus-gold" cx="0" cy="0" r="5" stroke-width="1.35"/><path class="illus-amber" stroke-width="1" d="M-4 0h8M0-4v8"/></g>' +
        '<g id="wheel-front" transform="translate(10 -5)"><circle class="illus-gold" cx="0" cy="0" r="5" stroke-width="1.35"/><path class="illus-amber" stroke-width="1" d="M-4 0h8M0-4v8"/></g>' +
        '<path class="illus-ink" stroke-width="1.3" d="M-10-5l4-5h12l4 5"/>' +
        '<path class="illus-red" fill="var(--bg)" stroke-width="1.4" d="M-11-10h22v-6h-22Z"/>' +
        '<path class="illus-water" stroke-width="1.2" d="M4-16v-8l5-4"/>';
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
      legFront = null; legBack = null;
    }else{
      runnerTilt.innerHTML =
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
    if(mode === "lunar"){
      var stars = "";
      for(var i = 0; i < 28; i++){
        var sx = 45 + (i * 51) % 1360;
        var sy = 70 + (i * 29) % 78;
        stars += '<circle fill="var(--illus-ink)" opacity="' + (0.35 + (i % 4) * 0.16).toFixed(2) + '" cx="' + sx + '" cy="' + sy + '" r="' + (i % 3 === 0 ? "1.2" : "0.75") + '"/>';
      }
      skyLayer.innerHTML = stars +
        '<g class="sky-earth"><circle class="illus-water" cx="235" cy="104" r="17" stroke-width="1.4"/><path class="illus-sage" stroke-width="1.2" d="M226 98q7-4 13 2t-3 10q-6 2-11-3Z"/><path class="illus-ink" opacity="0.55" stroke-width="0.9" d="M231 93q9 2 14 8"/></g>';
    }else{
      var lines = '<g class="sun-g"><circle class="illus-gold" cx="235" cy="104" r="13.5" stroke-width="1.4"/><circle class="illus-gold" cx="235" cy="104" r="24" stroke-width="0.85" stroke-dasharray="3 7" opacity="0.45"/></g>' +
        '<path class="illus-ink" opacity="0.55" stroke-width="1.15" d="M980 96q3-3 6 0 3-3 6 0M1050 112q2.5-2.5 5 0 2.5-2.5 5 0"/>';
      skyLayer.innerHTML = lines;
    }
  }

  function resetWorldTrack(newPack){
    pack = newPack;
    worldDefs.innerHTML = "";
    worldTrack.innerHTML = "";
    waterTrack.innerHTML = pack.boats || "";
    activeEls.clear();
    posChunks = []; negChunks = [];
    posCursor = 0; negCursor = 0; nextIdx = 0;
    worldX = 0; waterX = 0; vel = 0; jumpOffset = 0; jumpVel = 0;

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
    factEl.textContent = "Click any landmark, tap Space to hop, or toggle sound (M) for " + pack.label + " synth.";
    cueEl.textContent = "drag / arrows · click landmarks";
    renderSky(pack.skyMode);
    renderVehicle(pack.vehicle);
    renderChunks();
    worldTrack.setAttribute("transform", "translate(0 0)");
    waterTrack.setAttribute("transform", "translate(0 0)");
    runner.setAttribute("transform", "translate(" + BASE_X + " " + BASE_Y + ")");
    runnerTilt.setAttribute("transform", "");
    if(window.SiteSound && window.SiteSound.setBiome){
      window.SiteSound.setBiome(pack.biomeSound);
    }
  }

  function chunkMeta(stepIdx){
    var cyc = pack.cycle;
    var n = cyc.length;
    var segId = cyc[((stepIdx % n) + n) % n];
    return { id: segId, w: pack.segments[segId].w };
  }
  function ensureRightTo(tx){
    while(posCursor < tx){
      var step = posChunks.length;
      var m = chunkMeta(step);
      posChunks.push({ idx: nextIdx++, id: m.id, x0: posCursor, x1: posCursor + m.w });
      posCursor += m.w;
    }
  }
  function ensureLeftTo(tx){
    while(negCursor > tx){
      var step = -(negChunks.length + 1);
      var m = chunkMeta(step);
      negChunks.push({ idx: nextIdx++, id: m.id, x0: negCursor - m.w, x1: negCursor });
      negCursor -= m.w;
    }
  }
  function renderChunks(){
    if(!pack) return;
    var minV = worldX - 360, maxV = worldX + 1800;
    ensureRightTo(maxV); ensureLeftTo(minV);
    var needed = new Set(), toAdd = [];
    for(var ni = 0; ni < negChunks.length; ni++){
      var nc = negChunks[ni];
      if(nc.x1 < minV) break;
      if(nc.x0 <= maxV){ needed.add(nc.idx); if(!activeEls.has(nc.idx)) toAdd.push(nc); }
    }
    for(var pi = 0; pi < posChunks.length; pi++){
      var pc = posChunks[pi];
      if(pc.x0 > maxV) break;
      if(pc.x1 >= minV){ needed.add(pc.idx); if(!activeEls.has(pc.idx)) toAdd.push(pc); }
    }
    activeEls.forEach(function(el, idx){
      if(!needed.has(idx)){ if(el.parentNode) el.parentNode.removeChild(el); activeEls.delete(idx); }
    });
    for(var k = 0; k < toAdd.length; k++){
      var ch = toAdd[k];
      var u = document.createElementNS(SVG_NS, "use");
      u.setAttribute("href", "#wseg-" + ch.id);
      u.setAttribute("x", String(ch.x0));
      worldTrack.appendChild(u);
      activeEls.set(ch.idx, u);
    }
  }
  function chunkAt(wx){
    if(wx >= 0){
      ensureRightTo(wx + 1);
      var lo = 0, hi = posChunks.length - 1;
      while(lo <= hi){
        var mid = (lo + hi) >> 1, c = posChunks[mid];
        if(wx < c.x0) hi = mid - 1; else if(wx >= c.x1) lo = mid + 1; else return c;
      }
    }else{
      ensureLeftTo(wx);
      var lo = 0, hi = negChunks.length - 1;
      while(lo <= hi){
        var mid = (lo + hi) >> 1, c = negChunks[mid];
        if(wx >= c.x1) hi = mid - 1; else if(wx < c.x0) lo = mid + 1; else return c;
      }
    }
    return null;
  }
  function monumentAt(wx){
    var c = chunkAt(wx); if(!c) return null;
    var s = pack.segments[c.id]; if(!s || !s.name) return null;
    var lx = wx - c.x0;
    return (lx >= s.a && lx <= s.b) ? s : null;
  }
  function legPath(a){
    var fx = -0.5 + 2.4 * Math.cos(a), fy = -7 + 2.4 * Math.sin(a);
    var dx = fx, dy = fy + 14, d = Math.min(8.8, Math.max(1.0, Math.hypot(dx, dy))), L = 4.6;
    var h = Math.sqrt(Math.max(0, L * L - d * d * 0.25));
    var mx = dx * 0.5, my = -14 + dy * 0.5;
    return "M0-14L" + (mx + (dy / d) * h).toFixed(1) + " " + (my - (dx / d) * h).toFixed(1) + "L" + fx.toFixed(1) + " " + fy.toFixed(1);
  }
  function advance(dx){
    if(!dx || !pack) return;
    worldX += dx;
    waterX = wrapMod(waterX + dx * 0.55, TILE_W);
    wheelAngle = wrapMod(wheelAngle + (dx / 8) * (180 / Math.PI), 360);
    crankAngle = wrapMod(crankAngle + dx * 0.14, Math.PI * 2);
    renderChunks();
    worldTrack.setAttribute("transform", "translate(" + (-worldX).toFixed(2) + " 0)");
    waterTrack.setAttribute("transform", "translate(" + (-waterX).toFixed(2) + " 0)");
    if(wheelBack) wheelBack.setAttribute("transform", "translate(" + (pack.vehicle === "rover" ? "-10 -5" : "-7 -6") + ") rotate(" + wheelAngle.toFixed(1) + ")");
    if(wheelFront) wheelFront.setAttribute("transform", "translate(" + (pack.vehicle === "rover" ? "10 -5" : "9 -6") + ") rotate(" + wheelAngle.toFixed(1) + ")");
    if(legFront) legFront.setAttribute("d", legPath(crankAngle));
    if(legBack) legBack.setAttribute("d", legPath(crankAngle + Math.PI));
    var mon = monumentAt(BASE_X + worldX);
    if(mon) cueEl.textContent = mon.name;
  }
  function ensureLoop(){ if(rafId === null){ lastTime = null; rafId = requestAnimationFrame(tick); } }
  function frame(dt){
    if(!pack) return;
    if(!dragging){
      if(inputDir !== 0){
        var tv = inputDir * (shiftDown ? pack.cruise * 1.45 : pack.cruise);
        vel += (tv - vel) * Math.min(1, 10 * dt);
        if(vel !== 0) advance(vel * dt);
      }else if(vel !== 0){
        vel *= Math.exp(-pack.drag * dt);
        if(Math.abs(vel) < 1.2) vel = 0;
        if(vel !== 0) advance(vel * dt);
      }
    }
    if(window.SiteSound) window.SiteSound.setSpeed(Math.min(1, Math.abs(vel) / 325));
    if(jumpOffset < 0 || jumpVel !== 0){
      jumpOffset += jumpVel * dt;
      jumpVel += pack.gravity * dt;
      if(jumpOffset >= 0 && jumpVel > 0){ jumpOffset = 0; jumpVel = 0; }
    }
    runner.setAttribute("transform", "translate(" + BASE_X + " " + (BASE_Y + jumpOffset).toFixed(2) + ")");
  }
  function tick(now){
    rafId = null;
    if(lastTime === null) lastTime = now;
    var dt = Math.min(0.05, (now - lastTime) / 1000);
    lastTime = now;
    frame(dt);
    if(inputDir !== 0 || vel !== 0 || dragging || jumpOffset < 0 || jumpVel !== 0){
      rafId = requestAnimationFrame(tick);
    }
  }
  function hop(){
    if(!pack) return;
    if(jumpOffset >= -1 && jumpVel === 0){
      jumpVel = pack.jumpVel;
      if(window.SiteSound) window.SiteSound.playBell();
      ensureLoop();
    }
  }
  function spawnRipple(x, y){
    var el = document.createElementNS(SVG_NS, "ellipse");
    el.setAttribute("cx", x.toFixed(1)); el.setAttribute("cy", y.toFixed(1));
    el.setAttribute("rx", "2"); el.setAttribute("ry", "0.8");
    el.setAttribute("class", "water-ripple");
    ripples.appendChild(el);
    if(window.SiteSound) window.SiteSound.playRipple();
    setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); }, 1100);
  }
  function svgCoords(e){
    var r = svg.getBoundingClientRect(); if(!r.width || !r.height) return null;
    var sc = Math.max(r.width / 1440, r.height / 214);
    var ox = (r.width - 1440 * sc) / 2, oy = r.height - 214 * sc;
    return { sx: (e.clientX - r.left - ox) / sc, sy: 62 + (e.clientY - r.top - oy) / sc };
  }
  horizon.addEventListener("pointerdown", function(e){
    if(e.button !== undefined && e.button !== 0 && e.pointerType === "mouse") return;
    dragging = true; dragMoved = false; dragStartX = e.clientX; lastPX = e.clientX; lastPT = performance.now(); dragVel = 0; vel = 0;
    try{ horizon.setPointerCapture(e.pointerId); }catch(_){}
    ensureLoop();
  });
  horizon.addEventListener("pointermove", function(e){
    if(!dragging){
      if(e.pointerType === "mouse" && pack){
        var pt = svgCoords(e);
        if(pt && pt.sy >= 242) cueEl.textContent = pack.waterLabel;
        else if(pt && pt.sx >= 195 && pt.sx <= 275 && pt.sy <= 135) cueEl.textContent = pack.skyCue;
        else if(pt){ var m = monumentAt(pt.sx + worldX); if(m) cueEl.textContent = m.name; }
      }
      return;
    }
    var now = performance.now();
    if(!dragMoved && Math.abs(e.clientX - dragStartX) > 5){ dragMoved = true; suppressClick = true; }
    if(dragMoved){
      var dx = -(e.clientX - lastPX);
      advance(dx);
      dragVel = (dx / Math.max(8, now - lastPT)) * 1000;
      lastPX = e.clientX; lastPT = now;
    }
  });
  function endDrag(e){
    if(!dragging) return;
    dragging = false;
    try{ horizon.releasePointerCapture(e.pointerId); }catch(_){}
    if(dragMoved){
      if(performance.now() - lastPT < 90) vel = Math.max(-340, Math.min(340, dragVel));
      ensureLoop(); setTimeout(function(){ suppressClick = false; }, 0);
    }
  }
  horizon.addEventListener("pointerup", endDrag);
  horizon.addEventListener("pointercancel", endDrag);
  horizon.addEventListener("click", function(e){
    if(suppressClick){ suppressClick = false; return; }
    var pt = svgCoords(e); if(!pt || !pack){ hop(); return; }
    if(pt.sy >= 242){
      spawnRipple(pt.sx, Math.min(273, Math.max(248, pt.sy)));
      factEl.textContent = pack.waterFact;
    }else if(pt.sx >= 195 && pt.sx <= 275 && pt.sy <= 135){
      cueEl.textContent = pack.skyCue;
      factEl.textContent = pack.skyCue;
    }else{
      var m = Math.abs(pt.sx - BASE_X) > 26 ? monumentAt(pt.sx + worldX) : null;
      if(m){ cueEl.textContent = m.name; factEl.textContent = m.fact; if(window.SiteSound) window.SiteSound.playSpokeTick(); }
      else hop();
    }
  });
  function syncInputDir(){
    var kd = (rightDown ? 1 : 0) - (leftDown ? 1 : 0);
    inputDir = kd !== 0 ? kd : btnDir;
    if(inputDir !== 0) ensureLoop();
  }
  function bindBtn(el, dir){
    el.addEventListener("pointerdown", function(e){ e.stopPropagation(); e.preventDefault(); btnDir = dir; el.classList.add("active"); syncInputDir(); });
    function stop(e){ e.stopPropagation(); if(btnDir === dir) btnDir = 0; el.classList.remove("active"); syncInputDir(); }
    el.addEventListener("pointerup", stop); el.addEventListener("pointercancel", stop); el.addEventListener("pointerleave", stop);
  }
  bindBtn(document.getElementById("ride-prev"), -1);
  bindBtn(document.getElementById("ride-next"), 1);
  var hopBtn = document.getElementById("hop-btn");
  if(hopBtn){
    hopBtn.addEventListener("pointerdown", function(e){ e.stopPropagation(); });
    hopBtn.addEventListener("click", function(e){ e.stopPropagation(); hop(); });
  }

  document.addEventListener("keydown", function(e){
    if(e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.isContentEditable)) return;
    shiftDown = !!e.shiftKey;
    if(e.key === "ArrowRight"){ e.preventDefault(); rightDown = true; syncInputDir(); }
    else if(e.key === "ArrowLeft"){ e.preventDefault(); leftDown = true; syncInputDir(); }
    else if(e.code === "Space" && e.target.tagName !== "BUTTON" && e.target.tagName !== "A"){ e.preventDefault(); hop(); }
    else if(e.key >= "1" && e.key <= "5"){
      var ids = ["delhi", "himalayas", "coast", "nyc", "moon"];
      loadWorld(ids[parseInt(e.key, 10) - 1]);
    }
  });
  document.addEventListener("keyup", function(e){
    shiftDown = !!e.shiftKey;
    if(e.key === "ArrowRight"){ rightDown = false; syncInputDir(); }
    else if(e.key === "ArrowLeft"){ leftDown = false; syncInputDir(); }
  });

  function loadWorld(id){
    pills.forEach(function(p){
      var on = p.getAttribute("data-world-btn") === id;
      p.classList.toggle("is-active", on);
      p.setAttribute("aria-pressed", on ? "true" : "false");
    });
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

  pills.forEach(function(p){
    p.addEventListener("click", function(){ loadWorld(p.getAttribute("data-world-btn")); });
  });

  var initial = (location.hash || "").replace("#", "");
  if(["delhi", "himalayas", "coast", "nyc", "moon"].indexOf(initial) === -1) initial = "himalayas";
  loadWorld(initial);
})();
</script>
</body>
</html>
'''


def main() -> None:
    worlds_dir = ROOT / "worlds"
    worlds_dir.mkdir(exist_ok=True)
    check_mode = "--check" in sys.argv[1:]

    for w in WORLDS:
        path = worlds_dir / f"{w['id']}.json"
        payload = json.dumps(w, ensure_ascii=False, separators=(",", ":"))
        if check_mode:
            cur = path.read_text(encoding="utf-8") if path.exists() else None
            if cur != payload:
                raise SystemExit(f"Drift detected in {path}. Run python3 scripts/build_worlds.py")
        else:
            path.write_text(payload, encoding="utf-8")

    html_out = ROOT / "worlds.html"
    if check_mode:
        cur_html = html_out.read_text(encoding="utf-8") if html_out.exists() else None
        if cur_html != HTML_TEMPLATE:
            raise SystemExit(f"Drift detected in {html_out}. Run python3 scripts/build_worlds.py")
        print(f"OK {html_out} + {len(WORLDS)} world packs")
    else:
        html_out.write_text(HTML_TEMPLATE, encoding="utf-8")
        print(f"Wrote {html_out} ({len(HTML_TEMPLATE)} bytes) + {len(WORLDS)} world packs")


if __name__ == "__main__":
    main()
