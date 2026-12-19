"""电机温度模拟练习。默认回放固定读数，--simulate 每两秒采样一次。"""

import argparse
import random
import time
from datetime import datetime
from pathlib import Path

from chart import draw_chart


DEMO = [60, 72, 80, 86, 90, 75, 65, 88, 60]
WARNING = 70
DANGER = 85


def classify(temp):
    """先判断上限，注意恰好等于 85 和 70 的情况。"""
    if temp >= DANGER:
        return "危险"
    if temp >= WARNING:
        return "警告"
    return "正常"


def simulate():
    for i in range(10):
        if i > 0:
            time.sleep(2)
        yield random.randint(30, 120)


def monitor(temperatures):
    records = []
    last_status = None
    for number, temp in enumerate(temperatures, start=1):
        now = datetime.now()
        status = classify(temp)
        changed = last_status is not None and status != last_status
        records.append((number, now, temp, status, changed))
        note = f"  {last_status} → {status}" if changed else ""
        print(f"{number:2}  {now:%H:%M:%S}  {temp:3}°C  {status}{note}", flush=True)
        last_status = status
    return records


def summarize(records):
    counts = {"正常": 0, "警告": 0, "危险": 0}
    changes = 0
    for number, now, temp, status, changed in records:
        counts[status] += 1
        if changed:
            changes += 1
    return counts, changes


def export_excel(records, path):
    from openpyxl import Workbook
    from excel_layout import format_sheet

    book = Workbook()
    sheet = book.active
    sheet.title = "模拟温度记录"
    sheet.append(["检测序号", "记录时间", "温度（°C）", "设备状态", "状态变化"])
    for number, now, temp, status, changed in records:
        sheet.append([number, now, temp, status, "是" if changed else "否"])
    format_sheet(sheet)
    book.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulate", action="store_true", help="随机模拟 10 次采样")
    parser.add_argument("--excel", action="store_true", help="同时导出 Excel 工作簿")
    args = parser.parse_args()
    if args.excel:
        from importlib.util import find_spec
        if find_spec("openpyxl") is None:
            parser.error("请先运行 python -m pip install -r requirements.txt")

    print("A01 电机模拟采样" if args.simulate else "A01 电机固定样例回放")
    records = monitor(simulate() if args.simulate else DEMO)
    counts, changes = summarize(records)
    print(f"共 {len(records)} 次 | 正常 {counts['正常']} | 警告 {counts['警告']} | "
          f"危险 {counts['危险']} | 状态变化 {changes} 次")

    folder = Path(__file__).resolve().parent / "reports"
    folder.mkdir(exist_ok=True)
    path = folder / f"A01_{datetime.now():%Y%m%d_%H%M%S_%f}"
    chart = path.with_suffix(".svg")
    draw_chart(records, changes, WARNING, DANGER, chart)
    print("温度曲线", chart)
    if args.excel:
        excel = path.with_suffix(".xlsx")
        export_excel(records, excel)
        print("Excel 记录", excel)


if __name__ == "__main__":
    main()
