"""Shared SVG drawing primitives, path batching, and palette metadata for index.html and worlds/*.json."""
import json
import math

def f(n):
    v = round(n, 1)
    if v == 0: return "0"
    return str(int(v)) if v == int(v) else f"{v:.1f}"

def pts_d(pts, closed=False):
    if not pts: return ""
    out = [f"M{f(pts[0][0])} {f(pts[0][1])}"] + [f"L{f(x)} {f(y)}" for x, y in pts[1:]]
    if closed: out.append("Z")
    return "".join(out)

def wline(rng, x1, y1, x2, y2, step=12.0, amp=0.65):
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1e-3: return f"M{f(x1)} {f(y1)}"
    n, nx, ny = max(1, int(round(dist / step))), -dy / dist, dx / dist
    pts = [(x1, y1)] + [(x1 + dx * (i / n) + nx * rng.uniform(-amp, amp), y1 + dy * (i / n) + ny * rng.uniform(-amp, amp)) for i in range(1, n)] + [(x2, y2)]
    return pts_d(pts)

def wpoly(rng, points, closed=False, step=12.0, amp=0.6):
    if len(points) < 2: return ""
    all_pts, full = list(points) + ([points[0]] if closed else []), []
    for i in range(len(all_pts) - 1):
        x1, y1 = all_pts[i]; x2, y2 = all_pts[i + 1]
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist < 1e-3: continue
        n, nx, ny = max(1, int(round(dist / step))), -dy / dist, dx / dist
        if i == 0: full.append((x1, y1))
        for k in range(1, n):
            t, off = k / n, rng.uniform(-amp, amp)
            full.append((x1 + dx * t + nx * off, y1 + dy * t + ny * off))
        full.append((x2, y2))
    return pts_d(full, closed) if full else ""

def wbox(rng, x1, y1, x2, y2, closed=False, step=10.0, amp=0.45):
    pts = [(x1, y2), (x1, y1), (x2, y1), (x2, y2)] if not closed else [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    return wpoly(rng, pts, closed=closed, step=step, amp=amp)

def warch(rng, cx, base_y, r, leg_h, amp=0.5):
    s = max(2, int(leg_h / 10))
    pts = [(cx - r + rng.uniform(-amp, amp), base_y - (i / s) * leg_h) for i in range(s + 1)]
    pts += [(cx + r * math.cos(math.pi * (1 - i / 10)) + rng.uniform(-amp, amp), (base_y - leg_h) - r * math.sin(math.pi * (1 - i / 10)) + rng.uniform(-amp, amp)) for i in range(1, 10)]
    pts += [(cx + r + rng.uniform(-amp, amp), (base_y - leg_h) + (i / s) * leg_h) for i in range(s + 1)]
    return pts_d(pts)

def wdome(rng, cx, base_y, rx, ry, pointed=0.0, amp=0.45, steps=16):
    pts = []
    for i in range(steps + 1):
        ang = math.pi * (1 - i / steps)
        y = base_y - ry * math.sin(ang) - (pointed * (math.sin(ang) ** 3) if pointed else 0)
        pts.append((cx + rx * math.cos(ang) + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)))
    return pts_d(pts)

def wcircle(rng, cx, cy, r, steps=16, amp=0.45):
    return pts_d([(cx + r * math.cos(2 * math.pi * i / steps) + rng.uniform(-amp, amp), cy + r * math.sin(2 * math.pi * i / steps) + rng.uniform(-amp, amp)) for i in range(steps)], closed=True)

def wpetal(rng, cx, base_y, tip_x, tip_y, bulge_x, mid_y, amp=0.4):
    dx, dy = tip_x - cx, tip_y - base_y
    return pts_d([(cx, base_y), (bulge_x + rng.uniform(-amp, amp), mid_y), (tip_x + rng.uniform(-amp * 0.5, amp * 0.5), tip_y), (cx + dx * 0.35 + rng.uniform(-amp, amp), base_y + dy * 0.52), (cx, base_y)], closed=True)

class Seg:
    """Path collector merging consecutive stroke-only <path> commands with matching style into one DOM element."""
    __slots__ = ("id", "width", "name", "a", "b", "fact", "items")

    def __init__(self, seg_id, width, name="", a=0, b=0, fact=""):
        self.id, self.width, self.name, self.a, self.b, self.fact, self.items = seg_id, width, name, a, b, fact, []

    def p(self, d, cls="illus-ink", sw=1.4, op=1.0, fill="none", raw=""):
        if d: self.items.append(("path", (cls, sw, op, fill, raw), d))

    def raw(self, svg_frag):
        if svg_frag: self.items.append(("raw", svg_frag))

    def hatch(self, rng, x1, y1, x2, y2, spacing=5.5, cls="illus-amber", sw=0.85, op=0.38):
        y = y1 + spacing * 0.5
        while y < y2 - 1:
            self.p(wline(rng, x1, y, x2, y, step=14, amp=0.25), cls, sw, op)
            y += spacing

    def dhatch(self, rng, x1, y1, x2, y2, spacing=5.5, cls="illus-red", sw=0.7, op=0.34):
        w, h, c = x2 - x1, y2 - y1, -(y2 - y1) + spacing * 0.5
        while c < w:
            xs = [p for p in ((x1, y1 - c) if y1 <= y1 - c <= y2 else None, (x2, y1 + w - c) if y1 <= y1 + w - c <= y2 else None, (x1 + c, y1) if x1 < x1 + c < x2 else None, (x1 + h + c, y2) if x1 < x1 + h + c < x2 else None) if p]
            if len(xs) >= 2: self.p(wline(rng, xs[0][0], xs[0][1], xs[1][0], xs[1][1], 8, 0.3), cls, sw, op)
            c += spacing

    def craters(self, rng, cx, base_y, rx, ry):
        self.p(wpoly(rng, [(cx - rx, base_y), (cx - rx * 0.55, base_y - ry), (cx + rx * 0.35, base_y - ry * 0.82), (cx + rx, base_y)], False, 8, 0.7), "illus-ink", 1.2, fill="var(--paper,var(--bg))", raw='fill-opacity="0.7"')
        self.p(wline(rng, cx - rx * 0.35, base_y - ry * 0.4, cx - rx * 0.1, base_y - 4, 6, 0.4), "illus-amber", 0.9, 0.6)

    def arches(self, rng, water_y=240, n=None):
        n_a = n if n is not None else max(3, round(self.width / 32))
        step, r = self.width / n_a, min(11.0, (self.width / n_a) * 0.35)
        for k in range(n_a): self.p(warch(rng, (k + 0.5) * step, water_y, r, 7, 0.3), "illus-amber", 0.95, 0.78)

    def tree(self, rng, cx, base_y, h, r, cls="illus-sage", inner_w=None):
        self.p(wline(rng, cx, base_y, cx + rng.uniform(-2, 2), base_y - h * 0.6, 8, 0.5), "illus-trunk", 1.3)
        if h > 28:
            self.p(wline(rng, cx, base_y - h * 0.45, cx - r * 0.4, base_y - h * 0.68, 7, 0.4), "illus-trunk", 1.0)
            self.p(wline(rng, cx, base_y - h * 0.52, cx + r * 0.42, base_y - h * 0.72, 7, 0.4), "illus-trunk", 1.0)
        cy, rx, ry = base_y - h * 0.74, (inner_w or r), r
        if inner_w:
            pts = [(cx + rx * math.cos(2 * math.pi * i / 14) + rng.uniform(-0.9, 0.9), cy + ry * math.sin(2 * math.pi * i / 14) + rng.uniform(-0.9, 0.9)) for i in range(14)]
            self.p(pts_d(pts, True), f"{cls} leaf-fill", 1.35)
        else:
            self.p(wcircle(rng, cx, cy, r, 14, 0.9), f"{cls} leaf-fill", 1.35)
        self.p(wcircle(rng, cx - rx * 0.25, cy - ry * 0.12, min(rx, ry) * 0.52, 10, 0.7), cls, 0.95, 0.6)

    def pine(self, rng, cx, base_y, h, w, cls="illus-sage"):
        self.p(wline(rng, cx, base_y, cx, base_y - h * 0.42, 8, 0.4), "illus-trunk", 1.35)
        for yb, yt, tw in ((base_y - h * 0.25, base_y - h * 0.62, w), (base_y - h * 0.48, base_y - h * 0.82, w * 0.76), (base_y - h * 0.68, base_y - h, w * 0.52)):
            self.p(wpoly(rng, [(cx - tw, yb), (cx, yt), (cx + tw, yb)], True, 9, 0.7), f"{cls} leaf-fill", 1.25)

    def palm(self, rng, cx, base_y, h, tilt, cls="illus-sage"):
        tx, ty = cx + tilt, base_y - h
        self.p(wpoly(rng, [(cx, base_y), (cx + tilt * 0.45, base_y - h * 0.55), (tx, ty)], False, 8, 0.55), "illus-trunk", 1.6)
        for deg in (-155, -125, -80, -35, 10, 40):
            a = math.radians(deg)
            self.p(wpoly(rng, [(tx, ty), (tx + math.cos(a) * 10, ty + math.sin(a) * 8 - 3), (tx + math.cos(a) * 18, ty + math.sin(a) * 12 + 4)], False, 6, 0.5), cls, 1.15)

    def render(self, sep="\n"):
        out, cur_key, cur_ds = [], None, []
        def flush():
            nonlocal cur_key, cur_ds
            if not cur_ds: return
            cls, sw, op, fill, raw = cur_key
            attrs = [f'class="{cls}"'] + ([f'fill="{fill}"'] if fill != "none" else []) + [f'stroke-width="{sw}"'] + ([f'opacity="{op}"'] if op < 1.0 else []) + ([raw] if raw else [])
            out.append(f'<path {" ".join(attrs)} d="{"".join(cur_ds)}"/>')
            cur_key, cur_ds = None, []
        for item in self.items:
            if item[0] == "raw":
                flush(); out.append(item[1])
            else:
                _, key, d = item
                if key == cur_key and key[3] == "none": cur_ds.append(d)
                else: flush(); cur_key, cur_ds = key, [d]
        flush()
        return sep.join(out)

WORLD_IDS = ["delhi", "himalayas", "coast", "nyc", "moon", "tokyo", "thar", "mariana"]
WORLD_LABELS = {"delhi": "New Delhi", "himalayas": "Himalayas", "coast": "Coast", "nyc": "NYC", "moon": "Moon", "tokyo": "Tokyo", "thar": "Thar", "mariana": "Mariana"}
WORLD_WEATHERS = {
    "delhi": ["spring", "summer", "monsoon", "autumn"], "himalayas": ["clear", "mist", "snow", "autumn"],
    "coast": ["breeze", "sun", "monsoon", "mist"], "nyc": ["spring", "summer", "autumn", "snow"],
    "moon": ["earthshine", "solar", "eclipse", "night"], "tokyo": ["sakura", "summer", "autumn", "rain"],
    "thar": ["clear", "mirage", "dust", "night-wind"], "mariana": ["abyss", "vents", "biolum", "current"],
}
# Tuple: (paper, ink, muted, rule_rgb, sky, hor, red, gold, amber, sage, trunk, water, sun, badge_a, border_a, hover_a)
THEMES = {
    "delhi": {
        "spring": {"light": ("#ffffff", "#191918", "#5a5955", "25,25,24", "rgba(222,176,56,0.055)", "rgba(105,155,86,0.045)", "#c84b31", "#deb038", "#dc7248", "#699b56", "#7d5a44", "#5892cb", "0.85", "0.04", "0.22", "0.06"), "dark": ("#0d0d0c", "#ece9e1", "#9d978c", "236,233,225", "rgba(236,192,84,0.055)", "rgba(126,181,107,0.045)", "#e06b50", "#ecc054", "#ea8861", "#7eb56b", "#9c7a62", "#70a8df", "0.85", "0.06", "0.22", "0.08")},
        "summer": {"light": ("#fdf6e7", "#221c13", "#6e5f4a", "34,28,19", "rgba(230,163,24,0.14)", "rgba(216,95,37,0.09)", "#cf5628", "#e6a318", "#d85f25", "#939843", "#7d5a44", "#4b8dc9", "0.96", "0.04", "0.21", "0.06"), "dark": ("#16110b", "#f4ead7", "#b09b7e", "244,234,215", "rgba(242,183,56,0.11)", "rgba(234,120,70,0.08)", "#ea7846", "#f2b738", "#e8743c", "#a7ab56", "#9c7a62", "#649fd8", "0.96", "0.06", "0.22", "0.08")},
        "monsoon": {"light": ("#eef3f7", "#141c24", "#4f5f6e", "20,28,36", "rgba(58,117,173,0.15)", "rgba(72,125,88,0.08)", "#9f5244", "#8a9b68", "#7a8a6b", "#487d58", "#7d5a44", "#3a75ad", "0.28", "0.045", "0.21", "0.06"), "dark": ("#0a1118", "#e2ebf3", "#8497aa", "226,235,243", "rgba(89,149,204,0.13)", "rgba(95,153,112,0.08)", "#bf7363", "#9fb07c", "#8c9b7c", "#5f9970", "#9c7a62", "#5995cc", "0.28", "0.06", "0.22", "0.08")},
        "autumn": {"light": ("#faf1eb", "#221714", "#6e5750", "34,23,20", "rgba(217,142,38,0.11)", "rgba(199,83,40,0.09)", "#b8442a", "#d98e26", "#c75328", "#8c7b42", "#7d5a44", "#698eb3", "0.72", "0.04", "0.21", "0.06"), "dark": ("#150e0c", "#f2e5df", "#ad9187", "242,229,223", "rgba(229,163,60,0.10)", "rgba(217,108,62,0.09)", "#d46246", "#e5a33c", "#d96c3e", "#a89554", "#9c7a62", "#799ec2", "0.72", "0.06", "0.22", "0.08")},
    },
    "tokyo": {
        "sakura": {"light": ("#fff9fa", "#1e1619", "#69555c", "30,22,25", "rgba(200,62,99,0.10)", "rgba(232,128,152,0.08)", "#c83e63", "#cf9b42", "#d96b83", "#5f8c66", "#7a5b52", "#4b7ec9", "0.82", "0.04", "0.22", "0.06"), "dark": ("#110d10", "#f1e6eb", "#ab949e", "241,230,235", "rgba(232,106,138,0.12)", "rgba(232,106,138,0.07)", "#e86a8a", "#e5b85c", "#eb899f", "#7ab082", "#99786e", "#6da0e8", "0.82", "0.06", "0.22", "0.08")},
        "summer": {"light": ("#fcfaf2", "#191916", "#5d5b51", "25,25,22", "rgba(224,168,46,0.12)", "rgba(75,126,201,0.07)", "#c83e63", "#dda22c", "#d96842", "#598c54", "#785c48", "#3d78c2", "0.94", "0.04", "0.22", "0.06"), "dark": ("#11110e", "#ece9df", "#a19c8e", "236,233,223", "rgba(232,184,72,0.10)", "rgba(102,156,228,0.08)", "#e66384", "#ecc054", "#ea835c", "#7cb076", "#967862", "#669ee6", "0.94", "0.06", "0.22", "0.08")},
        "autumn": {"light": ("#faf2ec", "#211714", "#6b544d", "33,23,20", "rgba(214,118,44,0.11)", "rgba(184,62,54,0.09)", "#b83c34", "#d68c28", "#cc5b2e", "#7d7a42", "#755342", "#5d84ad", "0.74", "0.04", "0.22", "0.06"), "dark": ("#140e0c", "#f0e4de", "#ab9087", "240,228,222", "rgba(226,146,56,0.11)", "rgba(218,94,72,0.09)", "#dc5f56", "#e6a444", "#de7446", "#9c9656", "#94705d", "#749bc4", "0.74", "0.06", "0.22", "0.08")},
        "rain": {"light": ("#edf2f7", "#141c24", "#4d5e6e", "20,28,36", "rgba(58,117,173,0.15)", "rgba(200,62,99,0.07)", "#b54868", "#7d96b0", "#6c84a2", "#4c7d6e", "#635a58", "#3a75ad", "0.26", "0.04", "0.22", "0.06"), "dark": ("#0a1018", "#e2ebf3", "#8599ad", "226,235,243", "rgba(92,156,218,0.14)", "rgba(232,106,138,0.08)", "#e26e8e", "#9cb4cf", "#829cb8", "#659c8c", "#857a77", "#5ea0de", "0.26", "0.06", "0.22", "0.08")},
    },
    "nyc": {
        "spring": {"light": ("#ffffff", "#191918", "#5a5955", "25,25,24", "rgba(105,155,86,0.07)", "rgba(88,146,203,0.06)", "#c84b31", "#cf9f34", "#d47044", "#5c8f52", "#7d5a44", "#4e86be", "0.84", "0.04", "0.22", "0.06"), "dark": ("#0d0d0c", "#ece9e1", "#9d978c", "236,233,225", "rgba(126,181,107,0.07)", "rgba(112,168,223,0.06)", "#e06b50", "#ecc054", "#ea8861", "#7eb56b", "#9c7a62", "#70a8df", "0.84", "0.06", "0.22", "0.08")},
        "summer": {"light": ("#fdf8ec", "#211c14", "#6b5d49", "33,28,20", "rgba(226,168,38,0.13)", "rgba(207,94,42,0.08)", "#cf5e2a", "#df9e1e", "#d66832", "#7f8f46", "#7a5b44", "#4a84bc", "0.95", "0.04", "0.22", "0.06"), "dark": ("#15120c", "#f2e9d6", "#ab997d", "242,233,214", "rgba(240,184,58,0.11)", "rgba(234,128,76,0.08)", "#ea804c", "#f0b942", "#e47d48", "#98a65a", "#99785e", "#689fd4", "0.95", "0.06", "0.22", "0.08")},
        "autumn": {"light": ("#faf2eb", "#221814", "#6d5750", "34,24,20", "rgba(217,142,38,0.11)", "rgba(184,68,42,0.09)", "#b8442a", "#d98e26", "#c75328", "#8a7842", "#785742", "#5d84aa", "0.74", "0.04", "0.22", "0.06"), "dark": ("#150f0c", "#f0e5de", "#aa9086", "240,229,222", "rgba(229,163,60,0.10)", "rgba(216,104,75,0.08)", "#d8684b", "#e5a33c", "#d96c3e", "#a59355", "#96745e", "#769cc2", "0.74", "0.06", "0.22", "0.08")},
        "snow": {"light": ("#f1f5f9", "#161e27", "#4f6070", "22,30,39", "rgba(104,145,188,0.13)", "rgba(70,107,145,0.08)", "#a84f47", "#9ba7b5", "#8393a3", "#587b6f", "#695d56", "#466b91", "0.42", "0.04", "0.22", "0.06"), "dark": ("#0c1117", "#e4ecf3", "#8899aa", "228,236,243", "rgba(120,168,216,0.12)", "rgba(100,140,180,0.08)", "#cf766b", "#b2bfd0", "#95a7ba", "#729c8e", "#8a7c73", "#78a8d8", "0.42", "0.06", "0.22", "0.08")},
    },
    "himalayas": {
        "clear": {"light": ("#f8fbfe", "#141d26", "#4b5f72", "20,29,38", "rgba(75,137,194,0.12)", "rgba(63,110,89,0.07)", "#c84b31", "#c69638", "#cf7246", "#3f6e59", "#725b4c", "#3b6f9c", "0.92", "0.04", "0.22", "0.06"), "dark": ("#0b1016", "#e4edf5", "#869aad", "228,237,245", "rgba(100,165,220,0.12)", "rgba(96,152,126,0.07)", "#e06e54", "#e4b75a", "#e4885c", "#629c82", "#917868", "#64a5dc", "0.92", "0.06", "0.22", "0.08")},
        "mist": {"light": ("#edf2f5", "#172028", "#506272", "23,32,40", "rgba(94,134,166,0.14)", "rgba(75,115,145,0.08)", "#a85748", "#a49f78", "#8f8b76", "#4b7667", "#6b5f58", "#4b7391", "0.34", "0.04", "0.22", "0.06"), "dark": ("#0d1319", "#dfe8ef", "#8396a6", "223,232,239", "rgba(120,162,194,0.13)", "rgba(96,138,168,0.08)", "#cc7868", "#bfb98e", "#aba68f", "#6b9c8b", "#8a7c74", "#78a2c2", "0.34", "0.06", "0.22", "0.08")},
        "snow": {"light": ("#f2f6fa", "#151e27", "#4f6173", "21,30,39", "rgba(98,146,192,0.13)", "rgba(62,107,148,0.08)", "#b34d3e", "#9aa9b8", "#8597a8", "#4d786b", "#6c615b", "#3e6b94", "0.46", "0.04", "0.22", "0.06"), "dark": ("#0a1017", "#e6eef6", "#879bb0", "230,238,246", "rgba(112,164,212,0.13)", "rgba(88,138,184,0.08)", "#d67262", "#b4c3d4", "#98abc0", "#6c9e8e", "#8b7e77", "#70a4d4", "0.46", "0.06", "0.22", "0.08")},
        "autumn": {"light": ("#faf4ec", "#211a14", "#69594b", "33,26,20", "rgba(212,152,48,0.12)", "rgba(181,84,50,0.08)", "#b55432", "#d49630", "#c46838", "#757842", "#755844", "#4d7ea8", "0.78", "0.04", "0.22", "0.06"), "dark": ("#14100c", "#efe6db", "#a89482", "239,230,219", "rgba(226,170,68,0.11)", "rgba(223,123,84,0.08)", "#df7b54", "#e5ac4c", "#d8814f", "#969856", "#94745d", "#6e9ec7", "0.78", "0.06", "0.22", "0.08")},
    },
    "coast": {
        "breeze": {"light": ("#f7fbfb", "#132020", "#496363", "19,32,32", "rgba(43,130,168,0.11)", "rgba(43,122,120,0.07)", "#c8563c", "#c99b38", "#d27c44", "#3e7c4f", "#745c49", "#2b82a8", "0.86", "0.04", "0.22", "0.06"), "dark": ("#091214", "#e0eded", "#829d9d", "224,237,237", "rgba(74,162,198,0.12)", "rgba(85,184,181,0.07)", "#e0755b", "#e3b656", "#e4935c", "#5fa672", "#947a66", "#55b0d6", "0.86", "0.06", "0.22", "0.08")},
        "sun": {"light": ("#fdf8ea", "#201c13", "#695d47", "32,28,19", "rgba(226,166,36,0.14)", "rgba(43,130,168,0.07)", "#c46d29", "#e0a21e", "#d6772f", "#5e8f4b", "#785b44", "#2e84aa", "0.96", "0.04", "0.22", "0.06"), "dark": ("#15120b", "#f1e9d7", "#aa9a7d", "241,233,215", "rgba(240,182,54,0.12)", "rgba(78,166,202,0.08)", "#e5924c", "#efc042", "#e48c44", "#7eb06a", "#96785e", "#56aed4", "0.96", "0.06", "0.22", "0.08")},
        "monsoon": {"light": ("#e9f0f4", "#141d24", "#495d6b", "20,29,36", "rgba(53,111,153,0.16)", "rgba(56,118,92,0.08)", "#9f5648", "#7c9472", "#6c8676", "#3b765c", "#6b5950", "#356f99", "0.24", "0.04", "0.22", "0.06"), "dark": ("#081017", "#dfeaf2", "#8096a6", "223,234,242", "rgba(93,158,208,0.15)", "rgba(78,152,120,0.08)", "#c47768", "#96b08c", "#839e8e", "#58997c", "#8c776c", "#5d9ed0", "0.24", "0.06", "0.22", "0.08")},
        "mist": {"light": ("#eff4f5", "#172124", "#4f6468", "23,33,36", "rgba(72,130,142,0.14)", "rgba(58,122,130,0.08)", "#ad5d4c", "#97a382", "#849280", "#467a68", "#6e5d54", "#3a7a82", "0.34", "0.04", "0.22", "0.06"), "dark": ("#0b1215", "#e2ecef", "#849a9f", "226,236,239", "rgba(103,173,181,0.13)", "rgba(80,146,154,0.08)", "#cf7e6d", "#b0bc9a", "#97a694", "#649e8a", "#8e7b70", "#67adb5", "0.34", "0.06", "0.22", "0.08")},
    },
    "thar": {
        "clear": {"light": ("#fcf7ed", "#231b12", "#6c5a44", "35,27,18", "rgba(218,145,42,0.12)", "rgba(196,106,34,0.08)", "#c46a22", "#c78726", "#d47c2a", "#7e8a4a", "#7d5c40", "#5d87a8", "0.92", "0.04", "0.22", "0.06"), "dark": ("#15110a", "#f2e7d5", "#ab9678", "242,231,213", "rgba(232,166,62,0.11)", "rgba(229,141,66,0.08)", "#e58d42", "#e5a844", "#e89848", "#98a462", "#9c7a5c", "#7ba6c7", "0.92", "0.06", "0.22", "0.08")},
        "mirage": {"light": ("#fdf2dc", "#261b10", "#705940", "38,27,16", "rgba(232,154,28,0.16)", "rgba(204,100,31,0.10)", "#cc641f", "#df941a", "#dc7422", "#8e8c44", "#7e5a3c", "#6286a4", "0.98", "0.04", "0.22", "0.06"), "dark": ("#181209", "#f5e6cc", "#b09672", "245,230,204", "rgba(242,172,48,0.14)", "rgba(238,138,64,0.10)", "#ee8a40", "#f0af3c", "#eb8e42", "#a8a45a", "#9c7654", "#80a2be", "0.98", "0.06", "0.22", "0.08")},
        "dust": {"light": ("#f6ead9", "#241b13", "#6d5948", "36,27,19", "rgba(198,132,64,0.15)", "rgba(181,98,44,0.10)", "#b5622c", "#bd8642", "#c4743c", "#7e7c4e", "#765944", "#6b8296", "0.48", "0.04", "0.22", "0.06"), "dark": ("#17110b", "#efe2d0", "#a8917c", "239,226,208", "rgba(218,152,82,0.14)", "rgba(217,135,79,0.09)", "#d9874f", "#d8a460", "#dc8e56", "#9a9668", "#94755e", "#879eb2", "0.48", "0.06", "0.22", "0.08")},
        "night-wind": {"light": ("#eee9e2", "#1c191f", "#5b5462", "28,25,31", "rgba(116,112,154,0.12)", "rgba(155,92,66,0.08)", "#9b5c42", "#b38d58", "#ab6c4e", "#68785e", "#6d5a52", "#5f7a9e", "0.35", "0.04", "0.22", "0.06"), "dark": ("#0d0c10", "#eae5ec", "#968fa0", "234,229,236", "rgba(136,132,182,0.12)", "rgba(212,141,104,0.08)", "#d48d68", "#d9b478", "#cc8964", "#85987a", "#8e786e", "#829ec4", "0.35", "0.06", "0.22", "0.08")},
    },
    "moon": {
        "earthshine": {m: ("#0b0c10", "#e6e8ef", "#a6acbe", "230,232,239", "rgba(122,165,232,0.13)", "rgba(230,232,239,0.05)", "#e5a95e", "#dcd4b8", "#9aa5c4", "#8796b2", "#7e869c", "#7aa5e8", "0.85", "0.06", "0.20", "0.10") for m in ("light", "dark")},
        "solar": {m: ("#10121a", "#eef0f6", "#b2b8ca", "238,240,246", "rgba(235,208,120,0.14)", "rgba(238,240,246,0.06)", "#ebd078", "#f0e6c2", "#b8c0d8", "#97a4bc", "#8d95aa", "#8cb6f2", "0.96", "0.06", "0.22", "0.10") for m in ("light", "dark")},
        "eclipse": {m: ("#0d090c", "#efe4e8", "#b09aa2", "239,228,232", "rgba(224,107,80,0.18)", "rgba(224,107,80,0.08)", "#e06b50", "#e29a7c", "#b88a8c", "#968590", "#8c747a", "#889cc4", "0.75", "0.06", "0.22", "0.10") for m in ("light", "dark")},
        "night": {m: ("#08090d", "#dfe3ee", "#99a0b4", "223,227,238", "rgba(100,130,190,0.10)", "rgba(223,227,238,0.04)", "#c99858", "#c8c2aa", "#8a95b4", "#7b89a4", "#727a90", "#6e98d8", "0.65", "0.06", "0.20", "0.10") for m in ("light", "dark")},
    },
    "mariana": {
        "abyss": {m: ("#07131a", "#dff1f6", "#95bcc9", "158,196,209", "rgba(66,184,212,0.14)", "rgba(90,210,200,0.08)", "#f08a6c", "#7ee0d2", "#5aa8c9", "#4fb99f", "#4a768a", "#5ec2eb", "0.85", "0.06", "0.22", "0.11") for m in ("light", "dark")},
        "vents": {m: ("#0a1216", "#e6eff2", "#a0b8c0", "160,184,192", "rgba(90,168,201,0.12)", "rgba(240,138,108,0.18)", "#f29168", "#ebb86c", "#d9805a", "#5cb39c", "#5d7480", "#64b6d9", "0.85", "0.06", "0.22", "0.11") for m in ("light", "dark")},
        "biolum": {m: ("#06151c", "#dff6f4", "#8ec4c0", "142,196,192", "rgba(110,232,216,0.18)", "rgba(94,194,235,0.12)", "#6ee8d8", "#8ef2e0", "#5cc8e8", "#5ad4ae", "#4d7d8c", "#68d4f5", "0.90", "0.06", "0.22", "0.11") for m in ("light", "dark")},
        "current": {m: ("#081620", "#deeff6", "#8db4c8", "141,180,200", "rgba(94,194,235,0.16)", "rgba(79,185,159,0.10)", "#eb896c", "#7ad4cc", "#5daed4", "#4eb5a2", "#4b778c", "#62c8f0", "0.85", "0.06", "0.22", "0.11") for m in ("light", "dark")},
    },
}

def compact_themes_json():
    return json.dumps(THEMES, separators=(",", ":"))
