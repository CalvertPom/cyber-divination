#pragma once
// 手机网页 · 卜 / 3D 卜卦台：连热点 Divination 后打开 http://192.168.4.1
// canvas 显示的是「经分棱镜成像后」看到的画面，与板子同一套 3D 面片/算法/seed；
// 手机额外显示卦辞、卦象构成、动爻、之卦、白话详解与各起卦法的完整记录。
static const char WEB_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>卜 · 3D 卜卦台</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;color:#dbe6f0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;
  background:#05070b;background-image:
   radial-gradient(circle at 18% 8%,rgba(96,62,20,.20),transparent 46%),
   radial-gradient(circle at 88% 70%,rgba(20,70,86,.20),transparent 46%),
   linear-gradient(rgba(90,120,140,.045) 1px,transparent 1px),
   linear-gradient(90deg,rgba(90,120,140,.045) 1px,transparent 1px);
  background-size:auto,auto,30px 30px,30px 30px;min-height:100vh;padding:12px 12px 30px}
.mono{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace}
.wrap{max-width:470px;margin:0 auto}
header{position:relative;border:1px solid #6b5326;background:rgba(14,10,5,.86);
  padding:10px 14px;margin-bottom:12px;box-shadow:0 0 22px rgba(190,140,50,.14) inset}
header:before,header:after{content:"";position:absolute;width:12px;height:12px;border:2px solid #ffb454}
header:before{left:-1px;top:-1px;border-right:0;border-bottom:0}
header:after{right:-1px;bottom:-1px;border-left:0;border-top:0}
h1{margin:0;font-size:17px;letter-spacing:4px;color:#ffe6bd;font-weight:600}
.sub{font-size:10px;letter-spacing:2px;color:#9a7b48;margin-top:4px}
.online{position:absolute;right:12px;top:12px;font-size:9px;color:#4ce0b0;letter-spacing:1px}
.online i{display:inline-block;width:6px;height:6px;border-radius:50%;background:#4ce0b0;
  box-shadow:0 0 8px #4ce0b0;margin-right:5px;animation:bl 1.6s infinite}
@keyframes bl{50%{opacity:.35}}
.chart{position:relative;border:1px solid #6b5326;background:#000;padding:8px;
  box-shadow:0 0 26px rgba(190,140,50,.14)}
canvas{display:block;width:100%;height:auto}
.tag{position:absolute;font-size:9px;letter-spacing:1px;color:#ffb454;
  background:rgba(8,6,3,.8);padding:3px 7px;border:1px solid #6b5326}
.tag.tl{left:8px;top:8px}.tag.tr{right:8px;top:8px;color:#4ce0b0;border-color:#1d6b58}
.bar{display:flex;justify-content:space-between;font-size:10px;color:#8a7b62;
  letter-spacing:1px;margin:8px 2px 14px}
.bar b{color:#4ce0b0;font-weight:500}
.sec{font-size:10px;letter-spacing:3px;color:#b39258;margin:16px 2px 8px;
  border-left:2px solid #ffb454;padding-left:8px}
.methods{display:grid;grid-template-columns:repeat(2,1fr);gap:7px}
.mt{border:1px solid #5b4a2c;background:rgba(20,16,10,.82);padding:10px 8px;cursor:pointer;transition:.15s;position:relative}
.mt .no{font-size:9px;color:#8a7b62;letter-spacing:1px}
.mt .cn{font-size:15px;color:#f0e2c8;margin:4px 0 3px;letter-spacing:1px}
.mt .en{font-size:8px;color:#8a7b62;letter-spacing:1px}
.mt.on{border-color:#ffb454;background:rgba(70,44,12,.62);box-shadow:0 0 16px rgba(255,180,84,.24)}
.mt.on .cn{color:#ffd08a}
.mt.on:before{content:"";position:absolute;left:0;top:0;width:100%;height:2px;background:#ffb454}
.mt.wide{grid-column:span 2}
.row{display:flex;gap:8px;margin-top:10px}
button{flex:1;border:1px solid #5b4a2c;background:rgba(22,17,10,.9);color:#f0e2c8;
  font-size:13px;padding:11px 4px;letter-spacing:1px;cursor:pointer;transition:.12s}
button:active,button.hit{background:rgba(180,120,40,.42);border-color:#ffb454}
button.big{font-size:17px;padding:15px 4px;letter-spacing:5px;border-color:#ffb454;color:#ffd08a;
  background:rgba(70,44,12,.6)}
button.tog{font-size:11px;padding:9px 2px}
button.tog.off{color:#6a5c46;border-color:#3b3223}
button.sm{flex:0 0 52px;font-size:17px;padding:9px 0}
.card{border:1px solid #4b4030;background:rgba(12,11,8,.88);padding:12px;margin-top:8px}
.card h2{margin:0 0 8px;font-size:13px;color:#ffd08a;letter-spacing:2px;font-weight:600}
.kv{display:flex;justify-content:space-between;font-size:11px;color:#a9987a;padding:4px 0;
  border-bottom:1px dashed #332b1e}
.kv b{color:#e8dcc4;font-weight:500}
.gua{font-size:22px;color:#ffe6bd;letter-spacing:4px;text-align:center;margin:6px 0}
.gua .duan{display:block;font-size:11px;color:#ffb454;letter-spacing:3px;margin-top:5px}
.yao{margin:10px auto;width:150px}
.yl{height:7px;margin:5px 0;display:flex;gap:9px;justify-content:center}
.yl i{display:block;height:7px;background:#dfe9ee;box-shadow:0 1px 0 rgba(0,0,0,.7)}
.yl i.yang{width:150px}.yl i.yin{width:66px}
.yl.mv i{background:#ffb454}
.yl .dot{width:5px;height:5px;border-radius:50%;background:#ffb454;margin-left:5px;align-self:center}
.txt{font-size:12px;line-height:1.9;color:#c7bda6;margin-top:8px}
.txt b{color:#ffd08a;font-weight:500}
.mini{font-size:10px;color:#8a7b62;line-height:1.8;margin-top:8px}
.coins{display:grid;grid-template-columns:repeat(6,1fr);gap:4px;margin-top:8px}
.coins div{border:1px solid #3b3223;padding:5px 2px;text-align:center;font-size:9px;color:#a9987a}
.coins div b{display:block;font-size:11px;color:#ffd08a;margin-top:3px;font-weight:500}
.coins div.hit{border-color:#ffb454;background:rgba(70,44,12,.5)}
.zoom{display:flex;align-items:center;gap:10px;margin-top:10px;font-size:10px;color:#8a7b62}
input[type=range]{flex:1;-webkit-appearance:none;appearance:none;height:3px;background:#5b4a2c;outline:none}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:16px;height:16px;
  border:2px solid #ffb454;background:#161108;border-radius:0;cursor:pointer}
.v{font-size:12px;color:#ffb454;min-width:40px;text-align:right}
.hint{font-size:10px;line-height:1.9;color:#8a7b62;margin-top:16px;
  border-top:1px solid #33291a;padding-top:10px}
.hint b{color:#d8c49c;font-weight:500}
.toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%);
  background:rgba(20,14,6,.96);border:1px solid #ffb454;color:#ffc678;
  font-size:12px;padding:9px 18px;opacity:0;transition:.25s;pointer-events:none;letter-spacing:1px}
.toast.show{opacity:1}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>卜 · 3D 卜卦台</h1>
    <div class="sub mono">PRISM CASTING STAGE / DIVINATION</div>
    <div class="online mono"><i></i>SYS ONLINE</div>
  </header>

  <div class="chart">
    <canvas id="cv" width="240" height="240"></canvas>
    <div class="tag tl mono">BU / 01</div>
    <div class="tag tr mono" id="tagPh">IDLE</div>
  </div>
  <div class="bar mono"><span>AP <b>DIVINATION</b></span><span id="stM">JIAO</span><span id="stFps">FPS --</span></div>

  <div class="sec mono">SELECT METHOD / 选择起卦法</div>
  <div class="methods" id="mts"></div>

  <div class="sec mono">CAST / 起卦</div>
  <div class="row"><button class="big" onclick="cast()">抽 · 起 卦</button></div>
  <div class="row"><button class="tog" onclick="again()">再抽一次</button>
    <button class="tog off" onclick="act('act=method&id='+S.m)">回到待机</button></div>

  <div class="sec mono">RESULT &amp; HEXAGRAM / 结果与卦象（与屏幕同屏）</div>
  <div class="card" id="resCard"><div class="mini">尚未起卦。选一种起卦法，点「抽 · 起卦」。</div></div>

  <div class="sec mono">DETAIL / 详解（手机独有）</div>
  <div class="card" id="detCard"><div class="mini">起卦后这里显示卦辞、卦象构成、动爻、之卦、白话详解，以及本次起卦的完整记录。</div></div>

  <div class="sec mono">PRISM IMAGING / 分棱镜成像</div>
  <div class="row" id="flips"></div>

  <div class="sec mono">PRISM CALIBRATION / 棱镜几何校准</div>
  <div class="row"><span class="mono" style="font-size:10px;color:#8a7b62">垂直拉伸</span>
    <input type="range" id="wr" min="100" max="220" value="100" oninput="setWarp(this.value)">
    <span class="mono v" id="wv">100%</span></div>
  <div class="row"><span class="mono" style="font-size:10px;color:#8a7b62">画面上下</span>
    <input type="range" id="sr" min="-60" max="60" value="0" oninput="setShift(this.value)">
    <span class="mono v" id="sv">0</span></div>
  <div class="row"><button class="tog" onclick="resetCal()">恢复默认校准</button></div>

  <div class="hint">
    板子自建热点 <b>DIVINATION</b>（无密码），浏览器打开 <b>192.168.4.1</b>。<br>
    五种起卦法：<b>掷杯筊</b>（抛两片月牙杯筊，圣/笑/阴筊）、<b>六爻金钱卦</b>（三枚铜钱摇六次，辨老阴老阳动爻）、
    <b>梅花易数</b>（先天八卦数起卦、体用动爻）、<b>蓍草大衍筮法</b>（分二挂一揲四归奇，三变成爻、十八变成卦）、
    <b>答案之书</b>（翻页给一句答案）。<br>
    点时播放<b>对应 3D 动作</b>，随后定格结果与<b>六爻卦象</b>；屏幕和网页 canvas <b>同步显示同一套画面</b>，
    手机这里额外给出<b>卦辞、动爻、之卦与白话详解</b>。<br>
    <b>字体正反</b>：一次反射式分棱镜做的是左右（水平）镜像，所以板子输出前做整帧水平镜像补偿（默认 <b>flip=1 水平镜像</b>），
    透过棱镜看到的字是正的、卦名落在卦象下方。若字上下颠倒或跑到上方，在「分棱镜成像」里换一种翻转即可。<br>
    画面<b>纯黑背景</b>在棱镜里即透明；除器物、卦象与文字外不画任何光晕。斜看棱镜会把画面压扁或偏移，
    用「垂直拉伸」「画面上下」校准，直到字正、卦象居中。<br>
    板子 <b>BOOT</b> 键短按再抽一次，长按切换下一种起卦法。
  </div>
</div>
<div class="toast mono" id="toast"></div>

<script>
var M=[
 {cn:"掷杯筊",en:"JIAO"},{cn:"六爻金钱卦",en:"COINS"},{cn:"梅花易数",en:"MEIHUA"},
 {cn:"蓍草大衍筮法",en:"YARROW"},{cn:"答案之书",en:"BOOK"}];
var JIAO_CN=["阴筊 否","圣筊 允","笑筊 再问"];
var ANS_SHORT=["可以","再等等","别急","换方向","顺自然","不宜动","放手做","再问一次","静观","把握","需助力","先停止","会好转","别比较","说实话","值得","不值得","等回音","小心","大胆些","先休息","重来","守住","向前"];
var ANS_FULL=["是的，可以。现在条件已经够了，别再犹豫。","再等等，时机还差一点，急不得。","别急，先把手上的事做完。","换个方向试试，原来那条路走不通。","顺其自然，别强行控制结果。","现在不宜行动，静守为上。","放手去做，顾虑太多反而误事。","心意未定，把问题说清楚再问一次。","静观其变，答案会自己浮现。","把握当下，机会只来一次。","需要别人帮忙，别一个人扛。","先停下来，你已经在透支了。","会好转，最难的一段已经过去。","别和别人比，走自己的节奏。","说实话，你心里早就有答案了。","值得，代价可以承受。","不值得，及时止损更明智。","等一个回音，主动去问没坏处。","小心，细节里藏着坑。","大胆一些，你比自己想的更有把握。","先休息，疲惫时的判断不可靠。","推倒重来，反而更省时间。","守住现有的，别贪多。","向前一步，别回头看。"];
var YAO_NAME=["初爻","二爻","三爻","四爻","五爻","上爻"];
var FIVE={"乾":"金","兑":"金","离":"火","震":"木","巽":"木","坎":"水","艮":"土","坤":"土"};
var SHENG={"金":"水","水":"木","木":"火","火":"土","土":"金"};
var KE={"金":"木","木":"土","土":"水","水":"火","火":"金"};
// ---- HEXDATA_BEGIN (generated by gen_hex.py, do not edit) ----
// ---- HEXDATA_BEGIN (generated by gen_hex.py, do not edit) ----
var HEX=[{"n":"乾为天","u":"乾","l":"乾","ci":"元亨利贞","duan":"刚健进取","detail":"六爻纯阳，天行健。宜主动开创、自强不息，但亢龙有悔，位极时须收敛锋芒，忌刚愎自用。","code":63},{"n":"坤为地","u":"坤","l":"坤","ci":"元亨，利牝马之贞","duan":"厚德承载","detail":"六爻纯阴，地势坤。宜顺承包容、厚积待时，不宜争先出头；守正居后反得长远。","code":0},{"n":"水雷屯","u":"坎","l":"震","ci":"元亨利贞，勿用有攸往","duan":"初生艰难","detail":"雷雨之动，草创之初盘桓不进。宜立根基、寻助力，勿急于远行扩张。","code":17},{"n":"山水蒙","u":"艮","l":"坎","ci":"亨。匪我求童蒙","duan":"启蒙待教","detail":"山下出泉，蒙昧未开。宜虚心求教、循序启发，切忌自以为是而妄动。","code":34},{"n":"水天需","u":"坎","l":"乾","ci":"有孚，光亨，贞吉","duan":"待时守正","detail":"云上于天，需即等待。险在前而不陷，宜养精蓄锐、备好粮草，时机至则利涉大川。","code":23},{"n":"天水讼","u":"乾","l":"坎","ci":"有孚窒惕，中吉终凶","duan":"止讼勿争","detail":"天与水违行，争讼之象。宜中途和解、退一步想，把官司打到底反致凶。","code":58},{"n":"地水师","u":"坤","l":"坎","ci":"贞，丈人吉，无咎","duan":"纪律统众","detail":"地中有水，兵众之象。宜师出有名、纪律严明、任老成之人，忌轻启争端。","code":2},{"n":"水地比","u":"坎","l":"坤","ci":"吉。原筮，元永贞","duan":"亲附择主","detail":"地上有水，亲密相比。宜择善而从、及早结盟，迟疑不前者失其时机。","code":16},{"n":"风天小畜","u":"巽","l":"乾","ci":"亨。密云不雨","duan":"小蓄待发","detail":"风行天上，力量尚小。密云不雨，宜小步积累、修文德，暂不可大举。","code":55},{"n":"天泽履","u":"乾","l":"兑","ci":"履虎尾，不咥人","duan":"谨慎前行","detail":"上天下泽，践履之象。如踩虎尾，宜守礼谨慎、柔顺应刚，则虽危不伤。","code":59},{"n":"地天泰","u":"坤","l":"乾","ci":"小往大来，吉亨","duan":"通泰安和","detail":"天地交而万物通，内阳外阴。宜顺势进取、上下沟通，然泰极将否，须思居安思危。","code":7},{"n":"天地否","u":"乾","l":"坤","ci":"否之匪人，不利君子贞","duan":"闭塞守静","detail":"天地不交，内阴外阳。宜俭德避难、收敛退守，不可荣以禄、强求通达。","code":56},{"n":"天火同人","u":"乾","l":"离","ci":"同人于野，亨","duan":"同心协作","detail":"天与火同明，与人同心。宜公开坦荡、广结同志，忌偏私结党。","code":61},{"n":"火天大有","u":"离","l":"乾","ci":"元亨","duan":"丰盛有得","detail":"火在天上，无所不照。盛大富有之时宜顺天休命、谦以自处，满而不溢。","code":47},{"n":"地山谦","u":"坤","l":"艮","ci":"亨，君子有终","duan":"谦逊有终","detail":"地中有山，高而不显。裒多益寡，称物平施；谦者受益，凡事留余地则终吉。","code":4},{"n":"雷地豫","u":"震","l":"坤","ci":"利建侯行师","duan":"顺以动","detail":"雷出地上，阳气舒发。宜顺势而动、和乐有度，忌沉溺安逸、迟疑不决。","code":8},{"n":"泽雷随","u":"兑","l":"震","ci":"元亨利贞，无咎","duan":"随时顺变","detail":"泽中有雷，随时而动。宜随正道、从善如流，不可随波逐流失其主见。","code":25},{"n":"山风蛊","u":"艮","l":"巽","ci":"元亨，利涉大川","duan":"整治积弊","detail":"山下有风，蛊为积久生弊。宜振民育德、拨乱反正，先甲三日筹谋、后甲三日落实。","code":38},{"n":"地泽临","u":"坤","l":"兑","ci":"元亨利贞，至于八月有凶","duan":"临事而惧","detail":"泽上有地，二阳渐长。宜居高临下、教思无穷，然盛极必衰，须防八月之凶。","code":3},{"n":"风地观","u":"巽","l":"坤","ci":"盥而不荐，有孚颙若","duan":"静观省察","detail":"风行地上，观民设教。宜旁观审视、以诚示人，不宜贸然行动。","code":48},{"n":"火雷噬嗑","u":"离","l":"震","ci":"亨。利用狱","duan":"明断去碍","detail":"雷电合章，颐中有物。宜明罚敕法、果断除去梗阻，小事可成。","code":41},{"n":"山火贲","u":"艮","l":"离","ci":"亨。小利有攸往","duan":"文饰适度","detail":"山下有火，文明以止。宜修饰仪节、增色添彩，然贲极返素，不可华而不实。","code":37},{"n":"山地剥","u":"艮","l":"坤","ci":"不利有攸往","duan":"剥落宜止","detail":"山附于地，五阴剥一阳。宜厚下安宅、静待复生，此时不宜有所往。","code":32},{"n":"地雷复","u":"坤","l":"震","ci":"亨。反复其道，七日来复","duan":"一阳来复","detail":"雷在地中，阳气复苏。宜顺天休息、改过迁善，微阳初生当善养勿扰。","code":1},{"n":"天雷无妄","u":"乾","l":"震","ci":"元亨利贞，其匪正有眚","duan":"无妄守正","detail":"天下雷行，物与无妄。宜顺天应时、不存妄念；若动机不正则有灾眚。","code":57},{"n":"山天大畜","u":"艮","l":"乾","ci":"利贞，不家食吉","duan":"厚积畜德","detail":"天在山中，所畜者大。宜多识前言往行、蓄德蓄力，终可利涉大川。","code":39},{"n":"山雷颐","u":"艮","l":"震","ci":"贞吉。观颐，自求口实","duan":"慎言节食","detail":"山下有雷，颐养之象。宜慎言语、节饮食，养正自助，不妄求于人。","code":33},{"n":"泽风大过","u":"兑","l":"巽","ci":"栋桡，利有攸往","duan":"负重非常","detail":"泽灭木，本末俱弱而中过强。宜非常之时行非常之事，独立不惧，然须防栋桡之危。","code":30},{"n":"坎为水","u":"坎","l":"坎","ci":"有孚，维心亨","duan":"重险守心","detail":"水洊至，习坎重险。宜心诚有孚、行险而不失其信，常德行、习教事。","code":18},{"n":"离为火","u":"离","l":"离","ci":"利贞，亨。畜牝牛吉","duan":"附丽守正","detail":"明两作离，大人继明照四方。宜附丽正道、柔顺畜养，忌浮躁明察太过。","code":45},{"n":"泽山咸","u":"兑","l":"艮","ci":"亨，利贞，取女吉","duan":"感应相与","detail":"山上有泽，二气感应。宜以虚受人、真诚相感，少男少女相与，利于结合。","code":28},{"n":"雷风恒","u":"震","l":"巽","ci":"亨，无咎，利贞","duan":"恒久守常","detail":"雷风相与，恒久不已。宜立不易之方、持之以恒，忌朝令夕改、浚恒求深。","code":14},{"n":"天山遯","u":"乾","l":"艮","ci":"亨，小利贞","duan":"退避全身","detail":"天下有山，阴长阳消。宜见几而退、远小人不恶而严，退乃为日后之进。","code":60},{"n":"雷天大壮","u":"震","l":"乾","ci":"利贞","duan":"壮而守礼","detail":"雷在天上，四阳盛长。宜非礼弗履，壮于外而正于内；恃强妄动则羝羊触藩。","code":15},{"n":"火地晋","u":"离","l":"坤","ci":"康侯用锡马蕃庶","duan":"上进明朗","detail":"明出地上，顺而丽乎大明。宜自昭明德、稳步晋升，昼日三接，进宜以正。","code":40},{"n":"地火明夷","u":"坤","l":"离","ci":"利艰贞","duan":"韬光养晦","detail":"明入地中，光明受伤。宜内文明而外柔顺、晦其明以避祸，艰贞自守。","code":5},{"n":"风火家人","u":"巽","l":"离","ci":"利女贞","duan":"齐家有道","detail":"风自火出，家道之始。宜言有物、行有恒，各正其位，家齐而后可及外。","code":53},{"n":"火泽睽","u":"离","l":"兑","ci":"小事吉","duan":"同中求异","detail":"上火下泽，二女同居其志不同。宜以同而异、求同存异，小事可合，大事勿强。","code":43},{"n":"水山蹇","u":"坎","l":"艮","ci":"利西南，不利东北","duan":"险阻知反","detail":"山上有水，蹇难在前。宜见险而止、反身修德，往西南得朋、东北则穷。","code":20},{"n":"雷水解","u":"震","l":"坎","ci":"利西南，无所往","duan":"解除释难","detail":"雷雨作，天地解而百果草木皆甲坼。宜赦过宥罪、速解夙怨，解后宜静养。","code":10},{"n":"山泽损","u":"艮","l":"兑","ci":"有孚，元吉，无咎","duan":"损己益人","detail":"山下有泽，损下益上。宜惩忿窒欲、损有余以补不足，有孚则元吉。","code":35},{"n":"风雷益","u":"巽","l":"震","ci":"利有攸往，利涉大川","duan":"益下进取","detail":"风雷相益，损上益下。宜见善则迁、有过则改，趁时大有作为。","code":49},{"n":"泽天夬","u":"兑","l":"乾","ci":"扬于王庭，孚号有厉","duan":"决断去邪","detail":"泽上于天，五阳决一阴。宜刚决柔、公开声讨，然须孚号有厉、告自邑不利即戎。","code":31},{"n":"天风姤","u":"乾","l":"巽","ci":"女壮，勿用取女","duan":"不期而遇","detail":"天下有风，一阴初生于下。宜施命诰四方、防微杜渐，遇合不可长久倚恃。","code":62},{"n":"泽地萃","u":"兑","l":"坤","ci":"亨。王假有庙","duan":"聚集人心","detail":"泽上于地，万物萃聚。宜除戎器、戒不虞，聚以正道，见大人则亨。","code":24},{"n":"地风升","u":"坤","l":"巽","ci":"元亨，用见大人","duan":"顺势上升","detail":"地中生木，积小以高大。宜顺德积渐、稳步上达，勿期一蹴而就。","code":6},{"n":"泽水困","u":"兑","l":"坎","ci":"亨，贞，大人吉","duan":"困而守志","detail":"泽无水，刚为柔掩。宜致命遂志、静守待援，有言不信，多言无益。","code":26},{"n":"水风井","u":"坎","l":"巽","ci":"改邑不改井，无丧无得","duan":"养民不穷","detail":"木上有水，井养而不穷。宜劳民劝相、守常修德，井泥不食则当淘治。","code":22},{"n":"泽火革","u":"兑","l":"离","ci":"巳日乃孚，元亨利贞","duan":"顺天变革","detail":"泽中有火，水火相息。宜治历明时、待孚而后革，悔亡在于时机与诚信。","code":29},{"n":"火风鼎","u":"离","l":"巽","ci":"元吉，亨","duan":"鼎新养贤","detail":"木上有火，鼎烹物以养人。宜正位凝命、革故鼎新，柔进上行得中而应刚。","code":46},{"n":"震为雷","u":"震","l":"震","ci":"亨。震来虩虩","duan":"惊而能省","detail":"洊雷震，君子以恐惧修省。突发之变宜镇定自省，笑言哑哑，不失其匕鬯。","code":9},{"n":"艮为山","u":"艮","l":"艮","ci":"艮其背，不获其身","duan":"止于当止","detail":"兼山艮，时止则止、时行则行。宜思不出其位，静定其心，止欲而后无咎。","code":36},{"n":"风山渐","u":"巽","l":"艮","ci":"女归吉，利贞","duan":"循序渐进","detail":"山上有木，渐长渐高。宜居贤德善俗、循序而进，如鸿雁渐于干、磐、陆。","code":52},{"n":"雷泽归妹","u":"震","l":"兑","ci":"征凶，无攸利","duan":"名分宜正","detail":"泽上有雷，少女从长男。宜永终知敝、正其名分，躁进苟合则征凶。","code":11},{"n":"雷火丰","u":"震","l":"离","ci":"亨。王假之，勿忧","duan":"丰大防蔽","detail":"雷电皆至，明以动故丰。宜折狱致刑、日中则昃之戒，丰其蔀时须防遮蔽。","code":13},{"n":"火山旅","u":"离","l":"艮","ci":"小亨，旅贞吉","duan":"羁旅守柔","detail":"山上有火，旅无所居。宜明慎用刑、柔顺谦下，旅途之中不可妄自尊大。","code":44},{"n":"巽为风","u":"巽","l":"巽","ci":"小亨，利有攸往","duan":"柔顺申命","detail":"随风巽，君子以申命行事。宜谦顺深入、反复申明，顺而后入，忌优柔寡断。","code":54},{"n":"兑为泽","u":"兑","l":"兑","ci":"亨，利贞","duan":"和悦以正","detail":"丽泽兑，朋友讲习。宜以和悦待人、以正道相孚，来兑之佞则凶。","code":27},{"n":"风水涣","u":"巽","l":"坎","ci":"亨。王假有庙","duan":"涣散复聚","detail":"风行水上，涣而离散。宜享帝立庙、收摄人心，涣其群则元吉。","code":50},{"n":"水泽节","u":"坎","l":"兑","ci":"亨。苦节不可贞","duan":"节制有度","detail":"泽上有水，节以制度。宜制数度、议德行，节而不过；苦节则不可久守。","code":19},{"n":"风泽中孚","u":"巽","l":"兑","ci":"豚鱼吉，利涉大川","duan":"诚信感物","detail":"泽上有风，中孚信及豚鱼。宜议狱缓死、中心诚信，虚中以应则吉。","code":51},{"n":"雷山小过","u":"震","l":"艮","ci":"亨，利贞。可小事","duan":"小有过越","detail":"山上有雷，小者过而亨。宜行过乎恭、丧过乎哀、用过乎俭，不宜上宜下。","code":12},{"n":"水火既济","u":"坎","l":"离","ci":"亨小，利贞，初吉终乱","duan":"已成防乱","detail":"水在火上，六爻皆正而既济。宜思患而豫防之，初吉之后须防终止则乱。","code":21},{"n":"火水未济","u":"离","l":"坎","ci":"亨。小狐汔济","duan":"未成待续","detail":"火在水上，六爻皆失位而未济。宜慎辨物居方，濡其尾则无攸利，事未终尚可图。","code":42}];
var TRI_CODE8=[7,3,5,1,6,2,4,0];var TRI_NAMES8=["乾","兑","离","震","巽","坎","艮","坤"];
var HEX_BY_CODE=[1,23,6,18,14,35,45,10,15,50,39,53,61,54,31,33,7,2,28,59,38,62,47,4,44,16,46,57,30,48,27,42,22,26,3,40,51,21,17,25,34,20,63,37,55,29,49,13,19,41,58,60,52,36,56,8,11,24,5,9,32,12,43,0];
// ---- HEXDATA_END ----
// ---- HEXDATA_END ----

var S={m:0,ph:0,seed:0,t:0,gua:0,zhi:0,jiao:1,ans:0,flip:1,warp:100,shift:0,fps:0};
var FLIPS=["不翻转","水平镜像 ★","180° 翻转","垂直镜像"];
var CAST_MS=2200;
var cv=document.getElementById('cv'),ctx=cv.getContext('2d');
var W=240,H=240,CX=120,CY=106;
var animStart=0,cast=null,lastSeed=-1,lastM=-1;

function show(t){var e=document.getElementById('toast');e.textContent=t;e.classList.add('show');
 clearTimeout(show.t);show.t=setTimeout(function(){e.classList.remove('show')},1300);}
function act(q){fetch('/a?'+q).then(function(r){return r.text()}).then(function(t){if(t!=='ok')show(t);});}
function now(){return (typeof performance!=='undefined')?performance.now():Date.now();}

// ---------- 与固件同构：LCG 随机 + 五种起卦算法 ----------
function computeCast(m,seed){
 var st=seed>>>0;
 function nx(){st=(Math.imul(1664525,st)+1013904223)>>>0;return st;}
 function rf(){return (st>>>8)/16777216;}
 var c={m:m,seed:seed,yao:[0,0,0,0,0,0],chg:[0,0,0,0,0,0],jiao:1,jiaoFace:[0,0],
        ans:0,mh:[0,0,0],coins:new Array(18).fill(0),yarrow:new Array(6).fill(0),gua:0,zhi:0};
 if(m===0){
  for(var k=0;k<2;k++)c.jiaoFace[k]=rf()<.5?0:1;
  var s=c.jiaoFace[0]+c.jiaoFace[1];c.jiao=s===1?1:(s===2?2:0);
  for(var i=0;i<6;i++)c.yao[i]=rf()<.5?0:1;
 }else if(m===1){
  for(var k2=0;k2<6;k2++){var bk=0;for(var q=0;q<3;q++){
    var b=rf()<.5?1:0;c.coins[k2*3+q]=b;bk+=b;}
   c.yao[k2]=(bk===0||bk===2)?0:1;c.chg[k2]=(bk===0||bk===3)?1:0;}
 }else if(m===2){
  var n1=1+nx()%8,n2=1+nx()%8,tt=1+nx()%6;
  c.mh=[n1,n2,tt];
  var u8=(n1+n2)%8;if(u8===0)u8=8;
  var l8=(n1+n2+tt)%8;if(l8===0)l8=8;
  var d6=(n1+n2+tt)%6;if(d6===0)d6=6;
  for(var j=0;j<3;j++){c.yao[j]=(TRI_CODE8[l8-1]>>j)&1;c.yao[j+3]=(TRI_CODE8[u8-1]>>j)&1;}
  c.chg[d6-1]=1;
 }else if(m===3){
  for(var k3=0;k3<6;k3++){var N=49;
   for(var b2=0;b2<3;b2++){var L=1+Math.floor(rf()*(N-2)),R=N-L;L-=1;
    var lr=L%4;if(!lr)lr=4;var rr=R%4;if(!rr)rr=4;N-=(1+lr+rr);}
   var val=Math.floor(N/4);c.yarrow[k3]=val;
   c.yao[k3]=(val===9||val===7)?1:0;c.chg[k3]=(val===9||val===6)?1:0;}
 }else{
  c.ans=nx()%24;for(var i2=0;i2<6;i2++)c.yao[i2]=rf()<.5?0:1;
 }
 function codeOf(y,b){return y[b]+2*y[b+1]+4*y[b+2];}
 function guaOf(y){return HEX_BY_CODE[(codeOf(y,3)<<3)|codeOf(y,0)];}
 c.gua=guaOf(c.yao);
 var y2=c.yao.slice(),any=false;
 for(var i3=0;i3<6;i3++)if(c.chg[i3]){y2[i3]^=1;any=true;}
 c.zhi=any?guaOf(y2):c.gua;
 return c;
}

// ---------- 与固件同构：3D 面片引擎 ----------
function C5(r,g,b){return [r*255/31,g*255/63,b*255/31];}
var CL={black:C5(0,0,0),cyan:C5(6,40,50),bright:C5(14,56,62),white:C5(31,63,31),
 amber:C5(31,40,8),gold:C5(30,44,14),goldD:C5(17,27,7),copper:C5(12,30,17),
 wood:C5(24,12,4),woodL:C5(30,22,8),paper:C5(44,42,33),paperD:C5(28,26,20),
 cover:C5(14,9,5),straw:C5(25,34,12),strawD:C5(14,20,7),dim:C5(3,14,20)};
function shade(c,f){return [Math.min(255,c[0]*f),Math.min(255,c[1]*f),Math.min(255,c[2]*f)];}
function css(c){return 'rgb('+(c[0]|0)+','+(c[1]|0)+','+(c[2]|0)+')';}
var MV=[],MF=[],gs=1,gys=0;
function ox(o){return {cy:Math.cos(o.yaw),sy:Math.sin(o.yaw),cp:Math.cos(o.pitch),
 sp:Math.sin(o.pitch),cr:Math.cos(o.roll),sr:Math.sin(o.roll),tx:o.tx,ty:o.ty,tz:o.tz};}
function xf(o,x,y,z){var X=x*o.cy+z*o.sy,Z=-x*o.sy+z*o.cy,Y=y;
 var Y2=Y*o.cp-Z*o.sp,Z2=Y*o.sp+Z*o.cp;
 var X3=X*o.cr-Y2*o.sr,Y3=X*o.sr+Y2*o.cr;
 return {x:X3+o.tx,y:Y3+o.ty,z:Z2+o.tz};}
function mv(o,x,y,z){var p=xf(o,x*gs,y*gs,z*gs);p.y+=gys;MV.push(p);return MV.length-1;}
function mf(a,b,c,d,col){MF.push({v:[a,b,c,d],n:d<0?3:4,col:col,
 depth:(MV[a].z+MV[b].z+MV[c].z)/3});}
function renderMesh(){
 var LX=-.42,LY=-.55,LZ=.72;
 MF.sort(function(a,b){return b.depth-a.depth;});
 for(var q=0;q<MF.length;q++){var f=MF[q],a=MV[f.v[0]],b=MV[f.v[1]],c=MV[f.v[2]];
  var ux=b.x-a.x,uy=b.y-a.y,uz=b.z-a.z,vx=c.x-a.x,vy=c.y-a.y,vz=c.z-a.z;
  var nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,
   len=Math.sqrt(nx*nx+ny*ny+nz*nz),lit=.42;
  if(len>.0001){var dd=(nx*LX+ny*LY+nz*LZ)/len;lit=.30+.70*Math.abs(dd);if(dd<0)lit*=.82;}
  ctx.beginPath();
  for(var i=0;i<f.n;i++){var v=MV[f.v[i]],s=1-v.z*.0016;if(s<.45)s=.45;
   var sx=CX+v.x*s,sy=CY+(v.y-.60*v.z)*s;
   if(i===0)ctx.moveTo(sx,sy);else ctx.lineTo(sx,sy);}
  ctx.closePath();ctx.fillStyle=css(shade(f.col,lit));ctx.fill();
 }
 MV=[];MF=[];
}
function triBit(code,k){return (code>>k)&1;}
function addJiao(o,flatUp){
 var NU=7,NV=3,L=30,Wd=13,Hh=7,up=[],dn=[];
 for(var i=0;i<=NU;i++){var u=-1+2*i/NU,w=Math.sqrt(Math.max(0,1-u*u))*Wd;
  up[i]=[];dn[i]=[];
  for(var j=0;j<=NV;j++){var v=-1+2*j/NV,h=(1-u*u)*(1-v*v)*Hh,X=u*L,Z=v*w;
   up[i][j]=mv(o,X,flatUp?-.8:-.8-h,Z);dn[i][j]=mv(o,X,flatUp?.8+h:.8,Z);}}
 var cU=flatUp?CL.woodL:CL.wood,cD=flatUp?CL.wood:CL.woodL;
 for(i=0;i<NU;i++)for(var j2=0;j2<NV;j2++){
  mf(up[i][j2],up[i+1][j2],up[i+1][j2+1],up[i][j2+1],cU);
  mf(dn[i][j2],dn[i][j2+1],dn[i+1][j2+1],dn[i+1][j2],cD);}
 for(i=0;i<NU;i++){
  mf(up[i][0],up[i+1][0],dn[i+1][0],dn[i][0],CL.wood);
  mf(up[i][NV],dn[i][NV],dn[i+1][NV],up[i+1][NV],CL.wood);}
 for(j2=0;j2<NV;j2++){
  mf(up[0][j2],dn[0][j2],dn[0][j2+1],up[0][j2+1],CL.wood);
  mf(up[NU][j2],up[NU][j2+1],dn[NU][j2+1],dn[NU][j2],CL.wood);}
}
function addCoin(o,backUp){
 var N=12,R=15,Q=4.2,tO=[],tI=[],bO=[],bI=[];
 for(var i=0;i<N;i++){var a=2*Math.PI*i/N,ca=Math.cos(a),sa=Math.sin(a),
  mm=Math.max(Math.abs(ca),Math.abs(sa)),oo_x=R*ca,oo_z=R*sa,ii_x=Q*ca/mm,ii_z=Q*sa/mm;
  tO[i]=mv(o,oo_x,-.9,oo_z);tI[i]=mv(o,ii_x,-.9,ii_z);
  bO[i]=mv(o,oo_x,.9,oo_z);bI[i]=mv(o,ii_x,.9,ii_z);}
 var cT=backUp?CL.gold:CL.copper,cB=backUp?CL.copper:CL.gold;
 for(i=0;i<N;i++){var j=(i+1)%N;
  mf(tO[i],tO[j],tI[j],tI[i],cT);mf(bO[i],bI[i],bI[j],bO[j],cB);
  mf(tO[i],bO[i],bO[j],tO[j],CL.goldD);}
}
function addYarrow(o,t,gm){
 var NS=24,LEN=52;
 for(var i=0;i<NS;i++){var g=Math.floor(i/4),side=(i%2===0)?-1:1,
  spread=gm>=1?16:3,x=(i-(NS-1)/2)*2.7+side*spread*(gm>=1?1:.15),
  sway=Math.sin(t*5+i*.55)*(1.2+(gm>=2?2.6:.4)),
  lift=(gm>=2&&g%2===0)?-6:0,z0=sway+(i%4)*1.4,z1=z0+Math.sin(t*4+i)*2;
  var a=mv(o,x-.8,lift-LEN/2,z0),b=mv(o,x+.8,lift-LEN/2,z0),
   c=mv(o,x+.8,lift+LEN/2,z1),d=mv(o,x-.8,lift+LEN/2,z1);
  mf(a,b,c,d,i%3===0?CL.straw:CL.strawD);
  var e=mv(o,x+.8,lift-LEN/2,z0+1.8),f=mv(o,x+.8,lift+LEN/2,z0+1.8);
  mf(b,e,f,c,CL.strawD);}
}
function addBook(o,flip){
 var WX=40,WZ=30;
 var b0=mv(o,-WX,1.6,-WZ),b1=mv(o,WX,1.6,-WZ),b2=mv(o,WX,1.6,WZ),b3=mv(o,-WX,1.6,WZ);
 mf(b0,b1,b2,b3,CL.cover);
 var l0=mv(o,-WX+2,0,-WZ+2),l1=mv(o,-2,0,-WZ+2),l2=mv(o,-2,0,WZ-2),l3=mv(o,-WX+2,0,WZ-2);
 mf(l0,l1,l2,l3,CL.paperD);
 var r0=mv(o,2,0,-WZ+2),r1=mv(o,WX-2,0,-WZ+2),r2=mv(o,WX-2,0,WZ-2),r3=mv(o,2,0,WZ-2);
 mf(r0,r1,r2,r3,CL.paper);
 if(flip>.001){var a=Math.PI*Math.min(1,flip),xx=WX-2;
  var p0=mv(o,2,-1.2,-WZ+2),p1=mv(o,2+xx*Math.cos(a),-1.2-4*Math.sin(a),-WZ+2+xx*Math.sin(a)),
   p2=mv(o,2+xx*Math.cos(a),-1.2-4*Math.sin(a),WZ-2+xx*Math.sin(a)),p3=mv(o,2,-1.2,WZ-2);
  mf(p0,p1,p2,p3,CL.paper);}
 for(var k=0;k<4;k++){
  var a1=mv(o,-WX+6,-.4,-WZ+8+k*12),b1x=mv(o,-8,-.4,-WZ+8+k*12),
   c1=mv(o,-8,-.4,-WZ+9.5+k*12),d1=mv(o,-WX+6,-.4,-WZ+9.5+k*12);
  mf(a1,b1x,c1,d1,CL.cover);}
}
function addCube(o,cx,cy,cz,S,col){
 var v=[];
 v[0]=mv(o,cx-S,cy-S,cz-S);v[1]=mv(o,cx+S,cy-S,cz-S);
 v[2]=mv(o,cx+S,cy+S,cz-S);v[3]=mv(o,cx-S,cy+S,cz-S);
 v[4]=mv(o,cx-S,cy-S,cz+S);v[5]=mv(o,cx+S,cy-S,cz+S);
 v[6]=mv(o,cx+S,cy+S,cz+S);v[7]=mv(o,cx-S,cy+S,cz+S);
 mf(v[0],v[1],v[2],v[3],col);mf(v[4],v[5],v[6],v[7],shade(col,.72));
 mf(v[0],v[1],v[5],v[4],shade(col,.86));mf(v[3],v[2],v[6],v[7],shade(col,.62));
 mf(v[0],v[3],v[7],v[4],shade(col,.78));mf(v[1],v[2],v[6],v[5],shade(col,.92));
}
function addTrigram(o,cy,code,col){
 var Wd=34,Hh=3.4;
 for(var k=0;k<3;k++){var y=cy+(2-k)*6.5;
  if(triBit(code,k)){
   var a=mv(o,-Wd/2,y-Hh/2,0),b=mv(o,Wd/2,y-Hh/2,0),
    c=mv(o,Wd/2,y+Hh/2,0),d=mv(o,-Wd/2,y+Hh/2,0);mf(a,b,c,d,col);
  }else{
   for(var q=0;q<2;q++){var x0=q===0?-Wd/2:4,x1=q===0?-4:Wd/2;
    var a2=mv(o,x0,y-Hh/2,0),b2=mv(o,x1,y-Hh/2,0),
     c2=mv(o,x1,y+Hh/2,0),d2=mv(o,x0,y+Hh/2,0);mf(a2,b2,c2,d2,col);}
  }}
}
function ease(x){return x<0?0:(x>1?1:x*x*(3-2*x));}
function codeOfC(y,b){return y[b]+2*y[b+1]+4*y[b+2];}
function drawScene(p,small,yShift){
 gs=small?.55:1;gys=yShift||0;MV=[];MF=[];var c=cast;
 var land=ease((p-.72)/.28),jump=Math.sin(Math.PI*Math.min(1,p/.78))*62;
 if(S.m===0){
  for(var k=0;k<2;k++){var o={yaw:(1-land)*(p*9*(k?-1:1))+land*(k?.32:-.28),
   pitch:(1-land)*(p*7*(k?1:-1))+land*.18,roll:(1-land)*(p*5*(k?1:-1)),
   tx:(k?25:-25)+(1-land)*Math.sin(p*7+k)*6,ty:40-jump,tz:(k?10:-10)};
   addJiao(ox(o),c.jiaoFace[k]===1);}
 }else if(S.m===1){
  var l2=ease((p-.70)/.30),j2=Math.sin(Math.PI*Math.min(1,p/.76))*58;
  for(k=0;k<3;k++){var o2={yaw:(1-l2)*p*8+l2*(k-1)*.30,
   pitch:(1-l2)*(p*13+k*1.1)+l2*3*Math.PI,roll:(1-l2)*(p*6*(k%2?-1:1)),
   tx:(k-1)*30+(1-l2)*Math.sin(p*9+k*2)*5,ty:34-j2+(k===1?-5:3),tz:(k-1)*8};
   addCoin(ox(o2),c.coins[15+k]===1);}
 }else if(S.m===2){
  var l3=ease((p-.62)/.38),spin=(1-l3)*p*11;
  for(k=0;k<2;k++){var o3={yaw:spin*(k?-1:1)+l3*.42,pitch:spin*.7+l3*.24,roll:0,
   tx:(k?44:-44),ty:-6-Math.sin(Math.PI*Math.min(1,p/.7))*30,tz:0};
   addCube(ox(o3),0,0,0,14,k?C5(10,30,40):CL.amber);}
  if(l3>.45){var oq={yaw:0,pitch:0,roll:0,tx:0,ty:6,tz:0};
   addTrigram(ox(oq),-12,codeOfC(c.yao,0),CL.bright);
   addTrigram(ox(oq),14,codeOfC(c.yao,3),CL.white);}
 }else if(S.m===3){
  var o4={yaw:.20+Math.sin(p*3)*.10,pitch:-.12,roll:0,tx:0,ty:12,tz:0};
  addYarrow(ox(o4),p,p<.32?0:(p<.66?1:2));
 }else{
  var o5={yaw:-.24,pitch:.30+Math.sin(p*2)*.04,roll:0,tx:0,ty:8,tz:0};
  addBook(ox(o5),ease((p-.18)/.68));
 }
 renderMesh();gs=1;gys=0;
}

// ---------- 2D 文字 / 卦象（与板子同位置） ----------
function textC(s,y,col,size,font){ctx.font=(size||12)+'px '+(font||'"PingFang SC","Microsoft YaHei",sans-serif');
 ctx.textAlign='center';ctx.textBaseline='top';ctx.fillStyle=col;ctx.fillText(s,CX,y);
 ctx.textAlign='left';ctx.textBaseline='alphabetic';}
function monoC(s,y,col,size){textC(s,y,col,size,'monospace');}
function drawHex(yao,chg,top,step,Wd){
 for(var k=0;k<6;k++){var y=top+(5-k)*step,yang=yao[k]===1,mv2=chg&&chg[k];
  var hh=Math.max(3,Math.floor(step*.42)),x0=CX-Wd/2,gap=Wd/6;
  ctx.fillStyle=mv2?'#ffb454':(yang?'#eafcff':'#7fe6ff');
  if(yang)ctx.fillRect(x0,y,Wd,hh);
  else{ctx.fillRect(x0,y,Wd/2-gap,hh);ctx.fillRect(x0+Wd/2+gap,y,Wd/2-gap,hh);}
  ctx.fillStyle='rgba(0,0,0,.55)';
  if(yang)ctx.fillRect(x0+1,y+1,Wd+1,hh);else{
   ctx.fillRect(x0+1,y+1,Wd/2-gap,hh);ctx.fillRect(x0+Wd/2+gap+1,y+1,Wd/2-gap,hh);}
  if(mv2){ctx.fillStyle='#ffb454';ctx.fillRect(x0+Wd+6,y+hh/2,2,2);}}
}
function draw(t){
 ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);
 // 顶部方式名
 textC(M[S.m].cn,3,'#f5e6c8',15);
 ctx.fillStyle='#2d6a78';ctx.fillRect(12,22,215,1);
 ctx.font='8px monospace';ctx.fillStyle='#5b4a2c';ctx.fillText('BU',6,12);
 ctx.textAlign='right';ctx.fillText(M[S.m].en,234,12);ctx.textAlign='left';
 if(S.ph===0){
  drawScene((t%9000)/9000*.16,false);
  textC('卜',184,'#ffb454',32);textC('请选方式',218,'#f5e6c8',15);
 }else if(S.ph===1){
  var p=Math.min(1,t/CAST_MS);drawScene(p,false);
  textC('起卦中',210,'#ffb454',15);
  ctx.fillStyle='#2d6a78';ctx.fillRect(40,232,160*p,1);
 }else{
  drawScene((t%14000)/14000*.12,true,-48);
  var phrase='';
  if(S.m===0)phrase=JIAO_CN[c.jiao];
  else if(S.m===4)phrase=ANS_SHORT[c.ans];
  else if(S.m===2)phrase='上'+c.mh[0]+' 下'+c.mh[1]+' 动'+c.mh[2];
  else if(S.m===3)phrase='策 '+c.yarrow.join('');
  else phrase='六摇三钱';
  textC(phrase,92,'#ffb454',15);
  drawHex(c.yao,c.chg,114,11,76);
  textC(HEX[c.gua].n,188,'#f5e6c8',15);
  monoC('NO.'+('0'+(c.gua+1)).slice(-2),208,'#5fcfef',12);
  textC(HEX[c.gua].duan,224,'#ffb454',15);
 }
}

// ---------- 手机详解区 ----------
function yaoHtml(c){var h='<div class="yao">';
 for(var k=5;k>=0;k--){var mv2=c.chg[k]?' mv':'';
  h+='<div class="yl'+mv2+'">'+(c.yao[k]?'<i class="yang"></i>':'<i class="yin"></i><i class="yin"></i>')+
     (c.chg[k]?'<span class="dot"></span>':'')+'</div>';}
 return h+'</div>';}
function methodDetail(c){
 var h='';
 if(c.m===0){
  var jn=["阴筊（两凸，神明不许）","圣筊（一平一凸，允）","笑筊（两平，再问）"];
  h+='<div class="kv"><span>筊相</span><b>'+jn[c.jiao]+'</b></div>';
  h+='<div class="kv"><span>两片朝向</span><b>'+(c.jiaoFace[0]?'平面':'凸面')+' / '+(c.jiaoFace[1]?'平面':'凸面')+' 朝上</b></div>';
  h+='<div class="txt">掷筊以两片月牙杯筊落地朝向定夺：一阴一阳为<b>圣筊</b>，表示所问可行；两平面朝上为<b>笑筊</b>，神明笑而不答，宜再问；两凸面朝上为<b>阴筊</b>，表示不可。下方仍按杯筊落定之数起一卦，供参详。</div>';
 }else if(c.m===1){
  var names=["老阴 动","少阳","少阴","老阳 动"];
  h+='<div class="coins">';
  for(var k=0;k<6;k++){
   var bk=0,s='';for(var q=0;q<3;q++){bk+=c.coins[k*3+q];s+=c.coins[k*3+q]?'背':'字';}
   var v=bk===0?0:(bk===1?1:(bk===2?2:3));
   h+='<div class="'+(c.chg[k]?'hit':'')+'">'+(k+1)+'摇<b>'+s+'</b>'+names[v]+'</div>';}
  h+='</div>';
  h+='<div class="txt">以三枚铜钱摇六次，自初爻至上爻成卦。<b>背为阳、字为阴</b>：一背为少阳、二背为少阴、三背为<b>老阳（动爻）</b>、无背为<b>老阴（动爻）</b>。动爻变后得之卦，用以看事态后续。</div>';
 }else if(c.m===2){
  var u8=(c.mh[0]+c.mh[1])%8;if(u8===0)u8=8;
  var l8=(c.mh[0]+c.mh[1]+c.mh[2])%8;if(l8===0)l8=8;
  var up=TRI_NAMES8[u8-1],lo=TRI_NAMES8[l8-1];
  var d6=(c.mh[0]+c.mh[1]+c.mh[2])%6;if(d6===0)d6=6;
  var body=d6<=3?lo:up,use=d6<=3?up:lo;
  var fb=FIVE[body],fu=FIVE[use],rel;
  if(fb===fu)rel='体用比和，事顺而易成';
  else if(SHENG[fu]===fb)rel='用生体，有外力相助，吉';
  else if(SHENG[fb]===fu)rel='体生用，耗己力，事缓';
  else if(KE[fb]===fu)rel='体克用，可成但费心力';
  else rel='用克体，阻力较大，宜守';
  h+='<div class="kv"><span>上卦 / 下卦</span><b>'+up+' / '+lo+'</b></div>';
  h+='<div class="kv"><span>起卦之数</span><b>'+c.mh[0]+' + '+c.mh[1]+' + '+c.mh[2]+'</b></div>';
  h+='<div class="kv"><span>动爻</span><b>'+YAO_NAME[d6-1]+'（'+d6+'）</b></div>';
  h+='<div class="kv"><span>体 / 用</span><b>'+body+'('+fb+') / '+use+'('+fu+')</b></div>';
  h+='<div class="txt"><b>'+rel+'</b>。梅花易数取先天八卦数（乾一兑二离三震四巽五坎六艮七坤八），以数起上下卦、以总数取动爻；不动之卦为体，动爻所在之卦为用，据五行生克断吉凶。</div>';
 }else if(c.m===3){
  var nn=["老阳 9","少阴 8","少阳 7","老阴 6"];
  h+='<div class="coins">';
  for(k=0;k<6;k++){var val=c.yarrow[k],ix=val===9?0:(val===8?1:(val===7?2:3));
   h+='<div class="'+(c.chg[k]?'hit':'')+'">'+(k+1)+'爻<b>'+val+'策</b>'+nn[ix]+'</div>';}
  h+='</div>';
  h+='<div class="txt">大衍之数五十，其用四十有九。每一爻经<b>分二、挂一、揲四、归奇</b>三变，得三十六/三十二/二十八/二十四策，除以四即 9 老阳、8 少阴、7 少阳、6 老阴；六爻共十八变而成卦，9 与 6 为动爻。</div>';
 }else{
  h+='<div class="kv"><span>答案之书</span><b>'+ANS_SHORT[c.ans]+'</b></div>';
  h+='<div class="txt" style="font-size:15px;color:#ffd08a">「'+ANS_FULL[c.ans]+'」</div>';
  h+='<div class="txt">答案之书翻页给一句直白的回应；下方同时按翻页之数起一卦，可作参详。心诚则灵，玩笑为宜。</div>';
 }
 return h;
}
function renderCards(){
 if(S.ph===0||!cast){
  document.getElementById('resCard').innerHTML='<div class="mini">尚未起卦。选一种起卦法，点「抽 · 起卦」。</div>';
  document.getElementById('detCard').innerHTML='<div class="mini">起卦后这里显示卦辞、卦象构成、动爻、之卦、白话详解，以及本次起卦的完整记录。</div>';
  return;
 }
 var c=cast,g=HEX[c.gua];
 var phrase=S.m===0?JIAO_CN[c.jiao]:(S.m===4?ANS_SHORT[c.ans]:
   (S.m===2?'上'+c.mh[0]+' 下'+c.mh[1]+' 动'+c.mh[2]:(S.m===3?'策 '+c.yarrow.join(''):'六摇三钱')));
 var h='<div class="kv"><span>起卦法</span><b>'+M[S.m].cn+'</b></div>';
 h+='<div class="kv"><span>结果</span><b>'+phrase+'</b></div>';
 h+='<div class="gua">'+g.n+'<span class="duan">'+g.duan+'</span></div>';
 h+=yaoHtml(c);
 h+='<div class="kv"><span>周易卦序</span><b>NO.'+('0'+(c.gua+1)).slice(-2)+'</b></div>';
 document.getElementById('resCard').innerHTML=h;

 var chg=[],k;for(k=0;k<6;k++)if(c.chg[k])chg.push(YAO_NAME[k]);
 var d='<h2>'+g.n+' · 卦辞</h2><div class="txt" style="color:#ffd08a">'+g.ci+'</div>';
 d+='<div class="kv"><span>卦象构成</span><b>上'+g.u+' 下'+g.l+'（'+g.u+g.l+'）</b></div>';
 d+='<div class="kv"><span>动爻</span><b>'+(chg.length?chg.join('、'):'无动爻')+'</b></div>';
 d+='<div class="kv"><span>之卦</span><b>'+(c.zhi!==c.gua?HEX[c.zhi].n:'无（本卦不变）')+'</b></div>';
 d+='<div class="txt"><b>白话详解：</b>'+g.detail+'</div>';
 d+='<h2 style="margin-top:14px">本次起卦记录</h2>'+methodDetail(c);
 d+='<div class="mini">结果由同一 seed 在板子与手机端各自复算，画面与卦象严格一致；本详解仅在手机显示。卜卦为文化娱乐，请勿据此作重大决定。</div>';
 document.getElementById('detCard').innerHTML=d;
}

// ---------- 状态 / 交互 ----------
function poll(){fetch('/s').then(function(r){return r.json()}).then(function(d){
 var changed=(d.seed!==S.seed||d.m!==S.m||d.ph!==S.ph);
 for(var k in d)S[k]=d[k];
 animStart=now()-S.t;
 if(changed||!cast){cast=computeCast(S.m,S.seed);lastSeed=S.seed;lastM=S.m;renderCards();}
 sync();}).catch(function(){});}
function sync(){
 document.getElementById('tagPh').textContent=S.ph===1?'CASTING':(S.ph===2?'RESULT':'IDLE');
 document.getElementById('stM').textContent=M[S.m].en;
 document.getElementById('stFps').textContent='FPS '+S.fps;
 var fs=document.querySelectorAll('#flips button');
 for(var j=0;j<fs.length;j++)fs[j].className='tog'+(j===S.flip?'':' off');
 var ts=document.querySelectorAll('.mt');
 for(var i=0;i<ts.length;i++)ts[i].className='mt'+(i===S.m?' on':'')+(i===4?' wide':'');
 document.getElementById('wr').value=S.warp;document.getElementById('wv').textContent=S.warp+'%';
 document.getElementById('sr').value=S.shift;document.getElementById('sv').textContent=S.shift;
}
function sel(i){act('act=method&id='+i);S.m=i;S.ph=0;show('已选 '+M[i].cn);}
function cast(){act('act=cast&m='+S.m);show('起卦 · '+M[S.m].cn);}
function again(){act('act=again');}
function setFlip(v){S.flip=v;act('act=flip&v='+v);sync();show('成像 '+FLIPS[v]);}
function setWarp(v){S.warp=+v;act('act=warp&v='+v);sync();}
function setShift(v){S.shift=+v;act('act=shift&v='+v);sync();}
function resetCal(){S.flip=1;S.warp=100;S.shift=0;act('act=cal');sync();show('棱镜校准已复位');}

(function(){var h='';for(var i=0;i<5;i++)h+='<div class="mt'+(i===4?' wide':'')+'" onclick="sel('+i+')">'+
 '<div class="no mono">0'+(i+1)+'</div><div class="cn">'+M[i].cn+'</div>'+
 '<div class="en mono">'+M[i].en+'</div></div>';document.getElementById('mts').innerHTML=h;
 var g='';for(var j=0;j<4;j++)g+='<button class="tog" onclick="setFlip('+j+')">'+FLIPS[j]+'</button>';
 document.getElementById('flips').innerHTML=g;})();
cast=computeCast(S.m,12345);
var last=0;
function frame(ms){if(ms-last>40){last=ms;draw(now()-animStart);}requestAnimationFrame(frame);}
sync();poll();setInterval(poll,400);requestAnimationFrame(frame);
</script>
</body>
</html>
)rawliteral";
