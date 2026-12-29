# -*- coding: utf-8 -*-
"""组装 E:\\单片机项目\\卜\\cyber-divination GitHub 仓库（与其他项目同结构）。"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.join(ROOT, "Divination")
DEST = r"E:\单片机项目\卜"
R = os.path.join(DEST, "cyber-divination")
PKG = os.path.join(DEST, "卜-一键包")
DOC = os.path.join(DEST, "卜-从买到玩.html")
IMGS = os.path.join(DEST, "界面图")
OWNER = "CalvertPom"
REPO_NAME = "cyber-divination"
VERSION = "1.1.0"


def w(rel, text, enc="utf-8"):
    p = os.path.join(R, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    data = text.encode(enc)
    if enc.lower() in ("gbk", "cp936", "gb2312"):
        data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    open(p, "wb").write(data)


def cp(src, rel):
    p = os.path.join(R, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(src, p)


os.makedirs(R, exist_ok=True)

# ---------- 换行/编码规则（*.bat 必须保留 GBK + CRLF 原样） ----------
w(".gitattributes", """* text=auto
*.bat -text
*.yml text eol=lf
*.py text eol=lf
*.md text eol=lf
""")

# ---------- Arduino 工程 ----------
for n in os.listdir(DEV):
    if n.endswith((".ino", ".h")):
        cp(os.path.join(DEV, n), os.path.join("Divination", n))

# ---------- 生成脚本 ----------
SCRIPTS = ["gen_hex.py", "gen_font.py", "inject_hex.py", "gen_bu_preview.py",
           "gen_bu_ui.py", "gen_bu_doc.py", "build_bu_pkg.py", "build_bu_repo.py"]
for n in SCRIPTS:
    p = os.path.join(ROOT, n)
    if os.path.exists(p): cp(p, os.path.join("scripts", n))

# ---------- 固件 ----------
cp(os.path.join(PKG, "divination-merged-16MB.bin"), os.path.join("firmware", "divination-merged-16MB.bin"))
cp(os.path.join(PKG, "一键烧录.bat"), os.path.join("firmware", "一键烧录.bat"))
cp(os.path.join(PKG, "先看我.txt"), os.path.join("firmware", "先看我.txt"))
for n in os.listdir(os.path.join(PKG, "firmware")):
    cp(os.path.join(PKG, "firmware", n), os.path.join("docs", "firmware", n))

# ---------- 说明与界面图 ----------
cp(DOC, os.path.join("docs", "卜-从买到玩.html"))
for n in os.listdir(IMGS):
    cp(os.path.join(IMGS, n), os.path.join("docs", "images", n))

# ---------- extras ----------
for n in os.listdir(os.path.join(PKG, "工具下载")):
    cp(os.path.join(PKG, "工具下载", n), os.path.join("extras", "工具下载", n))
cp(os.path.join(PKG, "firmware", "烧录地址与设置.txt"), os.path.join("extras", "烧录地址与设置.txt"))
cp(os.path.join(PKG, "源码", "编译烧录说明.txt"), os.path.join("extras", "编译烧录说明.txt"))

# ---------- ESP Web Tools ----------
manifest = {
    "name": "卜 · 3D 卜卦台 Divination",
    "version": VERSION,
    "new_install_prompt_erase": True,
    "new_install_improv_wait_time": 0,
    "builds": [{
        "chipFamily": "ESP32-S3",
        "parts": [
            {"path": "firmware/bootloader.bin", "offset": 0},
            {"path": "firmware/partitions.bin", "offset": 32768},
            {"path": "firmware/boot_app0.bin", "offset": 57344},
            {"path": "firmware/divination.bin", "offset": 65536},
        ]
    }]
}
w("docs/manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

INDEX = '''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>卜 Divination · 烧录</title>
<style>*{box-sizing:border-box}body{margin:0;background:#03070d;color:#eafcff;font:16px/1.75 system-ui,"Microsoft YaHei",sans-serif}main{max-width:880px;margin:5vh auto;padding:30px;border:1px solid #1d5a75;border-radius:16px;background:#081a28;box-shadow:0 12px 48px rgba(0,0,0,.6)}header{margin:-30px -30px 24px;padding:10px 18px;background:#146e8a;color:#fff;font-weight:700;border-radius:16px 16px 0 0}h1{font-size:30px;line-height:1.25;margin:0 0 12px;color:#eafcff}a{color:#8fe4ff}button,.download{display:inline-block;padding:11px 20px;border:1px solid #3fb6d4;border-radius:12px;background:#146e8a;color:#fff;font:inherit;cursor:pointer;text-decoration:none}section{margin-top:26px}figcaption,small{font-size:13px;color:#8fb6cc}code{background:#123049;padding:2px 6px;border-radius:4px}table{border-collapse:collapse;width:100%;background:#0e2a41}td,th{border:1px solid #2b5670;text-align:left;padding:7px 11px}.notice{padding:14px;background:#102c42;border-left:4px solid #3fb6d4;border-radius:0 8px 8px 0}.actions{display:flex;gap:12px;flex-wrap:wrap;align-items:center}figure{margin:14px 0 0}figure img{width:100%;display:block;border:1px solid #2b5670;border-radius:10px}@media(max-width:600px){main{margin:16px;padding:20px}header{margin:-20px -20px 22px}h1{font-size:25px}}</style>
<script type="module" src="https://unpkg.com/esp-web-tools@10.5.2/dist/web/install-button.js?module"></script>
<main><header>Divination — Install</header>
<h1>卜：把一座 3D 卜卦台放进分棱镜里。</h1>
<p>ESP32-S3 + ST7789 240×240 的<b>分棱镜 3D 卜卦台</b>。屏幕纯黑在棱镜里就是透明，画面只悬浮 3D 器物、结果文字与六爻卦象；手机连热点选<b>五种起卦法</b>并点「抽」，板子播放对应 3D 动作后定格结果与卦象，手机另有卦辞、动爻、之卦与白话详解。无 App、无云服务。</p>
<figure><img src="images/ui-overview.png" alt="卜卦台界面总览：五种起卦法 3D 动作与分棱镜成像对照"><figcaption>五种起卦法的 3D 动作、结果与卦象实际画面，以及「LCD 水平镜像原始输出 / 分棱镜成像后」对照。</figcaption></figure>
<div class="notice"><b>五种起卦法：</b>掷杯筊（月牙杯筊抛落，阴筊/圣筊/笑筊）、六爻金钱卦（三枚方孔铜钱摇六次，老阴/少阳/少阴/老阳）、梅花易数（先天八卦数起卦，体用五行生克）、蓍草大衍筮法（分二/挂一/揲四/归奇，9/8/7/6 策，十八变成卦）、答案之书（线装《周易》翻页，答案取自经典卦爻辞与《易传》，手机标注出处与权威注本）。<br><b>标准实物与 75% 舞台：</b>器物形制与配色按标准实物复刻（朱漆筊杯 / 黄铜方孔圆钱 / 49 根蓍草茎 / 磁青线装书衣），主图案严格居中占据分棱镜屏幕 75%（180×180 框）；五种落地态实测 167~175 px 宽。<br><b>成像与颜色：</b>一次反射式分棱镜做的是<b>左右（水平）镜像</b>，默认 <code>flip=1</code> 整帧水平镜像补偿，透过棱镜字正、卦名与简断在卦象下方；<code>frameOut()</code> 统一 <code>__builtin_bswap16</code>，帧缓冲小端 RGB565 转推屏大端，与既有项目 <code>BSWAP16</code> 一致，直接看 LCD 也不偏色。<br><b>两端一致：</b>固件 C++ 与网页 JS 用同一 seed、同一 LCG、同一 3D 面片与 64 卦数据各自复算，画面与卦象严格一致；手机额外渲染详解区。</div>
<section class="actions"><esp-web-install-button manifest="manifest.json"><button slot="activate">连接开发板并安装 V1.1</button><span slot="unsupported">当前浏览器不支持 Web Serial，请换电脑 Chrome / Edge，或下载固件用 esptool 烧录。</span><span slot="not-allowed">请使用 HTTPS 打开此页面。</span></esp-web-install-button><a class="download" href="https://github.com/CalvertPom/cyber-divination/releases/latest">下载一键包</a><a class="download" href="卜-从买到玩.html">从买到玩图文指引</a></section>
<p><small>需电脑 Chrome / Edge、<b>能传数据</b>的 Type-C 线。iPhone 可以用手机网页控制台，但不能用 USB 烧录。</small></p>
<section><h2>接线（断电操作）</h2><table><tr><th>ST7789 屏幕</th><th>ESP32-S3</th></tr><tr><td>GND</td><td>GND</td></tr><tr><td>VCC / BL</td><td>3V3</td></tr><tr><td>SCL / SCK</td><td>GPIO12</td></tr><tr><td>SDA / MOSI</td><td>GPIO11</td></tr><tr><td>RST / DC / CS</td><td>GPIO8 / GPIO9 / GPIO10</td></tr></table><p><small>屏幕与板子都是公排针，用母对母杜邦线直插，全程免焊接。SDA/SCL 是 SPI 数据/时钟，不是 I²C。</small></p></section>
<section><h2>安装之后</h2><ol><li>板子启动后屏幕为纯黑背景（棱镜里即透明），中央悬浮 3D 器物，下方「卜 / 请选方式」。</li><li>手机连热点 <b>Divination</b>（无密码），打开 <a href="http://192.168.4.1/">http://192.168.4.1/</a>，提示「无互联网」选保持连接。</li><li>网页里选一种起卦法、点「抽 · 起卦」：板子播放 3D 动作，手机 canvas 同步；结束后同屏显示结果与卦象，手机下方多出卦辞、动爻、之卦与白话详解。</li><li>若棱镜里字左右反或上下颠倒，在「PRISM IMAGING」里换一种翻转；斜看压扁用「PRISM CALIBRATION」两条滑杆校准。BOOT 键短按直接起一卦，长按换下一种起卦法。</li></ol></section>
<section><h2>源码构建</h2><p><small>Arduino CLI 安装 <code>esp32:esp32@3.2.1</code> 与 Adafruit GFX 1.13.0 / ST7735-ST7789 1.12.0 / BusIO 1.17.4，运行 <code>python3 scripts/build.py</code>；也可用 Arduino IDE 打开 <code>Divination/Divination.ino</code>，选 ESP32S3 Dev Module、16MB Flash、OPI PSRAM、Huge APP。<code>scripts/gen_hex.py</code> 可重建 64 卦数据，<code>scripts/gen_bu_preview.py</code> 可重出界面图。</small></p></section>
<p><a href="https://github.com/CalvertPom/cyber-divination">源码、完整说明与问题反馈</a> · <a href="https://esphome.github.io/esp-web-tools/">ESP Web Tools</a></p><small>V1.1 · MIT · 卜卦为传统文化娱乐与 3D 显示演示，请勿据此作重大决定 · 无云服务</small></main></html>
'''
w("docs/index.html", INDEX)

# ---------- README ----------
README = '''# 卜 · 3D 卜卦台 (Divination / Prism Casting Stage)

ESP32-S3-N16R8 + ST7789 240×240 的**分棱镜 3D 卜卦台**：屏幕纯黑在棱镜里就是透明，
画面只悬浮 3D 器物、结果文字与六爻卦象。手机连热点选**五种起卦法**并点「抽」，
板子播放对应 3D 动作，随后定格结果与卦象；手机 canvas 同步同画面，并额外给出详细卦内容。

- **热点**：`Divination`（无密码）→ `http://192.168.4.1`
- **五种起卦法**：掷杯筊（月牙杯筊抛落，阴筊/圣筊/笑筊）、六爻金钱卦（三枚方孔铜钱摇六次，
  老阴/少阳/少阴/老阳，动爻变之卦）、梅花易数（先天八卦数起上下卦与动爻，体用五行生克）、
  蓍草大衍筮法（分二/挂一/揲四/归奇三变成爻，9/8/7/6 策，十八变成卦）、答案之书（线装《周易》经典作答）
- **3D 引擎**：轻量面片渲染（旋转矩阵 → 伪透视 → 深度排序 → 朗伯光照），
  朱漆筊杯 / 黄铜方孔圆钱 / 49 根蓍草茎 / 线装《周易》/ 竹木数牌各自建模，2.2 秒起卦动作；`FIT[5]` 把主图案标定到 75% 居中舞台
- **64 卦数据**：周易卦序、卦名、上下卦、卦辞、简断、白话详解；`HEX_BY_CODE` 查表
- **经典依据**：答案之书 24 句全部出自《周易》经传（元亨利贞 / 自强不息 / 穷则变等），手机标原句、出处与王弼《周易注》、孔颖达《周易正义》、程颐《周易程氏传》、朱熹《周易本义》、李鼎祚《周易集解》
- **两端一致**：固件 C++ 与网页 JS 用同一 seed、同一 LCG、同一 3D 面片与卦数据复算；
  手机多显示卦辞、卦象构成、动爻、之卦、白话详解、经典出处与本次起卦完整记录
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
| `Divination/` | 完整 Arduino 工程（含 `hexagrams.h`、`font_cn.h`、`web.h`） |
| `scripts/` | 64 卦数据 / 字模 / 界面图 / 文档 / 一键包 / 仓库生成脚本与 CI 构建脚本 |
| `firmware/` | 16MB 合并镜像、GBK 一键烧录 bat、先看我 |
| `docs/` | 从买到玩图文指引、界面图、四段固件、ESP Web Tools 在线烧录页 |
| `extras/` | 工具下载、烧录地址与设置、编译烧录说明 |

## 硬件与编译
| ST7789 | ESP32-S3 |
| --- | --- |
| SCK | GPIO12 |
| MOSI | GPIO11 |
| CS | GPIO10 |
| DC | GPIO9 |
| RST | GPIO8 |
| BL / VCC | 3V3 |

接线：`SCK=12 MOSI=11 CS=10 DC=9 RST=8 BL/VCC=3V3 GND=GND`
编译参数：`esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi,PartitionScheme=huge_app`，
合并镜像写 `0x0`。详见 `extras/编译烧录说明.txt`。

GitHub：https://github.com/CalvertPom/cyber-divination · 在线烧录页：https://calvertpom.github.io/cyber-divination/

卜卦为传统文化娱乐与 3D 显示演示，请勿据此作重大决定。
'''
w("README.md", README)
w("LICENSE", """MIT License

Copyright (c) 2026 CalvertPom

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""")

# ---------- CI ----------
BUILD_YML = r'''name: Build firmware and release

on:
  push:
    branches: [main]
    paths-ignore:
      - "docs/firmware/**"
  workflow_dispatch:

permissions:
  contents: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: arduino/setup-arduino-cli@v2
      - name: Install ESP32 core and Adafruit libraries
        run: |
          arduino-cli core update-index
          arduino-cli core install esp32:esp32@3.2.1
          arduino-cli lib install "Adafruit GFX Library@1.13.0" "Adafruit ST7735 and ST7789 Library@1.12.0" "Adafruit BusIO@1.17.4"
      - name: Verify firmware builds from source
        run: python3 scripts/build.py
      - name: Package Windows one-click archive
        run: |
          mkdir -p release/firmware release/工具下载 release/界面图 release/源码
          cp firmware/divination-merged-16MB.bin release/
          cp "firmware/一键烧录.bat" release/
          cp "firmware/先看我.txt" release/
          cp docs/firmware/*.bin release/firmware/
          sha256sum firmware/divination-merged-16MB.bin | sed 's#  firmware/#  #' > release/firmware/SHA256SUMS.txt
          cat docs/firmware/SHA256SUMS.txt >> release/firmware/SHA256SUMS.txt
          cp "extras/烧录地址与设置.txt" release/firmware/
          cp extras/工具下载/* release/工具下载/
          cp -r docs/images/. release/界面图/
          cp "docs/卜-从买到玩.html" "release/卜-从买到玩.html"
          cp Divination/* scripts/gen_hex.py scripts/gen_font.py release/源码/ 2>/dev/null || true
          curl -fsSL https://github.com/espressif/esptool/releases/download/v5.3.0/esptool-v5.3.0-windows-amd64.zip -o esptool.zip
          unzip -oq esptool.zip -d esptool_tmp
          find esptool_tmp -name "esptool.exe" -exec cp {} release/esptool.exe \;
          mkdir -p pkg
          cp -r release "pkg/卜-一键包"
          (cd pkg && zip -q -r ../divination-firmware.zip "卜-一键包")
          ls -la divination-firmware.zip
      - uses: softprops/action-gh-release@v2
        with:
          tag_name: v1.1.0
          name: 卜 Divination V1.1 · 3D 卜卦台
          body: |
            V1.1：器物按标准实物复刻、答案之书改用经典《周易》、主图案居中占 75% 屏幕。五种起卦法（掷杯筊 / 六爻金钱卦 / 梅花易数 / 蓍草大衍筮法 / 答案之书）
            各有专属 3D 动作，手机点「抽」后板子与手机用同一 seed 复算，画面与卦象严格一致。
            手机额外显示卦辞、卦象构成、动爻、之卦、白话详解与本次起卦完整记录。

            成像沿用分棱镜项目结论：一次反射式棱镜只做左右（水平）镜像，默认 flip=1 整帧水平
            镜像补偿，透过棱镜字正、卦名与简断在卦象下方；frameOut() 统一 __builtin_bswap16，
            小端 RGB565 帧缓冲转推屏大端，直接看 LCD 也不偏色。

            一键包内含《卜-从买到玩.html》完整图文指引（含界面图）、界面图/、
            GBK 一键烧录 bat + esptool + 16MB 合并镜像、四段固件、工具下载/ 与 源码/。
            解压到任意中文/空格路径都能一键烧录。
          files: |
            divination-firmware.zip
'''
w(".github/workflows/build.yml", BUILD_YML)
w(".github/workflows/tests.yml", '''name: Checks

on:
  push:
  pull_request:

jobs:
  static:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 scripts/test.py
''')

# ---------- scripts/build.py ----------
BUILD_PY = '''#!/usr/bin/env python3
"""Build Divination firmware with arduino-cli and stage four flash segments."""
import glob
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKETCH = ROOT / "Divination"
BUILD = ROOT / "build"
OUT = ROOT / "docs" / "firmware"
FQBN = "esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi,PartitionScheme=huge_app"


def find_boot_app0():
    candidates = []
    for base in (os.environ.get("ARDUINO_DIRECTORIES_DATA"),
                 str(Path.home() / "AppData" / "Local" / "Arduino15"),
                 str(Path.home() / ".arduino15")):
        if base:
            candidates += glob.glob(os.path.join(base, "packages", "esp32", "hardware",
                                                 "esp32", "*", "tools", "partitions", "boot_app0.bin"))
    if not candidates:
        raise SystemExit("boot_app0.bin not found; install esp32 core first")
    return Path(sorted(candidates)[-1])


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    cli = os.environ.get("ARDUINO_CLI", "arduino-cli")
    cmd = [cli, "compile", "--fqbn", FQBN, "--build-path", str(BUILD),
           "--output-dir", str(BUILD), str(SKETCH)]
    libs = os.environ.get("ARDUINO_LIBS")
    if libs:
        for lib in libs.split(":"):
            cmd += ["--libraries", lib]
    subprocess.run(cmd, check=True)
    OUT.mkdir(parents=True, exist_ok=True)
    parts = [("Divination.ino.bootloader.bin", "bootloader.bin", 0),
             ("Divination.ino.partitions.bin", "partitions.bin", 0x8000),
             (find_boot_app0(), "boot_app0.bin", 0xe000),
             ("Divination.ino.bin", "divination.bin", 0x10000)]
    lines = []
    for src, dst, off in parts:
        p = src if isinstance(src, Path) else BUILD / src
        shutil.copyfile(p, OUT / dst)
        lines.append("%s  %s  (%s)" % (sha256(OUT / dst), dst, hex(off)))
    (OUT / "SHA256SUMS.txt").write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    print("staged four segments, sha256:")
    print("\\n".join(lines))


if __name__ == "__main__":
    main()
'''
w("scripts/build.py", BUILD_PY)

TEST_PY = '''#!/usr/bin/env python3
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
    check(re.search(r"#define\\s+" + name + r"\\s+" + str(value) + r"\\b", cfg), "config.h pin mismatch: " + name)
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
check(bat.startswith(b"@echo off") and b"\\r\\n" in bat and b"chcp 936" in bat and b"%~dp0" in bat,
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
'''
w("scripts/test.py", TEST_PY)

# ---------- 校验 ----------
run = subprocess.run([sys.executable, os.path.join(R, "scripts", "test.py")],
                     capture_output=True, text=True)
print(run.stdout.strip())
print(run.stderr.strip()[-1500:])
if run.returncode:
    raise SystemExit("repo check failed")
print("repo:", R)
