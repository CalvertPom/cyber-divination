# -*- coding: utf-8 -*-
"""生成《卜：从买到玩》图文说明（离线 HTML，图片走相对路径 界面图/）。"""
import os

OUTS = [r"E:\单片机项目\卜\卜-从买到玩.html",
        r"E:\单片机项目\卜\卜-一键包\卜-从买到玩.html"]

CSS = """
body{max-width:980px;margin:36px auto;padding:0 22px 60px;color:#1f2937;background:#fff;font:16px/1.85 system-ui,-apple-system,"Microsoft YaHei","PingFang SC",sans-serif}
h1{font-size:31px;line-height:1.35;margin-bottom:6px;color:#0f2438}
h2{margin-top:38px;border-top:1px solid #dbe4ec;padding-top:20px;font-size:22px;color:#0f2438}
h3{margin-top:26px;font-size:17.5px;color:#163a5a}
h4{font-size:15.5px;margin:18px 0 8px;color:#163a5a}
p{margin:12px 0}
table{border-collapse:collapse;width:100%;margin:16px 0;font-size:14.5px}
th,td{border:1px solid #c3d1dd;padding:8px 10px;text-align:left;vertical-align:top}
th{background:#e8f1f7;color:#12314d}
tr:nth-child(even) td{background:#fafcfe}
code,pre{background:#f1f5f9;font-family:"DejaVu Sans Mono",Consolas,"Courier New",monospace}
code{padding:2px 5px;border-radius:3px;font-size:13.5px}
pre{padding:14px;white-space:pre-wrap;overflow-wrap:anywhere;border-radius:8px;border:1px solid #dbe4ec}
.note{background:#f1f8fc;border-left:4px solid #1f7a9c;padding:12px 18px;margin:16px 0;border-radius:0 8px 8px 0}
.warn{background:#fff7ec;border-left:4px solid #d98b2b;padding:12px 18px;margin:16px 0;border-radius:0 8px 8px 0}
.danger{background:#fff1ee;border-left:4px solid #d95330;padding:12px 18px;margin:16px 0;border-radius:0 8px 8px 0}
.good{background:#f0fbf5;border-left:4px solid #1f9d68;padding:12px 18px;margin:16px 0;border-radius:0 8px 8px 0}
li{margin:7px 0}
a{color:#154886}
figure{margin:18px 0 8px;text-align:center}
figure img{max-width:100%;border-radius:12px;border:1px solid #d7dde5;box-shadow:0 6px 24px rgba(15,35,60,.12);background:#000}
figcaption{font-size:13.5px;color:#5c6675;margin-top:8px;line-height:1.65;text-align:left}
.shots{display:flex;gap:16px;align-items:flex-start;margin:16px 0}
.shots figure{flex:1;margin:0}
.toc{background:#f7fafc;border:1px solid #dbe4ec;border-radius:10px;padding:12px 18px;margin:18px 0;font-size:14.5px}
.toc a{margin-right:14px;white-space:nowrap}
.tag{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12.5px;font-weight:700;margin-right:6px;vertical-align:1px}
.tag.a{background:#e3f4ec;color:#146c43}.tag.b{background:#e8f0fb;color:#1d4f91}
@media(max-width:720px){.shots{flex-direction:column}}
@media print{body{margin:0;max-width:none;font-size:12.5px}h2{break-after:avoid}table,.note,.warn,.danger,.good,figure{break-inside:avoid}a{color:inherit}.toc{display:none}}
"""

BODY = r"""
<h1>卜 · 3D 卜卦台：从买到玩</h1>
<p>版本：V1.1 · 适用于 <b>ESP32-S3 N16R8（16MB Flash + 8MB PSRAM）+ 1.54 英寸 ST7789 240×240 SPI 屏</b>，
透过<b>分棱镜</b>观察。屏幕<b>纯黑背景在棱镜里就是透明</b>，所以画面里只悬浮 3D 器物、结果文字与六爻卦象。
手机连热点后可选 <b>掷杯筊 / 六爻金钱卦 / 梅花易数 / 蓍草大衍筮法 / 答案之书</b> 五种起卦法，点「抽」，
板子播放对应的 <b>3D 动作</b>（抛杯筊、摇铜钱、数起卦、分蓍草、翻书页），随后定格结果与卦象；
手机 canvas <b>同步显示同一套画面</b>，并额外给出卦辞、动爻、之卦、白话详解与经典出处。
本指引与全部图片都在本地，双击即可离线阅读。</p>

<figure><img src="界面图/ui-overview.png" alt="界面总览">
<figcaption>界面总览：五种起卦法的 3D 动作、结果与卦象画面，以及分棱镜成像前后对照。</figcaption></figure>

<div class="note">
<b>关于分棱镜成像（字体正反）：</b>一次反射式分棱镜做的是<b>左右（水平）镜像</b>，
不是 180° 旋转，也不是上下镜像（180° = 水平镜像 + 垂直镜像两次镜像，一次反射只做其中一次）。
因此板子默认 <code>flip=1</code>，在推屏前对<b>整帧做水平镜像补偿</b>：LCD 原始输出上字左右相反但上下正常、
卦名与简断仍在卦象下方；透过棱镜看到的就是<b>字正、位置正确</b>的画面。
若你的棱镜装法不同，在手机网页「PRISM IMAGING / 分棱镜成像」里换 不翻转 / 180° 翻转 / 垂直镜像，
另有垂直拉伸与画面上下两条滑杆做几何校准。手机 canvas 显示的始终是「棱镜成像后」的画面。
</div>

<div class="note">
<b>关于颜色：</b>帧缓冲是标准小端 RGB565，推屏前 <code>frameOut()</code> 统一 <code>__builtin_bswap16</code>
转成大端再交给 <code>SPI.writeBytes()</code>，与既有项目 <code>BSWAP16</code> 一致；少了这步会出现整帧彩虹油膜色。
V1.1 器物配色按标准实物复刻，不用程序化噪声编颜色：筊杯朱漆 <code>#A3241B</code> / 木胎 <code>#C9A26A</code>、
黄铜钱 <code>#C9A24B</code> / 字口 <code>#5A3F1C</code>、蓍草茎 <code>#B49457</code>、
磁青书衣 <code>#27406E</code> / 题签 <code>#E8D9B0</code> / 内页 <code>#EFE6D0</code>。
形制依据：国立台湾历史博物馆「木製筊杯組」著录、乾隆通宝钱币学资料、《易传·系辞上》大衍章与明清线装书装帧文献。
</div>

<div class="note">
<b>关于经典依据与画面占比：</b>「答案之书」按明清线装《周易》复刻（磁青书衣、米黄题签、竖排墨字、四眼订线），
24 句答案全部取自《周易》卦爻辞与《易传》，如「元亨利贞」「潜龙勿用」「自强不息」「厚德载物」「穷则变」，
手机详解逐句标出处并列出权威注本（王弼《周易注》、孔颖达《周易正义》、程颐《周易程氏传》、朱熹《周易本义》、李鼎祚《周易集解》）。
主图案<b>严格居中、占据分棱镜屏幕 75%</b>（240×240 中的 180×180 框，边界 30~210），
五种落地态实测外接框 167~175 px 宽、中心 (117~124, 116~124)；文字排在框内上下缘。
</div>

<div class="note">
<b>两条烧录路线，任选一条，效果完全一样：</b><br>
<span class="tag a">路线 A</span> <b>双击 一键烧录.bat</b>：最省事，包内自带 esptool.exe 和 16MB 合并镜像，不用装任何东西，约 1 分钟。<br>
<span class="tag b">路线 B</span> <b>用乐鑫官方 Flash Download Tool 普通烧录</b>：想用官方图形工具时用，见 <a href="#flash">第 5 节</a>。<br>
<b>两条路线用的是同一份固件</b>，不用两个都烧。
</div>

<div class="danger">
<b>先记住最容易踩的坑：Type-C 线分「传数据版」和「普通充电版」。</b>充电线插上后板子灯会亮，但电脑永远认不到 COM 口 ——
<b>灯亮 ≠ 能烧录</b>。至少准备一根明确标注「支持数据传输 / USB 2.0」的线。
</div>

<div class="toc">
<b>快速目录：</b>
<a href="#bag">0 包里有什么</a><a href="#buy">1 买什么</a><a href="#wire">2 接线</a>
<a href="#com">3 找 COM 口</a><a href="#oneshot">4 一键烧录</a><a href="#flash">5 普通烧录</a>
<a href="#play">6 开机与手机连接</a><a href="#ctrl">7 手机怎么操作</a><a href="#five">8 五种起卦法</a>
<a href="#look">9 画面与分棱镜成像</a><a href="#tech">10 技术说明</a><a href="#trouble">11 故障速查</a>
</div>

<h2 id="bag">0 包里有什么</h2>
<table>
<tr><th>路径</th><th>内容</th></tr>
<tr><td><code>一键烧录.bat</code></td><td>一键烧录脚本（GBK + CRLF + chcp 936，任意路径解压都不乱码）</td></tr>
<tr><td><code>divination-merged-16MB.bin</code></td><td>整片 16MB 合并镜像，写 0x0</td></tr>
<tr><td><code>esptool.exe</code></td><td>烧录工具，已内置，不用安装 Python / Arduino</td></tr>
<tr><td><code>firmware/</code></td><td>四段固件 + 烧录地址说明 + SHA256SUMS</td></tr>
<tr><td><code>界面图/</code></td><td>五种起卦法 3D 动作、结果与卦象、成像对照、总览、手机控制台示意、网页离线预览</td></tr>
<tr><td><code>源码/</code></td><td>完整 Arduino 工程 + 64 卦数据/字模/画面生成脚本 + 编译烧录说明</td></tr>
<tr><td><code>工具下载/</code></td><td>官方 Flash Download Tool 与驱动的地址</td></tr>
<tr><td><code>卜-从买到玩.html</code></td><td>本说明文档</td></tr>
</table>

<h2 id="buy">1 买什么</h2>
<ul>
<li><b>ESP32-S3-N16R8 开发板</b>：16MB Flash + 8MB OPI PSRAM（关键，PSRAM 存推屏缓冲）。</li>
<li><b>ST7789 240×240 1.54 寸 SPI 屏</b>，不带触摸。</li>
<li><b>分棱镜 / 分光板</b>（与星球、小羊项目同款），按自己的支架装。</li>
<li><b>支持数据传输的 Type-C 线</b>、若干杜邦线；BL 与 VCC 都接 3V3。</li>
</ul>

<h2 id="wire">2 接线</h2>
<figure><img src="界面图/wiring.svg" alt="接线示意">
<figcaption>与既有项目完全相同的接线；接错一根就白屏，逐根核对。</figcaption></figure>
<table>
<tr><th>屏幕引脚</th><th>ESP32-S3 GPIO</th><th>说明</th></tr>
<tr><td>SCK</td><td>12</td><td>SPI 时钟</td></tr>
<tr><td>MOSI / SDA</td><td>11</td><td>SPI 数据</td></tr>
<tr><td>CS</td><td>10</td><td>片选</td></tr>
<tr><td>DC</td><td>9</td><td>数据/命令</td></tr>
<tr><td>RST</td><td>8</td><td>复位</td></tr>
<tr><td>BL / VCC</td><td>3V3</td><td>背光常亮，不占用 GPIO</td></tr>
<tr><td>GND</td><td>GND</td><td>共地</td></tr>
</table>

<h2 id="com">3 找 COM 口</h2>
<p>插上数据线，打开 Windows「设备管理器 → 端口（COM 和 LPT）」，记下类似 <code>USB 串行设备 (COM3)</code> 的编号。
看不到端口 = 线不传数据或驱动没装（CH343 / CH340 驱动在 <code>工具下载/</code> 有地址）。</p>

<h2 id="oneshot">4 一键烧录</h2>
<ol>
<li>解压整个包（任意路径，中文、带空格都行）。</li>
<li>双击 <code>一键烧录.bat</code>，输入 COM 口，直接回车默认 <code>COM3</code>。</li>
<li>等出现 <b>Hash of data verified</b> 与「完成」，约 1 分钟。</li>
</ol>
<figure><img src="界面图/flash-tool.svg" alt="烧录示意">
<figcaption>一键烧录等价于 esptool 把整片 16MB 镜像写 0x0；用图形工具时见第 5 节。</figcaption></figure>

<h2 id="flash">5 普通烧录（可选）</h2>
<p>用乐鑫 <b>Flash Download Tool 3.9.11</b>，芯片选 ESP32-S3，模式 Develop（不是 Factory），
SPI MODE <b>DIO</b>、SPEED <b>80MHz</b>、Flash Size <b>16MB</b>，四行全部勾选，波特率 460800：</p>
<pre>0x0       bootloader.bin
0x8000    partitions.bin
0xe000    boot_app0.bin
0x10000   divination.bin</pre>
<p>也可以只勾第一行、文件换成上一级目录的 <code>divination-merged-16MB.bin</code>（地址 0x0），
与一键烧录完全等价，二选一即可。<code>firmware/SHA256SUMS.txt</code> 可核对完整性。</p>

<h2 id="play">6 开机与手机连接</h2>
<ol>
<li>板子重启后屏幕是纯黑背景（透过分棱镜即透明），中央是缓慢浮动的 3D 器物，下方「卜 / 请选方式」。</li>
<li>手机 WiFi 连热点 <b>Divination</b>（无密码），提示「无互联网」时选<b>保持连接</b>。</li>
<li>浏览器打开 <b>http://192.168.4.1</b>。</li>
</ol>
<figure><img src="界面图/screen-idle.png" alt="待机画面" style="max-width:320px">
<figcaption>待机：3D 杯筊缓慢浮动，顶部是当前起卦法，下方「卜 / 请选方式」。</figcaption></figure>

<h2 id="ctrl">7 手机怎么操作</h2>
<figure><img src="界面图/web-ui.png" alt="手机控制台示意" style="max-width:420px">
<figcaption>手机控制台：上为与板子同步的 canvas 画面，下为五种方式、抽按钮、成像校准与详解区。</figcaption></figure>
<ul>
<li><b>选方式</b>：点五张卡片之一，板子与手机同时切到该起卦法的待机画面。</li>
<li><b>抽 · 起卦</b>：板子播放 2.2 秒 3D 动作，手机 canvas 同步；结束后同屏显示结果与卦象。</li>
<li><b>再抽一次</b>沿用当前方式换一个 seed；<b>回到待机</b>清空结果。</li>
<li><b>结果区</b>（手机专属）：卦名、简断、六爻（动爻带标记）、周易卦序、之卦。</li>
<li><b>详解区</b>（手机专属）：卦辞、卦象构成（上X下Y）、动爻、之卦、白话详解，以及本次起卦完整记录。</li>
<li><b>分棱镜成像 / 几何校准</b>：默认水平镜像 ★；垂直拉伸 100~220%、画面上下 -60~60px 实时调。</li>
<li><b>BOOT 键</b>（板上）：短按直接起一卦，长按换下一种起卦法。</li>
</ul>
<div class="warn">热点是本地 AP，不提供互联网；手机若自动切回家里 WiFi，就收不到板子页面。连上后别让它跳走。</div>

<h2 id="five">8 五种起卦法与 3D 动作</h2>
<p>五种方法各有专属 3D 器物与动作，结果完全由 <code>seed</code> 决定，板子与手机用同一套 LCG 各自复算，
所以两端画面、爻线、动爻标记严格一致。</p>

<h3>① 掷杯筊 JIAO</h3>
<div class="shots">
<figure><img src="界面图/screen-cast-jiao.png" alt="抛杯筊"><figcaption>两片朱漆月牙筊杯抛起、翻滚、落地。</figcaption></figure>
<figure><img src="界面图/screen-show-jiao.png" alt="圣筊与卦象"><figcaption>结果短语 + 六爻卦象 + 卦名简断。</figcaption></figure>
</div>
<p>朱漆木胎、中央圆凸两端尖椎，平坦面为阳、浮凸面为阴；两片落地朝向：<b>一平一凸 = 圣筊（允）</b>、两平 = 笑筊（再问）、两凸 = 阴筊（否）。
落定之数同时起一卦供参详；手机详解里给出两片各自朝向与筊相释义。</p>

<h3>② 六爻金钱卦 COINS</h3>
<div class="shots">
<figure><img src="界面图/screen-cast-coins.png" alt="摇铜钱"><figcaption>三枚黄铜方孔圆钱（乾隆通宝式）翻转摇落。</figcaption></figure>
<figure><img src="界面图/screen-show-coins.png" alt="结果与动爻"><figcaption>六爻结果、动爻标记与之卦提示。</figcaption></figure>
</div>
<p>外圆内方、内外郭与字口齐备，黄铜包浆色；三枚铜钱摇六次，自初爻至上爻成卦。<b>背为阳、字为阴</b>：一背少阳、二背少阴、三背<b>老阳（动爻）</b>、
无背<b>老阴（动爻）</b>；动爻变后得之卦。手机详解列出六摇每摇的「背/字」组合。</p>

<h3>③ 梅花易数 MEIHUA</h3>
<div class="shots">
<figure><img src="界面图/screen-cast-meihua.png" alt="数起卦"><figcaption>两枚竹木数牌旋转落定，中央叠出卦塔。</figcaption></figure>
<figure><img src="界面图/screen-show-meihua.png" alt="卦塔与卦象"><figcaption>上/下/动数、卦象与简断。</figcaption></figure>
</div>
<p>相传邵雍《梅花易数》以先天八卦数（乾一兑二离三震四巽五坎六艮七坤八）取上卦、下卦与动爻；
不动之卦为体、动爻所在之卦为用，按五行生克断体用关系。手机详解给出上/下卦名、起卦之数、动爻与体用结论。</p>

<h3>④ 蓍草大衍筮法 YARROW</h3>
<div class="shots">
<figure><img src="界面图/screen-cast-yarrow.png" alt="分蓍草"><figcaption>49 根干燥蓍草茎分二、揲四、成组摆动。</figcaption></figure>
<figure><img src="界面图/screen-show-yarrow.png" alt="策数与卦象"><figcaption>六爻策数 9/8/7/6 与卦象。</figcaption></figure>
</div>
<p>《易传·系辞上》：「大衍之数五十，其用四十有九」。49 根硬挺圆杆，断口露髓；每爻经<b>分二、挂一、揲四、归奇</b>三变，
得 36/32/28/24 策，除以四即 <b>9 老阳、8 少阴、7 少阳、6 老阴</b>；六爻共十八变而成卦，9 与 6 为动爻。
手机详解逐爻列出策数。</p>

<h3>⑤ 答案之书 BOOK</h3>
<div class="shots">
<figure><img src="界面图/screen-cast-book.png" alt="翻书页"><figcaption>线装《周易》书页绕脊立体翻动。</figcaption></figure>
<figure><img src="界面图/screen-show-book.png" alt="答案与卦象"><figcaption>《周易》经典短句 + 卦象。</figcaption></figure>
</div>
<p>翻页给出 24 句《周易》经传经典短句之一（如「元亨利贞」「自强不息」「反身修德」「穷则变」），
手机详解给出原句全文、逐句出处、白话解读与权威注本；同时按翻页之数起一卦可作参详。
<b>卜卦为文化娱乐，请勿据此作重大决定。</b></p>

<h2 id="look">9 画面与分棱镜成像</h2>
<div class="shots">
<figure><img src="界面图/screen-lcd-hmirror.png" alt="LCD 原始输出"><figcaption>① LCD 原始输出：整帧水平镜像，字左右相反但上下正常。</figcaption></figure>
<figure><img src="界面图/screen-prism-result.png" alt="棱镜成像后"><figcaption>② 分棱镜成像后：字是正的，卦名与简断落在卦象下方。</figcaption></figure>
</div>
<p>结果画面自上而下：<b>小尺寸 3D 器物</b> → 结果短语 → <b>六爻卦象</b>（阳爻整条、阴爻断开，
动爻琥珀色并带右侧标记）→ 卦名 → <code>NO.xx</code> 周易卦序 → 四字简断；有动爻时右侧给出之卦编号。
纯黑背景在棱镜里就是透明，除器物与文字外不画任何光晕或背景色；器物落地态居中占 75% 屏幕。</p>
<p>若斜着看棱镜把字压扁或像偏下，用手机「棱镜几何校准」的<b>垂直拉伸</b>与<b>画面上下</b>两条滑杆实时调；
「恢复默认校准」一键还原 <code>flip=1 / warp=100% / shift=0</code>。</p>

<h2 id="tech">10 技术说明</h2>
<ul>
<li><b>3D 引擎</b>：轻量面片渲染器，旋转矩阵（yaw/pitch/roll）→ 伪透视投影 → 深度排序（远面先画）→ 朗伯光照
（法线点乘光源 <code>-0.42/-0.55/0.72</code>，<code>0.30+0.70|d|</code>）。杯筊为 9×4 双层面片新月体（尖端露木胎）、
铜钱为 16 边形 + 外郭/内郭/方孔/字口、蓍草 49 根硬挺圆杆、线装书含题签/竖排墨字/四眼订线、
梅花为竹木数牌 + 三爻卦塔；<code>FIT[5]</code> 按各器物实测包围盒把主图案标定到 75% 居中舞台。</li>
<li><b>起卦算法</b>：32 位 LCG <code>s = s*1664525 + 1013904223</code>，由 seed 复算整次占卜；
64 卦数据含周易卦序、卦名、上下卦、卦辞、简断与白话详解，<code>HEX_BY_CODE</code> 由下/上卦三爻码查表。</li>
<li><b>两端一致</b>：固件 C++ 与网页 JS 用同一算法、同一字模位置、同一 3D 面片定义；
手机额外渲染详解区，板子只显示器物/结果/卦象。</li>
<li><b>成像与字节序</b>：<code>frameOut()</code> 用 <code>xLut/yLut</code> 查表做翻转、垂直预拉伸与平移，
并统一 <code>__builtin_bswap16</code>；240×240 RGB565 帧缓冲存内部 RAM，推屏缓冲存 PSRAM，25 FPS。</li>
<li><b>接口</b>：<code>/s</code> 状态（含 m/ph/gua/zhi/flip/warp/shift/fps）；
<code>/a?act=method&id=0..4</code>、<code>/a?act=cast&m=..&seed=..</code>、<code>/a?act=again</code>、
<code>flip / warp / shift / cal</code>。</li>
</ul>
<p>完整源码在 <code>源码/</code> 与 GitHub 仓库，含 <code>gen_hex.py</code>（64 卦数据）、
<code>gen_font.py</code>（16×16 中文字模）、<code>gen_bu_preview.py</code>（与固件同构的屏幕画面模拟器）、
<code>gen_bu_ui.py</code>、<code>gen_bu_doc.py</code>、<code>build_bu_pkg.py</code>、<code>build_bu_repo.py</code>、
<code>patch_v11.py</code>（V1.1 三端同构补丁）。</p>

<h2 id="trouble">11 故障速查</h2>
<table>
<tr><th>现象</th><th>处理</th></tr>
<tr><td>设备管理器没有 COM 口</td><td>换明确支持数据传输的 Type-C 线；装 CH343/CH340 驱动</td></tr>
<tr><td>烧录失败 / 一直等待</td><td>确认 COM 号、关掉串口监视器；按住 BOOT 再试；波特率改 115200</td></tr>
<tr><td>白屏 / 彩虹油膜色</td><td>核对第 2 节接线；确认烧的是本项目 16MB 镜像（字节序已修）</td></tr>
<tr><td>手机连上但打不开网页</td><td>关掉蜂窝数据、选「保持连接」，别让手机自动切回家里 WiFi；手动输 192.168.4.1</td></tr>
<tr><td>棱镜里字反 / 上下颠倒</td><td>网页「分棱镜成像」换一种翻转；默认水平镜像 ★ 适用于一次反射式棱镜</td></tr>
<tr><td>字被压扁 / 偏出棱镜窗口</td><td>用「棱镜几何校准」两条滑杆调，或点「恢复默认校准」</td></tr>
<tr><td>板子与手机结果不同</td><td>刷新手机页面（<code>/s</code> 每 400ms 同步一次 seed 与相位）</td></tr>
</table>

<div class="good">
<b>玩得开心。</b>五种起卦法、64 卦与全部界面图、源码、GitHub 仓库都在本目录里；
卜卦为传统文化娱乐与 3D 显示演示，请勿据此作重大决定。
</div>
"""


def main():
    html = ("<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<title>卜 · 3D 卜卦台：从买到玩</title>\n<style>" + CSS + "</style>\n</head>\n<body>\n"
            + BODY + "\n</body>\n</html>\n")
    for p in OUTS:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(html)
        print(p, len(html), "bytes")
    # 引用图片校验
    import re
    miss = []
    for img in re.findall(r'<img src="界面图/([^"]+)"', html):
        for base in (r"E:\单片机项目\卜", r"E:\单片机项目\卜\卜-一键包"):
            if not os.path.exists(os.path.join(base, "界面图", img)):
                miss.append(os.path.join(base, "界面图", img))
    print("image refs:", len(re.findall(r'<img src="界面图/([^"]+)"', html)), "missing:", len(miss))
    for m in miss: print("  MISSING", m)
    if miss: raise SystemExit("missing interface images")


if __name__ == "__main__":
    main()
