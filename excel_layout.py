"""Excel 排版，和采集逻辑分开。"""

from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill


def format_sheet(sheet):
    sheet.sheet_view.showGridLines = False
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_format.defaultColWidth = 18
    sheet.column_dimensions["B"].width = 27
    sheet.column_dimensions["C"].width = 19

    for row in sheet:
        header = row[0].row == 1
        sheet.row_dimensions[row[0].row].height = 14
        for cell in row:
            cell.font = Font(name="Helvetica Neue", size=10, bold=header, color="233B50")
            cell.alignment = Alignment(horizontal="center" if header else "right",
                                       vertical="center")
            if header:
                cell.fill = PatternFill("solid", fgColor="F2F2F2")
            elif cell.row % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="EFF5F8")
        if not header:
            row[1].number_format = "yyyy-mm-dd hh:mm:ss"

    if sheet.max_row > 1:
        for label, color in [("警告", "FFE8AD"), ("危险", "FFD4CF")]:
            rule = CellIsRule(operator="equal", formula=[f'"{label}"'],
                              fill=PatternFill("solid", fgColor=color))
            sheet.conditional_formatting.add(f"D2:D{sheet.max_row}", rule)
