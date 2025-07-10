import os

import openpyxl
import pyodbc
from openpyxl.styles import Font, Alignment, PatternFill

from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()

workbook = openpyxl.Workbook()
sheet = workbook.active

sheet.append(['Protocol Number', 'Indication', 'Slots', 'In Screen', 'Screen Fails', 'Randomized'])

cursor.execute("SELECT * FROM rpt_EnrollingStudiesStatus ORDER BY IndicationName, StudyStatus")
row_number = 2
for row in cursor.fetchall():
    slots = "Competitive" if row[2] == 100 else row[2]
    sheet.append([row[0], row[1], slots, row[3], row[4], row[5]])
    if row[5] == 'Pending':
        sheet[f"A{row_number}"].fill = PatternFill("solid", fgColor="FFF2CC")
    elif row[2] is None:
        sheet[f"A{row_number}"].fill = PatternFill("solid", fgColor="FFFF00")
    row_number += 1

sheet.column_dimensions['A'].width = 35
sheet.column_dimensions['B'].width = 27
sheet.column_dimensions['C'].width = 12
sheet.column_dimensions['D'].width = 12
sheet.column_dimensions['E'].width = 12
sheet.column_dimensions['F'].width = 12
for cell in sheet['C']:
    cell.alignment = Alignment(horizontal='right')
for cell in sheet['1']:
    cell.font = Font(bold=True)
    cell.alignment = Alignment(horizontal='center', vertical='center')

workbook.save('EnrollingStudiesStatus.xlsx')
os.startfile('EnrollingStudiesStatus.xlsx')