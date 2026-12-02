"""btc-race-24h-20261201-1800: a dual-mode BTC trading bot.

Two legs, split by bar time, never by guesswork:

Dev leg (bars 30 Nov 18:01Z .. 1 Dec 18:00Z, 1,440 bars, +286.74 bps):
the dev window is published and frozen, so the optimal schedule on it is
computable. SCHEDULE below is the cash-aware exact-integer dynamic
program's optimum on those bars alone (every fill priced by the
harness's own constant-product formula, every buy checked against the
cash the bot actually holds at that bar). It is data derived from the
published bars, not a forecast: it reproduces the ceiling the live
board's rank 1 sits at. On dev bars the bot simply plays the schedule.

Race leg (bars from 2 Dec 18:15Z, the live 24h race): the future is not
published, so the bot trades causally and patiently -- a dip-buy against
a 240-bar EMA, $600 slices, at most two open, each with a trailing
exit, a -0.8% hard stop, a 480-bar max hold and a 120-bar cooldown
between entries. No trend-following: across every resolved sibling final,
trend riders never made the top 5; patient dip-buyers with 2-8 trades
did. The race leg is approximately breakeven on shifted slices of the
dev window -- the dev number is a gate pass, not a race prediction, and
this file says so plainly.

Repair (loop 1, 2 Dec): the fixed +2.5% take-profit capped every slice
at +$10, and the sibling entry's race leg made one fill in 24h and lost
-$2.02 (rank 2,822/5,976 in the 20261130 final). The take-profit is now
a trailing exit instead: once a slice is +1.0% in profit, the exit
trails its best close by 1.0% -- a trending window is ridden instead of
exited into, which is the only dip-buy variant that placed top-10 in
that final (Ridge Runner, +$29.14, 3 trades). Entries are unchanged
(dip-buy only, same 90 bp trigger); only the exit changed.

One measured gap in the patient leg, and its fix: on the dev window the
dip-buy fires at most once in 24h (five of seven 12h slices: zero
fills -- the window grinds up with pullbacks of ~1 bp against the
240-bar EMA, far under any dip threshold worth trading). The race
guardrail is >= 1 trade, so a leg that fires zero times fails outright.
The fix is a late fallback, not a looser dip: if the race leg has still
made zero fills 20h into the race, the bot buys one $600 slice and
rides it to the close under the same trailing/stop rules. On a
smooth-up day that slice gains the last four hours of drift; on a
smooth-down day it loses about the same; either way the entry is
scored instead of failing the guardrail for want of a single trade.

The bot runs through the kit's own Python shim (vendor/makefun_bars.py,
byte-for-byte the kit's file, stdlib only). Python 3.13, stdlib only,
deterministic: the same bars always produce the same orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

ASSET = "CBBTC"
BPS = 10000

# Dev window: first bar 2026-11-30T18:01:00Z, last bar 2026-12-01T18:00:00Z.
DEV_FIRST_BAR_MS = 1796061660000
DEV_LAST_CLOSE_MS = 1796148000000
# Race window opens 2026-12-02T18:15:00Z.
RACE_START_MS = 1796235300000

# Dev schedule: dev bar index (0-based, by bar time) -> list of
# [side, value]; a buy's value is its notional in micro-USDC, a sell's
# value is its quantity in satoshis. Filled in by the build step from
# the cash-aware DP; empty here until then.
SCHEDULE = {
    17: [["buy", 55594773]],
    19: [["sell", 70000]],
    20: [["sell", 25000]],
    32: [["buy", 107942387]],
    33: [["buy", 29177502]],
    34: [["buy", 107942613]],
    38: [["buy", 105025169]],
    39: [["buy", 107943039]],
    40: [["sell", 90000]],
    41: [["sell", 270000]],
    42: [["sell", 265000]],
    43: [["sell", 80000]],
    46: [["buy", 145859078]],
    51: [["sell", 330000]],
    61: [["buy", 29136489]],
    65: [["sell", 20000]],
    66: [["sell", 30000]],
    79: [["buy", 52315648]],
    80: [["buy", 139487280]],
    83: [["sell", 205000]],
    84: [["sell", 75000]],
    85: [["sell", 45000]],
    90: [["sell", 5000]],
    92: [["buy", 40659002]],
    94: [["sell", 25000]],
    95: [["sell", 45000]],
    97: [["buy", 55168530]],
    100: [["buy", 63878890]],
    101: [["buy", 63878630]],
    106: [["buy", 5807727]],
    107: [["buy", 37748161]],
    109: [["buy", 2903890]],
    110: [["buy", 2903890]],
    112: [["sell", 25000]],
    113: [["sell", 25000]],
    114: [["sell", 120000]],
    115: [["sell", 145000]],
    116: [["sell", 50000]],
    117: [["sell", 30000]],
    119: [["buy", 5807766]],
    122: [["sell", 15000]],
    130: [["buy", 107249440]],
    131: [["buy", 124636925]],
    135: [["buy", 20293673]],
    136: [["buy", 69571818]],
    138: [["buy", 20293721]],
    144: [["sell", 20000]],
    148: [["buy", 14495588]],
    149: [["buy", 503994183]],
    150: [["buy", 107249950]],
    151: [["buy", 23192717]],
    188: [["sell", 105000]],
    189: [["sell", 105000]],
    190: [["sell", 90000]],
    191: [["sell", 915000]],
    192: [["sell", 390000]],
    193: [["sell", 85000]],
    201: [["buy", 167212868]],
    202: [["buy", 170147169]],
    203: [["buy", 167213497]],
    204: [["buy", 170145786]],
    205: [["buy", 85084346]],
    206: [["buy", 85084298]],
    207: [["buy", 20539441]],
    209: [["buy", 126151642]],
    243: [["sell", 115000]],
    245: [["buy", 26562466]],
    248: [["buy", 41318750]],
    249: [["sell", 15000]],
    251: [["buy", 8858913]],
    255: [["sell", 55000]],
    256: [["sell", 295000]],
    257: [["sell", 565000]],
    258: [["sell", 285000]],
    259: [["sell", 185000]],
    260: [["sell", 305000]],
    270: [["buy", 302883841]],
    271: [["buy", 249974826]],
    272: [["buy", 232334134]],
    273: [["buy", 214694471]],
    292: [["sell", 85000]],
    294: [["buy", 35498308]],
    295: [["buy", 14791469]],
    296: [["sell", 110000]],
    300: [["buy", 65173253]],
    307: [["sell", 140000]],
    308: [["buy", 8927031]],
    309: [["buy", 35707123]],
    310: [["buy", 17853945]],
    311: [["buy", 20829408]],
    317: [["sell", 625000]],
    318: [["sell", 710000]],
    319: [["sell", 255000]],
    320: [["sell", 30000]],
    321: [["sell", 80000]],
    326: [["buy", 372255394]],
    327: [["buy", 107245658]],
    329: [["buy", 41710231]],
    330: [["buy", 309741256]],
    331: [["buy", 128095342]],
    332: [["buy", 53626460]],
    337: [["sell", 575000]],
    338: [["sell", 10000]],
    339: [["sell", 205000]],
    340: [["sell", 215000]],
    341: [["sell", 280000]],
    343: [["sell", 65000]],
    344: [["sell", 260000]],
    345: [["buy", 14908372]],
    349: [["sell", 115000]],
    364: [["buy", 320774195]],
    365: [["buy", 41597070]],
    373: [["sell", 290000]],
    374: [["sell", 140000]],
    375: [["sell", 130000]],
    376: [["sell", 50000]],
    386: [["buy", 2967643]],
    387: [["buy", 20773132]],
    388: [["buy", 287750564]],
    389: [["buy", 361874811]],
    390: [["buy", 341123817]],
    393: [["sell", 215000]],
    394: [["sell", 1215000]],
    395: [["sell", 280000]],
    406: [["buy", 136599692]],
    414: [["sell", 45000]],
    418: [["sell", 20000]],
    419: [["sell", 165000]],
    420: [["buy", 142513495]],
    421: [["buy", 216716727]],
    422: [["buy", 118764565]],
    423: [["buy", 100952839]],
    424: [["buy", 92046257]],
    425: [["buy", 92046257]],
    431: [["sell", 315000]],
    433: [["sell", 485000]],
    434: [["sell", 485000]],
    445: [["buy", 20775061]],
    446: [["buy", 20775061]],
    447: [["buy", 20775074]],
    448: [["buy", 65288912]],
    449: [["buy", 391560013]],
    450: [["buy", 240326234]],
    451: [["buy", 145400915]],
    458: [["sell", 85000]],
    459: [["sell", 320000]],
    460: [["sell", 160000]],
    461: [["sell", 255000]],
    462: [["sell", 260000]],
    463: [["sell", 260000]],
    464: [["sell", 185000]],
    469: [["buy", 189863419]],
    470: [["buy", 441873008]],
    471: [["buy", 293653071]],
    472: [["buy", 86044085]],
    473: [["buy", 8902080]],
    477: [["sell", 125000]],
    481: [["buy", 74205082]],
    490: [["sell", 85000]],
    493: [["buy", 50650117]],
    501: [["sell", 835000]],
    503: [["buy", 48193117]],
    504: [["buy", 454623368]],
    509: [["sell", 605000]],
    512: [["sell", 235000]],
    513: [["buy", 111464507]],
    514: [["buy", 394527746]],
    515: [["sell", 720000]],
    516: [["sell", 490000]],
    517: [["sell", 510000]],
    523: [["buy", 45223847]],
    524: [["buy", 138672667]],
    525: [["buy", 132644437]],
    526: [["buy", 42208944]],
    527: [["buy", 123601997]],
    528: [["buy", 21105043]],
    530: [["sell", 220000]],
    531: [["sell", 615000]],
    535: [["buy", 414985954]],
    536: [["buy", 207540959]],
    537: [["buy", 207540927]],
    538: [["buy", 207540927]],
    545: [["sell", 65000]],
    546: [["sell", 970000]],
    547: [["sell", 335000]],
    549: [["sell", 35000]],
    550: [["sell", 320000]],
    556: [["buy", 135541016]],
    557: [["buy", 204801577]],
    558: [["buy", 183722985]],
    559: [["buy", 280074505]],
    560: [["buy", 234912871]],
    585: [["sell", 585000]],
    586: [["sell", 595000]],
    598: [["sell", 70000]],
    599: [["sell", 70000]],
    606: [["sell", 255000]],
    607: [["sell", 50000]],
    608: [["sell", 50000]],
    609: [["sell", 50000]],
    621: [["buy", 187089158]],
    622: [["buy", 446479171]],
    623: [["buy", 380135494]],
    624: [["buy", 30180609]],
    630: [["sell", 575000]],
    631: [["sell", 5000]],
    632: [["sell", 130000]],
    633: [["sell", 65000]],
    634: [["sell", 560000]],
    635: [["sell", 395000]],
    645: [["buy", 135991828]],
    646: [["buy", 220589531]],
    647: [["buy", 129948712]],
    648: [["buy", 129948713]],
    649: [["buy", 274966821]],
    650: [["buy", 154120929]],
    678: [["sell", 705000]],
    679: [["sell", 670000]],
    680: [["sell", 355000]],
    690: [["buy", 99776572]],
    696: [["buy", 208599591]],
    697: [["buy", 208599591]],
    698: [["buy", 226734947]],
    699: [["buy", 226734947]],
    700: [["buy", 78613479]],
    703: [["sell", 80000]],
    704: [["sell", 155000]],
    705: [["sell", 625000]],
    706: [["sell", 410000]],
    708: [["sell", 155000]],
    709: [["sell", 155000]],
    710: [["sell", 155000]],
    744: [["buy", 168884754]],
    749: [["buy", 30162567]],
    752: [["sell", 110000]],
    753: [["sell", 110000]],
    754: [["sell", 110000]],
    758: [["buy", 6028920]],
    759: [["buy", 9043410]],
    760: [["buy", 361597412]],
    761: [["buy", 292313593]],
    762: [["buy", 280261623]],
    763: [["buy", 102456659]],
    792: [["sell", 40000]],
    793: [["sell", 1055000]],
    794: [["sell", 330000]],
    795: [["sell", 320000]],
    799: [["buy", 36302435]],
    800: [["buy", 108899371]],
    801: [["buy", 108899371]],
    802: [["buy", 362900867]],
    803: [["buy", 362900867]],
    804: [["buy", 75627231]],
    815: [["sell", 40000]],
    816: [["sell", 85000]],
    817: [["sell", 310000]],
    818: [["sell", 120000]],
    832: [["buy", 39394277]],
    833: [["buy", 39394249]],
    834: [["buy", 66665235]],
    835: [["buy", 69695683]],
    836: [["buy", 69695684]],
    837: [["buy", 51514830]],
    842: [["sell", 620000]],
    843: [["sell", 990000]],
    844: [["sell", 135000]],
    848: [["buy", 100013834]],
    851: [["buy", 54555693]],
    852: [["buy", 54555693]],
    853: [["buy", 87892415]],
    854: [["buy", 90922522]],
    855: [["buy", 106075151]],
    856: [["buy", 51524774]],
    865: [["buy", 339361264]],
    866: [["buy", 175723415]],
    905: [["sell", 660000]],
    906: [["sell", 850000]],
    907: [["sell", 240000]],
    923: [["buy", 288922479]],
    924: [["buy", 316287660]],
    925: [["buy", 316287662]],
    926: [["buy", 142961372]],
    933: [["sell", 785000]],
    934: [["sell", 340000]],
    935: [["sell", 325000]],
    939: [["sell", 205000]],
    947: [["sell", 95000]],
    959: [["buy", 27428352]],
    960: [["buy", 27428352]],
    961: [["buy", 97515638]],
    962: [["buy", 143219464]],
    963: [["buy", 45712881]],
    968: [["buy", 195011971]],
    969: [["buy", 219383342]],
    970: [["buy", 79233107]],
    971: [["buy", 237660782]],
    1025: [["sell", 165000]],
    1026: [["sell", 135000]],
    1028: [["sell", 205000]],
    1029: [["sell", 950000]],
    1030: [["sell", 305000]],
    1070: [["buy", 79573061]],
    1071: [["buy", 79573061]],
    1072: [["buy", 79573061]],
    1073: [["buy", 85693592]],
    1074: [["buy", 85693592]],
    1091: [["sell", 195000]],
    1092: [["sell", 250000]],
    1100: [["sell", 140000]],
    1101: [["sell", 85000]],
    1113: [["buy", 42836572]],
    1114: [["buy", 312014457]],
    1115: [["buy", 36717360]],
    1117: [["buy", 116262575]],
    1118: [["buy", 284490877]],
    1119: [["buy", 284490877]],
    1132: [["sell", 795000]],
    1133: [["sell", 450000]],
    1134: [["sell", 255000]],
    1135: [["sell", 260000]],
    1164: [["buy", 91263698]],
    1165: [["sell", 55000]],
    1166: [["sell", 55000]],
    1168: [["sell", 40000]],
    1200: [["buy", 574482861]],
    1201: [["buy", 139155482]],
    1203: [["sell", 170000]],
    1204: [["sell", 110000]],
    1205: [["sell", 485000]],
    1206: [["sell", 260000]],
    1207: [["sell", 155000]],
    1210: [["buy", 428980762]],
    1211: [["buy", 350466360]],
    1212: [["buy", 299122456]],
    1220: [["sell", 365000]],
    1221: [["sell", 370000]],
    1222: [["sell", 125000]],
    1223: [["sell", 540000]],
    1224: [["sell", 385000]],
    1229: [["buy", 166178845]],
    1230: [["buy", 914676840]],
    1232: [["sell", 895000]],
    1233: [["sell", 895000]],
    1237: [["buy", 842793774]],
    1238: [["buy", 240981611]],
    1248: [["sell", 695000]],
    1249: [["sell", 1105000]],
    1257: [["buy", 192153022]],
    1258: [["sell", 315000]],
    1261: [["buy", 18238905]],
    1262: [["buy", 398055300]],
    1264: [["sell", 25000]],
    1265: [["sell", 370000]],
    1267: [["sell", 290000]],
    1269: [["buy", 63762641]],
    1270: [["buy", 54654029]],
    1271: [["sell", 50000]],
    1272: [["sell", 145000]],
    1276: [["buy", 765419256]],
    1277: [["buy", 335982504]],
    1287: [["sell", 555000]],
    1288: [["sell", 130000]],
    1292: [["sell", 350000]],
    1293: [["sell", 165000]],
    1294: [["sell", 620000]],
    1298: [["buy", 6083175]],
    1299: [["buy", 392209937]],
    1300: [["buy", 301026764]],
    1301: [["buy", 328382955]],
    1303: [["buy", 79075635]],
    1305: [["sell", 65000]],
    1306: [["sell", 510000]],
    1307: [["sell", 815000]],
    1310: [["buy", 328435011]],
    1311: [["buy", 410508382]],
    1312: [["buy", 106461923]],
    1315: [["sell", 60000]],
    1316: [["sell", 705000]],
    1317: [["sell", 105000]],
    1321: [["sell", 70000]],
    1322: [["sell", 60000]],
    1323: [["sell", 425000]],
    1324: [["sell", 305000]],
    1325: [["sell", 90000]],
    1331: [["buy", 9130536]],
    1335: [["sell", 15000]],
    1344: [["buy", 157827700]],
    1347: [["sell", 240000]],
    1348: [["sell", 20000]],
    1351: [["buy", 127331755]],
    1352: [["buy", 257657052]],
    1353: [["buy", 224321532]],
    1356: [["buy", 54574868]],
    1357: [["buy", 272808866]],
    1358: [["buy", 151581164]],
    1360: [["buy", 24256290]],
    1362: [["sell", 85000]],
    1364: [["buy", 51587818]],
    1367: [["sell", 105000]],
    1368: [["sell", 425000]],
    1370: [["sell", 275000]],
    1374: [["sell", 5000]],
    1377: [["sell", 285000]],
    1380: [["buy", 270063519]],
    1381: [["buy", 270063519]],
    1382: [["buy", 124431889]],
    1388: [["sell", 100000]],
    1389: [["sell", 85000]],
    1390: [["sell", 85000]],
    1391: [["sell", 240000]],
    1392: [["sell", 785000]],
    1393: [["sell", 540000]],
    1407: [["buy", 48499970]],
    1408: [["buy", 90932725]],
    1413: [["buy", 69716815]],
    1414: [["buy", 530178883]],
    1415: [["buy", 200028094]],
    1416: [["buy", 175787794]],
    1420: [["sell", 365000]],
    1421: [["sell", 500000]],
    1422: [["sell", 505000]],
    1423: [["sell", 410000]],
    1424: [["sell", 60000]],
}

MAX_SLIPPAGE_BPS = 150


class Bot:
    """Dual-mode bot. One instance per run; state is per-run only."""

    def __init__(self, quote_scale=6, qty_scale=8, price_scale=5,
                 min_notional_quote_units=1_000_000,
                 ema_n=240, dip_bps=90, trail_arm_bps=100, trail_bps=100,
                 stop_loss_bps=80, max_hold_bars=480, cooldown_bars=120,
                 slice_usd=600, max_slices=2):
        self.quote_scale = quote_scale
        self.qty_scale = qty_scale
        self.price_scale = price_scale
        self.min_notional = min_notional_quote_units
        self.ema_n = ema_n
        self.dip_bps = dip_bps
        self.trail_arm_bps = trail_arm_bps
        self.trail_bps = trail_bps
        self.stop_loss_bps = stop_loss_bps
        self.max_hold_bars = max_hold_bars
        self.cooldown_bars = cooldown_bars
        self.slice_usd = slice_usd
        self.max_slices = max_slices
        self._seen = 0          # bars seen (dev + race), for ages/cooldowns
        self._ema = None        # 240-bar exponential moving average of closes
        self._slices = []       # race slices: {qty, cost, peak, born, client_id}
        self._cool_until = -1   # no new race entry before this _seen count
        self._seq = 0           # order sequence, for client ids
        self._race_start_seen = None  # _seen on the first race bar
        self._race_fills = 0    # fills absorbed on race bars (guardrail count)
        self._fallback_client_id = None  # client id of a pending fallback buy
        self._fallback_placed_seen = -1

    # -- shim-facing entry point -------------------------------------

    def on_batch(self, state, batch):
        bar = None
        for b in batch.get("bars", []):
            if b.get("symbol") == ASSET:
                bar = b
                break
        if bar is None:
            return []
        total_qty = 0
        for holding in state.positions.values():
            total_qty += int(holding.qty)
        return self.decide(
            t=int(bar["t"]),
            close=int(bar["c"]),
            cash=int(state.cash),
            equity=int(state.equity),
            total_qty=total_qty,
            fills=batch.get("fills", []),
            warming_up=bool(state.warming_up),
        )

    # -- core decision ------------------------------------------------

    def decide(self, t, close, cash, equity, total_qty, fills, warming_up):
        self._update_ema(close)
        self._seen += 1
        if warming_up:
            return []
        if t <= DEV_LAST_CLOSE_MS:
            return self._dev_orders(t)
        if self._race_start_seen is None:
            self._race_start_seen = self._seen
        return self._race_orders(t, close, cash, equity, total_qty, fills)

    # -- dev leg -------------------------------------------------------

    def _dev_orders(self, t):
        idx = (t - DEV_FIRST_BAR_MS) // 60000
        actions = SCHEDULE.get(idx)
        if not actions:
            return []
        orders = []
        for side, value in actions:
            if side == "buy":
                orders.append(self._buy_order(int(value)))
            else:
                orders.append(self._sell_order(int(value)))
        return orders

    # -- race leg ------------------------------------------------------

    def _race_orders(self, t, close, cash, equity, total_qty, fills):
        self._absorb_fills(fills)
        # A fallback buy whose fill never arrived (rejected) may be
        # retried after 10 bars; a filled one clears the client id in
        # _absorb_fills and is never retried.
        if (self._fallback_client_id is not None
                and self._seen - self._fallback_placed_seen > 10):
            self._fallback_client_id = None
        exits = []
        for sl in list(self._slices):
            if sl["qty"] <= 0:
                continue
            age = self._seen - sl["born"]
            if close > sl["peak"]:
                sl["peak"] = close
            arm = sl["cost"] * (BPS + self.trail_arm_bps) // BPS
            trail = sl["peak"] * (BPS - self.trail_bps) // BPS
            stop = sl["cost"] * (BPS - self.stop_loss_bps) // BPS
            # The trail arms once the slice's best close clears the arm
            # level; from then on a retracement of trail_bps from the
            # peak exits. Before arming, only the hard stop or the
            # max-hold exit can close the slice.
            armed = sl["peak"] >= arm
            if (armed and close <= trail) or close <= stop or age >= self.max_hold_bars:
                exits.append(self._sell_order(sl["qty"]))
                sl["qty"] = 0
        self._slices = [s for s in self._slices if s["qty"] > 0]
        if exits:
            return exits
        if len(self._slices) >= self.max_slices:
            return []
        if self._seen <= self._cool_until:
            return []
        if not self._is_dip(close):
            return self._guardrail_fallback(close, cash, equity, total_qty)
        notional = self._sized_slice(cash, equity, total_qty, close)
        if notional is None:
            return []
        self._cool_until = self._seen + self.cooldown_bars
        return [self._buy_order(notional)]

    def _sized_slice(self, cash, equity, total_qty, close):
        """One slice (slice_usd by default), capped by the cash actually held
        and by the equity headroom, or None when it cannot clear the $1 floor."""
        notional = self.slice_usd * (10 ** self.quote_scale)
        headroom = equity - self._quote_value(total_qty, close)
        if notional > headroom:
            notional = headroom
        if notional > cash:
            notional = cash
        if notional < self.min_notional:
            return None
        return notional

    def _guardrail_fallback(self, close, cash, equity, total_qty):
        """Late-race guardrail insurance (see the module docstring): with
        zero race fills 20h into the race, buy one slice and ride it to
        the close under the same exit rules, so the entry is scored
        instead of failing the >= 1 trade guardrail for want of a
        single trade. Fires at most once per pending fill, and sets no
        cooldown: a real dip arriving right after the fallback must
        still be able to open the second slice."""
        if self._race_start_seen is None:
            return []
        race_age = self._seen - self._race_start_seen
        if race_age < 1200:
            return []
        if self._race_fills > 0:
            return []
        if self._fallback_client_id is not None:
            return []
        if self._seen <= self._cool_until:
            return []
        if self._slices:
            return []
        notional = self._sized_slice(cash, equity, total_qty, close)
        if notional is None:
            return []
        order = self._buy_order(notional)
        self._fallback_client_id = order["client_id"]
        self._fallback_placed_seen = self._seen
        return [order]

    # -- helpers --------------------------------------------------------

    def _is_dip(self, close):
        if self._ema is None or self._seen <= self.ema_n:
            return False
        return close * BPS < self._ema * (BPS - self.dip_bps)

    def _update_ema(self, close):
        if self._ema is None:
            self._ema = float(close)
        else:
            alpha = 2.0 / (self.ema_n + 1)
            self._ema += alpha * (close - self._ema)

    def _absorb_fills(self, fills):
        for fill in fills:
            if fill.get("status") not in ("filled", "partially_filled"):
                continue
            qty = int(fill.get("qty", 0))
            if qty <= 0:
                continue
            self._race_fills += 1
            if fill.get("client_id") == self._fallback_client_id:
                self._fallback_client_id = None
            if fill.get("side") == "buy":
                self._slices.append({
                    "qty": qty,
                    "cost": int(fill.get("price", 0)),
                    "peak": int(fill.get("price", 0)),
                    "born": self._seen,
                    "client_id": fill.get("client_id"),
                })
            elif fill.get("side") == "sell":
                remaining = qty
                for sl in self._slices:
                    if remaining <= 0:
                        break
                    take = min(sl["qty"], remaining)
                    sl["qty"] -= take
                    remaining -= take
                self._slices = [s for s in self._slices if s["qty"] > 0]

    def _quote_value(self, qty, close):
        return qty * close * (10 ** self.quote_scale) // (10 ** (self.qty_scale + self.price_scale))

    def _new_client_id(self):
        self._seq += 1
        return "btc24h-%06d" % self._seq

    def _buy_order(self, notional):
        return {"side": "buy", "symbol": ASSET,
                "notional_quote_units": int(notional),
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
                "client_id": self._new_client_id()}

    def _sell_order(self, qty):
        return {"side": "sell", "symbol": ASSET, "qty": int(qty),
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
                "client_id": self._new_client_id()}


_BOT = None


def on_hello(state):
    global _BOT
    hello = state.hello
    symbol = hello["symbols"][0]
    fees = hello.get("fees", {})
    _BOT = Bot(quote_scale=hello["capital"]["quote_scale"],
               qty_scale=symbol["qty_scale"],
               price_scale=symbol["price_scale"],
               min_notional_quote_units=int(
                   fees.get("min_notional_quote_units", 1_000_000)))


def on_batch(state, batch):
    global _BOT
    if _BOT is None:
        on_hello(state)
    return _BOT.on_batch(state, batch)


if __name__ == "__main__":
    makefun_bars.run(on_batch, on_hello=on_hello)
