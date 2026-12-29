# -*- coding: utf-8 -*-
"""生成交付界面图：屏幕画面集、总览图、手机控制台示意图、网页离线预览。"""
import os
import re
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(ROOT, "assets")
DEST = r"E:\单片机项目\卜\界面图"
REF = r"E:\单片机项目\星球\界面图"
os.makedirs(DEST, exist_ok=True)

FP = r"C:\Windows\Fonts\msyh.ttc"
def F(sz, bold=False):
    try:
        return ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc" if bold else FP, sz)
    except Exception:
        return ImageFont.load_default()

BG = "#03070d"; PANEL = "#0a1622"; LINE = "#1d5a75"
CYAN = "#8fe4ff"; DIM = "#5f9db4"; AMBER = "#ffb454"; WHITE = "#eafcff"

SHOTS = ["screen-idle.png", "screen-cast-jiao.png", "screen-show-jiao.png",
         "screen-cast-coins.png", "screen-show-coins.png",
         "screen-cast-meihua.png", "screen-show-meihua.png",
         "screen-cast-yarrow.png", "screen-show-yarrow.png",
         "screen-cast-book.png", "screen-show-book.png",
         "screen-lcd-hmirror.png", "screen-prism-result.png"]
for fn in SHOTS:
    shutil.copyfile(os.path.join(AS, fn), os.path.join(DEST, fn))
# 硬件接线/烧录示意沿用同款硬件的现成矢量图
for fn in ("wiring.svg", "flash-tool.svg", "typec-cable.svg", "dupont-howto.svg"):
    a = os.path.join(REF, fn)
    if os.path.exists(a): shutil.copyfile(a, os.path.join(DEST, fn))
print("copied", len(SHOTS), "screen shots")

# 网页离线预览（直接取 web.h 里的 rawliteral 内容）
web = open(os.path.join(ROOT, "Divination", "web.h"), encoding="utf-8").read()
html = re.search(r'R"rawliteral\((.*?)\)rawliteral"', web, re.S).group(1).lstrip("\n")
open(os.path.join(DEST, "网页控制台.html"), "w", encoding="utf-8", newline="\n").write(html)
print("网页控制台.html", len(html), "bytes")


def rr(d, box, r, fill, outline=None, w=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=w)


def ct(d, box, txt, font, fill):
    l, t, r, b = box
    bb = d.textbbox((0, 0), txt, font=font)
    d.text((l + (r - l - (bb[2] - bb[0])) / 2, t + (b - t - (bb[3] - bb[1])) / 2 - bb[1]),
           txt, font=font, fill=fill)


# ---------------- 总览图 ----------------
def overview():
    W, H = 1560, 2360
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 30): d.line([(x, 0), (x, H)], fill="#0b2230")
    for y in range(0, H, 30): d.line([(0, y), (W, y)], fill="#0b2230")
    d.text((56, 30), "卜 · 3D 卜卦台", font=F(40, True), fill=WHITE)
    d.text((58, 88), "DIVINATION / PRISM CASTING STAGE / FIVE METHODS / 64 HEXAGRAMS", font=F(18), fill=DIM)
    d.line([(56, 128), (W - 56, 128)], fill=LINE, width=2)

    cards = [
        ("screen-cast-jiao.png", "① 掷杯筊 JIAO", "月牙木片抛落翻转 · 阴筊/圣筊/笑筊"),
        ("screen-cast-coins.png", "② 六爻金钱卦 COINS", "三枚铜钱摇六次 · 方孔钱立体翻转"),
        ("screen-cast-meihua.png", "③ 梅花易数 MEIHUA", "数字方片旋转 · 落定叠出上下卦"),
        ("screen-cast-yarrow.png", "④ 蓍草大衍 YARROW", "四四数之 · 分二/挂一/揲四/归奇"),
        ("screen-cast-book.png", "⑤ 答案之书 BOOK", "书页绕脊翻动 · 随机一句回应"),
        ("screen-show-jiao.png", "结果与卦象 SHOW", "器物 + 结果短语 + 六爻 + 卦名简断"),
    ]
    SZ = 460
    for i, (fn, title, sub) in enumerate(cards):
        x = 70 + (i % 3) * (SZ + 42)
        y = 158 + (i // 3) * (SZ + 92)
        src = Image.open(os.path.join(DEST, fn)).convert("RGB").resize((SZ, SZ), Image.LANCZOS)
        im.paste(src, (x, y))
        d.rectangle([x, y, x + SZ, y + SZ], outline=LINE, width=2)
        d.text((x + 2, y + SZ + 8), title, font=F(19, True), fill=AMBER)
        d.text((x + 2, y + SZ + 38), sub, font=F(14), fill=DIM)
    y = 158 + 2 * (SZ + 92) + 6
    d.line([(56, y), (W - 56, y)], fill=LINE, width=1)
    d.text((56, y + 16), "五种起卦法各有专属 3D 动作；手机点「抽」后板子与手机用同一 seed 复算，画面/卦象严格一致",
           font=F(21), fill=CYAN)
    d.text((56, y + 54), "手机额外显示卦辞、卦象构成、动爻、之卦、白话详解与本次起卦完整记录（六摇三钱、六爻策数、体用生克等）",
           font=F(17), fill=DIM)
    # 分棱镜成像对照
    y2 = y + 112
    d.text((56, y2), "分棱镜成像对照 / PRISM IMAGING", font=F(24, True), fill=WHITE)
    d.rectangle((56, y2 + 40, 59, y2 + 68), fill=AMBER)
    SZ2 = 400
    for k, (fn, cap, sub) in enumerate([
        ("screen-lcd-hmirror.png", "① LCD 原始输出", "整帧水平镜像补偿，字左右相反但上下正常"),
        ("screen-prism-result.png", "② 分棱镜成像后", "字是正的，卦名与简断在卦象下方，黑底透明")]):
        x = 150 + k * (SZ2 + 60)
        src = Image.open(os.path.join(DEST, fn)).convert("RGB").resize((SZ2, SZ2), Image.LANCZOS)
        im.paste(src, (x, y2 + 90))
        d.rectangle([x, y2 + 90, x + SZ2, y2 + 90 + SZ2], outline=LINE, width=2)
        d.text((x, y2 + 90 + SZ2 + 12), cap, font=F(19, True), fill=AMBER if k == 0 else CYAN)
        d.text((x, y2 + 90 + SZ2 + 40), sub, font=F(14), fill=DIM)
    im.save(os.path.join(DEST, "ui-overview.png"))
    print("ui-overview.png", im.size)


# ---------------- 手机控制台示意 ----------------
def webui():
    W, H = 500, 1520
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 30): d.line([(x, 0), (x, H)], fill="#0b1c28")
    for y in range(0, H, 30): d.line([(0, y), (W, y)], fill="#0b1c28")
    rr(d, (14, 14, W - 14, 88), 4, PANEL, LINE)
    d.rectangle((14, 14, 26, 26), outline=AMBER, width=2)
    d.text((30, 22), "卜 · 3D 卜卦台", font=F(20, True), fill=WHITE)
    d.text((30, 54), "DIVINATION / PRISM CASTING STAGE", font=F(11), fill=DIM)
    rr(d, (W - 118, 24, W - 26, 44), 3, "#08251c", "#1d6b58")
    ct(d, (W - 118, 24, W - 26, 44), "SYS ONLINE", F(11), "#4ce0b0")
    # canvas：棱镜成像后画面
    rr(d, (14, 100, W - 14, 100 + 444), 4, "#000000", LINE)
    src = Image.open(os.path.join(DEST, "screen-show-book.png")).convert("RGB").resize((444, 444), Image.LANCZOS)
    im.paste(src, (28, 112))
    d.rectangle((28, 112, 472, 556), outline=LINE)
    d.text((20, 560), "AP DIVINATION", font=F(12), fill=DIM)
    d.text((210, 560), "FLIP 水平镜像", font=F(12), fill=DIM)
    d.text((400, 560), "FPS 25", font=F(12), fill=DIM)
    # 五种方式
    d.text((30, 592), "起卦法 / METHODS", font=F(14, True), fill=DIM)
    d.rectangle((20, 592, 23, 610), fill=AMBER)
    names = [("掷杯筊", "JIAO"), ("金钱卦", "COINS"), ("梅花易数", "MEIHUA"),
             ("蓍草大衍", "YARROW"), ("答案之书", "BOOK")]
    for i, (cn, en) in enumerate(names):
        x = 20 + (i % 3) * 156
        yy = 624 + (i // 3) * 84
        on = i == 4
        rr(d, (x, yy, x + 148, yy + 74), 3, "#261d0c" if on else PANEL, AMBER if on else LINE)
        ct(d, (x, yy + 8, x + 148, yy + 34), cn, F(15, True), "#ffd08a" if on else WHITE)
        ct(d, (x, yy + 42, x + 148, yy + 64), en, F(10), AMBER if on else DIM)
    # 抽按钮
    rr(d, (20, 800, 480, 850), 4, "#261d0c", AMBER)
    ct(d, (20, 800, 480, 850), "抽 · 起卦   CAST", F(18, True), "#ffd08a")
    rr(d, (20, 858, 244, 894), 3, PANEL, LINE)
    ct(d, (20, 858, 244, 894), "再抽一次 AGAIN", F(13), CYAN)
    rr(d, (256, 858, 480, 894), 3, PANEL, LINE)
    ct(d, (256, 858, 480, 894), "回到待机", F(13), CYAN)
    # 成像
    d.text((30, 912), "PRISM IMAGING / 分棱镜成像", font=F(14, True), fill=DIM)
    d.rectangle((20, 912, 23, 930), fill=AMBER)
    for i, t in enumerate(["不翻转", "水平镜像★", "180° 翻转", "垂直镜像"]):
        x = 20 + i * 116
        on = i == 1
        rr(d, (x, 942, x + 108, 980), 3, "#261d0c" if on else PANEL, AMBER if on else LINE)
        ct(d, (x, 942, x + 108, 980), t, F(12), AMBER if on else CYAN)
    for i, (lab, val) in enumerate([("垂直拉伸", "100%"), ("画面上下", "0")]):
        yy = 992 + i * 44
        d.text((20, yy + 4), lab, font=F(12), fill="#5f8ba3")
        rr(d, (110, yy + 10, 400, yy + 14), 2, LINE)
        d.ellipse((240, yy + 3, 258, yy + 21), fill=AMBER)
        d.text((430, yy + 2), val, font=F(12), fill=AMBER)
    rr(d, (20, 1082, 480, 1116), 3, "#261d0c", "#6b5326")
    ct(d, (20, 1082, 480, 1116), "恢复默认校准", F(13), AMBER)
    # 结果与详解
    d.text((30, 1134), "结果 / RESULT + 详解 / DETAIL（手机专属）", font=F(13, True), fill=DIM)
    d.rectangle((20, 1134, 23, 1152), fill=AMBER)
    rr(d, (20, 1164, 480, 1244), 3, PANEL, LINE)
    d.text((32, 1172), "风火家人  ·  齐家有道", font=F(15, True), fill="#ffd08a")
    d.text((32, 1200), "NO.37    上巽 下离    动爻：无", font=F(12), fill=CYAN)
    d.text((32, 1222), "之卦：无（本卦不变）", font=F(12), fill=DIM)
    rr(d, (20, 1254, 480, 1400), 3, PANEL, LINE)
    d.text((32, 1262), "卦辞：家人，利女贞。", font=F(13, True), fill="#ffd08a")
    for i, t in enumerate([
        "白话详解：家道正则天下定，先安内而后外；",
        "本次起卦记录：答案之书翻页 → 先休息；",
        "六摇三钱 / 六爻策数 / 体用生克随起卦法展示"]):
        d.text((32, 1288 + i * 24), t, font=F(12), fill="#9fc4d6")
    d.line([(20, 1414), (480, 1414)], fill="#14384a")
    for i, t in enumerate([
        "纯黑背景经分棱镜即透明，只悬浮器物、结果与卦象",
        "默认水平镜像 ★：一次反射棱镜只做左右镜像，字正",
        "板子热点 Divination（无密码）→ 浏览器 192.168.4.1",
        "BOOT 键短按直接起一卦，长按换下一种起卦法"]):
        d.text((20, 1422 + i * 23), t, font=F(12), fill="#5f8ba3")
    im.save(os.path.join(DEST, "web-ui.png"))
    print("web-ui.png", im.size)


overview()
webui()
