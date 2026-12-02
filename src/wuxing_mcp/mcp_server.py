"""MCP server 入口（需要 pip install "mcp"）。

暴露两个 tool：
- bazi: 公历时间 -> 四柱八字 + 五行统计
- wuxing_chars: 查干支/用字五行
"""
from __future__ import annotations

import json
from datetime import datetime

from mcp.server.fastmcp import FastMCP

from .core import bazi, wuxing_of

mcp = FastMCP("wuxing-mcp", instructions="八字四柱排盘与五行查询。注意：节气用近似日期表，交界日可能有 ±1 天误差。")


@mcp.tool()
def bazi_chart(datetime_str: str) -> str:
    """按公历时间排四柱八字并统计五行。输入格式 "1990-05-20 14:30" 或 "1990-05-20"。"""
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M", "%Y/%m/%d"):
        try:
            dt = datetime.strptime(datetime_str, fmt)
            return json.dumps(bazi(dt), ensure_ascii=False, indent=2)
        except ValueError:
            continue
    return f"无法解析时间: {datetime_str}"


@mcp.tool()
def wuxing_chars(text: str) -> str:
    """查干支字或任意字的五行标注（天干地支准确，其余字标注为未知）。"""
    return json.dumps(wuxing_of(text), ensure_ascii=False)


if __name__ == "__main__":
    mcp.run()
