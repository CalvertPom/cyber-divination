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
// 器物配色按标准实物复刻（sRGB 近似值 -> 5/6/5）：
//   筊杯朱漆 #A3241B / 木胎 #C9A26A（国立台湾历史博物馆「木製筊杯組」著录）
//   乾隆通宝黄铜 #C9A24B / 字口 #5A3F1C；蓍草 #B49457（干燥茎黄褐）
//   明清线装书磁青书衣 #27406E + 米黄题签 #E8D9B0 + 内页 #EFE6D0
#define RGB565(r,g,b) ((uint16_t)(((r)<<11)|((g)<<5)|(b)))
#define C_BLACK     RGB565(0,0,0)
#define C_CYAN      RGB565(6,40,50)
#define C_BRIGHT    RGB565(14,56,62)
#define C_WHITE     RGB565(31,63,31)
#define C_AMBER     RGB565(31,40,8)
#define C_DIM       RGB565(3,14,20)

// 朱漆筊杯：新月形、中央圆凸两端尖椎、平面为阳凸面为阴、尖端漆面磨露木胎
#define C_LACQUER   RGB565(20,9,3)      // #A3241B 朱漆主体
#define C_LACQUER_H RGB565(24,17,6)     // #C8462F 朱漆高光
#define C_LACQUER_D RGB565(13,5,2)      // #6E1611 背光暗部
#define C_LACQUER_E RGB565(26,22,7)     // #D95A3C 尖端受光
#define C_WOOD      RGB565(24,40,13)    // #C9A26A 露出的木胎
#define C_WOOD_D    RGB565(19,30,9)     // #9C7A4A 木胎暗

// 黄铜方孔圆钱（乾隆通宝式）：外圆内方、内外郭、字口深陷
#define C_BRASS     RGB565(24,40,9)     // #C9A24B 黄铜亮面
#define C_BRASS_H   RGB565(28,48,14)    // #E0C070 包浆高光
#define C_BRASS_D   RGB565(17,25,5)     // #8A6428 暗部
#define C_BRASS_RIM RGB565(26,44,10)    // 外郭/内郭
#define C_INSCRIPT  RGB565(11,16,3)     // #5A3F1C 字口

// 蓍草干燥茎：细直硬挺圆杆，黄褐为主、夹灰青、断口露髓
#define C_STRAW     RGB565(26,47,17)    // #D6BE8A 亮面
#define C_STRAW_M   RGB565(22,37,11)    // #B49457 主体
#define C_STRAW_D   RGB565(15,24,6)     // #7C6034 暗部
#define C_STRAW_G   RGB565(21,42,15)    // #A8AB7E 泛青
#define C_PITH      RGB565(29,57,24)    // #EFE4C6 断口髓心

// 线装《周易》：磁青书衣、米黄题签、墨字、米黄纸页、白丝线四眼订
#define C_COVER     RGB565(5,16,13)     // #27406E 磁青书衣
#define C_COVER_D   RGB565(3,10,9)      // #1B2A4A 暗部
#define C_COVER_H   RGB565(7,22,17)     // #3A5A8C 受光
#define C_LABEL     RGB565(28,54,22)    // #E8D9B0 题签纸
#define C_INK       RGB565(5,9,4)       // #2A241E 题签墨字
#define C_PAPER     RGB565(29,57,26)    // #EFE6D0 内页
#define C_PAPER_D   RGB565(25,45,17)    // #C9B48A 老化纸边
#define C_THREAD    RGB565(28,56,26)    // #E6E1D2 装订丝线

// 梅花易数：竹木数牌 + 朱砂数字 / 先天八卦数（乾一…坤八）
#define C_BAMBOO    RGB565(22,37,11)
#define C_BAMBOO_H  RGB565(26,47,17)
#define C_BAMBOO_D  RGB565(15,24,6)
#define C_CINNABAR  RGB565(20,9,3)

// 75% 舞台：240x240 屏幕居中 180x180 区域 (30,30)-(210,210)
#define STAGE_CX   120
#define STAGE_CY   120
#define STAGE_BOX  180
#define CAST_MS    2200      // 3D 起卦动作时长
