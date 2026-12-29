# -*- coding: utf-8 -*-
"""
卜 · 3D 卜卦台 —— 屏幕画面模拟器
与 Divination.ino 同构：LCG 起卦算法 / 轻量 3D 面片引擎 / 五种器物动画 /
六爻卦象 / 16x16 中文字模 / 分棱镜水平镜像补偿，输出 240x240 真实画面。
"""
import math
import os
import re
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)
W = H = 240
STAGE_CX, STAGE_CY = 120, 106
CAST_MS = 2200
PI = 3.14159265

METHODS = ["掷杯筊", "六爻金钱卦", "梅花易数", "蓍草大衍筮法", "答案之书"]
METHODS_EN = ["JIAO", "COINS", "MEIHUA", "YARROW", "BOOK"]
JIAO_CN = ["阴筊 否", "圣筊 允", "笑筊 再问"]
ANS_SHORT = ["可以", "再等等", "别急", "换方向", "顺自然", "不宜动", "放手做", "再问一次",
             "静观", "把握", "需助力", "先停止", "会好转", "别比较", "说实话", "值得",
             "不值得", "等回音", "小心", "大胆些", "先休息", "重来", "守住", "向前"]
N_ANS = 24

# ---------------- 颜色（与 config.h 一致） ----------------
def rgb565(r, g, b):
    return (r << 11) | (g << 5) | b
C_BLACK = 0
C_CYAN = rgb565(6, 40, 50)
C_BRIGHT = rgb565(14, 56, 62)
C_WHITE = rgb565(31, 63, 31)
C_AMBER = rgb565(31, 40, 8)
C_GOLD = rgb565(30, 44, 14)
C_GOLD_D = rgb565(17, 27, 7)
C_COPPER = rgb565(12, 30, 17)
C_WOOD = rgb565(24, 12, 4)
C_WOOD_L = rgb565(30, 22, 8)
C_PAPER = rgb565(44, 42, 33)
C_PAPER_D = rgb565(28, 26, 20)
C_COVER = rgb565(14, 9, 5)
C_STRAW = rgb565(25, 34, 12)
C_STRAW_D = rgb565(14, 20, 7)
C_DIM = rgb565(3, 14, 20)


def unpack(c):
    return ((c >> 11) & 31, (c >> 5) & 63, c & 31)


def rgb565_to_888(c):
    r, g, b = unpack(c)
    return (r * 255 // 31, g * 255 // 63, b * 255 // 31)


# ---------------- 字模 ----------------
def load_fonts():
    s = open(os.path.join(ROOT, "Divination", "font_cn.h"), encoding="utf-8").read()
    cn_chars = re.search(r'CN_CHARS\[\] = "([^"]+)"', s).group(1)
    body = re.search(r'CN_BITS\[\d+\]\[16\] = \{(.*?)\};', s, re.S).group(1)
    cn_bits = [[int(v, 16) for v in row.split(",") if v.strip().startswith("0x")]
               for row in re.findall(r'\{([^}]*)\}', body)]
    a = open(os.path.join(ROOT, "Divination", "font_ascii.h"), encoding="utf-8").read()
    ascii_chars = re.search(r'ASCII_CHARS\[\] = "([^"]+)"', a).group(1)
    abody = re.search(r'ASCII_BITS\[\d+\]\[7\] = \{(.*?)\};', a, re.S).group(1)
    ascii_bits = [[int(v, 16) for v in row.split(",") if v.strip().startswith("0x")]
                  for row in re.findall(r'\{([^}]*)\}', abody)]
    h = open(os.path.join(ROOT, "Divination", "hexagrams.h"), encoding="utf-8").read()
    names = re.findall(r'"([^"]+)"', re.search(r'HEX_NAMES\[64\] = \{(.*?)\};', h, re.S).group(1))
    duan = re.findall(r'"([^"]+)"', re.search(r'HEX_DUAN\[64\] = \{(.*?)\};', h, re.S).group(1))
    tri = [int(v, 0) for v in re.search(r'TRI_CODE8\[8\] = \{(.*?)\};', h, re.S).group(1).split(",") if v.strip()]
    bycode = [int(v, 0) for v in re.search(r'HEX_BY_CODE\[64\] = \{(.*?)\};', h, re.S).group(1).split(",") if v.strip()]
    return cn_chars, cn_bits, ascii_chars, ascii_bits, names, duan, tri, bycode

CN_CHARS, CN_BITS, ASCII_CHARS, ASCII_BITS, HEX_NAMES, HEX_DUAN, TRI_CODE8, HEX_BY_CODE = load_fonts()
assert len(CN_BITS) == len(CN_CHARS) and len(HEX_NAMES) == 64 and len(HEX_DUAN) == 64


# ---------------- 帧缓冲 ----------------
class FB:
    def __init__(self):
        self.b = [0] * (W * H)

    def px(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.b[y * W + x] = c

    def hl(self, x0, x1, y, c):
        if y < 0 or y >= H: return
        for x in range(max(0, x0), min(W - 1, x1) + 1):
            self.b[y * W + x] = c

    def fillrect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0); x1 = min(W - 1, x1); y1 = min(H - 1, y1)
        for y in range(y0, y1 + 1): self.hl(x0, x1, y, c)

    def text5(self, x, y, s, c, sc=1):
        for ch in s:
            g = ASCII_CHARS.find(ch)
            if g >= 0:
                for r in range(7):
                    for col in range(5):
                        if ASCII_BITS[g][r] & (1 << (4 - col)):
                            for sy in range(sc):
                                for sx in range(sc):
                                    self.px(x + col * sc + sx, y + r * sc + sy, c)
            x += 6 * sc
        return x

    def cn_text(self, x, y, s, c, sc=1):
        for ch in s:
            g = CN_CHARS.find(ch)
            if g >= 0:
                for r in range(16):
                    for col in range(16):
                        if CN_BITS[g][r] & (1 << col):
                            for sy in range(sc):
                                for sx in range(sc):
                                    self.px(x + col * sc + sx, y + r * sc + sy, c)
            x += 17 * sc
        return x

    def cn_center(self, y, s, c, sc=1):
        return self.cn_text(STAGE_CX - len(s) * 17 * sc // 2, y, s, c, sc)

    def en_center(self, y, s, c, sc=1):
        return self.text5(STAGE_CX - len(s) * 6 * sc // 2, y, s, c, sc)

    def png(self):
        im = Image.new("RGB", (W, H))
        im.putdata([rgb565_to_888(c) for c in self.b])
        return im


fb = FB()
MAXV, MAXF = 768, 420
MV = []
MF = []
gScale = 1.0
gYShift = 0.0


def shade_col(col, f):
    r, g, b = unpack(col)
    return (min(31, int(r * f)) << 11) | (min(63, int(g * f)) << 5) | min(31, int(b * f))


def ox(o):
    return (math.cos(o[0]), math.sin(o[0]), math.cos(o[1]), math.sin(o[1]),
            math.cos(o[2]), math.sin(o[2]), o[3], o[4], o[5])


def xf(o, x, y, z):
    cy, sy, cp, sp, cr, sr, tx, ty, tz = o
    X = x * cy + z * sy
    Z = -x * sy + z * cy
    Y = y
    Y2 = Y * cp - Z * sp
    Z2 = Y * sp + Z * cp
    X3 = X * cr - Y2 * sr
    Y3 = X * sr + Y2 * cr
    return (X3 + tx, Y3 + ty, Z2 + tz)


def mv(o, x, y, z):
    if len(MV) >= MAXV: return len(MV) - 1
    p = xf(o, x * gScale, y * gScale, z * gScale)
    MV.append((p[0], p[1] + gYShift, p[2]))
    return len(MV) - 1


def mf(a, b, c, d, col):
    if len(MF) >= MAXF: return
    MF.append(([a, b, c, d], 3 if d < 0 else 4, col,
               (MV[a][2] + MV[b][2] + MV[c][2]) / 3.0))


def fill_poly(xs, ys, n, c):
    y0, y1 = min(ys[:n]), max(ys[:n])
    y0 = max(0, y0); y1 = min(H - 1, y1)
    for y in range(y0, y1 + 1):
        xi = []
        for i in range(n):
            j = (i + 1) % n
            ya, yb = ys[i], ys[j]
            if (ya <= y < yb) or (yb <= y < ya):
                t = (y - ya) / (yb - ya)
                xi.append(xs[i] + t * (xs[j] - xs[i]))
        xi.sort()
        for k in range(0, len(xi) - 1, 2):
            fb.hl(int(xi[k]), int(xi[k + 1]), y, c)


def render_mesh():
    LX, LY, LZ = -0.42, -0.55, 0.72
    order = sorted(range(len(MF)), key=lambda i: -MF[i][3])
    for q in order:
        v, n, col, _ = MF[q]
        a, b, c = MV[v[0]], MV[v[1]], MV[v[2]]
        ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
        vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
        nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
        ln = math.sqrt(nx*nx + ny*ny + nz*nz)
        lit = 0.42
        if ln > 0.0001:
            d = (nx*LX + ny*LY + nz*LZ) / ln
            lit = 0.30 + 0.70 * abs(d)
            if d < 0: lit *= 0.82
        cc = shade_col(col, lit)
        xs, ys = [], []
        for i in range(n):
            p = MV[v[i]]
            s = max(0.45, 1.0 - p[2] * 0.0016)
            xs.append(int(STAGE_CX + p[0] * s))
            ys.append(int(STAGE_CY + (p[1] - 0.60 * p[2]) * s))
        fill_poly(xs, ys, n, cc)
    MV.clear(); MF.clear()


# ---------------- 起卦算法（与固件/网页同构） ----------------
rndState = 0
def rnd_next():
    global rndState
    rndState = (rndState * 1664525 + 1013904223) & 0xFFFFFFFF
    return rndState

def rndf():
    return (rnd_next() >> 8) / 16777216.0

def tri_bits(code, k): return (code >> k) & 1
def code_of(yao, base): return yao[base] + 2*yao[base+1] + 4*yao[base+2]
def gua_of(yao): return HEX_BY_CODE[(code_of(yao, 3) << 3) | code_of(yao, 0)]


def compute_cast(method, seed):
    global rndState
    rndState = seed
    c = dict(method=method, seed=seed, yao=[0]*6, chg=[0]*6, coins=[0]*18,
             yarrow=[0]*6, mh=[0]*3, jiao=1, ans=0, gua=0, zhi=0, jiaoFace=[0, 0])
    if method == 0:
        for k in range(2): c['jiaoFace'][k] = 1 if rndf() < 0.5 else 0
        s = sum(c['jiaoFace'])
        c['jiao'] = 1 if s == 1 else (2 if s == 2 else 0)
        for i in range(6): c['yao'][i] = 1 if rndf() < 0.5 else 0
    elif method == 1:
        for k in range(6):
            backs = 0
            for m in range(3):
                b = 1 if rndf() < 0.5 else 0
                c['coins'][k*3+m] = b
                backs += b
            c['yao'][k] = 0 if backs in (0, 2) else 1
            c['chg'][k] = 1 if backs in (0, 3) else 0
    elif method == 2:
        n1, n2, t = 1 + rnd_next() % 8, 1 + rnd_next() % 8, 1 + rnd_next() % 6
        c['mh'] = [n1, n2, t]
        u8 = (n1+n2) % 8 or 8
        l8 = (n1+n2+t) % 8 or 8
        d6 = (n1+n2+t) % 6 or 6
        for k in range(3):
            c['yao'][k] = tri_bits(TRI_CODE8[l8-1], k)
            c['yao'][k+3] = tri_bits(TRI_CODE8[u8-1], k)
        c['chg'][d6-1] = 1
    elif method == 3:
        for k in range(6):
            N = 49
            for b in range(3):
                L = 1 + int(rndf() * (N-2))
                R = N - L
                L -= 1
                lr = L % 4 or 4
                rr = R % 4 or 4
                N -= (1 + lr + rr)
            val = N // 4
            c['yarrow'][k] = val
            c['yao'][k] = 1 if val in (9, 7) else 0
            c['chg'][k] = 1 if val in (9, 6) else 0
    else:
        c['ans'] = rnd_next() % N_ANS
        for i in range(6): c['yao'][i] = 1 if rndf() < 0.5 else 0
    c['gua'] = gua_of(c['yao'])
    y2 = c['yao'][:]
    any_ = False
    for i in range(6):
        if c['chg'][i]: y2[i] ^= 1; any_ = True
    c['zhi'] = gua_of(y2) if any_ else c['gua']
    return c


C = compute_cast(0, 12345)


# ---------------- 3D 器物 ----------------
def add_jiao(o, flat_up):
    NU, NV = 7, 3
    L, Wd, Hh = 30.0, 13.0, 7.0
    up = [[0]*(NV+1) for _ in range(NU+1)]
    dn = [[0]*(NV+1) for _ in range(NU+1)]
    for i in range(NU+1):
        u = -1.0 + 2.0*i/NU
        w = math.sqrt(max(0.0, 1-u*u)) * Wd
        for j in range(NV+1):
            v = -1.0 + 2.0*j/NV
            h = (1-u*u)*(1-v*v)*Hh
            X, Z = u*L, v*w
            up[i][j] = mv(o, X, -0.8 if flat_up else -0.8-h, Z)
            dn[i][j] = mv(o, X, 0.8+h if flat_up else 0.8, Z)
    cUp = C_WOOD_L if flat_up else C_WOOD
    cDn = C_WOOD if flat_up else C_WOOD_L
    for i in range(NU):
        for j in range(NV):
            mf(up[i][j], up[i+1][j], up[i+1][j+1], up[i][j+1], cUp)
            mf(dn[i][j], dn[i][j+1], dn[i+1][j+1], dn[i+1][j], cDn)
    for i in range(NU):
        mf(up[i][0], up[i+1][0], dn[i+1][0], dn[i][0], C_WOOD)
        mf(up[i][NV], dn[i][NV], dn[i+1][NV], up[i+1][NV], C_WOOD)
    for j in range(NV):
        mf(up[0][j], dn[0][j], dn[0][j+1], up[0][j+1], C_WOOD)
        mf(up[NU][j], up[NU][j+1], dn[NU][j+1], dn[NU][j], C_WOOD)


def add_coin(o, back_up):
    N = 12
    R, Q = 15.0, 4.2
    topO, topI, botO, botI = [], [], [], []
    for i in range(N):
        a = 2*PI*i/N
        ca, sa = math.cos(a), math.sin(a)
        m = max(abs(ca), abs(sa))
        topO.append(mv(o, R*ca, -0.9, R*sa))
        topI.append(mv(o, Q*ca/m, -0.9, Q*sa/m))
        botO.append(mv(o, R*ca, 0.9, R*sa))
        botI.append(mv(o, Q*ca/m, 0.9, Q*sa/m))
    cTop = C_GOLD if back_up else C_COPPER
    cBot = C_COPPER if back_up else C_GOLD
    for i in range(N):
        j = (i+1) % N
        mf(topO[i], topO[j], topI[j], topI[i], cTop)
        mf(botO[i], botI[i], botI[j], botO[j], cBot)
        mf(topO[i], botO[i], botO[j], topO[j], C_GOLD_D)


def add_yarrow(o, t, gm):
    NS, LEN = 24, 52.0
    for i in range(NS):
        g = i // 4
        side = -1.0 if i % 2 == 0 else 1.0
        spread = 16.0 if gm >= 1 else 3.0
        x = (i-(NS-1)/2.0)*2.7 + side*spread*(1.0 if gm >= 1 else 0.15)
        sway = math.sin(t*5.0+i*0.55)*(1.2+(2.6 if gm >= 2 else 0.4))
        lift = -6.0 if (gm >= 2 and g % 2 == 0) else 0.0
        z0 = sway + (i % 4)*1.4
        a = mv(o, x-0.8, lift-LEN/2, z0)
        b = mv(o, x+0.8, lift-LEN/2, z0)
        c = mv(o, x+0.8, lift+LEN/2, z0+math.sin(t*4.0+i)*2.0)
        d = mv(o, x-0.8, lift+LEN/2, z0+math.sin(t*4.0+i)*2.0)
        mf(a, b, c, d, C_STRAW if i % 3 == 0 else C_STRAW_D)
        e = mv(o, x+0.8, lift-LEN/2, z0+1.8)
        f = mv(o, x+0.8, lift+LEN/2, z0+1.8)
        mf(b, e, f, c, C_STRAW_D)


def add_book(o, flip):
    WX, WZ = 40.0, 30.0
    base = [mv(o, -WX, 1.6, -WZ), mv(o, WX, 1.6, -WZ),
            mv(o, WX, 1.6, WZ), mv(o, -WX, 1.6, WZ)]
    mf(base[0], base[1], base[2], base[3], C_COVER)
    lf = [mv(o, -WX+2, 0, -WZ+2), mv(o, -2, 0, -WZ+2),
          mv(o, -2, 0, WZ-2), mv(o, -WX+2, 0, WZ-2)]
    mf(lf[0], lf[1], lf[2], lf[3], C_PAPER_D)
    rf = [mv(o, 2, 0, -WZ+2), mv(o, WX-2, 0, -WZ+2),
          mv(o, WX-2, 0, WZ-2), mv(o, 2, 0, WZ-2)]
    mf(rf[0], rf[1], rf[2], rf[3], C_PAPER)
    if flip > 0.001:
        a = PI * min(1.0, flip)
        xx = WX-2
        p = [mv(o, 2, -1.2, -WZ+2),
             mv(o, 2+xx*math.cos(a), -1.2-4.0*math.sin(a), -WZ+2+xx*math.sin(a)),
             mv(o, 2+xx*math.cos(a), -1.2-4.0*math.sin(a), WZ-2+xx*math.sin(a)),
             mv(o, 2, -1.2, WZ-2)]
        mf(p[0], p[1], p[2], p[3], C_PAPER)
    for k in range(4):
        a = mv(o, -WX+6, -0.4, -WZ+8+k*12)
        b = mv(o, -8, -0.4, -WZ+8+k*12)
        c = mv(o, -8, -0.4, -WZ+9.5+k*12)
        d = mv(o, -WX+6, -0.4, -WZ+9.5+k*12)
        mf(a, b, c, d, C_COVER)


def add_cube(o, cx, cy, cz, S, col):
    v = []
    for dx, dy, dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                       (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
        v.append(mv(o, cx+dx*S, cy+dy*S, cz+dz*S))
    mf(v[0], v[1], v[2], v[3], col); mf(v[4], v[5], v[6], v[7], shade_col(col, .72))
    mf(v[0], v[1], v[5], v[4], shade_col(col, .86))
    mf(v[3], v[2], v[6], v[7], shade_col(col, .62))
    mf(v[0], v[3], v[7], v[4], shade_col(col, .78))
    mf(v[1], v[2], v[6], v[5], shade_col(col, .92))


def add_trigram(o, cy, code, col):
    Wd, Hh = 34.0, 3.4
    for k in range(3):
        y = cy + (2-k)*6.5
        if tri_bits(code, k):
            mf(mv(o,-Wd/2,y-Hh/2,0), mv(o,Wd/2,y-Hh/2,0),
               mv(o,Wd/2,y+Hh/2,0), mv(o,-Wd/2,y+Hh/2,0), col)
        else:
            for q in range(2):
                x0, x1 = (-Wd/2,-4.0) if q == 0 else (4.0,Wd/2)
                mf(mv(o,x0,y-Hh/2,0), mv(o,x1,y-Hh/2,0),
                   mv(o,x1,y+Hh/2,0), mv(o,x0,y+Hh/2,0), col)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x*x*(3-2*x)


def scene_jiao(p):
    land = ease((p-0.72)/0.28)
    jump = math.sin(PI*min(1.0, p/0.78))*62.0
    for k in range(2):
        sgn = -1 if k else 1
        o = ((1-land)*(p*9.0*sgn) + land*(-0.28 if k == 0 else 0.32),
             (1-land)*(p*7.0*(-sgn)) + land*0.18,
             (1-land)*(p*5.0*(-sgn)),
             (-25.0 if k == 0 else 25.0) + (1-land)*math.sin(p*7.0+k)*6.0,
             40.0-jump,
             (-10.0 if k == 0 else 10.0))
        add_jiao(ox(o), C['jiaoFace'][k] == 1)


def scene_coins(p):
    land = ease((p-0.70)/0.30)
    jump = math.sin(PI*min(1.0, p/0.76))*58.0
    for k in range(3):
        o = ((1-land)*p*8.0 + land*(k-1)*0.30,
             (1-land)*(p*13.0+k*1.1) + land*3.0*PI,
             (1-land)*(p*6.0*(-1 if k % 2 else 1)),
             (k-1)*30.0 + (1-land)*math.sin(p*9.0+k*2)*5.0,
             34.0-jump + (-5.0 if k == 1 else 3.0),
             (k-1)*8.0)
        add_coin(ox(o), C['coins'][15+k] == 1)


def scene_meihua(p):
    land = ease((p-0.62)/0.38)
    spin = (1-land)*p*11.0
    for k in range(2):
        o = (spin*(-1 if k else 1) + land*0.42,
             spin*0.7 + land*0.24,
             0,
             -44.0 if k == 0 else 44.0,
             -6.0-math.sin(PI*min(1.0, p/0.7))*30.0,
             0)
        add_cube(ox(o), 0, 0, 0, 14.0, rgb565(10,30,40) if k else C_AMBER)
    if land > 0.45:
        q = ox((0,0,0,0,6,0))
        add_trigram(q, -12, code_of(C['yao'],0), C_BRIGHT)
        add_trigram(q, 14, code_of(C['yao'],3), C_WHITE)


def scene_yarrow(p):
    o = ox((0.20+math.sin(p*3.0)*0.10, -0.12, 0, 0, 12.0, 0))
    gm = 0 if p < 0.32 else (1 if p < 0.66 else 2)
    add_yarrow(o, p, gm)


def scene_book(p):
    o = ox((-0.24, 0.30+math.sin(p*2.0)*0.04, 0, 0, 8.0, 0))
    add_book(o, ease((p-0.18)/0.68))


def draw_scene(p, small, yshift=0.0):
    global gScale, gYShift
    gScale = 0.55 if small else 1.0
    gYShift = yshift
    MV.clear(); MF.clear()
    [scene_jiao, scene_coins, scene_meihua, scene_yarrow, scene_book][C['method']](p)
    render_mesh()
    gScale = 1.0
    gYShift = 0.0


# ---------------- 卦象 / HUD ----------------
def draw_hexagram(yao, chg, top, step, Wd):
    for k in range(6):
        y = top + (5-k)*step
        yang = yao[k] != 0
        moving = chg and chg[k]
        Hh = max(3, int(step*0.42))
        x0 = STAGE_CX - Wd//2
        body = C_AMBER if moving else (C_WHITE if yang else C_BRIGHT)
        sh = shade_col(body, .30)
        hi = shade_col(body, 1.0)
        def one(a, b):
            fb.fillrect(a, y+1, b+1, y+Hh+1, sh)
            fb.fillrect(a, y, b, y+Hh, body)
            fb.hl(a, b, y, hi)
        if yang: one(x0, x0+Wd)
        else:
            gap = Wd//6
            one(x0, x0+Wd//2-gap); one(x0+Wd//2+gap, x0+Wd)
        if moving:
            fb.px(x0+Wd+6, y+Hh//2, C_AMBER); fb.px(x0+Wd+7, y+Hh//2, C_AMBER)


def draw_header():
    fb.cn_center(3, METHODS[C['method']], C_WHITE)
    fb.hl(12, 227, 22, C_CYAN)
    fb.text5(6, 4, "BU", C_CYAN)
    s = METHODS_EN[C['method']]
    fb.text5(240-len(s)*6-6, 4, s, C_DIM)


def draw_idle(ms):
    p = (ms % 9000)/9000.0
    draw_scene(p*0.16, False)
    fb.cn_center(184, "卜", C_AMBER, 2)
    fb.cn_center(218, "请选方式", C_WHITE)


def draw_casting(t):
    p = min(1.0, t/CAST_MS)
    draw_scene(p, False)
    fb.cn_center(210, "起卦中", C_AMBER)
    fb.hl(STAGE_CX-80, STAGE_CX-80+int(160*p), 232, C_CYAN)


def draw_show(ms):
    p = (ms % 14000)/14000.0
    draw_scene(p*0.12, True, -48.0)
    m = C['method']
    if m == 0: tmp = JIAO_CN[C['jiao']]
    elif m == 4: tmp = ANS_SHORT[C['ans']]
    elif m == 2: tmp = "上%d 下%d 动%d" % tuple(C['mh'])
    elif m == 3: tmp = "策 " + "".join(str(v) for v in C['yarrow'])
    else: tmp = "六摇三钱"
    fb.cn_center(92, tmp, C_AMBER)
    draw_hexagram(C['yao'], C['chg'], 114, 11, 76)
    fb.cn_center(188, HEX_NAMES[C['gua']], C_WHITE)
    fb.en_center(208, "NO.%02d" % (C['gua']+1), C_CYAN, 2)
    fb.cn_center(224, HEX_DUAN[C['gua']], C_AMBER)
    if C['zhi'] != C['gua']:
        fb.text5(196, 186, "->%02d" % (C['zhi']+1), C_BRIGHT)


def render(phase, ms, t=0):
    fb.b = [0]*(W*H)
    draw_header()
    if phase == 0: draw_idle(ms)
    elif phase == 1: draw_casting(t)
    else: draw_show(ms)
    return fb.png()


def lcd_mirror(im):
    """frameOut() 的 flip=1：整帧水平镜像（LCD 原始输出）"""
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def save(name, im):
    im.save(os.path.join(OUT, name))
    print(name, im.size)


# ---------------- 生成画面集 ----------------
SEEDS = [0x51A7C3, 0x2D9F31, 0x77BEEF, 0x1C0FFEE, 0x6A12D9]
FILES = [
    ("screen-idle.png", "待机-卜卦台"),
    ("screen-cast-jiao.png", "掷杯筊-3D抛杯"),
    ("screen-show-jiao.png", "掷杯筊-圣筊与卦象"),
    ("screen-cast-coins.png", "六爻金钱卦-摇铜钱"),
    ("screen-show-coins.png", "六爻金钱卦-结果与动爻"),
    ("screen-cast-meihua.png", "梅花易数-数起卦"),
    ("screen-show-meihua.png", "梅花易数-卦塔与卦象"),
    ("screen-cast-yarrow.png", "蓍草大衍-分二揲四"),
    ("screen-show-yarrow.png", "蓍草大衍-策数与卦象"),
    ("screen-cast-book.png", "答案之书-翻页"),
    ("screen-show-book.png", "答案之书-答案与卦象"),
]

shots = []
C = compute_cast(0, SEEDS[0])
shots.append(("screen-idle.png", render(0, 1000, 0)))
for m in range(5):
    C = compute_cast(m, SEEDS[m])
    shots.append(("screen-cast-%s.png" % METHODS_EN[m].lower(), render(1, 0, int(CAST_MS*0.42))))
    shots.append(("screen-show-%s.png" % METHODS_EN[m].lower(), render(2, 3000, 0)))
for fn, im in shots:
    save(fn, im)
# LCD 原始输出（水平镜像）与分棱镜成像后对照
show_jiao = Image.open(os.path.join(OUT, "screen-show-jiao.png"))
save("screen-lcd-hmirror.png", lcd_mirror(show_jiao))
save("screen-prism-result.png", lcd_mirror(Image.open(os.path.join(OUT, "screen-lcd-hmirror.png"))))
print("total", len(shots)+2, "screens")
