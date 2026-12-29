/*
 * 卜 · 3D 卜卦台 (Divination / Prism Casting Stage)
 * ESP32-S3-N16R8 + ST7789 240x240（BL 接 3V3，无触摸）
 *
 * 手机连热点 Divination -> http://192.168.4.1 ：
 *   选 掷杯筊 / 六爻金钱卦 / 梅花易数 / 蓍草大衍筮法 / 答案之书，点「抽」。
 *   板子播放对应 3D 动作（抛杯筊、摇铜钱、分蓍草、翻书页），随后定格结果与六爻卦象；
 *   器物形制/配色按标准实物复刻、主图案居中占 75% 屏幕、答案之书以经典《周易》经传为答；
 *   手机 canvas 同步显示同一套画面，并额外给出卦辞、动爻、之卦与白话详解。
 *
 * 成像约定（与「星球」一致）：一次反射式分棱镜 = 水平（左右）镜像，故默认 flip=1 对整帧
 * 做水平镜像补偿，透过棱镜看到的字才是正的、名字才落在物体下方；另保留四种翻转与
 * warp/shift 校准。屏幕纯黑在棱镜里即透明，除器物与文字外不画任何光晕/背景色。
 * 帧缓冲内是标准小端 RGB565，推屏前 frameOut() 统一 __builtin_bswap16 转大端
 * （与既有项目 BSWAP16 一致；少了会整帧偏色成彩虹油膜色）。
 *
 * 起卦结果与动画完全由 seed 决定，网页用同一套 LCG 复算，两端严格一致。
 */
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include <esp_heap_caps.h>
#include <WiFi.h>
#include <WebServer.h>
#include <math.h>
#include "config.h"
#include "types.h"
#include "font_ascii.h"
#include "font_cn.h"
#include "hexagrams.h"
#include "web.h"

Adafruit_ST7789 tft(&SPI, TFT_CS, TFT_DC, TFT_RST);
WebServer server(80);

#define FB_SIZE ((size_t)TFT_W * TFT_H)
#define PI_F 3.14159265f
#define MAXV 768
#define MAXF 420

static uint16_t* fb = nullptr;
static uint16_t* pushBuf = nullptr;

// ---------------- 五种起卦法 / 文案 ----------------
static const char* const METHODS[5]    = {"掷杯筊", "六爻金钱卦", "梅花易数", "蓍草大衍筮法", "答案之书"};
static const char* const METHODS_EN[5] = {"JIAO", "COINS", "MEIHUA", "YARROW", "BOOK"};
static const char* const JIAO_CN[3]    = {"阴筊 否", "圣筊 允", "笑筊 再问"};
// 「答案之书」以经典《周易》经传为答：24 句皆出自《周易》六十四卦卦爻辞与《易传》，
// 认可度最高、可逐句查证；手机端给出原句全文、出处与权威注本，屏幕只显示四字短句。
static const char* const ANS_SHORT[24] = {
  "元亨利贞", "潜龙勿用", "见龙在田", "终日乾乾", "或跃在渊", "飞龙在天",
  "亢龙有悔", "自强不息", "厚德载物", "含章可贞", "括囊无咎", "黄裳元吉",
  "利建侯",   "童蒙求我", "有孚光亨", "利涉大川", "作事谋始", "容民畜众",
  "俭德辟难", "自昭明德", "反身修德", "见善则迁", "思患豫防", "穷则变"
};
#define N_ANS 24

static Cast C;

static uint8_t  flipMode   = 1;      // 1 = 水平镜像（一次反射式分棱镜）
static uint8_t  prismWarp  = 100;
static int8_t   prismShift = 0;
static uint32_t fpsMs = 0;
static int fpsCount = 0, fpsValue = 0;
static char notice[20] = "";
static uint32_t noticeMs = 0;

// ---------------- 统一随机（与网页 JS 同构） ----------------
static uint32_t rndState;
static inline uint32_t rndNext() { rndState = rndState * 1664525u + 1013904223u; return rndState; }
static inline float rndf() { return (float)(rndNext() >> 8) / 16777216.0f; }

static inline uint8_t triBits(uint8_t code, int k) { return (code >> k) & 1; }
static inline uint8_t codeOf(const uint8_t* yao, int base) {
  return yao[base] + 2 * yao[base + 1] + 4 * yao[base + 2];
}
static inline uint8_t guaOf(const uint8_t* yao) {
  return HEX_BY_CODE[(codeOf(yao, 3) << 3) | codeOf(yao, 0)];
}

// 由 seed 复算整次占卜（算法与网页完全一致）
static void computeCast(Cast& c) {
  rndState = c.seed;
  memset(c.yao, 0, sizeof(c.yao));
  memset(c.chg, 0, sizeof(c.chg));
  memset(c.coins, 0, sizeof(c.coins));
  memset(c.yarrow, 0, sizeof(c.yarrow));
  memset(c.mh, 0, sizeof(c.mh));
  c.jiao = 1; c.ans = 0; c.zhi = 0;

  if (c.method == 0) {                       // 掷杯筊
    for (int k = 0; k < 2; k++) c.jiaoFace[k] = rndf() < 0.5f ? 0 : 1;
    int s = c.jiaoFace[0] + c.jiaoFace[1];
    c.jiao = s == 1 ? 1 : (s == 2 ? 2 : 0); // 一平一凸=圣筊，两平=笑筊，两凸=阴筊
    for (int i = 0; i < 6; i++) c.yao[i] = rndf() < 0.5f ? 0 : 1;
  } else if (c.method == 1) {                // 六爻金钱卦：三枚钱摇六次
    for (int k = 0; k < 6; k++) {
      int backs = 0;
      for (int m = 0; m < 3; m++) {
        uint8_t b = rndf() < 0.5f ? 1 : 0;
        c.coins[k * 3 + m] = b;
        backs += b;
      }
      // 背=阳：0背 老阴(动)、1背 少阳、2背 少阴、3背 老阳(动)
      c.yao[k] = (backs == 0 || backs == 2) ? 0 : 1;
      c.chg[k] = (backs == 0 || backs == 3) ? 1 : 0;
    }
  } else if (c.method == 2) {                // 梅花易数：数起卦，先天八卦数
    uint8_t n1 = 1 + rndNext() % 8, n2 = 1 + rndNext() % 8, t = 1 + rndNext() % 6;
    c.mh[0] = n1; c.mh[1] = n2; c.mh[2] = t;
    uint8_t u8 = (n1 + n2) % 8; if (u8 == 0) u8 = 8;
    uint8_t l8 = (n1 + n2 + t) % 8; if (l8 == 0) l8 = 8;
    uint8_t d6 = (n1 + n2 + t) % 6; if (d6 == 0) d6 = 6;
    for (int k = 0; k < 3; k++) { c.yao[k] = triBits(TRI_CODE8[l8 - 1], k);
                                  c.yao[k + 3] = triBits(TRI_CODE8[u8 - 1], k); }
    c.chg[d6 - 1] = 1;
  } else if (c.method == 3) {                // 蓍草大衍筮法：三变成一爻，十八变成卦
    for (int k = 0; k < 6; k++) {
      int N = 49;
      for (int b = 0; b < 3; b++) {
        int L = 1 + (int)(rndf() * (N - 2));
        int R = N - L;
        L -= 1;                              // 挂一
        int lr = L % 4; if (!lr) lr = 4;     // 揲四
        int rr = R % 4; if (!rr) rr = 4;
        N -= (1 + lr + rr);                  // 归奇
      }
      uint8_t val = (uint8_t)(N / 4);        // 9 老阳 / 8 少阴 / 7 少阳 / 6 老阴
      c.yarrow[k] = val;
      c.yao[k] = (val == 9 || val == 7) ? 1 : 0;
      c.chg[k] = (val == 9 || val == 6) ? 1 : 0;
    }
  } else {                                   // 答案之书
    c.ans = rndNext() % N_ANS;
    for (int i = 0; i < 6; i++) c.yao[i] = rndf() < 0.5f ? 0 : 1;
  }

  c.gua = guaOf(c.yao);
  uint8_t y2[6];
  memcpy(y2, c.yao, 6);
  bool any = false;
  for (int i = 0; i < 6; i++) if (c.chg[i]) { y2[i] ^= 1; any = true; }
  c.zhi = any ? guaOf(y2) : c.gua;
}

// ---------------- 基础绘制 ----------------
static inline void px(uint16_t* b, int x, int y, uint16_t c) {
  if ((unsigned)x < TFT_W && (unsigned)y < TFT_H) b[y * TFT_W + x] = c;
}
static void hline(uint16_t* b, int x0, int x1, int y, uint16_t c) {
  if (y < 0 || y >= TFT_H) return;
  if (x0 < 0) x0 = 0;
  if (x1 >= TFT_W) x1 = TFT_W - 1;
  for (int x = x0; x <= x1; x++) b[y * TFT_W + x] = c;
}
static void vline(uint16_t* b, int x, int y0, int y1, uint16_t c) {
  if (x < 0 || x >= TFT_W) return;
  if (y0 < 0) y0 = 0; if (y1 >= TFT_H) y1 = TFT_H - 1;
  for (int y = y0; y <= y1; y++) b[y * TFT_W + x] = c;
}
static void fillrect(uint16_t* b, int x0, int y0, int x1, int y1, uint16_t c) {
  if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0;
  if (x1 >= TFT_W) x1 = TFT_W - 1; if (y1 >= TFT_H) y1 = TFT_H - 1;
  for (int y = y0; y <= y1; y++) hline(b, x0, x1, y, c);
}

static int glyphIdx(char c) {
  for (int i = 0; i < (int)sizeof(ASCII_CHARS) - 1; i++) if (ASCII_CHARS[i] == c) return i;
  return -1;
}
static void text5(uint16_t* b, int x, int y, const char* s, uint16_t c, int sc = 1) {
  for (const char* p = s; *p; p++) {
    int g = glyphIdx(*p);
    if (g >= 0)
      for (int r = 0; r < 7; r++) for (int col = 0; col < 5; col++)
        if (ASCII_BITS[g][r] & (1 << (4 - col)))
          for (int sy = 0; sy < sc; sy++) for (int sx = 0; sx < sc; sx++)
            px(b, x + col * sc + sx, y + r * sc + sy, c);
    x += 6 * sc;
  }
}
static int cnIdx(const char* s) {
  for (int i = 0, k = 0; CN_CHARS[i]; i += 3, k++)
    if (s[0] == CN_CHARS[i] && s[1] == CN_CHARS[i + 1] && s[2] == CN_CHARS[i + 2]) return k;
  return -1;
}
static int cnText(uint16_t* b, int x, int y, const char* s, uint16_t c, int sc = 1) {
  for (const char* p = s; *p; p += 3) {
    int g = cnIdx(p);
    if (g >= 0)
      for (int r = 0; r < 16; r++) for (int col = 0; col < 16; col++)
        if (CN_BITS[g][r] & (1 << col))
          for (int sy = 0; sy < sc; sy++) for (int sx = 0; sx < sc; sx++)
            px(b, x + col * sc + sx, y + r * sc + sy, c);
    x += 17 * sc;
  }
  return x;
}
static int cnLenPx(const char* s, int sc) {
  int n = 0;
  for (const char* p = s; *p; p += 3) n++;
  return n * 17 * sc;
}
static void cnCenter(uint16_t* b, int y, const char* s, uint16_t c, int sc = 1) {
  cnText(b, STAGE_CX - cnLenPx(s, sc) / 2, y, s, c, sc);
}
static void enCenter(uint16_t* b, int y, const char* s, uint16_t c, int sc = 1) {
  text5(b, STAGE_CX - (int)strlen(s) * 6 * sc / 2, y, s, c, sc);
}

// ---------------- 轻量 3D 面片引擎 ----------------
// 坐标：X 右、Y 下、Z 远；伪透视投影 sy = CY + (Y - 0.60*Z)*s，s = 1 - 0.0016*Z
static V3   MV[MAXV];
static Face MF[MAXF];
static int  nv = 0, nf = 0;
static float gScale = 1.0f;
static float gYShift = 0.0f;   // 结果画面把小器物上移，避免与六爻卦象重叠

static inline ObjX ox(const Obj& o) {
  return {cosf(o.yaw), sinf(o.yaw), cosf(o.pitch), sinf(o.pitch),
          cosf(o.roll), sinf(o.roll), o.tx, o.ty, o.tz};
}
static inline V3 xf(const ObjX& o, float x, float y, float z) {
  float X = x * o.cy + z * o.sy, Z = -x * o.sy + z * o.cy, Y = y;
  float Y2 = Y * o.cp - Z * o.sp, Z2 = Y * o.sp + Z * o.cp;
  float X3 = X * o.cr - Y2 * o.sr, Y3 = X * o.sr + Y2 * o.cr;
  return {X3 + o.tx, Y3 + o.ty, Z2 + o.tz};
}
static inline int mv(const ObjX& o, float x, float y, float z) {
  if (nv >= MAXV) return nv - 1;
  MV[nv] = xf(o, x * gScale, y * gScale, z * gScale);
  MV[nv].y += gYShift;
  return nv++;
}
static inline void mf(int a, int b, int c, int d, uint16_t col) {
  if (nf >= MAXF) return;
  Face& f = MF[nf++];
  f.v[0] = a; f.v[1] = b; f.v[2] = c; f.v[3] = d;
  f.n = d < 0 ? 3 : 4;
  f.col = col;
  f.depth = (MV[a].z + MV[b].z + MV[c].z) / 3.0f;
}
static uint16_t shadeCol(uint16_t col, float f) {
  int r = (col >> 11) & 31, g = (col >> 5) & 63, b = col & 31;
  r = min(31, (int)(r * f)); g = min(63, (int)(g * f)); b = min(31, (int)(b * f));
  return (uint16_t)((r << 11) | (g << 5) | b);
}
static void fillPoly(const int* xs, const int* ys, int n, uint16_t c) {
  int y0 = 1000, y1 = -1000;
  for (int i = 0; i < n; i++) { if (ys[i] < y0) y0 = ys[i]; if (ys[i] > y1) y1 = ys[i]; }
  if (y0 < 0) y0 = 0; if (y1 >= TFT_H) y1 = TFT_H - 1;
  for (int y = y0; y <= y1; y++) {
    float xi[8]; int cnt = 0;
    for (int i = 0; i < n; i++) {
      int j = (i + 1) % n, ya = ys[i], yb = ys[j];
      if ((ya <= y && yb > y) || (yb <= y && ya > y)) {
        float t = (float)(y - ya) / (float)(yb - ya);
        if (cnt < 8) xi[cnt++] = xs[i] + t * (xs[j] - xs[i]);
      }
    }
    for (int a = 0; a < cnt; a++) for (int b = a + 1; b < cnt; b++)
      if (xi[b] < xi[a]) { float q = xi[a]; xi[a] = xi[b]; xi[b] = q; }
    for (int k = 0; k + 1 < cnt; k += 2)
      hline(fb, (int)xi[k], (int)xi[k + 1], y, c);
  }
}
static uint16_t order[MAXF];
static void renderMesh() {
  const float LX = -0.42f, LY = -0.55f, LZ = 0.72f;
  for (int i = 0; i < nf; i++) order[i] = i;
  for (int i = 1; i < nf; i++) {           // depth 降序 = 远面先画
    uint16_t key = order[i]; int j = i;
    while (j > 0 && MF[order[j - 1]].depth < MF[key].depth) { order[j] = order[j - 1]; j--; }
    order[j] = key;
  }
  for (int q = 0; q < nf; q++) {
    const Face& f = MF[order[q]];
    const V3& a = MV[f.v[0]]; const V3& b = MV[f.v[1]]; const V3& c = MV[f.v[2]];
    float ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z;
    float vx = c.x - a.x, vy = c.y - a.y, vz = c.z - a.z;
    float nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    float len = sqrtf(nx * nx + ny * ny + nz * nz);
    float lit = 0.42f;
    if (len > 0.0001f) {
      float d = (nx * LX + ny * LY + nz * LZ) / len;
      lit = 0.30f + 0.70f * fabsf(d);
      if (d < 0) lit *= 0.82f;
    }
    uint16_t col = shadeCol(f.col, lit);
    int xs[4], ys[4];
    for (int i = 0; i < f.n; i++) {
      const V3& v = MV[f.v[i]];
      float s = 1.0f - v.z * 0.0016f;
      if (s < 0.45f) s = 0.45f;
      xs[i] = (int)(STAGE_CX + v.x * s);
      ys[i] = (int)(STAGE_CY + (v.y - 0.60f * v.z) * s);
    }
    fillPoly(xs, ys, f.n, col);
  }
  nv = 0; nf = 0;
}

// ---------------- 3D 器物建模（按标准实物形制与配色复刻） ----------------
// 杯筊：新月形木片，中央圆凸、两端尖椎；平坦面=阳、浮凸面=阴；朱漆+尖端磨露木胎
//   依据：国立台湾历史博物馆「木製筊杯組」著录（登录号 2003.001.0581）
static void addJiao(const ObjX& o, bool flatUp) {
  const int NU = 9, NV = 4;
  const float L = 34.0f, W = 14.0f, H = 9.0f;
  int up[10][5], dn[10][5];
  for (int i = 0; i <= NU; i++) {
    float u = -1.0f + 2.0f * i / NU;
    float w = sqrtf(max(0.0f, 1.0f - u * u)) * W;
    for (int j = 0; j <= NV; j++) {
      float v = -1.0f + 2.0f * j / NV;
      float h = (1.0f - u * u) * (1.0f - v * v) * H;
      float X = u * L, Z = v * w;
      up[i][j] = mv(o, X, flatUp ? -0.8f : -0.8f - h, Z);
      dn[i][j] = mv(o, X, flatUp ? 0.8f + h : 0.8f, Z);
    }
  }
  for (int i = 0; i < NU; i++) for (int j = 0; j < NV; j++) {
    bool tip = (i == 0 || i == NU - 1);
    uint16_t cU = tip ? C_WOOD : (flatUp ? C_LACQUER_H : C_LACQUER);
    if (flatUp && i >= NU / 2 - 1 && i <= NU / 2) cU = C_LACQUER_E;
    mf(up[i][j], up[i+1][j], up[i+1][j+1], up[i][j+1], cU);
    mf(dn[i][j], dn[i][j+1], dn[i+1][j+1], dn[i+1][j], tip ? C_WOOD_D : C_LACQUER_D);
  }
  for (int i = 0; i < NU; i++) {
    mf(up[i][0], up[i+1][0], dn[i+1][0], dn[i][0], C_LACQUER_D);
    mf(up[i][NV], dn[i][NV], dn[i+1][NV], up[i+1][NV], C_LACQUER_D);
  }
  for (int j = 0; j < NV; j++) {
    mf(up[0][j], dn[0][j], dn[0][j+1], up[0][j+1], C_WOOD);
    mf(up[NU][j], up[NU][j+1], dn[NU][j+1], dn[NU][j], C_WOOD);
  }
}

// 铜钱：外圆内方（乾隆通宝式），外郭 / 内郭 / 字口，黄铜包浆
static void addCoin(const ObjX& o, bool backUp) {
  const int N = 16;
  const float R = 15.0f, Q = 4.2f, G = R * 0.86f, J = Q * 1.55f;
  int tO[N], tG[N], tJ[N], tI[N], bO[N], bI[N];
  for (int i = 0; i < N; i++) {
    float a = 2.0f * PI_F * i / N, ca = cosf(a), sa = sinf(a);
    float m = max(fabsf(ca), fabsf(sa));
    tO[i] = mv(o, R*ca, -0.9f, R*sa);
    tG[i] = mv(o, G*ca, -0.9f, G*sa);
    tJ[i] = mv(o, J*ca/m, -0.9f, J*sa/m);
    tI[i] = mv(o, Q*ca/m, -0.9f, Q*sa/m);
    bO[i] = mv(o, R*ca, 0.9f, R*sa);
    bI[i] = mv(o, Q*ca/m, 0.9f, Q*sa/m);
  }
  uint16_t meat = backUp ? C_BRASS_H : C_BRASS;
  for (int i = 0; i < N; i++) {
    int j = (i + 1) % N;
    mf(tO[i], tO[j], tG[j], tG[i], C_BRASS_RIM);   // 外郭
    mf(tG[i], tG[j], tJ[j], tJ[i], meat);           // 钱面肉
    mf(tJ[i], tJ[j], tI[j], tI[i], C_BRASS_RIM);   // 内郭
    mf(bO[i], bI[i], bI[j], bO[j], C_BRASS_D);     // 背面
    mf(tO[i], bO[i], bO[j], tO[j], C_BRASS_D);     // 外厚边
  }
  if (!backUp) {                                    // 面文「乾隆通宝」直读，字口深陷
    const float d = (R + Q) / 2.0f;
    for (int q = 0; q < 4; q++) {
      float cx = (q == 2 ? d : (q == 3 ? -d : 0));
      float cz = (q == 0 ? -d : (q == 1 ? d : 0));
      int a = mv(o, cx-2.6f, -1.15f, cz-2.6f), b = mv(o, cx+2.6f, -1.15f, cz-2.6f),
          c = mv(o, cx+2.6f, -1.15f, cz+2.6f), e = mv(o, cx-2.6f, -1.15f, cz+2.6f);
      mf(a,b,c,e,C_INSCRIPT);
    }
  }
}

// 蓍草：大衍之数五十，其用四十有九；49 根干燥硬挺圆杆，四四数之、断口露髓
static void addYarrow(const ObjX& o, float t, int groupMode) {
  const int NS = 49;
  const float LEN = 52.0f, SP = 1.6f;
  for (int i = 0; i < NS; i++) {
    int g = i / 4;
    float side = (g % 2 == 0) ? -1.0f : 1.0f;
    float spread = (groupMode >= 1) ? 10.0f : 1.5f;
    float x = (i - (NS - 1) / 2.0f) * SP + side * spread * (groupMode >= 1 ? 1.0f : 0.2f);
    float sway = sinf(t * 5.0f + i * 0.45f) * (1.0f + (groupMode >= 2 ? 2.2f : 0.3f));
    float lift = (groupMode >= 2 && (g % 2 == 0)) ? -5.0f : 0.0f;
    float z0 = sway + (i % 4) * 1.3f;
    float z1 = z0 + sinf(t * 4.0f + i) * 1.6f;
    int a = mv(o, x-0.75f, lift-LEN/2, z0), b = mv(o, x+0.75f, lift-LEN/2, z0);
    int c = mv(o, x+0.75f, lift+LEN/2, z1), d = mv(o, x-0.75f, lift+LEN/2, z1);
    mf(a,b,c,d, i%7==0 ? C_STRAW : (i%3==0 ? C_STRAW_G : C_STRAW_M));
    int e = mv(o, x+0.75f, lift-LEN/2, z0+1.8f);
    int f = mv(o, x+0.75f, lift+LEN/2, z1+1.8f);
    mf(b,e,f,c,C_STRAW_D);
    int p0 = mv(o, x-0.75f, lift-LEN/2-1.4f, z0), p1 = mv(o, x+0.75f, lift-LEN/2-1.4f, z0);
    mf(p0,p1,b,a,C_PITH);
  }
}

// 线装《周易》：磁青书衣 + 米黄题签 + 竖排墨字 + 右缘四眼双线
static void addBook(const ObjX& o, float flip) {
  const float WX = 40.0f, WZ = 30.0f;
  int base[4] = { mv(o,-WX,2.0f,-WZ+6), mv(o,WX,2.0f,-WZ+6), mv(o,WX,2.0f,WZ-6), mv(o,-WX,2.0f,WZ-6) };
  mf(base[0],base[1],base[2],base[3],C_COVER);
  int lf[4] = { mv(o,-WX+2,0,-WZ+2), mv(o,-2,0,-WZ+2), mv(o,-2,0,WZ-2), mv(o,-WX+2,0,WZ-2) };
  mf(lf[0],lf[1],lf[2],lf[3],C_PAPER_D);
  int rf[4] = { mv(o,2,0,-WZ+2), mv(o,WX-2,0,-WZ+2), mv(o,WX-2,0,WZ-2), mv(o,2,0,WZ-2) };
  mf(rf[0],rf[1],rf[2],rf[3],C_PAPER);
  int lb[4] = { mv(o,-WX+8,-0.5f,-WZ+5), mv(o,-WX+16,-0.5f,-WZ+5),
                mv(o,-WX+16,-0.5f,WZ-5), mv(o,-WX+8,-0.5f,WZ-5) };
  mf(lb[0],lb[1],lb[2],lb[3],C_LABEL);
  for (int k = 0; k < 3; k++) {
    int a = mv(o,-WX+10.5f,-0.7f,-WZ+9+k*7), b = mv(o,-WX+13.5f,-0.7f,-WZ+9+k*7),
        c = mv(o,-WX+13.5f,-0.7f,-WZ+11+k*7), d = mv(o,-WX+10.5f,-0.7f,-WZ+11+k*7);
    mf(a,b,c,d,C_INK);
  }
  for (int col = 0; col < 4; col++) for (int row = 0; row < 5; row++) {
    float xx = WX - 8 - col*8, zz = -WZ + 7 + row*11;
    int a = mv(o,xx-2.2f,-0.6f,zz), b = mv(o,xx+2.2f,-0.6f,zz),
        c = mv(o,xx+2.2f,-0.6f,zz+1.2f), d = mv(o,xx-2.2f,-0.6f,zz+1.2f);
    mf(a,b,c,d,C_INK);
  }
  for (int k = 0; k < 4; k++) {
    float zz = -WZ + 6 + k*(2*WZ-12)/3.0f;
    int a = mv(o,WX-3,-0.8f,zz-0.9f), b = mv(o,WX+1,-0.8f,zz-0.9f),
        c = mv(o,WX+1,-0.8f,zz+0.9f), d = mv(o,WX-3,-0.8f,zz+0.9f);
    mf(a,b,c,d,C_THREAD);
  }
  if (flip > 0.001f) {
    float a = PI_F * min(1.0f, flip), xx = WX - 2;
    int p[4];
    p[0] = mv(o,2,-1.2f,-WZ+2);
    p[1] = mv(o,2+xx*cosf(a),-1.2f-4.0f*sinf(a),-WZ+2+xx*sinf(a));
    p[2] = mv(o,2+xx*cosf(a),-1.2f-4.0f*sinf(a),WZ-2+xx*sinf(a));
    p[3] = mv(o,2,-1.2f,WZ-2);
    mf(p[0],p[1],p[2],p[3],C_PAPER);
  }
}

// 梅花易数：竹木数牌（薄板，正面朱砂爻线），本于邵雍先天八卦数
static void addTile(const ObjX& o, float cx, float cy, float cz, float S, uint8_t code) {
  const float T = 2.2f;
  int v[8];
  v[0]=mv(o,cx-S,cy-S,cz-T); v[1]=mv(o,cx+S,cy-S,cz-T);
  v[2]=mv(o,cx+S,cy+S,cz-T); v[3]=mv(o,cx-S,cy+S,cz-T);
  v[4]=mv(o,cx-S,cy-S,cz+T); v[5]=mv(o,cx+S,cy-S,cz+T);
  v[6]=mv(o,cx+S,cy+S,cz+T); v[7]=mv(o,cx-S,cy+S,cz+T);
  mf(v[0],v[1],v[2],v[3],C_BAMBOO); mf(v[4],v[5],v[6],v[7],C_BAMBOO_D);
  mf(v[0],v[1],v[5],v[4],C_BAMBOO_H); mf(v[3],v[2],v[6],v[7],C_BAMBOO_D);
  mf(v[0],v[3],v[7],v[4],C_BAMBOO_D); mf(v[1],v[2],v[6],v[5],C_BAMBOO_H);
  for (int k = 0; k < 3; k++) {
    float y = cy + (2-k)*S*0.55f;
    if (triBits(code,k)) {
      mf(mv(o,cx-S*0.7f,y-1.3f,cz-T-0.2f), mv(o,cx+S*0.7f,y-1.3f,cz-T-0.2f),
         mv(o,cx+S*0.7f,y+1.3f,cz-T-0.2f), mv(o,cx-S*0.7f,y+1.3f,cz-T-0.2f), C_CINNABAR);
    } else {
      for (int q = 0; q < 2; q++) {
        float x0 = q ? S*0.16f : -S*0.7f, x1 = q ? S*0.7f : -S*0.16f;
        mf(mv(o,x0,y-1.3f,cz-T-0.2f), mv(o,x1,y-1.3f,cz-T-0.2f),
           mv(o,x1,y+1.3f,cz-T-0.2f), mv(o,x0,y+1.3f,cz-T-0.2f), C_CINNABAR);
      }
    }
  }
}
static void addTrigram(const ObjX& o, float cy, uint8_t code, uint16_t col) {
  float W = 34.0f, H = 3.4f;
  for (int k = 0; k < 3; k++) {
    float y = cy + (2 - k) * 6.5f;
    if (triBits(code, k)) {
      int a = mv(o, -W/2, y-H/2, 0), b = mv(o, W/2, y-H/2, 0),
          c = mv(o, W/2, y+H/2, 0), d = mv(o, -W/2, y+H/2, 0);
      mf(a,b,c,d,col);
    } else {
      for (int q = 0; q < 2; q++) {
        float x0 = q == 0 ? -W/2 : 4.0f, x1 = q == 0 ? -4.0f : W/2;
        int a = mv(o,x0,y-H/2,0), b = mv(o,x1,y-H/2,0),
            c = mv(o,x1,y+H/2,0), d = mv(o,x0,y+H/2,0);
        mf(a,b,c,d,col);
      }
    }
  }
}

// ---------------- 75% 舞台 / 动画场景 ----------------
// 主图案严格居中于 180x180 (75% 屏幕) 框内；各场景按实测包围盒定标定系数
static const float FIT[5] = {1.45f, 1.85f, 1.50f, 1.75f, 1.92f};
#define SMALL_FIT 0.42f
static float gScene = 1.0f;
static float ease(float x) { return x < 0 ? 0 : (x > 1 ? 1 : x * x * (3 - 2 * x)); }

static void sceneJiao(float p) {
  float land = ease((p - 0.72f) / 0.28f);
  float jump = sinf(PI_F * min(1.0f, p / 0.78f)) * 44.0f;
  for (int k = 0; k < 2; k++) {
    Obj o;
    o.yaw   = (1 - land) * (p * 9.0f * (k ? -1 : 1)) + land * (k ? 0.42f : -0.34f);
    o.pitch = (1 - land) * (p * 7.0f * (k ? 1 : -1)) + land * 0.18f;
    o.roll  = (1 - land) * (p * 5.0f * (k ? 1 : -1));
    o.tx = ((k ? 24.0f : -24.0f) + (1 - land) * sinf(p * 7.0f + k) * 5.0f) * gScene;
    o.ty = ((k ? 16.0f : -16.0f) - jump) * gScene;
    o.tz = (k ? 12.0f : -12.0f) * gScene;
    addJiao(ox(o), C.jiaoFace[k] == 1);
  }
}
static void sceneCoins(float p) {
  float land = ease((p - 0.70f) / 0.30f);
  float jump = sinf(PI_F * min(1.0f, p / 0.76f)) * 42.0f;
  for (int k = 0; k < 3; k++) {
    Obj o;
    o.yaw   = (1 - land) * p * 8.0f + land * (k - 1) * 0.30f;
    o.pitch = (1 - land) * (p * 13.0f + k * 1.1f) + land * (3.0f * PI_F);
    o.roll  = (1 - land) * (p * 6.0f * (k % 2 ? -1 : 1));
    o.tx = ((k - 1) * 30.0f + (1 - land) * sinf(p * 9.0f + k * 2) * 5.0f) * gScene;
    o.ty = ((k == 1 ? -15.0f : 9.0f) - jump) * gScene;
    o.tz = ((k - 1) * 8.0f) * gScene;
    addCoin(ox(o), C.coins[15 + k] == 1);
  }
}
static void sceneMeihua(float p) {
  float land = ease((p - 0.62f) / 0.38f);
  float spin = (1 - land) * p * 11.0f;
  for (int k = 0; k < 2; k++) {
    Obj o;
    o.yaw = spin * (k ? -1 : 1) + land * 0.42f;
    o.pitch = spin * 0.7f + land * 0.24f;
    o.roll = 0;
    o.tx = (k ? 44.0f : -44.0f) * gScene;
    o.ty = (-sinf(PI_F * min(1.0f, p / 0.7f)) * 30.0f - 4.0f) * gScene;
    o.tz = 0;
    addTile(ox(o), 0, 0, 0, 14.0f, k ? codeOf(C.yao,3) : codeOf(C.yao,0));
  }
  if (land > 0.45f) {
    Obj q = {0, 0, 0, 0, 0, 0};
    addTrigram(ox(q), -12, codeOf(C.yao, 0), C_CINNABAR);
    addTrigram(ox(q),  14, codeOf(C.yao, 3), C_INK);
  }
}
static void sceneYarrow(float p) {
  Obj o;
  o.yaw = 0.20f + sinf(p * 3.0f) * 0.10f; o.pitch = -0.12f; o.roll = 0;
  o.tx = 0; o.ty = 3.0f * gScene; o.tz = 0;
  int gm = p < 0.32f ? 0 : (p < 0.66f ? 1 : 2);
  addYarrow(ox(o), p, gm);
}
static void sceneBook(float p) {
  Obj o;
  o.yaw = -0.24f; o.pitch = 0.30f + sinf(p * 2.0f) * 0.04f; o.roll = 0;
  o.tx = 0; o.ty = -5.0f * gScene; o.tz = 0;
  addBook(ox(o), ease((p - 0.18f) / 0.68f));
}
static void drawScene(float p, bool small, float yShift = 0.0f) {
  gScale = FIT[C.method] * (small ? SMALL_FIT : 1.0f);
  gScene = gScale;
  gYShift = yShift;
  nv = 0; nf = 0;
  switch (C.method) {
    case 0: sceneJiao(p); break;
    case 1: sceneCoins(p); break;
    case 2: sceneMeihua(p); break;
    case 3: sceneYarrow(p); break;
    default: sceneBook(p); break;
  }
  renderMesh();
  gScale = 1.0f; gScene = 1.0f; gYShift = 0.0f;
}

// ---------------- 卦象（立体爻线） ----------------
static void drawHexagram(const uint8_t* yao, const uint8_t* chg, int top, int step, int W) {
  for (int k = 0; k < 6; k++) {                        // k=0 初爻在最下
    int y = top + (5 - k) * step;
    bool yang = yao[k] != 0, moving = chg && chg[k];
    int H = max(3, (int)(step * 0.42f)), x0 = STAGE_CX - W / 2;
    uint16_t body = moving ? C_AMBER : (yang ? C_WHITE : C_BRIGHT);
    uint16_t sh = shadeCol(body, 0.30f), hi = shadeCol(body, 1.0f);
    auto one = [&](int a, int b) {
      fillrect(fb, a, y + 1, b + 1, y + H + 1, sh);
      fillrect(fb, a, y, b, y + H, body);
      hline(fb, a, b, y, hi);
    };
    if (yang) one(x0, x0 + W);
    else { int gap = W / 6; one(x0, x0 + W / 2 - gap); one(x0 + W / 2 + gap, x0 + W); }
    if (moving) { px(fb, x0 + W + 6, y + H / 2, C_AMBER); px(fb, x0 + W + 7, y + H / 2, C_AMBER); }
  }
}

// ---------------- HUD / 文字 ----------------
static void setNotice(const char* s) {
  strncpy(notice, s, sizeof(notice) - 1); notice[sizeof(notice) - 1] = 0; noticeMs = millis();
}
static void drawHeader() {
  cnCenter(fb, 3, METHODS[C.method], C_WHITE, 1);
  hline(fb, 12, 227, 22, C_CYAN);
  text5(fb, 6, 4, "BU", C_CYAN, 1);
  char b[12]; snprintf(b, sizeof(b), "%s", METHODS_EN[C.method]);
  text5(fb, 240 - (int)strlen(b) * 6 - 6, 4, b, C_DIM, 1);
}
static void drawIdle(uint32_t ms) {
  float p = (ms % 9000) / 9000.0f;
  drawScene(p * 0.16f, false);
  cnCenter(fb, 184, "卜", C_AMBER, 2);
  cnCenter(fb, 218, "请选方式", C_WHITE, 1);
}
static void drawCasting(uint32_t t) {
  float p = (float)t / CAST_MS;
  if (p > 1) p = 1;
  drawScene(p, false);
  cnCenter(fb, 210, "起卦中", C_AMBER, 1);
  // 进度条
  int w = (int)(160 * p);
  hline(fb, STAGE_CX - 80, STAGE_CX - 80 + w, 232, C_CYAN);
}
static void drawShow(uint32_t ms) {
  float p = (ms % 14000) / 14000.0f;
  drawScene(p * 0.12f, true, -52.0f);
  // 结果短语
  char tmp[24];
  if (C.method == 0) snprintf(tmp, sizeof(tmp), "%s", JIAO_CN[C.jiao]);
  else if (C.method == 4) snprintf(tmp, sizeof(tmp), "%s", ANS_SHORT[C.ans]);
  else if (C.method == 2) snprintf(tmp, sizeof(tmp), "上%d 下%d 动%d", C.mh[0], C.mh[1], C.mh[2]);
  else if (C.method == 3) snprintf(tmp, sizeof(tmp), "策 %d%d%d%d%d%d", C.yarrow[0], C.yarrow[1],
                                    C.yarrow[2], C.yarrow[3], C.yarrow[4], C.yarrow[5]);
  else snprintf(tmp, sizeof(tmp), "六摇三钱");
  cnCenter(fb, 96, tmp, C_AMBER, 1);
  // 六爻卦象
  drawHexagram(C.yao, C.chg, 114, 9, 76);
  // 卦名 / 序号 / 简断（都在卦象下方，棱镜里字正、位置正确）
  cnCenter(fb, 166, HEX_NAMES[C.gua], C_WHITE, 1);
  char no[16]; snprintf(no, sizeof(no), "NO.%02d", C.gua + 1);
  enCenter(fb, 184, no, C_CYAN, 2);
  cnCenter(fb, 202, HEX_DUAN[C.gua], C_AMBER, 1);
  // 有动爻时给出之卦
  if (C.zhi != C.gua) {
    char z[16]; snprintf(z, sizeof(z), "->%02d", C.zhi + 1);
    text5(fb, 196, 164, z, C_BRIGHT, 1);
  }
}

// ---------------- 分棱镜成像补偿 ----------------
static uint8_t xLut[TFT_W];
static int16_t yLut[TFT_H];
static uint16_t* frameOut() {
  bool mx = (flipMode == 1 || flipMode == 2);
  bool my = (flipMode == 2 || flipMode == 3);
  for (int x = 0; x < TFT_W; x++) xLut[x] = mx ? (TFT_W - 1 - x) : x;
  const int Cc = (TFT_H - 1) / 2;
  for (int y = 0; y < TFT_H; y++) {
    int s = my ? (TFT_H - 1 - y) : y;
    long v = Cc + (long)(s - Cc) * 100L / prismWarp - prismShift;
    yLut[y] = (v < 0 || v >= TFT_H) ? -1 : (int16_t)v;
  }
  for (int y = 0; y < TFT_H; y++) {
    uint16_t* d = pushBuf + y * TFT_W;
    int sy = yLut[y];
    if (sy < 0) { memset(d, 0, TFT_W * sizeof(uint16_t)); continue; }
    const uint16_t* s = fb + sy * TFT_W;
    for (int x = 0; x < TFT_W; x++) d[x] = __builtin_bswap16(s[xLut[x]]);
  }
  return pushBuf;
}

static void render(uint32_t ms) {
  memset(fb, 0, FB_SIZE * sizeof(uint16_t));       // 纯黑 = 棱镜里透明
  drawHeader();
  if (C.phase == PH_IDLE) drawIdle(ms);
  else if (C.phase == PH_CAST) drawCasting(ms - C.startMs);
  else drawShow(ms);
  if (notice[0] && ms - noticeMs < 1200) {
    char d[20]; snprintf(d, sizeof(d), "%s", notice);
    enCenter(fb, 40, d, C_AMBER, 1);
  }
}

// ---------------- HTTP ----------------
static void handleRoot() { server.send(200, "text/html; charset=utf-8", WEB_HTML); }
static void handleStatus() {
  char buf[320];
  snprintf(buf, sizeof(buf),
           "{\"m\":%d,\"ph\":%d,\"seed\":%lu,\"t\":%lu,\"gua\":%d,\"zhi\":%d,"
           "\"jiao\":%d,\"ans\":%d,\"flip\":%d,\"warp\":%d,\"shift\":%d,\"fps\":%d}",
           (int)C.method, (int)C.phase, (unsigned long)C.seed,
           (unsigned long)(millis() - C.startMs), (int)C.gua, (int)C.zhi,
           (int)C.jiao, (int)C.ans, (int)flipMode, (int)prismWarp,
           (int)prismShift, fpsValue);
  server.send(200, "application/json", buf);
}
static void doCast(int m, uint32_t seed) {
  if (m < 0 || m > 4) return;
  C.method = (uint8_t)m;
  C.seed = seed ? seed : (uint32_t)esp_random();
  C.phase = PH_CAST;
  C.startMs = millis();
  computeCast(C);
  setNotice("CASTING");
}
static void handleAction() {
  String act = server.arg("act");
  if (act == "cast" || act == "again") {
    int m = (act == "again") ? C.method : server.arg("m").toInt();
    uint32_t s = (uint32_t)server.arg("seed").toInt();
    doCast(m, s);
  } else if (act == "method") {
    int id = server.arg("id").toInt();
    if (id < 0 || id > 4) { server.send(400, "text/plain", "bad id"); return; }
    C.method = id; C.phase = PH_IDLE; C.startMs = millis();
    char b[20]; snprintf(b, sizeof(b), "%s", METHODS_EN[id]); setNotice(b);
  } else if (act == "flip") {
    flipMode = (uint8_t)constrain(server.arg("v").toInt(), 0, 3);
    setNotice("FLIP SET");
  } else if (act == "warp") {
    prismWarp = (uint8_t)constrain(server.arg("v").toInt(), 100, 220);
    setNotice("WARP SET");
  } else if (act == "shift") {
    prismShift = (int8_t)constrain(server.arg("v").toInt(), -60, 60);
    setNotice("SHIFT SET");
  } else if (act == "cal") {
    flipMode = 1; prismWarp = 100; prismShift = 0;
    setNotice("PRISM RESET");
  } else { server.send(400, "text/plain", "unknown act"); return; }
  server.send(200, "text/plain", "ok");
}

// ---------------- 入口 ----------------
void setup() {
  Serial.begin(115200);
  pinMode(PIN_BOOT, INPUT_PULLUP);
  SPI.begin(TFT_SCLK, -1, TFT_MOSI, TFT_CS);
  tft.init(TFT_W, TFT_H, SPI_MODE0);
  tft.setSPISpeed(TFT_SPI_SPEED);
  tft.setRotation(TFT_ROTATION);
  tft.fillScreen(ST77XX_BLACK);

  fb = (uint16_t*)heap_caps_malloc(FB_SIZE * sizeof(uint16_t), MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  if (!fb) fb = (uint16_t*)heap_caps_malloc(FB_SIZE * sizeof(uint16_t), MALLOC_CAP_SPIRAM);
  pushBuf = (uint16_t*)heap_caps_malloc(FB_SIZE * sizeof(uint16_t), MALLOC_CAP_SPIRAM);
  if (!fb || !pushBuf) { Serial.println("FRAMEBUFFER ALLOC FAILED"); while (1) delay(1000); }

  memset(&C, 0, sizeof(C));
  C.phase = PH_IDLE; C.startMs = millis();
  computeCast(C);

  Serial.printf("prism imaging: flip=%d (1 = horizontal mirror), warp=%d%%, shift=%d\n",
                (int)flipMode, (int)prismWarp, (int)prismShift);
  Serial.println("pixel format: fb little-endian RGB565 -> frameOut() bswap16 -> SPI.writeBytes()");
  Serial.println("V1.1: standard artifacts / Zhouyi classic answers / 75% centered stage");
  Serial.printf("3D mesh: MAXV=%d MAXF=%d, free heap %u, free psram %u\n", MAXV, MAXF,
                (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL),
                (unsigned)heap_caps_get_free_size(MALLOC_CAP_SPIRAM));

  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID);
  server.on("/", handleRoot);
  server.on("/a", handleAction);
  server.on("/s", handleStatus);
  server.begin();
  Serial.print("AP IP: "); Serial.println(WiFi.softAPIP());
  Serial.println("Divination ready: http://192.168.4.1");
}

static uint32_t lastFrameMs = 0;
static bool prevBoot = false;

void loop() {
  server.handleClient();
  uint32_t ms = millis();
  lastFrameMs = ms;

  if (C.phase == PH_CAST && ms - C.startMs >= CAST_MS) {
    C.phase = PH_SHOW; C.startMs = ms;
  }

  bool boot = digitalRead(PIN_BOOT) == LOW;
  static uint32_t bootDown = 0;
  if (boot && !prevBoot) bootDown = ms;
  if (!boot && prevBoot) {
    if (ms - bootDown < 1000) doCast(C.method, 0);
    else { C.method = (C.method + 1) % 5; C.phase = PH_IDLE; C.startMs = ms; }
  }
  prevBoot = boot;

  render(ms);
  tft.startWrite();
  tft.setAddrWindow(0, 0, TFT_W, TFT_H);
  tft.writePixels(frameOut(), (uint32_t)FB_SIZE, true, true);
  tft.endWrite();

  fpsCount++;
  if (ms - fpsMs >= 1000) { fpsValue = fpsCount; fpsCount = 0; fpsMs = ms; }
  uint32_t used = millis() - ms;
  if (used < FRAME_MS) delay(FRAME_MS - used);
}
