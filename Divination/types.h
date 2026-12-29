#pragma once
#include <stdint.h>
// 类型集中放在头文件：Arduino 的 .ino 自动原型生成会把函数原型插到 include 之后，
// 若 struct 定义在 .ino 里，原型处的类型尚未声明，会导致 "does not name a type"。

enum { PH_IDLE = 0, PH_CAST = 1, PH_SHOW = 2 };

struct Cast {
  uint8_t  method;
  uint8_t  phase;
  uint32_t seed;
  uint32_t startMs;
  uint8_t  yao[6];       // 本卦六爻，阴=0 阳=1，yao[0]=初爻
  uint8_t  chg[6];       // 动爻标记
  uint8_t  gua;          // 本卦 0..63（周易序 - 1）
  uint8_t  zhi;          // 之卦（无动爻 == gua）
  uint8_t  jiao;         // 筊相 0 阴筊 1 圣筊 2 笑筊
  uint8_t  jiaoFace[2];  // 两片朝向 1=平面朝上 0=凸面朝上
  uint8_t  ans;          // 答案之书索引
  uint8_t  mh[3];        // 梅花：上卦数、下卦数、动爻数
  uint8_t  coins[18];    // 金钱卦 6 摇 x 3 枚，1=背
  uint8_t  yarrow[6];    // 大衍每爻策数 9/8/7/6
};

// 3D 引擎：X 右、Y 下、Z 远
struct V3 { float x, y, z; };
struct Face { int16_t v[4]; uint8_t n; uint16_t col; float depth; };
struct Obj { float yaw, pitch, roll, tx, ty, tz; };
struct ObjX { float cy, sy, cp, sp, cr, sr, tx, ty, tz; };
