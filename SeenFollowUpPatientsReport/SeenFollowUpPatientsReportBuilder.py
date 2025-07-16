import os
from datetime import datetime, timedelta
import openpyxl
import pyodbc
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.worksheet.pagebreak import Break
from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()
query = "EXEC sp_GetSeenFollowUpPatientsFor @StartDate=?, @EndDate=?"

week = datetime.today() - timedelta(weeks=1)
start_date = week - timedelta(days=week.weekday())
end_date = start_date + timedelta(days=4)

cursor.execute(query, start_date, end_date)
rows = cursor.fetchall()

provider_data = {}
for row in rows:
    coordinator = row[3] if len(row) > 3 else "Unknown"
    provider_data.setdefault(coordinator, []).append(row)

workbook = openpyxl.Workbook()
sheet = workbook.active
sheet.title = "FollowUp Appointments"

thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)

current_row = 1

for idx, (provider, data_rows) in enumerate(provider_data.items()):
    if idx > 0:
        current_row += 4

    title_text = f"{provider}'s appointments for week of {start_date.strftime('%m-%d-%y')}"
    sheet.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=8)
    title_cell = sheet.cell(row=current_row, column=1, value=title_text)
    title_cell.font = Font(bold=True, size=16)
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    current_row += 1

    headers = ['Patient Name', 'Coordinator', 'Date Seen', 'Visit', 'Protocol ID', 'ECG', 'Labs', 'Imaging']
    for col_num, header in enumerate(headers, 1):
        cell = sheet.cell(row=current_row, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    header_row_index = current_row
    current_row += 1

    for row in data_rows:
        values = [
            row[0] if len(row) > 0 else "",
            row[3] if len(row) > 3 else "",
            row[1] if len(row) > 1 else "",
            row[2] if len(row) > 2 else "",
            row[4] if len(row) > 4 else "",
            "", "", ""
        ]
        for col_num, value in enumerate(values, 1):
            cell = sheet.cell(row=current_row, column=col_num, value=value)
            cell.border = thin_border
        current_row += 1

    if idx < len(provider_data) - 1:
        sheet.row_breaks.append(Break(id=current_row - 1))

sheet.column_dimensions['A'].width = 25
sheet.column_dimensions['B'].width = 13
sheet.column_dimensions['C'].width = 14
sheet.column_dimensions['D'].width = 12
sheet.column_dimensions['E'].width = 30
sheet.column_dimensions['F'].width = 10
sheet.column_dimensions['G'].width = 10
sheet.column_dimensions['H'].width = 10

sheet.page_setup.orientation = sheet.ORIENTATION_LANDSCAPE
sheet.page_setup.fitToWidth = 1
sheet.page_setup.fitToHeight = 0
sheet.page_margins.left = 0.25
sheet.page_margins.right = 0.25
sheet.page_margins.top = 0.75
sheet.page_margins.bottom = 0.75

file_name = f'FollowUpAppointments_{start_date.strftime("%m-%d-%y")}.xlsx'
workbook.save(file_name)
os.startfile(file_name)


