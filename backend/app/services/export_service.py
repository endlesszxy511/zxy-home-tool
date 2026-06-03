import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.member import FamilyMember


def generate_excel(transactions: list[Transaction], categories: dict[int, Category], members: dict[int, FamilyMember]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "收支记录"

    headers = ["日期", "类型", "分类", "金额", "成员", "备注"]
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="409EFF", end_color="409EFF", fill_type="solid")

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    type_map = {"income": "收入", "expense": "支出"}

    for row, t in enumerate(transactions, 2):
        cat_name = categories.get(t.category_id, Category(name="未知")).name if t.category_id else ""
        member_name = members.get(t.member_id, FamilyMember(name="未知")).name if t.member_id else ""

        ws.cell(row=row, column=1, value=str(t.date))
        ws.cell(row=row, column=2, value=type_map.get(t.type, t.type))
        ws.cell(row=row, column=3, value=cat_name)
        ws.cell(row=row, column=4, value=float(t.amount))
        ws.cell(row=row, column=5, value=member_name)
        ws.cell(row=row, column=6, value=t.note or "")

    ws.column_dimensions["A"].width = 14
    ws.column_dimensions["B"].width = 8
    ws.column_dimensions["C"].width = 14
    ws.column_dimensions["D"].width = 14
    ws.column_dimensions["E"].width = 12
    ws.column_dimensions["F"].width = 30

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
