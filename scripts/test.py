#!/usr/bin/env python3
"""Static consistency checks for the Divination repository."""
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
ino = (root / "Divination" / "Divination.ino").read_text(encoding="utf-8")
cfg = (root / "Divination" / "config.h").read_text(encoding="utf-8")
web = (root / "Divination" / "web.h").read_text(encoding="utf-8")
hexh = (root / "Divination" / "hexagrams.h").read_text(encoding="utf-8")
readme = (root / "README.md").read_text(encoding="utf-8")
guide = (root / "docs" / "卜-从买到玩.html").read_text(encoding="utf-8")
manifest = json.loads((root / "docs" / "manifest.json").read_text(encoding="utf-8"))
bat = (root / "firmware" / "一键烧录.bat").read_bytes()
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


for name, value in {"TFT_SCLK": 12, "TFT_MOSI": 11, "TFT_RST": 8, "TFT_DC": 9, "TFT_CS": 10}.items():
    check(re.search(r"#define\s+" + name + r"\s+" + str(value) + r"\b", cfg), "config.h pin mismatch: " + name)
for pin in (12, 11, 8, 9, 10):
    check("GPIO%d" % pin in readme, "README missing GPIO%d" % pin)
check('AP_SSID "Divination"' in cfg, "Wrong AP SSID")
check("flipMode   = 1" in ino, "default flip must be horizontal mirror (1)")
check("horizontal mirror" in ino, "prism log should state horizontal mirror")
check("flipMode = 1; prismWarp" in ino, "cal reset must restore flip=1")
check("S.flip=1" in web.replace(" ", ""), "web default flip must be 1")
check("水平镜像 ★" in web, "web should mark horizontal mirror as recommended")
for token in ("__builtin_bswap16", "gYShift", "xLut", "yLut", "renderMesh",
              "prismWarp", "prismShift", "computeCast", "HEX_BY_CODE", "N_ANS"):
    check(token in ino, "Missing implementation token: " + token)
check("pixel format: fb little-endian" in ino, "serial log must state pixel format")
for token in ("FIT[5]", "STAGE_BOX", "C_LACQUER", "C_BRASS", "C_STRAW_M", "C_COVER", "ANS_SHORT[24]"):
    check(token in ino or token in cfg, "Missing V1.1 token: " + token)
check("元亨利贞" in ino and "穷则变" in web and "CLASSIC_NOTE" in web,
      "classic Zhouyi answers and authority notes required")
check("gys" in web and "drawScene((t%14000)/14000*.12,true,-52)" in web.replace(" ", ""),
      "web must mirror show-stage 3D shift")
for act in ("act=method&id=", "act=cast&m=", "act=again", "act=flip&v=",
            "act=warp&v=", "act=shift&v=", "act=cal"):
    check(act in web or act in ino, "Missing action: " + act)
check("分棱镜" in guide and "flip=1" in guide, "guide must describe prism imaging / flip=1")
check("__builtin_bswap16" in guide, "guide must document pixel byte order")
check("HEX_NAMES[64]" in hexh and "HEX_BY_CODE[64]" in hexh, "64 hexagram tables required")
check("掷杯筊" in readme and "蓍草大衍筮法" in readme, "README must list all five methods")
check(bat.startswith(b"@echo off") and b"\r\n" in bat and b"chcp 936" in bat and b"%~dp0" in bat,
      "bat must be GBK + CRLF + chcp 936 + %~dp0")
try:
    bat.decode("gbk")
except UnicodeDecodeError:
    errors.append("bat is not GBK decodable")
parts = manifest["builds"][0]["parts"]
check([p["offset"] for p in parts] == [0, 32768, 57344, 65536], "manifest offsets mismatch")
for p in parts:
    check((root / "docs" / p["path"]).exists(), "manifest missing " + p["path"])
for img in ("ui-overview.png", "web-ui.png", "screen-idle.png", "screen-cast-jiao.png",
            "screen-show-jiao.png", "screen-cast-coins.png", "screen-cast-meihua.png",
            "screen-cast-yarrow.png", "screen-cast-book.png", "screen-lcd-hmirror.png",
            "screen-prism-result.png"):
    check((root / "docs" / "images" / img).exists(), "missing interface image: " + img)
check(len(list((root / "docs" / "firmware").glob("*.bin"))) == 4, "four flash segments required")
check((root / "firmware" / "divination-merged-16MB.bin").stat().st_size == 16777216, "merged image must be 16MB")
if errors:
    print("FAIL:")
    for e in errors:
        print(" -", e)
    raise SystemExit(1)
print("OK: pins, flip=1, byte order, five methods, 64 hexagrams, images, manifest, firmware, bat encoding are consistent")
