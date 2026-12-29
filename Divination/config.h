#pragma once
#include <Arduino.h>

// 卜 · 3D 卜卦台 —— 与既有赛博鱼缸 / 一起捉水母 / 星球 完全一致的接线
#define TFT_SCLK   12
#define TFT_MOSI   11
#define TFT_DC      9
#define TFT_RST     8
#define TFT_CS     10
#define TFT_BL     -1        // BL 接 3V3 常亮
#define PIN_BOOT    0

#define TFT_W      240
#define TFT_H      240
#define TFT_ROTATION 0
#define TFT_SPI_SPEED 40000000
#define FRAME_MS      40     // 25 FPS

#define AP_SSID "Divination"

// RGB565：用 RGB(r,g,b) 宏直接给 0..31/0..63/0..31 的分量，避免手算十六进制出错
#define RGB565(r,g,b) ((uint16_t)(((r)<<11)|((g)<<5)|(b)))
#define C_BLACK     RGB565(0,0,0)
#define C_CYAN      RGB565(6,40,50)
#define C_BRIGHT    RGB565(14,56,62)
#define C_WHITE     RGB565(31,63,31)
#define C_AMBER     RGB565(31,40,8)
#define C_GOLD      RGB565(30,44,14)
#define C_GOLD_D    RGB565(17,27,7)
#define C_COPPER    RGB565(12,30,17)
#define C_WOOD      RGB565(24,12,4)
#define C_WOOD_L    RGB565(30,22,8)
#define C_PAPER     RGB565(44,42,33)
#define C_PAPER_D   RGB565(28,26,20)
#define C_COVER     RGB565(14,9,5)
#define C_STRAW     RGB565(25,34,12)
#define C_STRAW_D   RGB565(14,20,7)
#define C_DIM       RGB565(3,14,20)

#define STAGE_CX   120
#define STAGE_CY   106
#define CAST_MS    2200      // 3D 起卦动作时长
