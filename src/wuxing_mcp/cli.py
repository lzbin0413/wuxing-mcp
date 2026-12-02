"""命令行入口：python -m wuxing_mcp "1990-05-20 14:30" """
import argparse
import json
import sys
from datetime import datetime

from .core import bazi, wuxing_of


def main() -> None:
    ap = argparse.ArgumentParser(description="八字四柱排盘（wuxing-mcp CLI）")
    ap.add_argument("dt", nargs="?", help='公历时间，如 "1990-05-20 14:30"')
    ap.add_argument("--chars", default="", help="附加查五行的字（名字用字等）")
    args = ap.parse_args()

    if args.dt:
        for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M", "%Y/%m/%d"):
            try:
                dt = datetime.strptime(args.dt, fmt)
                break
            except ValueError:
                continue
        else:
            sys.exit(f"无法解析时间: {args.dt}")
        print(json.dumps(bazi(dt), ensure_ascii=False, indent=2))
    if args.chars:
        print(json.dumps(wuxing_of(args.chars), ensure_ascii=False))


if __name__ == "__main__":
    main()
