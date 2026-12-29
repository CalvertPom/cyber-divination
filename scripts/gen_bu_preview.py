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
STAGE_CX, STAGE_CY = 120, 120
CAST_MS = 2200
PI = 3.14159265

METHODS = ["掷杯筊", "六爻金钱卦", "梅花易数", "蓍草大衍筮法", "答案之书"]
METHODS_EN = ["JIAO", "COINS", "MEIHUA", "YARROW", "BOOK"]
JIAO_CN = ["阴筊 否", "圣筊 允", "笑筊 再问"]
ANS_SHORT = ["元亨利贞", "潜龙勿用", "见龙在田", "终日乾乾", "或跃在渊", "飞龙在天",
             "亢龙有悔", "自强不息", "厚德载物", "含章可贞", "括囊无咎", "黄裳元吉",
             "利建侯", "童蒙求我", "有孚光亨", "利涉大川", "作事谋始", "容民畜众",
             "俭德辟难", "自昭明德", "反身修德", "见善则迁", "思患豫防", "穷则变"]
N_ANS = 24

# ---------------- 颜色（与 config.h 一致，按标准实物复刻） ----------------
def rgb565(r, g, b):
    return (r << 11) | (g << 5) | b
C_BLACK = 0
C_CYAN = rgb565(6, 40, 50)
C_BRIGHT = rgb565(14, 56, 62)
C_WHITE = rgb565(31, 63, 31)
C_AMBER = rgb565(31, 40, 8)
C_DIM = rgb565(3, 14, 20)
# 朱漆筊杯
C_LACQUER = rgb565(20, 9, 3)
C_LACQUER_H = rgb565(24, 17, 6)
C_LACQUER_D = rgb565(13, 5, 2)
C_LACQUER_E = rgb565(26, 22, 7)
C_WOOD = rgb565(24, 40, 13)
C_WOOD_D = rgb565(19, 30, 9)
# 黄铜方孔圆钱
C_BRASS = rgb565(24, 40, 9)
C_BRASS_H = rgb565(28, 48, 14)
C_BRASS_D = rgb565(17, 25, 5)
C_BRASS_RIM = rgb565(26, 44, 10)
C_INSCRIPT = rgb565(11, 16, 3)
# 蓍草干燥茎
C_STRAW = rgb565(26, 47, 17)
C_STRAW_M = rgb565(22, 37, 11)
C_STRAW_D = rgb565(15, 24, 6)
C_STRAW_G = rgb565(21, 42, 15)
C_PITH = rgb565(29, 57, 24)
# 线装《周易》
C_COVER = rgb565(5, 16, 13)
C_COVER_D = rgb565(3, 10, 9)
C_COVER_H = rgb565(7, 22, 17)
C_LABEL = rgb565(28, 54, 22)
C_INK = rgb565(5, 9, 4)
C_PAPER = rgb565(29, 57, 26)
C_PAPER_D = rgb565(25, 45, 17)
C_THREAD = rgb565(28, 56, 26)
# 梅花易数竹牌
C_BAMBOO = rgb565(22, 37, 11)
C_BAMBOO_H = rgb565(26, 47, 17)
C_BAMBOO_D = rgb565(15, 24, 6)
C_CINNABAR = rgb565(20, 9, 3)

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


# ---------------- 3D 器物（按标准实物形制与配色复刻） ----------------
def add_jiao(o, flat_up):
    NU, NV = 9, 4
    L, Wd, Hh = 34.0, 14.0, 9.0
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
    for i in range(NU):
        for j in range(NV):
            tip = (i == 0 or i == NU-1)
            cU = C_WOOD if tip else (C_LACQUER_H if flat_up else C_LACQUER)
            if flat_up and NU//2-1 <= i <= NU//2: cU = C_LACQUER_E
            mf(up[i][j], up[i+1][j], up[i+1][j+1], up[i][j+1], cU)
            mf(dn[i][j], dn[i][j+1], dn[i+1][j+1], dn[i+1][j], C_WOOD_D if tip else C_LACQUER_D)
    for i in range(NU):
        mf(up[i][0], up[i+1][0], dn[i+1][0], dn[i][0], C_LACQUER_D)
        mf(up[i][NV], dn[i][NV], dn[i+1][NV], up[i+1][NV], C_LACQUER_D)
    for j in range(NV):
        mf(up[0][j], dn[0][j], dn[0][j+1], up[0][j+1], C_WOOD)
        mf(up[NU][j], up[NU][j+1], dn[NU][j+1], dn[NU][j], C_WOOD)


def add_coin(o, back_up):
    N = 16
    R, Q, G, J = 15.0, 4.2, 15.0*0.86, 4.2*1.55
    tO, tG, tJ, tI, bO, bI = [], [], [], [], [], []
    for i in range(N):
        a = 2*PI*i/N
        ca, sa = math.cos(a), math.sin(a)
        m = max(abs(ca), abs(sa))
        tO.append(mv(o, R*ca, -0.9, R*sa))
        tG.append(mv(o, G*ca, -0.9, G*sa))
        tJ.append(mv(o, J*ca/m, -0.9, J*sa/m))
        tI.append(mv(o, Q*ca/m, -0.9, Q*sa/m))
        bO.append(mv(o, R*ca, 0.9, R*sa))
        bI.append(mv(o, Q*ca/m, 0.9, Q*sa/m))
    meat = C_BRASS_H if back_up else C_BRASS
    for i in range(N):
        j = (i+1) % N
        mf(tO[i], tO[j], tG[j], tG[i], C_BRASS_RIM)
        mf(tG[i], tG[j], tJ[j], tJ[i], meat)
        mf(tJ[i], tJ[j], tI[j], tI[i], C_BRASS_RIM)
        mf(bO[i], bI[i], bI[j], bO[j], C_BRASS_D)
        mf(tO[i], bO[i], bO[j], tO[j], C_BRASS_D)
    if not back_up:
        d = (R+Q)/2
        for q in range(4):
            cx = d if q == 2 else (-d if q == 3 else 0)
            cz = -d if q == 0 else (d if q == 1 else 0)
            aa = mv(o, cx-2.6, -1.15, cz-2.6); bb = mv(o, cx+2.6, -1.15, cz-2.6)
            cc = mv(o, cx+2.6, -1.15, cz+2.6); dd = mv(o, cx-2.6, -1.15, cz+2.6)
            mf(aa, bb, cc, dd, C_INSCRIPT)


def add_yarrow(o, t, gm):
    NS, LEN, SP = 49, 52.0, 1.6
    for i in range(NS):
        g = i // 4
        side = -1.0 if g % 2 == 0 else 1.0
        spread = 10.0 if gm >= 1 else 1.5
        x = (i-(NS-1)/2.0)*SP + side*spread*(1.0 if gm >= 1 else 0.2)
        sway = math.sin(t*5.0+i*0.45)*(1.0+(2.2 if gm >= 2 else 0.3))
        lift = -5.0 if (gm >= 2 and g % 2 == 0) else 0.0
        z0 = sway + (i % 4)*1.3
        z1 = z0 + math.sin(t*4.0+i)*1.6
        a = mv(o, x-0.75, lift-LEN/2, z0)
        b = mv(o, x+0.75, lift-LEN/2, z0)
        c = mv(o, x+0.75, lift+LEN/2, z1)
        d = mv(o, x-0.75, lift+LEN/2, z1)
        col = C_STRAW if i % 7 == 0 else (C_STRAW_G if i % 3 == 0 else C_STRAW_M)
        mf(a, b, c, d, col)
        e = mv(o, x+0.75, lift-LEN/2, z0+1.8)
        f = mv(o, x+0.75, lift+LEN/2, z1+1.8)
        mf(b, e, f, c, C_STRAW_D)
        p0 = mv(o, x-0.75, lift-LEN/2-1.4, z0)
        p1 = mv(o, x+0.75, lift-LEN/2-1.4, z0)
        mf(p0, p1, b, a, C_PITH)


def add_book(o, flip):
    WX, WZ = 40.0, 30.0
    base = [mv(o, -WX, 2.0, -WZ+6), mv(o, WX, 2.0, -WZ+6),
            mv(o, WX, 2.0, WZ-6), mv(o, -WX, 2.0, WZ-6)]
    mf(base[0], base[1], base[2], base[3], C_COVER)
    lf = [mv(o, -WX+2, 0, -WZ+2), mv(o, -2, 0, -WZ+2),
          mv(o, -2, 0, WZ-2), mv(o, -WX+2, 0, WZ-2)]
    mf(lf[0], lf[1], lf[2], lf[3], C_PAPER_D)
    rf = [mv(o, 2, 0, -WZ+2), mv(o, WX-2, 0, -WZ+2),
          mv(o, WX-2, 0, WZ-2), mv(o, 2, 0, WZ-2)]
    mf(rf[0], rf[1], rf[2], rf[3], C_PAPER)
    lb = [mv(o, -WX+8, -0.5, -WZ+5), mv(o, -WX+16, -0.5, -WZ+5),
          mv(o, -WX+16, -0.5, WZ-5), mv(o, -WX+8, -0.5, WZ-5)]
    mf(lb[0], lb[1], lb[2], lb[3], C_LABEL)
    for k in range(3):
        a = mv(o, -WX+10.5, -0.7, -WZ+9+k*7)
        b = mv(o, -WX+13.5, -0.7, -WZ+9+k*7)
        c = mv(o, -WX+13.5, -0.7, -WZ+11+k*7)
        d = mv(o, -WX+10.5, -0.7, -WZ+11+k*7)
        mf(a, b, c, d, C_INK)
    for col in range(4):
        for row in range(5):
            xx, zz = WX-8-col*8, -WZ+7+row*11
            a = mv(o, xx-2.2, -0.6, zz); b = mv(o, xx+2.2, -0.6, zz)
            c = mv(o, xx+2.2, -0.6, zz+1.2); d = mv(o, xx-2.2, -0.6, zz+1.2)
            mf(a, b, c, d, C_INK)
    for k in range(4):
        zz = -WZ+6+k*(2*WZ-12)/3.0
        a = mv(o, WX-3, -0.8, zz-0.9); b = mv(o, WX+1, -0.8, zz-0.9)
        c = mv(o, WX+1, -0.8, zz+0.9); d = mv(o, WX-3, -0.8, zz+0.9)
        mf(a, b, c, d, C_THREAD)
    if flip > 0.001:
        a = PI * min(1.0, flip)
        xx = WX-2
        p = [mv(o, 2, -1.2, -WZ+2),
             mv(o, 2+xx*math.cos(a), -1.2-4.0*math.sin(a), -WZ+2+xx*math.sin(a)),
             mv(o, 2+xx*math.cos(a), -1.2-4.0*math.sin(a), WZ-2+xx*math.sin(a)),
             mv(o, 2, -1.2, WZ-2)]
        mf(p[0], p[1], p[2], p[3], C_PAPER)


def add_tile(o, cx, cy, cz, S, code):
    T = 2.2
    v = []
    for dx, dy, dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                       (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
        v.append(mv(o, cx+dx*S, cy+dy*S, cz+dz*T))
    mf(v[0], v[1], v[2], v[3], C_BAMBOO); mf(v[4], v[5], v[6], v[7], C_BAMBOO_D)
    mf(v[0], v[1], v[5], v[4], C_BAMBOO_H); mf(v[3], v[2], v[6], v[7], C_BAMBOO_D)
    mf(v[0], v[3], v[7], v[4], C_BAMBOO_D); mf(v[1], v[2], v[6], v[5], C_BAMBOO_H)
    for k in range(3):
        y = cy + (2-k)*S*0.55
        if tri_bits(code, k):
            mf(mv(o, cx-S*0.7, y-1.3, cz-T-0.2), mv(o, cx+S*0.7, y-1.3, cz-T-0.2),
               mv(o, cx+S*0.7, y+1.3, cz-T-0.2), mv(o, cx-S*0.7, y+1.3, cz-T-0.2), C_CINNABAR)
        else:
            for q in range(2):
                x0, x1 = (S*0.16, S*0.7) if q else (-S*0.7, -S*0.16)
                mf(mv(o, x0, y-1.3, cz-T-0.2), mv(o, x1, y-1.3, cz-T-0.2),
                   mv(o, x1, y+1.3, cz-T-0.2), mv(o, x0, y+1.3, cz-T-0.2), C_CINNABAR)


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


# ---------------- 75% 舞台 / 动画场景 ----------------
FIT = [1.45, 1.85, 1.50, 1.75, 1.92]
SMALL_FIT = 0.42
gScene = 1.0


def scene_jiao(p):
    land = ease((p-0.72)/0.28)
    jump = math.sin(PI*min(1.0, p/0.78))*44.0
    for k in range(2):
        o = ((1-land)*(p*9.0*(1 if not k else -1)) + land*(-0.34 if k == 0 else 0.42),
             (1-land)*(p*7.0*(-1 if not k else 1)) + land*0.18,
             (1-land)*(p*5.0*(-1 if not k else 1)),
             ((24.0 if k else -24.0) + (1-land)*math.sin(p*7.0+k)*5.0)*gScene,
             ((16.0 if k else -16.0) - jump)*gScene,
             (12.0 if k else -12.0)*gScene)
        add_jiao(ox(o), C['jiaoFace'][k] == 1)


def scene_coins(p):
    land = ease((p-0.70)/0.30)
    jump = math.sin(PI*min(1.0, p/0.76))*42.0
    for k in range(3):
        o = ((1-land)*p*8.0 + land*(k-1)*0.30,
             (1-land)*(p*13.0+k*1.1) + land*3.0*PI,
             (1-land)*(p*6.0*(-1 if k % 2 else 1)),
             ((k-1)*30.0 + (1-land)*math.sin(p*9.0+k*2)*5.0)*gScene,
             ((-15.0 if k == 1 else 9.0) - jump)*gScene,
             (k-1)*8.0*gScene)
        add_coin(ox(o), C['coins'][15+k] == 1)


def scene_meihua(p):
    land = ease((p-0.62)/0.38)
    spin = (1-land)*p*11.0
    for k in range(2):
        o = (spin*(-1 if k else 1) + land*0.42,
             spin*0.7 + land*0.24,
             0,
             (44.0 if k else -44.0)*gScene,
             (-math.sin(PI*min(1.0, p/0.7))*30.0 - 4.0)*gScene,
             0)
        add_tile(ox(o), 0, 0, 0, 14.0,
                 code_of(C['yao'], 3) if k else code_of(C['yao'], 0))
    if land > 0.45:
        q = ox((0, 0, 0, 0, 0, 0))
        add_trigram(q, -12, code_of(C['yao'], 0), C_CINNABAR)
        add_trigram(q, 14, code_of(C['yao'], 3), C_INK)


def scene_yarrow(p):
    o = ox((0.20+math.sin(p*3.0)*0.10, -0.12, 0, 0, 3.0*gScene, 0))
    gm = 0 if p < 0.32 else (1 if p < 0.66 else 2)
    add_yarrow(o, p, gm)


def scene_book(p):
    o = ox((-0.24, 0.30+math.sin(p*2.0)*0.04, 0, 0, -5.0*gScene, 0))
    add_book(o, ease((p-0.18)/0.68))


def draw_scene(p, small, yshift=0.0):
    global gScale, gYShift, gScene
    gScale = FIT[C['method']] * (SMALL_FIT if small else 1.0)
    gScene = gScale
    gYShift = yshift
    MV.clear(); MF.clear()
    [scene_jiao, scene_coins, scene_meihua, scene_yarrow, scene_book][C['method']](p)
    render_mesh()
    gScale = 1.0
    gYShift = 0.0
    gScene = 1.0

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
    draw_scene(p*0.12, True, -52.0)
    m = C['method']
    if m == 0: tmp = JIAO_CN[C['jiao']]
    elif m == 4: tmp = ANS_SHORT[C['ans']]
    elif m == 2: tmp = "上%d 下%d 动%d" % tuple(C['mh'])
    elif m == 3: tmp = "策 " + "".join(str(v) for v in C['yarrow'])
    else: tmp = "六摇三钱"
    fb.cn_center(96, tmp, C_AMBER)
    draw_hexagram(C['yao'], C['chg'], 114, 9, 76)
    fb.cn_center(166, HEX_NAMES[C['gua']], C_WHITE)
    fb.en_center(184, "NO.%02d" % (C['gua']+1), C_CYAN, 2)
    fb.cn_center(202, HEX_DUAN[C['gua']], C_AMBER)
    if C['zhi'] != C['gua']:
        fb.text5(196, 164, "->%02d" % (C['zhi']+1), C_BRIGHT)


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
