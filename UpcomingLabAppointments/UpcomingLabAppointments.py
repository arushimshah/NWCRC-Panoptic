import os

import openpyxl
import pyodbc
from openpyxl.styles import Font

from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()

cursor.execute("SELECT * FROM rpt_UpcomingLabAppointments ORDER BY Study, Date")

workbook = openpyxl.Workbook()
sheet = workbook.active

sheet.append(['Name', 'Study', 'Date', 'Visit'])
for row in cursor.fetchall():
    sheet.append([row[0], row[1], row[2], row[3]])

sheet['A1'].font = Font(size=12, bold=True)
sheet['B1'].font = Font(size=12, bold=True)
sheet['C1'].font = Font(size=12, bold=True)
sheet['D1'].font = Font(size=12, bold=True)

sheet.column_dimensions['A'].width = 28
sheet.column_dimensions['B'].width = 20
sheet.column_dimensions['C'].width = 12
sheet.column_dimensions['D'].width = 15

workbook.save('UpcomingLabAppointments.xlsx')
os.startfile('UpcomingLabAppointments.xlsx')