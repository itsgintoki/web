"""Procedural generator for the /worlds.html playground and lazy-loaded worlds/*.json packs."""
import json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_kit import WORLD_IDS, Seg, warch, wcircle, wdome, wline, wpoly

rng, PAPER = random.Random(108), "var(--paper,var(--bg))"

def _s(sid, w, y, name="", a=0, b=0, fact=""):
    s = Seg(sid, w, name, a, b, fact); s.arches(rng, 240); return s

def _pack(seg_list):
    return {s.id: ({"w": s.width, "a": s.a, "b": s.b, "name": s.name, "fact": s.fact, "svg": s.render("")} if s.name else {"w": s.width, "name": "", "fact": "", "svg": s.render("")}) for s in seg_list}

def _boats(xs, y, draw_fn):
    out = []
    for bx in xs:
        s = Seg("", 0); draw_fn(s)
        out.append(f'<g class="world-boat" transform="translate({bx} {y})">{s.render("")}</g>')
    return "".join(out)

def _bg_parallax(kind):
    y = 224
    if kind == "himalayas":
        return f'<path class="illus-ink" stroke-width="1.05" d="{wpoly(rng, [(0,198),(90,174),(195,192),(310,148),(430,184),(560,140),(690,180),(820,152),(960,188),(1100,144),(1240,178),(1350,166),(1440,198)], False, 18, 0.8)}"/>'
    if kind == "nyc":
        pts = [(0, y)]
        for bx, by, bw in ((40,162,55),(120,138,42),(190,172,62),(285,128,48),(370,154,66),(480,134,44),(575,168,72),(680,124,52),(770,156,60),(880,140,46),(975,164,68),(1090,132,48),(1190,160,64),(1300,144,52)):
            pts.extend([(bx, y), (bx, by), (bx + bw, by), (bx + bw, y)])
        pts.append((1440, y))
        return f'<path class="illus-ink" stroke-width="1" d="{wpoly(rng, pts, False, 14, 0.45)}"/>'
    if kind == "tokyo":
        fuji = wpoly(rng, [(0,212),(210,206),(340,148),(375,148),(505,206),(720,208),(910,154),(960,154),(1020,206),(1190,162),(1250,162),(1320,208),(1440,212)], False, 16, 0.6)
        snow = wpoly(rng, [(315,162),(340,148),(375,148),(400,162),(378,166),(356,159),(334,166)], False, 8, 0.4)
        return f'<path class="illus-ink" stroke-width="1.05" d="{fuji}"/><path class="illus-water" stroke-width="0.9" d="{snow}"/>'
    specs = {
        "thar": ("illus-amber", 1.05, [(0,204),(130,186),(270,202),(430,174),(590,200),(760,180),(920,204),(1100,176),(1270,202),(1440,204)], 0.6),
        "moon": ("illus-ink", 1, [(0,206),(110,188),(190,198),(320,176),(450,202),(610,182),(760,200),(900,174),(1040,198),(1210,180),(1340,196),(1440,206)], 0.65),
        "coast": ("illus-water", 1.05, [(0,212),(180,210),(260,186),(380,194),(520,212),(820,212),(910,182),(1030,196),(1180,212),(1440,212)], 0.55),
        "mariana": ("illus-water", 1.05, [(0,206),(140,166),(230,192),(380,152),(500,196),(680,164),(820,204),(990,156),(1140,194),(1290,168),(1440,206)], 0.75),
        "delhi": ("illus-ink", 1, [(0,208),(120,204),(160,190),(200,204),(360,206),(440,186),(520,206),(690,204),(760,184),(830,204),(1020,206),(1120,188),(1210,206),(1440,208)], 0.55),
    }
    cls, sw, pts, amp = specs[kind]
    return f'<path class="{cls}" stroke-width="{sw}" d="{wpoly(rng, pts, False, 16, amp)}"/>'

def build_delhi_pack():
    Y, segs = 224, []
    s = _s("india_gate", 360, Y, "india gate", 124, 236, "India Gate (1931) — 42m sandstone memorial arch on Kartavya Path."); cx = 180
    s.p(wpoly(rng, [(cx-46,Y),(cx-46,138),(cx+46,138),(cx+46,Y)], False, 10, 0.5), "illus-red", 1.45)
    s.p(wpoly(rng, [(cx-50,138),(cx-50,126),(cx+50,126),(cx+50,138)], True, 10, 0.4), "illus-red", 1.3)
    s.p(wpoly(rng, [(cx-38,126),(cx-38,118),(cx+38,118),(cx+38,126)], False, 10, 0.4), "illus-gold", 1.2)
    s.p(wdome(rng, cx, 118, 22, 6, 0, 0.3), "illus-gold", 1.2); s.p(warch(rng, cx, Y, 19, 44, 0.45), "illus-red", 1.45); s.p(warch(rng, cx, Y, 16, 42, 0.35), "illus-amber", 1)
    s.tree(rng, 46, Y, 34, 14, "illus-sage"); s.tree(rng, 314, Y, 36, 15, "illus-gold"); segs.append(s)

    s = _s("qutub", 260, Y, "qutub minar", 92, 168, "Qutub Minar (1199) — 72.5m fluted sandstone & marble minaret, Mehrauli."); cx = 130
    for i, (yb, yt, rb, rt) in enumerate(((Y,184,15,13.5),(184,150,13,11),(150,121,10.5,9),(121,97,8.5,7.5),(97,77,7,5.5))):
        s.p(wpoly(rng, [(cx-rb,yb),(cx-rt,yt),(cx+rt,yt),(cx+rb,yb)], i > 0, 8, 0.4), "illus-red", 1.35)
        s.p(wline(rng, cx-rt-2.5, yt, cx+rt+2.5, yt, 6, 0.3), "illus-gold", 1.15)
    s.tree(rng, 34, Y, 32, 13, "illus-sage"); s.tree(rng, 224, Y, 30, 12, "illus-gold"); segs.append(s)

    s = _s("lotus", 300, Y, "lotus temple", 84, 216, "Lotus Temple (1986) — 27 free-standing marble petals, Kalkaji."); cx = 150
    for pts, cls, sw in (([(cx-60,Y),(cx-46,198),(cx-26,212)],"illus-ink",1.4),([(cx+60,Y),(cx+46,198),(cx+26,212)],"illus-ink",1.4),([(cx-44,Y),(cx-26,174),(cx-6,206)],"illus-gold",1.5),([(cx+44,Y),(cx+26,174),(cx+6,206)],"illus-gold",1.5),([(cx-18,Y),(cx,152),(cx+18,Y)],"illus-red",1.6)):
        s.p(wpoly(rng, pts, True, 8, 0.45), cls, sw, fill=PAPER)
    s.tree(rng, 34, Y, 28, 12, "illus-sage"); segs.append(s)

    s = _s("humayun", 300, Y, "humayun's tomb", 78, 222, "Humayun's Tomb (1570) — red sandstone charbagh tomb."); cx = 150
    s.p(wpoly(rng, [(cx-64,Y),(cx-64,204),(cx+64,204),(cx+64,Y)], False, 10, 0.45), "illus-red", 1.3)
    s.p(wpoly(rng, [(cx-52,204),(cx-52,166),(cx+52,166),(cx+52,204)], False, 10, 0.45), "illus-red", 1.45)
    s.p(warch(rng, cx, 204, 14, 18, 0.4), "illus-red", 1.4); s.p(wdome(rng, cx, 160, 27, 36, 7, 0.4), "illus-ink", 1.5, fill=PAPER); s.p(wline(rng, cx, 117, cx, 106, 6, 0.3), "illus-gold", 1.2)
    s.tree(rng, 28, Y, 30, 12, "illus-sage"); segs.append(s)

    s = _s("red_fort", 340, Y, "red fort", 88, 252, "Red Fort (1648) — Lahori Gate & red sandstone ramparts of Shahjahanabad."); cx = 170
    s.p(wpoly(rng, [(cx-72,Y),(cx-72,174),(cx+72,174),(cx+72,Y)], False, 10, 0.45), "illus-red", 1.45)
    s.p(wpoly(rng, [(cx-26,174),(cx-26,134),(cx+26,134),(cx+26,174)], False, 8, 0.4), "illus-red", 1.3); s.p(warch(rng, cx, Y, 14, 24, 0.35), "illus-red", 1.45)
    s.p(wdome(rng, cx-14, 134, 9, 9, 2, 0.3), "illus-gold", 1.25); s.p(wdome(rng, cx+14, 134, 9, 9, 2, 0.3), "illus-gold", 1.25)
    s.p(wline(rng, cx, 134, cx, 108, 6, 0.3), "illus-red", 1.2); s.p(wpoly(rng, [(cx,108),(cx+16,112),(cx,116)], True, 6, 0.3), "illus-amber", 1.3); segs.append(s)

    s = _s("signature_bridge", 340, Y, "signature bridge", 50, 290, "Signature Bridge (2018) — 154m asymmetric steel pylon across the Yamuna."); cx = 170
    s.p(wpoly(rng, [(cx+38,Y),(cx-10,146),(cx-28,96)], False, 10, 0.5), "illus-ink", 2); s.p(wpoly(rng, [(cx-28,96),(cx-32,82),(cx-22,84),(cx-20,96)], True, 6, 0.3), "illus-gold", 1.4)
    for sx in range(44, 160, 22): s.p(wline(rng, cx-22, 108, cx-sx, Y, 10, 0.35), "illus-amber", 0.9, 0.72)
    for sx in range(60, 145, 22): s.p(wline(rng, cx-10, 140, cx+sx, Y, 10, 0.35), "illus-amber", 0.9, 0.72)
    segs.append(s)

    g0 = _s("g0", 220, Y); g0.tree(rng, 55, Y, 36, 15, "illus-sage"); g0.tree(rng, 115, Y, 44, 18, "illus-gold"); g0.tree(rng, 175, Y, 30, 13, "illus-amber")
    g1 = _s("g1", 200, Y); g1.tree(rng, 60, Y, 40, 16, "illus-gold"); g1.tree(rng, 140, Y, 34, 14, "illus-sage"); segs.extend((g0, g1))
    boats = _boats((170, 560, 1040), 250, lambda b: (b.p(wpoly(rng,[(-14,0),(14,0),(9,5),(-9,5)],True,6,0.3),"illus-water",1.2,fill=PAPER), b.p(wline(rng,0,0,0,-18,6,0.25),"illus-amber",1.15), b.p(wpoly(rng,[(0,-17),(10,-4),(0,-4)],True,6,0.3),"illus-gold",1.1,fill=PAPER)))
    return {"id":"delhi","label":"New Delhi","meta":"28.6139° N · 77.2090° E · 216m","physics":"1.00g · flat tarmac","gravity":760,"jumpVel":-185,"cruise":325,"drag":4.2,"biomeSound":"delhi","skyMode":"solar","skyCue":"delhi sky · sun","waterLabel":"yamuna river","waterFact":"Wooden skiff drifting along the Yamuna embankment.","terrain":{"amp":0,"freq":0.004,"amp2":0,"freq2":0.01},"milestones":["Connaught Loop","Rajpath Marker","Yamuna Overlook","Mehrauli Ridge"],"cycle":["india_gate","g0","qutub","g1","lotus","g0","humayun","g1","red_fort","g0","signature_bridge","g1"],"segments":_pack(segs),"boats":boats,"vehicle":"bike"}

def build_himalayas_pack():
    Y, segs = 228, []
    s = _s("khardung", 340, Y, "khardung pass", 60, 275, "Khardung La (5,359m) — stone chorten & fluttering prayer flags over Leh.")
    s.p(wpoly(rng,[(65,Y),(65,198),(95,198),(95,Y)],False,8,0.4),"illus-ink",1.35); s.p(wdome(rng,80,198,12,16,4,0.35),"illus-gold",1.3)
    s.p(wline(rng,80,178,80,164,6,0.25),"illus-red",1.2); s.p(wline(rng,265,Y,265,146,10,0.4),"illus-ink",1.35); s.p(wline(rng,80,164,265,148,16,0.6),"illus-ink",1.35)
    fcls = ("illus-water","illus-ink","illus-red","illus-sage","illus-gold")
    for i, fx in enumerate(range(98, 256, 14)):
        t = (fx - 80) / 185.0; fy = 164 * (1 - t) + 148 * t + math.sin(t * math.pi) * 14
        s.p(wpoly(rng,[(fx,fy),(fx+9,fy),(fx+9,fy+10),(fx,fy+10)],True,5,0.35), fcls[i % 5], 1.15)
    s.pine(rng, 32, Y, 48, 13); s.pine(rng, 308, Y, 52, 14); segs.append(s)

    s = _s("thiksey", 360, Y, "thiksey gompa", 85, 275, "Thiksey Monastery (1430) — twelve-storey Ladakhi hillside complex."); cx = 180
    s.p(wpoly(rng,[(cx-88,Y),(cx-72,182),(cx+76,182),(cx+88,Y)],False,10,0.5),"illus-ink",1.3,fill=PAPER)
    s.p(wpoly(rng,[(cx-60,182),(cx-56,152),(cx+56,152),(cx+60,182)],False,10,0.45),"illus-ink",1.35)
    s.p(wpoly(rng,[(cx-38,152),(cx-35,126),(cx+35,126),(cx+38,152)],False,8,0.4),"illus-red",1.4)
    s.p(wpoly(rng,[(cx-42,126),(cx-24,114),(cx+24,114),(cx+42,126)],True,8,0.35),"illus-gold",1.45); s.p(wline(rng,cx,114,cx,102,5,0.25),"illus-gold",1.2)
    for wx in range(cx - 44, cx + 48, 16): s.p(wpoly(rng,[(wx-3,166),(wx+3,166),(wx+3,174),(wx-3,174)],True,5,0.25),"illus-red",0.9)
    segs.append(s)

    s = _s("stok_kangri", 380, Y, "stok kangri", 70, 310, "Stok Kangri (6,153m) — glaciated summit overlooking the Indus valley."); cx = 190
    s.p(wpoly(rng,[(cx-140,Y),(cx-72,128),(cx-34,156),(cx+12,86),(cx+68,148),(cx+112,126),(cx+148,Y)],False,12,0.7),"illus-ink",1.45,fill=PAPER)
    s.p(wpoly(rng,[(cx-12,116),(cx+12,86),(cx+34,114),(cx+18,110),(cx+4,122),(cx-4,112)],False,7,0.5),"illus-water",1.15)
    s.p(wline(rng,cx+12,86,cx-22,200,12,0.6),"illus-amber",1,0.7); s.pine(rng,28,Y,44,11); s.pine(rng,352,Y,46,12); segs.append(s)

    s = _s("shanti_stupa", 280, Y, "shanti stupa", 80, 200, "Shanti Stupa — white peace dome on Chanspa hilltop above Leh."); cx = 140
    s.p(wpoly(rng,[(cx-58,Y),(cx-58,194),(cx+58,194),(cx+58,Y)],False,9,0.4),"illus-ink",1.35); s.p(wdome(rng,cx,194,34,42,0,0.45),"illus-ink",1.5,fill=PAPER)
    s.p(wpoly(rng,[(cx-10,152),(cx-10,140),(cx+10,140),(cx+10,152)],True,6,0.3),"illus-gold",1.3); s.p(wline(rng,cx,140,cx,114,6,0.25),"illus-red",1.3)
    s.pine(rng,36,Y,46,12); s.pine(rng,244,Y,44,12); segs.append(s)

    s = _s("pangong_pier", 300, Y, "pangong shore", 70, 230, "Pangong Tso (4,225m) — high-altitude brackish lake spanning Ladakh."); cx = 150
    s.p(wline(rng,cx-80,194,cx+80,194,12,0.4),"illus-trunk",1.4); s.p(wline(rng,cx-80,186,cx+80,186,12,0.4),"illus-trunk",1.4)
    for px in range(cx-70, cx+76, 28): s.p(wline(rng,px,Y,px,182,8,0.3),"illus-trunk",1.4)
    s.pine(rng,38,Y,50,13); segs.append(s)

    g0 = _s("g0", 220, Y); g0.pine(rng,50,Y,52,14); g0.pine(rng,112,Y,62,16,"illus-gold"); g0.pine(rng,172,Y,46,12)
    g1 = _s("g1", 200, Y); g1.pine(rng,58,Y,56,15); g1.pine(rng,142,Y,44,12); segs.extend((g0, g1))
    boats = _boats((240, 760), 250, lambda b: (b.p(wpoly(rng,[(-12,0),(12,0),(8,4),(-8,4)],True,6,0.25),"illus-water",1.2,fill=PAPER), b.p(wline(rng,0,0,0,-11,5,0.2),"illus-red",1.1)))
    return {"id":"himalayas","label":"Himalayas","meta":"34.1526° N · 77.5771° E · 4,250m","physics":"1.00g · rolling alpine pass","gravity":760,"jumpVel":-185,"cruise":300,"drag":4.2,"biomeSound":"himalayas","skyMode":"solar","skyCue":"ladakh sky · sun","waterLabel":"pangong meltwater","waterFact":"Glacial stream fed by snowmelt off Stok Kangri.","terrain":{"amp":6.5,"freq":0.0046,"amp2":2.8,"freq2":0.0115},"milestones":["Khardung La · 5,359m","Chang La Ridge","Indus Confluence","Pangong Basin"],"cycle":["khardung","g0","thiksey","g1","stok_kangri","g0","shanti_stupa","g1","pangong_pier","g0"],"segments":_pack(segs),"boats":boats,"vehicle":"bike"}

def build_coast_pack():
    Y, segs = 227, []
    s = _s("lighthouse", 300, Y, "aguada lighthouse", 108, 192, "Aguada Beacon — red-and-white coastal tower over the Mandovi estuary."); cx = 150
    s.p(wpoly(rng,[(cx-16,Y),(cx-11,114),(cx+11,114),(cx+16,Y)],True,10,0.4),"illus-ink",1.45,fill=PAPER)
    s.p(wline(rng,cx-14,178,cx+14,178,6,0.3),"illus-red",1.3); s.p(wline(rng,cx-12,146,cx+12,146,6,0.3),"illus-red",1.3)
    s.p(wpoly(rng,[(cx-16,114),(cx+16,114),(cx+14,106),(cx-14,106)],True,6,0.3),"illus-gold",1.35); s.p(wdome(rng,cx,106,11,10,2,0.3),"illus-gold",1.35)
    s.p(f"M{cx+14} 108 L{cx+105} 86 M{cx+14} 111 L{cx+105} 122","illus-gold",0.9,0.5,raw='stroke-dasharray="4 3"'); s.palm(rng,42,Y,58,-9); s.palm(rng,258,Y,52,8); segs.append(s)

    s = _s("sea_fort", 340, Y, "sindhudurg fort", 76, 264, "Sindhudurg (1664) — laterite island ramparts anchored into Arabian Sea basalt."); cx = 170
    s.p(wpoly(rng,[(cx-86,Y),(cx-86,176),(cx+86,176),(cx+86,Y)],False,10,0.5),"illus-red",1.45)
    s.p(wpoly(rng,[(cx-94,Y),(cx-94,168),(cx-68,168),(cx-68,Y)],False,8,0.4),"illus-red",1.35); s.p(wpoly(rng,[(cx+68,Y),(cx+68,168),(cx+94,168),(cx+94,Y)],False,8,0.4),"illus-red",1.35)
    for bx in range(cx-62, cx+64, 18): s.p(wpoly(rng,[(bx-5,176),(bx-5,169),(bx+5,169),(bx+5,176)],False,5,0.25),"illus-red",1.2)
    s.p(wline(rng,cx,176,cx,146,6,0.25),"illus-amber",1.2); s.p(wpoly(rng,[(cx,146),(cx+15,151),(cx,156)],True,5,0.25),"illus-gold",1.2); segs.append(s)

    s = _s("jetty", 320, Y, "konkan jetty", 78, 260, "Tidal fishing jetty — morning dhow moorings and tiled boathouse."); cx = 160
    s.p(wpoly(rng,[(cx-68,Y),(cx-68,184),(cx-18,164),(cx+32,184),(cx+32,Y)],False,8,0.4),"illus-trunk",1.4)
    s.p(wline(rng,cx-74,186,cx+38,186,8,0.35),"illus-amber",1.2); s.p(wline(rng,cx+32,198,cx+96,198,10,0.35),"illus-water",1.3)
    s.p(wline(rng,cx+82,Y,cx+82,152,8,0.3),"illus-ink",1.2); s.p(wline(rng,cx+82,154,cx+110,164,6,0.3),"illus-gold",1.15); s.palm(rng,34,Y,54,-7); segs.append(s)

    s = _s("viaduct", 320, Y, "coastal viaduct", 50, 270, "Konkan sea viaduct — red stone arches bridging a monsoon creek."); cx = 160
    s.p(wline(rng,cx-110,174,cx+110,174,14,0.4),"illus-amber",1.4)
    for ax in range(cx-88, cx+96, 44): s.p(warch(rng,ax,Y,16,32,0.4),"illus-red",1.35)
    s.palm(rng,286,Y,60,10); segs.append(s)

    g0 = _s("g0", 220, Y); g0.palm(rng,55,Y,62,-11); g0.palm(rng,122,Y,70,9,"illus-gold"); g0.palm(rng,178,Y,52,13)
    g1 = _s("g1", 200, Y); g1.palm(rng,64,Y,60,-8); g1.palm(rng,144,Y,64,11); segs.extend((g0, g1))
    boats = _boats((190, 620, 1090), 248, lambda b: (b.p(wpoly(rng,[(-18,0),(18,0),(12,6),(-12,6)],True,6,0.3),"illus-water",1.3,fill=PAPER), b.p(wline(rng,-2,0,-2,-22,6,0.25),"illus-amber",1.2), b.p(wpoly(rng,[(-2,-21),(13,-5),(-2,-5)],True,6,0.3),"illus-gold",1.15,fill=PAPER)))
    return {"id":"coast","label":"Coast","meta":"15.9129° N · 73.6660° E · 0m","physics":"1.00g · sea headlands","gravity":760,"jumpVel":-185,"cruise":325,"drag":4.2,"biomeSound":"coast","skyMode":"coast","skyCue":"arabian sea · gulls","waterLabel":"arabian sea","waterFact":"Konkan outrigger trawler gliding past the breakwater.","terrain":{"amp":4.2,"freq":0.0038,"amp2":1.6,"freq2":0.009},"milestones":["Aguada Shoals","Mandovi Bar","Malvan Reef","Vengurla Head"],"cycle":["lighthouse","g0","sea_fort","g1","jetty","g0","viaduct","g1"],"segments":_pack(segs),"boats":boats,"vehicle":"bike"}

def build_nyc_pack():
    Y, segs = 224, []
    s = _s("brooklyn_bridge", 380, Y, "brooklyn bridge", 60, 320, "Brooklyn Bridge (1883) — limestone gothic arches & diagonal steel stays."); cx = 190
    s.p(wline(rng,cx-140,186,cx+140,186,16,0.4),"illus-amber",1.3)
    for tx in (cx-72, cx+72):
        s.p(wpoly(rng,[(tx-16,Y),(tx-14,128),(tx+14,128),(tx+16,Y)],True,10,0.4),"illus-red",1.45,fill=PAPER)
        s.p(warch(rng,tx-6,180,4.5,22,0.25),"illus-gold",1.15); s.p(warch(rng,tx+6,180,4.5,22,0.25),"illus-gold",1.15)
        for sx in (-54,-36,-18,18,36,54): s.p(wline(rng,tx,132,tx+sx,186,10,0.3),"illus-ink",0.85,0.68)
    segs.append(s)

    s = _s("empire_state", 280, Y, "empire state", 92, 188, "Empire State (1931) — limestone Art Deco setbacks in Midtown."); cx = 140
    s.p(wpoly(rng,[(cx-34,Y),(cx-34,186),(cx-24,186),(cx-24,146),(cx-16,146),(cx-16,114),(cx-8,114),(cx-8,96),(cx+8,96),(cx+8,114),(cx+16,114),(cx+16,146),(cx+24,146),(cx+24,186),(cx+34,186),(cx+34,Y)],False,8,0.35),"illus-ink",1.4,fill=PAPER)
    s.p(wline(rng,cx,96,cx,72,6,0.25),"illus-red",1.4); s.raw(f'<circle class="beacon-dot" cx="{cx}" cy="71" r="1.9"/>')
    s.p(wline(rng,cx-10,146,cx-10,186,6,0.25),"illus-gold",1); s.p(wline(rng,cx+10,146,cx+10,186,6,0.25),"illus-gold",1)
    s.tree(rng,38,Y,30,12,"illus-sage"); s.tree(rng,242,Y,32,13,"illus-gold"); segs.append(s)

    s = _s("chrysler", 280, Y, "chrysler spire", 80, 200, "Chrysler Building (1930) — sunburst steel crown beside rooftop water tanks."); cx = 140
    s.p(wpoly(rng,[(cx-24,Y),(cx-24,132),(cx+24,132),(cx+24,Y)],False,9,0.4),"illus-ink",1.4,fill=PAPER); s.p(wdome(rng,cx,132,22,28,14,0.35),"illus-gold",1.35,fill=PAPER)
    s.p(wline(rng,cx,90,cx,72,5,0.2),"illus-red",1.35); s.raw(f'<circle class="beacon-dot" cx="{cx}" cy="71" r="1.7"/>')
    s.p(wpoly(rng,[(cx-64,Y),(cx-64,172),(cx-32,172),(cx-32,Y)],False,8,0.35),"illus-amber",1.2); s.p(wpoly(rng,[(cx-52,172),(cx-52,158),(cx-42,158),(cx-42,172)],True,5,0.2),"illus-trunk",1.1); segs.append(s)

    s = _s("brownstones", 300, Y, "west village", 56, 244, "Cedar rooftop water towers above brick stoops in Lower Manhattan."); cx = 150
    for bx, bh, cls in ((cx-72,48,"illus-red"),(cx-24,54,"illus-amber"),(cx+24,46,"illus-red"),(cx+68,52,"illus-trunk")):
        s.p(wpoly(rng,[(bx-20,Y),(bx-20,Y-bh),(bx+20,Y-bh),(bx+20,Y)],False,8,0.35),cls,1.35); s.p(wline(rng,bx-22,Y-bh,bx+22,Y-bh,6,0.25),"illus-gold",1)
    s.p(wpoly(rng,[(cx-30,Y-54),(cx-26,Y-70),(cx-16,Y-70),(cx-12,Y-54)],False,5,0.25),"illus-trunk",1.15); s.p(wpoly(rng,[(cx-28,Y-66),(cx-28,Y-78),(cx-21,Y-83),(cx-14,Y-78),(cx-14,Y-66)],True,5,0.25),"illus-gold",1.2,fill=PAPER); segs.append(s)

    g0 = _s("g0", 220, Y); g0.tree(rng,54,Y,38,15,"illus-sage"); g0.tree(rng,115,Y,44,17,"illus-gold"); g0.tree(rng,172,Y,32,13,"illus-amber")
    g1 = _s("g1", 200, Y); g1.tree(rng,60,Y,40,16,"illus-gold"); g1.tree(rng,142,Y,34,14,"illus-sage"); segs.extend((g0, g1))
    boats = _boats((200, 680), 250, lambda b: (b.p(wpoly(rng,[(-18,0),(18,0),(15,5),(-15,5)],True,6,0.25),"illus-water",1.25,fill=PAPER), b.p(wpoly(rng,[(-8,0),(-8,-8),(2,-8),(2,0)],True,5,0.2),"illus-red",1.15,fill=PAPER), b.p(wline(rng,-3,-8,-3,-14,4,0.2),"illus-amber",1.1)))
    return {"id":"nyc","label":"NYC","meta":"40.7128° N · 74.0060° W · 10m","physics":"1.00g · avenues","gravity":760,"jumpVel":-185,"cruise":345,"drag":4.2,"biomeSound":"nyc","skyMode":"solar","skyCue":"hudson sky · beacons","waterLabel":"east river","waterFact":"Harbor tug churning wake under the East River spans.","terrain":{"amp":0,"freq":0.004,"amp2":0,"freq2":0.01},"milestones":["Battery Park","Midtown Grid","DUMBO Waterfront","Hudson Greenway"],"cycle":["brooklyn_bridge","g0","empire_state","g1","chrysler","g0","brownstones","g1"],"segments":_pack(segs),"boats":boats,"vehicle":"bike"}

def build_moon_pack():
    Y, segs = 228, []
    s = _s("lander", 320, Y, "tranquility base", 100, 220, "Tranquility Base (0.67° N, 23.47° E) — gold-foil descent stage on basalt regolith."); cx = 160
    s.p(wpoly(rng,[(cx-24,198),(cx-18,174),(cx+18,174),(cx+24,198)],True,8,0.35),"illus-gold",1.45,fill=PAPER)
    s.p(wpoly(rng,[(cx-18,174),(cx-20,148),(cx-6,138),(cx+14,138),(cx+20,152),(cx+18,174)],True,7,0.35),"illus-ink",1.4,fill=PAPER)
    s.p(wline(rng,cx-20,192,cx-38,Y,7,0.3),"illus-gold",1.3); s.p(wline(rng,cx+20,192,cx+38,Y,7,0.3),"illus-gold",1.3)
    s.p(wline(rng,cx,198,cx,Y,6,0.25),"illus-gold",1.3); s.p(wline(rng,cx,138,cx,118,6,0.2),"illus-red",1.25); s.p(wdome(rng,cx-6,128,9,5,0,0.25),"illus-water",1.2)
    s.craters(rng,44,Y,24,16); s.craters(rng,276,Y,28,18); segs.append(s)

    s = _s("observatory", 340, Y, "farside array", 80, 260, "Regolith radio interferometer — shielded from terrestrial RF chatter."); cx = 170
    for dx, h in ((cx-56,36),(cx+4,48),(cx+66,34)):
        s.p(wpoly(rng,[(dx-8,Y),(dx,222-h),(dx+8,Y)],False,8,0.3),"illus-ink",1.3); s.p(wpoly(rng,[(dx-22,222-h-10),(dx,222-h+2),(dx+20,222-h-18)],False,7,0.35),"illus-water",1.35,fill=PAPER); s.p(wline(rng,dx,222-h,dx-2,222-h-20,6,0.25),"illus-gold",1)
    segs.append(s)

    s = _s("outpost", 340, Y, "lava tube dome", 62, 240, "Mare Tranquillitatis habitat dome with dual-axis solar arrays."); cx = 170
    s.p(wdome(rng,cx,Y,44,48,0,0.45),"illus-ink",1.45,fill=PAPER); s.p(wdome(rng,cx,Y,24,47,0,0.3),"illus-amber",0.95,0.65); s.p(wline(rng,cx-38,202,cx+38,202,10,0.3),"illus-amber",0.95,0.65)
    s.p(wpoly(rng,[(cx-102,188),(cx-54,178),(cx-54,198),(cx-102,208)],True,8,0.35),"illus-water",1.3); s.p(wline(rng,cx-78,Y,cx-78,194,6,0.2),"illus-trunk",1.2); s.p(wline(rng,cx,180,cx,152,6,0.25),"illus-red",1.2); segs.append(s)

    s = _s("crater_rim", 340, Y, "tycho rim", 50, 290, "Terraced highland crater rim casting sharp vacuum-edge shadows."); cx = 170
    s.p(wpoly(rng,[(cx-120,Y),(cx-64,156),(cx-22,194),(cx+12,172),(cx+42,196),(cx+82,148),(cx+130,Y)],False,11,0.65),"illus-ink",1.4,fill=PAPER)
    s.p(wline(rng,cx-64,156,cx-42,Y,10,0.4),"illus-amber",1,0.65); s.p(wline(rng,cx+82,148,cx+64,Y,10,0.4),"illus-amber",1,0.65); segs.append(s)

    g0 = _s("g0", 220, Y); g0.craters(rng,56,Y,28,20); g0.craters(rng,152,Y,34,24)
    g1 = _s("g1", 200, Y); g1.craters(rng,96,Y,40,22); segs.extend((g0, g1))
    return {"id":"moon","label":"Moon","meta":"0.6740° N · 23.4730° E · Mare Tranquillitatis","physics":"0.165g · cratered hop","gravity":165,"jumpVel":-162,"cruise":270,"drag":1.6,"biomeSound":"moon","skyMode":"lunar","skyCue":"earthrise · 384,400 km","waterLabel":"lunar regolith","waterFact":"Dust plume settling slowly in 1/6th Earth gravity.","terrain":{"amp":5.2,"freq":0.0062,"amp2":2.4,"freq2":0.014},"milestones":["Statio Tranquillitatis","Hadley Rille","Copernicus Ray","Aristarchus Ridge"],"cycle":["lander","g0","observatory","g1","outpost","g0","crater_rim","g1"],"segments":_pack(segs),"boats":"","vehicle":"rover"}

def build_tokyo_pack():
    Y, segs = 224, []
    # Counterexample fixed: keep spire apex (y=68) & beacon (cy=67, r=1.8 -> y_min=65.2) inside viewBox [62, 276]
    s = _s("tokyo_tower", 320, Y, "tokyo tower", 100, 220, "Tokyo Tower (1958) — 333m lattice radio spire overlooking Shiba Park."); cx = 160
    s.p(wpoly(rng,[(cx-32,Y),(cx-12,138),(cx-5,84),(cx+5,84),(cx+12,138),(cx+32,Y)],False,10,0.35),"illus-red",1.45); s.p(wline(rng,cx,84,cx,68,5,0.2),"illus-red",1.35)
    s.p(wpoly(rng,[(cx-18,152),(cx+18,152),(cx+15,142),(cx-15,142)],True,6,0.25),"illus-ink",1.3,fill=PAPER); s.p(wline(rng,cx-11,112,cx+11,112,5,0.2),"illus-gold",1.2)
    s.p(wline(rng,cx-20,192,cx+18,164,8,0.3),"illus-amber",0.9,0.7); s.p(wline(rng,cx+20,192,cx-18,164,8,0.3),"illus-amber",0.9,0.7)
    s.raw(f'<circle class="beacon-dot" cx="{cx}" cy="67" r="1.8"/>'); segs.append(s)

    s = _s("shinkansen_viaduct", 380, Y, "tokaido viaduct", 60, 320, "Tokaido Shinkansen — N700S bullet line threading high-speed concrete piers."); cx = 190
    s.p(wline(rng,cx-150,184,cx+150,184,16,0.35),"illus-ink",1.4); s.p(wline(rng,cx-150,192,cx+150,192,16,0.35),"illus-ink",1.4)
    for px in range(cx-110, cx+120, 72): s.p(wpoly(rng,[(px-5,Y),(px-5,192),(px+5,192),(px+5,Y)],False,6,0.25),"illus-trunk",1.45)
    s.raw('<g class="train-pass"><path class="illus-water" stroke-width="1.6" d="M24 181h92l12-4h-88z"/><path class="illus-red" stroke-width="1.1" d="M36 179h68"/></g>')
    s.p(wpoly(rng,[(cx-42,Y),(cx-42,134),(cx-10,134),(cx-10,Y)],False,7,0.3),"illus-amber",1.3,fill=PAPER); s.p(wpoly(rng,[(cx-38,146),(cx-14,146),(cx-14,164),(cx-38,164)],True,5,0.2),"illus-water",1.1); segs.append(s)

    s = _s("torii", 300, Y, "kaminarimon torii", 92, 208, "Vermilion sanctuary gate draped in paper chochin lanterns."); cx = 150
    s.p(wline(rng,cx-28,Y,cx-25,148,9,0.35),"illus-red",1.7); s.p(wline(rng,cx+28,Y,cx+25,148,9,0.35),"illus-red",1.7)
    s.p(wpoly(rng,[(cx-44,142),(cx,147),(cx+44,142)],False,8,0.3),"illus-red",1.6); s.p(wline(rng,cx-34,158,cx+34,158,8,0.25),"illus-ink",1.4)
    s.p(wpoly(rng,[(cx-6,147),(cx+6,147),(cx+8,165),(cx-8,165)],True,5,0.25),"illus-gold",1.25,fill=PAPER); s.tree(rng,42,Y,36,14,"illus-red"); s.tree(rng,258,Y,34,13,"illus-gold"); segs.append(s)

    s = _s("pagoda", 280, Y, "senso-ji pagoda", 85, 195, "Goju-no-to — five-tiered timber pagoda rising over Asakusa roofs."); cx = 140
    for lvl in range(4):
        yb, rw = Y - lvl * 28, 34 - lvl * 5
        s.p(wpoly(rng,[(cx-rw*0.65,yb),(cx-rw*0.65,yb-20),(cx+rw*0.65,yb-20),(cx+rw*0.65,yb)],False,6,0.3),"illus-ink",1.3,fill=PAPER)
        s.p(wpoly(rng,[(cx-rw-6,yb-16),(cx,yb-25),(cx+rw+6,yb-16)],False,7,0.35),"illus-red",1.35)
    s.p(wline(rng,cx,Y-112,cx,Y-134,5,0.2),"illus-gold",1.3); segs.append(s)

    g0 = _s("g0", 220, Y); g0.tree(rng,55,Y,34,14,"illus-red"); g0.tree(rng,115,Y,42,16,"illus-gold"); g0.tree(rng,175,Y,30,13,"illus-sage")
    g1 = _s("g1", 200, Y); g1.tree(rng,64,Y,38,15,"illus-red"); g1.tree(rng,142,Y,32,13,"illus-sage"); segs.extend((g0, g1))
    boats = _boats((220, 740), 250, lambda b: (b.p(wpoly(rng,[(-16,0),(16,0),(12,5),(-12,5)],True,6,0.25),"illus-water",1.2,fill=PAPER), b.p(wline(rng,-4,0,-4,-9,4,0.2),"illus-red",1.1)))
    return {"id":"tokyo","label":"Tokyo","meta":"35.6762° N · 139.6503° E · 40m","physics":"1.00g · maglev rail","gravity":760,"jumpVel":-185,"cruise":395,"drag":3.4,"biomeSound":"tokyo","skyMode":"tokyo","skyCue":"tokyo sky · neon","waterLabel":"sumida canal","waterFact":"Yakata-bune lantern boat gliding down the Sumida River.","terrain":{"amp":0,"freq":0.004,"amp2":0,"freq2":0.01},"milestones":["Shiba Crossing","Shinkansen Siding","Asakusa Gate","Sumida Quay"],"cycle":["tokyo_tower","g0","shinkansen_viaduct","g1","torii","g0","pagoda","g1"],"segments":_pack(segs),"boats":boats,"vehicle":"shinkansen"}

def build_thar_pack():
    Y, segs = 232, []
    s = _s("sonar_quila", 360, Y, "sonar quila", 76, 284, "Jaisalmer Fort (1156) — honey-gold Trikuta sandstone bastions in the Thar."); cx = 180
    s.p(wpoly(rng,[(cx-96,Y),(cx-92,174),(cx+92,174),(cx+96,Y)],False,10,0.5),"illus-gold",1.45,fill=PAPER)
    s.p(wdome(rng,cx-56,174,20,22,0,0.35),"illus-amber",1.35); s.p(wdome(rng,cx+56,174,20,22,0,0.35),"illus-amber",1.35)
    s.p(wpoly(rng,[(cx-28,174),(cx-24,142),(cx+24,142),(cx+28,174)],False,8,0.35),"illus-red",1.4); s.p(wdome(rng,cx,142,18,14,3,0.3),"illus-gold",1.2)
    for bx in range(cx-82, cx+84, 16): s.p(warch(rng,bx,174,5,5,0.2),"illus-amber",1.15)
    segs.append(s)

    s = _s("bhadla_solar", 320, Y, "bhadla solar", 60, 270, "Thar desert photovoltaic arrays capturing 2,200 kWh/m² annual insolation."); cx = 160
    for mx in (cx-84, cx-22, cx+40): s.p(wpoly(rng,[(mx-22,194),(mx+22,184),(mx+22,198),(mx-22,208)],True,7,0.3),"illus-water",1.3,fill=PAPER); s.p(wline(rng,mx,Y,mx,196,6,0.2),"illus-trunk",1.2)
    s.p(wline(rng,cx+96,Y,cx+96,134,8,0.3),"illus-ink",1.3)
    for ang in (0, 120, 240):
        a = math.radians(ang); s.p(wline(rng,cx+96,134,cx+96+math.cos(a)*24,134+math.sin(a)*24,6,0.25),"illus-red",1.25)
    segs.append(s)

    s = _s("chhatri", 280, Y, "bada bagh chhatri", 84, 196, "Bada Bagh carved sandstone cenotaph cupola at the edge of Sam dunes."); cx = 140
    s.p(wpoly(rng,[(cx-44,Y),(cx-44,198),(cx+44,198),(cx+44,Y)],False,8,0.4),"illus-amber",1.3); s.p(wline(rng,cx-24,198,cx-24,164,6,0.25),"illus-red",1.25); s.p(wline(rng,cx+24,198,cx+24,164,6,0.25),"illus-red",1.25)
    s.p(wdome(rng,cx,164,28,22,6,0.35),"illus-gold",1.4,fill=PAPER); s.p(wline(rng,cx,136,cx,124,4,0.2),"illus-red",1.15); segs.append(s)

    s = _s("dunes", 340, Y, "sam dunes", 40, 300, "Wind-sculpted crescent barchan dunes shifting across western Rajasthan."); cx = 170
    s.p(wpoly(rng,[(cx-140,Y),(cx-56,164),(cx-12,188),(cx+58,150),(cx+146,Y)],False,12,0.55),"illus-gold",1.45,fill=PAPER)
    s.p(wline(rng,cx-56,164,cx-32,Y,8,0.4),"illus-amber",1,0.72); s.p(wline(rng,cx+58,150,cx+26,Y,8,0.4),"illus-amber",1,0.72); segs.append(s)

    g0 = _s("g0", 220, Y); g0.craters(rng,72,Y,36,18); g0.tree(rng,154,Y,30,12,"illus-sage")
    g1 = _s("g1", 200, Y); g1.craters(rng,110,Y,44,22); segs.extend((g0, g1))
    return {"id":"thar","label":"Thar","meta":"26.9157° N · 70.9083° E · 225m","physics":"0.95g · rolling sand dunes","gravity":720,"jumpVel":-182,"cruise":290,"drag":5.4,"biomeSound":"thar","skyMode":"solar","skyCue":"thar mirage · heat","waterLabel":"desert mirage","waterFact":"Shimmering dry salt pan along the edge of Sam dunes.","terrain":{"amp":9.5,"freq":0.0041,"amp2":3.6,"freq2":0.0095},"milestones":["Trikuta Gate","Sam Crest","Bhadla Array","Longewala Ridge"],"cycle":["sonar_quila","g0","bhadla_solar","g1","chhatri","g0","dunes","g1"],"segments":_pack(segs),"boats":"","vehicle":"buggy"}

def build_mariana_pack():
    Y, segs = 228, []
    s = _s("black_smoker", 320, Y, "hydrothermal vents", 95, 225, "400°C mineral chimney vents teeming with chemosynthetic tube worms."); cx = 160
    s.p(wpoly(rng,[(cx-46,Y),(cx-38,168),(cx-22,168),(cx-14,Y)],False,8,0.5),"illus-ink",1.45,fill=PAPER); s.p(wpoly(rng,[(cx+6,Y),(cx+14,146),(cx+34,146),(cx+44,Y)],False,8,0.5),"illus-ink",1.45,fill=PAPER)
    s.p(wline(rng,cx+24,146,cx+18,114,6,1.4),"illus-red",1.15,0.8); s.p(wline(rng,cx-30,168,cx-25,134,6,1.2),"illus-amber",1,0.7); s.craters(rng,54,Y,28,16); s.craters(rng,268,Y,30,18); segs.append(s)

    s = _s("sonar_tower", 300, Y, "bathymetric beacon", 100, 200, "Challenger Deep acoustic transponder moored at 10,920m depth."); cx = 150
    s.p(wpoly(rng,[(cx-18,Y),(cx-4,128),(cx+4,128),(cx+18,Y)],False,8,0.35),"illus-water",1.35); s.p(wcircle(rng,cx,122,7,10,0.3),"illus-gold",1.3,fill=PAPER)
    s.p(wdome(rng,cx,122,22,18,0,0.3),"illus-water",0.95,0.55); s.p(wdome(rng,cx,122,36,30,0,0.3),"illus-water",0.85,0.35); segs.append(s)

    s = _s("trench_arch", 340, Y, "challenger arch", 54, 286, "Subduction basalt arch along the Pacific–Mariana plate boundary."); cx = 170
    s.p(wpoly(rng,[(cx-110,Y),(cx-64,158),(cx,148),(cx+68,162),(cx+114,Y)],False,10,0.65),"illus-ink",1.45,fill=PAPER); s.p(warch(rng,cx,Y,36,18,0.45),"illus-water",1.3,fill=PAPER)
    s.p(wline(rng,cx-82,Y,cx-88,134,8,1.3),"illus-sage",1.2); s.p(wline(rng,cx+88,Y,cx+96,142,8,1.3),"illus-gold",1.2); segs.append(s)

    s = _s("tube_worms", 280, Y, "riftia colony", 76, 204, "Bioluminescent Riftia plumes clustered beside warm basalt fissures."); cx = 140
    for rx, h in ((-44,46),(-26,62),(-8,54),(12,68),(30,48),(48,38)): s.p(wline(rng,cx+rx,Y,cx+rx+2,Y-h,7,0.6),"illus-ink",1.3); s.p(wline(rng,cx+rx+2,Y-h,cx+rx+3,Y-h-7,4,0.3),"illus-red",2)
    segs.append(s)

    g0 = _s("g0", 220, Y); g0.craters(rng,62,Y,28,18); g0.craters(rng,158,Y,34,22); g1 = _s("g1", 200, Y); g1.craters(rng,100,Y,42,20); segs.extend((g0, g1))
    return {"id":"mariana","label":"Mariana","meta":"11.3733° N · 142.5917° E · -10,920m","physics":"0.35g · buoyant float","gravity":265,"jumpVel":-142,"cruise":245,"drag":2.1,"biomeSound":"mariana","skyMode":"abyss","skyCue":"abyssal drift · sonar","waterLabel":"hadal current","waterFact":"1,086 bar hydrostatic pressure along Challenger Deep.","terrain":{"amp":5.8,"freq":0.0049,"amp2":2.9,"freq2":0.012},"milestones":["Hadal Bench","Sirena Deep","Nero Ridge","Challenger Vent"],"cycle":["black_smoker","g0","sonar_tower","g1","trench_arch","g0","tube_worms","g1"],"segments":_pack(segs),"boats":"","vehicle":"sub"}

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Infinite horizons — Ankit Sinha</title>
<meta name="description" content="Procedural infinite horizons with terrain slopes, biome physics, milestones, and Web Audio synthesis — Delhi, Himalayas, Coast, NYC, Moon, Tokyo, Thar, and Mariana.">
<meta name="author" content="Ankit Sinha"><meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0d0d0c" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="https://anki.site/worlds.html">
<meta property="og:type" content="website"><meta property="og:title" content="Infinite horizons — Ankit Sinha"><meta property="og:description" content="8 procedural infinite horizons with terrain physics, milestones, and Web Audio soundscapes."><meta property="og:url" content="https://anki.site/worlds.html"><meta property="og:site_name" content="Ankit Sinha"><meta property="og:image" content="https://anki.site/og-card.png">
<link rel="alternate" type="application/rss+xml" title="Ankit Sinha — Notes" href="https://anki.site/rss.xml">
<link rel="icon" id="site-favicon" href="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2064%2064'%3E%3Crect%20width='64'%20height='64'%20rx='10'%20fill='%23c84b31'/%3E%3Ctext%20x='32'%20y='42'%20text-anchor='middle'%20font-family='Georgia,serif'%20font-size='26'%20fill='white'%3EA%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/base.css?v=5"><link rel="stylesheet" href="assets/horizon.css?v=1">
<script>(function(){try{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t);var s=localStorage.getItem("season");if(["spring","summer","monsoon","autumn"].indexOf(s)>=0)document.documentElement.setAttribute("data-season",s);var W=["delhi","himalayas","coast","nyc","moon","tokyo","thar","mariana"],h=(location.hash||"").slice(1).toLowerCase(),w=W.indexOf(h)>=0?h:"";if(!w){try{w=(localStorage.getItem("world")||"").toLowerCase();}catch(_){}}if(W.indexOf(w)>=0)document.documentElement.setAttribute("data-world",w);}catch(e){}})();</script>
<script src="assets/horizon.js?v=1" defer></script><script src="assets/theme.js?v=6" defer></script><script src="assets/sound.js?v=9" defer></script><script src="assets/cmd.js?v=4" defer></script>
<style>
  :root{--paper:var(--bg);--illus-red:#c84b31;--illus-gold:#b6802c;--illus-amber:#c97c2f;--illus-sage:#4e7c44;--illus-trunk:#7d6654;--illus-water:#537ea8;--illus-ink:#191918;--star-opacity:0;}
  @media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--illus-red:#e06b50;--illus-gold:#ecc054;--illus-amber:#ea8861;--illus-sage:#7eb56b;--illus-trunk:#9c7a62;--illus-water:#70a8df;--illus-ink:#ece9e1;--star-opacity:0.65;}}
  :root[data-theme="dark"]{--illus-red:#e06b50;--illus-gold:#ecc054;--illus-amber:#ea8861;--illus-sage:#7eb56b;--illus-trunk:#9c7a62;--illus-water:#70a8df;--illus-ink:#ece9e1;--star-opacity:0.65;}
  :root[data-sky="dusk"]{--sky-glow:rgba(234,120,70,0.16);--star-opacity:0.35;}
  :root[data-sky="night"]{--sky-glow:rgba(82,126,196,0.18);--star-opacity:0.92;}
  :root[data-sky="night"]:not([data-world="moon"]):not([data-world="mariana"]){--bg:#0e1218;--paper:#0e1218;--bg-soft:#151a22;--surface:#19202a;--surface-hover:#222b38;--text:#ebe9e2;--muted:#b4b8c2;--dim:#838a98;--line:rgba(235,233,226,0.14);--line-strong:rgba(235,233,226,0.26);--rule:rgba(235,233,226,0.26);--pill-bg:rgba(235,233,226,0.055);--pill-border:rgba(235,233,226,0.18);--toggle-hover:rgba(235,233,226,0.1);--illus-ink:#ebe9e2;--illus-red:#e26d52;--illus-gold:#ecc054;--illus-amber:#ea8861;--illus-sage:#7eb56b;--illus-water:#70a8df;}
  :root[data-world="moon"]{--bg:#0b0c10;--paper:#0b0c10;--bg-soft:#12141b;--surface:#181b24;--surface-hover:#202430;--text:#e6e8ef;--muted:#b2b6c6;--dim:#84899b;--line:rgba(230,232,239,0.14);--line-strong:rgba(230,232,239,0.28);--rule:rgba(230,232,239,0.24);--pill-bg:rgba(230,232,239,0.06);--pill-border:rgba(230,232,239,0.2);--toggle-hover:rgba(230,232,239,0.1);--accent:#e5a95e;--illus-red:#e5a95e;--illus-gold:#dcd4b8;--illus-amber:#9aa5c4;--illus-sage:#8796b2;--illus-trunk:#7e869c;--illus-water:#7aa5e8;--illus-ink:#e6e8ef;--sky-glow:rgba(122,165,232,0.11);--horizon-glow:rgba(230,232,239,0.05);--star-opacity:0.95;}
  :root[data-world="moon"][data-sky="dusk"]{--sky-glow:rgba(229,169,94,0.14);}:root[data-world="moon"][data-sky="night"]{--sky-glow:rgba(122,165,232,0.19);}
  :root[data-world="mariana"]{--bg:#07131a;--paper:#07131a;--bg-soft:#0b1b24;--surface:#102430;--surface-hover:#163140;--text:#dff1f6;--muted:#9ec4d1;--dim:#6e94a3;--line:rgba(158,196,209,0.15);--line-strong:rgba(158,196,209,0.28);--rule:rgba(158,196,209,0.24);--pill-bg:rgba(158,196,209,0.06);--pill-border:rgba(158,196,209,0.22);--toggle-hover:rgba(158,196,209,0.11);--accent:#5ad2c8;--illus-red:#f08a6c;--illus-gold:#7ee0d2;--illus-amber:#5aa8c9;--illus-sage:#4fb99f;--illus-trunk:#4a768a;--illus-water:#5ec2eb;--illus-ink:#dff1f6;--sky-glow:rgba(66,184,212,0.14);--horizon-glow:rgba(90,210,200,0.08);--star-opacity:0.75;}
  :root[data-world="tokyo"]:not([data-theme="dark"]):not([data-sky="night"]){--accent:#c83e63;--illus-red:#c83e63;--illus-water:#4b7ec9;--sky-glow:rgba(200,62,99,0.09);}
  :root[data-world="thar"]:not([data-theme="dark"]):not([data-sky="night"]){--bg:#fcf7ed;--paper:#fcf7ed;--accent:#c46a22;--illus-gold:#c78726;--illus-amber:#d47c2a;--sky-glow:rgba(218,145,42,0.12);}
  :root[data-world="himalayas"]:not([data-theme="dark"]):not([data-sky="night"]){--accent:#3b6f9c;--illus-water:#4b89c2;--illus-red:#c84b31;--illus-sage:#3f6e59;--sky-glow:rgba(75,137,194,0.12);}
  :root[data-world="coast"]:not([data-theme="dark"]):not([data-sky="night"]){--accent:#2b7a78;--illus-water:#2b82a8;--illus-sage:#3e7c4f;--sky-glow:rgba(43,130,168,0.11);}
  body{min-height:100svh;display:flex;flex-direction:column;position:relative;}
  .page-shell{position:relative;z-index:1;width:100%;max-width:44rem;margin:0 auto;padding:20px 24px 8px;display:flex;flex-direction:column;gap:12px;flex:1;justify-content:center;}
  .topbar,.top-actions{display:flex;align-items:center;gap:6px;}.topbar{justify-content:space-between;gap:12px;}
  .back{color:var(--dim);font-family:var(--mono);font-size:11.5px;letter-spacing:.01em;text-decoration-line:underline;text-decoration-color:transparent;text-underline-offset:.25em;transition:color .16s ease,text-decoration-color .16s ease;}.back:hover{color:var(--text);text-decoration-color:var(--rule);}
  .sound-toggle,.cmd-btn,.snap-btn{height:30px;padding:0 10px;display:inline-flex;align-items:center;gap:6px;border:1px solid var(--pill-border);border-radius:999px;background:var(--pill-bg);color:var(--muted);font-family:var(--mono);font-size:11px;line-height:1;cursor:pointer;transition:color .16s ease,border-color .16s ease,background-color .16s ease;}.snap-btn.is-saved{color:var(--accent);border-color:var(--accent);}
  .theme-toggle{width:32px;height:32px;display:grid;place-items:center;border:1px solid transparent;border-radius:999px;background:transparent;color:var(--dim);cursor:pointer;padding:0;transition:color .16s ease,border-color .16s ease,background-color .16s ease;}
  .sound-toggle:hover,.cmd-btn:hover,.snap-btn:hover,.theme-toggle:hover{color:var(--text);border-color:var(--pill-border);background:var(--toggle-hover);}
  .sound-toggle .icon-sound-on,.theme-toggle .icon-sun{display:none;}.sound-toggle .icon-sound-off,.theme-toggle .icon-moon{display:block;}
  .sound-toggle.is-on{color:var(--accent);border-color:var(--accent);}.sound-toggle.is-on .icon-sound-on{display:block;}.sound-toggle.is-on .icon-sound-off{display:none;}
  @media(prefers-color-scheme:dark){:root:not([data-theme="light"]) .theme-toggle .icon-sun{display:block;}:root:not([data-theme="light"]) .theme-toggle .icon-moon{display:none;}}
  :root[data-theme="dark"] .theme-toggle .icon-sun{display:block;}:root[data-theme="dark"] .theme-toggle .icon-moon{display:none;}
  .intro-block{padding:2px 0;}
  .eyebrow{display:inline-flex;align-items:center;gap:8px;color:var(--accent);font-family:var(--mono);font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;margin-bottom:5px;}
  .eyebrow::before{content:"";width:5px;height:5px;border-radius:50%;background:var(--accent);}
  h1{font-family:var(--display);font-weight:400;font-size:clamp(1.65rem,1.6vw + 1.1rem,2.2rem);line-height:1.1;letter-spacing:-.025em;}
  .world-meta{margin-top:6px;display:flex;flex-wrap:wrap;gap:5px 14px;font-family:var(--mono);font-size:11px;color:var(--dim);font-variant-numeric:tabular-nums;}#world-odo{color:var(--accent);}
  .world-pills{margin-top:11px;display:flex;flex-wrap:wrap;gap:5px;}
  .world-pill{appearance:none;background:var(--pill-bg);border:1px solid var(--pill-border);border-radius:999px;padding:3.5px 10px;font-family:var(--mono);font-size:11px;line-height:1.35;color:var(--muted);cursor:pointer;transition:color .16s ease,border-color .16s ease,background-color .16s ease;}
  .world-pill:hover,.world-pill:focus-visible{color:var(--text);background:var(--toggle-hover);}.world-pill.is-active{color:var(--text);border-color:var(--accent);background:var(--toggle-hover);}
  .world-fact{margin-top:8px;min-height:1.45em;font-family:var(--mono);font-size:11px;line-height:1.42;color:var(--dim);}
  .horizon{z-index:1;overflow:hidden;}.horizon-bar{width:100%;max-width:44rem;margin:0 auto;padding:0 24px 4px;display:flex;align-items:center;justify-content:space-between;gap:10px;}.ride-controls{display:flex;align-items:center;gap:4px;min-width:0;}
  .ride-btn,.hop-btn,.sky-btn,.auto-btn{appearance:none;background:var(--pill-bg);border:1px solid var(--pill-border);border-radius:999px;height:24px;display:inline-flex;align-items:center;justify-content:center;padding:0 8px;color:var(--muted);font-family:var(--mono);font-size:10.5px;line-height:1;cursor:pointer;white-space:nowrap;touch-action:none;-webkit-touch-callout:none;user-select:none;-webkit-user-select:none;transition:color .16s ease,border-color .16s ease,background-color .16s ease;}
  .ride-btn{width:24px;padding:0;font-size:12px;}.ride-btn:hover,.ride-btn.active,.hop-btn:hover,.sky-btn:hover,.auto-btn:hover{color:var(--text);background:var(--toggle-hover);border-color:var(--line-strong);}.auto-btn.is-active{color:var(--accent);border-color:var(--accent);background:var(--toggle-hover);}
  .cue-text{font-family:var(--mono);font-size:10.5px;color:var(--dim);margin-left:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}.hint-keys{font-family:var(--mono);font-size:10px;color:var(--dim);white-space:nowrap;opacity:.7;}
  .horizon svg{height:clamp(180px,max(29svh,17vw),380px);}.leaf-fill{fill-opacity:.22;}.runner-head{fill:var(--bg);}
  .milestone-token{animation:token-bob 2.2s ease-in-out infinite;}@keyframes token-bob{0%,100%{transform:translateY(0);}50%{transform:translateY(-4px);}}
  .token-pop{stroke:var(--accent);stroke-width:1.4;fill:none;animation:token-burst .65s ease-out forwards;pointer-events:none;}@keyframes token-burst{0%{opacity:.95;r:5;}100%{opacity:0;r:24;}}
  @media(max-width:600px){.page-shell{padding:14px 18px 4px;gap:8px;}.horizon-bar{padding:0 18px 4px;}.ride-controls{flex-wrap:wrap;gap:5px;row-gap:5px;}.ride-btn,.hop-btn,.sky-btn,.auto-btn{height:28px;padding:0 10px;}.ride-btn{width:28px;padding:0;font-size:13px;}.cue-text{flex-basis:100%;margin-left:0;font-size:10px;opacity:.75;}.hint-keys{display:none;}.world-pills{gap:4px;}.world-pill{padding:3px 8px;font-size:10.5px;}.horizon svg{height:clamp(145px,24svh,215px);}}
  @media(max-width:440px){.top-actions{gap:4px;}.sound-toggle,.cmd-btn,.snap-btn{padding:0 8px;height:28px;font-size:10.5px;}.sound-toggle span{display:none;}}
  @media(prefers-reduced-motion:reduce){*{transition:none !important;animation:none !important;}}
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
        <svg class="icon-sound-off" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="22" y1="9" x2="16" y2="15"/><line x1="16" y1="9" x2="22" y2="15"/></svg>
        <svg class="icon-sound-on" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.8 5.8a9 9 0 0 1 0 12.4"/></svg>
        <span>music</span>
      </button>
      <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Toggle color theme" title="Switch light / dark mode (D)">
        <svg class="icon-moon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>
        <svg class="icon-sun" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4m11.4-11.4 1.4-1.4"/></svg>
      </button>
    </div>
  </div>
  <div class="intro-block">
    <p class="eyebrow">Playground / 8 Infinite horizons</p><h1 id="world-title">Himalayas</h1>
    <div class="world-meta"><span id="world-coords">34.1526° N · 77.5771° E · 4,250m</span><span id="world-physics">1.00g · rolling alpine pass</span><span id="world-odo">0.00 km · &#9733; 0</span></div>
    <div class="world-pills" id="world-pills" role="tablist" aria-label="Choose landscape">
      <button class="world-pill" type="button" data-world-btn="delhi" aria-pressed="false">Delhi</button><button class="world-pill is-active" type="button" data-world-btn="himalayas" aria-pressed="true">Himalayas</button><button class="world-pill" type="button" data-world-btn="coast" aria-pressed="false">Coast</button><button class="world-pill" type="button" data-world-btn="nyc" aria-pressed="false">NYC</button><button class="world-pill" type="button" data-world-btn="moon" aria-pressed="false">Moon</button><button class="world-pill" type="button" data-world-btn="tokyo" aria-pressed="false">Tokyo</button><button class="world-pill" type="button" data-world-btn="thar" aria-pressed="false">Thar</button><button class="world-pill" type="button" data-world-btn="mariana" aria-pressed="false">Mariana</button>
    </div>
    <p class="world-fact" id="world-fact" aria-live="polite">Click landmarks, hop rings (Space), cruise (A), or export postcard (P).</p>
  </div>
</main>
<div class="horizon" id="horizon">
  <div class="horizon-bar">
    <div class="ride-controls">
      <button class="ride-btn" id="ride-prev" type="button" aria-label="Ride backward">&lsaquo;</button><button class="ride-btn" id="ride-next" type="button" aria-label="Ride forward">&rsaquo;</button>
      <button class="hop-btn" id="hop-btn" type="button" aria-label="Hop">hop</button><button class="sky-btn" id="sky-btn" type="button" aria-label="Cycle time of day" title="Cycle day / dusk / night (T)">sky: day</button><button class="auto-btn" id="auto-btn" type="button" aria-pressed="false" aria-label="Toggle ambient cruise" title="Toggle ambient cruise (A)">auto</button>
      <span class="cue-text" id="cue-text">drag / arrows · hop rings</span>
    </div>
    <span class="hint-keys">&larr;/&rarr; ride · Space hop · A auto · T sky · P snap · 1–8</span>
  </div>
  <svg id="horizon-svg" viewBox="0 62 1440 214" preserveAspectRatio="xMidYMax slice" aria-label="Infinite procedural landscape">
    <defs id="static-defs"><linearGradient id="headlamp-grad" x1="0%" y1="50%" x2="100%" y2="50%"><stop offset="0%" stop-color="var(--illus-gold)" stop-opacity="0.28"/><stop offset="100%" stop-color="var(--illus-gold)" stop-opacity="0"/></linearGradient></defs>
    <defs id="world-defs"></defs>
    <g id="sky-layer" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <g id="bg-parallax" opacity="0.25" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <g id="world-track" fill="none" stroke-linecap="round" stroke-linejoin="round"></g>
    <path id="terrain-fill" fill="var(--paper)" stroke="none"/><path id="terrain-line" class="illus-red" fill="none" stroke-width="1.4" stroke-linecap="round"/>
    <g id="milestone-layer" fill="none" stroke-linecap="round" stroke-linejoin="round"></g><g id="fx-layer" fill="none" stroke-linecap="round" pointer-events="none"></g>
    <g id="water-band" fill="none" stroke-linecap="round" stroke-linejoin="round"><path class="illus-water water-surface" stroke-width="1.2" opacity="0.6" d="M0 242 Q360 240 720 242 T1440 242"/><g id="water-track"></g><g id="water-ripples"></g></g>
    <g id="runner" transform="translate(556 222)" fill="none" stroke-linecap="round" stroke-linejoin="round"><g id="runner-tilt"><path id="headlamp" class="headlamp-cone" d="M10 -12 L154 -38 L154 8 Z" fill="url(#headlamp-grad)" stroke="none"/><g id="vehicle-body"></g></g></g>
  </svg>
</div>
<script>
window.addEventListener("DOMContentLoaded",function(){
  var H=window.SiteHorizon,NS="http://www.w3.org/2000/svg",TILE_W=1440,BASE_X=556,BASE_Y=222;
  var WORLD_IDS=["delhi","himalayas","coast","nyc","moon","tokyo","thar","mariana"],SKIES=["day","dusk","night"],skyIdx=0;
  var $=function(id){return document.getElementById(id);};
  var worldDefs=$("world-defs"),bgParallax=$("bg-parallax"),worldTrack=$("world-track"),waterTrack=$("water-track"),skyLayer=$("sky-layer"),terrainFill=$("terrain-fill"),terrainLine=$("terrain-line"),milestoneLayer=$("milestone-layer"),fxLayer=$("fx-layer"),ripples=$("water-ripples"),runner=$("runner"),runnerTilt=$("runner-tilt"),vehicleBody=$("vehicle-body"),svg=$("horizon-svg"),horizon=$("horizon"),cueEl=$("cue-text"),factEl=$("world-fact"),titleEl=$("world-title"),coordsEl=$("world-coords"),physicsEl=$("world-physics"),odoEl=$("world-odo"),skyBtn=$("sky-btn"),autoBtn=$("auto-btn"),snapBtn=$("snap-btn");
  var pills=document.querySelectorAll("[data-world-btn]"),drawTerrain=H.createTerrainDrawer(terrainLine,terrainFill),chunkTrack=H.createChunkTrack(worldTrack),updateMilestonesPool=H.createMilestonePool(milestoneLayer);
  var cache=new Map(),defsTplCache=new Map(),chunker=null,pack=null,collectedSlots=new Set(),particles=[],vEls={};
  var st={worldX:0,waterX:0,bgX:0,vel:0,wheelAngle:0,crankAngle:0.7,jumpOffset:0,jumpVel:0,jumpBuffer:0,runnerLean:0,dragging:false,autoActive:false,inputDir:0,shiftDown:false};
  var lastTime=null,rafId=null,distPx=0,starCount=0,leftDown=false,rightDown=false,btnDir=0;

  function loadStats(id){try{distPx=parseFloat(localStorage.getItem("world_dist_"+id)||"0")||0;starCount=parseInt(localStorage.getItem("world_stars_"+id)||"0",10)||0;}catch(_){distPx=0;starCount=0;}syncOdo();}
  function saveStats(){if(!pack)return;try{localStorage.setItem("world_dist_"+pack.id,distPx.toFixed(0));localStorage.setItem("world_stars_"+pack.id,String(starCount));}catch(_){}}
  function syncOdo(){odoEl.textContent=(distPx/520).toFixed(2)+" km · ★ "+starCount;}
  function setSky(idx){skyIdx=(idx+SKIES.length)%SKIES.length;var m=SKIES[skyIdx];document.documentElement.setAttribute("data-sky",m);if(skyBtn)skyBtn.textContent="sky: "+m;if(window.SiteFavicon&&window.SiteFavicon.sync)window.SiteFavicon.sync();}
  skyBtn.addEventListener("click",function(e){e.stopPropagation();setSky(skyIdx+1);});
  function setAuto(on){st.autoActive=!!on;if(autoBtn){autoBtn.classList.toggle("is-active",st.autoActive);autoBtn.setAttribute("aria-pressed",st.autoActive?"true":"false");}if(st.autoActive)ensureLoop();}
  if(autoBtn)autoBtn.addEventListener("click",function(e){e.stopPropagation();setAuto(!st.autoActive);});

  function renderChunks(){if(pack&&chunker)chunkTrack.render(chunker,st.worldX-500,st.worldX+TILE_W+500,"#wseg-");}
  function resetWorldTrack(newPack){
    pack=newPack;chunker=H.createCycleChunker(pack.cycle,pack.segments);chunkTrack.clear();milestoneLayer.textContent="";updateMilestonesPool=H.createMilestonePool(milestoneLayer);collectedSlots.clear();
    Object.assign(st,{worldX:0,waterX:0,bgX:0,vel:0,jumpOffset:0,jumpVel:0,jumpBuffer:0,runnerLean:0});
    H.mountBiomeDefs(worldDefs,pack,defsTplCache);
    bgParallax.innerHTML=pack.bgParallax?'<use href="#bg-tile"/><use href="#bg-tile" x="1440"/>':"";
    waterTrack.innerHTML=pack.boats?'<use href="#biome-water-tile"/><use href="#biome-water-tile" x="1440"/>':"";
    document.documentElement.setAttribute("data-world",pack.id);
    titleEl.textContent=pack.label;coordsEl.textContent=pack.meta;physicsEl.textContent=pack.physics;
    factEl.textContent="Click landmarks, hop rings (Space), cruise (A), or export postcard (P).";cueEl.textContent="drag / arrows · hop rings";
    loadStats(pack.id);H.renderSkyEl(skyLayer,pack.skyMode);vEls=H.renderVehicleEl(vehicleBody,pack.vehicle);particles=H.initParticles(fxLayer,pack.id);
    renderChunks();drawTerrain(pack,st.worldX,BASE_Y,false);updateMilestonesPool(pack,st.worldX,BASE_Y,collectedSlots);
    [worldTrack,waterTrack,bgParallax].forEach(function(n){n.setAttribute("transform","translate(0 0)");});
    runner.setAttribute("transform","translate("+BASE_X+" "+H.terrainY(pack,BASE_X,BASE_Y).toFixed(2)+")");runnerTilt.setAttribute("transform","");
    if(window.SiteFavicon&&window.SiteFavicon.sync)window.SiteFavicon.sync();
    if(window.SiteSound&&window.SiteSound.setBiome)window.SiteSound.setBiome(pack.biomeSound);
  }
  function checkMilestoneCapture(){
    if(!pack||st.jumpOffset>-12)return;
    var rwx=st.worldX+BASE_X,slot=Math.floor(rwx/520);if(slot===0||collectedSlots.has(slot))return;
    var ringWx=slot*520+260;
    if(Math.abs(rwx-ringWx)<=30){
      collectedSlots.add(slot);starCount+=1;saveStats();syncOdo();
      var names=pack.milestones||["horizon marker"],label=names[Math.abs(slot)%names.length];
      cueEl.textContent="★ "+label;factEl.textContent="Collected ring · "+label+" ("+(distPx/520).toFixed(2)+" km)";
      var c=document.createElementNS(NS,"circle");c.setAttribute("class","token-pop");c.setAttribute("cx",String(ringWx-st.worldX));c.setAttribute("cy",String(H.terrainY(pack,ringWx,BASE_Y)-42));c.setAttribute("r","6");
      ripples.appendChild(c);setTimeout(function(){if(c.parentNode)c.parentNode.removeChild(c);},700);
      if(window.SiteSound&&window.SiteSound.playMilestone)window.SiteSound.playMilestone(pack.biomeSound);
      updateMilestonesPool(pack,st.worldX,BASE_Y,collectedSlots);
    }
  }
  function advanceWorld(dx){
    st.worldX+=dx;distPx+=Math.abs(dx);if(Math.random()<0.08)saveStats();syncOdo();
    st.waterX+=dx*0.34;st.bgX=H.wrapMod(st.bgX+dx*0.25,TILE_W);st.wheelAngle=(st.wheelAngle+dx*(180/(Math.PI*6)))%360;st.crankAngle+=dx*0.14;
    renderChunks();drawTerrain(pack,st.worldX,BASE_Y,false);updateMilestonesPool(pack,st.worldX,BASE_Y,collectedSlots);
    worldTrack.setAttribute("transform","translate("+(-st.worldX).toFixed(2)+" 0)");
    waterTrack.setAttribute("transform","translate("+(-H.wrapMod(st.waterX,TILE_W)).toFixed(2)+" 0)");
    bgParallax.setAttribute("transform","translate("+(-st.bgX).toFixed(2)+" 0)");
    H.updateVehicleAnim(vEls,pack.vehicle,st.wheelAngle,st.crankAngle);
  }
  function ensureLoop(){if(!rafId){lastTime=null;rafId=requestAnimationFrame(tick);}}
  function playHop(){if(window.SiteSound&&window.SiteSound.playHop)window.SiteSound.playHop(pack.biomeSound);else if(window.SiteSound)window.SiteSound.playBell();}
  function hop(){if(!pack)return;H.tryHop(st,{gravity:pack.gravity,jumpVel:pack.jumpVel,isSub:pack.vehicle==="sub",pack:pack,baseX:BASE_X,baseY:BASE_Y,coyotePx:3,bufferSec:0.2},playHop);ensureLoop();}

  function tick(now){
    rafId=null;var dt=lastTime===null?0.016:Math.min(0.05,Math.max(0.001,(now-lastTime)/1000));lastTime=now;
    if(pack){
      var res=H.stepPhysics(st,dt,{gravity:pack.gravity,jumpVel:pack.jumpVel,drag:pack.drag||4.2,cruise:pack.cruise,sprint:pack.cruise*1.45,isSub:pack.vehicle==="sub",pack:pack,baseX:BASE_X,baseY:BASE_Y});
      if(res.dx)advanceWorld(res.dx);
      if(st.jumpOffset<0||st.jumpVel!==0)checkMilestoneCapture();
      if(res.landed){H.spawnPuff(fxLayer,BASE_X,H.terrainY(pack,st.worldX+BASE_X,BASE_Y));if(window.SiteSound&&window.SiteSound.playLand)window.SiteSound.playLand(res.impactVel,pack.biomeSound);}
      if(res.reJumped)playHop();
    }
    H.stepParticles(particles,dt,st.vel,pack?pack.id:"");
    if(window.SiteSound&&pack)window.SiteSound.setSpeed(Math.min(1,Math.abs(st.vel)/pack.cruise));
    var moving=st.dragging?dragCtrl.isMoved():Math.abs(st.vel)>4,bob=(st.jumpOffset===0&&moving)?Math.sin(st.crankAngle*2)*0.45:0,gy=H.terrainY(pack,st.worldX+BASE_X,BASE_Y);
    runner.setAttribute("transform","translate("+BASE_X+" "+(gy+st.jumpOffset+bob).toFixed(2)+")");
    var slope=H.terrainSlopeDeg(pack,st.worldX+BASE_X,BASE_Y),tLean=st.jumpOffset<0?Math.max(-7,Math.min(6,st.jumpVel*0.03)):Math.max(-14,Math.min(14,slope+st.vel*0.01));
    st.runnerLean+=(tLean-st.runnerLean)*Math.min(1,14*dt);if(Math.abs(st.runnerLean-tLean)<0.08)st.runnerLean=tLean;
    runnerTilt.setAttribute("transform",Math.abs(st.runnerLean)>0.15?"rotate("+st.runnerLean.toFixed(1)+" 0 -6)":"");
    if(st.autoActive||st.inputDir!==0||st.vel!==0||st.dragging||st.jumpOffset<0||st.jumpVel!==0||Math.abs(st.runnerLean-tLean)>0.08)rafId=requestAnimationFrame(tick);else saveStats();
  }

  function buildPostcardSvgString(){
    var cs=getComputedStyle(document.documentElement),cv=function(n,fb){return cs.getPropertyValue(n).trim()||fb;};
    var vars={"--paper":cv("--paper",cv("--bg","#ffffff")),"--bg":cv("--bg","#ffffff"),"--illus-red":cv("--illus-red","#c84b31"),"--illus-gold":cv("--illus-gold","#b6802c"),"--illus-amber":cv("--illus-amber","#c97c2f"),"--illus-sage":cv("--illus-sage","#4e7c44"),"--illus-trunk":cv("--illus-trunk","#7d6654"),"--illus-water":cv("--illus-water","#537ea8"),"--illus-ink":cv("--illus-ink","#191918"),"--accent":cv("--accent","#c84b31"),"--dim":cv("--dim","#6f6c65"),"--star-opacity":cv("--star-opacity","0")};
    var clone=svg.cloneNode(true);clone.setAttribute("xmlns",NS);clone.setAttribute("width","1440");clone.setAttribute("height","214");
    var stN=document.createElementNS(NS,"style");
    stN.textContent=".illus-red{stroke:"+vars["--illus-red"]+";}.illus-gold{stroke:"+vars["--illus-gold"]+";}.illus-amber{stroke:"+vars["--illus-amber"]+";}.illus-sage{stroke:"+vars["--illus-sage"]+";}.illus-trunk{stroke:"+vars["--illus-trunk"]+";}.illus-water{stroke:"+vars["--illus-water"]+";}.illus-ink{stroke:"+vars["--illus-ink"]+";}.leaf-fill{fill:"+vars["--illus-gold"]+";fill-opacity:.22;}.runner-head{fill:"+vars["--bg"]+";}.sky-stars{opacity:"+vars["--star-opacity"]+";}.fx-mote{stroke:"+vars["--dim"]+";opacity:.38;}.beacon-dot{fill:"+vars["--illus-red"]+";}";
    var bgR=document.createElementNS(NS,"rect");bgR.setAttribute("x","0");bgR.setAttribute("y","62");bgR.setAttribute("width","1440");bgR.setAttribute("height","214");bgR.setAttribute("fill",vars["--paper"]);
    clone.insertBefore(stN,clone.firstChild);clone.insertBefore(bgR,stN.nextSibling);
    return new XMLSerializer().serializeToString(clone).replace(/var\\((--[a-z-]+)\\)/g,function(_,k){return vars[k]||"#888";});
  }
  window.buildPostcardSvgString=buildPostcardSvgString;
  function exportPostcard(){
    if(!pack)return;
    var url=URL.createObjectURL(new Blob([buildPostcardSvgString()],{type:"image/svg+xml;charset=utf-8"})),img=new Image();
    img.onload=function(){
      var c=document.createElement("canvas");c.width=1440;c.height=248;var ctx=c.getContext("2d"),cs=getComputedStyle(document.documentElement);
      ctx.fillStyle=cs.getPropertyValue("--paper").trim()||cs.getPropertyValue("--bg").trim()||"#ffffff";ctx.fillRect(0,0,c.width,c.height);ctx.drawImage(img,0,0,1440,214);
      ctx.fillStyle=cs.getPropertyValue("--dim").trim()||"#6f6c65";ctx.font="12px monospace";ctx.fillText("anki.site/worlds · "+pack.label+" · "+pack.meta+" · "+odoEl.textContent,24,234);URL.revokeObjectURL(url);
      c.toBlob(function(b){if(!b)return;var a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="anki-site-"+pack.id+".png";document.body.appendChild(a);a.click();document.body.removeChild(a);setTimeout(function(){URL.revokeObjectURL(a.href);},1000);if(snapBtn){snapBtn.textContent="saved";snapBtn.classList.add("is-saved");setTimeout(function(){snapBtn.textContent="snap";snapBtn.classList.remove("is-saved");},1500);}},"image/png");
    };img.src=url;
  }
  if(snapBtn)snapBtn.addEventListener("click",function(e){e.stopPropagation();exportPostcard();});

  var dragCtrl=H.bindPointerDrag(horizon,st,{scale:1.1,maxVel:360,shouldIgnore:function(e){return(e.button!==undefined&&e.button!==0)||!!e.target.closest("button");},onDown:function(){setAuto(false);},onDrag:advanceWorld,ensureLoop:ensureLoop});
  horizon.addEventListener("click",function(e){
    if(dragCtrl.consumeSuppress())return;
    var pt=H.svgCoords(svg,e);if(!pt||!pack){hop();return;}
    if(pt.sy>=242){if(pack.id==="moon"||pack.id==="thar"){H.spawnPuff(fxLayer,pt.sx,Math.min(266,Math.max(246,pt.sy)));if(window.SiteSound&&window.SiteSound.playLand)window.SiteSound.playLand(120,pack.biomeSound);}else{H.spawnRippleEl(ripples,pt.sx,Math.min(273,Math.max(248,pt.sy)));if(window.SiteSound)window.SiteSound.playRipple();}factEl.textContent=pack.waterFact;}
    else if(e.target&&e.target.id==="meteor-hit"){cueEl.textContent="perseid bolide · lunar sky";factEl.textContent="Micrometeorite streak flashing unfiltered through lunar vacuum.";if(window.SiteSound&&window.SiteSound.playMilestone)window.SiteSound.playMilestone("moon");}
    else if(pt.sx>=195&&pt.sx<=275&&pt.sy<=135){setSky(skyIdx+1);cueEl.textContent=pack.skyCue+" ("+SKIES[skyIdx]+")";factEl.textContent=pack.skyCue+" — switched sky to "+SKIES[skyIdx]+".";}
    else{var ch=chunker&&Math.abs(pt.sx-BASE_X)>26?chunker.chunkAt(pt.sx+st.worldX):null,m=ch?pack.segments[ch.id]:null;if(m&&m.name&&pt.sx+st.worldX-ch.x0>=m.a&&pt.sx+st.worldX-ch.x0<=m.b){cueEl.textContent=m.name;factEl.textContent=m.fact;if(window.SiteSound)window.SiteSound.playSpokeTick();}else hop();}
  });

  function syncDir(){var kd=(rightDown?1:0)-(leftDown?1:0);st.inputDir=kd!==0?kd:btnDir;if(st.inputDir!==0){setAuto(false);ensureLoop();}}
  H.bindHold($("ride-prev"),-1,{onStart:function(d){btnDir=d;syncDir();},onStop:function(d){if(btnDir===d)btnDir=0;syncDir();}});
  H.bindHold($("ride-next"),1,{onStart:function(d){btnDir=d;syncDir();},onStop:function(d){if(btnDir===d)btnDir=0;syncDir();}});
  if($("hop-btn")){$("hop-btn").addEventListener("pointerdown",function(e){e.stopPropagation();});$("hop-btn").addEventListener("click",function(e){e.stopPropagation();hop();});}
  document.addEventListener("click",function(e){if(e.detail>0&&e.target&&e.target.closest){var el=e.target.closest("button,a[href]");if(el)el.blur();}},true);
  document.addEventListener("keydown",function(e){
    if(e.metaKey||e.ctrlKey||e.altKey||document.querySelector(".cmd-backdrop.is-open"))return;
    if(e.target&&(e.target.tagName==="INPUT"||e.target.tagName==="TEXTAREA"||e.target.tagName==="SELECT"||e.target.isContentEditable))return;
    st.shiftDown=!!e.shiftKey;
    if(e.key==="ArrowRight"){e.preventDefault();rightDown=true;syncDir();}else if(e.key==="ArrowLeft"){e.preventDefault();leftDown=true;syncDir();}
    else if(e.code==="Space"||e.key===" "){if(!(e.target&&e.target.closest&&e.target.closest("button,a[href],[role='button']"))){e.preventDefault();if(!e.repeat)hop();}}
    else if(e.key==="a"||e.key==="A")setAuto(!st.autoActive);else if(e.key==="p"||e.key==="P")exportPostcard();else if(e.key==="t"||e.key==="T")setSky(skyIdx+1);
    else if(e.key>="1"&&e.key<="8"){var id=WORLD_IDS[parseInt(e.key,10)-1];if(id)loadWorld(id);}
  });
  document.addEventListener("keyup",function(e){st.shiftDown=!!e.shiftKey;if(e.key==="ArrowRight"){rightDown=false;syncDir();}else if(e.key==="ArrowLeft"){leftDown=false;syncDir();}});

  function loadWorld(id){
    if(WORLD_IDS.indexOf(id)<0)return;
    pills.forEach(function(p){var on=p.getAttribute("data-world-btn")===id;p.classList.toggle("is-active",on);p.setAttribute("aria-pressed",on?"true":"false");});
    try{localStorage.setItem("world",id);}catch(_){}if(location.hash!=="#"+id){try{history.replaceState(null,"","#"+id);}catch(_){}}
    if(cache.has(id)){resetWorldTrack(cache.get(id));return;}
    fetch("worlds/"+id+".json").then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(d){cache.set(id,d);resetWorldTrack(d);}).catch(function(){factEl.textContent="Could not load landscape pack.";});
  }
  window.WorldsApp={loadWorld:loadWorld,getWorld:function(){return pack?pack.id:null;}};
  window.addEventListener("hashchange",function(){var h=(location.hash||"").slice(1).toLowerCase();if(WORLD_IDS.indexOf(h)>=0)loadWorld(h);});
  pills.forEach(function(p){p.addEventListener("click",function(){loadWorld(p.getAttribute("data-world-btn"));});});
  var initH=(location.hash||"").slice(1).toLowerCase(),saved="";try{saved=(localStorage.getItem("world")||"").toLowerCase();}catch(_){}
  setSky(0);loadWorld(WORLD_IDS.indexOf(initH)>=0?initH:(WORLD_IDS.indexOf(saved)>=0?saved:"himalayas"));
});
</script></body></html>'''

def render_worlds_data():
    rng.seed(108)
    packs = [build_delhi_pack(), build_himalayas_pack(), build_coast_pack(), build_nyc_pack(), build_moon_pack(), build_tokyo_pack(), build_thar_pack(), build_mariana_pack()]
    for w in packs: w["bgParallax"] = _bg_parallax(w["id"])
    return packs, HTML_TEMPLATE

def main():
    check_mode = "--check" in sys.argv[1:]
    packs, html_doc = render_worlds_data()
    worlds_dir = ROOT / "worlds"; worlds_dir.mkdir(exist_ok=True); drifts = []
    for p_data in packs:
        p = worlds_dir / f"{p_data['id']}.json"; txt = json.dumps(p_data, separators=(",", ":"), ensure_ascii=False)
        if check_mode:
            if (p.read_text(encoding="utf-8") if p.exists() else None) != txt: drifts.append(str(p))
        else: p.write_text(txt, encoding="utf-8")
    html_out = ROOT / "worlds.html"
    if check_mode:
        if (html_out.read_text(encoding="utf-8") if html_out.exists() else None) != html_doc: drifts.append(str(html_out))
        if drifts: raise SystemExit("Drift detected in worlds artifacts: " + ", ".join(drifts))
        print(f"OK {html_out} + {len(packs)} world packs")
    else:
        html_out.write_text(html_doc, encoding="utf-8"); print(f"Wrote {html_out} ({len(html_doc)} bytes) + {len(packs)} world packs")

if __name__ == "__main__":
    main()
