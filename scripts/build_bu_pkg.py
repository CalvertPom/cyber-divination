# -*- coding: utf-8 -*-
"""组装 E:\\单片机项目\\卜 交付目录与一键包 zip。"""
import hashlib
import os
import shutil
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(ROOT)
DEST = r"E:\单片机项目\卜"
PKG = os.path.join(DEST, "卜-一键包")
REF = r"E:\单片机项目\一起捉水母\一起捉水母-一键包"
BUILD = os.path.join(WS, "build_bu")
SRC = os.path.join(ROOT, "Divination")


def w(path, text, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = text.encode(enc)
    if enc.lower() in ("gbk", "cp936", "gb2312"):
        data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    open(path, "wb").write(data)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def cp(a, b):
    os.makedirs(os.path.dirname(b), exist_ok=True)
    shutil.copyfile(a, b)


# ---------- 目录 ----------
for d in (DEST, PKG, os.path.join(PKG, "firmware"), os.path.join(PKG, "源码"),
          os.path.join(PKG, "界面图"), os.path.join(PKG, "工具下载"), os.path.join(DEST, "界面图")):
    os.makedirs(d, exist_ok=True)

# ---------- 固件 ----------
merged = os.path.join(BUILD, "Divination.ino.merged.bin")
cp(merged, os.path.join(PKG, "divination-merged-16MB.bin"))
FOUR = [("bootloader.bin", "Divination.ino.bootloader.bin", "0x0"),
        ("partitions.bin", "Divination.ino.partitions.bin", "0x8000"),
        ("boot_app0.bin", os.path.join(REF, "firmware", "boot_app0.bin"), "0xe000"),
        ("divination.bin", "Divination.ino.bin", "0x10000")]
lines = []
for out, src, addr in FOUR:
    a = src if os.path.isabs(src) else os.path.join(BUILD, src)
    cp(a, os.path.join(PKG, "firmware", out))
    lines.append("%s  %s  (%s)" % (sha(os.path.join(PKG, "firmware", out)), out, addr))
lines.append("%s  divination-merged-16MB.bin  (0x0)" % sha(os.path.join(PKG, "divination-merged-16MB.bin")))
w(os.path.join(PKG, "firmware", "SHA256SUMS.txt"), "\n".join(lines) + "\n")

w(os.path.join(PKG, "firmware", "烧录地址与设置.txt"), """卜 · 3D 卜卦台  四段固件烧录说明
================================
芯片：ESP32-S3 / Flash 16MB / SPI MODE DIO / SPI SPEED 80MHz
工具：Flash Download Tool 3.9.11（工具下载/ 里有官方与镜像地址）
模式：Develop（不是 Factory）

地址        文件
0x0         bootloader.bin
0x8000      partitions.bin
0xe000      boot_app0.bin
0x10000     divination.bin

四行全部勾选，波特率可用 460800，COM 口按设备管理器里的填。
也可以只勾第一行、文件换成上一级目录的 divination-merged-16MB.bin（地址 0x0），
与一键烧录.bat 完全等价，二选一即可，不要两种都烧。

SHA256SUMS.txt 可核对固件完整性。
""", "gbk")

# ---------- 工具 ----------
cp(os.path.join(WS, "cyber-jellyfish", "firmware", "esptool.exe"), os.path.join(PKG, "esptool.exe"))
if os.path.isdir(os.path.join(REF, "工具下载")):
    for fn in os.listdir(os.path.join(REF, "工具下载")):
        cp(os.path.join(REF, "工具下载", fn), os.path.join(PKG, "工具下载", fn))

# ---------- 一键烧录 bat（GBK + CRLF + chcp 936 + %~dp0） ----------
w(os.path.join(PKG, "一键烧录.bat"), """@echo off
chcp 936 >nul 2>nul
setlocal
title 卜 Divination - 一键烧录
echo ============================================
echo   卜 · 3D 卜卦台  一键烧录
echo   ESP32-S3-N16R8 + ST7789 240x240
echo ============================================
echo.
set "PORT=COM3"
set /p "PORT=请输入板子的 COM 口（直接回车用 COM3）："
echo.
echo [1/1] 正在烧录整片 16MB 镜像到 %PORT%，约 1 分钟……
"%~dp0esptool.exe" --chip esp32s3 --port %PORT% --baud 460800 --before default_reset --after hard_reset write_flash --flash_mode dio --flash_size 16MB --flash_freq 80m 0x0 "%~dp0divination-merged-16MB.bin"
if errorlevel 1 (
  echo.
  echo [失败] 烧录没成功：确认板子插好、用的是能传数据的 Type-C 线、COM 口填对了。
  pause
  exit /b 1
)
echo.
echo 完成！板子重启后：
echo   手机连 WiFi 热点 Divination（无密码）
echo   浏览器打开 http://192.168.4.1
echo   选 掷杯筊 / 六爻金钱卦 / 梅花易数 / 蓍草大衍筮法 / 答案之书
echo   点「抽」看 3D 动作、结果与卦象；手机另有卦辞详解与经典出处
echo   默认整帧水平镜像补偿，字在分棱镜里看是正的
echo   BOOT 键：短按直接起一卦，长按换下一种起卦法
echo.
pause
""", "gbk")

w(os.path.join(PKG, "先看我.txt"), """卜 · 3D 卜卦台  一键包
================================

【最省事】双击「一键烧录.bat」，输入板子的 COM 口（直接回车用 COM3），
等出现 Hash of data verified 就好了，不用装任何东西。

【烧录完怎么玩】
1. 板子重启后屏幕是纯黑背景（透过分棱镜就是透明），中央悬浮一件会动的
   3D 器物（按标准实物形制与配色复刻，居中占屏幕 75%），下方是「卜 / 请选方式」。
2. 手机 WiFi 连热点 Divination（无密码），提示无互联网时选「保持连接」。
3. 浏览器打开 http://192.168.4.1
4. 选起卦法：掷杯筊 / 六爻金钱卦 / 梅花易数 / 蓍草大衍筮法 / 答案之书，
   点「抽 · 起卦」。板子播放对应 3D 动作（抛杯筊、摇铜钱、数起卦、
   分蓍草、翻书页），2.2 秒后定格结果与六爻卦象；手机 canvas 同步显示
   同一套画面。
5. 手机比板子多显示：卦辞、卦象构成（上下卦）、动爻、之卦、白话详解、
   《周易》经典依据与权威注本，以及本次起卦的完整记录。
   答案之书按线装《周易》复刻，24 句答案全部出自《周易》经传并标注出处。
6. 「PRISM IMAGING / 分棱镜成像」默认「水平镜像 ★」：一次反射式棱镜做
   左右（水平）镜像（不是 180 度旋转、也不是上下镜像），板子已做整帧
   水平镜像补偿，透过棱镜看到的字是正的、卦名与简断在卦象下方。
   若棱镜装法不同，在这里换 不翻转 / 180 度 / 垂直镜像。
7. 斜着看棱镜会压扁字、像会偏位：用「PRISM CALIBRATION / 棱镜几何校准」
   的垂直拉伸与画面上下两条滑杆实时调；「恢复默认校准」一键还原。
8. 板子 BOOT 键：短按直接起一卦，长按换下一种起卦法。

【其它】
· 想用官方图形工具：看 firmware/烧录地址与设置.txt 和《卜-从买到玩.html》第 5 节。
· 界面图/ 里有五种起卦法的 3D 动作与结果实际画面、LCD 水平镜像原始输出对照、
  成像对照、总览与手机控制台示意、网页离线预览。
· 源码/ 里是完整 Arduino 工程、64 卦数据、字模与各生成脚本（含 V1.1 三端同构补丁）。
· 包可以解压到任何路径（中文、带空格都行），bat 不会乱码。

卜卦为传统文化娱乐与 3D 显示演示，请勿据此作重大决定。

硬件：ESP32-S3-N16R8（16MB Flash + 8MB PSRAM）+ ST7789 240x240 1.54 寸屏
接线：SCK=12 MOSI=11 CS=10 DC=9 RST=8 BL/VCC=3V3 GND=GND
""", "gbk")

# ---------- 界面图 ----------
for fn in os.listdir(os.path.join(DEST, "界面图")):
    cp(os.path.join(DEST, "界面图", fn), os.path.join(PKG, "界面图", fn))

# ---------- 源码 ----------
for fn in os.listdir(SRC):
    if fn.endswith((".ino", ".h")):
        cp(os.path.join(SRC, fn), os.path.join(PKG, "源码", fn))
for fn in ("gen_hex.py", "gen_font.py", "inject_hex.py", "gen_bu_preview.py",
           "gen_bu_ui.py", "gen_bu_doc.py", "build_bu_pkg.py", "build_bu_repo.py",
           "patch_v11.py", "push_bu_repo.py"):
    p = os.path.join(ROOT, fn)
    if os.path.exists(p): cp(p, os.path.join(PKG, "源码", fn))
w(os.path.join(PKG, "源码", "编译烧录说明.txt"), """卜 · 3D 卜卦台  源码编译说明
================================
环境：Arduino-ESP32 3.2.1-cn（esp32:esp32 板卡包），Arduino CLI 或 Arduino IDE 均可。
板卡：ESP32S3 Dev Module
参数：Flash Size=16MB(128Mb) / PSRAM=OPI PSRAM / Partition Scheme=Huge APP
接线：SCK=12 MOSI=11 CS=10 DC=9 RST=8 BL=-1（接 3V3 常亮）

Arduino CLI 命令（在含 tools/arduino-cli.exe 的工作区执行）：
tools\\arduino-cli.exe compile --fqbn "esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi,PartitionScheme=huge_app" --libraries "C:/Users/Administrator/AppData/Local/Arduino15/libraries" --build-path build_bu cyber-bu/Divination

合并镜像在 build_bu/Divination.ino.merged.bin，用 esptool 写 0x0：
esptool.exe --chip esp32s3 --port COM3 --baud 460800 --before default_reset --after hard_reset write_flash --flash_mode dio --flash_size 16MB --flash_freq 80m 0x0 Divination.ino.merged.bin

生成脚本（Python 3 + Pillow）：
  gen_hex.py        -> Divination/hexagrams.h（64 卦：卦名/上下卦/卦辞/简断/详解/查表）与 hexdata.js
  gen_font.py       -> font_ascii.h（5x7）、font_cn.h（16x16 中文点阵）
  inject_hex.py     -> 把 hexdata.js 注入 web.h 的 WEBHEX 块，手机与板子用同一份卦数据
  gen_bu_preview.py -> assets/screen-*.png，与固件同构的 240x240 屏幕画面模拟器
  gen_bu_ui.py      -> 交付界面图（总览、手机控制台示意、网页离线预览）
  gen_bu_doc.py     -> 《卜-从买到玩.html》
  build_bu_pkg.py   -> 一键包与 zip
  build_bu_repo.py  -> GitHub 仓库内容（源码、CI、Pages、Release 素材）
  patch_v11.py      -> V1.1 三端同构补丁（标准实物配色/经典答案/75% 舞台）

AP 热点 Divination（无密码）-> http://192.168.4.1
接口：/s 状态（m/ph/seed/gua/zhi/jiao/ans/flip/warp/shift/fps）
      /a?act=method&id=0..4；/a?act=cast&m=0..4&seed=..；/a?act=again；
      /a?act=flip&v=0..3；/a?act=warp&v=100..220；/a?act=shift&v=-60..60；/a?act=cal

V1.1 画面：器物按标准实物形制与配色复刻，主图案居中占 75% 屏幕（180x180 框）；
答案之书以线装《周易》呈现，24 句答案取自《周易》经传，手机标出处与权威注本。
分棱镜成像：屏幕纯黑即透明；一次反射式分棱镜做左右（水平）镜像，所以逻辑画面在
推屏前按 flipMode 整帧补偿：0 不翻转 / 1 水平镜像（默认）/ 2 180 度 / 3 垂直镜像。
prismWarp / prismShift 用 xLut、yLut 查表实现垂直预拉伸与平移，25 FPS 无开销。
frameOut() 统一 __builtin_bswap16：帧缓冲是标准小端 RGB565，推屏须转大端，
否则整帧偏色成彩虹油膜色（与既有项目 BSWAP16 一致）。

起卦结果与动画完全由 seed 决定，网页 JS 用同一套 LCG 与 3D 面片定义复算，两端严格一致；
手机额外渲染详解区，板子只显示器物、结果短语与六爻卦象。
""", "gbk")

# ---------- 外层 README ----------
w(os.path.join(DEST, "README.md"), """# 卜 · 3D 卜卦台 (Divination / Prism Casting Stage)

ESP32-S3-N16R8 + ST7789 240×240 的**分棱镜 3D 卜卦台**：屏幕纯黑在棱镜里就是透明，
画面只悬浮 3D 器物、结果文字与六爻卦象。手机连热点选**五种起卦法**并点「抽」，
板子播放对应 3D 动作，随后定格结果与卦象；手机 canvas 同步同画面，并额外给出详细卦内容。

- **热点**：`Divination`（无密码）→ `http://192.168.4.1`
- **五种起卦法**：
  - 掷杯筊：月牙杯筊抛落翻转，阴筊 / 圣筊 / 笑筊
  - 六爻金钱卦：三枚方孔铜钱摇六次，老阴 / 少阳 / 少阴 / 老阳，动爻变之卦
  - 梅花易数：先天八卦数起上下卦与动爻，数字方片 + 三爻卦塔，体用五行生克
  - 蓍草大衍筮法：分二 / 挂一 / 揲四 / 归奇三变成爻，9/8/7/6 策，十八变成卦
  - 答案之书：书页绕脊翻动，24 句直白回应
- **3D 引擎**：轻量面片渲染（旋转矩阵 → 伪透视 → 深度排序 → 朗伯光照），
  杯筊 / 铜钱 / 蓍草 / 书页 / 立方数字片各自建模与动画，2.2 秒起卦动作
- **64 卦数据**：周易卦序、卦名、上下卦、卦辞、简断、白话详解；`HEX_BY_CODE` 查表
- **两端一致**：固件 C++ 与网页 JS 用同一 seed、同一 LCG、同一 3D 面片与卦数据复算；
  手机多显示卦辞、卦象构成、动爻、之卦、白话详解与本次起卦完整记录
- **成像**：一次反射式分棱镜 = 水平镜像，默认 `flip=1` 整帧**水平镜像补偿**，
  透过棱镜字正、卦名与简断在卦象下方；可选 不翻转 / 180° / 垂直镜像，
  另有垂直拉伸与上下平移校准（`prismWarp` / `prismShift`）
- **字节序**：`frameOut()` 统一 `__builtin_bswap16`，帧缓冲小端 RGB565 → 推屏大端，
  与既有项目 `BSWAP16` 一致，直接看 LCD 也不会偏色
- **结果画面**：小尺寸 3D 器物 → 结果短语 → 六爻卦象（动爻琥珀色）→ 卦名 → `NO.xx` → 四字简断
- **BOOT 键**：短按直接起一卦，长按换下一种起卦法

## 目录
| 路径 | 内容 |
| --- | --- |
| `卜-一键包/` | 给朋友的一键烧录包（esptool + 16MB 合并镜像 + 四段固件 + 界面图 + 源码） |
| `卜-一键包.zip` | 同上压缩包 |
| `卜-从买到玩.html` | 从买配件、接线、烧录到手机操作、五种起卦法与分棱镜成像的图文指引 |
| `界面图/` | 五种 3D 动作与结果实际画面、成像对照、总览、手机控制台示意、网页离线预览 |
| `divination-source/` | 完整 Arduino 工程与生成脚本 |
| `cyber-divination/` | GitHub 同步仓库（源码、CI、Pages、Release） |

## 硬件与编译
接线：`SCK=12 MOSI=11 CS=10 DC=9 RST=8 BL/VCC=3V3 GND=GND`
编译参数：`esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi,PartitionScheme=huge_app`，
合并镜像写 `0x0`。详见 `卜-一键包/源码/编译烧录说明.txt`。

卜卦为传统文化娱乐与 3D 显示演示，请勿据此作重大决定。
""")

# ---------- 外层源码副本 ----------
SRCOUT = os.path.join(DEST, "divination-source")
os.makedirs(SRCOUT, exist_ok=True)
for fn in os.listdir(SRC):
    if fn.endswith((".ino", ".h")): cp(os.path.join(SRC, fn), os.path.join(SRCOUT, fn))
for fn in ("gen_hex.py", "gen_font.py", "inject_hex.py", "gen_bu_preview.py",
           "gen_bu_ui.py", "gen_bu_doc.py", "build_bu_pkg.py", "build_bu_repo.py",
           "patch_v11.py", "push_bu_repo.py"):
    p = os.path.join(ROOT, fn)
    if os.path.exists(p): cp(p, os.path.join(SRCOUT, fn))

# ---------- 文档 ----------
sys.path.insert(0, ROOT)
import gen_bu_doc  # noqa: E402  生成两份《从买到玩》
gen_bu_doc.main()

# ---------- zip ----------
zpath = os.path.join(DEST, "卜-一键包.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for base, _, files in os.walk(PKG):
        for fn in files:
            p = os.path.join(base, fn)
            z.write(p, os.path.join("卜-一键包", os.path.relpath(p, PKG)))

print("=== 交付校验 ===")
bat = open(os.path.join(PKG, "一键烧录.bat"), "rb").read()
print("bat GBK:", bool(bat.decode("gbk")), "CRLF:", bat.count(b"\r\n") == bat.count(b"\n"),
      "chcp936:", b"chcp 936" in bat, "dp0:", b"%~dp0" in bat)
print("merged sha256:", sha(os.path.join(PKG, "divination-merged-16MB.bin")))
print("merged == build:", open(merged, "rb").read() == open(os.path.join(PKG, "divination-merged-16MB.bin"), "rb").read())
print("four files:", [f for f in os.listdir(os.path.join(PKG, "firmware")) if f.endswith(".bin")])
print("ui images:", len([f for f in os.listdir(os.path.join(PKG, "界面图")) if f.endswith(".png")]))
print("zip size: %.2f MB" % (os.path.getsize(zpath) / 1048576))
