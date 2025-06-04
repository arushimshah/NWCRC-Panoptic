import os

import openpyxl
import pyodbc
from openpyxl.styles import Font, Alignment, PatternFill

connection = pyodbc.connect("Driver={SQL Server};Server=NWCRC-SQL;Database=PM360Db;UID=PM360User;PWD=ilove1980#")
cursor = connection.cursor()

workbook = openpyxl.Workbook()
sheet = workbook.active

sheet.append(['Protocol Number', 'Slots', 'In Screen', 'Screen Fails', 'Randomized'])

cursor.execute("SELECT * FROM rpt_EnrollingStudiesStatus ORDER BY StudyStatus")
row_number = 2
for row in cursor.fetchall():
    slots = "Competitive" if row[1] == 100 else row[1]
    sheet.append([row[0], slots, row[2], row[3], row[4]])
    if row[5] == 'Pending':
        sheet[f"A{row_number}"].fill = PatternFill("solid", fgColor="FFF2CC")
    elif row[5] == 'Rollover':
        sheet[f"A{row_number}"].fill = PatternFill("solid", fgColor="FFFF00")
    row_number += 1

sheet.column_dimensions['A'].width = 35
sheet.column_dimensions['B'].width = 12
sheet.column_dimensions['C'].width = 12
sheet.column_dimensions['D'].width = 12
sheet.column_dimensions['E'].width = 12
for cell in sheet['B']:
    cell.alignment = Alignment(horizontal='right')
for cell in sheet['1']:
    cell.font = Font(bold=True)
    cell.alignment = Alignment(horizontal='center', vertical='center')

workbook.save('EnrollingStudiesStatus.xlsx')
os.startfile('EnrollingStudiesStatus.xlsx')