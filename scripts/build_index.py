"""Generator for /index.html using shared svg_kit primitives, batched SVG paths, and SiteHorizon runtime."""
import json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_kit import WORLD_IDS, WORLD_LABELS, WORLD_WEATHERS, compact_themes_json, warch, wline, wpetal, wpoly

rng, GROUND_Y, TILE_W = random.Random(42), 232, 2880

class DSeg:
    """Delhi horizon segment preserving layered hierarchy with batched <path> output."""
    __slots__ = ("id", "w", "name", "mon_a", "mon_b", "trunk", "gold", "amber", "sage", "red_hatch", "red_light", "red", "fireflies")

    def __init__(self, seg_id, w, name="", mon_a=None, mon_b=None):
        self.id, self.w, self.name, self.mon_a, self.mon_b = seg_id, w, name, mon_a, mon_b
        self.trunk, self.gold, self.amber, self.sage, self.red_hatch, self.red_light, self.red, self.fireflies = [], [], [], [], [], [], [], []

    def dhatch(self, x1, y1, x2, y2, spacing=5.5):
        w, h, c = x2 - x1, y2 - y1, -(y2 - y1) + spacing * 0.5
        while c < w:
            xs = [p for p in ((x1, y1 - c) if y1 <= y1 - c <= y2 else None, (x2, y1 + w - c) if y1 <= y1 + w - c <= y2 else None, (x1 + c, y1) if x1 < x1 + c < x2 else None, (x1 + h + c, y2) if x1 < x1 + h + c < x2 else None) if p]
            if len(xs) >= 2: self.red_hatch.append(wline(rng, xs[0][0], xs[0][1], xs[1][0], xs[1][1], 8, 0.3))
            c += spacing

    def add_trees(self, specs):
        for cx, h, w, cls in specs:
            by, ttop = GROUND_Y - 2, GROUND_Y - 2 - h * 0.45
            self.trunk.extend((wline(rng, cx-1.2, by, cx-0.5, ttop, 8, 0.4), wline(rng, cx+1.2, by, cx+0.5, ttop+3, 8, 0.4), wline(rng, cx, ttop+6, cx-w*0.22, ttop-h*0.14, 6, 0.35), wline(rng, cx, ttop+4, cx+w*0.22, ttop-h*0.12, 6, 0.35)))
            fol, cy, rx, ry = [], by - h * 0.66, w * 0.52, h * 0.36
            for pidx in range(2):
                lobes = rng.randint(14, 18)
                pts = [(cx + rx * (1 + 0.16 * math.sin(i * 2.7 + pidx) + rng.uniform(-0.08, 0.1)) * math.cos(2 * math.pi * i / lobes), cy + ry * (1 + 0.16 * math.sin(i * 2.7 + pidx) + rng.uniform(-0.08, 0.1)) * math.sin(2 * math.pi * i / lobes)) for i in range(lobes + 1)]
                fol.append("".join([f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"] + [f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {(pts[i][0]+pts[i+1][0])/2:.1f} {(pts[i][1]+pts[i+1][1])/2:.1f}" for i in range(len(pts) - 1)]) + "Z")
            for _ in range(rng.randint(3, 5)):
                ox, oy, srx, sry = cx + rng.uniform(-rx*0.48, rx*0.48), cy + rng.uniform(-ry*0.42, ry*0.42), rng.uniform(rx*0.24, rx*0.42), rng.uniform(ry*0.24, ry*0.42)
                pts = [(ox + srx * math.cos(2 * math.pi * k / 6 + rng.uniform(-0.2, 0.2)), oy + sry * math.sin(2 * math.pi * k / 6 + rng.uniform(-0.2, 0.2))) for k in range(7)]
                fol.append("".join([f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"] + [f"Q{pts[k][0]:.1f} {pts[k][1]:.1f} {(pts[k][0]+pts[k+1][0])/2:.1f} {(pts[k][1]+pts[k+1][1])/2:.1f}" for k in range(len(pts) - 1)]))
            getattr(self, cls).extend(fol)

    def add_lamp(self, px, tall=True):
        self.red.append(wpoly(rng, [(px-5,GROUND_Y+9),(px-5,GROUND_Y-16),(px+5,GROUND_Y-16),(px+5,GROUND_Y+9)], True, 7, 0.35))
        if tall:
            self.red.extend((wline(rng,px,GROUND_Y-16,px,GROUND_Y-46,8,0.3), wline(rng,px-6,GROUND_Y-44,px+6,GROUND_Y-44,5,0.2)))
            self.red_light.append(warch(rng, px, GROUND_Y - 46, 4.5, 2, 0.25))

    def finalize(self):
        w = self.w
        self.red.extend((wline(rng,0,GROUND_Y,w,GROUND_Y,16,0.35), wline(rng,0,GROUND_Y+9,w,GROUND_Y+9,16,0.35), wline(rng,0,GROUND_Y-12,w,GROUND_Y-12,16,0.4)))
        self.red_light.append(wline(rng, 0, GROUND_Y - 9, w, GROUND_Y - 9, 18, 0.3))
        for bx in range(6, w, 12):
            if self.mon_a is None or not (self.mon_a <= bx <= self.mon_b): self.red_light.append(wline(rng, bx, GROUND_Y - 9, bx, GROUND_Y, 6, 0.3))
        for ax in range(30, w, 60): self.red_light.append(warch(rng, ax, GROUND_Y + 18, 23, 2, 0.35))
        return self

    def render(self):
        layers = [f'    <g id="seg-{self.id}">']
        for cls, sw, op_val, arr in (("illus-trunk","1.2","",self.trunk),("illus-gold","1.15",".88",self.gold),("illus-amber","1.15",".86",self.amber),("illus-sage","1.1",".84",self.sage),("illus-red",".7",".34",self.red_hatch),("illus-red",".95",".62",self.red_light),("illus-red","1.45",".95",self.red)):
            if arr: layers.append(f'      <path class="{cls}" stroke-width="{sw}"{f" stroke-opacity=\"{op_val}\"" if op_val else ""} d="{"".join(arr)}"/>')
        if self.fireflies:
            ff = "".join(f'<circle class="firefly" style="animation-delay:{-(i*0.72):.2f}s" cx="{fx}" cy="{fy}" r="1.45"/>' for i, (fx, fy) in enumerate(self.fireflies))
            layers.append(f'      <g class="fireflies" stroke="none">{ff}</g>')
        return "\n".join(layers + ["    </g>"])

def build_svg():
    rng.seed(42); segs = []
    g0 = DSeg("g0", 180); g0.add_trees([(38,44,30,"gold"),(74,36,26,"amber"),(114,50,34,"sage"),(154,40,28,"gold")]); g0.add_lamp(92); g0.fireflies = [(68,204),(138,198)]; segs.append(g0.finalize())
    g1 = DSeg("g1", 240); g1.add_trees([(32,46,32,"sage"),(70,56,38,"gold"),(108,40,28,"amber"),(148,52,34,"gold"),(186,38,28,"sage"),(218,48,32,"amber")]); g1.add_lamp(52); g1.add_lamp(168,False); g1.fireflies = [(64,194),(166,204),(210,198)]; segs.append(g1.finalize())
    g2 = DSeg("g2", 180); g2.add_trees([(34,42,28,"amber"),(72,54,36,"gold"),(122,40,28,"sage"),(158,48,32,"gold")]); g2.add_lamp(98); g2.red_light.append(wpoly(rng,[(76,220),(76,210),(104,210),(104,220)],False,8,0.25)); g2.fireflies = [(52,199),(144,206)]; segs.append(g2.finalize())
    g3 = DSeg("g3", 240); g3.add_trees([(36,46,30,"sage"),(78,52,34,"gold"),(126,38,28,"amber"),(170,54,36,"gold"),(210,42,28,"sage")]); g3.add_lamp(56,False); g3.add_lamp(190); g3.red_light.extend((wline(rng,110,220,110,204,6,0.25),wline(rng,126,220,126,204,6,0.25))); g3.red.append(warch(rng,118,204,9.5,1,0.3)); g3.fireflies = [(84,196),(176,203)]; segs.append(g3.finalize())

    q = DSeg("qutub", 120, "qutub minar", 26, 94); qx = 60
    q.red.extend((wpoly(rng,[(26,232),(26,224),(94,224),(94,232)]),wline(rng,38,224,49,102,10,0.5),wline(rng,82,224,71,102,10,0.5),wline(rng,49,102,71,102,6,0.3),warch(rng,qx,102,8,2,0.35),wline(rng,qx,92,qx,83,5,0.25)))
    for fr in (-0.45,0.0,0.45): q.red_light.append(wline(rng,qx+20*fr,222,qx+10*fr,104,12,0.35))
    for by, bw in ((196,23),(164,20),(134,17),(108,15)):
        q.red.append(wpoly(rng,[(qx-bw,by+5),(qx-bw-3,by),(qx+bw+3,by),(qx+bw,by+5)],True,8,0.4))
        for tx_b in range(qx-bw+2, qx+bw, 5): q.red_light.append(wline(rng,tx_b,by+5,tx_b+1,by+8,4,0.2))
    q.dhatch(41,114,52,222,6); segs.append(q.finalize())

    ig = DSeg("india_gate", 360, "india gate", 44, 316); ix = 180
    ig.red.extend((wpoly(rng,[(44,232),(44,222),(316,222),(316,232)],False,12,0.5),wpoly(rng,[(56,222),(56,120),(304,120),(304,222)],False,12,0.55),wpoly(rng,[(46,120),(46,110),(314,110),(314,120)],True,12,0.45),wpoly(rng,[(58,110),(58,100),(302,100),(302,110)],False,12,0.45),wpoly(rng,[(74,100),(74,94),(286,94),(286,100)],False,12,0.4),warch(rng,ix,94,15,1,0.4),warch(rng,ix,222,46,54,0.45),warch(rng,90,222,17,28,0.4),warch(rng,270,222,17,28,0.4)))
    ig.red_light.extend([wline(rng,dx,120,dx,124,4,0.2) for dx in range(50,312,7)] + [wline(rng,170,85,190,85,6,0.25),wline(rng,64,129,296,129,14,0.35),wline(rng,100,115,260,115,14,0.3),wline(rng,56,155,132,155,10,0.35),wline(rng,228,155,304,155,10,0.35),wline(rng,68,124,68,222,14,0.4),wline(rng,292,124,292,222,14,0.4),warch(rng,ix,222,39,52,0.35),warch(rng,90,222,12,26,0.3),warch(rng,270,222,12,26,0.3)])
    for h_args in ((135,168,141,222,5),(58,131,74,220,6.5),(108,131,130,220,7.5),(230,131,252,220,7.5),(286,131,302,220,6.5),(60,101,300,109,8)): ig.dhatch(*h_args)
    segs.append(ig.finalize())

    sf = DSeg("safdarjung", 180, "safdarjung's tomb", 30, 150); tx = 90
    sf.red.extend([wpoly(rng,[(32,232),(32,192),(148,192),(148,232)],False,10,0.5),wpoly(rng,[(46,192),(46,154),(134,154),(134,192)],False,10,0.45),wpoly(rng,[(54,154),(54,146),(126,146),(126,154)],False,8,0.35),warch(rng,tx,146,34,4,0.45),wline(rng,tx,108,tx,95,5,0.25),*[warch(rng,ax,232,10,16,0.35) for ax in (56,tx,124)]])
    for ck in (54,126): sf.red_light.extend((wline(rng,ck-6,154,ck-6,142,5,0.25),wline(rng,ck+6,154,ck+6,142,5,0.25),warch(rng,ck,142,7,1,0.3)))
    sf.dhatch(35,194,46,230,5.5); sf.dhatch(48,156,64,190,6); segs.append(sf.finalize())

    lt = DSeg("lotus", 240, "lotus temple", 42, 198); lx = 120
    lt.red.append(wpoly(rng,[(44,232),(50,218),(190,218),(196,232)],False,10,0.45)); lt.dhatch(52,220,188,230,8)
    for b_x,t_x,t_y,bg,m_y in ((lx-32,lx-66,188,-28,200),(lx+32,lx+66,188,28,200),(lx-22,lx-48,152,-32,184),(lx+22,lx+48,152,32,184),(lx-12,lx-26,134,-24,168),(lx+12,lx+26,134,24,168),(lx,lx,126,-24,166),(lx,lx,126,24,166)): lt.red.append(wpetal(rng,b_x,218,t_x,t_y,bg,m_y))
    for rxp in (-42,-16,16,42): lt.red_light.append(wline(rng,lx+rxp*0.4,218,lx+rxp*0.85,174,10,0.3))
    segs.append(lt.finalize())

    hm = DSeg("humayun", 240, "humayun's tomb", 22, 218); hx = 120
    hm.red.extend((wpoly(rng,[(22,232),(22,204),(218,204),(218,232)],False,12,0.45),wpoly(rng,[(46,204),(46,152),(194,152),(194,204)],False,12,0.45),wpoly(rng,[(96,204),(96,136),(144,136),(144,204)],False,10,0.45),warch(rng,hx,204,16,34,0.4),wpoly(rng,[(94,152),(94,138),(146,138),(146,152)],False,8,0.35),warch(rng,hx,138,26,6,0.45),wline(rng,hx,106,hx,90,5,0.25)))
    hm.red_light.extend([warch(rng,ax,232,8,12,0.3) for ax in range(42,202,26)] + [warch(rng,hx,204,11,30,0.3)])
    for sxa in (70,170): hm.red.append(warch(rng,sxa,204,11,22,0.35)); hm.red_light.append(warch(rng,sxa,204,7,18,0.25))
    for cxh in (66,174): hm.red_light.extend((wline(rng,cxh-8,152,cxh-8,138,5,0.25),wline(rng,cxh+8,152,cxh+8,138,5,0.25),wline(rng,cxh,127,cxh,120,4,0.2))); hm.red.append(warch(rng,cxh,138,10,1,0.3))
    hm.dhatch(48,155,58,202,6); hm.dhatch(182,155,192,202,6); segs.append(hm.finalize())

    rf = DSeg("red_fort", 300, "red fort", 46, 254); fx = 150
    rf.red.extend([wpoly(rng,[(46,232),(46,174),(254,174),(254,232)],False,12,0.45),wpoly(rng,[(112,232),(112,134),(188,134),(188,232)],False,10,0.45),warch(rng,fx,120,12,1,0.3),warch(rng,fx,232,20,32,0.4),*[wpoly(rng,[(mx,174),(mx,166),(mx+7,166),(mx+7,174)],False,5,0.25) for mx in range(50,250,12)]])
    for txf in (112,188): rf.red.extend((wpoly(rng,[(txf-9,134),(txf-9,118),(txf+9,118),(txf+9,134)],False,6,0.3),warch(rng,txf,118,9,2,0.3))); rf.red_light.append(wline(rng,txf,107,txf,99,4,0.2))
    rf.red_light.extend((wline(rng,140,134,140,120,5,0.25),wline(rng,160,134,160,120,5,0.25),wline(rng,fx,108,fx,94,4,0.2),wline(rng,112,168,188,168,10,0.3),warch(rng,fx,232,14,29,0.3)))
    rf.dhatch(50,178,106,228,7); rf.dhatch(194,178,250,228,7); segs.append(rf.finalize())

    jm = DSeg("jama_masjid", 300, "jama masjid", 38, 262); jx = 150
    jm.red.extend((wpoly(rng,[(42,232),(42,208),(258,208),(258,232)],False,12,0.45),wpoly(rng,[(56,208),(56,174),(118,174),(118,208)],False,10,0.4),wpoly(rng,[(182,208),(182,174),(244,174),(244,208)],False,10,0.4),wpoly(rng,[(118,208),(118,144),(182,144),(182,208)],False,10,0.45),warch(rng,jx,208,21,32,0.4),wpoly(rng,[(125,144),(125,135),(175,135),(175,144)],False,8,0.3),warch(rng,jx,135,25,4,0.4),wline(rng,jx,106,jx,95,4,0.2)))
    jm.red_light.extend([warch(rng,ax,232,7,11,0.3) for ax in range(66,238,28)] + [warch(rng,jx,208,15,28,0.3),wline(rng,118,144,118,132,4,0.2),wline(rng,182,144,182,132,4,0.2)])
    for ax in (76,100,200,224): jm.red.append(warch(rng,ax,208,8,16,0.3))
    for dxm in (94,206): jm.red.extend((wpoly(rng,[(dxm-17,174),(dxm-17,164),(dxm+17,164),(dxm+17,174)],False,6,0.3),warch(rng,dxm,164,17,3,0.35),wline(rng,dxm,144,dxm,134,4,0.2)))
    for mx in (48,252):
        jm.red.extend((wline(rng,mx-6,208,mx-4,116,10,0.35),wline(rng,mx+6,208,mx+4,116,10,0.35),warch(rng,mx,108,5,1,0.25),wline(rng,mx,102,mx,95,3,0.15)))
        jm.red_light.extend((wline(rng,mx,208,mx,116,12,0.25),wline(rng,mx-4,116,mx-4,108,4,0.2),wline(rng,mx+4,116,mx+4,108,4,0.2)))
        for bym, bwm in ((182,7),(158,6),(134,5.5)): jm.red.append(wline(rng,mx-bwm,bym,mx+bwm,bym,5,0.2))
    jm.dhatch(120,148,130,204,6); jm.dhatch(170,148,180,204,6); segs.append(jm.finalize())

    jnt = DSeg("jantar_mantar", 240, "jantar mantar", 34, 206)
    jnt.red.extend((wpoly(rng,[(38,232),(38,222),(202,222),(202,232)],False,12,0.4),wpoly(rng,[(54,222),(136,104),(148,104),(148,222)],False,10,0.45),wpoly(rng,[(137,104),(137,96),(147,96),(147,104)],False,5,0.25),warch(rng,142,96,5,1,0.25),wpoly(rng,[(148,210)]+[(148+(k/12)*48,210-math.sin((k/12)*math.pi*0.5)*32) for k in range(1,13)]+[(196,222)],False,8,0.35),wpoly(rng,[(44,222),(44,192)]+[(44+(k/9)*38,192+math.sin((k/9)*math.pi*0.5)*30) for k in range(1,10)],False,8,0.35),warch(rng,122,222,12,16,0.35)))
    jnt.red_light.extend([wline(rng,54+(k/10)*82-4,222-(k/10)*118+2,54+(k/10)*82+2,222-(k/10)*118+2,4,0.2) for k in range(1,10)] + [wline(rng,172,222,172,192,6,0.25),warch(rng,96,222,8,10,0.25)])
    jnt.dhatch(116,146,144,218,6.5); segs.append(jnt.finalize())

    sb = DSeg("signature_bridge", 360, "signature bridge", 54, 310); lrib, rrib = [(88,206),(128,174),(170,140),(216,112),(254,92)], [(126,206),(156,174),(192,140),(230,114),(254,92)]
    sb.red.extend((wpoly(rng,[(84,232),(84,206),(130,206),(130,232)],False,8,0.4),wpoly(rng,lrib,False,10,0.4),wpoly(rng,rrib,False,10,0.4),wpoly(rng,[(206,120),(216,112),(235,108),(231,118)],True,6,0.3)))
    sb.dhatch(87,209,127,230,6)
    sb.red_light.extend([wline(rng,lrib[i][0],lrib[i][1],rrib[i][0],rrib[i][1],6,0.25) for i in range(1,4)] + [wline(rng,198+(k/8)*52,120-(k/8)*26,188+k*14.5,220,14,0.25) for k in range(9)] + [wline(rng,204+(k/4)*42,118-(k/4)*22,58+k*8,220,14,0.25) for k in range(5)])
    segs.append(sb.finalize())

    pq = DSeg("purana_qila", 240, "purana qila", 32, 208)
    pq.red.extend([wpoly(rng,[(54,186),(54,158),(98,158),(98,186)],False,8,0.35),warch(rng,76,158,17,3,0.35),wline(rng,76,138,76,129,4,0.2),wpoly(rng,[(124,186),(124,140),(168,140),(168,186)],False,8,0.4),wline(rng,119,140,173,140,8,0.3),warch(rng,146,126,14,1,0.3),wline(rng,146,111,146,102,4,0.2),wpoly(rng,[(36,232),(42,186),(198,186),(204,232)],False,12,0.45),warch(rng,102,232,15,22,0.35),*[wpoly(rng,[(mx,186),(mx,178),(mx+6,178),(mx+6,186)],False,4,0.25) for mx in range(44,196,11)]])
    pq.red_light.extend((wline(rng,138,186,138,140,8,0.25),wline(rng,154,186,154,140,8,0.25),wline(rng,134,140,134,126,5,0.2),wline(rng,158,140,158,126,5,0.2),wline(rng,60,232,62,186,8,0.3),wline(rng,180,232,178,186,8,0.3)))
    pq.dhatch(64,190,84,229,6); pq.dhatch(124,144,136,184,5.5); segs.append(pq.finalize())

    bl = DSeg("baoli", 240, "agrasen ki baoli", 40, 200); bx = 120
    bl.red.extend((wpoly(rng,[(44,232),(44,158),(86,158),(86,232)],False,10,0.4),wpoly(rng,[(154,232),(154,158),(196,158),(196,232)],False,10,0.4),wpoly(rng,[(42,158),(42,151),(88,151),(88,158)],False,8,0.3),wpoly(rng,[(152,158),(152,151),(198,151),(198,158)],False,8,0.3),warch(rng,bx,232,13,18,0.35)))
    for wx in (56,74,166,184): bl.red.extend((warch(rng,wx,192,6,14,0.3),warch(rng,wx,232,6,15,0.3)))
    for ty in (166,186,206): bl.red.extend((wline(rng,86,ty,bx,ty+18,6,0.25),wline(rng,154,ty,bx,ty+18,6,0.25))); bl.red_light.append(wline(rng,86,ty+18,154,ty+18,10,0.25))
    bl.dhatch(108,210,132,230,5); bl.dhatch(46,160,52,228,6); segs.append(bl.finalize())

    rs = DSeg("rashtrapati", 300, "raisina hill", 34, 266); rx = 150
    rs.red.extend((wpoly(rng,[(38,232),(38,176),(262,176),(262,232)],False,12,0.45),wline(rng,36,170,264,170,14,0.35),wpoly(rng,[(62,232),(63,138),(67,138),(68,232)],False,10,0.3),wline(rng,65,138,65,128,4,0.2),wpoly(rng,[(112,232),(112,160),(188,160),(188,232)],False,10,0.4),wpoly(rng,[(110,160),(rx,146),(190,160)],False,10,0.35),wpoly(rng,[(126,150),(126,132),(174,132),(174,150)],False,8,0.35),wline(rng,121,132,179,132,8,0.3),warch(rng,rx,132,23,3,0.4),wline(rng,rx,106,rx,92,5,0.25)))
    rs.red_light.extend([wline(rng,cx_r,176,cx_r,232,10,0.25) for cx_r in list(range(48,112,16))+list(range(196,260,16))] + [wline(rng,px_c,160,px_c,232,10,0.25) for px_c in (124,141,159,176)])
    rs.dhatch(42,180,108,229,8); rs.dhatch(192,180,258,229,8); segs.append(rs.finalize())

    hk = DSeg("hauz_khas", 240, "hauz khas", 34, 206)
    hk.red.extend((wpoly(rng,[(38,232),(38,176),(146,176),(146,232)],False,10,0.4),wline(rng,36,204,146,204,10,0.35),wpoly(rng,[(146,232),(146,158),(202,158),(202,232)],False,10,0.45),warch(rng,174,232,13,24,0.35),wpoly(rng,[(152,158),(152,146),(196,146),(196,158)],False,8,0.3),warch(rng,174,146,21,3,0.4),wline(rng,174,122,174,110,4,0.2)))
    for ax in (54,80,106,130): hk.red.extend((warch(rng,ax,232,8,12,0.3),warch(rng,ax,204,8,12,0.3)))
    for cx_k, dy in ((68,158),(114,160)): hk.red_light.extend((wline(rng,cx_k-7,176,cx_k-7,dy,5,0.2),wline(rng,cx_k+7,176,cx_k+7,dy,5,0.2),wline(rng,cx_k,dy-9,cx_k,dy-16,4,0.2))); hk.red.append(warch(rng,cx_k,dy,9,1,0.3))
    hk.dhatch(148,162,159,230,6); segs.append(hk.finalize())

    cp = DSeg("connaught", 300, "connaught place", 36, 264); cxp = 150
    cp.red.extend((wpoly(rng,[(40,232),(40,166),(260,166),(260,232)],False,12,0.45),wline(rng,38,158,262,158,14,0.35),wpoly(rng,[(124,232),(124,152),(176,152),(176,232)],False,10,0.4),wpoly(rng,[(122,152),(cxp,136),(178,152)],False,8,0.35),warch(rng,cxp,232,12,34,0.35)))
    cp.red_light.extend([wline(rng,bxc,158,bxc,166,4,0.2) for bxc in range(44,258,10)] + [wline(rng,40,174,260,174,14,0.3)])
    for ax in (56,80,104,196,220,244): cp.red.append(warch(rng,ax,232,9,34,0.35)); cp.dhatch(ax-7,198,ax+7,230,5.5)
    segs.append(cp.finalize())

    water_paths, water_boats, sky_clouds, sky_birds = [], [], [], []
    for row_y in (250, 255, 260, 266, 272):
        x = rng.randint(6, 24)
        while x < TILE_W - 20:
            ln, gap = rng.randint(18, 52), rng.randint(12, 34)
            water_paths.append(wline(rng, x, row_y, min(TILE_W - 6, x + ln), row_y, 10, 0.45)); x += ln + gap
    for ib, (bxw, byw, sc) in enumerate(((165,262,1.0),(508,265,0.95),(972,261,1.05),(1580,263,1.0),(2010,266,0.92),(2490,261,1.05))):
        bd = "".join((wpoly(rng,[(bxw-10*sc,byw),(bxw+10*sc,byw),(bxw+6*sc,byw+4*sc),(bxw-6*sc,byw+4*sc)],True,6,0.25),wline(rng,bxw,byw,bxw,byw-14*sc,6,0.2),wpoly(rng,[(bxw,byw-13*sc),(bxw+8*sc,byw-2*sc),(bxw,byw-2*sc)],True,6,0.25)))
        water_boats.append(f'<g class="yamuna-boat" style="transform-origin:{bxw}px {byw}px;animation-delay:{-(ib*1.1):.1f}s"><path d="{bd}"/></g>')
    for bxd, byd, sc in ((412,94,1.0),(434,85,0.85),(456,98,0.95),(932,88,0.8),(1580,92,0.95),(1604,83,0.82),(2040,89,0.9),(2460,96,0.85),(2482,86,0.75)):
        s = 6.5 * sc; sky_birds.append(f"M{bxd-s:.1f} {byd:.1f}q{s*0.5:.1f} {-4.5*sc:.1f} {s:.1f} 0q{s*0.5:.1f} {-4.5*sc:.1f} {s:.1f} 0")
    for cxc, cyc, cw in ((320,74,44),(820,72,52),(1380,78,38),(1860,73,48),(2340,76,42),(2740,72,46)):
        sky_clouds.extend((wline(rng,cxc,cyc,cxc+cw,cyc,10,0.8),wline(rng,cxc+8,cyc+4,cxc+cw-10,cyc+4,10,0.6)))
    kite_d = "".join((wpoly(rng,[(1296,74),(1314,89),(1296,104),(1278,89)],True,8,0.35),wline(rng,1296,74,1296,104,8,0.2),wline(rng,1278,89,1314,89,8,0.2)))

    spring_petals = []
    for i in range(22):
        pxp, pyp, rad = 55+i*62+rng.randint(-14,14), 78+(i*41)%120, math.radians(rng.uniform(-35,35))
        dx, dy, nx, ny = 3.8*math.cos(rad), 3.8*math.sin(rad), -1.9*math.sin(rad), 1.9*math.cos(rad)
        spring_petals.append(f'<path class="{("illus-red","illus-amber","illus-gold")[i%3]} petal-fill" d="M{pxp-dx:.1f} {pyp-dy:.1f}Q{pxp+nx:.1f} {pyp+ny:.1f} {pxp+dx:.1f} {pyp+dy:.1f}Q{pxp-nx:.1f} {pyp-ny:.1f} {pxp-dx:.1f} {pyp-dy:.1f}Z"/>')
    summer_rays = "".join(f'M{132+23*math.cos(2*math.pi*k/12):.1f} {100+23*math.sin(2*math.pi*k/12):.1f}L{132+(32 if k%2==0 else 28)*math.cos(2*math.pi*k/12):.1f} {100+(32 if k%2==0 else 28)*math.sin(2*math.pi*k/12):.1f}' for k in range(12))
    summer_dots = "".join(f'<circle class="illus-gold" fill="var(--illus-gold)" fill-opacity=".42" cx="{110+i*112+rng.randint(-18,18)}" cy="{92+(i*37)%105}" r="1.25"/>' for i in range(12))
    summer_heat = "".join(f'M{hx} {hy}q{hw*0.25:.1f} -3.5 {hw*0.5:.1f} 0t{hw*0.5:.1f} 0' for hx,hy,hw in ((180,174,42),(485,166,50),(745,170,48),(945,164,44),(1180,172,46)))
    rain_a, rain_b = [], []
    for i in range(40):
        rxr, ryr, ln = 35+i*35+rng.randint(-9,9), 72+(i*41)%142, rng.randint(15,24)
        (rain_a if i % 2 == 0 else rain_b).append(f"M{rxr} {ryr}l{-ln*0.26:.1f} {ln:.1f}")
    wisps = "".join(wline(rng,x1,y1,x2,y1,16,0.9) for x1,y1,x2 in ((150,82,240),(490,80,585),(835,84,935),(1150,81,1255)))
    autumn_leaves = []
    for i in range(18):
        lxf, lyf, rad = 60+i*78+rng.randint(-18,18), 78+(i*43)%118, math.radians(rng.uniform(-40,40))
        dx, dy, nx, ny = 5.4*math.cos(rad), 5.4*math.sin(rad), -2.4*math.sin(rad), 2.4*math.cos(rad)
        autumn_leaves.append(f'<path class="{"illus-gold" if i%2==0 else "illus-amber"} leaf-fill" d="M{lxf-dx:.1f} {lyf-dy:.1f}Q{lxf+nx:.1f} {lyf+ny:.1f} {lxf+dx:.1f} {lyf+dy:.1f}Q{lxf-nx:.1f} {lyf-ny:.1f} {lxf-dx:.1f} {lyf-dy:.1f}Z"/>')
    mist_d = "".join(wline(rng,x1,y1,x2,y1,20,0.5) for x1,y1,x2 in ((140,241,380),(495,243,710),(750,240,945),(1030,242,1290)))
    snow_a = [f'<circle cx="{36+i*51+rng.randint(-12,12)}" cy="{70+(i*43)%138}" r="{1.15+(i%3)*0.45:.2f}"/>' for i in range(0,28,2)]
    snow_b = [f'<circle cx="{36+i*51+rng.randint(-12,12)}" cy="{70+(i*43)%138}" r="{1.15+(i%3)*0.45:.2f}"/>' for i in range(1,28,2)]
    dust_d = "".join(wline(rng,45+i*76+rng.randint(-14,14),88+(i*37)%130,45+i*76+rng.randint(18,42),88+(i*37)%130+rng.uniform(-1.5,1.5),10,0.5) for i in range(18))
    biolum = "".join(f'<circle class="biolum-mote {"illus-gold" if i%2==0 else "illus-water"}" style="animation-delay:{-(i*0.55):.2f}s" cx="{52+i*78+rng.randint(-16,16)}" cy="{82+(i*47)%142}" r="{1.2+(i%3)*0.55:.2f}"/>' for i in range(18))
    stars = "".join(f'<circle class="night-star" style="animation-delay:{-(i*0.7):.1f}s" cx="{sx}" cy="{sy}" r="{sr:.2f}"/>' for i,(sx,sy,sr) in enumerate(((58,74,0.9),(96,86,0.7),(192,72,1.05),(268,82,0.75),(344,70,0.9),(430,88,0.8),(518,73,1.0),(612,80,0.7),(702,71,0.95),(795,84,0.75),(884,74,1.05),(966,88,0.7),(1054,72,0.9),(1140,80,0.85),(1222,73,1.0),(1312,70,0.75),(1388,83,0.95))))
    segs_meta = {s.id: ({"w": s.w, "name": s.name, "a": s.mon_a, "b": s.mon_b} if s.name else {"w": s.w}) for s in segs}
    seg_defs = "\n".join(s.render() for s in segs)

    svg_markup = f'''<svg id="horizon-svg" viewBox="0 62 1440 214" preserveAspectRatio="xMidYMax slice" role="presentation">
  <defs id="static-defs">
    <linearGradient id="headlamp-grad" x1="0%" y1="50%" x2="100%" y2="50%"><stop offset="0%" stop-color="var(--illus-gold)" stop-opacity="0.30"/><stop offset="100%" stop-color="var(--illus-gold)" stop-opacity="0"/></linearGradient>
    <g id="sky-tile"><path class="illus-ink" stroke-width="1.05" stroke-opacity=".62" d="{"".join(sky_birds)}"/><path class="illus-amber" stroke-width=".75" stroke-opacity=".28" d="{"".join(sky_clouds)}"/></g>
{seg_defs}
    <g id="water-tile"><g class="illus-water" stroke-width="1.15" stroke-opacity=".85"><path d="{"".join(water_paths)}"/>{"".join(water_boats)}</g></g>
  </defs>
  <defs id="biome-defs"></defs>
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <g id="sky-layer"><g id="delhi-sky"><g class="sun-group" id="sun-group"><circle class="illus-gold sun-core" cx="132" cy="100" r="17" stroke-width="1.2"/><circle class="illus-amber sun-halo" cx="132" cy="100" r="22" stroke-width=".75" stroke-dasharray="3 6"/><path class="wx wx-summer wx-summer-rays illus-gold" stroke-width="1.1" d="{summer_rays}"/></g><g class="night-sky" id="night-sky"><path class="illus-gold moon-crescent" d="M138.3 86.4A15 15 0 1 0 145.0 107.5A12.5 12.5 0 1 1 138.3 86.4Z" stroke-width="1.2"/><g class="night-stars" stroke="none">{stars}</g></g><g id="sky-track"><use href="#sky-tile"/><use href="#sky-tile" x="2880"/></g><g class="kite" id="kite"><path class="illus-amber" stroke-width="1.2" d="{kite_d}"/><path class="illus-ink" d="M1296 104c4 28 6 58-10 106" stroke-width=".75" stroke-opacity=".45"/></g></g><g id="biome-sky"></g></g>
    <g id="bg-parallax" opacity="0.25"></g><g id="world-track"></g>
    <path id="terrain-fill" fill="var(--paper)" stroke="none"/><path id="terrain-line" class="illus-red" fill="none" stroke-width="1.4" stroke-linecap="round"/>
    <g id="water-band"><path id="biome-water-surface" class="illus-water water-surface" stroke-width="1.2" opacity="0" d="M0 242 Q360 240 720 242 T1440 242"/><g id="water-track"><use href="#water-tile"/><use href="#water-tile" x="2880"/></g></g>
    <g id="fx-layer" pointer-events="none"></g>
    <g class="wx wx-summer"><g class="summer-rise">{summer_dots}<path class="illus-amber" stroke-opacity=".28" stroke-width=".9" d="{summer_heat}"/></g></g>
    <path class="wx wx-mist illus-water" stroke-width="1" stroke-dasharray="14 10" d="{mist_d}"/>
    <g class="wx wx-spring"><g class="petal-drift">{"".join(spring_petals)}</g></g><g class="wx wx-autumn"><g class="leaf-drift">{"".join(autumn_leaves)}</g></g>
    <g class="wx wx-monsoon illus-water" stroke-width="1.0"><path stroke-opacity=".34" stroke-width="1.3" d="{wisps}"/><path class="rain-a" d="{"".join(rain_a)}"/><path class="rain-b" d="{"".join(rain_b)}"/></g>
    <g class="wx wx-snow" stroke="none"><g class="snow-a">{"".join(snow_a)}</g><g class="snow-b">{"".join(snow_b)}</g></g>
    <g class="wx wx-dust illus-amber" stroke-width=".95" stroke-opacity=".46"><path class="dust-drift" d="{dust_d}"/></g><g class="wx wx-biolum" stroke="none">{biolum}</g><g id="ripples"></g>
    <g class="runner" id="runner" transform="translate(556 {GROUND_Y - 12})"><g id="runner-tilt" class="illus-ink" stroke-width="1.5" fill="none"><path id="headlamp" class="headlamp-cone" d="M10 -12 L154 -38 L154 8 Z" fill="url(#headlamp-grad)" stroke="none"/><g id="vehicle-body"><g id="wheel-back" transform="translate(-7 -6)"><circle cx="0" cy="0" r="5"/><path d="M0 0L4.6 0M0 0L-2.3 3.98M0 0L-2.3 -3.98" stroke-width=".85" stroke-opacity=".65"/></g><g id="wheel-front" transform="translate(9 -6)"><circle cx="0" cy="0" r="5"/><path d="M0 0L4.6 0M0 0L-2.3 3.98M0 0L-2.3 -3.98" stroke-width=".85" stroke-opacity=".65"/></g><path id="leg-back" d="M0-14L2.0 -11.4L-2.3 -8.6" stroke-opacity=".46"/><path d="M-7-6 0-14h7l2 8M0-14l-2-4m9 4 2-3"/><circle class="runner-head" cx="2" cy="-23" r="2.6"/><path d="M2-20l-2 6M0-17l6-1"/><path id="leg-front" d="M0-14L3.8 -10.3L1.3 -5.4"/></g></g></g>
  </g>
</svg>'''
    return svg_markup, segs_meta

def render_html():
    svg_markup, segments_meta = build_svg()
    segments_js, themes_js = json.dumps(segments_meta, separators=(",", ":")), compact_themes_json()
    world_ids_js, world_weathers_js, world_labels_js = json.dumps(WORLD_IDS, separators=(",", ":")), json.dumps(WORLD_WEATHERS, separators=(",", ":")), json.dumps(WORLD_LABELS, separators=(",", ":"))
    return f'''<!DOCTYPE html>
<html lang="en" data-world="delhi" data-season="spring">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover"><meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0d0d0c" media="(prefers-color-scheme: dark)">
<title>Ankit Sinha</title>
<meta name="description" content="Ankit Sinha builds backend and AI infrastructure systems that stay correct when the network lies."><meta name="author" content="Ankit Sinha">
<meta property="og:type" content="website"><meta property="og:title" content="Ankit Sinha"><meta property="og:description" content="Backend and AI infrastructure systems that stay correct when the network lies."><link rel="canonical" href="https://anki.site/"><meta property="og:url" content="https://anki.site/"><meta property="og:site_name" content="Ankit Sinha"><meta property="og:image" content="https://anki.site/og-card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="Ankit Sinha — Notes" href="https://anki.site/rss.xml">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Person","name":"Ankit Sinha","url":"https://anki.site/","jobTitle":"Backend and AI Infrastructure Engineer","homeLocation":{{"@type":"Place","name":"New Delhi, India"}},"sameAs":["https://github.com/itsgintoki","https://www.linkedin.com/in/ank1202/"]}}</script>
<link rel="icon" id="site-favicon" href="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2064%2064'%3E%3Crect%20width='64'%20height='64'%20rx='10'%20fill='%23c84b31'/%3E%3Ctext%20x='32'%20y='42'%20text-anchor='middle'%20font-family='Georgia,serif'%20font-size='26'%20fill='white'%3EA%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/horizon.css?v=1"><script src="assets/horizon.js?v=1"></script>
<script>
var SITE_THEMES={themes_js};
(function(){{try{{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t);var W={world_ids_js},WX={world_weathers_js},w=(localStorage.getItem("world")||"").toLowerCase();if(W.indexOf(w)<0)w="delhi";document.documentElement.setAttribute("data-world",w);var wl=WX[w]||WX.delhi,s=localStorage.getItem("season_"+w)||(w==="delhi"?localStorage.getItem("season"):null),sn=wl.indexOf(s)>=0?s:wl[0];document.documentElement.setAttribute("data-season",sn);var mode=(t==="light"||t==="dark")?t:(window.matchMedia&&window.matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light");if(window.SiteHorizon)window.SiteHorizon.applyPalette(SITE_THEMES,w,sn,mode);if(w!=="delhi"&&window.fetch){{window.__initWorldId=w;window.__initWorldPromise=fetch("worlds/"+w+".json").then(function(r){{return r.ok?r.json():null;}}).catch(function(){{return null;}});}}}}catch(e){{}}}})();
</script>
<script src="assets/sound.js?v=9" defer></script><script src="assets/cmd.js?v=4" defer></script>
<style>
  :root{{--serif:"Source Serif 4",ui-serif,Georgia,"Times New Roman",serif;--mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace;--paper:#ffffff;--ink:#191918;--ink-muted:#5a5955;--rule:rgba(25,25,24,0.25);--badge-bg:rgba(25,25,24,0.04);--badge-border:rgba(25,25,24,0.22);--toggle-hover:rgba(25,25,24,0.06);--sky-glow:rgba(222,176,56,0.055);--horizon-glow:rgba(105,155,86,0.045);--illus-red:#c84b31;--illus-gold:#deb038;--illus-amber:#dc7248;--illus-sage:#699b56;--illus-trunk:#7d5a44;--illus-water:#5892cb;--illus-ink:#1f1e1c;--sun-opacity:0.85;}}
  @media(prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--paper:#0d0d0c;--ink:#ece9e1;--ink-muted:#9d978c;--rule:rgba(236,233,225,0.25);--badge-bg:rgba(236,233,225,0.06);--badge-border:rgba(236,233,225,0.22);--toggle-hover:rgba(236,233,225,0.08);--sky-glow:rgba(236,192,84,0.055);--horizon-glow:rgba(126,181,107,0.045);--illus-red:#e06b50;--illus-gold:#ecc054;--illus-amber:#ea8861;--illus-sage:#7eb56b;--illus-trunk:#9c7a62;--illus-water:#70a8df;--illus-ink:#ece9e1;--sun-opacity:0.85;}}}}
  :root[data-theme="light"]{{color-scheme:light;}}:root[data-theme="dark"]{{color-scheme:dark;}}
  *{{box-sizing:border-box;}}button{{font:inherit;}}
  html{{-webkit-text-size-adjust:100%;background:var(--paper);transition:background-color 1.4s ease;}}
  body{{margin:0;min-height:100svh;display:flex;flex-direction:column;position:relative;background:var(--paper);color:var(--ink);font-family:var(--serif);font-optical-sizing:auto;font-size:clamp(16.5px,0.35vw + 15.2px,18.5px);line-height:1.74;-webkit-font-smoothing:antialiased;transition:background-color 1.4s ease,color 1.1s ease;}}
  body::before{{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;box-shadow:inset 0 150px 180px -90px var(--sky-glow),inset 0 -170px 190px -100px var(--horizon-glow);transition:box-shadow 1.4s ease;}}
  :root.theme-fast,:root.theme-fast body,:root.theme-fast body::before{{transition-duration:0.2s;}}
  .skip-link{{position:fixed;left:-9999px;top:max(14px,env(safe-area-inset-top,14px));z-index:40;padding:6px 12px;border:1px solid var(--badge-border);border-radius:999px;background:var(--paper);color:var(--ink);font-family:var(--mono);font-size:11px;line-height:1.3;letter-spacing:0.02em;text-decoration:none;}}
  .skip-link:focus,.skip-link:focus-visible{{left:max(16px,env(safe-area-inset-left,16px));outline:1.5px solid var(--illus-red);outline-offset:2px;}}
  .top-controls{{position:fixed;top:max(14px,env(safe-area-inset-top,14px));right:max(16px,env(safe-area-inset-right,16px));z-index:20;display:flex;align-items:center;gap:4px;}}
  .worlds-link{{height:30px;padding:0 10px;margin-right:4px;display:inline-flex;align-items:center;gap:5px;border:1px solid var(--badge-border);border-radius:999px;background:var(--badge-bg);color:var(--ink-muted);font-family:var(--mono);font-size:11px;line-height:1;letter-spacing:0.03em;opacity:0.92;cursor:pointer;text-decoration:none;transition:background-color 0.16s ease,color 0.16s ease,border-color 0.16s ease,opacity 0.16s ease;}}
  .theme-toggle,.sound-toggle,.keys-toggle{{width:36px;height:36px;display:grid;place-items:center;border:1px solid transparent;border-radius:999px;background:transparent;color:var(--ink-muted);opacity:0.88;cursor:pointer;padding:0;transition:background-color 0.16s ease,color 0.16s ease,border-color 0.16s ease,opacity 0.16s ease;}}.keys-toggle{{font-family:var(--mono);font-size:12px;line-height:1;}}
  .worlds-link:hover,.theme-toggle:hover,.sound-toggle:hover,.keys-toggle:hover,.keys-toggle.is-on{{background:var(--toggle-hover);color:var(--ink);border-color:var(--badge-border);opacity:1;}}
  .worlds-link:focus-visible,.theme-toggle:focus-visible,.sound-toggle:focus-visible,.keys-toggle:focus-visible{{outline:1.5px solid var(--illus-red);outline-offset:2px;opacity:1;}}
  .keys-whisper{{position:fixed;top:calc(max(14px,env(safe-area-inset-top,14px)) + 42px);right:max(16px,env(safe-area-inset-right,16px));z-index:35;max-width:calc(100vw - 32px);padding:7px 11px;border:1px solid var(--badge-border);border-radius:6px;background:var(--paper);box-shadow:0 10px 28px rgba(0,0,0,0.14);color:var(--ink-muted);font-family:var(--mono);font-size:10.5px;line-height:1.45;letter-spacing:0.015em;text-align:right;opacity:0;transform:translateY(-3px);pointer-events:none;transition:opacity 0.16s ease,transform 0.16s ease,background-color 1.4s ease;}}.keys-whisper.visible{{opacity:1;transform:translateY(0);pointer-events:auto;}}
  .sound-toggle .icon-sound-on,.theme-toggle .icon-sun{{display:none;}}.sound-toggle .icon-sound-off,.theme-toggle .icon-moon{{display:block;}}.sound-toggle.is-on{{color:var(--illus-red);opacity:0.96;}}.sound-toggle.is-on .icon-sound-on{{display:block;}}.sound-toggle.is-on .icon-sound-off{{display:none;}}
  @media(prefers-color-scheme:dark){{:root:not([data-theme="light"]) .theme-toggle .icon-sun{{display:block;}}:root:not([data-theme="light"]) .theme-toggle .icon-moon{{display:none;}}}}
  :root[data-theme="dark"] .theme-toggle .icon-sun{{display:block;}}:root[data-theme="dark"] .theme-toggle .icon-moon{{display:none;}}
  .wrap{{position:relative;z-index:1;width:100%;max-width:35.5rem;margin:auto;padding:clamp(32px,5svh,64px) 24px clamp(12px,2svh,24px);}}
  h1{{margin:0 0 0.34em;font-weight:400;font-size:clamp(2.15rem,2.2vw + 1.45rem,2.85rem);line-height:1.1;letter-spacing:-0.025em;}}
  .meta{{display:flex;flex-wrap:wrap;align-items:center;gap:0.55em;margin:0 0 1.65em;color:var(--ink-muted);font-size:0.87em;letter-spacing:0.005em;}}.meta-icon{{flex:none;color:var(--illus-red);opacity:0.9;transform:translateY(-0.5px);transition:color 2.8s ease;}}
  .coords-btn{{appearance:none;background:none;border:0;padding:1px 4px;margin:-1px -4px;border-radius:3px;color:inherit;cursor:pointer;display:inline-flex;align-items:center;transition:background-color 0.16s ease,color 0.16s ease;}}.coords-btn:hover,.coords-btn:focus-visible{{background:var(--badge-bg);color:var(--ink);outline:none;}}
  .coords-btn .ist-time{{display:none;font-family:var(--mono);font-size:0.68em;line-height:1.25;color:var(--illus-red);letter-spacing:0.03em;}}.coords-btn.show-time .coords-stack{{display:none;}}.coords-btn.show-time .ist-time{{display:inline;}}
  .coords-stack{{display:inline-flex;flex-direction:column;font-family:var(--mono);font-size:0.56em;line-height:1.15;letter-spacing:0.03em;opacity:0.82;}}.country-badge{{display:inline-flex;align-items:center;padding:0.08em 0.42em 0.06em;border:1px solid var(--badge-border);border-radius:3px;background:var(--badge-bg);color:var(--ink-muted);font-family:var(--mono);font-size:0.64em;line-height:1.25;letter-spacing:0.06em;}}
  p{{margin:0;text-wrap:pretty;}}p+p{{margin-top:1.12em;}}.ilink{{display:inline-flex;align-items:baseline;gap:0.24em;white-space:nowrap;}}.ilink-ico{{width:0.82em;height:0.82em;flex:none;align-self:center;color:var(--ink-muted);opacity:0.78;transform:translateY(-0.04em);transition:color 0.16s ease,opacity 0.16s ease;}}.ilink-ico.accent{{color:var(--illus-red);opacity:0.88;}}.ilink:hover .ilink-ico{{opacity:1;color:var(--ink);}}.ilink:hover .ilink-ico.accent{{color:var(--illus-red);}}
  a{{color:inherit;text-decoration-line:underline;text-decoration-color:var(--rule);text-decoration-thickness:1px;text-underline-offset:0.26em;transition:text-decoration-color 0.16s ease,color 0.16s ease;}}a:hover{{text-decoration-color:var(--ink);}}a:focus-visible{{outline:1.5px solid var(--illus-red);outline-offset:3px;border-radius:2px;}}
  .sections{{display:grid;align-items:center;}}.section{{grid-area:1/1;min-width:0;opacity:0;visibility:hidden;pointer-events:none;transform:translate3d(calc(var(--sec-dir,1)*14px),0,0);transition:opacity 0.28s ease,transform 0.34s cubic-bezier(0.22,1,0.36,1),visibility 0s linear 0.28s;}}.section.active{{opacity:1;visibility:visible;pointer-events:auto;transform:translate3d(0,0,0);transition:opacity 0.32s ease 0.05s,transform 0.38s cubic-bezier(0.22,1,0.36,1) 0.05s,visibility 0s linear 0s;}}
  .sec-kicker{{font-family:var(--mono);font-size:11px;letter-spacing:0.08em;text-transform:lowercase;color:var(--ink-muted);margin:0 0 0.7em;opacity:0.78;}}.sec-title{{margin:0 0 0.75em;font-weight:400;font-size:clamp(1.65rem,1.5vw + 1.15rem,2.2rem);line-height:1.15;letter-spacing:-0.02em;}}.sec-lead{{margin:0 0 1.25em;color:var(--ink);text-wrap:pretty;}}
  .entry-list{{list-style:none;margin:0;padding:0;border-top:1px solid var(--rule);}}.entry-row{{border-bottom:1px solid var(--rule);}}.entry-link,.entry-static{{display:flex;align-items:baseline;justify-content:space-between;gap:14px;padding:0.62em 0;text-decoration:none;color:inherit;}}
  .entry-email{{display:flex;align-items:center;gap:10px;}}.entry-email .entry-link{{flex:1;min-width:0;}}.copy-btn{{flex:none;appearance:none;background:transparent;border:1px solid var(--badge-border);border-radius:999px;padding:2px 8px;font-family:var(--mono);font-size:10.5px;line-height:1.3;letter-spacing:0.04em;color:var(--ink-muted);opacity:0.78;cursor:pointer;transition:opacity 0.16s ease,color 0.16s ease,background-color 0.16s ease,border-color 0.16s ease;}}.copy-btn:hover,.copy-btn:focus-visible{{opacity:1;color:var(--ink);background:var(--toggle-hover);outline:none;}}.copy-btn.is-copied{{color:var(--illus-red);border-color:var(--illus-red);opacity:1;}}
  .entry-link:hover .entry-name,.entry-link:focus-visible .entry-name{{text-decoration-color:var(--ink);}}.entry-link:focus-visible{{outline:1.5px solid var(--illus-red);outline-offset:3px;border-radius:2px;}}.entry-main{{display:flex;flex-wrap:wrap;align-items:baseline;gap:0.15em 0.65em;min-width:0;}}.entry-name{{font-weight:400;white-space:nowrap;text-decoration-line:underline;text-decoration-color:var(--rule);text-decoration-thickness:1px;text-underline-offset:0.24em;transition:text-decoration-color 0.16s ease;}}.entry-static .entry-name{{text-decoration:none;}}.entry-desc{{font-size:0.87em;color:var(--ink-muted);line-height:1.45;}}.entry-tag{{flex:none;font-family:var(--mono);font-size:11px;letter-spacing:0.03em;color:var(--ink-muted);opacity:0.82;white-space:nowrap;}}
  .whisper{{margin-top:0.85em;min-height:1.45em;font-family:var(--mono);font-size:11px;line-height:1.45;letter-spacing:0.01em;color:var(--ink-muted);opacity:0;transform:translateY(2px);transition:opacity 0.18s ease,transform 0.18s ease;}}.whisper.visible{{opacity:0.88;transform:translateY(0);}}
  .horizon-bar{{position:relative;z-index:3;width:100%;max-width:35.5rem;margin:0 auto;padding:0 24px;display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:10px;}}.ride-controls{{justify-self:start;display:flex;align-items:center;gap:4px;margin-left:-7px;max-width:100%;min-width:0;overflow:hidden;}}
  .ride-btn{{flex:none;appearance:none;background:transparent;border:1px solid transparent;border-radius:999px;padding:4px 8px;font-family:var(--mono);font-size:11.5px;line-height:1.25;color:var(--ink-muted);opacity:0.56;cursor:pointer;touch-action:none;-webkit-touch-callout:none;user-select:none;-webkit-user-select:none;transition:opacity 0.16s ease,color 0.16s ease,background-color 0.16s ease,border-color 0.16s ease;}}.ride-btn:hover,.ride-btn:focus-visible,.ride-btn.active{{opacity:0.95;color:var(--ink);background:var(--toggle-hover);border-color:var(--badge-border);outline:none;}}
  .oss-pulse{{display:flex;align-items:center;gap:10px;margin:-0.35em 0 0.9em;min-height:16px;font-family:var(--mono);font-size:10.5px;line-height:1.25;letter-spacing:0.03em;color:var(--ink-muted);opacity:0;transition:opacity 0.35s ease;}}.oss-pulse.ready{{opacity:0.82;}}.oss-pulse svg{{flex:none;display:block;overflow:visible;}}.oss-bar{{fill:var(--illus-sage);transition:fill 1.6s ease,opacity 1.6s ease;}}.oss-bar.hot{{fill:var(--illus-red);}}
  .ride-hint,.landmark-cue{{flex:0 1 auto;min-width:0;max-width:100%;font-family:var(--mono);font-size:10.5px;line-height:1.25;letter-spacing:0.04em;color:var(--ink-muted);opacity:0.45;margin-left:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:none;transition:opacity 0.45s ease;}}.ride-hint.faded{{display:none;}}.landmark-cue{{opacity:0;letter-spacing:0.03em;}}.landmark-cue.visible{{opacity:0.68;}}
  .section-nav{{display:inline-flex;align-items:center;gap:2px;flex:none;}}.sec-btn{{appearance:none;background:transparent;border:1px solid transparent;border-radius:999px;padding:2px 7px;font-family:var(--mono);font-size:10.5px;line-height:1.25;letter-spacing:0.05em;color:var(--ink-muted);opacity:0.52;cursor:pointer;transition:opacity 0.18s ease,color 0.18s ease,background-color 0.18s ease,border-color 0.18s ease;}}.sec-btn:hover,.sec-btn:focus-visible{{opacity:0.95;color:var(--ink);background:var(--toggle-hover);outline:none;}}.sec-btn.is-active{{opacity:0.96;color:var(--ink);border-color:var(--badge-border);background:var(--badge-bg);}}
  .horizon-pills{{justify-self:end;display:inline-flex;align-items:center;gap:2px;margin-right:-8px;position:relative;min-width:0;}}.world-picker{{position:relative;display:inline-flex;align-items:center;}}
  .world-pill,.season-pill{{flex:none;appearance:none;background:transparent;border:1px solid transparent;padding:4px 8px;border-radius:999px;font-family:var(--mono);font-size:10.5px;line-height:1.25;letter-spacing:0.05em;text-transform:lowercase;color:var(--ink-muted);opacity:0.58;cursor:pointer;white-space:nowrap;transition:opacity 0.18s ease,color 0.18s ease,background-color 0.18s ease,border-color 0.18s ease;}}.world-pill:hover,.world-pill:focus-visible,.world-pill[aria-expanded="true"],.season-pill:hover,.season-pill:focus-visible{{opacity:0.96;color:var(--ink);background:var(--toggle-hover);outline:none;}}.world-pill[aria-expanded="true"]{{border-color:var(--badge-border);}}.world-pill-prefix{{opacity:0.65;}}.pills-sep{{font-family:var(--mono);font-size:10px;color:var(--ink-muted);opacity:0.35;pointer-events:none;user-select:none;}}
  .world-menu{{position:absolute;right:0;bottom:calc(100% + 8px);z-index:30;min-width:184px;padding:6px;border:1px solid var(--badge-border);border-radius:10px;background:var(--paper);box-shadow:0 12px 32px rgba(0,0,0,0.16);display:none;flex-direction:column;gap:2px;}}.world-menu.is-open{{display:flex;}}
  .world-opt{{appearance:none;border:0;background:transparent;border-radius:6px;padding:5px 8px;display:flex;align-items:center;justify-content:space-between;gap:10px;font-family:var(--mono);font-size:11px;line-height:1.3;color:var(--ink-muted);cursor:pointer;text-align:left;transition:background-color 0.14s ease,color 0.14s ease;}}.world-opt:hover,.world-opt:focus-visible{{background:var(--toggle-hover);color:var(--ink);outline:none;}}.world-opt.is-active{{color:var(--illus-red);background:var(--badge-bg);}}.world-opt-meta{{font-size:9.5px;opacity:0.6;}}
  .world-menu-playground{{margin-top:4px;padding:6px 8px 4px;border-top:1px solid var(--rule);font-family:var(--mono);font-size:10.5px;line-height:1.3;color:var(--ink-muted);text-decoration:none;display:flex;align-items:center;justify-content:space-between;}}.world-menu-playground:hover,.world-menu-playground:focus-visible{{color:var(--ink);}}
  .sec-notes{{margin-top:0.95em;font-family:var(--mono);font-size:11px;line-height:1.5;letter-spacing:0.01em;color:var(--ink-muted);}}.sec-notes a{{text-underline-offset:0.22em;}}
  @media(max-width:600px){{body{{font-size:clamp(15.5px,4.1vw,17px);line-height:1.64;}}.wrap{{margin:auto;padding:clamp(44px,6.5svh,72px) 22px 18px;}}h1{{font-size:clamp(1.95rem,8.6vw,2.4rem);}}.sec-title{{font-size:clamp(1.5rem,6.4vw,1.85rem);}}.meta{{margin-bottom:1.35em;font-size:0.85em;}}p{{margin-top:0.96em;}}.whisper{{display:none;}}.whisper.visible,.whisper.force-show{{display:block;}}.ride-hint,.landmark-cue,.world-pill-prefix{{display:none;}}.ride-controls{{margin-left:-6px;}}.sec-btn{{padding:2px 5px;}}.entry-link,.entry-static{{padding:0.54em 0;gap:10px;}}.entry-desc{{font-size:0.84em;}}.sec-notes{{font-size:10.5px;margin-top:0.75em;}}.horizon-bar{{padding:0 22px;display:flex;align-items:center;justify-content:space-between;gap:6px;}}.horizon-pills{{margin-right:-6px;gap:1px;}}.world-pill,.season-pill{{padding:4px 6px;font-size:10px;letter-spacing:0.03em;}}.horizon svg{{height:clamp(148px,23svh,198px);}}}}
  @media(max-width:600px) and (max-height:700px){{body{{font-size:15px;line-height:1.56;}}.wrap{{padding:38px 22px 12px;}}.meta{{margin-bottom:1.05em;}}p{{margin-top:0.8em;}}.sec-title{{margin-bottom:0.55em;}}.sec-lead{{margin-bottom:0.9em;}}.entry-link,.entry-static{{padding:0.44em 0;}}.horizon svg{{height:136px;}}}}
</style>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<div class="top-controls">
  <a class="worlds-link" id="worlds-link" href="worlds.html" aria-label="Infinite horizons playground" title="Infinite horizons playground (W)"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 18 6-9 5 6 3-4 4 7H3Z"/><circle cx="17" cy="6" r="2"/></svg><span>worlds</span></a>
  <button class="keys-toggle" id="keys-toggle" type="button" aria-label="Keyboard shortcuts" aria-pressed="false" title="Keyboard shortcuts (?)">?</button>
  <button class="sound-toggle" id="sound-toggle" type="button" aria-label="Toggle ambient sound" aria-pressed="false" title="Toggle biome soundscape (M)"><svg class="icon-sound-off" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="22" y1="9" x2="16" y2="15"/><line x1="16" y1="9" x2="22" y2="15"/></svg><svg class="icon-sound-on" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.8 5.8a9 9 0 0 1 0 12.4"/></svg></button>
  <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Toggle color theme" title="Switch light / dark mode (D)"><svg class="icon-moon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg><svg class="icon-sun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4m11.4-11.4 1.4-1.4"/></svg></button>
</div>
<div class="keys-whisper" id="keys-whisper" aria-live="polite"></div>
<main class="wrap" id="main"><div class="sections" id="sections">
  <section class="section active h-card" data-section="0" aria-label="Intro">
    <h1>Hey, I'm <span class="p-name">Ankit</span>.</h1>
    <div class="meta" aria-label="Location: New Delhi, India">
      <svg class="meta-icon" width="16" height="14" viewBox="0 0 20 18" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 16h16M4 16V5h12v11M3 5h14M6 3h8v2H6z"/><path d="M8 16v-5a2 2 0 0 1 4 0v5"/></svg>
      <span class="p-locality">New Delhi</span>
      <button class="coords-btn" id="coords-btn" type="button" title="Toggle local time in New Delhi" aria-label="New Delhi coordinates — click to show local IST time"><span class="coords-stack"><span>28.6139° N</span><span>77.2090° E</span></span><span class="ist-time" id="ist-time"></span></button>
      <span class="p-country-name">India</span><span class="country-badge">IN</span>
    </div>
    <p>Backend and AI infrastructure engineer studying IT at MAIT. Active on <span class="ilink"><svg class="ilink-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3.6 9h16.8M3.6 15h16.8M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg><a class="u-url" href="https://github.com/itsgintoki" target="_blank" rel="me noopener">GitHub</a></span> and <a class="u-url" href="https://www.linkedin.com/in/ank1202/" target="_blank" rel="me noopener">LinkedIn</a>; happy to share my <a href="resume.pdf?v=4" target="_blank" rel="noopener">resume</a> or talk over <span class="ilink"><svg class="ilink-ico accent" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/></svg><a class="u-email" href="mailto:sinhaankit12jan@gmail.com">email</a></span>.</p>
    <p>Designing <span class="ilink"><svg class="ilink-ico accent" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3 4 7v5c0 5 3.4 8.5 8 9.8 4.6-1.3 8-4.8 8-9.8V7l-8-4Z"/><path d="m9.5 12.2 1.8 1.8 3.5-3.8"/></svg><a href="work/relay.html" data-note="Relay — drop-in agent proxy with offloading, loop breakers, Docker sandbox &amp; replay">Relay</a></span>, a drop-in proxy and control plane for LLM and MCP agents. Previously built <a href="work/llm-gateway.html" data-note="LLM Gateway — failover proxy, budgets &amp; virtual keys across providers">LLM Gateway</a>, <a href="work/gatekeep.html" data-note="GateKeep — self-destructing secrets, rotating JWTs &amp; signed URLs">GateKeep</a>, and <a href="work/idleforge.html" data-note="IdleForge — idle economy with row locks &amp; outbox ledger">IdleForge</a>.</p>
    <p>Won the GenAI track at Code Kshetra 2.0 and ship upstream PRs to <span class="ilink"><svg class="ilink-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8.2 7.4 10.7 15.8M15.8 7.4 13.3 15.8M8.5 6h7"/></svg><a href="https://github.com/desplega-ai/agent-swarm/pull/2754" target="_blank" rel="noopener">Agent Swarm</a></span>, <a href="https://github.com/faker-js/faker/pull/4020" target="_blank" rel="noopener">faker.js</a>, and <a href="https://github.com/Agenta-AI/agenta/pull/6453" target="_blank" rel="noopener">Agenta</a>.</p>
    <div class="whisper" id="whisper" aria-live="polite"></div>
  </section>
  <section class="section" data-section="1" aria-label="Selected work" aria-hidden="true">
    <div class="sec-kicker">02 · selected work</div><h2 class="sec-title">Systems built to stay correct.</h2>
    <ul class="entry-list">
      <li class="entry-row"><a class="entry-link" href="work/relay.html"><span class="entry-main"><span class="entry-name">Relay</span><span class="entry-desc">drop-in agent proxy &amp; control plane</span></span><span class="entry-tag">design study</span></a></li>
      <li class="entry-row"><a class="entry-link" href="work/llm-gateway.html"><span class="entry-main"><span class="entry-name">LLM Gateway</span><span class="entry-desc">micro-USD budgets &amp; failover</span></span><span class="entry-tag">proxy</span></a></li>
      <li class="entry-row"><a class="entry-link" href="work/gatekeep.html"><span class="entry-main"><span class="entry-name">GateKeep</span><span class="entry-desc">expiring secrets &amp; signed URLs</span></span><span class="entry-tag">security</span></a></li>
      <li class="entry-row"><a class="entry-link" href="work/idleforge.html"><span class="entry-main"><span class="entry-name">IdleForge</span><span class="entry-desc">row-locked economy &amp; ledger</span></span><span class="entry-tag">backend</span></a></li>
    </ul>
    <p class="sec-notes">Notes — <a href="notes/reconcile-before-llm.html">Reconcile before the LLM</a> · <a href="notes/micro-usd-reservations.html">Micro-USD reservations</a> · <a href="notes/verify-before-consume.html">Verify before consume</a> · <a href="notes/cursor-outbox-leaderboards.html">Cursor outboxes</a> · <a href="rss.xml">RSS</a></p>
  </section>
  <section class="section" data-section="2" aria-label="Open source" aria-hidden="true">
    <div class="sec-kicker">03 · open source</div><h2 class="sec-title">Shipping in public.</h2><div class="oss-pulse" id="oss-pulse" aria-hidden="true"></div>
    <ul class="entry-list">
      <li class="entry-row"><div class="entry-static"><span class="entry-main"><span class="entry-name">Code Kshetra 2.0</span><span class="entry-desc">1st place, GenAI track</span></span><span class="entry-tag">winner</span></div></li>
      <li class="entry-row"><a class="entry-link" href="https://github.com/desplega-ai/agent-swarm/pull/2754" target="_blank" rel="noopener"><span class="entry-main"><span class="entry-name">Agent Swarm</span><span class="entry-desc">upstream contribution</span></span><span class="entry-tag">PR #2754</span></a></li>
      <li class="entry-row"><a class="entry-link" href="https://github.com/faker-js/faker/pull/4020" target="_blank" rel="noopener"><span class="entry-main"><span class="entry-name">faker.js</span><span class="entry-desc">upstream contribution</span></span><span class="entry-tag">PR #4020</span></a></li>
      <li class="entry-row"><a class="entry-link" href="https://github.com/Agenta-AI/agenta/pull/6453" target="_blank" rel="noopener"><span class="entry-main"><span class="entry-name">Agenta</span><span class="entry-desc">upstream contribution</span></span><span class="entry-tag">PR #6453</span></a></li>
    </ul>
  </section>
  <section class="section" data-section="3" aria-label="Elsewhere" aria-hidden="true">
    <div class="sec-kicker">04 · elsewhere</div><h2 class="sec-title">New Delhi, India.</h2>
    <p class="sec-lead">Studying IT at MAIT. Building reliable backend services, financial state machines, and AI tooling.</p>
    <ul class="entry-list">
      <li class="entry-row"><a class="entry-link" href="https://github.com/itsgintoki" target="_blank" rel="me noopener"><span class="entry-main"><span class="entry-name">GitHub</span></span><span class="entry-tag">@itsgintoki</span></a></li>
      <li class="entry-row"><a class="entry-link" href="https://www.linkedin.com/in/ank1202/" target="_blank" rel="me noopener"><span class="entry-main"><span class="entry-name">LinkedIn</span></span><span class="entry-tag">in/ank1202</span></a></li>
      <li class="entry-row"><a class="entry-link" href="resume.pdf?v=4" target="_blank" rel="noopener"><span class="entry-main"><span class="entry-name">Resume</span></span><span class="entry-tag">PDF</span></a></li>
      <li class="entry-row entry-email"><a class="entry-link" href="mailto:sinhaankit12jan@gmail.com"><span class="entry-main"><span class="entry-name">Email</span></span><span class="entry-tag">sinhaankit12jan@gmail.com</span></a><button class="copy-btn" id="copy-email" type="button" aria-label="Copy email address" title="Copy email address">copy</button></li>
    </ul>
    <p class="sec-notes"><a href="now.html">Now &amp; stack</a> &middot; <a href="worlds.html" id="elsewhere-worlds-link">Infinite horizons playground &rarr;</a></p>
  </section>
</div></main>
<figure class="horizon" id="horizon">
  <div class="horizon-bar">
    <div class="ride-controls"><button class="ride-btn" id="ride-prev" type="button" aria-label="Ride backward" title="Hold to ride backward (←)">‹</button><button class="ride-btn" id="ride-next" type="button" aria-label="Ride forward" title="Hold to ride forward (→)">›</button><span class="ride-hint" id="ride-hint">ride to explore</span><span class="landmark-cue" id="landmark-cue" aria-hidden="true"></span></div>
    <nav class="section-nav" id="section-nav" aria-label="Sections"><button class="sec-btn is-active" type="button" data-stop="0" aria-current="page" title="Intro (1)">01</button><button class="sec-btn" type="button" data-stop="1" title="Selected work (2)">02</button><button class="sec-btn" type="button" data-stop="2" title="Open source (3)">03</button><button class="sec-btn" type="button" data-stop="3" title="Elsewhere (4)">04</button></nav>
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
      <span class="pills-sep" aria-hidden="true">&middot;</span><button class="season-pill" id="season-pill" type="button" title="Cycle weather / atmosphere (S)">spring</button>
    </div>
  </div>
{svg_markup}
</figure>
<script>
(function(){{
  var H=window.SiteHorizon,T=window.SITE_THEMES,WORLD_IDS={world_ids_js},WORLD_WEATHERS={world_weathers_js},WORLD_LABELS={world_labels_js},SEGMENTS={segments_js};
  var rootEl=document.documentElement,$=function(id){{return document.getElementById(id);}};
  var curW=(rootEl.getAttribute("data-world")||"delhi").toLowerCase();if(WORLD_IDS.indexOf(curW)<0)curW="delhi";
  var wIdx=Math.max(0,(WORLD_WEATHERS[curW]||WORLD_WEATHERS.delhi).indexOf((rootEl.getAttribute("data-season")||"").toLowerCase()));
  var btn=$("theme-toggle"),reducedMotion=window.matchMedia&&window.matchMedia("(prefers-reduced-motion:reduce)").matches;
  function effTheme(){{var a=rootEl.getAttribute("data-theme");return(a==="light"||a==="dark")?a:(window.matchMedia&&window.matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light");}}
  function curWeather(){{var l=WORLD_WEATHERS[curW]||WORLD_WEATHERS.delhi;return l[wIdx]||l[0];}}
  function syncChrome(){{
    var mode=effTheme(),sn=curWeather(),row=((T[curW]||T.delhi)[sn]||T.delhi.spring)[mode];H.applyPalette(T,curW,sn,mode);
    var fav=$("site-favicon"),hex=(row&&row[6])||"#c84b31",pap=(row&&row[0])||"#ffffff";
    if(fav)fav.setAttribute("href","data:image/svg+xml,"+encodeURIComponent("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='10' fill='"+hex+"'/><text x='32' y='42' text-anchor='middle' font-family='Georgia,serif' font-size='26' fill='white'>A</text></svg>"));
    var metas=document.querySelectorAll('meta[name="theme-color"]');
    if(metas.length){{metas[0].setAttribute("content",pap);metas[0].removeAttribute("media");for(var i=1;i<metas.length;i++)metas[i].parentNode.removeChild(metas[i]);}}
    if(btn){{var dk=mode==="dark";btn.setAttribute("aria-pressed",dk?"true":"false");btn.title=dk?"Switch to light mode (D)":"Switch to dark mode (D)";}}
  }}
  var themeFastTimer=null;
  function toggleTheme(){{rootEl.classList.add("theme-fast");clearTimeout(themeFastTimer);themeFastTimer=setTimeout(function(){{rootEl.classList.remove("theme-fast");}},240);var nx=effTheme()==="dark"?"light":"dark";rootEl.setAttribute("data-theme",nx);try{{localStorage.setItem("theme",nx);}}catch(e){{}}syncChrome();}}
  syncChrome();if(btn)btn.addEventListener("click",toggleTheme);
  if(window.matchMedia&&window.matchMedia("(prefers-color-scheme:dark)").addEventListener)window.matchMedia("(prefers-color-scheme:dark)").addEventListener("change",syncChrome);

  var coordsBtn=$("coords-btn"),istTime=$("ist-time"),whisper=$("whisper");
  if(coordsBtn)coordsBtn.addEventListener("click",function(){{try{{istTime.textContent=new Intl.DateTimeFormat("en-GB",{{timeZone:"Asia/Kolkata",hour:"2-digit",minute:"2-digit",hour12:false}}).format(new Date())+" IST";}}catch(e){{istTime.textContent="IST +05:30";}}coordsBtn.classList.toggle("show-time");}});
  document.querySelectorAll("a[data-note]").forEach(function(a){{var s=function(){{if(whisper){{whisper.textContent=a.getAttribute("data-note")||"";whisper.classList.add("visible");}}}},h=function(){{if(whisper)whisper.classList.remove("visible");}};a.addEventListener("mouseenter",s);a.addEventListener("mouseleave",h);a.addEventListener("focus",s);a.addEventListener("blur",h);}});
  var keysBtn=$("keys-toggle"),keysW=$("keys-whisper"),keysOpen=false,KEYS_TEXT="←/→ ride · Shift sprint · Space hop · [/] world · S weather · M sound · D theme · W playground · / jump · 1–4";
  function setKeysOpen(on){{keysOpen=!!on;if(keysBtn){{keysBtn.classList.toggle("is-on",keysOpen);keysBtn.setAttribute("aria-pressed",keysOpen?"true":"false");}}if(keysW){{if(keysOpen)keysW.textContent=KEYS_TEXT;keysW.classList.toggle("visible",keysOpen);}}}}
  if(keysBtn){{keysBtn.addEventListener("click",function(e){{e.stopPropagation();setKeysOpen(!keysOpen);}});document.addEventListener("click",function(e){{if(keysOpen&&!keysBtn.contains(e.target)&&(!keysW||!keysW.contains(e.target)))setKeysOpen(false);}});}}

  var oss=$("oss-pulse");
  if(oss&&window.fetch)fetch("activity.json").then(function(r){{return r.ok?r.json():null;}}).then(function(d){{
    if(!d||!d.totalContributions)return;
    var repos=(d.contributedTo?d.contributedTo.length:0)+(d.otherRepositories||0),days=Array.isArray(d.contributions)?d.contributions.slice(-98):[],wks=[];
    for(var i=0;i<days.length;i+=7){{var sm=0;for(var j=0;j<7&&i+j<days.length;j++)sm+=Number(days[i+j].count||0);wks.push(sm);}}
    var mx=Math.max.apply(null,wks.concat([1])),bars=wks.map(function(w,ix){{var h=w>0?Math.max(2.5,Math.round(w/mx*12)):1.5;return '<rect class="'+(w>=mx*0.65&&w>0?"oss-bar hot":"oss-bar")+'" x="'+(ix*6)+'" y="'+(13-h).toFixed(1)+'" width="4" height="'+h.toFixed(1)+'" rx="1" fill-opacity="'+(w>0?(0.35+w/mx*0.55).toFixed(2):"0.14")+'"/>';}}).join("");
    oss.innerHTML=(bars?'<svg width="'+(wks.length*6-2)+'" height="14" viewBox="0 0 '+(wks.length*6-2)+' 14" aria-hidden="true">'+bars+'</svg>':"")+'<span>'+d.totalContributions+' contributions · '+repos+' repos · 1 yr</span>';
    oss.classList.add("ready");
  }}).catch(function(){{}});

  var worldPicker=$("world-picker"),worldPill=$("world-pill"),worldPillName=$("world-pill-name"),worldMenu=$("world-menu"),worldOpts=document.querySelectorAll("[data-home-world]"),seasonPill=$("season-pill"),worldMenuOpen=false,seasonPinned=false;
  function setWorldMenuOpen(on){{worldMenuOpen=!!on;if(worldMenu)worldMenu.classList.toggle("is-open",worldMenuOpen);if(worldPill)worldPill.setAttribute("aria-expanded",worldMenuOpen?"true":"false");}}
  if(worldPill)worldPill.addEventListener("click",function(e){{e.stopPropagation();setWorldMenuOpen(!worldMenuOpen);}});
  document.addEventListener("click",function(e){{if(worldMenuOpen&&worldPicker&&!worldPicker.contains(e.target))setWorldMenuOpen(false);}});
  function syncWorldUi(){{
    if(worldPillName)worldPillName.textContent=curW;if(worldPill)worldPill.setAttribute("aria-label","Active horizon: "+(WORLD_LABELS[curW]||curW)+". Switch world");
    worldOpts.forEach(function(o){{var on=o.getAttribute("data-home-world")===curW;o.classList.toggle("is-active",on);o.setAttribute("aria-checked",on?"true":"false");}});
    ["worlds-link","elsewhere-worlds-link","world-menu-playground"].forEach(function(id){{var el=$(id);if(el)el.setAttribute("href","worlds.html#"+curW);}});
  }}
  function setSeason(idx,manual){{
    var list=WORLD_WEATHERS[curW]||WORLD_WEATHERS.delhi;wIdx=H.wrapMod(idx,list.length);var name=list[wIdx];rootEl.setAttribute("data-season",name);
    if(seasonPill){{seasonPill.textContent=name;seasonPill.setAttribute("aria-label","Weather or atmosphere: "+name+". Click to cycle");}}
    if(manual){{seasonPinned=true;try{{localStorage.setItem("season_"+curW,name);localStorage.setItem("season_pinned_"+curW,"1");if(curW==="delhi"){{localStorage.setItem("season",name);localStorage.setItem("season_pinned","1");}}}}catch(e){{}}}}
    syncChrome();if(window.SiteSound)window.SiteSound.setSeason(name);
  }}
  if(seasonPill)seasonPill.addEventListener("click",function(e){{e.stopPropagation();setSeason(wIdx+1,true);}});

  var sections=Array.prototype.slice.call(document.querySelectorAll(".section")),secButtons=Array.prototype.slice.call(document.querySelectorAll(".sec-btn")),sectionNav=$("section-nav");
  var SECTION_HASHES=["","#work","#oss","#elsewhere"],STOP_STEP=720,STOP_CYCLE=STOP_STEP*sections.length,activeSecIdx=0;
  function hashToStop(h){{var k=(h||"").toLowerCase();for(var i=1;i<SECTION_HASHES.length;i++)if(SECTION_HASHES[i]===k)return i;return 0;}}
  function syncUrlHash(idx){{if(!history||!history.replaceState)return;var th=SECTION_HASHES[idx]||"";if((location.hash||"")===th)return;try{{history.replaceState(null,"",th||location.pathname+location.search);}}catch(e){{}}}}
  function syncSection(idx,dir,skipHash){{
    if(idx===activeSecIdx){{if(!skipHash)syncUrlHash(idx);return;}}
    var md=dir||(idx>activeSecIdx?1:-1),pr=sections[activeSecIdx],nx=sections[idx];
    if(pr){{pr.style.setProperty("--sec-dir",String(-md));pr.classList.remove("active");pr.setAttribute("aria-hidden","true");}}
    if(nx){{nx.style.setProperty("--sec-dir",String(md));if(!reducedMotion)void nx.offsetWidth;nx.classList.add("active");nx.removeAttribute("aria-hidden");}}
    activeSecIdx=idx;secButtons.forEach(function(b,bi){{var on=bi===idx;b.classList.toggle("is-active",on);if(on)b.setAttribute("aria-current","page");else b.removeAttribute("aria-current");}});
    if(!skipHash)syncUrlHash(idx);
  }}

  var horizon=$("horizon"),ridePrev=$("ride-prev"),rideNext=$("ride-next"),rideHint=$("ride-hint"),landmarkCue=$("landmark-cue"),svg=$("horizon-svg"),biomeDefs=$("biome-defs"),biomeSky=$("biome-sky"),bgParallax=$("bg-parallax"),terrainFill=$("terrain-fill"),terrainLine=$("terrain-line"),fxLayer=$("fx-layer"),skyTrack=$("sky-track"),worldTrack=$("world-track"),waterTrack=$("water-track"),kite=$("kite"),ripples=$("ripples"),runner=$("runner"),runnerTilt=$("runner-tilt"),vehicleBody=$("vehicle-body");
  var DELHI_V_HTML=vehicleBody?vehicleBody.innerHTML:"",vEls={{wheelBack:$("wheel-back"),wheelFront:$("wheel-front"),legBack:$("leg-back"),legFront:$("leg-front"),propEl:null}};
  var drawTerrain=H.createTerrainDrawer(terrainLine,terrainFill),chunkTrack=H.createChunkTrack(worldTrack),delhiChunker=H.createDelhiChunker(SEGMENTS),packCache=new Map(),defsTplCache=new Map();
  var activePack=null,packChunker=null,particles=[],worldLoadSeq=0,TILE_W=2880,BG_W=1440,BASE_X=556;
  var DELHI_BOATS=[165,508,972,1580,2010,2490],LANDMARK_FACTS={{qutub:{{tag:"qutub minar · 1199",note:"Qutub Minar (1199) — fluted red sandstone & marble minaret, Mehrauli."}},india_gate:{{tag:"india gate · 1931",note:"India Gate (1931) — 42m sandstone memorial arch on Kartavya Path."}},safdarjung:{{tag:"safdarjung · 1754",note:"Safdarjung's Tomb (1754) — last monumental Mughal garden tomb in Delhi."}},lotus:{{tag:"lotus temple · 1986",note:"Lotus Temple (1986) — 27 marble-clad petals along Kalkaji."}},humayun:{{tag:"humayun's tomb · 1570",note:"Humayun's Tomb (1570) — red sandstone charbagh precursor to the Taj."}},red_fort:{{tag:"red fort · 1648",note:"Red Fort (1648) — Lahori Gate & sandstone walls of Shahjahanabad."}},jama_masjid:{{tag:"jama masjid · 1656",note:"Jama Masjid (1656) — triple marble domes & striped minarets, Old Delhi."}},jantar_mantar:{{tag:"jantar mantar · 1724",note:"Jantar Mantar (1724) — Samrat Yantra masonry sundial observatory."}},signature_bridge:{{tag:"sig. bridge · 2018",note:"Signature Bridge (2018) — asymmetric steel pylon spanning the Yamuna."}},purana_qila:{{tag:"purana qila · 1538",note:"Purana Qila (1538) — Sher Mandal observatory & sixteenth-century ramparts."}},baoli:{{tag:"baoli · 14th c.",note:"Agrasen ki Baoli (14th c.) — 108 descending stone steps off Hailey Road."}},rashtrapati:{{tag:"raisina hill · 1929",note:"Raisina Hill (1929) — sandstone colonnades & copper dome at Central Vista."}},hauz_khas:{{tag:"hauz khas · 1354",note:"Hauz Khas (1354) — riverside madrasa arches & Firoz Shah's dome."}},connaught:{{tag:"connaught pl. · 1933",note:"Connaught Place (1933) — concentric Georgian colonnade around Central Park."}}}};
  var st={{worldX:0,waterX:0,skyX:0,bgX:0,wheelAngle:0,crankAngle:0.7,jumpOffset:0,jumpVel:0,jumpBuffer:0,runnerLean:0,vel:0,dragging:false,autoActive:false,inputDir:0,shiftDown:false}};
  var autoTargetX=0,totalDist=0,pedalTick=0,rainCooldown=0,leanPending=false,lastTime=null,rafId=null,kiteTimer=null,hoverCue="",rideCue="",clickCue="",clickTimer=null,whisperTimer=null,leftDown=false,rightDown=false,btnDir=0;

  var baseY=function(){{return curW==="delhi"?220:222;}},cruise=function(){{return activePack&&activePack.cruise?activePack.cruise:325;}},grav=function(){{return activePack&&activePack.gravity?activePack.gravity:760;}},jVel=function(){{return activePack&&activePack.jumpVel?activePack.jumpVel:-185;}};
  function syncCue(){{if(!landmarkCue)return;var t=clickCue||hoverCue||rideCue;if(t){{if(rideHint&&!rideHint.classList.contains("faded"))rideHint.classList.add("faded");if(landmarkCue.textContent!==t)landmarkCue.textContent=t;landmarkCue.classList.add("visible");}}else landmarkCue.classList.remove("visible");}}
  function flashClick(tag,note){{clearTimeout(clickTimer);clickCue=tag||"";syncCue();clickTimer=setTimeout(function(){{clickCue="";syncCue();}},2600);if(whisper&&note&&activeSecIdx===0){{clearTimeout(whisperTimer);whisper.textContent=note;whisper.classList.add("visible");whisperTimer=setTimeout(function(){{whisper.classList.remove("visible");}},3200);}}}}
  function activeChunker(){{return curW==="delhi"?delhiChunker:packChunker;}}
  function monAt(wx){{var ch=activeChunker()&&activeChunker().chunkAt(wx);if(!ch)return null;var meta=activePack&&activePack.segments?activePack.segments[ch.id]:SEGMENTS[ch.id];if(!meta||!meta.name)return null;var lx=wx-ch.x0;return(lx>=meta.a&&lx<=meta.b)?{{id:ch.id,meta:meta}}:null;}}
  function renderChunks(){{chunkTrack.render(activeChunker(),st.worldX-540,st.worldX+1980,activePack?"#wseg-":"#seg-");}}
  function syncRunnerPose(moving){{
    var bob=((!reducedMotion&&st.jumpOffset===0&&moving)?Math.min(1,Math.abs(st.vel)/80):0)*Math.sin(st.crankAngle*2)*0.45,gy=H.terrainY(activePack,BASE_X+st.worldX,baseY());
    if(runner)runner.setAttribute("transform","translate("+BASE_X+" "+(gy+st.jumpOffset+bob).toFixed(2)+")");
    var slope=H.terrainSlopeDeg(activePack,BASE_X+st.worldX,baseY());
    return st.jumpOffset<0?Math.max(-7,Math.min(6,st.jumpVel*0.028)):Math.max(-14,Math.min(14,slope+st.vel*(curW==="delhi"?0.014:0.010)));
  }}
  function writeRunnerTilt(){{if(runnerTilt)runnerTilt.setAttribute("transform",Math.abs(st.runnerLean)>0.15?"rotate("+st.runnerLean.toFixed(1)+" 0 -6)":"");}}
  function playHopSfx(){{if(!window.SiteSound)return;if(curW==="delhi")window.SiteSound.playBell();else if(window.SiteSound.playHop)window.SiteSound.playHop(curW);else window.SiteSound.playBell();}}

  function advanceWorld(dx){{
    if(!dx)return;st.worldX+=dx;var vType=activePack?activePack.vehicle:"delhi";
    st.waterX=H.wrapMod(st.waterX+dx*(curW==="delhi"?0.55:0.34),curW==="delhi"?TILE_W:BG_W);st.skyX=H.wrapMod(st.skyX+dx*0.18,TILE_W);st.bgX=H.wrapMod(st.bgX+dx*0.25,BG_W);
    st.wheelAngle=H.wrapMod(st.wheelAngle+(dx/(curW==="delhi"?9:6))*(180/Math.PI),360);st.crankAngle=H.wrapMod(st.crankAngle+dx*0.14,Math.PI*2);
    renderChunks();if(activePack)drawTerrain(activePack,st.worldX,baseY(),true);
    worldTrack.setAttribute("transform","translate("+(-st.worldX).toFixed(2)+" 0)");waterTrack.setAttribute("transform","translate("+(-st.waterX).toFixed(2)+" 0)");
    if(skyTrack&&curW==="delhi")skyTrack.setAttribute("transform","translate("+(-st.skyX).toFixed(2)+" 0)");if(bgParallax&&activePack)bgParallax.setAttribute("transform","translate("+(-st.bgX).toFixed(2)+" 0)");
    H.updateVehicleAnim(vEls,vType,st.wheelAngle,st.crankAngle);
    totalDist+=Math.abs(dx);if(vType!=="sub"){{pedalTick+=Math.abs(dx);if(pedalTick>=46){{pedalTick%=46;if(window.SiteSound)window.SiteSound.playSpokeTick();}}}}
    if(totalDist>75&&rideHint&&!rideHint.classList.contains("faded"))rideHint.classList.add("faded");
    var m=monAt(BASE_X+st.worldX),nextCue=m?m.meta.name:"";if(nextCue!==rideCue){{rideCue=nextCue;syncCue();}}
    var stopIdx=Math.floor(H.wrapMod(st.worldX+STOP_STEP*0.5,STOP_CYCLE)/STOP_STEP);
    if(stopIdx!==activeSecIdx){{syncSection(stopIdx,dx>=0?1:-1);if(!seasonPinned)setSeason(stopIdx,false);}}
  }}
  function clearLayers(){{chunkTrack.clear();biomeDefs.textContent="";bgParallax.textContent="";biomeSky.textContent="";fxLayer.textContent="";ripples.textContent="";particles=[];packChunker=null;}}
  function applyBiomePack(d){{
    if(!d)return;activePack=d;clearLayers();packChunker=H.createCycleChunker(d.cycle,d.segments);H.mountBiomeDefs(biomeDefs,d,defsTplCache);
    if(d.bgParallax){{bgParallax.innerHTML='<use href="#bg-tile"/><use href="#bg-tile" x="1440"/>';bgParallax.setAttribute("transform","translate(0 0)");}}
    waterTrack.innerHTML=d.boats?'<use href="#biome-water-tile"/><use href="#biome-water-tile" x="1440"/>':"";
    H.renderSkyEl(biomeSky,d.skyMode);vEls=H.renderVehicleEl(vehicleBody,d.vehicle);particles=H.initParticles(fxLayer,d.id);
    renderChunks();drawTerrain(d,st.worldX,baseY(),true);worldTrack.setAttribute("transform","translate("+(-st.worldX).toFixed(2)+" 0)");waterTrack.setAttribute("transform","translate(0 0)");
    st.runnerLean=H.terrainSlopeDeg(d,BASE_X+st.worldX,baseY());syncRunnerPose(false);writeRunnerTilt();
    var mCue=monAt(BASE_X+st.worldX);if(mCue){{rideCue=mCue.meta.name;syncCue();}}
  }}
  function setWorld(id,manual){{
    var nx=(id||"").toLowerCase();if(WORLD_IDS.indexOf(nx)<0)return;curW=nx;rootEl.setAttribute("data-world",nx);if(manual)try{{localStorage.setItem("world",nx);}}catch(e){{}}
    var ws=WORLD_WEATHERS[nx]||WORLD_WEATHERS.delhi,sW=null,sP=false;
    try{{sW=localStorage.getItem("season_"+nx)||(nx==="delhi"?localStorage.getItem("season"):null);sP=(localStorage.getItem("season_pinned_"+nx)||(nx==="delhi"?localStorage.getItem("season_pinned"):""))==="1";}}catch(e){{}}
    var si=sW?ws.indexOf(sW):-1;seasonPinned=si>=0&&sP;setSeason(si>=0?si:(activeSecIdx%ws.length),false);syncWorldUi();
    if(window.SiteSound){{window.SiteSound.setBiome(nx);window.SiteSound.setSeason(curWeather());}}
    Object.assign(st,{{vel:0,autoActive:false,jumpOffset:0,jumpVel:0,jumpBuffer:0,runnerLean:0,waterX:0,skyX:0,bgX:0,worldX:activeSecIdx*STOP_STEP}});
    if(skyTrack)skyTrack.setAttribute("transform","translate(0 0)");hoverCue="";rideCue="";clickCue="";syncCue();var seq=++worldLoadSeq;
    if(nx==="delhi"){{
      activePack=null;clearLayers();waterTrack.innerHTML='<use href="#water-tile"/><use href="#water-tile" x="2880"/>';waterTrack.setAttribute("transform","translate(0 0)");
      drawTerrain(null,0,220,true);vehicleBody.innerHTML=DELHI_V_HTML;vEls={{wheelBack:$("wheel-back"),wheelFront:$("wheel-front"),legBack:$("leg-back"),legFront:$("leg-front"),propEl:null}};
      renderChunks();worldTrack.setAttribute("transform","translate("+(-st.worldX).toFixed(2)+" 0)");syncRunnerPose(false);writeRunnerTilt();
      var dc=monAt(BASE_X+st.worldX);if(dc){{rideCue=dc.meta.name;syncCue();}}if(manual)flashClick(WORLD_LABELS[nx]||nx,"");return;
    }}
    if(manual)flashClick(WORLD_LABELS[nx]||nx,"");if(packCache.has(nx)){{applyBiomePack(packCache.get(nx));return;}}
    ((window.__initWorldId===nx&&window.__initWorldPromise)?window.__initWorldPromise:fetch("worlds/"+nx+".json").then(function(r){{return r.ok?r.json():null;}}).catch(function(){{return null;}})).then(function(d){{if(d)packCache.set(nx,d);if(seq===worldLoadSeq&&curW===nx&&d)applyBiomePack(d);}});
  }}
  worldOpts.forEach(function(o){{o.addEventListener("click",function(e){{e.stopPropagation();setWorldMenuOpen(false);setWorld(o.getAttribute("data-home-world"),true);}});}});
  window.SiteWorld={{getWorld:function(){{return curW;}},setWorld:function(id){{setWorld(id,true);}},nextWorld:function(){{setWorld(WORLD_IDS[(WORLD_IDS.indexOf(curW)+1)%WORLD_IDS.length],true);}},prevWorld:function(){{setWorld(WORLD_IDS[(WORLD_IDS.indexOf(curW)-1+WORLD_IDS.length)%WORLD_IDS.length],true);}},getWeather:curWeather,setWeather:function(n){{var i=(WORLD_WEATHERS[curW]||WORLD_WEATHERS.delhi).indexOf(n);if(i>=0)setSeason(i,true);}},nextWeather:function(){{setSeason(wIdx+1,true);}}}};

  var initStop=hashToStop(location.hash);
  if(initStop>0){{st.worldX=initStop*STOP_STEP;syncSection(initStop,1,true);var cw=WORLD_WEATHERS[curW]||WORLD_WEATHERS.delhi,sw=null,sp=false;try{{sw=localStorage.getItem("season_"+curW);sp=localStorage.getItem("season_pinned_"+curW)==="1";}}catch(e){{}}var si=sw?cw.indexOf(sw):-1;seasonPinned=sp&&si>=0;setSeason(seasonPinned?si:(initStop%cw.length),false);}}
  else setSeason(wIdx,false);
  syncWorldUi();
  if(curW==="delhi"){{renderChunks();worldTrack.setAttribute("transform","translate("+(-st.worldX).toFixed(2)+" 0)");syncRunnerPose(false);writeRunnerTilt();}}
  else{{waterTrack.innerHTML="";vEls=H.renderVehicleEl(vehicleBody,{{himalayas:"bike",coast:"bike",nyc:"bike",moon:"rover",tokyo:"shinkansen",thar:"buggy",mariana:"sub"}}[curW]||"bike");syncRunnerPose(false);writeRunnerTilt();var iseq=++worldLoadSeq;((window.__initWorldId===curW&&window.__initWorldPromise)?window.__initWorldPromise:fetch("worlds/"+curW+".json").then(function(r){{return r.ok?r.json():null;}}).catch(function(){{return null;}})).then(function(d){{if(d)packCache.set(curW,d);if(iseq===worldLoadSeq&&d&&curW===d.id)applyBiomePack(d);}});}}
  window.addEventListener("DOMContentLoaded",function(){{if(window.SiteSound){{window.SiteSound.setBiome(curW);window.SiteSound.setSeason(curWeather());}}}});

  function ensureLoop(){{if(rafId===null){{lastTime=null;rafId=requestAnimationFrame(tick);}}}}
  function goToStop(idx){{var rem=H.wrapMod(((idx%sections.length)+sections.length)%sections.length*STOP_STEP-st.worldX+STOP_CYCLE*0.5,STOP_CYCLE)-STOP_CYCLE*0.5;if(Math.abs(rem)<1||reducedMotion){{advanceWorld(rem);st.autoActive=false;st.vel=0;syncRunnerPose(false);writeRunnerTilt();return;}}autoTargetX=st.worldX+rem;st.autoActive=true;ensureLoop();}}
  window.addEventListener("hashchange",function(){{var s=hashToStop(location.hash);if(s!==activeSecIdx)goToStop(s);}});
  secButtons.forEach(function(b){{b.addEventListener("click",function(e){{e.stopPropagation();var i=parseInt(b.getAttribute("data-stop"),10);if(!isNaN(i))goToStop(i);}});}});
  function hop(){{H.tryHop(st,{{gravity:grav(),jumpVel:jVel(),isSub:!!(activePack&&activePack.vehicle==="sub"),pack:activePack,baseX:BASE_X,baseY:baseY(),coyotePx:2,bufferSec:0.18}},playHopSfx);ensureLoop();}}
  function tick(now){{
    rafId=null;var dt=lastTime===null?0.016:Math.min(0.05,Math.max(0.001,(now-lastTime)/1000));lastTime=now;
    var res=H.stepPhysics(st,dt,{{gravity:grav(),jumpVel:jVel(),drag:activePack&&activePack.drag?activePack.drag:4.2,cruise:cruise(),sprint:curW==="delhi"?480:Math.round(cruise()*1.48),autoTargetX:st.autoActive&&st.inputDir===0?autoTargetX:undefined,isSub:!!(activePack&&activePack.vehicle==="sub"),pack:activePack,baseX:BASE_X,baseY:baseY()}});
    if(res.dx)advanceWorld(res.dx);
    if(res.landed&&activePack){{H.spawnPuff(fxLayer,BASE_X,H.terrainY(activePack,BASE_X+st.worldX,baseY()));if(window.SiteSound&&window.SiteSound.playLand)window.SiteSound.playLand(res.impactVel,curW);}}
    if(res.reJumped)playHopSfx();
    var moving=st.dragging?dragCtrl.isMoved():Math.abs(st.vel)>4;rootEl.classList.toggle("is-cycling",!!(moving&&!reducedMotion));
    if(window.SiteSound)window.SiteSound.setSpeed(moving?Math.min(1,Math.abs(st.vel)/cruise()):0);
    H.stepParticles(particles,dt,st.vel,activePack?activePack.id:"");
    var wn=curWeather();if(moving&&!reducedMotion&&(wn==="monsoon"||wn==="rain")&&curW!=="moon"&&curW!=="thar"){{rainCooldown-=dt;if(rainCooldown<=0){{rainCooldown=0.45+Math.random()*0.55;H.spawnRippleEl(ripples,120+Math.random()*1200,249+Math.random()*22);}}}}
    var tLean=syncRunnerPose(moving);st.runnerLean+=(tLean-st.runnerLean)*Math.min(1,14*dt);if(Math.abs(st.runnerLean-tLean)<0.08)st.runnerLean=tLean;leanPending=Math.abs(st.runnerLean-tLean)>0.08;writeRunnerTilt();
    if(st.autoActive||st.inputDir!==0||st.vel!==0||st.dragging||st.jumpOffset<0||st.jumpVel!==0||leanPending)rafId=requestAnimationFrame(tick);else{{rootEl.classList.remove("is-cycling");if(window.SiteSound)window.SiteSound.setSpeed(0);}}
  }}

  function syncDir(){{var k=(rightDown?1:0)-(leftDown?1:0);st.inputDir=k!==0?k:btnDir;if(st.inputDir!==0){{st.autoActive=false;ensureLoop();}}}}
  H.bindHold(ridePrev,-1,{{onStart:function(d){{st.autoActive=false;btnDir=d;syncDir();}},onStop:function(d){{if(btnDir===d)btnDir=0;syncDir();}}}});
  H.bindHold(rideNext,1,{{onStart:function(d){{st.autoActive=false;btnDir=d;syncDir();}},onStop:function(d){{if(btnDir===d)btnDir=0;syncDir();}}}});

  var dragCtrl=null;
  if(horizon&&svg){{
    var inCtrl=function(t){{return(worldPicker&&worldPicker.contains(t))||(seasonPill&&seasonPill.contains(t))||(sectionNav&&sectionNav.contains(t))||(ridePrev&&ridePrev.contains(t))||(rideNext&&rideNext.contains(t));}};
    dragCtrl=H.bindPointerDrag(horizon,st,{{scale:1,maxVel:340,shouldIgnore:function(e){{return(e.button!==undefined&&e.button!==0&&e.pointerType==="mouse")||inCtrl(e.target);}},onDown:function(){{if(worldMenuOpen)setWorldMenuOpen(false);}},onDrag:function(dx){{advanceWorld(dx);rootEl.classList.toggle("is-cycling",!reducedMotion);}},ensureLoop:ensureLoop,onHover:function(e){{
      if(e.pointerType!=="mouse")return;var pt=H.svgCoords(svg,e),nh="";
      if(pt&&pt.sy>=242){{if(curW==="delhi"){{var wx=H.wrapMod(pt.sx+st.waterX,2880);nh=DELHI_BOATS.some(function(b){{return Math.abs(wx-b)<=22;}})?"yamuna sailboat":"yamuna river";}}else if(activePack)nh=activePack.waterLabel||"";}}
      else if(pt&&pt.sy>=66&&pt.sy<=240){{if(curW==="delhi")nh=(pt.sx>=100&&pt.sx<=165&&pt.sy<=132)?(effTheme()==="dark"?"moon":"sun")+" · weather":(pt.sx>=1250&&pt.sx<=1340&&pt.sy<=135)?"patang · tug":((monAt(pt.sx+st.worldX)||{{}}).meta||{{}}).name||"";else if(activePack)nh=(e.target&&e.target.id==="meteor-hit")?"perseid bolide · lunar sky":(pt.sx>=195&&pt.sx<=275&&pt.sy<=135)?(activePack.skyCue||"sky")+" · "+curWeather():((monAt(pt.sx+st.worldX)||{{}}).meta||{{}}).name||"";}}
      if(nh!==hoverCue){{hoverCue=nh;syncCue();}}
    }}}});
    svg.addEventListener("pointerleave",function(){{if(hoverCue){{hoverCue="";syncCue();}}}});
    horizon.addEventListener("click",function(e){{
      if(dragCtrl.consumeSuppress()||inCtrl(e.target))return;
      var pt=H.svgCoords(svg,e);if(!pt){{hop();return;}}
      if(pt.sy>=242){{
        if(curW==="moon"||curW==="thar"){{H.spawnPuff(fxLayer,pt.sx,Math.min(266,Math.max(246,pt.sy)));if(window.SiteSound&&window.SiteSound.playLand)window.SiteSound.playLand(120,curW);if(activePack)flashClick(activePack.waterLabel,activePack.waterFact);}}
        else{{var ry=Math.min(273,Math.max(248,pt.sy));H.spawnRippleEl(ripples,pt.sx,ry);if(window.SiteSound)window.SiteSound.playRipple();var bwx=H.wrapMod(pt.sx+st.waterX,2880);if(curW==="delhi"&&DELHI_BOATS.some(function(b){{return Math.abs(bwx-b)<=22;}})){{setTimeout(function(){{H.spawnRippleEl(ripples,pt.sx+6,Math.min(274,ry+2));}},180);flashClick("yamuna boat · okhla","Wooden skiff drifting along the Yamuna embankment.");}}else if(activePack)flashClick(activePack.waterLabel,activePack.waterFact);}}
      }}else if(curW==="delhi"&&pt.sx>=100&&pt.sx<=165&&pt.sy>=68&&pt.sy<=132)setSeason(wIdx+1,true);
      else if(curW==="delhi"&&pt.sx>=1250&&pt.sx<=1340&&pt.sy<=135&&kite){{kite.classList.remove("tug");void kite.offsetWidth;kite.classList.add("tug");if(window.SiteSound)window.SiteSound.playKiteFlutter();clearTimeout(kiteTimer);kiteTimer=setTimeout(function(){{kite.classList.remove("tug");}},360);}}
      else if(curW!=="delhi"&&e.target&&e.target.id==="meteor-hit"){{flashClick("perseid bolide · lunar sky","Micrometeorite streak flashing unfiltered through lunar vacuum.");if(window.SiteSound&&window.SiteSound.playMilestone)window.SiteSound.playMilestone("moon");}}
      else if(curW!=="delhi"&&pt.sx>=195&&pt.sx<=275&&pt.sy>=68&&pt.sy<=135){{setSeason(wIdx+1,true);if(activePack)flashClick((activePack.skyCue||"sky")+" · "+curWeather(),"");}}
      else{{var mon=Math.abs(pt.sx-BASE_X)>26?monAt(pt.sx+st.worldX):null;if(mon){{if(window.SiteSound)window.SiteSound.playSpokeTick();if(curW==="delhi"&&LANDMARK_FACTS[mon.id])flashClick(LANDMARK_FACTS[mon.id].tag,LANDMARK_FACTS[mon.id].note);else if(mon.meta)flashClick(mon.meta.name,mon.meta.fact||"");}}else hop();}}
    }});
  }}

  var cpBtn=$("copy-email"),cpTimer=null;
  if(cpBtn)cpBtn.addEventListener("click",function(e){{e.stopPropagation();var addr="sinhaankit12jan@gmail.com",done=function(){{clearTimeout(cpTimer);cpBtn.textContent="copied";cpBtn.classList.add("is-copied");cpTimer=setTimeout(function(){{cpBtn.textContent="copy";cpBtn.classList.remove("is-copied");}},1800);}};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(addr).then(done).catch(function(){{}});else{{var ta=document.createElement("textarea");ta.value=addr;ta.style.cssText="position:fixed;opacity:0";document.body.appendChild(ta);ta.select();try{{if(document.execCommand("copy"))done();}}catch(_){{}}document.body.removeChild(ta);}}}});
  var sb=$("sections"),sx0=0,sy0=0,st0=0,swp=false;
  if(sb){{sb.addEventListener("touchstart",function(e){{if(e.touches.length===1){{swp=true;sx0=e.touches[0].clientX;sy0=e.touches[0].clientY;st0=performance.now();}}}},{{passive:true}});sb.addEventListener("touchend",function(e){{if(!swp||!e.changedTouches.length)return;swp=false;var t=e.changedTouches[0],dx=t.clientX-sx0;if(Math.abs(dx)>48&&Math.abs(dx)>Math.abs(t.clientY-sy0)*1.5&&performance.now()-st0<650)goToStop(dx<0?activeSecIdx+1:activeSecIdx-1);}},{{passive:true}});}}
  window.addEventListener("wheel",function(e){{if(e.ctrlKey)return;var inH=horizon&&horizon.contains(e.target),noS=document.documentElement.scrollHeight<=window.innerHeight+2,hD=Math.abs(e.deltaX)>Math.abs(e.deltaY);if(!inH&&!noS&&!hD)return;var d=Math.abs(e.deltaX)>=Math.abs(e.deltaY)?e.deltaX:e.deltaY;if(!d)return;e.preventDefault();st.autoActive=false;st.vel=Math.max(-290,Math.min(290,st.vel+Math.max(-55,Math.min(55,(e.deltaMode===1?d*16:d)*0.32))));ensureLoop();}},{{passive:false}});
  document.addEventListener("click",function(e){{if(e.detail>0&&e.target&&e.target.closest){{var el=e.target.closest("button,a[href]");if(el)el.blur();}}}},true);
  document.addEventListener("keydown",function(e){{
    if(e.metaKey||e.ctrlKey||e.altKey||document.querySelector(".cmd-backdrop.is-open"))return;
    if(e.target&&(e.target.tagName==="INPUT"||e.target.tagName==="TEXTAREA"||e.target.tagName==="SELECT"||e.target.isContentEditable))return;
    st.shiftDown=!!e.shiftKey;
    if(e.key==="ArrowRight"){{e.preventDefault();rightDown=true;syncDir();}}else if(e.key==="ArrowLeft"){{e.preventDefault();leftDown=true;syncDir();}}
    else if(e.code==="Space"||e.key===" "){{if(!(e.target&&e.target.closest&&e.target.closest("button,a[href],[role='button']"))){{e.preventDefault();if(!e.repeat)hop();}}}}
    else if(e.key==="d"||e.key==="D")toggleTheme();else if(e.key==="s"||e.key==="S")setSeason(wIdx+1,true);
    else if(e.key==="[")window.SiteWorld.prevWorld();else if(e.key==="]")window.SiteWorld.nextWorld();
    else if(e.key==="w"||e.key==="W")location.href="worlds.html#"+curW;else if(e.key==="?")setKeysOpen(!keysOpen);
    else if(e.key==="Escape"){{if(worldMenuOpen)setWorldMenuOpen(false);if(keysOpen)setKeysOpen(false);}}
    else if(e.key>="1"&&e.key<="4")goToStop(parseInt(e.key,10)-1);
  }});
  document.addEventListener("keyup",function(e){{st.shiftDown=!!e.shiftKey;if(e.key==="ArrowRight"){{rightDown=false;syncDir();}}else if(e.key==="ArrowLeft"){{leftDown=false;syncDir();}}}});
  window.addEventListener("blur",function(){{leftDown=false;rightDown=false;st.shiftDown=false;btnDir=0;if(ridePrev)ridePrev.classList.remove("active");if(rideNext)rideNext.classList.remove("active");syncDir();}});
}})();
</script></body></html>'''

def main():
    html_doc, out = render_html(), ROOT / "index.html"
    if "--check" in sys.argv[1:]:
        if (out.read_text(encoding="utf-8") if out.exists() else None) != html_doc: raise SystemExit(f"Drift detected: {out} is out of date. Run python3 scripts/build_index.py")
        print("OK", out, len(html_doc), "bytes")
    else: out.write_text(html_doc, encoding="utf-8"); print("Wrote", out, len(html_doc), "bytes")

if __name__ == "__main__":
    main()
