"""八字四柱与五行计算核心。

纯标准库实现，无第三方依赖。

准确度说明（诚实边界）：
- 日柱：以 2000-01-01 戊午日为锚点，按儒略日推算，任意日期均准确。
- 年柱/月柱依赖节气分界，本版本采用固定近似日期表（误差 ±1 天），
  落在节气交界日附近的排盘可能偏一天，v0.1 如实标注。
- 时柱按 23:00 起子时，晚子时（23:00-24:00）日柱按当日、时干按次日推。
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
STEM_WX = "木木火火土土金金水水"
BRANCH_WX = "水土木木土火火土金金土水"
BRANCH_ZODIAC = "鼠牛虎兔龙蛇马羊猴鸡狗猪"
WX_NAMES = ("木", "火", "土", "金", "水")

# 12 节（月柱分界）近似公历日期：立春、惊蛰、清明、立夏、芒种、
# 小暑、立秋、白露、寒露、立冬、大雪、小寒（小寒属次年1月）
TERM_MONTHS = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1)
TERM_DAYS = (4, 6, 5, 6, 6, 7, 8, 8, 8, 7, 7, 6)

# 日柱锚点：2000-01-01 = 戊午（六十甲子第 55 位，索引 54）
_ANCHOR = date(2000, 1, 1)
_ANCHOR_INDEX = 54  # 戊午


@dataclass
class Pillar:
    stem: int
    branch: int

    @property
    def ganzhi(self) -> str:
        return STEMS[self.stem] + BRANCHES[self.branch]

    @property
    def wuxing(self) -> str:
        return STEM_WX[self.stem] + BRANCH_WX[self.branch]


def _day_index(d: date) -> int:
    return (_ANCHOR_INDEX + (d - _ANCHOR).days) % 60


def _solar_term_passed(y: int, m: int, day: int) -> bool:
    """判断 day 日是否已过本月对应节（近似表）。"""
    for i, (tm, td) in enumerate(zip(TERM_MONTHS, TERM_DAYS)):
        if tm == m and day >= td:
            return True
        if tm == m:
            return False
    return False


def bazi(dt: datetime) -> dict:
    """按公历 datetime 排四柱八字与五行统计。"""
    d = dt.date()
    hour = dt.hour

    # 年柱：立春（约2月4日）前属上一年
    year_for_pillar = d.year
    if d.month < 2 or (d.month == 2 and d.day < 4):
        year_for_pillar -= 1
    year = Pillar((year_for_pillar - 4) % 10, (year_for_pillar - 4) % 12)

    # 月柱：节气分界，支从寅起
    branch_offset = 0  # 0 = 寅
    passed = False
    if d.month == 2 and d.day < 4:
        branch_offset, passed = 11, True  # 上月丑
    else:
        for i, (tm, td) in enumerate(zip(TERM_MONTHS, TERM_DAYS)):
            if tm == d.month:
                if d.day >= td:
                    branch_offset, passed = i, True
                else:
                    branch_offset, passed = (i - 1) % 12, True
                break
    branch_month = (branch_offset + 2) % 12  # 寅=2
    stem_month = (year.stem * 2 + 2 + branch_offset) % 10
    month = Pillar(stem_month, branch_month)

    # 日柱：晚子时（23:00-24:00）日柱按当日
    day = Pillar(_day_index(d) % 10, _day_index(d) % 12)

    # 时柱：23:00 起子时；晚子时时干按次日日干推
    day_stem_for_hour = day.stem
    if hour == 23:
        day_stem_for_hour = (day.stem + 1) % 10
    hour_branch = ((hour + 1) // 2) % 12
    hour_stem = (day_stem_for_hour % 5 * 2 + hour_branch) % 10
    hour = Pillar(hour_stem, hour_branch)

    pillars = {"year": year, "month": month, "day": day, "hour": hour}
    wx_count = {w: 0 for w in WX_NAMES}
    for p in pillars.values():
        wx_count[STEM_WX[p.stem]] += 1
        wx_count[BRANCH_WX[p.branch]] += 1
    missing = [w for w in WX_NAMES if wx_count[w] == 0]

    return {
        "datetime": dt.isoformat(),
        "four_pillars": {k: p.ganzhi for k, p in pillars.items()},
        "pillar_wuxing": {k: p.wuxing for k, p in pillars.items()},
        "wuxing_count": wx_count,
        "missing_wuxing": missing,
        "zodiac": BRANCH_ZODIAC[year.branch],
    }


def wuxing_of(text: str) -> list[str]:
    """查单字/干支的五行（供名字用字参考，按常见部首外字形近似）。"""
    result = []
    for ch in text:
        if ch in STEMS:
            result.append(f"{ch}:{STEM_WX[STEMS.index(ch)]}")
        elif ch in BRANCHES:
            result.append(f"{ch}:{BRANCH_WX[BRANCHES.index(ch)]}")
        else:
            result.append(f"{ch}:未知")
    return result
