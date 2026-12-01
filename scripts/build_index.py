import math
import random
import sys
from pathlib import Path

rng = random.Random(42)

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
        pts.append((x_l + rng.uniform(-amp, amp) * 0.6, base_y - leg_h * t))
    steps_arc = max(10, int(math.pi * r / 7))
    for i in range(1, steps_arc):
        ang = math.pi * (1 - i / steps_arc)
        rr = r + rng.uniform(-amp, amp)
        pts.append((cx + rr * math.cos(ang), (base_y - leg_h) - rr * math.sin(ang)))
    for i in range(steps_leg + 1):
        t = i / steps_leg
        pts.append((x_r + rng.uniform(-amp, amp) * 0.6, (base_y - leg_h) + leg_h * t))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for x, y in pts[1:]:
        d += f"L{x:.1f} {y:.1f}"
    return d

def wobble_petal(cx, base_y, tip_x, tip_y, bulge_x, mid_y, amp=0.4):
    steps = 10
    pts_l = []
    pts_r = []
    for i in range(steps + 1):
        t = i / steps
        lx = (1 - t) ** 2 * cx + 2 * (1 - t) * t * (cx + bulge_x) + t ** 2 * tip_x
        ly = (1 - t) ** 2 * base_y + 2 * (1 - t) * t * mid_y + t ** 2 * tip_y
        rx = (1 - t) ** 2 * cx + 2 * (1 - t) * t * (cx - bulge_x * 0.35 + (tip_x - cx) * 0.5) + t ** 2 * tip_x
        ry = (1 - t) ** 2 * base_y + 2 * (1 - t) * t * mid_y + t ** 2 * tip_y
        if 0 < i < steps:
            lx += rng.uniform(-amp, amp)
            rx += rng.uniform(-amp, amp)
        pts_l.append((lx, ly))
        pts_r.append((rx, ry))
    d = f"M{pts_l[0][0]:.1f} {pts_l[0][1]:.1f}"
    for x, y in pts_l[1:]:
        d += f"L{x:.1f} {y:.1f}"
    for x, y in reversed(pts_r[:-1]):
        d += f"L{x:.1f} {y:.1f}"
    return d

def hatch_rect(x1, y1, x2, y2, spacing=5.5):
    lines = []
    w = x2 - x1
    h = y2 - y1
    start_c = -h
    end_c = w
    c = start_c + spacing * 0.5
    while c < end_c:
        xs = []
        yx1 = y1 - c
        if y1 <= yx1 <= y2:
            xs.append((x1, yx1))
        yx2 = y1 + w - c
        if y1 <= yx2 <= y2:
            xs.append((x2, yx2))
        xy1 = x1 + c
        if x1 < xy1 < x2:
            xs.append((xy1, y1))
        xy2 = x1 + h + c
        if x1 < xy2 < x2:
            xs.append((xy2, y2))
        if len(xs) >= 2:
            p1, p2 = xs[0], xs[1]
            lines.append(wobble_line(p1[0], p1[1], p2[0], p2[1], step=8, amp=0.3))
        c += spacing
    return " ".join(lines)

def sketchy_tree(cx, base_y, h, w, color_cls):
    trunk_top = base_y - h * 0.45
    trunks = [
        wobble_line(cx - 1.2, base_y, cx - 0.5, trunk_top, step=8, amp=0.4),
        wobble_line(cx + 1.2, base_y, cx + 0.5, trunk_top + 3, step=8, amp=0.4),
        wobble_line(cx, trunk_top + 6, cx - w * 0.22, trunk_top - h * 0.14, step=6, amp=0.35),
        wobble_line(cx, trunk_top + 4, cx + w * 0.22, trunk_top - h * 0.12, step=6, amp=0.35),
    ]
    foliage = []
    cy_center = base_y - h * 0.66
    rx = w * 0.52
    ry = h * 0.36
    for pass_idx in range(2):
        pts = []
        lobes = rng.randint(14, 18)
        for i in range(lobes + 1):
            a = 2 * math.pi * (i / lobes)
            lobe_r = 1.0 + 0.16 * math.sin(i * 2.7 + pass_idx) + rng.uniform(-0.08, 0.1)
            px = cx + rx * lobe_r * math.cos(a)
            py = cy_center + ry * lobe_r * math.sin(a)
            pts.append((px, py))
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for i in range(len(pts) - 1):
            mx = (pts[i][0] + pts[i + 1][0]) / 2
            my = (pts[i][1] + pts[i + 1][1]) / 2
            d += f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {mx:.1f} {my:.1f}"
        d += "Z"
        foliage.append(d)
    for _ in range(rng.randint(3, 5)):
        ox = cx + rng.uniform(-rx * 0.48, rx * 0.48)
        oy = cy_center + rng.uniform(-ry * 0.42, ry * 0.42)
        srx = rng.uniform(rx * 0.24, rx * 0.42)
        sry = rng.uniform(ry * 0.24, ry * 0.42)
        pts = []
        for k in range(7):
            a = 2 * math.pi * (k / 6) + rng.uniform(-0.2, 0.2)
            pts.append((ox + srx * math.cos(a), oy + sry * math.sin(a)))
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for k in range(len(pts) - 1):
            mx = (pts[k][0] + pts[k + 1][0]) / 2
            my = (pts[k][1] + pts[k + 1][1]) / 2
            d += f"Q{pts[k][0]:.1f} {pts[k][1]:.1f} {mx:.1f} {my:.1f}"
        foliage.append(d)
    return trunks, foliage, color_cls

class Seg:
    def __init__(self, seg_id, w, name="", mon_a=None, mon_b=None):
        self.id = seg_id
        self.w = w
        self.name = name
        self.mon_a = mon_a
        self.mon_b = mon_b
        self.red = []
        self.red_light = []
        self.red_hatch = []
        self.gold = []
        self.amber = []
        self.sage = []
        self.trunk = []
        self.fireflies = []

def add_grove_trees(seg, tree_specs, ground_y=232):
    for cx, h, w, cls in tree_specs:
        trunks, fol, c = sketchy_tree(cx, ground_y - 2, h, w, cls)
        seg.trunk.extend(trunks)
        if c == "gold":
            seg.gold.extend(fol)
        elif c == "amber":
            seg.amber.extend(fol)
        else:
            seg.sage.extend(fol)

def add_lamp(seg, px, ground_y=232, tall=True):
    seg.red.append(wobble_poly([(px - 5, ground_y + 9), (px - 5, ground_y - 16), (px + 5, ground_y - 16), (px + 5, ground_y + 9)], closed=True, step=7, amp=0.35))
    if tall:
        seg.red.append(wobble_line(px, ground_y - 16, px, ground_y - 46, step=8, amp=0.3))
        seg.red.append(wobble_line(px - 6, ground_y - 44, px + 6, ground_y - 44, step=5, amp=0.2))
        seg.red_light.append(wobble_arch(px, ground_y - 46, 4.5, 2, amp=0.25))

def finalize_seg(seg, ground_y=232):
    w = seg.w
    seg.red.append(wobble_line(0, ground_y, w, ground_y, step=16, amp=0.35))
    seg.red.append(wobble_line(0, ground_y + 9, w, ground_y + 9, step=16, amp=0.35))
    seg.red.append(wobble_line(0, ground_y - 12, w, ground_y - 12, step=16, amp=0.4))
    seg.red_light.append(wobble_line(0, ground_y - 9, w, ground_y - 9, step=18, amp=0.3))
    for bx in range(6, w, 12):
        if seg.mon_a is not None and seg.mon_a <= bx <= seg.mon_b:
            continue
        seg.red_light.append(wobble_line(bx, ground_y - 9, bx, ground_y, step=6, amp=0.3))
    for ax in range(30, w, 60):
        seg.red_light.append(wobble_arch(ax, ground_y + 18, 23, 2, amp=0.35))

def seg_to_svg(seg):
    parts = [f'    <g id="seg-{seg.id}">']
    if seg.trunk:
        parts.append(f'      <g class="illus-trunk" stroke-width="1.2">{"".join(f"<path d=\"{p}\"/>" for p in seg.trunk)}</g>')
    if seg.gold:
        parts.append(f'      <g class="illus-gold" stroke-width="1.15" stroke-opacity=".88">{"".join(f"<path d=\"{p}\"/>" for p in seg.gold)}</g>')
    if seg.amber:
        parts.append(f'      <g class="illus-amber" stroke-width="1.15" stroke-opacity=".86">{"".join(f"<path d=\"{p}\"/>" for p in seg.amber)}</g>')
    if seg.sage:
        parts.append(f'      <g class="illus-sage" stroke-width="1.1" stroke-opacity=".84">{"".join(f"<path d=\"{p}\"/>" for p in seg.sage)}</g>')
    if seg.red_hatch:
        parts.append(f'      <g class="illus-red" stroke-width=".7" stroke-opacity=".34">{"".join(f"<path d=\"{p}\"/>" for p in seg.red_hatch)}</g>')
    if seg.red_light:
        parts.append(f'      <g class="illus-red" stroke-width=".95" stroke-opacity=".62">{"".join(f"<path d=\"{p}\"/>" for p in seg.red_light)}</g>')
    if seg.red:
        parts.append(f'      <g class="illus-red" stroke-width="1.45" stroke-opacity=".95">{"".join(f"<path d=\"{p}\"/>" for p in seg.red)}</g>')
    if seg.fireflies:
        ff = "".join(f'<circle class="firefly" style="animation-delay:{-(i * 0.72):.2f}s" cx="{fx}" cy="{fy}" r="1.45"/>' for i, (fx, fy) in enumerate(seg.fireflies))
        parts.append(f'      <g class="fireflies" stroke="none">{ff}</g>')
    parts.append('    </g>')
    return "\n".join(parts)

def build_svg():
    TILE_W = 2880
    GROUND_Y = 232
    segments = []

    # --- 4 Varied Park Groves (all multiples of 60px) ---
    g0 = Seg("g0", 180)
    add_grove_trees(g0, [(38, 44, 30, "gold"), (74, 36, 26, "amber"), (114, 50, 34, "sage"), (154, 40, 28, "gold")])
    add_lamp(g0, 92, tall=True)
    g0.fireflies = [(68, 204), (138, 198)]
    finalize_seg(g0)
    segments.append(g0)

    g1 = Seg("g1", 240)
    add_grove_trees(g1, [(32, 46, 32, "sage"), (70, 56, 38, "gold"), (108, 40, 28, "amber"), (148, 52, 34, "gold"), (186, 38, 28, "sage"), (218, 48, 32, "amber")])
    add_lamp(g1, 52, tall=True)
    add_lamp(g1, 168, tall=False)
    g1.fireflies = [(64, 194), (166, 204), (210, 198)]
    finalize_seg(g1)
    segments.append(g1)

    g2 = Seg("g2", 180)
    add_grove_trees(g2, [(34, 42, 28, "amber"), (72, 54, 36, "gold"), (122, 40, 28, "sage"), (158, 48, 32, "gold")])
    add_lamp(g2, 98, tall=True)
    # Park stone bench
    g2.red_light.append(wobble_poly([(76, GROUND_Y - 12), (76, GROUND_Y - 22), (104, GROUND_Y - 22), (104, GROUND_Y - 12)], step=8, amp=0.25))
    g2.fireflies = [(52, 199), (144, 206)]
    finalize_seg(g2)
    segments.append(g2)

    g3 = Seg("g3", 240)
    add_grove_trees(g3, [(36, 46, 30, "sage"), (78, 52, 34, "gold"), (126, 38, 28, "amber"), (170, 54, 36, "gold"), (210, 42, 28, "sage")])
    add_lamp(g3, 56, tall=False)
    add_lamp(g3, 190, tall=True)
    # Tiny garden pavilion chhatri on pier
    g3.red_light.append(wobble_line(110, GROUND_Y - 12, 110, GROUND_Y - 28, step=6, amp=0.25))
    g3.red_light.append(wobble_line(126, GROUND_Y - 12, 126, GROUND_Y - 28, step=6, amp=0.25))
    g3.red.append(wobble_arch(118, GROUND_Y - 28, 9.5, 1, amp=0.3))
    g3.fireflies = [(84, 196), (176, 203)]
    finalize_seg(g3)
    segments.append(g3)

    # --- 14 Architectural Landmarks ---
    # 1. Qutub Minar (w=120, cx=60)
    q = Seg("qutub", 120, "qutub minar", 26, 94)
    qx = 60
    q.red.append(wobble_poly([(qx - 34, GROUND_Y), (qx - 34, GROUND_Y - 8), (qx + 34, GROUND_Y - 8), (qx + 34, GROUND_Y)]))
    q.red.append(wobble_line(qx - 22, GROUND_Y - 8, qx - 11, 102, step=10, amp=0.5))
    q.red.append(wobble_line(qx + 22, GROUND_Y - 8, qx + 11, 102, step=10, amp=0.5))
    for frac in (-0.45, 0.0, 0.45):
        q.red_light.append(wobble_line(qx + 20 * frac, GROUND_Y - 10, qx + 10 * frac, 104, step=12, amp=0.35))
    for by, bw in [(196, 23), (164, 20), (134, 17), (108, 15)]:
        q.red.append(wobble_poly([(qx - bw, by + 5), (qx - bw - 3, by), (qx + bw + 3, by), (qx + bw, by + 5)], closed=True, step=8, amp=0.4))
        for tx_b in range(int(qx - bw + 2), int(qx + bw), 5):
            q.red_light.append(wobble_line(tx_b, by + 5, tx_b + 1, by + 8, step=4, amp=0.2))
    q.red.append(wobble_line(qx - 11, 102, qx + 11, 102, step=6, amp=0.3))
    q.red.append(wobble_arch(qx, 102, 8, 2, amp=0.35))
    q.red.append(wobble_line(qx, 92, qx, 83, step=5, amp=0.25))
    q.red_hatch.append(hatch_rect(qx - 19, 114, qx - 8, GROUND_Y - 10, spacing=6))
    finalize_seg(q)
    segments.append(q)

    # 2. India Gate (w=360, cx=180)
    ig = Seg("india_gate", 360, "india gate", 44, 316)
    ix = 180
    ig.red.append(wobble_poly([(44, GROUND_Y), (44, 222), (316, 222), (316, GROUND_Y)], step=12, amp=0.5))
    ig.red.append(wobble_poly([(56, 222), (56, 120), (304, 120), (304, 222)], step=12, amp=0.55))
    ig.red.append(wobble_poly([(46, 120), (46, 110), (314, 110), (314, 120)], closed=True, step=12, amp=0.45))
    ig.red.append(wobble_poly([(58, 110), (58, 100), (302, 100), (302, 110)], step=12, amp=0.45))
    ig.red.append(wobble_poly([(74, 100), (74, 94), (286, 94), (286, 100)], step=12, amp=0.4))
    ig.red.append(wobble_arch(ix, 94, 15, 1, amp=0.4))
    ig.red_light.append(wobble_line(ix - 10, 85, ix + 10, 85, step=6, amp=0.25))
    for dx in range(50, 312, 7):
        ig.red_light.append(wobble_line(dx, 120, dx, 124, step=4, amp=0.2))
    ig.red_light.append(wobble_line(64, 129, 296, 129, step=14, amp=0.35))
    ig.red_light.append(wobble_line(100, 115, 260, 115, step=14, amp=0.3))
    ig.red_light.append(wobble_line(56, 155, 132, 155, step=10, amp=0.35))
    ig.red_light.append(wobble_line(228, 155, 304, 155, step=10, amp=0.35))
    ig.red_light.append(wobble_line(68, 124, 68, 222, step=14, amp=0.4))
    ig.red_light.append(wobble_line(292, 124, 292, 222, step=14, amp=0.4))
    ig.red.append(wobble_arch(ix, 222, 46, 54, amp=0.45))
    ig.red_light.append(wobble_arch(ix, 222, 39, 52, amp=0.35))
    ig.red_hatch.append(hatch_rect(135, 168, 141, 222, spacing=5))
    ig.red.append(wobble_arch(90, 222, 17, 28, amp=0.4))
    ig.red_light.append(wobble_arch(90, 222, 12, 26, amp=0.3))
    ig.red.append(wobble_arch(270, 222, 17, 28, amp=0.4))
    ig.red_light.append(wobble_arch(270, 222, 12, 26, amp=0.3))
    ig.red_hatch.append(hatch_rect(58, 131, 74, 220, spacing=6.5))
    ig.red_hatch.append(hatch_rect(108, 131, 130, 220, spacing=7.5))
    ig.red_hatch.append(hatch_rect(230, 131, 252, 220, spacing=7.5))
    ig.red_hatch.append(hatch_rect(286, 131, 302, 220, spacing=6.5))
    ig.red_hatch.append(hatch_rect(60, 101, 300, 109, spacing=8))
    finalize_seg(ig)
    segments.append(ig)

    # 3. Safdarjung's Tomb (w=180, cx=90)
    sf = Seg("safdarjung", 180, "safdarjung's tomb", 30, 150)
    tx = 90
    sf.red.append(wobble_poly([(tx - 58, GROUND_Y), (tx - 58, 192), (tx + 58, 192), (tx + 58, GROUND_Y)], step=10, amp=0.5))
    sf.red.append(wobble_poly([(tx - 44, 192), (tx - 44, 154), (tx + 44, 154), (tx + 44, 192)], step=10, amp=0.45))
    sf.red.append(wobble_poly([(tx - 36, 154), (tx - 36, 146), (tx + 36, 146), (tx + 36, 154)], step=8, amp=0.35))
    sf.red.append(wobble_arch(tx, 146, 34, 4, amp=0.45))
    sf.red.append(wobble_line(tx, 108, tx, 95, step=5, amp=0.25))
    for cx_k in (tx - 36, tx + 36):
        sf.red_light.append(wobble_line(cx_k - 6, 154, cx_k - 6, 142, step=5, amp=0.25))
        sf.red_light.append(wobble_line(cx_k + 6, 154, cx_k + 6, 142, step=5, amp=0.25))
        sf.red_light.append(wobble_arch(cx_k, 142, 7, 1, amp=0.3))
    for ax in (tx - 34, tx, tx + 34):
        sf.red.append(wobble_arch(ax, GROUND_Y, 10, 16, amp=0.35))
    sf.red_hatch.append(hatch_rect(tx - 55, 194, tx - 44, GROUND_Y - 2, spacing=5.5))
    sf.red_hatch.append(hatch_rect(tx - 42, 156, tx - 26, 190, spacing=6))
    finalize_seg(sf)
    segments.append(sf)

    # 4. Lotus Temple (w=240, cx=120)
    lt = Seg("lotus", 240, "lotus temple", 42, 198)
    lx = 120
    lt.red.append(wobble_poly([(lx - 76, GROUND_Y), (lx - 70, 218), (lx + 70, 218), (lx + 76, GROUND_Y)], step=10, amp=0.45))
    lt.red_hatch.append(hatch_rect(lx - 68, 220, lx + 68, GROUND_Y - 2, spacing=8))
    lt.red.append(wobble_petal(lx - 32, 218, lx - 66, 188, -28, 200))
    lt.red.append(wobble_petal(lx + 32, 218, lx + 66, 188, 28, 200))
    lt.red.append(wobble_petal(lx - 22, 218, lx - 48, 152, -32, 184))
    lt.red.append(wobble_petal(lx + 22, 218, lx + 48, 152, 32, 184))
    lt.red.append(wobble_petal(lx - 12, 218, lx - 26, 134, -24, 168))
    lt.red.append(wobble_petal(lx + 12, 218, lx + 26, 134, 24, 168))
    lt.red.append(wobble_petal(lx, 218, lx, 126, -24, 166))
    lt.red.append(wobble_petal(lx, 218, lx, 126, 24, 166))
    for rx_p in (-42, -16, 16, 42):
        lt.red_light.append(wobble_line(lx + rx_p * 0.4, 218, lx + rx_p * 0.85, 174, step=10, amp=0.3))
    finalize_seg(lt)
    segments.append(lt)

    # 5. Humayun's Tomb (w=240, cx=120)
    hm = Seg("humayun", 240, "humayun's tomb", 22, 218)
    hx = 120
    hm.red.append(wobble_poly([(hx - 98, GROUND_Y), (hx - 98, 204), (hx + 98, 204), (hx + 98, GROUND_Y)], step=12, amp=0.45))
    for ax in range(hx - 78, hx + 82, 26):
        hm.red_light.append(wobble_arch(ax, GROUND_Y, 8, 12, amp=0.3))
    hm.red.append(wobble_poly([(hx - 74, 204), (hx - 74, 152), (hx + 74, 152), (hx + 74, 204)], step=12, amp=0.45))
    hm.red.append(wobble_poly([(hx - 24, 204), (hx - 24, 136), (hx + 24, 136), (hx + 24, 204)], step=10, amp=0.45))
    hm.red.append(wobble_arch(hx, 204, 16, 34, amp=0.4))
    hm.red_light.append(wobble_arch(hx, 204, 11, 30, amp=0.3))
    for sx_a in (hx - 50, hx + 50):
        hm.red.append(wobble_arch(sx_a, 204, 11, 22, amp=0.35))
        hm.red_light.append(wobble_arch(sx_a, 204, 7, 18, amp=0.25))
    hm.red.append(wobble_poly([(hx - 26, 152), (hx - 26, 138), (hx + 26, 138), (hx + 26, 152)], step=8, amp=0.35))
    hm.red.append(wobble_arch(hx, 138, 26, 6, amp=0.45))
    hm.red.append(wobble_line(hx, 106, hx, 90, step=5, amp=0.25))
    for cx_h in (hx - 54, hx + 54):
        hm.red_light.append(wobble_line(cx_h - 8, 152, cx_h - 8, 138, step=5, amp=0.25))
        hm.red_light.append(wobble_line(cx_h + 8, 152, cx_h + 8, 138, step=5, amp=0.25))
        hm.red.append(wobble_arch(cx_h, 138, 10, 1, amp=0.3))
        hm.red_light.append(wobble_line(cx_h, 127, cx_h, 120, step=4, amp=0.2))
    hm.red_hatch.append(hatch_rect(hx - 72, 155, hx - 62, 202, spacing=6))
    hm.red_hatch.append(hatch_rect(hx + 62, 155, hx + 72, 202, spacing=6))
    finalize_seg(hm)
    segments.append(hm)

    # 6. Red Fort Rampart & Lahori Gate (w=300, cx=150)
    rf = Seg("red_fort", 300, "red fort", 46, 254)
    fx = 150
    rf.red.append(wobble_poly([(fx - 104, GROUND_Y), (fx - 104, 174), (fx + 104, 174), (fx + 104, GROUND_Y)], step=12, amp=0.45))
    for mx in range(fx - 100, fx + 100, 12):
        rf.red.append(wobble_poly([(mx, 174), (mx, 166), (mx + 7, 166), (mx + 7, 174)], step=5, amp=0.25))
    rf.red.append(wobble_poly([(fx - 38, GROUND_Y), (fx - 38, 134), (fx + 38, 134), (fx + 38, GROUND_Y)], step=10, amp=0.45))
    for tx_f in (fx - 38, fx + 38):
        rf.red.append(wobble_poly([(tx_f - 9, 134), (tx_f - 9, 118), (tx_f + 9, 118), (tx_f + 9, 134)], step=6, amp=0.3))
        rf.red.append(wobble_arch(tx_f, 118, 9, 2, amp=0.3))
        rf.red_light.append(wobble_line(tx_f, 107, tx_f, 99, step=4, amp=0.2))
    rf.red_light.append(wobble_line(fx - 10, 134, fx - 10, 120, step=5, amp=0.25))
    rf.red_light.append(wobble_line(fx + 10, 134, fx + 10, 120, step=5, amp=0.25))
    rf.red.append(wobble_arch(fx, 120, 12, 1, amp=0.3))
    rf.red_light.append(wobble_line(fx, 108, fx, 94, step=4, amp=0.2))
    rf.red_light.append(wobble_line(fx - 38, 168, fx + 38, 168, step=10, amp=0.3))
    rf.red.append(wobble_arch(fx, GROUND_Y, 20, 32, amp=0.4))
    rf.red_light.append(wobble_arch(fx, GROUND_Y, 14, 29, amp=0.3))
    rf.red_hatch.append(hatch_rect(fx - 100, 178, fx - 44, GROUND_Y - 4, spacing=7))
    rf.red_hatch.append(hatch_rect(fx + 44, 178, fx + 100, GROUND_Y - 4, spacing=7))
    finalize_seg(rf)
    segments.append(rf)

    # 7. Jama Masjid (w=300, cx=150) — Triple marble onion domes + twin striped minarets
    jm = Seg("jama_masjid", 300, "jama masjid", 38, 262)
    jx = 150
    # Stepped plinth arcade
    jm.red.append(wobble_poly([(jx - 108, GROUND_Y), (jx - 108, 208), (jx + 108, 208), (jx + 108, GROUND_Y)], step=12, amp=0.45))
    for ax in range(jx - 84, jx + 88, 28):
        jm.red_light.append(wobble_arch(ax, GROUND_Y, 7, 11, amp=0.3))
    # Courtyard colonnade wings
    jm.red.append(wobble_poly([(jx - 94, 208), (jx - 94, 174), (jx - 32, 174), (jx - 32, 208)], step=10, amp=0.4))
    jm.red.append(wobble_poly([(jx + 32, 208), (jx + 32, 174), (jx + 94, 174), (jx + 94, 208)], step=10, amp=0.4))
    for ax in (jx - 74, jx - 50, jx + 50, jx + 74):
        jm.red.append(wobble_arch(ax, 208, 8, 16, amp=0.3))
    # Flanking domes
    for dx_m in (jx - 56, jx + 56):
        jm.red.append(wobble_poly([(dx_m - 17, 174), (dx_m - 17, 164), (dx_m + 17, 164), (dx_m + 17, 174)], step=6, amp=0.3))
        jm.red.append(wobble_arch(dx_m, 164, 17, 3, amp=0.35))
        jm.red.append(wobble_line(dx_m, 144, dx_m, 134, step=4, amp=0.2))
    # Grand central iwan
    jm.red.append(wobble_poly([(jx - 32, 208), (jx - 32, 144), (jx + 32, 144), (jx + 32, 208)], step=10, amp=0.45))
    jm.red.append(wobble_arch(jx, 208, 21, 32, amp=0.4))
    jm.red_light.append(wobble_arch(jx, 208, 15, 28, amp=0.3))
    for gx in (jx - 32, jx + 32):
        jm.red_light.append(wobble_line(gx, 144, gx, 132, step=4, amp=0.2))
    # Central main dome
    jm.red.append(wobble_poly([(jx - 25, 144), (jx - 25, 135), (jx + 25, 135), (jx + 25, 144)], step=8, amp=0.3))
    jm.red.append(wobble_arch(jx, 135, 25, 4, amp=0.4))
    jm.red.append(wobble_line(jx, 106, jx, 95, step=4, amp=0.2))
    # Twin outer minarets
    for mx in (jx - 102, jx + 102):
        jm.red.append(wobble_line(mx - 6, 208, mx - 4, 116, step=10, amp=0.35))
        jm.red.append(wobble_line(mx + 6, 208, mx + 4, 116, step=10, amp=0.35))
        jm.red_light.append(wobble_line(mx, 208, mx, 116, step=12, amp=0.25))
        for by_m, bw_m in [(182, 7), (158, 6), (134, 5.5)]:
            jm.red.append(wobble_line(mx - bw_m, by_m, mx + bw_m, by_m, step=5, amp=0.2))
        jm.red_light.append(wobble_line(mx - 4, 116, mx - 4, 108, step=4, amp=0.2))
        jm.red_light.append(wobble_line(mx + 4, 116, mx + 4, 108, step=4, amp=0.2))
        jm.red.append(wobble_arch(mx, 108, 5, 1, amp=0.25))
        jm.red.append(wobble_line(mx, 102, mx, 95, step=3, amp=0.15))
    jm.red_hatch.append(hatch_rect(jx - 30, 148, jx - 20, 204, spacing=6))
    jm.red_hatch.append(hatch_rect(jx + 20, 148, jx + 30, 204, spacing=6))
    finalize_seg(jm)
    segments.append(jm)

    # 8. Jantar Mantar / Samrat Yantra (w=240, cx=120)
    jnt = Seg("jantar_mantar", 240, "jantar mantar", 34, 206)
    sx = 120
    # Terraced astronomical stone deck base
    jnt.red.append(wobble_poly([(sx - 82, GROUND_Y), (sx - 82, 222), (sx + 82, 222), (sx + 82, GROUND_Y)], step=12, amp=0.4))
    # Giant Samrat Yantra right-triangle gnomon ascending to apex at sx+22, y=102
    jnt.red.append(wobble_poly([(sx - 66, 222), (sx + 16, 104), (sx + 28, 104), (sx + 28, 222)], step=10, amp=0.45))
    # Stepped staircase notches on inclined spine
    for k in range(1, 10):
        t = k / 10.0
        px_s = (sx - 66) + t * 82
        py_s = 222 - t * 118
        jnt.red_light.append(wobble_line(px_s - 4, py_s + 2, px_s + 2, py_s + 2, step=4, amp=0.2))
    # Rooftop observatory lantern pavilion at apex
    jnt.red.append(wobble_poly([(sx + 17, 104), (sx + 17, 96), (sx + 27, 96), (sx + 27, 104)], step=5, amp=0.25))
    jnt.red.append(wobble_arch(sx + 22, 96, 5, 1, amp=0.25))
    # Sweeping stone quadrant arcs left & right
    # Right quadrant bowl
    pts_qr = [(sx + 28, 210)]
    for k in range(1, 13):
        a = k / 12.0
        qx_r = sx + 28 + a * 48
        qy_r = 210 - math.sin(a * math.pi * 0.5) * 32
        pts_qr.append((qx_r, qy_r))
    pts_qr.append((sx + 76, 222))
    jnt.red.append(wobble_poly(pts_qr, step=8, amp=0.35))
    jnt.red_light.append(wobble_line(sx + 52, 222, sx + 52, 192, step=6, amp=0.25))
    # Left quadrant arc + arched gnomon underpass
    pts_ql = [(sx - 76, 192)]
    for k in range(1, 10):
        a = k / 9.0
        qx_l = sx - 76 + a * 38
        qy_l = 192 + math.sin(a * math.pi * 0.5) * 30
        pts_ql.append((qx_l, qy_l))
    jnt.red.append(wobble_poly([(sx - 76, 222)] + pts_ql, step=8, amp=0.35))
    jnt.red.append(wobble_arch(sx + 2, 222, 12, 16, amp=0.35))
    jnt.red_light.append(wobble_arch(sx - 24, 222, 8, 10, amp=0.25))
    jnt.red_hatch.append(hatch_rect(sx - 4, 146, sx + 24, 218, spacing=6.5))
    finalize_seg(jnt)
    segments.append(jnt)

    # 9. Signature Bridge (w=360, cx=180) — Asymmetrical inclined pylon & stay cables
    sb = Seg("signature_bridge", 360, "signature bridge", 54, 310)
    bx = 180
    # Concrete river anchor piers
    sb.red.append(wobble_poly([(bx - 96, GROUND_Y), (bx - 96, 206), (bx - 50, 206), (bx - 50, GROUND_Y)], step=8, amp=0.4))
    sb.red_hatch.append(hatch_rect(bx - 93, 209, bx - 53, GROUND_Y - 2, spacing=6))
    # Left & right curved pylon ribs leaning right-upward (apex at y=92 for clean sky clearance)
    left_rib = [(bx - 92, 206), (bx - 52, 174), (bx - 10, 140), (bx + 36, 112), (bx + 74, 92)]
    right_rib = [(bx - 54, 206), (bx - 24, 174), (bx + 12, 140), (bx + 50, 114), (bx + 74, 92)]
    sb.red.append(wobble_poly(left_rib, step=10, amp=0.4))
    sb.red.append(wobble_poly(right_rib, step=10, amp=0.4))
    # Cross-brace struts & viewing skybox near pylon bend
    for i in range(1, 4):
        sb.red_light.append(wobble_line(left_rib[i][0], left_rib[i][1], right_rib[i][0], right_rib[i][1], step=6, amp=0.25))
    sb.red.append(wobble_poly([(bx + 26, 120), (bx + 36, 112), (bx + 55, 108), (bx + 51, 118)], closed=True, step=6, amp=0.3))
    # Forward-fan harp stay cables
    for k in range(9):
        t = k / 8.0
        anc_y = 120 - t * 26
        anc_x = (bx + 18) + t * 52
        deck_x = bx + 8 + k * 14.5
        sb.red_light.append(wobble_line(anc_x, anc_y, deck_x, GROUND_Y - 12, step=14, amp=0.25))
    # Back-stay tension cables
    for k in range(5):
        t = k / 4.0
        anc_x = (bx + 24) + t * 42
        anc_y = 118 - t * 22
        deck_x = (bx - 122) + k * 8
        sb.red_light.append(wobble_line(anc_x, anc_y, deck_x, GROUND_Y - 12, step=14, amp=0.25))
    finalize_seg(sb)
    segments.append(sb)

    # 10. Purana Qila & Sher Mandal (w=240, cx=120)
    pq = Seg("purana_qila", 240, "purana qila", 32, 208)
    px = 120
    # Qila-i-Kuhna mosque dome peaking behind left rampart
    pq.red.append(wobble_poly([(px - 66, 186), (px - 66, 158), (px - 22, 158), (px - 22, 186)], step=8, amp=0.35))
    pq.red.append(wobble_arch(px - 44, 158, 17, 3, amp=0.35))
    pq.red.append(wobble_line(px - 44, 138, px - 44, 129, step=4, amp=0.2))
    # Sher Mandal 2-storey octagonal pavilion behind right rampart
    pq.red.append(wobble_poly([(px + 4, 186), (px + 4, 140), (px + 48, 140), (px + 48, 186)], step=8, amp=0.4))
    pq.red_light.append(wobble_line(px + 18, 186, px + 18, 140, step=8, amp=0.25))
    pq.red_light.append(wobble_line(px + 34, 186, px + 34, 140, step=8, amp=0.25))
    pq.red.append(wobble_line(px - 1, 140, px + 53, 140, step=8, amp=0.3))
    pq.red_light.append(wobble_line(px + 14, 140, px + 14, 126, step=5, amp=0.2))
    pq.red_light.append(wobble_line(px + 38, 140, px + 38, 126, step=5, amp=0.2))
    pq.red.append(wobble_arch(px + 26, 126, 14, 1, amp=0.3))
    pq.red.append(wobble_line(px + 26, 111, px + 26, 102, step=4, amp=0.2))
    # Battered fortress rampart wall & flanking circular bastions
    pq.red.append(wobble_poly([(px - 84, GROUND_Y), (px - 78, 186), (px + 78, 186), (px + 84, GROUND_Y)], step=12, amp=0.45))
    for mx in range(px - 76, px + 76, 11):
        pq.red.append(wobble_poly([(mx, 186), (mx, 178), (mx + 6, 178), (mx + 6, 186)], step=4, amp=0.25))
    pq.red_light.append(wobble_line(px - 60, GROUND_Y, px - 58, 186, step=8, amp=0.3))
    pq.red_light.append(wobble_line(px + 60, GROUND_Y, px + 58, 186, step=8, amp=0.3))
    pq.red.append(wobble_arch(px - 18, GROUND_Y, 15, 22, amp=0.35))
    pq.red_hatch.append(hatch_rect(px - 56, 190, px - 36, GROUND_Y - 3, spacing=6))
    pq.red_hatch.append(hatch_rect(px + 4, 144, px + 16, 184, spacing=5.5))
    finalize_seg(pq)
    segments.append(pq)

    # 11. Agrasen ki Baoli (w=240, cx=120) — Sunken arched terraces & geometric stepwell flights
    bl = Seg("baoli", 240, "agrasen ki baoli", 40, 200)
    bx = 120
    # Left & right terraced niche gallery walls
    bl.red.append(wobble_poly([(bx - 76, GROUND_Y), (bx - 76, 158), (bx - 34, 158), (bx - 34, GROUND_Y)], step=10, amp=0.4))
    bl.red.append(wobble_poly([(bx + 34, GROUND_Y), (bx + 34, 158), (bx + 76, 158), (bx + 76, GROUND_Y)], step=10, amp=0.4))
    # Stepped parapet crests & top bridge transom
    bl.red.append(wobble_poly([(bx - 78, 158), (bx - 78, 151), (bx - 32, 151), (bx - 32, 158)], step=8, amp=0.3))
    bl.red.append(wobble_poly([(bx + 32, 158), (bx + 32, 151), (bx + 78, 151), (bx + 78, 158)], step=8, amp=0.3))
    # Arched alcove bays on both tiers
    for wing_x in (bx - 64, bx - 46, bx + 46, bx + 64):
        bl.red.append(wobble_arch(wing_x, 192, 6, 14, amp=0.3))
        bl.red.append(wobble_arch(wing_x, GROUND_Y, 6, 15, amp=0.3))
    # Center crisscrossing descending V-step flights
    for tier_y in (166, 186, 206):
        bl.red.append(wobble_line(bx - 34, tier_y, bx, tier_y + 18, step=6, amp=0.25))
        bl.red.append(wobble_line(bx + 34, tier_y, bx, tier_y + 18, step=6, amp=0.25))
        bl.red_light.append(wobble_line(bx - 34, tier_y + 18, bx + 34, tier_y + 18, step=10, amp=0.25))
    # Deep central arched cistern portal
    bl.red.append(wobble_arch(bx, GROUND_Y, 13, 18, amp=0.35))
    bl.red_hatch.append(hatch_rect(bx - 12, 210, bx + 12, GROUND_Y - 2, spacing=5))
    bl.red_hatch.append(hatch_rect(bx - 74, 160, bx - 68, 228, spacing=6))
    finalize_seg(bl)
    segments.append(bl)

    # 12. Raisina Hill / Rashtrapati Bhavan (w=300, cx=150)
    rs = Seg("rashtrapati", 300, "raisina hill", 34, 266)
    rx = 150
    # Broad horizontal sandstone colonnade wings
    rs.red.append(wobble_poly([(rx - 112, GROUND_Y), (rx - 112, 176), (rx + 112, 176), (rx + 112, GROUND_Y)], step=12, amp=0.45))
    rs.red.append(wobble_line(rx - 114, 170, rx + 114, 170, step=14, amp=0.35))
    for col_x in list(range(rx - 102, rx - 38, 16)) + list(range(rx + 46, rx + 110, 16)):
        rs.red_light.append(wobble_line(col_x, 176, col_x, GROUND_Y, step=10, amp=0.25))
    # Jaipur Column obelisk in left forecourt
    rs.red.append(wobble_poly([(rx - 88, GROUND_Y), (rx - 87, 138), (rx - 83, 138), (rx - 82, GROUND_Y)], step=10, amp=0.3))
    rs.red.append(wobble_line(rx - 85, 138, rx - 85, 128, step=4, amp=0.2))
    # Central classical portico + pediment + raised copper dome
    rs.red.append(wobble_poly([(rx - 38, GROUND_Y), (rx - 38, 160), (rx + 38, 160), (rx + 38, GROUND_Y)], step=10, amp=0.4))
    rs.red.append(wobble_poly([(rx - 40, 160), (rx, 146), (rx + 40, 160)], step=10, amp=0.35))
    for px_c in (rx - 26, rx - 9, rx + 9, rx + 26):
        rs.red_light.append(wobble_line(px_c, 160, px_c, GROUND_Y, step=10, amp=0.25))
    # Circular drum + chhajja cornice + dome
    rs.red.append(wobble_poly([(rx - 24, 150), (rx - 24, 132), (rx + 24, 132), (rx + 24, 150)], step=8, amp=0.35))
    rs.red.append(wobble_line(rx - 29, 132, rx + 29, 132, step=8, amp=0.3))
    rs.red.append(wobble_arch(rx, 132, 23, 3, amp=0.4))
    rs.red.append(wobble_line(rx, 106, rx, 92, step=5, amp=0.25))
    rs.red_hatch.append(hatch_rect(rx - 108, 180, rx - 42, GROUND_Y - 3, spacing=8))
    rs.red_hatch.append(hatch_rect(rx + 42, 180, rx + 108, GROUND_Y - 3, spacing=8))
    finalize_seg(rs)
    segments.append(rs)

    # 13. Hauz Khas Lakeside Pavilion (w=240, cx=120)
    hk = Seg("hauz_khas", 240, "hauz khas", 34, 206)
    kx = 120
    # Two-storey open madrasa stone loggia on left-center
    hk.red.append(wobble_poly([(kx - 82, GROUND_Y), (kx - 82, 176), (kx + 26, 176), (kx + 26, GROUND_Y)], step=10, amp=0.4))
    hk.red.append(wobble_line(kx - 84, 204, kx + 26, 204, step=10, amp=0.35))
    for ax in (kx - 66, kx - 40, kx - 14, kx + 10):
        hk.red.append(wobble_arch(ax, GROUND_Y, 8, 12, amp=0.3))
        hk.red.append(wobble_arch(ax, 204, 8, 12, amp=0.3))
    # Two asymmetric rooftop chhatris above loggia
    for cx_k, dy in ((kx - 52, 158), (kx - 6, 160)):
        hk.red_light.append(wobble_line(cx_k - 7, 176, cx_k - 7, dy, step=5, amp=0.2))
        hk.red_light.append(wobble_line(cx_k + 7, 176, cx_k + 7, dy, step=5, amp=0.2))
        hk.red.append(wobble_arch(cx_k, dy, 9, 1, amp=0.3))
        hk.red_light.append(wobble_line(cx_k, dy - 9, cx_k, dy - 16, step=4, amp=0.2))
    # Firoz Shah tomb square block & wide octagonal dome on right
    hk.red.append(wobble_poly([(kx + 26, GROUND_Y), (kx + 26, 158), (kx + 82, 158), (kx + 82, GROUND_Y)], step=10, amp=0.45))
    hk.red.append(wobble_arch(kx + 54, GROUND_Y, 13, 24, amp=0.35))
    hk.red.append(wobble_poly([(kx + 32, 158), (kx + 32, 146), (kx + 76, 146), (kx + 76, 158)], step=8, amp=0.3))
    hk.red.append(wobble_arch(kx + 54, 146, 21, 3, amp=0.4))
    hk.red.append(wobble_line(kx + 54, 122, kx + 54, 110, step=4, amp=0.2))
    hk.red_hatch.append(hatch_rect(kx + 28, 162, kx + 39, GROUND_Y - 2, spacing=6))
    finalize_seg(hk)
    segments.append(hk)

    # 14. Connaught Place Georgian Colonnade (w=300, cx=150)
    cp = Seg("connaught", 300, "connaught place", 36, 264)
    cx_p = 150
    # Outer white-colonial curved colonnade wings
    cp.red.append(wobble_poly([(cx_p - 110, GROUND_Y), (cx_p - 110, 166), (cx_p + 110, 166), (cx_p + 110, GROUND_Y)], step=12, amp=0.45))
    cp.red.append(wobble_line(cx_p - 112, 158, cx_p + 112, 158, step=14, amp=0.35))
    for bx_c in range(cx_p - 106, cx_p + 108, 10):
        cp.red_light.append(wobble_line(bx_c, 158, bx_c, 166, step=4, amp=0.2))
    # Central classical pedimented portico
    cp.red.append(wobble_poly([(cx_p - 26, GROUND_Y), (cx_p - 26, 152), (cx_p + 26, 152), (cx_p + 26, GROUND_Y)], step=10, amp=0.4))
    cp.red.append(wobble_poly([(cx_p - 28, 152), (cx_p, 136), (cx_p + 28, 152)], step=8, amp=0.35))
    cp.red.append(wobble_arch(cx_p, GROUND_Y, 12, 34, amp=0.35))
    # 8 rhythmic veranda arches on Tuscan pillars
    for ax in (cx_p - 94, cx_p - 70, cx_p - 46, cx_p + 46, cx_p + 70, cx_p + 94):
        cp.red.append(wobble_arch(ax, GROUND_Y, 9, 34, amp=0.35))
        cp.red_hatch.append(hatch_rect(ax - 7, 198, ax + 7, GROUND_Y - 2, spacing=5.5))
    cp.red_light.append(wobble_line(cx_p - 110, 174, cx_p + 110, 174, step=14, amp=0.3))
    finalize_seg(cp)
    segments.append(cp)

    # Seamless Water Ripples & Sailboats (2880px parallax loop)
    water_paths = []
    water_boats = []
    sky_drift_clouds = []
    sky_drift_birds = []

    for row_y in (250, 255, 260, 266, 272):
        x = rng.randint(6, 24)
        while x < TILE_W - 20:
            seg_len = rng.randint(18, 52)
            gap = rng.randint(12, 34)
            water_paths.append(wobble_line(x, row_y, min(TILE_W - 6, x + seg_len), row_y, step=10, amp=0.45))
            x += seg_len + gap

    for idx_b, (bx_w, by_w, sc) in enumerate([
        (165, 262, 1.0), (508, 265, 0.95), (972, 261, 1.05),
        (1580, 263, 1.0), (2010, 266, 0.92), (2490, 261, 1.05),
    ]):
        b_paths = [
            wobble_poly([(bx_w - 10 * sc, by_w), (bx_w + 10 * sc, by_w), (bx_w + 6 * sc, by_w + 4 * sc), (bx_w - 6 * sc, by_w + 4 * sc)], closed=True, step=6, amp=0.25),
            wobble_line(bx_w, by_w, bx_w, by_w - 14 * sc, step=6, amp=0.2),
            wobble_poly([(bx_w, by_w - 13 * sc), (bx_w + 8 * sc, by_w - 2 * sc), (bx_w, by_w - 2 * sc)], closed=True, step=6, amp=0.25),
        ]
        water_boats.append(f'<g class="yamuna-boat" style="transform-origin:{bx_w}px {by_w}px;animation-delay:{-(idx_b * 1.1):.1f}s">{"".join(f"<path d=\"{p}\"/>" for p in b_paths)}</g>')

    birds = [
        (412, 94, 1.0), (434, 85, 0.85), (456, 98, 0.95), (932, 88, 0.8),
        (1580, 92, 0.95), (1604, 83, 0.82), (2040, 89, 0.9), (2460, 96, 0.85), (2482, 86, 0.75),
    ]
    for bx_d, by_d, sc in birds:
        s = 6.5 * sc
        sky_drift_birds.append(f"M{bx_d - s:.1f} {by_d:.1f}q{s * 0.5:.1f} {-4.5 * sc:.1f} {s:.1f} 0q{s * 0.5:.1f} {-4.5 * sc:.1f} {s:.1f} 0")

    for cx_c, cy_c, cw in [(320, 74, 44), (820, 72, 52), (1380, 78, 38), (1860, 73, 48), (2340, 76, 42), (2740, 72, 46)]:
        sky_drift_clouds.append(wobble_line(cx_c, cy_c, cx_c + cw, cy_c, step=10, amp=0.8))
        sky_drift_clouds.append(wobble_line(cx_c + 8, cy_c + 4, cx_c + cw - 10, cy_c + 4, step=10, amp=0.6))

    kite_paths = [
        wobble_poly([(1296, 74), (1314, 89), (1296, 104), (1278, 89)], closed=True, step=8, amp=0.35),
        wobble_line(1296, 74, 1296, 104, step=8, amp=0.2),
        wobble_line(1278, 89, 1314, 89, step=8, amp=0.2),
    ]
    kite_tail = "M1296 104c4 28 6 58-10 106"

    spring_petals = []
    for i in range(22):
        px_p = 55 + i * 62 + rng.randint(-14, 14)
        py_p = 78 + (i * 41) % 120
        ang = rng.uniform(-35, 35)
        rad = math.radians(ang)
        dx, dy = 3.8 * math.cos(rad), 3.8 * math.sin(rad)
        nx, ny = -1.9 * math.sin(rad), 1.9 * math.cos(rad)
        d = f"M{px_p - dx:.1f} {py_p - dy:.1f}Q{px_p + nx:.1f} {py_p + ny:.1f} {px_p + dx:.1f} {py_p + dy:.1f}Q{px_p - nx:.1f} {py_p - ny:.1f} {px_p - dx:.1f} {py_p - dy:.1f}Z"
        cls = "illus-red" if i % 3 == 0 else ("illus-amber" if i % 3 == 1 else "illus-gold")
        spring_petals.append(f'<path class="{cls} petal-fill" d="{d}"/>')

    summer_rays = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        r_outer = 32 if k % 2 == 0 else 28
        x1 = 132 + 23 * math.cos(a)
        y1 = 100 + 23 * math.sin(a)
        x2 = 132 + r_outer * math.cos(a)
        y2 = 100 + r_outer * math.sin(a)
        summer_rays.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"/>')

    summer_shimmer = []
    for i in range(12):
        sx_s = 110 + i * 112 + rng.randint(-18, 18)
        sy_s = 92 + (i * 37) % 105
        summer_shimmer.append(f'<circle class="illus-gold" fill="var(--illus-gold)" fill-opacity=".42" cx="{sx_s}" cy="{sy_s}" r="1.25"/>')
    for hx, hy, hw in [(180, 174, 42), (485, 166, 50), (745, 170, 48), (945, 164, 44), (1180, 172, 46)]:
        summer_shimmer.append(f'<path class="illus-amber" stroke-opacity=".28" stroke-width=".9" d="M{hx} {hy}q{hw*0.25:.1f} -3.5 {hw*0.5:.1f} 0t{hw*0.5:.1f} 0"/>')

    rain_a = []
    rain_b = []
    for i in range(40):
        rx_r = 35 + i * 35 + rng.randint(-9, 9)
        ry_r = 72 + (i * 41) % 142
        ln = rng.randint(15, 24)
        seg_r = f'<path d="M{rx_r} {ry_r}l{-ln*0.26:.1f} {ln:.1f}"/>'
        if i % 2 == 0:
            rain_a.append(seg_r)
        else:
            rain_b.append(seg_r)
    monsoon_wisps = [
        wobble_line(150, 82, 240, 82, step=16, amp=0.9),
        wobble_line(490, 80, 585, 80, step=16, amp=0.9),
        wobble_line(835, 84, 935, 84, step=16, amp=0.9),
        wobble_line(1150, 81, 1255, 81, step=16, amp=0.9),
    ]

    autumn_leaves = []
    for i in range(18):
        lx_f = 60 + i * 78 + rng.randint(-18, 18)
        ly_f = 78 + (i * 43) % 118
        ang = rng.uniform(-40, 40)
        rad = math.radians(ang)
        dx, dy = 5.4 * math.cos(rad), 5.4 * math.sin(rad)
        nx, ny = -2.4 * math.sin(rad), 2.4 * math.cos(rad)
        d = f"M{lx_f - dx:.1f} {ly_f - dy:.1f}Q{lx_f + nx:.1f} {ly_f + ny:.1f} {lx_f + dx:.1f} {ly_f + dy:.1f}Q{lx_f - nx:.1f} {ly_f - ny:.1f} {lx_f - dx:.1f} {ly_f - dy:.1f}Z"
        cls = "illus-gold" if i % 2 == 0 else "illus-amber"
        autumn_leaves.append(f'<path class="{cls} leaf-fill" d="{d}"/>')

    mist_lines = [
        wobble_line(140, 241, 380, 241, step=20, amp=0.5),
        wobble_line(495, 243, 710, 243, step=20, amp=0.5),
        wobble_line(750, 240, 945, 240, step=20, amp=0.5),
        wobble_line(1030, 242, 1290, 242, step=20, amp=0.5),
    ]

    snow_a = []
    snow_b = []
    for i in range(28):
        sx_n = 36 + i * 51 + rng.randint(-12, 12)
        sy_n = 70 + (i * 43) % 138
        sr_n = 1.15 + (i % 3) * 0.45
        dot = f'<circle cx="{sx_n}" cy="{sy_n}" r="{sr_n:.2f}"/>'
        if i % 2 == 0:
            snow_a.append(dot)
        else:
            snow_b.append(dot)

    dust_streaks = []
    for i in range(18):
        dx_d = 45 + i * 76 + rng.randint(-14, 14)
        dy_d = 88 + (i * 37) % 130
        dw_d = rng.randint(18, 42)
        dust_streaks.append(wobble_line(dx_d, dy_d, dx_d + dw_d, dy_d + rng.uniform(-1.5, 1.5), step=10, amp=0.5))

    biolum_motes = []
    for i in range(18):
        bx_m = 52 + i * 78 + rng.randint(-16, 16)
        by_m = 82 + (i * 47) % 142
        br_m = 1.2 + (i % 3) * 0.55
        cls_m = "illus-gold" if i % 2 == 0 else "illus-water"
        biolum_motes.append(f'<circle class="biolum-mote {cls_m}" style="animation-delay:{-(i * 0.55):.2f}s" cx="{bx_m}" cy="{by_m}" r="{br_m:.2f}"/>')

    night_stars = []
    star_coords = [
        (58, 74, 0.9), (96, 86, 0.7), (192, 72, 1.05), (268, 82, 0.75), (344, 70, 0.9),
        (430, 88, 0.8), (518, 73, 1.0), (612, 80, 0.7), (702, 71, 0.95), (795, 84, 0.75),
        (884, 74, 1.05), (966, 88, 0.7), (1054, 72, 0.9), (1140, 80, 0.85), (1222, 73, 1.0),
        (1312, 70, 0.75), (1388, 83, 0.95),
    ]
    for i, (sx, sy, sr) in enumerate(star_coords):
        night_stars.append(f'<circle class="night-star" style="animation-delay:{-(i * 0.7):.1f}s" cx="{sx}" cy="{sy}" r="{sr:.2f}"/>')

    seg_defs = "\n".join(seg_to_svg(s) for s in segments)
    segments_meta = {}
    for s in segments:
        entry = {"w": s.w}
        if s.name:
            entry["name"] = s.name
            entry["a"] = s.mon_a
            entry["b"] = s.mon_b
        segments_meta[s.id] = entry

    svg_parts = [
        '<svg id="horizon-svg" viewBox="0 62 1440 214" preserveAspectRatio="xMidYMax slice" role="presentation">',
        '  <defs id="static-defs">',
        '    <linearGradient id="headlamp-grad" x1="0%" y1="50%" x2="100%" y2="50%">',
        '      <stop offset="0%" stop-color="var(--illus-gold)" stop-opacity="0.30"/>',
        '      <stop offset="100%" stop-color="var(--illus-gold)" stop-opacity="0"/>',
        '    </linearGradient>',
        '    <g id="sky-tile">',
        f'      <g class="illus-ink" stroke-width="1.05" stroke-opacity=".62">{"".join(f"<path d=\"{p}\"/>" for p in sky_drift_birds)}</g>',
        f'      <g class="illus-amber" stroke-width=".75" stroke-opacity=".28">{"".join(f"<path d=\"{p}\"/>" for p in sky_drift_clouds)}</g>',
        '    </g>',
        seg_defs,
        '    <g id="water-tile">',
        f'      <g class="illus-water" stroke-width="1.15" stroke-opacity=".85">{"".join(f"<path d=\"{p}\"/>" for p in water_paths)}{"".join(water_boats)}</g>',
        '    </g>',
        '  </defs>',
        '  <defs id="biome-defs"></defs>',
        '  <g fill="none" stroke-linecap="round" stroke-linejoin="round">',
        '    <g id="sky-layer">',
        '      <g id="delhi-sky">',
        '        <g class="sun-group" id="sun-group">',
        '          <circle class="illus-gold sun-core" cx="132" cy="100" r="17" stroke-width="1.2"/>',
        '          <circle class="illus-amber sun-halo" cx="132" cy="100" r="22" stroke-width=".75" stroke-dasharray="3 6"/>',
        f'          <g class="wx wx-summer wx-summer-rays illus-gold" stroke-width="1.1">{"".join(summer_rays)}</g>',
        '        </g>',
        '        <g class="night-sky" id="night-sky">',
        '          <path class="illus-gold moon-crescent" d="M138.3 86.4A15 15 0 1 0 145.0 107.5A12.5 12.5 0 1 1 138.3 86.4Z" stroke-width="1.2"/>',
        f'          <g class="night-stars" stroke="none">{"".join(night_stars)}</g>',
        '        </g>',
        '        <g id="sky-track"><use href="#sky-tile"/><use href="#sky-tile" x="2880"/></g>',
        '        <g class="kite" id="kite">',
        f'          <g class="illus-amber" stroke-width="1.2">{"".join(f"<path d=\"{p}\"/>" for p in kite_paths)}</g>',
        f'          <path class="illus-ink" d="{kite_tail}" stroke-width=".75" stroke-opacity=".45"/>',
        '        </g>',
        '      </g>',
        '      <g id="biome-sky"></g>',
        '    </g>',
        '    <g id="bg-parallax" opacity="0.25"></g>',
        '    <g id="world-track"></g>',
        '    <path id="terrain-fill" fill="var(--paper)" stroke="none"/>',
        '    <path id="terrain-line" class="illus-red" fill="none" stroke-width="1.4" stroke-linecap="round"/>',
        '    <g id="water-band">',
        '      <path id="biome-water-surface" class="illus-water water-surface" stroke-width="1.2" opacity="0" d="M0 242 Q360 240 720 242 T1440 242"/>',
        '      <g id="water-track"><use href="#water-tile"/><use href="#water-tile" x="2880"/></g>',
        '    </g>',
        '    <g id="fx-layer" pointer-events="none"></g>',
        f'    <g class="wx wx-summer"><g class="summer-rise">{"".join(summer_shimmer)}</g></g>',
        f'    <g class="wx wx-mist illus-water" stroke-width="1" stroke-dasharray="14 10">{"".join(f"<path d=\"{p}\"/>" for p in mist_lines)}</g>',
        f'    <g class="wx wx-spring"><g class="petal-drift">{"".join(spring_petals)}</g></g>',
        f'    <g class="wx wx-autumn"><g class="leaf-drift">{"".join(autumn_leaves)}</g></g>',
        f'    <g class="wx wx-monsoon illus-water" stroke-width="1.0"><g stroke-opacity=".34" stroke-width="1.3">{"".join(f"<path d=\"{p}\"/>" for p in monsoon_wisps)}</g><g class="rain-a">{"".join(rain_a)}</g><g class="rain-b">{"".join(rain_b)}</g></g>',
        f'    <g class="wx wx-snow" stroke="none"><g class="snow-a">{"".join(snow_a)}</g><g class="snow-b">{"".join(snow_b)}</g></g>',
        f'    <g class="wx wx-dust illus-amber" stroke-width=".95" stroke-opacity=".46"><g class="dust-drift">{"".join(f"<path d=\"{p}\"/>" for p in dust_streaks)}</g></g>',
        f'    <g class="wx wx-biolum" stroke="none">{"".join(biolum_motes)}</g>',
        '    <g id="ripples"></g>',
    ]
    rx_runner = 556
    ry_runner = GROUND_Y - 12
    svg_parts.append(f'''    <g class="runner" id="runner" transform="translate({rx_runner} {ry_runner})">
      <g id="runner-tilt" class="illus-ink" stroke-width="1.5" fill="none">
        <path id="headlamp" class="headlamp-cone" d="M10 -12 L154 -38 L154 8 Z" fill="url(#headlamp-grad)" stroke="none"/>
        <g id="vehicle-body">
          <g id="wheel-back" transform="translate(-7 -6)">
            <circle cx="0" cy="0" r="5"/>
            <path d="M0 0L4.6 0M0 0L-2.3 3.98M0 0L-2.3 -3.98" stroke-width=".85" stroke-opacity=".65"/>
          </g>
          <g id="wheel-front" transform="translate(9 -6)">
            <circle cx="0" cy="0" r="5"/>
            <path d="M0 0L4.6 0M0 0L-2.3 3.98M0 0L-2.3 -3.98" stroke-width=".85" stroke-opacity=".65"/>
          </g>
          <path id="leg-back" d="M0-14L2.0 -11.4L-2.3 -8.6" stroke-opacity=".46"/>
          <path d="M-7-6 0-14h7l2 8M0-14l-2-4m9 4 2-3"/>
          <circle class="runner-head" cx="2" cy="-23" r="2.6"/>
          <path d="M2-20l-2 6M0-17l6-1"/>
          <path id="leg-front" d="M0-14L3.8 -10.3L1.3 -5.4"/>
        </g>
      </g>
    </g>''')
    svg_parts.append('  </g>')
    svg_parts.append('</svg>')
    return "\n".join(svg_parts), segments_meta

import json
svg_markup, segments_meta = build_svg()
segments_js = json.dumps(segments_meta, separators=(",", ":"))

WORLD_IDS = ["delhi", "himalayas", "coast", "nyc", "moon", "tokyo", "thar", "mariana"]
WORLD_WEATHERS = {
    "delhi": ["spring", "summer", "monsoon", "autumn"],
    "himalayas": ["clear", "mist", "snow", "autumn"],
    "coast": ["breeze", "sun", "monsoon", "mist"],
    "nyc": ["spring", "summer", "autumn", "snow"],
    "moon": ["earthshine", "solar", "eclipse", "night"],
    "tokyo": ["sakura", "summer", "autumn", "rain"],
    "thar": ["clear", "mirage", "dust", "night-wind"],
    "mariana": ["abyss", "vents", "biolum", "current"],
}
WORLD_LABELS = {
    "delhi": "New Delhi",
    "himalayas": "Himalayas",
    "coast": "Coast",
    "nyc": "NYC",
    "moon": "Moon",
    "tokyo": "Tokyo",
    "thar": "Thar",
    "mariana": "Mariana",
}

def _theme(paper, ink, muted, rule_rgb, sky, hor, red, gold, amber, sage, trunk, water, sun="0.85", badge_alpha="0.04", border_alpha="0.22", hover_alpha="0.06"):
    return {
        "--paper": paper,
        "--ink": ink,
        "--ink-muted": muted,
        "--rule": f"rgba({rule_rgb}, 0.25)",
        "--badge-bg": f"rgba({rule_rgb}, {badge_alpha})",
        "--badge-border": f"rgba({rule_rgb}, {border_alpha})",
        "--toggle-hover": f"rgba({rule_rgb}, {hover_alpha})",
        "--sky-glow": sky,
        "--horizon-glow": hor,
        "--illus-red": red,
        "--illus-gold": gold,
        "--illus-amber": amber,
        "--illus-sage": sage,
        "--illus-trunk": trunk,
        "--illus-water": water,
        "--illus-ink": ink,
        "--sun-opacity": sun,
    }

WORLD_THEMES = {
    "delhi": {
        "spring": {
            "light": _theme("#ffffff", "#191918", "#5a5955", "25, 25, 24", "rgba(222, 176, 56, 0.055)", "rgba(105, 155, 86, 0.045)", "#c84b31", "#deb038", "#dc7248", "#699b56", "#7d5a44", "#5892cb", "0.85"),
            "dark":  _theme("#0d0d0c", "#ece9e1", "#9d978c", "236, 233, 225", "rgba(236, 192, 84, 0.055)", "rgba(126, 181, 107, 0.045)", "#e06b50", "#ecc054", "#ea8861", "#7eb56b", "#9c7a62", "#70a8df", "0.85", "0.06", "0.22", "0.08"),
        },
        "summer": {
            "light": _theme("#fdf6e7", "#221c13", "#6e5f4a", "34, 28, 19", "rgba(230, 163, 24, 0.14)", "rgba(216, 95, 37, 0.09)", "#cf5628", "#e6a318", "#d85f25", "#939843", "#7d5a44", "#4b8dc9", "0.96", "0.04", "0.21", "0.06"),
            "dark":  _theme("#16110b", "#f4ead7", "#b09b7e", "244, 234, 215", "rgba(242, 183, 56, 0.11)", "rgba(234, 120, 70, 0.08)", "#ea7846", "#f2b738", "#e8743c", "#a7ab56", "#9c7a62", "#649fd8", "0.96", "0.06", "0.22", "0.08"),
        },
        "monsoon": {
            "light": _theme("#eef3f7", "#141c24", "#4f5f6e", "20, 28, 36", "rgba(58, 117, 173, 0.15)", "rgba(72, 125, 88, 0.08)", "#9f5244", "#8a9b68", "#7a8a6b", "#487d58", "#7d5a44", "#3a75ad", "0.28", "0.045", "0.21", "0.06"),
            "dark":  _theme("#0a1118", "#e2ebf3", "#8497aa", "226, 235, 243", "rgba(89, 149, 204, 0.13)", "rgba(95, 153, 112, 0.08)", "#bf7363", "#9fb07c", "#8c9b7c", "#5f9970", "#9c7a62", "#5995cc", "0.28", "0.06", "0.22", "0.08"),
        },
        "autumn": {
            "light": _theme("#faf1eb", "#221714", "#6e5750", "34, 23, 20", "rgba(217, 142, 38, 0.11)", "rgba(199, 83, 40, 0.09)", "#b8442a", "#d98e26", "#c75328", "#8c7b42", "#7d5a44", "#698eb3", "0.72", "0.04", "0.21", "0.06"),
            "dark":  _theme("#150e0c", "#f2e5df", "#ad9187", "242, 229, 223", "rgba(229, 163, 60, 0.10)", "rgba(217, 108, 62, 0.09)", "#d46246", "#e5a33c", "#d96c3e", "#a89554", "#9c7a62", "#799ec2", "0.72", "0.06", "0.22", "0.08"),
        },
    },
    "tokyo": {
        "sakura": {
            "light": _theme("#fff9fa", "#1e1619", "#69555c", "30, 22, 25", "rgba(200, 62, 99, 0.10)", "rgba(232, 128, 152, 0.08)", "#c83e63", "#cf9b42", "#d96b83", "#5f8c66", "#7a5b52", "#4b7ec9", "0.82"),
            "dark":  _theme("#110d10", "#f1e6eb", "#ab949e", "241, 230, 235", "rgba(232, 106, 138, 0.12)", "rgba(232, 106, 138, 0.07)", "#e86a8a", "#e5b85c", "#eb899f", "#7ab082", "#99786e", "#6da0e8", "0.82", "0.06", "0.22", "0.08"),
        },
        "summer": {
            "light": _theme("#fcfaf2", "#191916", "#5d5b51", "25, 25, 22", "rgba(224, 168, 46, 0.12)", "rgba(75, 126, 201, 0.07)", "#c83e63", "#dda22c", "#d96842", "#598c54", "#785c48", "#3d78c2", "0.94"),
            "dark":  _theme("#11110e", "#ece9df", "#a19c8e", "236, 233, 223", "rgba(232, 184, 72, 0.10)", "rgba(102, 156, 228, 0.08)", "#e66384", "#ecc054", "#ea835c", "#7cb076", "#967862", "#669ee6", "0.94", "0.06", "0.22", "0.08"),
        },
        "autumn": {
            "light": _theme("#faf2ec", "#211714", "#6b544d", "33, 23, 20", "rgba(214, 118, 44, 0.11)", "rgba(184, 62, 54, 0.09)", "#b83c34", "#d68c28", "#cc5b2e", "#7d7a42", "#755342", "#5d84ad", "0.74"),
            "dark":  _theme("#140e0c", "#f0e4de", "#ab9087", "240, 228, 222", "rgba(226, 146, 56, 0.11)", "rgba(218, 94, 72, 0.09)", "#dc5f56", "#e6a444", "#de7446", "#9c9656", "#94705d", "#749bc4", "0.74", "0.06", "0.22", "0.08"),
        },
        "rain": {
            "light": _theme("#edf2f7", "#141c24", "#4d5e6e", "20, 28, 36", "rgba(58, 117, 173, 0.15)", "rgba(200, 62, 99, 0.07)", "#b54868", "#7d96b0", "#6c84a2", "#4c7d6e", "#635a58", "#3a75ad", "0.26"),
            "dark":  _theme("#0a1018", "#e2ebf3", "#8599ad", "226, 235, 243", "rgba(92, 156, 218, 0.14)", "rgba(232, 106, 138, 0.08)", "#e26e8e", "#9cb4cf", "#829cb8", "#659c8c", "#857a77", "#5ea0de", "0.26", "0.06", "0.22", "0.08"),
        },
    },
    "nyc": {
        "spring": {
            "light": _theme("#ffffff", "#191918", "#5a5955", "25, 25, 24", "rgba(105, 155, 86, 0.07)", "rgba(88, 146, 203, 0.06)", "#c84b31", "#cf9f34", "#d47044", "#5c8f52", "#7d5a44", "#4e86be", "0.84"),
            "dark":  _theme("#0d0d0c", "#ece9e1", "#9d978c", "236, 233, 225", "rgba(126, 181, 107, 0.07)", "rgba(112, 168, 223, 0.06)", "#e06b50", "#ecc054", "#ea8861", "#7eb56b", "#9c7a62", "#70a8df", "0.84", "0.06", "0.22", "0.08"),
        },
        "summer": {
            "light": _theme("#fdf8ec", "#211c14", "#6b5d49", "33, 28, 20", "rgba(226, 168, 38, 0.13)", "rgba(207, 94, 42, 0.08)", "#cf5e2a", "#df9e1e", "#d66832", "#7f8f46", "#7a5b44", "#4a84bc", "0.95"),
            "dark":  _theme("#15120c", "#f2e9d6", "#ab997d", "242, 233, 214", "rgba(240, 184, 58, 0.11)", "rgba(234, 128, 76, 0.08)", "#ea804c", "#f0b942", "#e47d48", "#98a65a", "#99785e", "#689fd4", "0.95", "0.06", "0.22", "0.08"),
        },
        "autumn": {
            "light": _theme("#faf2eb", "#221814", "#6d5750", "34, 24, 20", "rgba(217, 142, 38, 0.11)", "rgba(184, 68, 42, 0.09)", "#b8442a", "#d98e26", "#c75328", "#8a7842", "#785742", "#5d84aa", "0.74"),
            "dark":  _theme("#150f0c", "#f0e5de", "#aa9086", "240, 229, 222", "rgba(229, 163, 60, 0.10)", "rgba(216, 104, 75, 0.08)", "#d8684b", "#e5a33c", "#d96c3e", "#a59355", "#96745e", "#769cc2", "0.74", "0.06", "0.22", "0.08"),
        },
        "snow": {
            "light": _theme("#f1f5f9", "#161e27", "#4f6070", "22, 30, 39", "rgba(104, 145, 188, 0.13)", "rgba(70, 107, 145, 0.08)", "#a84f47", "#9ba7b5", "#8393a3", "#587b6f", "#695d56", "#466b91", "0.42"),
            "dark":  _theme("#0c1117", "#e4ecf3", "#8899aa", "228, 236, 243", "rgba(120, 168, 216, 0.12)", "rgba(100, 140, 180, 0.08)", "#cf766b", "#b2bfd0", "#95a7ba", "#729c8e", "#8a7c73", "#78a8d8", "0.42", "0.06", "0.22", "0.08"),
        },
    },
    "himalayas": {
        "clear": {
            "light": _theme("#f8fbfe", "#141d26", "#4b5f72", "20, 29, 38", "rgba(75, 137, 194, 0.12)", "rgba(63, 110, 89, 0.07)", "#c84b31", "#c69638", "#cf7246", "#3f6e59", "#725b4c", "#3b6f9c", "0.92"),
            "dark":  _theme("#0b1016", "#e4edf5", "#869aad", "228, 237, 245", "rgba(100, 165, 220, 0.12)", "rgba(96, 152, 126, 0.07)", "#e06e54", "#e4b75a", "#e4885c", "#629c82", "#917868", "#64a5dc", "0.92", "0.06", "0.22", "0.08"),
        },
        "mist": {
            "light": _theme("#edf2f5", "#172028", "#506272", "23, 32, 40", "rgba(94, 134, 166, 0.14)", "rgba(75, 115, 145, 0.08)", "#a85748", "#a49f78", "#8f8b76", "#4b7667", "#6b5f58", "#4b7391", "0.34"),
            "dark":  _theme("#0d1319", "#dfe8ef", "#8396a6", "223, 232, 239", "rgba(120, 162, 194, 0.13)", "rgba(96, 138, 168, 0.08)", "#cc7868", "#bfb98e", "#aba68f", "#6b9c8b", "#8a7c74", "#78a2c2", "0.34", "0.06", "0.22", "0.08"),
        },
        "snow": {
            "light": _theme("#f2f6fa", "#151e27", "#4f6173", "21, 30, 39", "rgba(98, 146, 192, 0.13)", "rgba(62, 107, 148, 0.08)", "#b34d3e", "#9aa9b8", "#8597a8", "#4d786b", "#6c615b", "#3e6b94", "0.46"),
            "dark":  _theme("#0a1017", "#e6eef6", "#879bb0", "230, 238, 246", "rgba(112, 164, 212, 0.13)", "rgba(88, 138, 184, 0.08)", "#d67262", "#b4c3d4", "#98abc0", "#6c9e8e", "#8b7e77", "#70a4d4", "0.46", "0.06", "0.22", "0.08"),
        },
        "autumn": {
            "light": _theme("#faf4ec", "#211a14", "#69594b", "33, 26, 20", "rgba(212, 152, 48, 0.12)", "rgba(181, 84, 50, 0.08)", "#b55432", "#d49630", "#c46838", "#757842", "#755844", "#4d7ea8", "0.78"),
            "dark":  _theme("#14100c", "#efe6db", "#a89482", "239, 230, 219", "rgba(226, 170, 68, 0.11)", "rgba(223, 123, 84, 0.08)", "#df7b54", "#e5ac4c", "#d8814f", "#969856", "#94745d", "#6e9ec7", "0.78", "0.06", "0.22", "0.08"),
        },
    },
    "coast": {
        "breeze": {
            "light": _theme("#f7fbfb", "#132020", "#496363", "19, 32, 32", "rgba(43, 130, 168, 0.11)", "rgba(43, 122, 120, 0.07)", "#c8563c", "#c99b38", "#d27c44", "#3e7c4f", "#745c49", "#2b82a8", "0.86"),
            "dark":  _theme("#091214", "#e0eded", "#829d9d", "224, 237, 237", "rgba(74, 162, 198, 0.12)", "rgba(85, 184, 181, 0.07)", "#e0755b", "#e3b656", "#e4935c", "#5fa672", "#947a66", "#55b0d6", "0.86", "0.06", "0.22", "0.08"),
        },
        "sun": {
            "light": _theme("#fdf8ea", "#201c13", "#695d47", "32, 28, 19", "rgba(226, 166, 36, 0.14)", "rgba(43, 130, 168, 0.07)", "#c46d29", "#e0a21e", "#d6772f", "#5e8f4b", "#785b44", "#2e84aa", "0.96"),
            "dark":  _theme("#15120b", "#f1e9d7", "#aa9a7d", "241, 233, 215", "rgba(240, 182, 54, 0.12)", "rgba(78, 166, 202, 0.08)", "#e5924c", "#efc042", "#e48c44", "#7eb06a", "#96785e", "#56aed4", "0.96", "0.06", "0.22", "0.08"),
        },
        "monsoon": {
            "light": _theme("#e9f0f4", "#141d24", "#495d6b", "20, 29, 36", "rgba(53, 111, 153, 0.16)", "rgba(56, 118, 92, 0.08)", "#9f5648", "#7c9472", "#6c8676", "#3b765c", "#6b5950", "#356f99", "0.24"),
            "dark":  _theme("#081017", "#dfeaf2", "#8096a6", "223, 234, 242", "rgba(93, 158, 208, 0.15)", "rgba(78, 152, 120, 0.08)", "#c47768", "#96b08c", "#839e8e", "#58997c", "#8c776c", "#5d9ed0", "0.24", "0.06", "0.22", "0.08"),
        },
        "mist": {
            "light": _theme("#eff4f5", "#172124", "#4f6468", "23, 33, 36", "rgba(72, 130, 142, 0.14)", "rgba(58, 122, 130, 0.08)", "#ad5d4c", "#97a382", "#849280", "#467a68", "#6e5d54", "#3a7a82", "0.34"),
            "dark":  _theme("#0b1215", "#e2ecef", "#849a9f", "226, 236, 239", "rgba(103, 173, 181, 0.13)", "rgba(80, 146, 154, 0.08)", "#cf7e6d", "#b0bc9a", "#97a694", "#649e8a", "#8e7b70", "#67adb5", "0.34", "0.06", "0.22", "0.08"),
        },
    },
    "thar": {
        "clear": {
            "light": _theme("#fcf7ed", "#231b12", "#6c5a44", "35, 27, 18", "rgba(218, 145, 42, 0.12)", "rgba(196, 106, 34, 0.08)", "#c46a22", "#c78726", "#d47c2a", "#7e8a4a", "#7d5c40", "#5d87a8", "0.92"),
            "dark":  _theme("#15110a", "#f2e7d5", "#ab9678", "242, 231, 213", "rgba(232, 166, 62, 0.11)", "rgba(229, 141, 66, 0.08)", "#e58d42", "#e5a844", "#e89848", "#98a462", "#9c7a5c", "#7ba6c7", "0.92", "0.06", "0.22", "0.08"),
        },
        "mirage": {
            "light": _theme("#fdf2dc", "#261b10", "#705940", "38, 27, 16", "rgba(232, 154, 28, 0.16)", "rgba(204, 100, 31, 0.10)", "#cc641f", "#df941a", "#dc7422", "#8e8c44", "#7e5a3c", "#6286a4", "0.98"),
            "dark":  _theme("#181209", "#f5e6cc", "#b09672", "245, 230, 204", "rgba(242, 172, 48, 0.14)", "rgba(238, 138, 64, 0.10)", "#ee8a40", "#f0af3c", "#eb8e42", "#a8a45a", "#9c7654", "#80a2be", "0.98", "0.06", "0.22", "0.08"),
        },
        "dust": {
            "light": _theme("#f6ead9", "#241b13", "#6d5948", "36, 27, 19", "rgba(198, 132, 64, 0.15)", "rgba(181, 98, 44, 0.10)", "#b5622c", "#bd8642", "#c4743c", "#7e7c4e", "#765944", "#6b8296", "0.48"),
            "dark":  _theme("#17110b", "#efe2d0", "#a8917c", "239, 226, 208", "rgba(218, 152, 82, 0.14)", "rgba(217, 135, 79, 0.09)", "#d9874f", "#d8a460", "#dc8e56", "#9a9668", "#94755e", "#879eb2", "0.48", "0.06", "0.22", "0.08"),
        },
        "night-wind": {
            "light": _theme("#eee9e2", "#1c191f", "#5b5462", "28, 25, 31", "rgba(116, 112, 154, 0.12)", "rgba(155, 92, 66, 0.08)", "#9b5c42", "#b38d58", "#ab6c4e", "#68785e", "#6d5a52", "#5f7a9e", "0.35"),
            "dark":  _theme("#0d0c10", "#eae5ec", "#968fa0", "234, 229, 236", "rgba(136, 132, 182, 0.12)", "rgba(212, 141, 104, 0.08)", "#d48d68", "#d9b478", "#cc8964", "#85987a", "#8e786e", "#829ec4", "0.35", "0.06", "0.22", "0.08"),
        },
    },
    "moon": {
        "earthshine": {
            "light": _theme("#0b0c10", "#e6e8ef", "#a6acbe", "230, 232, 239", "rgba(122, 165, 232, 0.13)", "rgba(230, 232, 239, 0.05)", "#e5a95e", "#dcd4b8", "#9aa5c4", "#8796b2", "#7e869c", "#7aa5e8", "0.85", "0.06", "0.20", "0.10"),
            "dark":  _theme("#0b0c10", "#e6e8ef", "#a6acbe", "230, 232, 239", "rgba(122, 165, 232, 0.13)", "rgba(230, 232, 239, 0.05)", "#e5a95e", "#dcd4b8", "#9aa5c4", "#8796b2", "#7e869c", "#7aa5e8", "0.85", "0.06", "0.20", "0.10"),
        },
        "solar": {
            "light": _theme("#10121a", "#eef0f6", "#b2b8ca", "238, 240, 246", "rgba(235, 208, 120, 0.14)", "rgba(238, 240, 246, 0.06)", "#ebd078", "#f0e6c2", "#b8c0d8", "#97a4bc", "#8d95aa", "#8cb6f2", "0.96", "0.06", "0.22", "0.10"),
            "dark":  _theme("#10121a", "#eef0f6", "#b2b8ca", "238, 240, 246", "rgba(235, 208, 120, 0.14)", "rgba(238, 240, 246, 0.06)", "#ebd078", "#f0e6c2", "#b8c0d8", "#97a4bc", "#8d95aa", "#8cb6f2", "0.96", "0.06", "0.22", "0.10"),
        },
        "eclipse": {
            "light": _theme("#0d090c", "#efe4e8", "#b09aa2", "239, 228, 232", "rgba(224, 107, 80, 0.18)", "rgba(224, 107, 80, 0.08)", "#e06b50", "#e29a7c", "#b88a8c", "#968590", "#8c747a", "#889cc4", "0.75", "0.06", "0.22", "0.10"),
            "dark":  _theme("#0d090c", "#efe4e8", "#b09aa2", "239, 228, 232", "rgba(224, 107, 80, 0.18)", "rgba(224, 107, 80, 0.08)", "#e06b50", "#e29a7c", "#b88a8c", "#968590", "#8c747a", "#889cc4", "0.75", "0.06", "0.22", "0.10"),
        },
        "night": {
            "light": _theme("#08090d", "#dfe3ee", "#99a0b4", "223, 227, 238", "rgba(100, 130, 190, 0.10)", "rgba(223, 227, 238, 0.04)", "#c99858", "#c8c2aa", "#8a95b4", "#7b89a4", "#727a90", "#6e98d8", "0.65", "0.06", "0.20", "0.10"),
            "dark":  _theme("#08090d", "#dfe3ee", "#99a0b4", "223, 227, 238", "rgba(100, 130, 190, 0.10)", "rgba(223, 227, 238, 0.04)", "#c99858", "#c8c2aa", "#8a95b4", "#7b89a4", "#727a90", "#6e98d8", "0.65", "0.06", "0.20", "0.10"),
        },
    },
    "mariana": {
        "abyss": {
            "light": _theme("#07131a", "#dff1f6", "#95bcc9", "158, 196, 209", "rgba(66, 184, 212, 0.14)", "rgba(90, 210, 200, 0.08)", "#f08a6c", "#7ee0d2", "#5aa8c9", "#4fb99f", "#4a768a", "#5ec2eb", "0.85", "0.06", "0.22", "0.11"),
            "dark":  _theme("#07131a", "#dff1f6", "#95bcc9", "158, 196, 209", "rgba(66, 184, 212, 0.14)", "rgba(90, 210, 200, 0.08)", "#f08a6c", "#7ee0d2", "#5aa8c9", "#4fb99f", "#4a768a", "#5ec2eb", "0.85", "0.06", "0.22", "0.11"),
        },
        "vents": {
            "light": _theme("#0a1216", "#e6eff2", "#a0b8c0", "160, 184, 192", "rgba(90, 168, 201, 0.12)", "rgba(240, 138, 108, 0.18)", "#f29168", "#ebb86c", "#d9805a", "#5cb39c", "#5d7480", "#64b6d9", "0.85", "0.06", "0.22", "0.11"),
            "dark":  _theme("#0a1216", "#e6eff2", "#a0b8c0", "160, 184, 192", "rgba(90, 168, 201, 0.12)", "rgba(240, 138, 108, 0.18)", "#f29168", "#ebb86c", "#d9805a", "#5cb39c", "#5d7480", "#64b6d9", "0.85", "0.06", "0.22", "0.11"),
        },
        "biolum": {
            "light": _theme("#06151c", "#dff6f4", "#8ec4c0", "142, 196, 192", "rgba(110, 232, 216, 0.18)", "rgba(94, 194, 235, 0.12)", "#6ee8d8", "#8ef2e0", "#5cc8e8", "#5ad4ae", "#4d7d8c", "#68d4f5", "0.90", "0.06", "0.22", "0.11"),
            "dark":  _theme("#06151c", "#dff6f4", "#8ec4c0", "142, 196, 192", "rgba(110, 232, 216, 0.18)", "rgba(94, 194, 235, 0.12)", "#6ee8d8", "#8ef2e0", "#5cc8e8", "#5ad4ae", "#4d7d8c", "#68d4f5", "0.90", "0.06", "0.22", "0.11"),
        },
        "current": {
            "light": _theme("#081620", "#deeff6", "#8db4c8", "141, 180, 200", "rgba(94, 194, 235, 0.16)", "rgba(79, 185, 159, 0.10)", "#eb896c", "#7ad4cc", "#5daed4", "#4eb5a2", "#4b778c", "#62c8f0", "0.85", "0.06", "0.22", "0.11"),
            "dark":  _theme("#081620", "#deeff6", "#8db4c8", "141, 180, 200", "rgba(94, 194, 235, 0.16)", "rgba(79, 185, 159, 0.10)", "#eb896c", "#7ad4cc", "#5daed4", "#4eb5a2", "#4b778c", "#62c8f0", "0.85", "0.06", "0.22", "0.11"),
        },
    },
}

def _css_props(d):
    return " ".join(f"{k}: {v};" for k, v in d.items())

def build_world_css():
    lines = []
    # Default light rules (Delhi spring is already in :root, so skip emitting duplicate :root[data-world="delhi"][data-season="spring"] unless needed)
    for w in WORLD_IDS:
        weathers = WORLD_WEATHERS[w]
        # World base fallback (matches first weather state)
        if w != "delhi":
            lines.append(f'  :root[data-world="{w}"] {{ {_css_props(WORLD_THEMES[w][weathers[0]]["light"])} }}')
        for idx, s in enumerate(weathers):
            if w == "delhi" and idx == 0:
                continue
            lines.append(f'  :root[data-world="{w}"][data-season="{s}"] {{ {_css_props(WORLD_THEMES[w][s]["light"])} }}')

    lines.append('  @media (prefers-color-scheme: dark) {')
    for w in WORLD_IDS:
        weathers = WORLD_WEATHERS[w]
        if w == "delhi":
            lines.append(f'    :root:not([data-theme="light"]) {{ {_css_props(WORLD_THEMES["delhi"]["spring"]["dark"])} }}')
        else:
            lines.append(f'    :root:not([data-theme="light"])[data-world="{w}"] {{ {_css_props(WORLD_THEMES[w][weathers[0]]["dark"])} }}')
        for idx, s in enumerate(weathers):
            if w == "delhi" and idx == 0:
                continue
            lines.append(f'    :root:not([data-theme="light"])[data-world="{w}"][data-season="{s}"] {{ {_css_props(WORLD_THEMES[w][s]["dark"])} }}')
    lines.append('  }')

    lines.append('  :root[data-theme="light"] { color-scheme: light; }')
    lines.append('  :root[data-theme="dark"] {')
    lines.append('    color-scheme: dark;')
    lines.append(f'    {_css_props(WORLD_THEMES["delhi"]["spring"]["dark"])}')
    lines.append('  }')
    for w in WORLD_IDS:
        weathers = WORLD_WEATHERS[w]
        if w != "delhi":
            lines.append(f'  :root[data-theme="dark"][data-world="{w}"] {{ {_css_props(WORLD_THEMES[w][weathers[0]]["dark"])} }}')
        for idx, s in enumerate(weathers):
            if w == "delhi" and idx == 0:
                continue
            lines.append(f'  :root[data-theme="dark"][data-world="{w}"][data-season="{s}"] {{ {_css_props(WORLD_THEMES[w][s]["dark"])} }}')
    return "\n".join(lines)

world_css_block = build_world_css()
paper_colors_map = {
    "light": {w: {s: WORLD_THEMES[w][s]["light"]["--paper"] for s in WORLD_WEATHERS[w]} for w in WORLD_IDS},
    "dark": {w: {s: WORLD_THEMES[w][s]["dark"]["--paper"] for s in WORLD_WEATHERS[w]} for w in WORLD_IDS},
}
fav_accents_map = {
    "light": {w: {s: WORLD_THEMES[w][s]["light"]["--illus-red"] for s in WORLD_WEATHERS[w]} for w in WORLD_IDS},
    "dark": {w: {s: WORLD_THEMES[w][s]["dark"]["--illus-red"] for s in WORLD_WEATHERS[w]} for w in WORLD_IDS},
}
world_weathers_js = json.dumps(WORLD_WEATHERS, separators=(",", ":"))
world_ids_js = json.dumps(WORLD_IDS, separators=(",", ":"))
world_labels_js = json.dumps(WORLD_LABELS, separators=(",", ":"))
paper_colors_js = json.dumps(paper_colors_map, separators=(",", ":"))
fav_accents_js = json.dumps(fav_accents_map, separators=(",", ":"))



html_doc = f'''<!DOCTYPE html>
<html lang="en" data-world="delhi" data-season="spring">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0d0d0c" media="(prefers-color-scheme: dark)">
<title>Ankit Sinha</title>
<meta name="description" content="Ankit Sinha builds backend and AI infrastructure systems that stay correct when the network lies.">
<meta name="author" content="Ankit Sinha">
<meta property="og:type" content="website">
<meta property="og:title" content="Ankit Sinha">
<meta property="og:description" content="Backend and AI infrastructure systems that stay correct when the network lies.">
<link rel="canonical" href="https://anki.site/">
<meta property="og:url" content="https://anki.site/">
<meta property="og:site_name" content="Ankit Sinha">
<meta property="og:image" content="https://anki.site/og-card.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="Ankit Sinha — Notes" href="https://anki.site/rss.xml">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Person","name":"Ankit Sinha","url":"https://anki.site/","jobTitle":"Backend and AI Infrastructure Engineer","homeLocation":{{"@type":"Place","name":"New Delhi, India"}},"sameAs":["https://github.com/itsgintoki","https://www.linkedin.com/in/ank1202/"]}}</script>
<link rel="icon" id="site-favicon" href="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2064%2064'%3E%3Crect%20width='64'%20height='64'%20rx='10'%20fill='%23c84b31'/%3E%3Ctext%20x='32'%20y='42'%20text-anchor='middle'%20font-family='Georgia,serif'%20font-size='26'%20fill='white'%3EA%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..600;1,8..60,400&display=swap" rel="stylesheet">
<script>
(function(){{
  try{{
    var t = localStorage.getItem("theme");
    if(t === "light" || t === "dark") document.documentElement.setAttribute("data-theme", t);
    var W = {world_ids_js};
    var WX = {world_weathers_js};
    var w = (localStorage.getItem("world") || "").toLowerCase();
    if(W.indexOf(w) < 0) w = "delhi";
    document.documentElement.setAttribute("data-world", w);
    var wl = WX[w] || WX.delhi;
    var s = localStorage.getItem("season_" + w) || (w === "delhi" ? localStorage.getItem("season") : null);
    document.documentElement.setAttribute("data-season", wl.indexOf(s) >= 0 ? s : wl[0]);
    if(w !== "delhi" && window.fetch){{
      window.__initWorldId = w;
      window.__initWorldPromise = fetch("worlds/" + w + ".json").then(function(r){{ return r.ok ? r.json() : null; }}).catch(function(){{ return null; }});
    }}
  }}catch(e){{}}
}})();
</script>
<script src="assets/sound.js?v=9" defer></script>
<script src="assets/cmd.js?v=3" defer></script>
<style>
  :root {{
    --serif: "Source Serif 4", ui-serif, Georgia, "Times New Roman", serif;
    --mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, monospace;

    --paper: #ffffff;
    --ink: #191918;
    --ink-muted: #5a5955;
    --rule: rgba(25, 25, 24, 0.25);
    --badge-bg: rgba(25, 25, 24, 0.04);
    --badge-border: rgba(25, 25, 24, 0.22);
    --toggle-hover: rgba(25, 25, 24, 0.06);
    --sky-glow: rgba(222, 176, 56, 0.055);
    --horizon-glow: rgba(105, 155, 86, 0.045);

    /* Spring (Basant) default palette */
    --illus-red: #c84b31;
    --illus-gold: #deb038;
    --illus-amber: #dc7248;
    --illus-sage: #699b56;
    --illus-trunk: #7d5a44;
    --illus-water: #5892cb;
    --illus-ink: #1f1e1c;
    --sun-opacity: 0.85;
  }}

{world_css_block}

  * {{ box-sizing: border-box; }}
  button {{ font: inherit; }}
  html {{
    -webkit-text-size-adjust: 100%;
    background: var(--paper);
    transition: background-color 1.4s ease;
  }}

  body {{
    margin: 0;
    min-height: 100svh;
    display: flex;
    flex-direction: column;
    position: relative;
    background: var(--paper);
    color: var(--ink);
    font-family: var(--serif);
    font-optical-sizing: auto;
    font-size: clamp(16.5px, 0.35vw + 15.2px, 18.5px);
    line-height: 1.74;
    -webkit-font-smoothing: antialiased;
    transition: background-color 1.4s ease, color 1.1s ease;
  }}

  body::before {{
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    box-shadow: inset 0 150px 180px -90px var(--sky-glow), inset 0 -170px 190px -100px var(--horizon-glow);
    transition: box-shadow 1.4s ease;
  }}

  :root.theme-fast,
  :root.theme-fast body,
  :root.theme-fast body::before {{
    transition-duration: 0.2s;
  }}

  .skip-link {{
    position: fixed;
    left: -9999px;
    top: max(14px, env(safe-area-inset-top, 14px));
    z-index: 40;
    padding: 6px 12px;
    border: 1px solid var(--badge-border);
    border-radius: 999px;
    background: var(--paper);
    color: var(--ink);
    font-family: var(--mono);
    font-size: 11px;
    line-height: 1.3;
    letter-spacing: 0.02em;
    text-decoration: none;
  }}
  .skip-link:focus,
  .skip-link:focus-visible {{
    left: max(16px, env(safe-area-inset-left, 16px));
    outline: 1.5px solid var(--illus-red);
    outline-offset: 2px;
  }}

  .top-controls {{
    position: fixed;
    top: max(14px, env(safe-area-inset-top, 14px));
    right: max(16px, env(safe-area-inset-right, 16px));
    z-index: 20;
    display: flex;
    align-items: center;
    gap: 4px;
  }}

  .worlds-link {{
    height: 30px;
    padding: 0 10px;
    margin-right: 4px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    border: 1px solid var(--badge-border);
    border-radius: 999px;
    background: var(--badge-bg);
    color: var(--ink-muted);
    font-family: var(--mono);
    font-size: 11px;
    line-height: 1;
    letter-spacing: 0.03em;
    opacity: 0.92;
    cursor: pointer;
    text-decoration: none;
    transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease, opacity 0.16s ease;
  }}
  .theme-toggle,
  .sound-toggle,
  .keys-toggle {{
    width: 36px;
    height: 36px;
    display: grid;
    place-items: center;
    border: 1px solid transparent;
    border-radius: 999px;
    background: transparent;
    color: var(--ink-muted);
    opacity: 0.88;
    cursor: pointer;
    padding: 0;
    transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease, opacity 0.16s ease;
  }}
  .keys-toggle {{
    font-family: var(--mono);
    font-size: 12px;
    line-height: 1;
  }}
  .worlds-link:hover,
  .theme-toggle:hover,
  .sound-toggle:hover,
  .keys-toggle:hover,
  .keys-toggle.is-on {{
    background: var(--toggle-hover);
    color: var(--ink);
    border-color: var(--badge-border);
    opacity: 1;
  }}
  .worlds-link:focus-visible,
  .theme-toggle:focus-visible,
  .sound-toggle:focus-visible,
  .keys-toggle:focus-visible {{
    outline: 1.5px solid var(--illus-red);
    outline-offset: 2px;
    opacity: 1;
  }}
  .keys-whisper {{
    position: fixed;
    top: calc(max(14px, env(safe-area-inset-top, 14px)) + 42px);
    right: max(16px, env(safe-area-inset-right, 16px));
    z-index: 35;
    max-width: calc(100vw - 32px);
    padding: 7px 11px;
    border: 1px solid var(--badge-border);
    border-radius: 6px;
    background: var(--paper);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.14);
    color: var(--ink-muted);
    font-family: var(--mono);
    font-size: 10.5px;
    line-height: 1.45;
    letter-spacing: 0.015em;
    text-align: right;
    opacity: 0;
    transform: translateY(-3px);
    pointer-events: none;
    transition: opacity 0.16s ease, transform 0.16s ease, background-color 1.4s ease;
  }}
  .keys-whisper.visible {{
    opacity: 1;
    transform: translateY(0);
    pointer-events: auto;
  }}
  .sound-toggle .icon-sound-on {{ display: none; }}
  .sound-toggle .icon-sound-off {{ display: block; }}
  .sound-toggle.is-on {{
    color: var(--illus-red);
    opacity: 0.96;
  }}
  .sound-toggle.is-on .icon-sound-on {{ display: block; }}
  .sound-toggle.is-on .icon-sound-off {{ display: none; }}

  .theme-toggle .icon-sun {{ display: none; }}
  .theme-toggle .icon-moon {{ display: block; }}
  @media (prefers-color-scheme: dark) {{
    :root:not([data-theme="light"]) .theme-toggle .icon-sun {{ display: block; }}
    :root:not([data-theme="light"]) .theme-toggle .icon-moon {{ display: none; }}
  }}
  :root[data-theme="dark"] .theme-toggle .icon-sun {{ display: block; }}
  :root[data-theme="dark"] .theme-toggle .icon-moon {{ display: none; }}

  .wrap {{
    position: relative;
    z-index: 1;
    width: 100%;
    max-width: 35.5rem;
    margin: auto;
    padding: clamp(32px, 5svh, 64px) 24px clamp(12px, 2svh, 24px);
  }}

  h1 {{
    margin: 0 0 0.34em;
    font-weight: 400;
    font-size: clamp(2.15rem, 2.2vw + 1.45rem, 2.85rem);
    line-height: 1.1;
    letter-spacing: -0.025em;
  }}

  .meta {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.55em;
    margin: 0 0 1.65em;
    color: var(--ink-muted);
    font-size: 0.87em;
    letter-spacing: 0.005em;
  }}

  .meta-icon {{
    flex: none;
    color: var(--illus-red);
    opacity: 0.9;
    transform: translateY(-0.5px);
    transition: color 2.8s ease;
  }}

  .coords-btn {{
    appearance: none;
    background: none;
    border: 0;
    padding: 1px 4px;
    margin: -1px -4px;
    border-radius: 3px;
    color: inherit;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    transition: background-color 0.16s ease, color 0.16s ease;
  }}
  .coords-btn:hover,
  .coords-btn:focus-visible {{
    background: var(--badge-bg);
    color: var(--ink);
    outline: none;
  }}
  .coords-btn .ist-time {{
    display: none;
    font-family: var(--mono);
    font-size: 0.68em;
    line-height: 1.25;
    color: var(--illus-red);
    letter-spacing: 0.03em;
  }}
  .coords-btn.show-time .coords-stack {{ display: none; }}
  .coords-btn.show-time .ist-time {{ display: inline; }}

  .coords-stack {{
    display: inline-flex;
    flex-direction: column;
    font-family: var(--mono);
    font-size: 0.56em;
    line-height: 1.15;
    letter-spacing: 0.03em;
    opacity: 0.82;
  }}

  .country-badge {{
    display: inline-flex;
    align-items: center;
    padding: 0.08em 0.42em 0.06em;
    border: 1px solid var(--badge-border);
    border-radius: 3px;
    background: var(--badge-bg);
    color: var(--ink-muted);
    font-family: var(--mono);
    font-size: 0.64em;
    line-height: 1.25;
    letter-spacing: 0.06em;
  }}

  p {{
    margin: 0;
    text-wrap: pretty;
  }}

  p + p {{
    margin-top: 1.12em;
  }}

  .ilink {{
    display: inline-flex;
    align-items: baseline;
    gap: 0.24em;
    white-space: nowrap;
  }}

  .ilink-ico {{
    width: 0.82em;
    height: 0.82em;
    flex: none;
    align-self: center;
    color: var(--ink-muted);
    opacity: 0.78;
    transform: translateY(-0.04em);
    transition: color 0.16s ease, opacity 0.16s ease;
  }}
  .ilink-ico.accent {{
    color: var(--illus-red);
    opacity: 0.88;
  }}
  .ilink:hover .ilink-ico {{
    opacity: 1;
    color: var(--ink);
  }}
  .ilink:hover .ilink-ico.accent {{
    color: var(--illus-red);
  }}

  a {{
    color: inherit;
    text-decoration-line: underline;
    text-decoration-color: var(--rule);
    text-decoration-thickness: 1px;
    text-underline-offset: 0.26em;
    transition: text-decoration-color 0.16s ease, color 0.16s ease;
  }}

  a:hover {{
    text-decoration-color: var(--ink);
  }}

  a:focus-visible {{
    outline: 1.5px solid var(--illus-red);
    outline-offset: 3px;
    border-radius: 2px;
  }}

  .sections {{
    display: grid;
    align-items: center;
  }}

  .section {{
    grid-area: 1 / 1;
    min-width: 0;
    opacity: 0;
    visibility: hidden;
    pointer-events: none;
    transform: translate3d(calc(var(--sec-dir, 1) * 14px), 0, 0);
    transition: opacity 0.28s ease, transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), visibility 0s linear 0.28s;
  }}

  .section.active {{
    opacity: 1;
    visibility: visible;
    pointer-events: auto;
    transform: translate3d(0, 0, 0);
    transition: opacity 0.32s ease 0.05s, transform 0.38s cubic-bezier(0.22, 1, 0.36, 1) 0.05s, visibility 0s linear 0s;
  }}

  .sec-kicker {{
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.08em;
    text-transform: lowercase;
    color: var(--ink-muted);
    margin: 0 0 0.7em;
    opacity: 0.78;
  }}

  .sec-title {{
    margin: 0 0 0.75em;
    font-weight: 400;
    font-size: clamp(1.65rem, 1.5vw + 1.15rem, 2.2rem);
    line-height: 1.15;
    letter-spacing: -0.02em;
  }}

  .sec-lead {{
    margin: 0 0 1.25em;
    color: var(--ink);
    text-wrap: pretty;
  }}

  .entry-list {{
    list-style: none;
    margin: 0;
    padding: 0;
    border-top: 1px solid var(--rule);
  }}

  .entry-row {{
    border-bottom: 1px solid var(--rule);
  }}

  .entry-link,
  .entry-static {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 14px;
    padding: 0.62em 0;
    text-decoration: none;
    color: inherit;
  }}

  .entry-email {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .entry-email .entry-link {{
    flex: 1;
    min-width: 0;
  }}
  .copy-btn {{
    flex: none;
    appearance: none;
    background: transparent;
    border: 1px solid var(--badge-border);
    border-radius: 999px;
    padding: 2px 8px;
    font-family: var(--mono);
    font-size: 10.5px;
    line-height: 1.3;
    letter-spacing: 0.04em;
    color: var(--ink-muted);
    opacity: 0.78;
    cursor: pointer;
    transition: opacity 0.16s ease, color 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
  }}
  .copy-btn:hover,
  .copy-btn:focus-visible {{
    opacity: 1;
    color: var(--ink);
    background: var(--toggle-hover);
    outline: none;
  }}
  .copy-btn.is-copied {{
    color: var(--illus-red);
    border-color: var(--illus-red);
    opacity: 1;
  }}

  .entry-link:hover .entry-name,
  .entry-link:focus-visible .entry-name {{
    text-decoration-color: var(--ink);
  }}

  .entry-link:focus-visible {{
    outline: 1.5px solid var(--illus-red);
    outline-offset: 3px;
    border-radius: 2px;
  }}

  .entry-main {{
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 0.15em 0.65em;
    min-width: 0;
  }}

  .entry-name {{
    font-weight: 400;
    white-space: nowrap;
    text-decoration-line: underline;
    text-decoration-color: var(--rule);
    text-decoration-thickness: 1px;
    text-underline-offset: 0.24em;
    transition: text-decoration-color 0.16s ease;
  }}

  .entry-static .entry-name {{
    text-decoration: none;
  }}

  .entry-desc {{
    font-size: 0.87em;
    color: var(--ink-muted);
    line-height: 1.45;
  }}

  .entry-tag {{
    flex: none;
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.03em;
    color: var(--ink-muted);
    opacity: 0.82;
    white-space: nowrap;
  }}

  .whisper {{
    margin-top: 0.85em;
    min-height: 1.45em;
    font-family: var(--mono);
    font-size: 11px;
    line-height: 1.45;
    letter-spacing: 0.01em;
    color: var(--ink-muted);
    opacity: 0;
    transform: translateY(2px);
    transition: opacity 0.18s ease, transform 0.18s ease;
  }}
  .whisper.visible {{
    opacity: 0.88;
    transform: translateY(0);
  }}

  .horizon {{
    position: relative;
    z-index: 2;
    width: 100%;
    margin: 0;
    padding-top: 0;
    overflow: visible;
    user-select: none;
    -webkit-user-select: none;
    touch-action: none;
    cursor: grab;
    -webkit-tap-highlight-color: transparent;
  }}
  .horizon:active {{
    cursor: grabbing;
  }}

  .horizon-bar {{
    position: relative;
    z-index: 3;
    width: 100%;
    max-width: 35.5rem;
    margin: 0 auto;
    padding: 0 24px;
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr);
    align-items: center;
    gap: 10px;
  }}

  .ride-controls {{
    justify-self: start;
    display: flex;
    align-items: center;
    gap: 4px;
    margin-left: -7px;
    max-width: 100%;
    min-width: 0;
    overflow: hidden;
  }}

  .ride-btn {{
    flex: none;
    appearance: none;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 999px;
    padding: 4px 8px;
    font-family: var(--mono);
    font-size: 11.5px;
    line-height: 1.25;
    color: var(--ink-muted);
    opacity: 0.56;
    cursor: pointer;
    touch-action: none;
    -webkit-touch-callout: none;
    user-select: none;
    -webkit-user-select: none;
    transition: opacity 0.16s ease, color 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
  }}
  .ride-btn:hover,
  .ride-btn:focus-visible,
  .ride-btn.active {{
    opacity: 0.95;
    color: var(--ink);
    background: var(--toggle-hover);
    border-color: var(--badge-border);
    outline: none;
  }}

  .oss-pulse {{
    display: flex;
    align-items: center;
    gap: 10px;
    margin: -0.35em 0 0.9em;
    min-height: 16px;
    font-family: var(--mono);
    font-size: 10.5px;
    line-height: 1.25;
    letter-spacing: 0.03em;
    color: var(--ink-muted);
    opacity: 0;
    transition: opacity 0.35s ease;
  }}
  .oss-pulse.ready {{
    opacity: 0.82;
  }}
  .oss-pulse svg {{
    flex: none;
    display: block;
    overflow: visible;
  }}
  .oss-bar {{
    fill: var(--illus-sage);
    transition: fill 1.6s ease, opacity 1.6s ease;
  }}
  .oss-bar.hot {{
    fill: var(--illus-red);
  }}

  .ride-hint,
  .landmark-cue {{
    flex: 0 1 auto;
    min-width: 0;
    max-width: 100%;
    font-family: var(--mono);
    font-size: 10.5px;
    line-height: 1.25;
    letter-spacing: 0.04em;
    color: var(--ink-muted);
    opacity: 0.45;
    margin-left: 4px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    pointer-events: none;
    transition: opacity 0.45s ease;
  }}
  .ride-hint.faded {{
    display: none;
  }}
  .landmark-cue {{
    opacity: 0;
    letter-spacing: 0.03em;
  }}
  .landmark-cue.visible {{
    opacity: 0.68;
  }}

  .section-nav {{
    display: inline-flex;
    align-items: center;
    gap: 2px;
    flex: none;
  }}

  .sec-btn {{
    appearance: none;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 999px;
    padding: 2px 7px;
    font-family: var(--mono);
    font-size: 10.5px;
    line-height: 1.25;
    letter-spacing: 0.05em;
    color: var(--ink-muted);
    opacity: 0.52;
    cursor: pointer;
    transition: opacity 0.18s ease, color 0.18s ease, background-color 0.18s ease, border-color 0.18s ease;
  }}
  .sec-btn:hover,
  .sec-btn:focus-visible {{
    opacity: 0.95;
    color: var(--ink);
    background: var(--toggle-hover);
    outline: none;
  }}
  .sec-btn.is-active {{
    opacity: 0.96;
    color: var(--ink);
    border-color: var(--badge-border);
    background: var(--badge-bg);
  }}

  .horizon-pills {{
    justify-self: end;
    display: inline-flex;
    align-items: center;
    gap: 2px;
    margin-right: -8px;
    position: relative;
    min-width: 0;
  }}
  .world-picker {{
    position: relative;
    display: inline-flex;
    align-items: center;
  }}
  .world-pill,
  .season-pill {{
    flex: none;
    appearance: none;
    background: transparent;
    border: 1px solid transparent;
    padding: 4px 8px;
    border-radius: 999px;
    font-family: var(--mono);
    font-size: 10.5px;
    line-height: 1.25;
    letter-spacing: 0.05em;
    text-transform: lowercase;
    color: var(--ink-muted);
    opacity: 0.58;
    cursor: pointer;
    white-space: nowrap;
    transition: opacity 0.18s ease, color 0.18s ease, background-color 0.18s ease, border-color 0.18s ease;
  }}
  .world-pill:hover,
  .world-pill:focus-visible,
  .world-pill[aria-expanded="true"],
  .season-pill:hover,
  .season-pill:focus-visible {{
    opacity: 0.96;
    color: var(--ink);
    background: var(--toggle-hover);
    outline: none;
  }}
  .world-pill[aria-expanded="true"] {{
    border-color: var(--badge-border);
  }}
  .world-pill-prefix {{
    opacity: 0.65;
  }}
  .pills-sep {{
    font-family: var(--mono);
    font-size: 10px;
    color: var(--ink-muted);
    opacity: 0.35;
    pointer-events: none;
    user-select: none;
  }}
  .world-menu {{
    position: absolute;
    right: 0;
    bottom: calc(100% + 8px);
    z-index: 30;
    min-width: 184px;
    padding: 6px;
    border: 1px solid var(--badge-border);
    border-radius: 10px;
    background: var(--paper);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.16);
    display: none;
    flex-direction: column;
    gap: 2px;
  }}
  .world-menu.is-open {{
    display: flex;
  }}
  .world-opt {{
    appearance: none;
    border: 0;
    background: transparent;
    border-radius: 6px;
    padding: 5px 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    font-family: var(--mono);
    font-size: 11px;
    line-height: 1.3;
    color: var(--ink-muted);
    cursor: pointer;
    text-align: left;
    transition: background-color 0.14s ease, color 0.14s ease;
  }}
  .world-opt:hover,
  .world-opt:focus-visible {{
    background: var(--toggle-hover);
    color: var(--ink);
    outline: none;
  }}
  .world-opt.is-active {{
    color: var(--illus-red);
    background: var(--badge-bg);
  }}
  .world-opt-meta {{
    font-size: 9.5px;
    opacity: 0.6;
  }}
  .world-menu-playground {{
    margin-top: 4px;
    padding: 6px 8px 4px;
    border-top: 1px solid var(--rule);
    font-family: var(--mono);
    font-size: 10.5px;
    line-height: 1.3;
    color: var(--ink-muted);
    text-decoration: none;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .world-menu-playground:hover,
  .world-menu-playground:focus-visible {{
    color: var(--ink);
  }}

  .horizon svg {{
    display: block;
    width: 100%;
    height: clamp(155px, max(23svh, 15vw), 380px);
    overflow: hidden;
  }}

  .illus-red    {{ stroke: var(--illus-red); transition: stroke 3s ease; }}
  .illus-gold   {{ stroke: var(--illus-gold); transition: stroke 3s ease, fill 3s ease; }}
  .illus-amber  {{ stroke: var(--illus-amber); transition: stroke 3s ease, fill 3s ease; }}
  .illus-sage   {{ stroke: var(--illus-sage); transition: stroke 3s ease; }}
  .illus-trunk  {{ stroke: var(--illus-trunk); transition: stroke 3s ease; }}
  .illus-water  {{ stroke: var(--illus-water); transition: stroke 3s ease; }}
  .illus-ink    {{ stroke: var(--illus-ink); transition: stroke 1.2s ease; }}
  .leaf-fill    {{ fill: var(--illus-gold); fill-opacity: 0.34; }}
  .petal-fill   {{ fill: var(--illus-amber); fill-opacity: 0.32; }}
  .runner-head  {{ fill: var(--paper); transition: fill 1.4s ease; }}

  .sun-core {{ opacity: var(--sun-opacity); transition: opacity 1.8s ease, stroke 3s ease; }}
  .sun-halo {{ opacity: calc(var(--sun-opacity) * 0.42); transition: opacity 1.8s ease, stroke 3s ease; }}
  .night-sky,
  .fireflies {{
    opacity: 0;
    pointer-events: none;
    transition: opacity 1.8s ease;
  }}
  .moon-crescent {{ fill: var(--illus-gold); fill-opacity: 0.13; }}
  .night-star {{ fill: var(--illus-ink); opacity: 0.45; animation: star-twinkle 4.8s ease-in-out infinite; }}
  .firefly {{ fill: var(--illus-gold); opacity: 0.72; animation: firefly-bob 4.2s ease-in-out infinite; }}
  @keyframes star-twinkle {{
    0%, 100% {{ opacity: 0.25; }}
    50% {{ opacity: 0.75; }}
  }}
  @keyframes firefly-bob {{
    0%, 100% {{ transform: translate(0, 0); opacity: 0.35; }}
    50% {{ transform: translate(2.5px, -3.5px); opacity: 0.88; }}
  }}

  .headlamp-cone {{
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.6s ease;
  }}
  :root[data-world="moon"] .headlamp-cone,
  :root[data-world="mariana"] .headlamp-cone,
  :root[data-theme="dark"] .headlamp-cone {{
    opacity: 0.9;
  }}
  :root[data-world="moon"] .sky-stars {{ opacity: 0.78; }}
  :root[data-world="moon"][data-season="solar"] .sky-stars {{ opacity: 0.42; }}
  :root[data-world="moon"][data-season="eclipse"] .sky-stars,
  :root[data-world="moon"][data-season="night"] .sky-stars {{ opacity: 0.92; }}
  :root[data-world="mariana"] .sky-stars {{ opacity: 0.24; }}
  :root[data-world="mariana"][data-season="biolum"] .sky-stars {{ opacity: 0.56; }}
  :root:not([data-world="moon"]):not([data-world="mariana"]) .sky-stars {{
    opacity: 0;
    transition: opacity 1.4s ease;
  }}

  :root:not([data-world="delhi"]) #delhi-sky {{ display: none; }}
  :root[data-world="delhi"] #biome-sky,
  :root[data-world="delhi"] #bg-parallax,
  :root[data-world="delhi"] #terrain-fill,
  :root[data-world="delhi"] #terrain-line {{ display: none; }}
  :root[data-world="delhi"] #biome-water-surface {{ opacity: 0; }}
  :root:not([data-world="delhi"]) #biome-water-surface {{ opacity: 0.6; }}
  :root[data-world="moon"] #biome-water-surface,
  :root[data-world="thar"] #biome-water-surface {{
    stroke: var(--illus-amber);
    stroke-dasharray: 4 7;
    opacity: 0.35;
  }}

  @media (prefers-color-scheme: dark) {{
    :root:not([data-theme="light"]) .headlamp-cone {{ opacity: 0.9; }}
    :root:not([data-theme="light"]):not([data-world="moon"]):not([data-world="mariana"]) .sky-stars {{ opacity: 0.72; }}
    :root:not([data-theme="light"]) .sky-orb {{ opacity: 0.68; }}
    :root:not([data-theme="light"]) .sun-core,
    :root:not([data-theme="light"]) .sun-halo,
    :root:not([data-theme="light"]) .wx-summer.wx-summer-rays {{ opacity: 0; }}
    :root:not([data-theme="light"]) .night-sky {{ opacity: 0.92; }}
    :root:not([data-theme="light"]) .fireflies {{ opacity: 0.82; }}
    :root:not([data-theme="light"])[data-season="summer"] .fireflies {{ opacity: 0.90; }}
    :root:not([data-theme="light"])[data-season="autumn"] .fireflies {{ opacity: 0.36; }}
    :root:not([data-theme="light"])[data-season="monsoon"] .fireflies {{ opacity: 0; }}
  }}
  :root[data-theme="dark"]:not([data-world="moon"]):not([data-world="mariana"]) .sky-stars {{ opacity: 0.72; }}
  :root[data-theme="dark"] .sky-orb {{ opacity: 0.68; }}
  :root[data-theme="dark"] .sun-core,
  :root[data-theme="dark"] .sun-halo,
  :root[data-theme="dark"] .wx-summer.wx-summer-rays {{ opacity: 0; }}
  :root[data-theme="dark"] .night-sky {{ opacity: 0.92; }}
  :root[data-theme="dark"] .fireflies {{ opacity: 0.82; }}
  :root[data-theme="dark"][data-season="summer"] .fireflies {{ opacity: 0.90; }}
  :root[data-theme="dark"][data-season="autumn"] .fireflies {{ opacity: 0.36; }}
  :root[data-theme="dark"][data-season="monsoon"] .fireflies {{ opacity: 0; }}

  .sec-notes {{
    margin-top: 0.95em;
    font-family: var(--mono);
    font-size: 11px;
    line-height: 1.5;
    letter-spacing: 0.01em;
    color: var(--ink-muted);
  }}
  .sec-notes a {{
    text-underline-offset: 0.22em;
  }}

  /* Weather & atmosphere overlays crossfade by data-world + data-season */
  .wx {{
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.65s ease;
  }}
  :root[data-world="delhi"][data-season="spring"] .wx-spring,
  :root[data-world="nyc"][data-season="spring"] .wx-spring,
  :root[data-world="tokyo"][data-season="sakura"] .wx-spring {{ opacity: 0.82; }}

  :root[data-world="delhi"][data-season="summer"] .wx-summer,
  :root[data-world="tokyo"][data-season="summer"] .wx-summer,
  :root[data-world="nyc"][data-season="summer"] .wx-summer,
  :root[data-world="coast"][data-season="sun"] .wx-summer {{ opacity: 0.74; }}
  :root[data-world="thar"][data-season="mirage"] .wx-summer {{ opacity: 0.86; }}

  :root[data-world="delhi"][data-season="monsoon"] .wx-monsoon,
  :root[data-world="coast"][data-season="monsoon"] .wx-monsoon,
  :root[data-world="tokyo"][data-season="rain"] .wx-monsoon {{ opacity: 0.65; }}
  :root[data-world="delhi"][data-season="monsoon"].is-cycling .wx-monsoon,
  :root[data-world="coast"][data-season="monsoon"].is-cycling .wx-monsoon,
  :root[data-world="tokyo"][data-season="rain"].is-cycling .wx-monsoon {{ opacity: 0.78; }}

  :root[data-world="delhi"][data-season="autumn"] .wx-autumn,
  :root[data-world="himalayas"][data-season="autumn"] .wx-autumn,
  :root[data-world="nyc"][data-season="autumn"] .wx-autumn,
  :root[data-world="tokyo"][data-season="autumn"] .wx-autumn {{ opacity: 0.76; }}

  :root[data-world="delhi"][data-season="autumn"] .wx-mist {{ opacity: 0.45; }}
  :root[data-world="himalayas"][data-season="mist"] .wx-mist,
  :root[data-world="coast"][data-season="mist"] .wx-mist {{ opacity: 0.72; }}

  :root[data-world="nyc"][data-season="snow"] .wx-snow,
  :root[data-world="himalayas"][data-season="snow"] .wx-snow {{ opacity: 0.82; }}
  .wx-snow circle {{
    fill: var(--illus-water);
    fill-opacity: 0.58;
  }}

  :root[data-world="thar"][data-season="dust"] .wx-dust {{ opacity: 0.82; }}
  :root[data-world="thar"][data-season="night-wind"] .wx-dust {{ opacity: 0.46; }}

  :root[data-world="mariana"][data-season="biolum"] .wx-biolum {{ opacity: 0.90; }}
  :root[data-world="mariana"][data-season="vents"] .wx-biolum {{ opacity: 0.56; }}
  .biolum-mote {{ animation: biolum-pulse 4.4s ease-in-out infinite; }}
  .biolum-mote.illus-gold {{ fill: var(--illus-gold); }}
  .biolum-mote.illus-water {{ fill: var(--illus-water); }}
  @keyframes biolum-pulse {{
    0%, 100% {{ transform: translate(0, 0) scale(0.85); opacity: 0.25; }}
    50% {{ transform: translate(3px, -5px) scale(1.25); opacity: 0.92; }}
  }}

  .snow-a {{ animation: snow-fall 6.5s linear -1.4s infinite; }}
  .snow-b {{ animation: snow-fall 8.2s linear -4.1s infinite; }}
  @keyframes snow-fall {{
    0% {{ transform: translate(12px, -32px); opacity: 0; }}
    15% {{ opacity: 0.85; }}
    85% {{ opacity: 0.85; }}
    100% {{ transform: translate(-24px, 72px); opacity: 0; }}
  }}

  .dust-drift {{ animation: dust-sweep 4.2s linear infinite; }}
  @keyframes dust-sweep {{
    0% {{ transform: translate(60px, 4px); opacity: 0; }}
    18% {{ opacity: 0.85; }}
    82% {{ opacity: 0.85; }}
    100% {{ transform: translate(-90px, -6px); opacity: 0; }}
  }}

  .fx-mote {{ stroke: var(--ink-muted); opacity: 0.36; }}
  .dust-puff {{ stroke: var(--illus-amber); fill: none; opacity: 0.7; animation: puff-fade 0.45s ease-out forwards; pointer-events: none; }}
  @keyframes puff-fade {{ 0% {{ opacity: 0.75; r: 1.2; }} 100% {{ opacity: 0; r: 5.2; }} }}
  .beacon-dot {{ fill: var(--illus-red); animation: beacon-blink 2.2s ease-in-out infinite; }}
  @keyframes beacon-blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.22; }} }}
  .train-pass {{ animation: train-zip 5.6s linear infinite; }}
  @keyframes train-zip {{ 0% {{ transform: translateX(-110px); opacity: 0; }} 12% {{ opacity: 1; }} 88% {{ opacity: 1; }} 100% {{ transform: translateX(260px); opacity: 0; }} }}
  .lunar-meteor {{ animation: meteor-shoot 7.5s ease-out infinite; cursor: pointer; }}
  @keyframes meteor-shoot {{ 0%, 72% {{ transform: translate(0, 0); opacity: 0; }} 76% {{ opacity: 0.95; }} 88% {{ transform: translate(85px, 36px); opacity: 0; }} 100% {{ opacity: 0; }} }}
  .abyss-bubble {{ animation: bubble-rise 5.4s linear infinite; }}
  @keyframes bubble-rise {{ 0% {{ transform: translateY(0); opacity: 0; }} 20% {{ opacity: 0.65; }} 85% {{ opacity: 0.4; }} 100% {{ transform: translateY(-64px); opacity: 0; }} }}

  .summer-rise {{
    animation: summer-shimmer 7.5s ease-in-out -2.4s infinite;
  }}
  @keyframes summer-shimmer {{
    0%, 100% {{ transform: translate(0, 5px); opacity: 0.55; }}
    50% {{ transform: translate(0, -9px); opacity: 1; }}
  }}

  .petal-drift {{
    animation: petal-fall 9s linear -3.2s infinite;
  }}
  @keyframes petal-fall {{
    0% {{ transform: translate(24px, -28px); opacity: 0; }}
    12% {{ opacity: 1; }}
    85% {{ opacity: 1; }}
    100% {{ transform: translate(-48px, 68px); opacity: 0; }}
  }}

  .leaf-drift {{
    animation: leaf-fall 11s linear -4.1s infinite;
  }}
  @keyframes leaf-fall {{
    0% {{ transform: translate(18px, -24px); opacity: 0; }}
    15% {{ opacity: 1; }}
    85% {{ opacity: 1; }}
    100% {{ transform: translate(-54px, 74px); opacity: 0; }}
  }}

  .rain-a {{ animation: rain-drop 0.75s linear -0.2s infinite; }}
  .rain-b {{ animation: rain-drop 0.75s linear -0.57s infinite; }}
  @keyframes rain-drop {{
    0% {{ transform: translate(12px, -36px); opacity: 0; }}
    15% {{ opacity: 0.9; }}
    85% {{ opacity: 0.9; }}
    100% {{ transform: translate(-18px, 72px); opacity: 0; }}
  }}

  .kite {{
    transform-origin: 1296px 104px;
    animation: kite-sway 7s ease-in-out infinite;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.65s ease;
  }}
  :root[data-season="monsoon"] .kite {{
    opacity: 0.25;
  }}
  .kite.tug {{
    transform: translate(4px, -9px) rotate(-5deg);
  }}
  @keyframes kite-sway {{
    0%, 100% {{ transform: translate(0, 0) rotate(0deg); }}
    50% {{ transform: translate(-2px, -3px) rotate(1.6deg); }}
  }}

  .yamuna-boat {{
    animation: boat-bob 6.5s ease-in-out infinite;
  }}
  @keyframes boat-bob {{
    0%, 100% {{ transform: translateY(0) rotate(0deg); }}
    50% {{ transform: translateY(-1.2px) rotate(1.4deg); }}
  }}
  :root:not(.is-cycling) .yamuna-boat {{
    animation-duration: 9s;
  }}

  .water-ripple {{
    stroke: var(--illus-water);
    stroke-width: 1;
    fill: none;
    animation: ripple-expand 0.95s ease-out forwards;
    pointer-events: none;
  }}
  @keyframes ripple-expand {{
    0% {{ opacity: 0.85; rx: 2; ry: 0.8; }}
    100% {{ opacity: 0; rx: 28; ry: 4.5; }}
  }}

  .runner {{
    cursor: pointer;
  }}

  @media (max-width: 600px) {{
    body {{
      font-size: clamp(15.5px, 4.1vw, 17px);
      line-height: 1.64;
    }}
    .wrap {{
      margin: auto;
      padding: clamp(44px, 6.5svh, 72px) 22px 18px;
    }}
    h1 {{
      font-size: clamp(1.95rem, 8.6vw, 2.4rem);
    }}
    .sec-title {{
      font-size: clamp(1.5rem, 6.4vw, 1.85rem);
    }}
    .meta {{
      margin-bottom: 1.35em;
      font-size: 0.85em;
    }}
    p {{
      margin-top: 0.96em;
    }}
    .whisper {{
      display: none;
    }}
    .whisper.visible,
    .whisper.force-show {{
      display: block;
    }}
    .ride-hint,
    .landmark-cue {{
      display: none;
    }}
    .ride-controls {{
      margin-left: -6px;
    }}
    .sec-btn {{
      padding: 2px 5px;
    }}
    .entry-link,
    .entry-static {{
      padding: 0.54em 0;
      gap: 10px;
    }}
    .entry-desc {{
      font-size: 0.84em;
    }}
    .sec-notes {{
      font-size: 10.5px;
      margin-top: 0.75em;
    }}
    .horizon-bar {{
      padding: 0 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }}
    .horizon-pills {{
      margin-right: -6px;
      gap: 1px;
    }}
    .world-pill-prefix {{
      display: none;
    }}
    .world-pill,
    .season-pill {{
      padding: 4px 6px;
      font-size: 10px;
      letter-spacing: 0.03em;
    }}
    .horizon svg {{
      height: clamp(148px, 23svh, 198px);
    }}
  }}

  @media (max-width: 600px) and (max-height: 700px) {{
    body {{
      font-size: 15px;
      line-height: 1.56;
    }}
    .wrap {{
      padding: 38px 22px 12px;
    }}
    .meta {{
      margin-bottom: 1.05em;
    }}
    p {{
      margin-top: 0.8em;
    }}
    .sec-title {{
      margin-bottom: 0.55em;
    }}
    .sec-lead {{
      margin-bottom: 0.9em;
    }}
    .entry-link,
    .entry-static {{
      padding: 0.44em 0;
    }}
    .horizon svg {{
      height: 136px;
    }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    body, a, .theme-toggle, .sound-toggle, .keys-toggle, .world-pill, .season-pill, .world-menu, .headlamp-cone, .whisper, .section, #sky-layer, .kite, .wx, .summer-rise, .petal-drift, .leaf-drift, .rain-a, .rain-b, .snow-a, .snow-b, .dust-drift, .biolum-mote, .lunar-meteor, .abyss-bubble, .train-pass, .beacon-dot, .dust-puff, .night-star, .firefly, .yamuna-boat {{
      transition: none;
      animation: none;
    }}
    .water-ripple {{ animation: none; opacity: 0; }}
  }}
</style>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>

<div class="top-controls">
  <a class="worlds-link" id="worlds-link" href="worlds.html" aria-label="Infinite horizons playground" title="Infinite horizons playground (W)">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="m3 18 6-9 5 6 3-4 4 7H3Z"/>
      <circle cx="17" cy="6" r="2"/>
    </svg>
    <span>worlds</span>
  </a>
  <button class="keys-toggle" id="keys-toggle" type="button" aria-label="Keyboard shortcuts" aria-pressed="false" title="Keyboard shortcuts (?)">?</button>
  <button class="sound-toggle" id="sound-toggle" type="button" aria-label="Toggle ambient sound" aria-pressed="false" title="Toggle biome soundscape (M)">
    <svg class="icon-sound-off" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/>
      <line x1="22" y1="9" x2="16" y2="15"/>
      <line x1="16" y1="9" x2="22" y2="15"/>
    </svg>
    <svg class="icon-sound-on" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/>
      <path d="M15.5 8.5a5 5 0 0 1 0 7"/>
      <path d="M18.8 5.8a9 9 0 0 1 0 12.4"/>
    </svg>
  </button>
  <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Toggle color theme" title="Switch light / dark mode (D)">
    <svg class="icon-moon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/>
    </svg>
    <svg class="icon-sun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="4"/>
      <path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4m11.4-11.4 1.4-1.4"/>
    </svg>
  </button>
</div>
<div class="keys-whisper" id="keys-whisper" aria-live="polite"></div>

<main class="wrap" id="main">
  <div class="sections" id="sections">
    <section class="section active h-card" data-section="0" aria-label="Intro">
      <h1>Hey, I'm <span class="p-name">Ankit</span>.</h1>

      <div class="meta" aria-label="Location: New Delhi, India">
        <svg class="meta-icon" width="16" height="14" viewBox="0 0 20 18" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M2 16h16M4 16V5h12v11M3 5h14M6 3h8v2H6z"/>
          <path d="M8 16v-5a2 2 0 0 1 4 0v5"/>
        </svg>
        <span class="p-locality">New Delhi</span>
        <button class="coords-btn" id="coords-btn" type="button" title="Toggle local time in New Delhi" aria-label="New Delhi coordinates — click to show local IST time">
          <span class="coords-stack">
            <span>28.6139° N</span>
            <span>77.2090° E</span>
          </span>
          <span class="ist-time" id="ist-time"></span>
        </button>
        <span class="p-country-name">India</span>
        <span class="country-badge">IN</span>
      </div>

      <p>
        Backend and AI infrastructure engineer studying IT at MAIT. Active on
        <span class="ilink"><svg class="ilink-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3.6 9h16.8M3.6 15h16.8M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg><a class="u-url" href="https://github.com/itsgintoki" target="_blank" rel="me noopener">GitHub</a></span>
        and <a class="u-url" href="https://www.linkedin.com/in/ank1202/" target="_blank" rel="me noopener">LinkedIn</a>; happy to share my
        <a href="resume.pdf?v=4" target="_blank" rel="noopener">resume</a>
        or talk over
        <span class="ilink"><svg class="ilink-ico accent" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/></svg><a class="u-email" href="mailto:sinhaankit12jan@gmail.com">email</a></span>.
      </p>

      <p>
        Designing
        <span class="ilink"><svg class="ilink-ico accent" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3 4 7v5c0 5 3.4 8.5 8 9.8 4.6-1.3 8-4.8 8-9.8V7l-8-4Z"/><path d="m9.5 12.2 1.8 1.8 3.5-3.8"/></svg><a href="work/keel.html" data-note="Keel — deterministic reconciliation + idempotent refund loop (design study)">Keel</a></span>
        for deterministic settlement reconciliation and safe refunds. Previously built
        <a href="work/llm-gateway.html" data-note="LLM Gateway — failover proxy, budgets &amp; virtual keys across providers">LLM Gateway</a>,
        <a href="work/gatekeep.html" data-note="GateKeep — self-destructing secrets, rotating JWTs &amp; signed URLs">GateKeep</a>,
        and
        <a href="work/idleforge.html" data-note="IdleForge — idle economy with row locks &amp; outbox ledger">IdleForge</a>.
      </p>

      <p>
        Won the GenAI track at Code Kshetra 2.0 and ship upstream PRs to
        <span class="ilink"><svg class="ilink-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8.2 7.4 10.7 15.8M15.8 7.4 13.3 15.8M8.5 6h7"/></svg><a href="https://github.com/desplega-ai/agent-swarm/pull/2754" target="_blank" rel="noopener">Agent Swarm</a></span>,
        <a href="https://github.com/faker-js/faker/pull/4020" target="_blank" rel="noopener">faker.js</a>,
        and
        <a href="https://github.com/Agenta-AI/agenta/pull/6453" target="_blank" rel="noopener">Agenta</a>.
      </p>

      <div class="whisper" id="whisper" aria-live="polite"></div>
    </section>

    <section class="section" data-section="1" aria-label="Selected work" aria-hidden="true">
      <div class="sec-kicker">02 · selected work</div>
      <h2 class="sec-title">Systems built to stay correct.</h2>
      <ul class="entry-list">
        <li class="entry-row">
          <a class="entry-link" href="work/keel.html">
            <span class="entry-main">
              <span class="entry-name">Keel</span>
              <span class="entry-desc">deterministic ops &amp; safe refunds</span>
            </span>
            <span class="entry-tag">design study</span>
          </a>
        </li>
        <li class="entry-row">
          <a class="entry-link" href="work/llm-gateway.html">
            <span class="entry-main">
              <span class="entry-name">LLM Gateway</span>
              <span class="entry-desc">micro-USD budgets &amp; failover</span>
            </span>
            <span class="entry-tag">proxy</span>
          </a>
        </li>
        <li class="entry-row">
          <a class="entry-link" href="work/gatekeep.html">
            <span class="entry-main">
              <span class="entry-name">GateKeep</span>
              <span class="entry-desc">expiring secrets &amp; signed URLs</span>
            </span>
            <span class="entry-tag">security</span>
          </a>
        </li>
        <li class="entry-row">
          <a class="entry-link" href="work/idleforge.html">
            <span class="entry-main">
              <span class="entry-name">IdleForge</span>
              <span class="entry-desc">row-locked economy &amp; ledger</span>
            </span>
            <span class="entry-tag">backend</span>
          </a>
        </li>
      </ul>
      <p class="sec-notes">Notes — <a href="notes/reconcile-before-llm.html">Reconcile before the LLM</a> · <a href="notes/micro-usd-reservations.html">Micro-USD reservations</a> · <a href="notes/verify-before-consume.html">Verify before consume</a> · <a href="notes/cursor-outbox-leaderboards.html">Cursor outboxes</a> · <a href="rss.xml">RSS</a></p>
    </section>

    <section class="section" data-section="2" aria-label="Open source" aria-hidden="true">
      <div class="sec-kicker">03 · open source</div>
      <h2 class="sec-title">Shipping in public.</h2>
      <div class="oss-pulse" id="oss-pulse" aria-hidden="true"></div>
      <ul class="entry-list">
        <li class="entry-row">
          <div class="entry-static">
            <span class="entry-main">
              <span class="entry-name">Code Kshetra 2.0</span>
              <span class="entry-desc">1st place, GenAI track</span>
            </span>
            <span class="entry-tag">winner</span>
          </div>
        </li>
        <li class="entry-row">
          <a class="entry-link" href="https://github.com/desplega-ai/agent-swarm/pull/2754" target="_blank" rel="noopener">
            <span class="entry-main">
              <span class="entry-name">Agent Swarm</span>
              <span class="entry-desc">upstream contribution</span>
            </span>
            <span class="entry-tag">PR #2754</span>
          </a>
        </li>
        <li class="entry-row">
          <a class="entry-link" href="https://github.com/faker-js/faker/pull/4020" target="_blank" rel="noopener">
            <span class="entry-main">
              <span class="entry-name">faker.js</span>
              <span class="entry-desc">upstream contribution</span>
            </span>
            <span class="entry-tag">PR #4020</span>
          </a>
        </li>
        <li class="entry-row">
          <a class="entry-link" href="https://github.com/Agenta-AI/agenta/pull/6453" target="_blank" rel="noopener">
            <span class="entry-main">
              <span class="entry-name">Agenta</span>
              <span class="entry-desc">upstream contribution</span>
            </span>
            <span class="entry-tag">PR #6453</span>
          </a>
        </li>
      </ul>
    </section>

    <section class="section" data-section="3" aria-label="Elsewhere" aria-hidden="true">
      <div class="sec-kicker">04 · elsewhere</div>
      <h2 class="sec-title">New Delhi, India.</h2>
      <p class="sec-lead">Studying IT at MAIT. Building reliable backend services, financial state machines, and AI tooling.</p>
      <ul class="entry-list">
        <li class="entry-row">
          <a class="entry-link" href="https://github.com/itsgintoki" target="_blank" rel="me noopener">
            <span class="entry-main"><span class="entry-name">GitHub</span></span>
            <span class="entry-tag">@itsgintoki</span>
          </a>
        </li>
        <li class="entry-row">
          <a class="entry-link" href="https://www.linkedin.com/in/ank1202/" target="_blank" rel="me noopener">
            <span class="entry-main"><span class="entry-name">LinkedIn</span></span>
            <span class="entry-tag">in/ank1202</span>
          </a>
        </li>
        <li class="entry-row">
          <a class="entry-link" href="resume.pdf?v=4" target="_blank" rel="noopener">
            <span class="entry-main"><span class="entry-name">Resume</span></span>
            <span class="entry-tag">PDF</span>
          </a>
        </li>
        <li class="entry-row entry-email">
          <a class="entry-link" href="mailto:sinhaankit12jan@gmail.com">
            <span class="entry-main"><span class="entry-name">Email</span></span>
            <span class="entry-tag">sinhaankit12jan@gmail.com</span>
          </a>
          <button class="copy-btn" id="copy-email" type="button" aria-label="Copy email address" title="Copy email address">copy</button>
        </li>
      </ul>
      <p class="sec-notes"><a href="now.html">Now &amp; stack</a> &middot; <a href="worlds.html" id="elsewhere-worlds-link">Infinite horizons playground &rarr;</a></p>
    </section>
  </div>
</main>

<figure class="horizon" id="horizon">
  <div class="horizon-bar">
    <div class="ride-controls">
      <button class="ride-btn" id="ride-prev" type="button" aria-label="Ride backward" title="Hold to ride backward (←)">‹</button>
      <button class="ride-btn" id="ride-next" type="button" aria-label="Ride forward" title="Hold to ride forward (→)">›</button>
      <span class="ride-hint" id="ride-hint">ride to explore</span>
      <span class="landmark-cue" id="landmark-cue" aria-hidden="true"></span>
    </div>
    <nav class="section-nav" id="section-nav" aria-label="Sections">
      <button class="sec-btn is-active" type="button" data-stop="0" aria-current="page" title="Intro (1)">01</button>
      <button class="sec-btn" type="button" data-stop="1" title="Selected work (2)">02</button>
      <button class="sec-btn" type="button" data-stop="2" title="Open source (3)">03</button>
      <button class="sec-btn" type="button" data-stop="3" title="Elsewhere (4)">04</button>
    </nav>
    <div class="horizon-pills">
      <div class="world-picker" id="world-picker">
        <button class="world-pill" id="world-pill" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="world-menu" title="Switch horizon world ([ / ])"><span class="world-pill-prefix">world: </span><span id="world-pill-name">delhi</span></button>
        <div class="world-menu" id="world-menu" role="menu" aria-label="Choose homepage world">
          <button class="world-opt is-active" type="button" role="menuitemradio" aria-checked="true" data-home-world="delhi"><span>New Delhi</span><span class="world-opt-meta">cyclist</span></button>
          <button class="world-opt" type="button" role="menuitemradio" aria-checked="false" data-home-world="himalayas"><span>Himalayas</span><span class="world-opt-meta">alpine</span></button>
          <button class="world-opt" type="button" role="menuitemradio" aria-checked="false" data-home-world="coast"><span>Coast</span><span class="world-opt-meta">konkan</span></button>
          <button class="world-opt" type="button" role="menuitemradio" aria-checked="false" data-home-world="nyc"><span>NYC</span><span class="world-opt-meta">skyline</span></button>
          <button class="world-opt" type="button" role="menuitemradio" aria-checked="false" data-home-world="moon"><span>Moon</span><span class="world-opt-meta">0.16g</span></button>
          <button class="world-opt" type="button" role="menuitemradio" aria-checked="false" data-home-world="tokyo"><span>Tokyo</span><span class="world-opt-meta">rail</span></button>
          <button class="world-opt" type="button" role="menuitemradio" aria-checked="false" data-home-world="thar"><span>Thar</span><span class="world-opt-meta">dunes</span></button>
          <button class="world-opt" type="button" role="menuitemradio" aria-checked="false" data-home-world="mariana"><span>Mariana</span><span class="world-opt-meta">trench</span></button>
          <a class="world-menu-playground" id="world-menu-playground" href="worlds.html"><span>Worlds playground</span><span aria-hidden="true">&rarr;</span></a>
        </div>
      </div>
      <span class="pills-sep" aria-hidden="true">&middot;</span>
      <button class="season-pill" id="season-pill" type="button" title="Cycle weather / atmosphere (S)">spring</button>
    </div>
  </div>
{svg_markup}
</figure>

<script>
(function(){{
  var WORLD_IDS = {world_ids_js};
  var WORLD_WEATHERS = {world_weathers_js};
  var WORLD_LABELS = {world_labels_js};
  var PAPER_COLORS = {paper_colors_js};
  var FAV_ACCENTS = {fav_accents_js};

  var rootEl = document.documentElement;
  var currentWorld = (rootEl.getAttribute("data-world") || "delhi").toLowerCase();
  if(WORLD_IDS.indexOf(currentWorld) < 0) currentWorld = "delhi";
  var initWeathers = WORLD_WEATHERS[currentWorld] || WORLD_WEATHERS.delhi;
  var initWeatherAttr = (rootEl.getAttribute("data-season") || initWeathers[0]).toLowerCase();
  var weatherIdx = Math.max(0, initWeathers.indexOf(initWeatherAttr));

  var btn = document.getElementById("theme-toggle");
  function effectiveTheme(){{
    var attr = rootEl.getAttribute("data-theme");
    if(attr === "light" || attr === "dark") return attr;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }}
  function activeWeatherName(){{
    var list = WORLD_WEATHERS[currentWorld] || WORLD_WEATHERS.delhi;
    return list[weatherIdx] || list[0];
  }}
  function syncFavicon(){{
    var el = document.getElementById("site-favicon");
    if(!el) return;
    var mode = effectiveTheme();
    var wMap = FAV_ACCENTS[mode] && FAV_ACCENTS[mode][currentWorld] ? FAV_ACCENTS[mode][currentWorld] : FAV_ACCENTS[mode].delhi;
    var weather = activeWeatherName();
    var hex = (wMap && wMap[weather]) || "#c84b31";
    el.setAttribute("href", "data:image/svg+xml," + encodeURIComponent("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='10' fill='" + hex + "'/><text x='32' y='42' text-anchor='middle' font-family='Georgia,serif' font-size='26' fill='white'>A</text></svg>"));
  }}
  function syncThemeColor(){{
    var metas = document.querySelectorAll('meta[name="theme-color"]');
    if(!metas.length) return;
    var mode = effectiveTheme();
    var wMap = PAPER_COLORS[mode] && PAPER_COLORS[mode][currentWorld] ? PAPER_COLORS[mode][currentWorld] : PAPER_COLORS[mode].delhi;
    var weather = activeWeatherName();
    var color = (wMap && wMap[weather]) || "#ffffff";
    metas[0].setAttribute("content", color);
    metas[0].removeAttribute("media");
    for(var i = 1; i < metas.length; i++) metas[i].parentNode.removeChild(metas[i]);
  }}
  function syncToggle(){{
    if(!btn) return;
    var dark = effectiveTheme() === "dark";
    btn.setAttribute("aria-pressed", dark ? "true" : "false");
    btn.title = dark ? "Switch to light mode (D)" : "Switch to dark mode (D)";
  }}
  var themeFastTimer = null;
  function toggleTheme(){{
    rootEl.classList.add("theme-fast");
    clearTimeout(themeFastTimer);
    themeFastTimer = setTimeout(function(){{ rootEl.classList.remove("theme-fast"); }}, 240);
    var next = effectiveTheme() === "dark" ? "light" : "dark";
    rootEl.setAttribute("data-theme", next);
    try{{ localStorage.setItem("theme", next); }}catch(e){{}}
    syncToggle();
    syncThemeColor();
    syncFavicon();
  }}
  syncToggle();
  syncThemeColor();
  syncFavicon();
  if(btn) btn.addEventListener("click", toggleTheme);
  if(window.matchMedia){{
    var mq = window.matchMedia("(prefers-color-scheme: dark)");
    if(mq.addEventListener) mq.addEventListener("change", function(){{ syncToggle(); syncThemeColor(); syncFavicon(); }});
  }}

  var coordsBtn = document.getElementById("coords-btn");
  var istTime = document.getElementById("ist-time");
  function updateIst(){{
    if(!istTime) return;
    try{{
      var t = new Intl.DateTimeFormat("en-GB", {{
        timeZone: "Asia/Kolkata",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false
      }}).format(new Date());
      istTime.textContent = t + " IST";
    }}catch(e){{
      istTime.textContent = "IST +05:30";
    }}
  }}
  if(coordsBtn){{
    coordsBtn.addEventListener("click", function(){{
      updateIst();
      coordsBtn.classList.toggle("show-time");
    }});
  }}

  var whisper = document.getElementById("whisper");
  var notedLinks = document.querySelectorAll("a[data-note]");
  notedLinks.forEach(function(link){{
    function show(){{
      if(!whisper) return;
      whisper.textContent = link.getAttribute("data-note") || "";
      whisper.classList.add("visible");
    }}
    function hide(){{
      if(!whisper) return;
      whisper.classList.remove("visible");
    }}
    link.addEventListener("mouseenter", show);
    link.addEventListener("mouseleave", hide);
    link.addEventListener("focus", show);
    link.addEventListener("blur", hide);
  }});

  var keysBtn = document.getElementById("keys-toggle");
  var keysWhisper = document.getElementById("keys-whisper");
  var keysOpen = false;
  var KEYS_TEXT = "\u2190/\u2192 ride \u00b7 Shift sprint \u00b7 Space hop \u00b7 [/] world \u00b7 S weather \u00b7 M sound \u00b7 D theme \u00b7 W playground \u00b7 / jump \u00b7 1\u20134";
  function setKeysOpen(on){{
    keysOpen = !!on;
    if(keysBtn){{
      keysBtn.classList.toggle("is-on", keysOpen);
      keysBtn.setAttribute("aria-pressed", keysOpen ? "true" : "false");
    }}
    if(keysWhisper){{
      if(keysOpen && keysWhisper.textContent !== KEYS_TEXT) keysWhisper.textContent = KEYS_TEXT;
      keysWhisper.classList.toggle("visible", keysOpen);
    }}
  }}
  if(keysBtn){{
    keysBtn.addEventListener("click", function(e){{
      e.stopPropagation();
      setKeysOpen(!keysOpen);
    }});
    document.addEventListener("click", function(e){{
      if(keysOpen && !keysBtn.contains(e.target) && (!keysWhisper || !keysWhisper.contains(e.target))){{
        setKeysOpen(false);
      }}
    }});
  }}

  var worldPicker = document.getElementById("world-picker");
  var worldPill = document.getElementById("world-pill");
  var worldPillName = document.getElementById("world-pill-name");
  var worldMenu = document.getElementById("world-menu");
  var worldOpts = Array.prototype.slice.call(document.querySelectorAll("[data-home-world]"));
  var worldsLinkTop = document.getElementById("worlds-link");
  var worldsLinkElse = document.getElementById("elsewhere-worlds-link");
  var worldsLinkMenu = document.getElementById("world-menu-playground");
  var seasonPill = document.getElementById("season-pill");
  var worldMenuOpen = false;
  var pedalTickAccum = 0;

  function setWorldMenuOpen(on){{
    worldMenuOpen = !!on;
    if(worldMenu) worldMenu.classList.toggle("is-open", worldMenuOpen);
    if(worldPill) worldPill.setAttribute("aria-expanded", worldMenuOpen ? "true" : "false");
  }}

  if(worldPill){{
    worldPill.addEventListener("click", function(e){{
      e.stopPropagation();
      setWorldMenuOpen(!worldMenuOpen);
    }});
  }}
  document.addEventListener("click", function(e){{
    if(worldMenuOpen && worldPicker && !worldPicker.contains(e.target)){{
      setWorldMenuOpen(false);
    }}
  }});

  function syncWorldUi(){{
    if(worldPillName) worldPillName.textContent = currentWorld;
    if(worldPill){{
      var label = WORLD_LABELS[currentWorld] || currentWorld;
      worldPill.setAttribute("aria-label", "Active horizon: " + label + ". Switch world");
    }}
    worldOpts.forEach(function(opt){{
      var on = opt.getAttribute("data-home-world") === currentWorld;
      opt.classList.toggle("is-active", on);
      opt.setAttribute("aria-checked", on ? "true" : "false");
    }});
    var href = "worlds.html#" + currentWorld;
    if(worldsLinkTop) worldsLinkTop.setAttribute("href", href);
    if(worldsLinkElse) worldsLinkElse.setAttribute("href", href);
    if(worldsLinkMenu) worldsLinkMenu.setAttribute("href", href);
  }}

  function setSoundSpeed(n){{ if(window.SiteSound) window.SiteSound.setSpeed(n); }}
  function playBell(){{ if(window.SiteSound) window.SiteSound.playBell(); }}
  function playHopSfx(){{
    if(!window.SiteSound) return;
    if(currentWorld === "delhi") window.SiteSound.playBell();
    else if(window.SiteSound.playHop) window.SiteSound.playHop(currentWorld);
    else window.SiteSound.playBell();
  }}
  function playSpokeTick(){{ if(window.SiteSound) window.SiteSound.playSpokeTick(); }}
  function playRipple(){{ if(window.SiteSound) window.SiteSound.playRipple(); }}
  function playKiteFlutter(){{ if(window.SiteSound) window.SiteSound.playKiteFlutter(); }}

  var seasonPinned = false;

  function setSeason(idx, manual){{
    var list = WORLD_WEATHERS[currentWorld] || WORLD_WEATHERS.delhi;
    weatherIdx = ((idx % list.length) + list.length) % list.length;
    var name = list[weatherIdx];
    rootEl.setAttribute("data-season", name);
    if(seasonPill){{
      seasonPill.textContent = name;
      seasonPill.setAttribute("aria-label", "Weather or atmosphere: " + name + ". Click to cycle");
    }}
    if(manual){{
      seasonPinned = true;
      try{{
        localStorage.setItem("season_" + currentWorld, name);
        localStorage.setItem("season_pinned_" + currentWorld, "1");
        if(currentWorld === "delhi"){{
          localStorage.setItem("season", name);
          localStorage.setItem("season_pinned", "1");
        }}
      }}catch(e){{}}
    }}
    syncThemeColor();
    syncFavicon();
    if(window.SiteSound) window.SiteSound.setSeason(name);
  }}

  function nextSeason(){{
    setSeason(weatherIdx + 1, true);
  }}

  var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if(seasonPill){{
    seasonPill.addEventListener("click", function(e){{
      e.stopPropagation();
      nextSeason();
    }});
  }}

  var sections = Array.prototype.slice.call(document.querySelectorAll(".section"));
  var secButtons = Array.prototype.slice.call(document.querySelectorAll(".sec-btn"));
  var sectionNav = document.getElementById("section-nav");
  var SECTION_HASHES = ["", "#work", "#oss", "#elsewhere"];
  var STOP_STEP = 720;
  var activeSecIdx = 0;

  function hashToStop(h){{
    if(!h) return 0;
    var k = h.toLowerCase();
    for(var i = 1; i < SECTION_HASHES.length; i++){{
      if(SECTION_HASHES[i] === k) return i;
    }}
    return 0;
  }}

  function syncUrlHash(idx){{
    if(!window.history || !window.history.replaceState) return;
    var targetHash = SECTION_HASHES[idx] || "";
    if((location.hash || "") === targetHash) return;
    var nextUrl = targetHash ? targetHash : (location.pathname + location.search);
    try{{ history.replaceState(null, "", nextUrl); }}catch(e){{}}
  }}

  function syncSectionState(idx, dir, skipHash){{
    if(idx === activeSecIdx){{
      if(!skipHash) syncUrlHash(idx);
      return;
    }}
    var moveDir = dir || (idx > activeSecIdx ? 1 : -1);
    var prev = sections[activeSecIdx];
    var next = sections[idx];
    if(prev){{
      prev.style.setProperty("--sec-dir", String(-moveDir));
      prev.classList.remove("active");
      prev.setAttribute("aria-hidden", "true");
    }}
    if(next){{
      next.style.setProperty("--sec-dir", String(moveDir));
      if(!reducedMotion) void next.offsetWidth;
      next.classList.add("active");
      next.removeAttribute("aria-hidden");
    }}
    activeSecIdx = idx;
    secButtons.forEach(function(b, bi){{
      var on = bi === idx;
      b.classList.toggle("is-active", on);
      if(on) b.setAttribute("aria-current", "page");
      else b.removeAttribute("aria-current");
    }});
    if(!skipHash) syncUrlHash(idx);
  }}

  var horizon = document.getElementById("horizon");
  var ridePrev = document.getElementById("ride-prev");
  var rideNext = document.getElementById("ride-next");
  var rideHint = document.getElementById("ride-hint");
  var landmarkCue = document.getElementById("landmark-cue");
  var svg = document.getElementById("horizon-svg");
  var biomeDefs = document.getElementById("biome-defs");
  var biomeSky = document.getElementById("biome-sky");
  var bgParallax = document.getElementById("bg-parallax");
  var terrainFill = document.getElementById("terrain-fill");
  var terrainLine = document.getElementById("terrain-line");
  var fxLayer = document.getElementById("fx-layer");
  var skyTrack = document.getElementById("sky-track");
  var worldTrack = document.getElementById("world-track");
  var waterTrack = document.getElementById("water-track");
  var kite = document.getElementById("kite");
  var ripples = document.getElementById("ripples");
  var runner = document.getElementById("runner");
  var runnerTilt = document.getElementById("runner-tilt");
  var vehicleBody = document.getElementById("vehicle-body");
  var DELHI_VEHICLE_HTML = vehicleBody ? vehicleBody.innerHTML : "";
  var wheelBack = document.getElementById("wheel-back");
  var wheelFront = document.getElementById("wheel-front");
  var legBack = document.getElementById("leg-back");
  var legFront = document.getElementById("leg-front");
  var propEl = null;
  var kiteTimer = null;

  var SVG_NS = "http://www.w3.org/2000/svg";
  var SEGMENTS = {segments_js};
  var INITIAL_SEQ = ["g0", "qutub", "g1", "india_gate", "g2", "safdarjung", "g3"];
  var GROVE_IDS = ["g0", "g1", "g2", "g3"];
  var ALL_MON_IDS = ["qutub", "india_gate", "safdarjung", "lotus", "humayun", "red_fort", "jama_masjid", "jantar_mantar", "signature_bridge", "purana_qila", "baoli", "rashtrapati", "hauz_khas", "connaught"];
  var NEW_MON_IDS = ["signature_bridge", "lotus", "jama_masjid", "jantar_mantar", "rashtrapati", "humayun", "purana_qila", "baoli", "red_fort", "hauz_khas", "connaught"];
  var OPEN_MON_IDS = ["qutub", "india_gate", "safdarjung"];

  function mulberry32(seed){{
    return function(){{
      seed |= 0;
      seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }};
  }}

  function shuffleWithSeed(arr, seed){{
    var copy = arr.slice();
    var rnd = mulberry32(seed);
    for(var i = copy.length - 1; i > 0; i--){{
      var j = Math.floor(rnd() * (i + 1));
      var tmp = copy[i];
      copy[i] = copy[j];
      copy[j] = tmp;
    }}
    return copy;
  }}

  var posDecks = {{}};
  var negDecks = {{}};
  function getDeck(dirKey, cycle){{
    var cache = dirKey > 0 ? posDecks : negDecks;
    if(cache[cycle]) return cache[cycle];
    var seed = dirKey > 0 ? (0x9E3779B9 ^ Math.imul(cycle + 1, 0x85EBCA6B)) : (0xC2B2AE35 ^ Math.imul(cycle + 1, 0x27D4EB2F));
    var deck;
    if(cycle === 0){{
      deck = shuffleWithSeed(NEW_MON_IDS, seed).concat(shuffleWithSeed(OPEN_MON_IDS, seed ^ 0x51F3A1));
    }}else{{
      deck = shuffleWithSeed(ALL_MON_IDS, seed);
      var prev = getDeck(dirKey, cycle - 1);
      if(deck[0] === prev[prev.length - 1]){{
        var swap = deck[0];
        deck[0] = deck[1];
        deck[1] = swap;
      }}
    }}
    cache[cycle] = deck;
    return deck;
  }}

  function pickDelhiSegId(idx){{
    if(idx >= 0 && idx < INITIAL_SEQ.length) return INITIAL_SEQ[idx];
    if((idx & 1) === 0){{
      var gr = mulberry32(0x4A3C2B1D ^ Math.imul(idx, 0x9E3779B1))();
      return GROVE_IDS[Math.floor(gr * GROVE_IDS.length)];
    }}
    if(idx >= INITIAL_SEQ.length){{
      var slot = (idx - INITIAL_SEQ.length) >> 1;
      var cyc = Math.floor(slot / ALL_MON_IDS.length);
      return getDeck(1, cyc)[slot - cyc * ALL_MON_IDS.length];
    }}else{{
      var nslot = (-idx - 1) >> 1;
      var ncyc = Math.floor(nslot / ALL_MON_IDS.length);
      return getDeck(-1, ncyc)[nslot - ncyc * ALL_MON_IDS.length];
    }}
  }}

  var packCache = new Map();
  var activePack = null;
  var biomeBoatXs = [];
  var particles = [];
  var worldLoadSeq = 0;

  var posChunks = [];
  var negChunks = [];
  var posFrontier = 0;
  var negFrontier = 0;
  var posStepCount = 0;
  var negStepCount = 0;
  var activeChunkEls = new Map();

  function activeSegMeta(id){{
    if(activePack && activePack.segments && activePack.segments[id]) return activePack.segments[id];
    return SEGMENTS[id];
  }}

  function pickSegId(idx){{
    if(activePack && activePack.cycle && activePack.cycle.length){{
      var cyc = activePack.cycle, n = cyc.length;
      return cyc[((idx % n) + n) % n];
    }}
    return pickDelhiSegId(idx);
  }}

  function ensureRightTo(maxX){{
    while(posFrontier < maxX){{
      var step = posStepCount++;
      var id = pickSegId(step);
      var meta = activeSegMeta(id);
      if(!meta) break;
      var w = meta.w;
      posChunks.push({{ idx: step, id: id, x0: posFrontier, x1: posFrontier + w }});
      posFrontier += w;
    }}
  }}

  function ensureLeftTo(minX){{
    while(negFrontier > minX){{
      var step = -(++negStepCount);
      var id = pickSegId(step);
      var meta = activeSegMeta(id);
      if(!meta) break;
      var w = meta.w;
      negChunks.push({{ idx: step, id: id, x0: negFrontier - w, x1: negFrontier }});
      negFrontier -= w;
    }}
  }}

  function renderWorldChunks(){{
    if(!worldTrack) return;
    if(currentWorld !== "delhi" && !activePack) return;
    var minV = worldX - 540;
    var maxV = worldX + 1980;
    ensureLeftTo(minV);
    ensureRightTo(maxV);

    var needed = new Set();
    var toAdd = [];
    for(var ni = negChunks.length - 1; ni >= 0; ni--){{
      var nc = negChunks[ni];
      if(nc.x1 >= minV && nc.x0 <= maxV){{
        needed.add(nc.idx);
        if(!activeChunkEls.has(nc.idx)) toAdd.push(nc);
      }}
    }}
    for(var pi = 0; pi < posChunks.length; pi++){{
      var pc = posChunks[pi];
      if(pc.x0 > maxV) break;
      if(pc.x1 >= minV){{
        needed.add(pc.idx);
        if(!activeChunkEls.has(pc.idx)) toAdd.push(pc);
      }}
    }}

    activeChunkEls.forEach(function(el, idx){{
      if(!needed.has(idx)){{
        if(el.parentNode) el.parentNode.removeChild(el);
        activeChunkEls.delete(idx);
      }}
    }});

    var prefix = activePack ? "#wseg-" : "#seg-";
    for(var k = 0; k < toAdd.length; k++){{
      var ch = toAdd[k];
      var u = document.createElementNS(SVG_NS, "use");
      u.setAttribute("href", prefix + ch.id);
      u.setAttribute("x", String(ch.x0));
      worldTrack.appendChild(u);
      activeChunkEls.set(ch.idx, u);
    }}
  }}

  function chunkAtWorldX(wx){{
    if(currentWorld !== "delhi" && !activePack) return null;
    if(wx >= 0){{
      ensureRightTo(wx + 1);
      var lo = 0, hi = posChunks.length - 1;
      while(lo <= hi){{
        var mid = (lo + hi) >> 1;
        var c = posChunks[mid];
        if(wx < c.x0) hi = mid - 1;
        else if(wx >= c.x1) lo = mid + 1;
        else return c;
      }}
    }}else{{
      ensureLeftTo(wx);
      var lo = 0, hi = negChunks.length - 1;
      while(lo <= hi){{
        var mid = (lo + hi) >> 1;
        var c = negChunks[mid];
        if(wx >= c.x1) hi = mid - 1;
        else if(wx < c.x0) lo = mid + 1;
        else return c;
      }}
    }}
    return null;
  }}

  var LANDMARK_FACTS = {{
    qutub: {{ tag: "qutub minar \u00b7 1199", note: "Qutub Minar (1199) \u2014 fluted red sandstone & marble minaret, Mehrauli." }},
    india_gate: {{ tag: "india gate \u00b7 1931", note: "India Gate (1931) \u2014 42m sandstone memorial arch on Kartavya Path." }},
    safdarjung: {{ tag: "safdarjung \u00b7 1754", note: "Safdarjung's Tomb (1754) \u2014 last monumental Mughal garden tomb in Delhi." }},
    lotus: {{ tag: "lotus temple \u00b7 1986", note: "Lotus Temple (1986) \u2014 27 marble-clad petals along Kalkaji." }},
    humayun: {{ tag: "humayun's tomb \u00b7 1570", note: "Humayun's Tomb (1570) \u2014 red sandstone charbagh precursor to the Taj." }},
    red_fort: {{ tag: "red fort \u00b7 1648", note: "Red Fort (1648) \u2014 Lahori Gate & sandstone walls of Shahjahanabad." }},
    jama_masjid: {{ tag: "jama masjid \u00b7 1656", note: "Jama Masjid (1656) \u2014 triple marble domes & striped minarets, Old Delhi." }},
    jantar_mantar: {{ tag: "jantar mantar \u00b7 1724", note: "Jantar Mantar (1724) \u2014 Samrat Yantra masonry sundial observatory." }},
    signature_bridge: {{ tag: "sig. bridge \u00b7 2018", note: "Signature Bridge (2018) \u2014 asymmetric steel pylon spanning the Yamuna." }},
    purana_qila: {{ tag: "purana qila \u00b7 1538", note: "Purana Qila (1538) \u2014 Sher Mandal observatory & sixteenth-century ramparts." }},
    baoli: {{ tag: "baoli \u00b7 14th c.", note: "Agrasen ki Baoli (14th c.) \u2014 108 descending stone steps off Hailey Road." }},
    rashtrapati: {{ tag: "raisina hill \u00b7 1929", note: "Raisina Hill (1929) \u2014 sandstone colonnades & copper dome at Central Vista." }},
    hauz_khas: {{ tag: "hauz khas \u00b7 1354", note: "Hauz Khas (1354) \u2014 riverside madrasa arches & Firoz Shah's dome." }},
    connaught: {{ tag: "connaught pl. \u00b7 1933", note: "Connaught Place (1933) \u2014 concentric Georgian colonnade around Central Park." }}
  }};
  var DELHI_BOAT_XS = [165, 508, 972, 1580, 2010, 2490];
  var hoverCue = "";
  var rideCue = "";
  var clickCue = "";
  var clickCueTimer = null;
  var whisperTimer = null;

  function syncLandmarkCue(){{
    if(!landmarkCue) return;
    var text = clickCue || hoverCue || rideCue;
    if(text){{
      if(rideHint && !rideHint.classList.contains("faded")) rideHint.classList.add("faded");
      if(landmarkCue.textContent !== text) landmarkCue.textContent = text;
      landmarkCue.classList.add("visible");
    }}else{{
      landmarkCue.classList.remove("visible");
    }}
  }}

  function flashLandmarkClick(tag, note){{
    clearTimeout(clickCueTimer);
    clickCue = tag || "";
    syncLandmarkCue();
    clickCueTimer = setTimeout(function(){{
      clickCue = "";
      syncLandmarkCue();
    }}, 2600);
    if(whisper && note && activeSecIdx === 0){{
      clearTimeout(whisperTimer);
      whisper.textContent = note;
      whisper.classList.add("visible");
      whisperTimer = setTimeout(function(){{
        whisper.classList.remove("visible");
      }}, 3200);
    }}
  }}

  function monumentAtWorldX(wx){{
    var ch = chunkAtWorldX(wx);
    if(!ch) return null;
    var meta = activeSegMeta(ch.id);
    if(!meta || !meta.name) return null;
    var lx = wx - ch.x0;
    return (lx >= meta.a && lx <= meta.b) ? {{ id: ch.id, meta: meta }} : null;
  }}

  function landmarkAtWorldX(wx){{
    var hit = monumentAtWorldX(wx);
    return hit ? hit.meta.name : "";
  }}

  function boatNearScreenX(sx){{
    var tw = currentWorld === "delhi" ? 2880 : 1440;
    var list = currentWorld === "delhi" ? DELHI_BOAT_XS : biomeBoatXs;
    if(!list.length) return null;
    var wx = wrapMod(sx + waterX, tw);
    for(var i = 0; i < list.length; i++){{
      if(Math.abs(wx - list[i]) <= 22) return list[i];
    }}
    return null;
  }}

  var TILE_W = 2880;
  var BG_TILE_W = 1440;
  var STOP_CYCLE = STOP_STEP * sections.length;
  var BASE_X = 556;
  var worldX = 0;
  var waterX = 0;
  var skyX = 0;
  var bgX = 0;
  var wheelAngle = 0;
  var crankAngle = 0.7;
  var totalDist = 0;
  var jumpOffset = 0;
  var jumpVel = 0;
  var jumpBuffer = 0;
  var runnerLean = 0;
  var leanPending = false;
  var lastTime = null;
  var vel = 0;
  var leftDown = false;
  var rightDown = false;
  var shiftDown = false;
  var btnDir = 0;
  var inputDir = 0;
  var dragging = false;
  var dragMoved = false;
  var dragStartX = 0;
  var lastPointerX = 0;
  var lastPointerTime = 0;
  var dragVel = 0;
  var suppressClick = false;
  var autoActive = false;
  var autoTargetX = 0;
  var rainRippleCooldown = 0;
  var rafId = null;

  function activeBaseY(){{
    return currentWorld === "delhi" ? 220 : 222;
  }}
  function activeCruise(){{
    return activePack && activePack.cruise ? activePack.cruise : 325;
  }}
  function activeSprint(){{
    return currentWorld === "delhi" ? 480 : Math.round(activeCruise() * 1.48);
  }}
  function activeGravity(){{
    return activePack && activePack.gravity ? activePack.gravity : 760;
  }}
  function activeJumpVel(){{
    return activePack && activePack.jumpVel ? activePack.jumpVel : -185;
  }}
  function activeDrag(){{
    return activePack && activePack.drag ? activePack.drag : 4.2;
  }}

  function terrainY(wx){{
    if(!activePack || !activePack.terrain || !activePack.terrain.amp) return activeBaseY();
    var t = activePack.terrain;
    return activeBaseY() + t.amp * Math.sin(wx * t.freq) + (t.amp2 || 0) * Math.cos(wx * (t.freq2 || t.freq * 2.1));
  }}

  function terrainSlopeDeg(wx){{
    if(!activePack || !activePack.terrain || !activePack.terrain.amp) return 0;
    var dy = terrainY(wx + 8) - terrainY(wx - 8);
    return Math.atan2(dy, 16) * 180 / Math.PI;
  }}

  function updateTerrainPath(){{
    if(!terrainLine || !terrainFill) return;
    if(currentWorld === "delhi" || !activePack){{
      terrainLine.setAttribute("d", "");
      terrainFill.setAttribute("d", "");
      return;
    }}
    var dLine = "", dFill = "";
    var sloped = !!(activePack.terrain && activePack.terrain.amp);
    for(var sx = -96; sx <= 1536; sx += 24){{
      var y = terrainY(sx + worldX).toFixed(1);
      dLine += (sx === -96 ? "M" : "L") + sx + " " + y;
      if(sloped) dFill += (sx === -96 ? "M" : "L") + sx + " " + y;
    }}
    if(sloped) dFill += "L1536 241L-96 241Z";
    terrainLine.setAttribute("d", dLine);
    terrainFill.setAttribute("d", dFill);
  }}

  function renderBiomeSky(mode){{
    if(!biomeSky) return;
    var stars = '<g class="sky-stars" stroke="none">';
    for(var i = 0; i < 30; i++){{
      var sx = 42 + (i * 49) % 1365;
      var sy = 69 + (i * 29) % 82;
      stars += '<circle fill="var(--illus-ink)" opacity="' + (0.35 + (i % 4) * 0.16).toFixed(2) + '" cx="' + sx + '" cy="' + sy + '" r="' + (i % 3 === 0 ? "1.15" : "0.7") + '"/>';
    }}
    stars += '</g>';

    if(mode === "lunar"){{
      biomeSky.innerHTML = stars +
        '<g class="sky-orb" style="cursor:pointer"><circle class="illus-water" cx="235" cy="104" r="16.5" stroke-width="1.35"/><path class="illus-sage" stroke-width="1.15" d="M225 99q5-6 11-2t4 8q-4 5-10 2t-5-8Z"/><path class="illus-sage" stroke-width="1.05" d="M240 107q4-1 5 4t-5 4"/><path class="illus-ink" opacity="0.45" stroke-width="0.9" d="M224 92a17 17 0 0 1 22 22"/></g>' +
        '<path id="meteor-hit" class="lunar-meteor illus-gold" stroke-width="1.2" d="M840 78l34 14"/>';
    }}else if(mode === "abyss"){{
      biomeSky.innerHTML = stars +
        '<g class="sky-orb" style="cursor:pointer"><path class="illus-water" stroke-width="1.2" d="M222 104q13-14 26 0z"/><path class="illus-gold" stroke-width="0.95" opacity="0.7" d="M228 105q-2 10 1 16M235 105v18M242 105q2 10-1 16"/></g>' +
        '<circle class="abyss-bubble illus-water" cx="480" cy="180" r="2.2" stroke-width="1"/>' +
        '<circle class="abyss-bubble illus-gold" style="animation-delay:-2.1s" cx="920" cy="190" r="1.8" stroke-width="1"/>' +
        '<circle class="abyss-bubble illus-water" style="animation-delay:-3.7s" cx="1180" cy="176" r="2.6" stroke-width="1"/>';
    }}else{{
      var birds = mode === "coast"
        ? '<path class="illus-ink" opacity="0.65" stroke-width="1.15" d="M880 96q4-4 8 0 4-4 8 0M940 110q3-3 6 0 3-3 6 0M1080 90q4-4 8 0 4-4 8 0"/>'
        : '<path class="illus-ink" opacity="0.52" stroke-width="1.15" d="M980 96q3-3 6 0 3-3 6 0M1050 112q2.5-2.5 5 0 2.5-2.5 5 0"/>';
      biomeSky.innerHTML = stars +
        '<g class="sky-orb" style="cursor:pointer"><circle class="illus-gold" cx="235" cy="104" r="13.5" stroke-width="1.4"/><circle class="illus-gold" cx="235" cy="104" r="24" stroke-width="0.85" stroke-dasharray="3 7" opacity="0.45"/></g>' +
        birds;
    }}
  }}

  function renderVehicle(type){{
    if(!vehicleBody) return;
    propEl = null; legFront = null; legBack = null; wheelBack = null; wheelFront = null;
    if(currentWorld === "delhi"){{
      vehicleBody.innerHTML = DELHI_VEHICLE_HTML;
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
      legFront = document.getElementById("leg-front");
      legBack = document.getElementById("leg-back");
      return;
    }}
    if(type === "rover"){{
      vehicleBody.innerHTML =
        '<g id="wheel-back" transform="translate(-10 -5)"><circle class="illus-gold" cx="0" cy="0" r="5" stroke-width="1.35"/><path class="illus-amber" stroke-width="1" d="M-4 0h8M0-4v8"/></g>' +
        '<g id="wheel-front" transform="translate(10 -5)"><circle class="illus-gold" cx="0" cy="0" r="5" stroke-width="1.35"/><path class="illus-amber" stroke-width="1" d="M-4 0h8M0-4v8"/></g>' +
        '<path class="illus-ink" stroke-width="1.3" d="M-10-5l4-5h12l4 5"/>' +
        '<path class="illus-red" fill="var(--paper)" stroke-width="1.4" d="M-11-10h22v-6h-22Z"/>' +
        '<path class="illus-water" stroke-width="1.2" d="M4-16v-8l5-4"/>';
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
    }}else if(type === "shinkansen"){{
      vehicleBody.innerHTML =
        '<g id="wheel-back" transform="translate(-11 -4)"><circle class="illus-gold" cx="0" cy="0" r="4" stroke-width="1.2"/><path class="illus-ink" stroke-width="0.7" d="M-3 0h6"/></g>' +
        '<g id="wheel-front" transform="translate(10 -4)"><circle class="illus-gold" cx="0" cy="0" r="4" stroke-width="1.2"/><path class="illus-ink" stroke-width="0.7" d="M-3 0h6"/></g>' +
        '<path class="illus-ink" fill="var(--paper)" stroke-width="1.4" d="M-16-6h26q9 0 11-5-4-4-11-4h-26z"/>' +
        '<path class="illus-red" stroke-width="1.3" d="M-15-9h27"/>' +
        '<path class="illus-water" stroke-width="1.15" d="M4-13h8l3 2"/>';
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
    }}else if(type === "buggy"){{
      vehicleBody.innerHTML =
        '<g id="wheel-back" transform="translate(-10 -6.5)"><circle class="illus-ink" cx="0" cy="0" r="6.5" stroke-width="1.4"/><path class="illus-amber" stroke-width="0.9" d="M-5 0h10M0-5v10"/></g>' +
        '<g id="wheel-front" transform="translate(11 -5.5)"><circle class="illus-ink" cx="0" cy="0" r="5.5" stroke-width="1.35"/><path class="illus-amber" stroke-width="0.9" d="M-4 0h8M0-4v8"/></g>' +
        '<path class="illus-red" stroke-width="1.4" d="M-10-6.5l5-5h11l5 6"/>' +
        '<path class="illus-gold" stroke-width="1.3" d="M-6-11.5l4-7h9l3 7"/>';
      wheelBack = document.getElementById("wheel-back");
      wheelFront = document.getElementById("wheel-front");
    }}else if(type === "sub"){{
      vehicleBody.innerHTML =
        '<path class="illus-water" fill="var(--paper)" stroke-width="1.45" d="M-14-12q0-6 14-6t15 6q0 6-15 6t-14-6z"/>' +
        '<path class="illus-gold" stroke-width="1.3" d="M-4-18v-5h8v5"/>' +
        '<circle class="illus-gold" cx="6" cy="-12" r="2.6" stroke-width="1.15"/>' +
        '<path id="sub-prop" class="illus-red" stroke-width="1.3" d="M-17-16v8M-15-12h-4"/>';
      propEl = document.getElementById("sub-prop");
    }}else{{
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
    }}
  }}

  function initParticles(worldId){{
    if(!fxLayer) return;
    fxLayer.innerHTML = "";
    particles = [];
    if(worldId === "delhi") return;
    for(var i = 0; i < 14; i++){{
      var el = document.createElementNS(SVG_NS, "line");
      var x = (i * 109 + 37) % 1440;
      var y = 84 + (i * 43) % 126;
      var len = worldId === "tokyo" ? 11 : (worldId === "mariana" || worldId === "moon") ? 1.6 : 6;
      el.setAttribute("class", "fx-mote");
      el.setAttribute("stroke-width", (worldId === "mariana" || worldId === "moon") ? "1.3" : "0.95");
      fxLayer.appendChild(el);
      particles.push({{ el: el, x: x, y: y, len: len, spd: 18 + (i % 5) * 9 }});
    }}
    updateParticles(0);
  }}

  function updateParticles(dt){{
    if(!particles.length || !activePack) return;
    var isMariana = activePack.id === "mariana";
    var isMoon = activePack.id === "moon";
    var wind = isMoon ? (-vel * 0.28) : ((isMariana ? -8 : -22) - vel * 0.48);
    for(var i = 0; i < particles.length; i++){{
      var p = particles[i];
      if(dt > 0){{
        p.x = wrapMod(p.x + (wind - ((isMariana || isMoon) ? 0 : p.spd)) * dt, 1460);
        if(isMariana) p.y = 84 + wrapMod(p.y - 84 - p.spd * 0.55 * dt, 132);
      }}
      var len = isMoon ? (1.4 + Math.min(6, Math.abs(vel) * 0.015)) : (p.len + Math.min(18, Math.abs(vel) * 0.032));
      p.el.setAttribute("x1", p.x.toFixed(1));
      p.el.setAttribute("y1", p.y.toFixed(1));
      p.el.setAttribute("x2", (isMariana ? p.x : p.x + len).toFixed(1));
      p.el.setAttribute("y2", (isMariana ? p.y - 4.5 : p.y).toFixed(1));
    }}
  }}

  function spawnLandPuff(sx, sy){{
    if(!fxLayer || reducedMotion) return;
    for(var i = -1; i <= 1; i += 2){{
      var c = document.createElementNS(SVG_NS, "circle");
      c.setAttribute("class", "dust-puff");
      c.setAttribute("cx", (sx + i * 7).toFixed(1));
      c.setAttribute("cy", (sy - 1.5).toFixed(1));
      c.setAttribute("r", "1.4");
      c.setAttribute("stroke-width", "1.05");
      fxLayer.appendChild(c);
      (function(node){{ setTimeout(function(){{ if(node.parentNode) node.parentNode.removeChild(node); }}, 460); }})(c);
    }}
  }}

  var ossPulse = document.getElementById("oss-pulse");
  if(ossPulse && window.fetch){{
    fetch("activity.json").then(function(r){{ return r.ok ? r.json() : null; }}).then(function(data){{
      if(!data || !data.totalContributions) return;
      var repos = (data.contributedTo ? data.contributedTo.length : 0) + (data.otherRepositories || 0);
      var days = Array.isArray(data.contributions) ? data.contributions.slice(-98) : [];
      var weeks = [];
      for(var i = 0; i < days.length; i += 7){{
        var sum = 0;
        for(var j = 0; j < 7 && i + j < days.length; j++){{
          sum += Number(days[i + j].count || 0);
        }}
        weeks.push(sum);
      }}
      var maxW = Math.max.apply(null, weeks.concat([1]));
      var bars = weeks.map(function(w, idx){{
        var h = w > 0 ? Math.max(2.5, Math.round((w / maxW) * 12)) : 1.5;
        var y = 13 - h;
        var cls = w >= maxW * 0.65 && w > 0 ? "oss-bar hot" : "oss-bar";
        var op = w > 0 ? (0.35 + (w / maxW) * 0.55).toFixed(2) : "0.14";
        return '<rect class="' + cls + '" x="' + (idx * 6) + '" y="' + y.toFixed(1) + '" width="4" height="' + h.toFixed(1) + '" rx="1" fill-opacity="' + op + '"/>';
      }}).join("");
      var svgStr = bars ? '<svg width="' + (weeks.length * 6 - 2) + '" height="14" viewBox="0 0 ' + (weeks.length * 6 - 2) + ' 14" aria-hidden="true">' + bars + '</svg>' : "";
      ossPulse.innerHTML = svgStr + '<span>' + data.totalContributions + ' contributions · ' + repos + ' repos · 1 yr</span>';
      ossPulse.classList.add("ready");
    }}).catch(function(){{}});
  }}

  function wrapMod(v, m){{
    return ((v % m) + m) % m;
  }}

  function shortestDelta(from, toMod){{
    return wrapMod(toMod - from + STOP_CYCLE * 0.5, STOP_CYCLE) - STOP_CYCLE * 0.5;
  }}

  function setCycling(active){{
    rootEl.classList.toggle("is-cycling", !!(active && !reducedMotion));
  }}

  function legPathDelhi(angle){{
    var fx = -0.5 + 2.4 * Math.cos(angle);
    var fy = -7 + 2.4 * Math.sin(angle);
    var dx = fx;
    var dy = fy + 14;
    var d = Math.min(8.8, Math.max(1.0, Math.hypot(dx, dy)));
    var L = 4.6;
    var h = Math.sqrt(Math.max(0, L * L - d * d * 0.25));
    var mx = dx * 0.5;
    var my = -14 + dy * 0.5;
    var kx = mx + (dy / d) * h;
    var ky = my - (dx / d) * h;
    return "M0-14L" + kx.toFixed(1) + " " + ky.toFixed(1) + "L" + fx.toFixed(1) + " " + fy.toFixed(1);
  }}

  function syncRunnerPose(moving){{
    var bobScale = (!reducedMotion && jumpOffset === 0 && moving) ? Math.min(1, Math.abs(vel) / 80) : 0;
    var bob = bobScale * Math.sin(crankAngle * 2) * 0.45;
    var gy = terrainY(BASE_X + worldX);
    if(runner){{
      runner.setAttribute("transform", "translate(" + BASE_X + " " + (gy + jumpOffset + bob).toFixed(2) + ")");
    }}
    var slope = terrainSlopeDeg(BASE_X + worldX);
    var targetLean = jumpOffset < 0
      ? Math.max(-7, Math.min(6, jumpVel * 0.028))
      : Math.max(-14, Math.min(14, slope + vel * (currentWorld === "delhi" ? 0.014 : 0.010)));
    if(runnerTilt){{
      runnerTilt.setAttribute("transform", Math.abs(runnerLean) > 0.15 ? "rotate(" + runnerLean.toFixed(1) + " 0 -6)" : "");
    }}
    return targetLean;
  }}

  function advanceWorld(dx){{
    if(!dx) return;
    worldX += dx;
    var waterWrap = currentWorld === "delhi" ? TILE_W : BG_TILE_W;
    waterX = wrapMod(waterX + dx * (currentWorld === "delhi" ? 0.55 : 0.34), waterWrap);
    skyX = wrapMod(skyX + dx * 0.18, TILE_W);
    bgX = wrapMod(bgX + dx * 0.25, BG_TILE_W);
    wheelAngle = wrapMod(wheelAngle + (dx / (currentWorld === "delhi" ? 9 : 6)) * (180 / Math.PI), 360);
    crankAngle = wrapMod(crankAngle + dx * 0.14, Math.PI * 2);

    renderWorldChunks();
    if(activePack) updateTerrainPath();
    if(worldTrack) worldTrack.setAttribute("transform", "translate(" + (-worldX).toFixed(2) + " 0)");
    if(waterTrack) waterTrack.setAttribute("transform", "translate(" + (-waterX).toFixed(2) + " 0)");
    if(skyTrack && currentWorld === "delhi") skyTrack.setAttribute("transform", "translate(" + (-skyX).toFixed(2) + " 0)");
    if(bgParallax && activePack) bgParallax.setAttribute("transform", "translate(" + (-bgX).toFixed(2) + " 0)");

    var vType = activePack ? activePack.vehicle : "delhi";
    var wBackPos = vType === "rover" ? "translate(-10 -5)" : vType === "shinkansen" ? "translate(-11 -4)" : vType === "buggy" ? "translate(-10 -6.5)" : "translate(-7 -6)";
    var wFrontPos = vType === "rover" ? "translate(10 -5)" : vType === "shinkansen" ? "translate(10 -4)" : vType === "buggy" ? "translate(11 -5.5)" : "translate(9 -6)";
    if(wheelBack) wheelBack.setAttribute("transform", wBackPos + " rotate(" + wheelAngle.toFixed(1) + ")");
    if(wheelFront) wheelFront.setAttribute("transform", wFrontPos + " rotate(" + wheelAngle.toFixed(1) + ")");
    if(propEl){{
      var py = Math.sin(crankAngle * 1.4) * 2.5;
      propEl.setAttribute("d", "M-17 " + (-16 + py).toFixed(1) + "v8M-15-12h-4");
    }}
    if(legFront && legBack){{
      if(currentWorld === "delhi"){{
        legFront.setAttribute("d", legPathDelhi(crankAngle));
        legBack.setAttribute("d", legPathDelhi(crankAngle + Math.PI));
      }}else{{
        var fkx = 1.5 + Math.cos(crankAngle) * 2.8, fky = -9.5 + Math.sin(crankAngle) * 2.2;
        var ffx = Math.cos(crankAngle) * 3.4, ffy = -6 + Math.sin(crankAngle) * 2.0;
        legFront.setAttribute("d", "M0-14 " + fkx.toFixed(1) + " " + fky.toFixed(1) + " " + ffx.toFixed(1) + " " + ffy.toFixed(1));
        var bkx = 1.5 + Math.cos(crankAngle + Math.PI) * 2.8, bky = -9.5 + Math.sin(crankAngle + Math.PI) * 2.2;
        var bfx = Math.cos(crankAngle + Math.PI) * 3.4, bfy = -6 + Math.sin(crankAngle + Math.PI) * 2.0;
        legBack.setAttribute("d", "M0-14 " + bkx.toFixed(1) + " " + bky.toFixed(1) + " " + bfx.toFixed(1) + " " + bfy.toFixed(1));
      }}
    }}

    totalDist += Math.abs(dx);
    if(vType !== "sub"){{
      pedalTickAccum += Math.abs(dx);
      if(pedalTickAccum >= 46){{
        pedalTickAccum %= 46;
        playSpokeTick();
      }}
    }}
    if(totalDist > 75 && rideHint && !rideHint.classList.contains("faded")){{
      rideHint.classList.add("faded");
    }}

    var riderWorldX = BASE_X + worldX;
    var nextRideCue = landmarkAtWorldX(riderWorldX);
    if(nextRideCue !== rideCue){{
      rideCue = nextRideCue;
      syncLandmarkCue();
    }}

    var stopIdx = Math.floor(wrapMod(worldX + STOP_STEP * 0.5, STOP_CYCLE) / STOP_STEP);
    if(stopIdx !== activeSecIdx){{
      syncSectionState(stopIdx, dx >= 0 ? 1 : -1);
      if(!seasonPinned) setSeason(stopIdx, false);
    }}
  }}

  function clearWorldLayers(){{
    if(biomeDefs) biomeDefs.innerHTML = "";
    if(worldTrack) worldTrack.innerHTML = "";
    if(bgParallax) bgParallax.innerHTML = "";
    if(biomeSky) biomeSky.innerHTML = "";
    if(fxLayer) fxLayer.innerHTML = "";
    if(ripples) ripples.innerHTML = "";
    activeChunkEls.clear();
    posChunks = [];
    negChunks = [];
    posFrontier = 0;
    negFrontier = 0;
    posStepCount = 0;
    negStepCount = 0;
    biomeBoatXs = [];
    particles = [];
  }}

  function applyBiomePack(data){{
    if(!data) return;
    activePack = data;
    clearWorldLayers();

    if(data.bgParallax && biomeDefs && bgParallax){{
      var bgG = document.createElementNS(SVG_NS, "g");
      bgG.setAttribute("id", "bg-tile");
      bgG.innerHTML = data.bgParallax;
      biomeDefs.appendChild(bgG);
      bgParallax.innerHTML = '<use href="#bg-tile"/><use href="#bg-tile" x="1440"/>';
      bgParallax.setAttribute("transform", "translate(0 0)");
    }}

    if(data.segments && biomeDefs){{
      Object.keys(data.segments).forEach(function(id){{
        var g = document.createElementNS(SVG_NS, "g");
        g.setAttribute("id", "wseg-" + id);
        g.innerHTML = data.segments[id].svg;
        biomeDefs.appendChild(g);
      }});
    }}

    if(data.boats && biomeDefs && waterTrack){{
      var wG = document.createElementNS(SVG_NS, "g");
      wG.setAttribute("id", "biome-water-tile");
      wG.innerHTML = data.boats;
      biomeDefs.appendChild(wG);
      waterTrack.innerHTML = '<use href="#biome-water-tile"/><use href="#biome-water-tile" x="1440"/>';
      var m, re = /translate\\((\\d+(?:\\.\\d+)?)/g;
      while((m = re.exec(data.boats)) !== null){{
        biomeBoatXs.push(parseFloat(m[1]));
      }}
    }}else if(waterTrack){{
      waterTrack.innerHTML = "";
    }}

    renderBiomeSky(data.skyMode);
    renderVehicle(data.vehicle);
    initParticles(data.id);
    renderWorldChunks();
    updateTerrainPath();
    if(worldTrack) worldTrack.setAttribute("transform", "translate(" + (-worldX).toFixed(2) + " 0)");
    if(waterTrack) waterTrack.setAttribute("transform", "translate(0 0)");
    runnerLean = terrainSlopeDeg(BASE_X + worldX);
    syncRunnerPose(false);
    var cueName = landmarkAtWorldX(BASE_X + worldX);
    if(cueName !== rideCue){{ rideCue = cueName; syncLandmarkCue(); }}
  }}

  function setWorld(id, manual){{
    var nextId = (id || "").toLowerCase();
    if(WORLD_IDS.indexOf(nextId) < 0) return;
    currentWorld = nextId;
    rootEl.setAttribute("data-world", nextId);
    if(manual){{
      try{{ localStorage.setItem("world", nextId); }}catch(e){{}}
    }}

    var ws = WORLD_WEATHERS[nextId] || WORLD_WEATHERS.delhi;
    var savedW = null;
    var savedPin = false;
    try{{
      savedW = localStorage.getItem("season_" + nextId) || (nextId === "delhi" ? localStorage.getItem("season") : null);
      savedPin = (localStorage.getItem("season_pinned_" + nextId) || (nextId === "delhi" ? localStorage.getItem("season_pinned") : "")) === "1";
    }}catch(e){{}}
    var sIdx = savedW ? ws.indexOf(savedW) : -1;
    seasonPinned = (sIdx >= 0 && savedPin);
    setSeason(sIdx >= 0 ? sIdx : (activeSecIdx % ws.length), false);
    syncWorldUi();
    if(window.SiteSound){{
      window.SiteSound.setBiome(nextId);
      window.SiteSound.setSeason(activeWeatherName());
    }}

    vel = 0;
    autoActive = false;
    jumpOffset = 0;
    jumpVel = 0;
    jumpBuffer = 0;
    runnerLean = 0;
    waterX = 0;
    skyX = 0;
    bgX = 0;
    if(skyTrack) skyTrack.setAttribute("transform", "translate(0 0)");
    worldX = activeSecIdx * STOP_STEP;
    hoverCue = "";
    rideCue = "";
    clickCue = "";
    syncLandmarkCue();

    var seq = ++worldLoadSeq;
    if(nextId === "delhi"){{
      activePack = null;
      clearWorldLayers();
      if(waterTrack){{
        waterTrack.innerHTML = '<use href="#water-tile"/><use href="#water-tile" x="2880"/>';
        waterTrack.setAttribute("transform", "translate(0 0)");
      }}
      updateTerrainPath();
      renderVehicle("delhi");
      renderWorldChunks();
      if(worldTrack) worldTrack.setAttribute("transform", "translate(" + (-worldX).toFixed(2) + " 0)");
      syncRunnerPose(false);
      var dCue = landmarkAtWorldX(BASE_X + worldX);
      if(dCue){{ rideCue = dCue; syncLandmarkCue(); }}
      if(manual) flashLandmarkClick(WORLD_LABELS[nextId] || nextId, "");
      return;
    }}

    if(manual) flashLandmarkClick(WORLD_LABELS[nextId] || nextId, "");
    if(packCache.has(nextId)){{
      applyBiomePack(packCache.get(nextId));
      return;
    }}
    var p = (window.__initWorldId === nextId && window.__initWorldPromise)
      ? window.__initWorldPromise
      : (window.fetch ? fetch("worlds/" + nextId + ".json").then(function(r){{ return r.ok ? r.json() : null; }}).catch(function(){{ return null; }}) : Promise.resolve(null));
    p.then(function(data){{
      if(data) packCache.set(nextId, data);
      if(seq !== worldLoadSeq || currentWorld !== nextId) return;
      if(data) applyBiomePack(data);
    }});
  }}

  function nextWorld(){{
    var idx = (WORLD_IDS.indexOf(currentWorld) + 1) % WORLD_IDS.length;
    setWorld(WORLD_IDS[idx], true);
  }}
  function prevWorld(){{
    var idx = (WORLD_IDS.indexOf(currentWorld) - 1 + WORLD_IDS.length) % WORLD_IDS.length;
    setWorld(WORLD_IDS[idx], true);
  }}

  worldOpts.forEach(function(opt){{
    opt.addEventListener("click", function(e){{
      e.stopPropagation();
      var wId = opt.getAttribute("data-home-world");
      setWorldMenuOpen(false);
      if(wId) setWorld(wId, true);
    }});
  }});

  window.SiteWorld = {{
    getWorld: function(){{ return currentWorld; }},
    setWorld: function(id){{ setWorld(id, true); }},
    nextWorld: nextWorld,
    prevWorld: prevWorld,
    getWeather: activeWeatherName,
    setWeather: function(name){{
      var list = WORLD_WEATHERS[currentWorld] || WORLD_WEATHERS.delhi;
      var idx = list.indexOf(name);
      if(idx >= 0) setSeason(idx, true);
    }},
    nextWeather: nextSeason
  }};

  // Initial state hydration
  var savedSeason = null;
  var savedPinned = false;
  try{{
    savedSeason = localStorage.getItem("season_" + currentWorld) || (currentWorld === "delhi" ? localStorage.getItem("season") : null);
    savedPinned = (localStorage.getItem("season_pinned_" + currentWorld) || (currentWorld === "delhi" ? localStorage.getItem("season_pinned") : "")) === "1";
  }}catch(e){{}}
  var curWeathers = WORLD_WEATHERS[currentWorld] || WORLD_WEATHERS.delhi;
  var savedIdx = savedSeason ? curWeathers.indexOf(savedSeason) : -1;
  if(savedPinned && savedIdx >= 0) seasonPinned = true;

  var initStop = hashToStop(location.hash);
  if(initStop > 0){{
    worldX = initStop * STOP_STEP;
    syncSectionState(initStop, 1, true);
    setSeason(savedPinned && savedIdx >= 0 ? savedIdx : (initStop % curWeathers.length), false);
    totalDist = 0;
  }}else{{
    setSeason(savedIdx >= 0 ? savedIdx : weatherIdx, false);
  }}
  syncWorldUi();

  var WORLD_VEHICLES = {{ delhi: "delhi", himalayas: "bike", coast: "bike", nyc: "bike", moon: "rover", tokyo: "shinkansen", thar: "buggy", mariana: "sub" }};
  if(currentWorld === "delhi"){{
    renderWorldChunks();
    if(worldTrack) worldTrack.setAttribute("transform", "translate(" + (-worldX).toFixed(2) + " 0)");
    syncRunnerPose(false);
  }}else{{
    if(waterTrack) waterTrack.innerHTML = "";
    renderVehicle(WORLD_VEHICLES[currentWorld] || "bike");
    syncRunnerPose(false);
    var initSeq = ++worldLoadSeq;
    var initP = (window.__initWorldId === currentWorld && window.__initWorldPromise)
      ? window.__initWorldPromise
      : (window.fetch ? fetch("worlds/" + currentWorld + ".json").then(function(r){{ return r.ok ? r.json() : null; }}).catch(function(){{ return null; }}) : Promise.resolve(null));
    initP.then(function(data){{
      if(data) packCache.set(currentWorld, data);
      if(initSeq !== worldLoadSeq || currentWorld !== (data && data.id)) return;
      if(data) applyBiomePack(data);
    }});
  }}

  window.addEventListener("DOMContentLoaded", function(){{
    if(window.SiteSound){{
      window.SiteSound.setBiome(currentWorld);
      window.SiteSound.setSeason(activeWeatherName());
    }}
  }});

  window.addEventListener("hashchange", function(){{
    var s = hashToStop(location.hash);
    if(s !== activeSecIdx) goToStop(s);
  }});

  function ensureLoop(){{
    if(rafId === null){{
      lastTime = null;
      rafId = requestAnimationFrame(tick);
    }}
  }}

  function goToStop(idx){{
    var targetMod = ((idx % sections.length) + sections.length) % sections.length * STOP_STEP;
    var rem = shortestDelta(worldX, targetMod);
    if(Math.abs(rem) < 1){{
      advanceWorld(rem);
      autoActive = false;
      vel = 0;
      return;
    }}
    if(reducedMotion){{
      advanceWorld(rem);
      return;
    }}
    autoTargetX = worldX + rem;
    autoActive = true;
    ensureLoop();
  }}

  secButtons.forEach(function(b){{
    b.addEventListener("click", function(e){{
      e.stopPropagation();
      var idx = parseInt(b.getAttribute("data-stop"), 10);
      if(!isNaN(idx)) goToStop(idx);
    }});
  }});

  function hop(){{
    var jv = activeJumpVel();
    if(activePack && activePack.vehicle === "sub"){{
      var gy = terrainY(worldX + BASE_X);
      var minOff = 96 - gy;
      if(jumpOffset <= minOff + 3){{
        jumpOffset = minOff;
        if(jumpVel < 0) jumpVel = 0;
        return;
      }}
      jumpVel = jv * (jumpOffset < minOff * 0.55 ? 0.72 : 1);
      playHopSfx();
      ensureLoop();
      return;
    }}
    if(jumpOffset >= -2 && jumpVel >= -20){{
      jumpOffset = Math.min(0, jumpOffset);
      jumpVel = jv;
      jumpBuffer = 0;
      playHopSfx();
      ensureLoop();
    }}else{{
      jumpBuffer = 0.18;
      ensureLoop();
    }}
  }}

  function tugKite(){{
    if(!kite || currentWorld !== "delhi") return;
    kite.classList.remove("tug");
    void kite.offsetWidth;
    kite.classList.add("tug");
    playKiteFlutter();
    clearTimeout(kiteTimer);
    kiteTimer = setTimeout(function(){{ kite.classList.remove("tug"); }}, 360);
  }}

  function spawnRipple(x, y, quiet){{
    if(!ripples) return;
    var el = document.createElementNS(SVG_NS, "ellipse");
    el.setAttribute("cx", x.toFixed(1));
    el.setAttribute("cy", y.toFixed(1));
    el.setAttribute("rx", "2");
    el.setAttribute("ry", "0.8");
    el.setAttribute("class", "water-ripple");
    ripples.appendChild(el);
    if(!quiet) playRipple();
    setTimeout(function(){{ if(el.parentNode) el.parentNode.removeChild(el); }}, 1000);
  }}

  function renderFrame(dt){{
    var cruise = activeCruise();
    var sprint = activeSprint();
    var grav = activeGravity();
    var jv = activeJumpVel();
    var drag = activeDrag();

    if(!dragging){{
      if(inputDir !== 0){{
        autoActive = false;
        var targetVel = inputDir * (shiftDown ? sprint : cruise);
        vel += (targetVel - vel) * Math.min(1, 10 * dt);
        if(vel !== 0) advanceWorld(vel * dt);
      }}else if(autoActive){{
        var rem = autoTargetX - worldX;
        if(Math.abs(rem) <= 1.5){{
          advanceWorld(rem);
          autoActive = false;
          vel = 0;
        }}else{{
          var aTargetVel = (rem >= 0 ? 1 : -1) * Math.min(420, Math.max(120, Math.abs(rem) * 3.0));
          vel += (aTargetVel - vel) * Math.min(1, 10 * dt);
          var step = vel * dt;
          if(Math.sign(step) === Math.sign(rem) && Math.abs(step) >= Math.abs(rem)){{
            advanceWorld(rem);
            autoActive = false;
            vel = 0;
          }}else if(step !== 0){{
            advanceWorld(step);
          }}
        }}
      }}else if(vel !== 0){{
        vel *= Math.exp(-drag * dt);
        if(Math.abs(vel) < 1.2) vel = 0;
        if(vel !== 0) advanceWorld(vel * dt);
      }}
    }}

    var moving = dragging ? dragMoved : Math.abs(vel) > 4;
    setCycling(moving);
    setSoundSpeed(moving ? Math.min(1, Math.abs(vel) / cruise) : 0);
    updateParticles(dt);

    var wName = activeWeatherName();
    if(moving && !reducedMotion && (wName === "monsoon" || wName === "rain") && currentWorld !== "moon" && currentWorld !== "thar"){{
      rainRippleCooldown -= dt;
      if(rainRippleCooldown <= 0){{
        rainRippleCooldown = 0.45 + Math.random() * 0.55;
        spawnRipple(120 + Math.random() * 1200, 249 + Math.random() * 22, true);
      }}
    }}

    if(jumpBuffer > 0) jumpBuffer = Math.max(0, jumpBuffer - dt);
    if(jumpOffset < 0 || jumpVel !== 0){{
      jumpOffset += jumpVel * dt;
      jumpVel += grav * dt;
      if(activePack && activePack.vehicle === "sub"){{
        var minSub = 96 - terrainY(worldX + BASE_X);
        if(jumpOffset < minSub){{
          jumpOffset = minSub;
          if(jumpVel < 0) jumpVel = 0;
        }}
      }}
      if(jumpOffset >= 0 && jumpVel > 0){{
        var impact = jumpVel;
        jumpOffset = 0;
        jumpVel = 0;
        if(activePack){{
          spawnLandPuff(BASE_X, terrainY(BASE_X + worldX));
          if(window.SiteSound && window.SiteSound.playLand) window.SiteSound.playLand(impact, currentWorld);
        }}
        if(jumpBuffer > 0){{
          jumpBuffer = 0;
          jumpVel = jv;
          playHopSfx();
        }}
      }}
    }}

    var targetLean = syncRunnerPose(moving);
    runnerLean += (targetLean - runnerLean) * Math.min(1, 14 * dt);
    if(Math.abs(runnerLean - targetLean) < 0.08) runnerLean = targetLean;
    leanPending = Math.abs(runnerLean - targetLean) > 0.08;
    if(runnerTilt){{
      runnerTilt.setAttribute("transform", Math.abs(runnerLean) > 0.15 ? "rotate(" + runnerLean.toFixed(1) + " 0 -6)" : "");
    }}
  }}

  function tick(now){{
    rafId = null;
    var dt = lastTime === null ? 0.016 : Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
    lastTime = now;
    renderFrame(dt);
    if(autoActive || inputDir !== 0 || vel !== 0 || dragging || jumpOffset < 0 || jumpVel !== 0 || leanPending){{
      rafId = requestAnimationFrame(tick);
    }}else{{
      setCycling(false);
      setSoundSpeed(0);
    }}
  }}

  function bindRideButton(el, dir){{
    if(!el) return;
    function startHold(e){{
      e.stopPropagation();
      e.preventDefault();
      autoActive = false;
      btnDir = dir;
      el.classList.add("active");
      if(el.setPointerCapture){{ try{{ el.setPointerCapture(e.pointerId); }}catch(_){{}} }}
      syncInputDir();
    }}
    function stopHold(e){{
      e.stopPropagation();
      if(e.type === "pointerleave" && el.hasPointerCapture && e.pointerId !== undefined && el.hasPointerCapture(e.pointerId)) return;
      if(el.releasePointerCapture && e.pointerId !== undefined){{ try{{ el.releasePointerCapture(e.pointerId); }}catch(_){{}} }}
      if(btnDir === dir) btnDir = 0;
      el.classList.remove("active");
      syncInputDir();
    }}
    el.addEventListener("pointerdown", startHold);
    el.addEventListener("pointerup", stopHold);
    el.addEventListener("pointercancel", stopHold);
    el.addEventListener("lostpointercapture", stopHold);
    el.addEventListener("pointerleave", stopHold);
    el.addEventListener("click", function(e){{ e.stopPropagation(); }});
  }}
  bindRideButton(ridePrev, -1);
  bindRideButton(rideNext, 1);

  if(horizon && svg){{
    function svgCoords(e){{
      var rect = svg.getBoundingClientRect();
      if(!rect.width || !rect.height) return null;
      var vbW = 1440, vbH = 214;
      var scale = Math.max(rect.width / vbW, rect.height / vbH);
      var renderedW = vbW * scale;
      var renderedH = vbH * scale;
      var offsetX = (rect.width - renderedW) / 2;
      var offsetY = rect.height - renderedH;
      return {{
        sx: (e.clientX - rect.left - offsetX) / scale,
        sy: 62 + (e.clientY - rect.top - offsetY) / scale
      }};
    }}

    horizon.addEventListener("pointerdown", function(e){{
      if(e.button !== undefined && e.button !== 0 && e.pointerType === "mouse") return;
      if((worldPicker && worldPicker.contains(e.target)) || (seasonPill && seasonPill.contains(e.target)) || (sectionNav && sectionNav.contains(e.target)) || (ridePrev && ridePrev.contains(e.target)) || (rideNext && rideNext.contains(e.target))) return;
      if(worldMenuOpen) setWorldMenuOpen(false);
      autoActive = false;
      dragging = true;
      dragMoved = false;
      dragStartX = e.clientX;
      lastPointerX = e.clientX;
      lastPointerTime = performance.now();
      dragVel = 0;
      vel = 0;
      if(horizon.setPointerCapture){{
        try{{ horizon.setPointerCapture(e.pointerId); }}catch(err){{}}
      }}
      ensureLoop();
    }});

    horizon.addEventListener("pointermove", function(e){{
      if(!dragging){{
        if(e.pointerType === "mouse"){{
          var pt = svgCoords(e);
          var nextHover = "";
          if(pt && pt.sy >= 242){{
            if(currentWorld === "delhi"){{
              nextHover = boatNearScreenX(pt.sx) !== null ? "yamuna sailboat" : "yamuna river";
            }}else if(activePack){{
              nextHover = activePack.waterLabel || "";
            }}
          }}else if(pt && pt.sy >= 66 && pt.sy <= 240){{
            if(currentWorld === "delhi"){{
              if(pt.sx >= 100 && pt.sx <= 165 && pt.sy <= 132) nextHover = (effectiveTheme() === "dark" ? "moon" : "sun") + " · weather";
              else if(pt.sx >= 1250 && pt.sx <= 1340 && pt.sy <= 135) nextHover = "patang · tug";
              else nextHover = landmarkAtWorldX(pt.sx + worldX);
            }}else if(activePack){{
              if(e.target && e.target.id === "meteor-hit") nextHover = "perseid bolide · lunar sky";
              else if(pt.sx >= 195 && pt.sx <= 275 && pt.sy <= 135) nextHover = (activePack.skyCue || "sky") + " · " + activeWeatherName();
              else nextHover = landmarkAtWorldX(pt.sx + worldX);
            }}
          }}
          if(nextHover !== hoverCue){{
            hoverCue = nextHover;
            syncLandmarkCue();
          }}
        }}
        return;
      }}
      var now = performance.now();
      if(!dragMoved && Math.abs(e.clientX - dragStartX) > 5){{
        dragMoved = true;
        suppressClick = true;
      }}
      if(dragMoved){{
        var stepX = e.clientX - lastPointerX;
        var dx = -stepX;
        advanceWorld(dx);
        var dtMs = Math.max(8, now - lastPointerTime);
        dragVel = (dx / dtMs) * 1000;
        lastPointerX = e.clientX;
        lastPointerTime = now;
        setCycling(true);
      }}
    }});

    svg.addEventListener("pointerleave", function(){{
      if(hoverCue){{
        hoverCue = "";
        syncLandmarkCue();
      }}
    }});

    function endDrag(e){{
      if(!dragging) return;
      dragging = false;
      if(horizon.releasePointerCapture){{
        try{{ horizon.releasePointerCapture(e.pointerId); }}catch(err){{}}
      }}
      if(dragMoved){{
        if(performance.now() - lastPointerTime < 90){{
          vel = Math.max(-340, Math.min(340, dragVel));
        }}
        ensureLoop();
        setTimeout(function(){{ suppressClick = false; }}, 0);
      }}
    }}
    horizon.addEventListener("pointerup", endDrag);
    horizon.addEventListener("pointercancel", endDrag);

    horizon.addEventListener("click", function(e){{
      if(suppressClick){{
        suppressClick = false;
        return;
      }}
      if((worldPicker && worldPicker.contains(e.target)) || (seasonPill && seasonPill.contains(e.target)) || (sectionNav && sectionNav.contains(e.target)) || (ridePrev && ridePrev.contains(e.target)) || (rideNext && rideNext.contains(e.target))) return;
      var pt = svgCoords(e);
      if(!pt){{ hop(); return; }}
      var sx = pt.sx, sy = pt.sy;

      if(sy >= 242){{
        if(currentWorld === "moon" || currentWorld === "thar"){{
          spawnLandPuff(sx, Math.min(266, Math.max(246, sy)));
          if(window.SiteSound && window.SiteSound.playLand) window.SiteSound.playLand(120, currentWorld);
          if(activePack) flashLandmarkClick(activePack.waterLabel, activePack.waterFact);
        }}else{{
          var ry = Math.min(273, Math.max(248, sy));
          spawnRipple(sx, ry);
          if(currentWorld === "delhi" && boatNearScreenX(sx) !== null){{
            setTimeout(function(){{ spawnRipple(sx + 6, Math.min(274, ry + 2), true); }}, 180);
            flashLandmarkClick("yamuna boat \u00b7 okhla", "Wooden skiff drifting along the Yamuna embankment.");
          }}else if(activePack){{
            flashLandmarkClick(activePack.waterLabel, activePack.waterFact);
          }}
        }}
      }}else if(currentWorld === "delhi" && sx >= 100 && sx <= 165 && sy >= 68 && sy <= 132){{
        nextSeason();
      }}else if(currentWorld === "delhi" && sx >= 1250 && sx <= 1340 && sy <= 135){{
        tugKite();
      }}else if(currentWorld !== "delhi" && e.target && e.target.id === "meteor-hit"){{
        flashLandmarkClick("perseid bolide \u00b7 lunar sky", "Micrometeorite streak flashing unfiltered through lunar vacuum.");
        if(window.SiteSound && window.SiteSound.playMilestone) window.SiteSound.playMilestone("moon");
      }}else if(currentWorld !== "delhi" && sx >= 195 && sx <= 275 && sy >= 68 && sy <= 135){{
        nextSeason();
        if(activePack) flashLandmarkClick((activePack.skyCue || "sky") + " \u00b7 " + activeWeatherName(), "");
      }}else{{
        var mon = Math.abs(sx - BASE_X) > 26 ? monumentAtWorldX(sx + worldX) : null;
        if(mon){{
          if(currentWorld === "delhi" && LANDMARK_FACTS[mon.id]){{
            var fact = LANDMARK_FACTS[mon.id];
            playSpokeTick();
            flashLandmarkClick(fact.tag, fact.note);
          }}else if(mon.meta){{
            playSpokeTick();
            flashLandmarkClick(mon.meta.name, mon.meta.fact || "");
          }}else{{
            hop();
          }}
        }}else{{
          hop();
        }}
      }}
    }});
  }}

  var copyEmailBtn = document.getElementById("copy-email");
  if(copyEmailBtn){{
    var copyTimer = null;
    copyEmailBtn.addEventListener("click", function(e){{
      e.stopPropagation();
      var addr = "sinhaankit12jan@gmail.com";
      function markCopied(){{
        clearTimeout(copyTimer);
        copyEmailBtn.textContent = "copied";
        copyEmailBtn.classList.add("is-copied");
        copyTimer = setTimeout(function(){{
          copyEmailBtn.textContent = "copy";
          copyEmailBtn.classList.remove("is-copied");
        }}, 1800);
      }}
      if(navigator.clipboard && navigator.clipboard.writeText){{
        navigator.clipboard.writeText(addr).then(markCopied).catch(function(){{}});
      }}else{{
        var ta = document.createElement("textarea");
        ta.value = addr;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try{{ if(document.execCommand("copy")) markCopied(); }}catch(err){{}}
        document.body.removeChild(ta);
      }}
    }});
  }}

  var sectionsBox = document.getElementById("sections");
  if(sectionsBox){{
    var swipeX = 0, swipeY = 0, swipeT = 0, swiping = false;
    sectionsBox.addEventListener("touchstart", function(e){{
      if(e.touches.length !== 1) return;
      swiping = true;
      swipeX = e.touches[0].clientX;
      swipeY = e.touches[0].clientY;
      swipeT = performance.now();
    }}, {{ passive: true }});
    sectionsBox.addEventListener("touchend", function(e){{
      if(!swiping || !e.changedTouches.length) return;
      swiping = false;
      var t = e.changedTouches[0];
      var dx = t.clientX - swipeX;
      var dy = t.clientY - swipeY;
      var dt = performance.now() - swipeT;
      if(Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.5 && dt < 650){{
        goToStop(dx < 0 ? activeSecIdx + 1 : activeSecIdx - 1);
      }}
    }}, {{ passive: true }});
  }}

  window.addEventListener("wheel", function(e){{
    if(e.ctrlKey) return;
    var inHorizon = horizon && horizon.contains(e.target);
    var noVScroll = document.documentElement.scrollHeight <= window.innerHeight + 2;
    var horizDominant = Math.abs(e.deltaX) > Math.abs(e.deltaY);
    if(!inHorizon && !noVScroll && !horizDominant) return;
    var delta = Math.abs(e.deltaX) >= Math.abs(e.deltaY) ? e.deltaX : e.deltaY;
    if(!delta) return;
    e.preventDefault();
    autoActive = false;
    var d = e.deltaMode === 1 ? delta * 16 : delta;
    var impulse = Math.max(-55, Math.min(55, d * 0.32));
    vel = Math.max(-290, Math.min(290, vel + impulse));
    ensureLoop();
  }}, {{ passive: false }});

  function syncInputDir(){{
    var kDir = (rightDown ? 1 : 0) - (leftDown ? 1 : 0);
    inputDir = kDir !== 0 ? kDir : btnDir;
    if(inputDir !== 0){{
      autoActive = false;
      ensureLoop();
    }}
  }}

  document.addEventListener("click", function(e){{
    if(e.detail > 0 && e.target && e.target.closest){{
      var el = e.target.closest("button, a[href]");
      if(el) el.blur();
    }}
  }}, true);

  document.addEventListener("keydown", function(e){{
    if(e.metaKey || e.ctrlKey || e.altKey) return;
    if(document.querySelector(".cmd-backdrop.is-open")) return;
    if(e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.tagName === "SELECT" || e.target.isContentEditable)) return;
    shiftDown = !!e.shiftKey;
    if(e.key === "ArrowRight"){{
      e.preventDefault();
      rightDown = true;
      syncInputDir();
    }}else if(e.key === "ArrowLeft"){{
      e.preventDefault();
      leftDown = true;
      syncInputDir();
    }}else if(e.code === "Space" || e.key === " "){{
      var focusedCtrl = e.target && e.target.closest ? e.target.closest("button, a[href], [role='button']") : null;
      if(!focusedCtrl){{
        e.preventDefault();
        if(!e.repeat) hop();
      }}
    }}else if(e.key === "d" || e.key === "D"){{
      toggleTheme();
    }}else if(e.key === "s" || e.key === "S"){{
      nextSeason();
    }}else if(e.key === "["){{
      prevWorld();
    }}else if(e.key === "]"){{
      nextWorld();
    }}else if(e.key === "w" || e.key === "W"){{
      window.location.href = "worlds.html#" + currentWorld;
    }}else if(e.key === "?"){{
      setKeysOpen(!keysOpen);
    }}else if(e.key === "Escape"){{
      if(worldMenuOpen) setWorldMenuOpen(false);
      if(keysOpen) setKeysOpen(false);
    }}else if(e.key >= "1" && e.key <= "4"){{
      goToStop(parseInt(e.key, 10) - 1);
    }}
  }});

  document.addEventListener("keyup", function(e){{
    shiftDown = !!e.shiftKey;
    if(e.key === "ArrowRight"){{
      rightDown = false;
      syncInputDir();
    }}else if(e.key === "ArrowLeft"){{
      leftDown = false;
      syncInputDir();
    }}
  }});

  window.addEventListener("blur", function(){{
    leftDown = false;
    rightDown = false;
    shiftDown = false;
    btnDir = 0;
    if(ridePrev) ridePrev.classList.remove("active");
    if(rideNext) rideNext.classList.remove("active");
    syncInputDir();
  }});
}})();
</script>

</body>
</html>
'''

out = Path(__file__).resolve().parent.parent / "index.html"
if "--check" in sys.argv[1:]:
    current = out.read_text(encoding="utf-8") if out.exists() else None
    if current != html_doc:
        raise SystemExit(f"Drift detected: {out} is out of date. Run python3 scripts/build_index.py")
    print("OK", out, len(html_doc), "bytes")
else:
    out.write_text(html_doc, encoding="utf-8")
    print("Wrote", out, len(html_doc), "bytes")
